# IA y necesidades formativas del profesorado — AMFE semFYC

Proyecto de trabajo iniciado el 18-11-2026. Nombre e identidad visual provisionales; no implica aprobación institucional.

Objetivo: fundamentar una encuesta de ámbito español sobre competencias y necesidades formativas en IA de quienes enseñan Medicina de Familia. Se interpreta inicialmente «profesores» como profesorado universitario y docentes clínicos/tutores; las poblaciones se analizarán por separado.

## Documentos para empezar

- [Síntesis inicial: España e internacional](reports/01_evidence_landscape.md).
- [Protocolo de revisión de alcance](docs/01_scoping_protocol.md).
- [Estrategias y cobertura](searches/README.md).
- [Propuesta de encuesta y lanzamiento](docs/02_survey_concept.md).
- [Estado de las búsquedas](reports/02_search_status.md).

## Carpetas

`docs/`: protocolo y decisiones. `searches/`: estrategias. `scripts/`: búsquedas reproducibles. `data/raw/`: respuestas originales por ejecución. `data/processed/`: registros y cribado. `data/extraction/`: extracción manual. `reports/`: síntesis. `references/`: bibliografía. `assets/brand/`: futura identidad AMFE semFYC. `web/`: futura web. `config/`: configuración pública y ejemplos.

## Reproducir

Python 3, sin dependencias adicionales: `python scripts/01_search_literature.py --limit 200`.
Lee las claves de `.Renviron` sin imprimirlas. No usa Cloudflare ni publica recursos. El límite es de exploración por consulta; las búsquedas truncadas deben completarse antes de declarar una revisión exhaustiva. Cada ejecución conserva consultas, fecha UTC, respuestas originales, recuentos y errores. Los CSV procesados reflejan la última ejecución y la deduplicación es provisional.

Estado: revisión de alcance iniciada, con protocolo y mapa preliminar; no se ha completado el doble cribado ni se presenta como revisión final. `.Renviron` está excluido de Git. Los futuros datos individuales de encuesta se guardarán en `data/private/`, también excluida.
