"""Build a transparent search status and RIS export from the last run."""
import csv, json, pathlib
R=pathlib.Path(__file__).resolve().parents[1]
s=json.loads((R/'data/processed/search_summary.json').read_text(encoding='utf-8'))
lines=['# Estado de búsquedas bibliográficas','',f"Ejecución de referencia: `{s['run']}`. Fecha: 18-11-2026.",'',f"Registros descargados con repeticiones entre consultas: **{s['records_with_duplicates']}**. Registros únicos provisionales: **{s['unique_provisional']}**. Todos pendientes de cribado; no son estudios incluidos.",'','| Base | Consulta | Total API | Descargados | Estado |','|---|---|---:|---:|---|']
for l in s['logs']:
    state=l['status']+ ('; incompleta/truncada' if l.get('truncated') else '')
    lines.append(f"| {l['source']} | {l['topic']} | {l['total']} | {l['retrieved']} | {state} |")
lines += ['','PubMed España informa 63 resultados pero se extrajeron 62 elementos PubmedArticle; comprobar el elemento restante (posible registro de libro) antes de cerrar el flujo. No se oculta esta discrepancia. Los totales se solapan entre consultas y no deben sumarse como estudios únicos. OpenAlex usa consultas textuales más amplias y sus totales no son comparables con las otras bases.','', 'Se conservan los intentos previos en data/raw: la primera ejecución falló por conectividad restringida; una ejecución intermedia tenía un problema de codificación del término España. La ejecución de referencia corrige ese término; solo sus CSV son la base del cribado actual.','', 'Deduplicación: DOI normalizado cuando está disponible; de lo contrario título exacto normalizado. No resuelve todos los duplicados entre registros con/sin DOI ni versiones. Las respuestas originales contienen metadatos más ricos que el CSV. No todos los registros incluyen resumen en el CSV.','', 'Artículos semilla recuperados en el corpus por DOI:']
records=list(csv.DictReader((R/'data/processed/screening_records.csv').open(encoding='utf-8-sig')))
for doi in ['10.22454/FamMed.2026.939793','10.1007/s40670-024-02163-0','10.1007/s44217-026-02000-z','10.2196/88511','10.2196/preprints.102193','10.24038/MGYF.2025.039']:
    found=[x for x in records if (x.get('doi') or '').lower().removeprefix('https://doi.org/')==doi.lower()]
    lines.append(f"- {doi}: "+('recuperado; '+found[0]['sources'] if found else 'no recuperado en la descarga limitada; identificado por búsqueda web y pendiente de incorporación al cribado'))
lines += ['','Pendiente para revisión final: completar paginación, ampliar sensibilidad y MeSH, literatura española complementaria, incorporar semillas ausentes con procedencia, doble cribado, textos completos, extracción verificada y flujo PRISMA-ScR.']
(R/'reports/02_search_status.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
with (R/'references/search_records.ris').open('w',encoding='utf-8') as f:
    for x in records:
        f.write('TY  - JOUR\nTI  - '+x['title'].replace('\n',' ')+'\n')
        for field,tag in [('doi','DO'),('year','PY'),('url','UR'),('abstract','AB')]:
            if x.get(field): f.write(tag+'  - '+x[field].replace('\n',' ')+'\n')
        f.write('N1  - Unscreened; sources: '+x['sources']+'\nER  - \n\n')
print(f"Status and RIS generated; {len(records)} records")
