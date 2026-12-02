# Comparación entre la versión 1 (confirmatoria) y la versión 2 (exploratoria)

> La v2 se diseñó después de ver los resultados de la v1 y se evaluó con semillas y calendarios nuevos (enmienda 2). Sus resultados son exploratorios.

## Indicadores (mejora de CelLIA frente a la línea base más exigente de cada versión)

| Indicador | v1 | v2 |
|---|---|---|
| Aislamiento falso (fracción diaria de células sanas aisladas) | 0.01804 (cumple el objetivo) | nan (nan) |
| Arranque en frío (MAE primera semana, +24 h) | -3.0 % [-4.0, -2.2] → perjudica | -1.6 % [-2.2, -1.1] → perjudica |
| Comunicación por dispositivo (relativa a FedAvg) | 0.9074 (cumple el objetivo) | 0.9349 (cumple el objetivo) |
| Comunicación total con tráfico lateral (relativa a FedAvg) | 1.229 (no cumple el objetivo) | 2.55 (no cumple el objetivo) |
| Contención de fallos (células sanas afectadas por fallo) | +58.3 % [+27.3, +76.0] → beneficio demostrado | -228.1 % [-531.6, -68.8] → perjudica |
| Huella (kB de modelo + corrección) | 3.109 (informativo) | 3.109 (informativo) |
| Precisión (MAE +24 h, todas las células) | -4.5 % [-5.8, -3.7] → perjudica | -0.7 % [-1.1, -0.4] → perjudica · sin relevancia práctica (<1 %) |
| Precisión en células no IID (CoI-FL, notebook 06) | -1.3 % [-2.0, -0.5] → perjudica | -0.4 % [-0.7, -0.2] → perjudica · sin relevancia práctica (<1 %) |
| Precisión en dispositivos de vida corta (CoI-FL, notebook 06) | -2.4 % [-2.9, -1.9] → perjudica | -0.7 % [-1.0, -0.4] → perjudica · sin relevancia práctica (<1 %) |
| Recuperación (días, definición literal, +1 h) | -32.2 % [-106.1, +4.8] → no concluyente | -1.0 % [-48.2, +32.0] → no concluyente |
| Recuperación (días, definición literal, +24 h) | -35.0 % [-136.4, +2.1] → no concluyente | +13.5 % [-2.0, +40.4] → no concluyente |
| Recuperación (días, frente a la gemela, +1 h) | +0.0 % [-6.7, +5.0] → no concluyente | +2.8 % [-23.2, +24.1] → no concluyente |
| Recuperación (días, frente a la gemela, +24 h) | -7.9 % [-52.1, +30.0] → no concluyente | -5.7 % [-33.3, +13.6] → no concluyente |
| Transferencia (MAE del órgano con sinapsis frente a sin enlaces) | +0.1 % [+0.1, +0.2] → ganancia demostrada | -0.0 % [-0.2, +0.1] → sin pérdida ni ganancia distinguibles |

## Mecanismos

| mecanismo                                    | ayuda_en_v1                  | perjudica_en_v1                                       | recomendacion_v1                                                                                                                    | ayuda_en_v2                | perjudica_en_v2                                                | recomendacion_v2                                                                     |
|:---------------------------------------------|:-----------------------------|:------------------------------------------------------|:------------------------------------------------------------------------------------------------------------------------------------|:---------------------------|:---------------------------------------------------------------|:-------------------------------------------------------------------------------------|
| Aportación de dispositivos que solo infieren | —                            | —                                                     | simplificar: CP1 se supera por un efecto distinguible de cero pero menor del 1 %; servirlos por réplica o inferencia delegada basta | —                          | —                                                              | retirar la aportación; servirlos por réplica o inferencia delegada (CP1 no superado) |
| Control inmunitario                          | danio_celda_fallo (+113.0 %) | precision_mae1 (-3.2 %), aislamiento_falso (-100.0 %) | simplificar o replantear (ayuda en unos indicadores y perjudica en otros)                                                           | exceso_cambio_10d (+9.6 %) | aislamiento_falso (-100.0 %)                                   | simplificar o replantear (ayuda en unos indicadores y perjudica en otros)            |
| Correcciones locales                         | exceso_cambio_10d (+3.4 %)   | precision_mae24 (-1.5 %), precision_mae1 (-1.1 %)     | simplificar o replantear (ayuda en unos indicadores y perjudica en otros)                                                           | —                          | —                                                              | retirar del plan o replantear (sin efecto distinguible)                              |
| Ponderación por persistencia                 | —                            | —                                                     | retirar del plan o replantear (sin efecto distinguible)                                                                             | —                          | recuperacion_dias_gemela (-20.5 %)                             | retirar o replantear (perjudica)                                                     |
| Sinapsis funcionales                         | exceso_cambio_10d (+6.5 %)   | —                                                     | mantener                                                                                                                            | —                          | recuperacion_dias_gemela (-37.3 %), celdas_afectadas (-20.8 %) | retirar o replantear (perjudica)                                                     |
| Tejido (sinapsis anatómicas)                 | —                            | —                                                     | retirar del plan o replantear (sin efecto distinguible)                                                                             | —                          | arranque_semana (-1.2 %), recuperacion_dias (-20.0 %)          | retirar o replantear (perjudica)                                                     |
| Órganos dinámicos (HDBSCAN / ST-DBSCAN)      | —                            | —                                                     | simplificar: comunidades estáticas (CP2 no superado)                                                                                | —                          | —                                                              | simplificar: comunidades estáticas (CP2 no superado)                                 |

## Predicciones

| prediccion                                                                            | se_cumple_v1   | se_cumple_v2   |
|:--------------------------------------------------------------------------------------|:---------------|:---------------|
| P1 · la ganancia del tejido crece con la autocorrelación espacial                     | no demostrada  | no demostrada  |
| P2 · la ganancia es máxima con pocos datos y tiende a cero con muchos                 | no demostrada  | no (refutada)  |
| P3 · un fallo rompe el patrón espacial; un cambio real lo desplaza de forma coherente | no demostrada  | sí             |

## Líneas base en el periodo estable (MAE a +24 h, °C)

| metodo               | modelo   |   mae24_v1 |   mae24_v2 |   cambio_% |
|:---------------------|:---------|-----------:|-----------:|-----------:|
| fedprox              | tcn      |     2.5784 |     2.5304 |    -1.862  |
| fedavg               | tcn      |     2.5569 |     2.5331 |    -0.9339 |
| cfl                  | tcn      |     2.5611 |     2.5331 |    -1.0928 |
| hierfl               | tcn      |     2.5725 |     2.5331 |    -1.5311 |
| persistencia         | trivial  |     2.5366 |     2.5362 |    -0.0162 |
| coi_estatica         | tcn      |     2.5267 |     2.5551 |     1.1241 |
| hier_estatica        | tcn      |     2.5857 |     2.5577 |    -1.0836 |
| modelo base (lineal) | trivial  |     2.5666 |     2.5664 |    -0.0059 |
| ifca                 | tcn      |     2.5598 |     2.6123 |     2.0525 |
| central              | tcn      |     2.6404 |     2.6538 |     0.5072 |
| ditto                | tcn      |     2.673  |     2.68   |     0.2653 |
| local                | tcn      |     2.7415 |     2.7049 |    -1.3348 |
| central_lineal       | lineal   |     2.7539 |     2.7506 |    -0.121  |
| modelo base (tcn)    | trivial  |     2.9962 |     2.9959 |    -0.0123 |
| fedavg_lineal        | lineal   |     3.0568 |     3.0641 |     0.2387 |
| media_vecinos        | trivial  |     3.2989 |     3.2979 |    -0.0303 |
| local_lineal         | lineal   |     3.8772 |     3.904  |     0.692  |
| climatologia         | trivial  |     3.9797 |     3.98   |     0.0081 |