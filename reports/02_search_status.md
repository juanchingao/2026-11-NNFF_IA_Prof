# Estado de búsquedas bibliográficas

Ejecución de referencia: `20261118T211310Z`. Fecha: 18-11-2026.

Registros descargados con repeticiones entre consultas: **2088**. Registros únicos provisionales: **1498**. Todos pendientes de cribado; no son estudios incluidos.

| Base | Consulta | Total API | Descargados | Estado |
|---|---|---:|---:|---|
| pubmed | faculty | 1448 | 200 | ok; incompleta/truncada |
| pubmed | family_medicine | 379 | 200 | ok; incompleta/truncada |
| pubmed | spain | 63 | 62 | ok; incompleta/truncada |
| scopus | faculty | 3441 | 200 | ok; incompleta/truncada |
| scopus | family_medicine | 780 | 200 | ok; incompleta/truncada |
| scopus | spain | 132 | 132 | ok |
| wos | faculty | 1717 | 200 | ok; incompleta/truncada |
| wos | family_medicine | 409 | 200 | ok; incompleta/truncada |
| wos | spain | 94 | 94 | ok |
| openalex | faculty | 66925 | 200 | ok; incompleta/truncada |
| openalex | family_medicine | 105741 | 200 | ok; incompleta/truncada |
| openalex | spain | 71520 | 200 | ok; incompleta/truncada |

PubMed España informa 63 resultados pero se extrajeron 62 elementos PubmedArticle; comprobar el elemento restante (posible registro de libro) antes de cerrar el flujo. No se oculta esta discrepancia. Los totales se solapan entre consultas y no deben sumarse como estudios únicos. OpenAlex usa consultas textuales más amplias y sus totales no son comparables con las otras bases.

Se conservan los intentos previos en data/raw: la primera ejecución falló por conectividad restringida; una ejecución intermedia tenía un problema de codificación del término España. La ejecución de referencia corrige ese término; solo sus CSV son la base del cribado actual.

Deduplicación: DOI normalizado cuando está disponible; de lo contrario título exacto normalizado. No resuelve todos los duplicados entre registros con/sin DOI ni versiones. Las respuestas originales contienen metadatos más ricos que el CSV. No todos los registros incluyen resumen en el CSV.

Artículos semilla recuperados en el corpus por DOI:
- 10.22454/FamMed.2026.939793: recuperado; scopus;wos;openalex
- 10.1007/s40670-024-02163-0: recuperado; openalex
- 10.1007/s44217-026-02000-z: recuperado; scopus;openalex
- 10.2196/88511: recuperado; pubmed;scopus;wos;openalex
- 10.2196/preprints.102193: no recuperado en la descarga limitada; identificado por búsqueda web y pendiente de incorporación al cribado
- 10.24038/MGYF.2025.039: no recuperado en la descarga limitada; identificado por búsqueda web y pendiente de incorporación al cribado

Pendiente para revisión final: completar paginación, ampliar sensibilidad y MeSH, literatura española complementaria, incorporar semillas ausentes con procedencia, doble cribado, textos completos, extracción verificada y flujo PRISMA-ScR.
