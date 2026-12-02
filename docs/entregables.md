# Entregables de la prueba inicial

| # | Entregable (apartado 15 del encargo) | Dónde está |
|---|---|---|
| 1 | Los doce notebooks, ejecutados y con sus salidas | `notebooks/00_protocolo.ipynb` … `11_veredicto.ipynb`, y las funciones compartidas en `notebooks/_utilidades.ipynb` |
| 2 | Protocolo registrado antes de los experimentos | `notebooks/00_protocolo.ipynb`, `config/protocolo_congelado.json` (hash y fecha), `config/enmiendas.yaml` |
| 3 | Informe de datos | `docs/informe_datos_minimo.md` |
| 4 | Tablas completas de resultados por método, semilla y calendario | `results/minimo/*.parquet` y `*.csv` (formato largo: método, semilla, calendario, configuración, indicador, unidad, valor) |
| 5 | Cinco figuras principales y anexo | `figures/minimo/fig1_veredicto` … `fig5_ablaciones` y `anexo_*` (PDF, SVG y PNG) |
| 6 | Informe de veredicto (2–4 páginas) | `docs/informe_final.md` (lectura crítica), con las tablas automáticas en `docs/informe_veredicto_minimo.md` |
| 7 | Informe de la revisión adversarial y de los cambios que provocó | §5 y §7 de `docs/informe_final.md` |
| 8 | Lista de lo no evaluado en notebooks | `docs/no_evaluado.md` |
| 9 | Registro de experimentos fallidos o descartados | `docs/registro_experimentos_descartados.md` y `results/experimentos_descartados.csv` |
| 10 | Propuesta de cambios en el plan de trabajo | §8 de `docs/informe_final.md` |

Versión 2 exploratoria (enmienda 2; no sustituye a la v1):
- `notebooks_v2/00_protocolo.ipynb` … `12_comparacion_v1_v2.ipynb`, ejecutados (00 y 01 en el portátil, 02–12 en elcano).
- `results/minimo_v2/` y `figures/minimo_v2/`.
- `docs/informe_veredicto_minimo_v2.md` y `docs/comparacion_v1_v2.md`.
- Lectura crítica en §9 de `docs/informe_final.md`.

Otros ficheros:
- `config/config.yaml`: configuración única.
- `requirements.txt`: entorno del portátil; el de elcano está descrito en §7 del informe final.
- `figures/provisional/`: mapa de organización hecho durante la ejecución.
- `descartado_2026-11-26_comunidades_degeneradas/`: la ejecución invalidada, conservada.
- `results/dev`, `figures/dev` y `docs/*_dev.md`: la escala de depuración, que no sostiene ningún resultado.
