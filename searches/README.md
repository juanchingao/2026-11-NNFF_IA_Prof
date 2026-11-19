# Estrategias de búsqueda, versión inicial

Fecha: 18-11-2026. Las cadenas literales realmente enviadas y los resultados están en `data/raw/<UTC>/search_log.json`. No confundir las propuestas siguientes con búsquedas ya completas.

## Bloques del script

```text
A = ("artificial intelligence" OR "generative AI" OR ChatGPT OR "large language model*")
B = ("medical educator*" OR "medical faculty" OR "faculty development" OR "clinical teacher*" OR preceptor* OR supervisor* OR "medical education")
C = ("family medicine" OR "general practice" OR "primary care" OR "general practitioner*")
D = ("training need*" OR "learning need*" OR competenc* OR literacy OR survey* OR questionnaire* OR readiness OR attitude*)
E = (Spain OR Spanish OR España)
```

Tres consultas por base: `faculty = A AND B AND D`; `family_medicine = A AND C AND D`; `spain = A AND (B OR C) AND E`. España es una búsqueda complementaria, no un criterio de la principal. Las coincidencias españolas se confirman leyendo métodos. La rama AP es deliberadamente más amplia que docentes.

Scopus: envolver cada consulta en `TITLE-ABS-KEY(...)`; endpoint `https://api.elsevier.com/content/search/scopus`. WoS Expanded: `TS=(...)`, `databaseId=WOS`, endpoint `https://api.clarivate.com/api/wos`. PubMed: cada término/frase del bloque lleva `[Title/Abstract]`; endpoints ESearch y EFetch de NCBI. Revisar en el JSON de ESearch `querytranslation` y avisos, ya que las frases y truncamientos pueden tener comportamientos específicos.

OpenAlex: tres búsquedas de descubrimiento `artificial intelligence medical faculty training needs`, `artificial intelligence family medicine training survey`, `artificial intelligence medical education Spain`. Son búsquedas textuales del motor, sin equivalencia con los bloques booleanos. No usar sus recuentos para comparar sensibilidad entre bases.

## Ampliación de sensibilidad prevista

PubMed: añadir a A `"Artificial Intelligence"[Mesh]`, `"Machine Learning"[Mesh]`, `"generative artificial intelligence"[tiab]`, `"large language models"[tiab]`; a B `"Faculty, Medical"[Mesh]`, `"Education, Medical"[Mesh]`, `"faculty member*"[tiab]`, `"medical teacher*"[tiab]`, `"clinical educator*"[tiab]`; a C `"Family Practice"[Mesh]`, `"Primary Health Care"[Mesh]`, `"General Practitioners"[Mesh]`; a D `"Needs Assessment"[Mesh]`, `"Surveys and Questionnaires"[Mesh]`, `"Educational Needs Assessment"[tiab]`, `"faculty training"[tiab]`. Probar además A AND B sin bloque D para estimar pérdidas.

Traducir las ampliaciones a Scopus y WoS y añadir `GenAI`, `AI literacy`, `medical school*`, `tutor*` y términos españoles (`inteligencia artificial`, `necesidades formativas`, `profesorado`, `tutores`, `medicina de familia`) en búsquedas complementarias. Estas ampliaciones no se presentan como ejecutadas. Registrar versión y efectuar revisión PRESS antes de congelar la estrategia.

## Artículos semilla y literatura no indexada

Comprobar recuperación de IAMSE (PMID 39758482), Cabrol (DOI 10.22454/FamMed.2026.939793) y Elnemr (DOI 10.1007/s44217-026-02000-z). Buscar por título y DOI los ausentes, documentando si es fallo de indexación o de estrategia. Rastrear SEMG (10.24038/MGYF.2025.039), MED-AI UAH (JMIR preprint 102193) y censo español (10.2196/88511). La comprobación por título complementa pero no demuestra sensibilidad completa.

Web exploratoria ya consultada el 18-11-2026: `medical faculty artificial intelligence training needs survey Spain teachers family medicine`; `Spain medical educators artificial intelligence survey faculty training needs`; `family medicine educators artificial intelligence training needs survey`. Se visitaron páginas originales de los artículos citados en el informe; no se ha exportado un corpus exhaustivo de buscador.

Pendientes: IBECS/BVS, SciELO, Dialnet y rastreo hacia atrás/adelante; búsqueda española sin filtro de idioma; cuestionarios y suplementos; posible ERIC para educación. No generar un flujo PRISMA definitivo hasta resolver estos puntos y la truncación.
