"""Search four bibliographic APIs; stdlib only. Never logs keys or request URLs."""
import argparse, csv, datetime, json, os, pathlib, re, time
import urllib.request, urllib.parse, urllib.error
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[1]
def credentials():
    env = dict(os.environ)
    for line in (ROOT / '.Renviron').read_text(encoding='utf-8-sig').splitlines():
        m = re.match(r'^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*$', line)
        if m: env[m[1]] = m[2].strip().strip('\"\'')
    return env

AI = '("artificial intelligence" OR "generative AI" OR ChatGPT OR "large language model*")'
ED = '("medical educator*" OR "medical faculty" OR "faculty development" OR "clinical teacher*" OR preceptor* OR supervisor* OR "medical education")'
FM = '("family medicine" OR "general practice" OR "primary care" OR "general practitioner*")'
NEED = '("training need*" OR "learning need*" OR competenc* OR literacy OR survey* OR questionnaire* OR readiness OR attitude*)'
TOPICS = {'faculty': f'{AI} AND {ED} AND {NEED}', 'family_medicine': f'{AI} AND {FM} AND {NEED}', 'spain': f'{AI} AND ({ED} OR {FM}) AND (Spain OR Spanish OR "Espa\u00f1a")'}

def request(base, params, headers=None, xml=False):
    url = base + '?' + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={'User-Agent':'AMFE-IA-scoping/0.1', **(headers or {})})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as response:
                body = response.read()
            return body.decode('utf-8') if xml else json.loads(body)
        except urllib.error.HTTPError as e:
            if e.code in (429,500,502,503) and attempt < 2:
                time.sleep(2 ** (attempt+1)); continue
            raise RuntimeError(f'HTTP {e.code}') from None
        except (urllib.error.URLError, TimeoutError):
            if attempt < 2: time.sleep(2); continue
            raise RuntimeError('network_or_timeout') from None

def main():
    p=argparse.ArgumentParser(); p.add_argument('--sources', nargs='+', default=['pubmed','scopus','wos','openalex']); p.add_argument('--limit',type=int,default=300); args=p.parse_args()
    env=credentials(); stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    out=ROOT/'data'/'raw'/stamp; out.mkdir(parents=True,exist_ok=True)
    rows=[]; logs=[]
    for source in args.sources:
      for topic,query in TOPICS.items():
        log={'source':source,'topic':topic,'query':query,'utc':stamp,'retrieved':0,'total':None,'status':'pending','limit':args.limit}
        records=[]
        try:
          if source=='pubmed':
            # Explicit title/abstract fields; additional MeSH terms are documented separately.
            q=re.sub(r'("[^"]+"|[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ0-9_*]*)',lambda m: m[0] if m[0] in ('AND','OR') else m[0]+'[Title/Abstract]',query)
            log['query']=q
            d=request('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi',{'db':'pubmed','term':q,'retmode':'json','retmax':args.limit,'api_key':env.get('NCBI_API_KEY','')})
            (out/f'{source}_{topic}_search.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
            log['total']=int(d['esearchresult']['count']); ids=d['esearchresult']['idlist']
            if ids:
              time.sleep(.2)
              raw=request('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi',{'db':'pubmed','id':','.join(ids),'retmode':'xml','api_key':env.get('NCBI_API_KEY','')},xml=True)
              (out/f'{source}_{topic}.xml').write_text(raw,encoding='utf-8')
              for a in ET.fromstring(raw).findall('.//PubmedArticle'):
                title=''.join(a.find('.//ArticleTitle').itertext()) if a.find('.//ArticleTitle') is not None else ''
                pmid=a.findtext('.//PMID',''); doi=next((x.text for x in a.findall('.//ArticleId') if x.get('IdType')=='doi'),'')
                abstract=' '.join(''.join(x.itertext()) for x in a.findall('.//AbstractText'))
                records.append({'title':title,'doi':doi,'pmid':pmid,'year':a.findtext('.//PubDate/Year',''),'abstract':abstract,'url':'https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/'})
          elif source=='scopus':
            q='TITLE-ABS-KEY('+query+')'; log['query']=q
            start=0
            while start < args.limit:
              d=request('https://api.elsevier.com/content/search/scopus',{'query':q,'count':min(25,args.limit-start),'start':start,'httpAccept':'application/json'},{'X-ELS-APIKey':env.get('SCOPUS_API_KEY','')})
              (out/f'{source}_{topic}_{start}.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
              r=d['search-results']; log['total']=int(r['opensearch:totalResults']); entries=r.get('entry',[])
              for x in entries:
                if 'dc:title' in x: records.append({'title':x['dc:title'],'doi':x.get('prism:doi',''),'year':x.get('prism:coverDate','')[:4],'url':x.get('prism:url','')})
              start+=len(entries)
              if not entries or start>=log['total']: break
          elif source=='wos':
            q='TS=('+query+')'; log['query']=q; start=1
            while start<=args.limit:
              d=request('https://api.clarivate.com/api/wos',{'databaseId':'WOS','usrQuery':q,'count':min(100,args.limit-start+1),'firstRecord':start},{'X-ApiKey':env.get('WOS_API_KEY_EXPANDED_SERMAS','')})
              (out/f'{source}_{topic}_{start}.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
              log['total']=int(d['QueryResult']['RecordsFound']); entries=d.get('Data',{}).get('Records',{}).get('records',{}).get('REC',[])
              if isinstance(entries,dict): entries=[entries]
              for x in entries:
                s=x.get('static_data',{}).get('summary',{}); titles=s.get('titles',{}).get('title',[])
                if isinstance(titles,dict): titles=[titles]
                title=next((t.get('content','') for t in titles if t.get('type')=='item'),'')
                ident=x.get('dynamic_data',{}).get('cluster_related',{}).get('identifiers',{}).get('identifier',[])
                if isinstance(ident,dict): ident=[ident]
                doi=next((i.get('value','') for i in ident if i.get('type')=='doi'),'')
                records.append({'title':title,'doi':doi,'year':s.get('pub_info',{}).get('pubyear',''),'url':'https://www.webofscience.com/wos/woscc/full-record/'+x.get('UID','')})
              start+=len(entries)
              if not entries or start>log['total']: break
          elif source=='openalex':
            # Discovery complement: simple full-text phrase search, not equivalent to Boolean databases.
            q={'faculty':'artificial intelligence medical faculty training needs','family_medicine':'artificial intelligence family medicine training survey','spain':'artificial intelligence medical education Spain'}[topic]
            log['query']=q; cursor='*'
            while len(records)<args.limit:
              params={'search':q,'per-page':min(100,args.limit-len(records)),'cursor':cursor}
              if env.get('OPENALEX_API'): params['api_key']=env['OPENALEX_API']
              d=request('https://api.openalex.org/works',params)
              (out/f'{source}_{topic}_{len(records)}.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
              log['total']=d['meta']['count']
              for x in d['results']: records.append({'title':x.get('title',''),'doi':x.get('doi',''),'year':x.get('publication_year',''),'url':x.get('id','')})
              cursor=d.get('meta',{}).get('next_cursor')
              if not cursor or not d['results']: break
          log['status']='ok'; log['retrieved']=len(records); log['truncated']=log['total'] is not None and len(records)<log['total']
        except Exception as e:
          log['status']='error'; log['error']=str(e) if isinstance(e,RuntimeError) else type(e).__name__
        for r in records: rows.append({'source':source,'topic':topic,**r})
        logs.append(log); print(f"{source}/{topic}: {log['status']} total={log['total']} retrieved={len(records)}",flush=True)
        (out/'search_log.json').write_text(json.dumps(logs,ensure_ascii=False,indent=2),encoding='utf-8')
    fields=['source','topic','title','doi','pmid','year','abstract','url']
    def write_csv(path,data,columns):
      with path.open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=columns,extrasaction='ignore'); w.writeheader(); w.writerows(data)
    processed=ROOT/'data'/'processed'; processed.mkdir(parents=True,exist_ok=True)
    write_csv(processed/'all_records.csv',rows,fields)
    seen={}
    for r in rows:
      doi=re.sub(r'^https?://(dx\.)?doi.org/','',r.get('doi') or '').lower().strip()
      key='doi:'+doi if doi else 'title:'+re.sub(r'[^a-z0-9]','',r['title'].lower())
      if key not in seen: seen[key]={**r,'sources':r['source'],'screening_decision':'pending','exclusion_reason':''}
      elif r['source'] not in seen[key]['sources'].split(';'): seen[key]['sources']+=';'+r['source']
    write_csv(processed/'screening_records.csv',seen.values(),fields+['sources','screening_decision','exclusion_reason'])
    summary={'run':stamp,'records_with_duplicates':len(rows),'unique_provisional':len(seen),'logs':logs}
    (processed/'search_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'RUN={stamp} RECORDS={len(rows)} UNIQUE_PROVISIONAL={len(seen)}')
if __name__=='__main__': main()
