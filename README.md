# CelLIA: first evidence

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24759679.svg)](https://doi.org/10.5281/zenodo.24759679)

Protocol, code, and complete results of the first experimental tests of CelLIA, a cellular organization of federated learning for the Internet of Things (devices as molecules, Local Knowledge Cells, tissue, organs, functional synapses, immune-like control, and organism).

The repository holds every result, favorable or not. The working documents are in Spanish; this page is the English entry point. The original Spanish README is in [README_es.md](README_es.md).

## What was tested

Two tests and a registered confirmation on open data (Sensor.Community, DWD, Umweltbundesamt).

- **Initial test** (`notebooks/`, `notebooks_v2/`): temperature and air quality around Stuttgart, twelve months, ten seeds. On that task CelLIA did not improve on the best baseline in any error indicator. Reports: [docs/informe_final.md](docs/informe_final.md), [docs/comparacion_v1_v2.md](docs/comparacion_v1_v2.md).
- **Test 2** (`results/prueba2_*`): PM2.5 calibration, empty cells, fault detection, and forecasting, with data from 2017 to 2025, five H3 resolutions, Stuttgart for selection and Berlin as an external, untuned region. The protocol was frozen before evaluation. Reports: [docs/informe_final_prueba2.md](docs/informe_final_prueba2.md), [docs/resultados_evaluacion_prueba2.md](docs/resultados_evaluacion_prueba2.md).
- **Confirmation** (`results/prueba2_confirmacion/`): eleven predictions derived from test 2, registered before any new data were downloaded, and evaluated once in a third region (Frankfurt, 2022 to 2025) with the frozen configurations and no tuning. The part on the year 2026 is postponed until the 2026 data can be downloaded. Register and amendments: [docs/registro_confirmacion.md](docs/registro_confirmacion.md), with hashes in `docs/registro_confirmacion.sha256`. Coverage, published before evaluation: [docs/cobertura_frankfurt.md](docs/cobertura_frankfurt.md). Results: [docs/resultados_confirmacion.md](docs/resultados_confirmacion.md).

Summary of test 2, as stated in the final report:

- **Supported:** the latent cell (better than kriging in empty cells), the local correction per cell, and, weakly, the federated organization (never significantly worse than standard federated learning).
- **Not supported:** the organ used as context, and the immune-like control, which did not generalize to the second city.

Summary of the confirmation in Frankfurt (26 contrasts: 12 fulfilled, 4 fulfilled without Holm's correction, 6 undetermined, 4 not fulfilled):

- **Repeated:** removing the synapses made the federated organization worse in all four contrasts (one survives Holm's correction); the federated tree was not worse than linear FedProx; the change detector on the residual marked fewer genuine changes as faults; personalized models were better than CelLIA in forecasting.
- **Inconclusive or regime-dependent:** the latent cell against kriging (same direction, 50 to 55 arrivals), and the non-inferiority predictions with narrow margins.
- **Not confirmed:** the prediction that CelLIA with trees would be worse than the global tree.

## Where things are

| Path | Content |
|---|---|
| `docs/` | Protocol, plan, procedure, data reports, verdict reports, final reports, list of what was not evaluated, log of discarded experiments |
| `config/` | Configuration, frozen protocols with their hashes, and dated amendments |
| `notebooks/`, `notebooks_v2/` | Initial test, executed, with outputs |
| `results/prueba2_desarrollo/` | Scripts of test 2 |
| `results/prueba2_seleccion/`, `results/prueba2_evaluacion/` | Selection and evaluation tables of test 2 (registered protocol) |
| `results/prueba2_exploratorio/` | Analyses made after registration; exploratory |
| `results/prueba2_confirmacion/` | Registered confirmation in Frankfurt: scripts (`codigo/`), evaluation outputs (`eval/`, hashes in `eval_F.sha256`), and analysis (`analisis_F.txt`, `predicciones_F.csv`, `descriptivo_F.csv`) |
| `results/experimentos_descartados.csv` | Discarded experiments, with the reason for each |
| `descartado_2026-11-26_comunidades_degeneradas/` | A discarded run, kept for the record |
| `figures/` | Figures of the reports |
| `paper/figuras/` | Scripts, data, and output of the figures of the article |
| `paper/MAPA_REPRODUCIBILIDAD.md` | Which figure comes from which script and which result files |

## Figures of the article

```
python paper/figuras/fig1_organizacion.py        # schematic, no data
python paper/figuras/fig3_evidencia.py           # evidence figure of the article
python paper/figuras/fig3_evidencia.py --completa  # all 36 contrasts
```

The evidence figure reads `results/prueba2_evaluacion/A_fl/analisis_eval_flA.csv`, `results/prueba2_evaluacion/A/analisis_eval_A_min336.csv`, `results/prueba2_evaluacion/R/analisis_eval_R.csv`, `results/prueba2_exploratorio/sinapsis/analisis_sinapsis.csv`, and `results/prueba2_exploratorio/B/analisis_B_porevento.csv`. It plots the 95% bootstrap intervals already present in those tables and recomputes nothing.

## Data

Raw and processed data (about 3 GB) are not included. The notebooks and scripts download them from the public sources: Sensor.Community (DbCL v1.0), DWD Climate Data Center (GeoNutzV / CC BY 4.0), Umweltbundesamt (dl-de/by-2-0), Copernicus DEM GLO-30, and ESA WorldCover (CC BY 4.0). The license terms in force should be checked before redistributing derived data.

## Environment

`requirements.txt` describes the laptop environment (Python 3.10). The long runs were executed on a Linux server with Python 3.12; details are in section 7 of `docs/informe_final.md`.

## Funding

This work is part of the project PID2022-141813OB-I00 funded by MCIN/AEI/10.13039/501100011033 and by ERDF/EU.

## License

Code (notebooks and scripts) is under the MIT License ([LICENSE](LICENSE)). Documents, figures, and result tables are under CC BY 4.0 ([LICENSE-docs.md](LICENSE-docs.md)).
