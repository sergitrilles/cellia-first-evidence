# Informe de veredicto · prueba inicial de CelLIA en notebooks · escala `minimo_v2`

> **VERSIÓN 2 EXPLORATORIA** (enmienda 2): mejoras diseñadas tras ver la v1, evaluadas con semillas y calendarios nuevos. El resultado confirmatorio es el de la escala `minimo`.

Recorte 2018-10-01 → 2019-09-30 (estable hasta 2019-03-31); 861 dispositivos de temperatura en 431 células (25 reservadas); 10 semillas emparejadas con 10 calendarios de perturbación. Tarea: temperatura propia a +1 h y +24 h. Todos los métodos comparten modelo compacto (794 parámetros), particiones, presupuesto de ajuste y bytes por dispositivo y día.

> No hay veredicto global por mayoría. Cada indicador y cada mecanismo llevan el suyo.

## 1. Resultado por indicador

| indicador                                                        | hipotesis   | linea_base_mas_exigente   |   n_unidades |   cellia |   linea_base |   mejora |   ic_inf |   ic_sup |   objetivo | veredicto                                  |
|:-----------------------------------------------------------------|:------------|:--------------------------|-------------:|---------:|-------------:|---------:|---------:|---------:|-----------:|:-------------------------------------------|
| Arranque en frío (MAE primera semana, +24 h)                     | H1          | coi_estatica              |           25 |   3.0474 |       2.9983 |  -0.0164 |  -0.0219 |  -0.011  |       0.15 | perjudica                                  |
| Recuperación (días, definición literal, +24 h)                   | H1          | coi_estatica              |           30 |   2.1333 |       2.4667 |   0.1351 |  -0.02   |   0.4038 |       0.25 | no concluyente                             |
| Recuperación (días, frente a la gemela, +24 h)                   | H1          | coi_estatica              |           30 |   6.8    |       6.4333 |  -0.057  |  -0.3333 |   0.1364 |       0.25 | no concluyente                             |
| Recuperación (días, definición literal, +1 h)                    | H1          | fedavg                    |           30 |   6.7667 |       6.7    |  -0.01   |  -0.482  |   0.3204 |       0.25 | no concluyente                             |
| Recuperación (días, frente a la gemela, +1 h)                    | H1          | coi_estatica              |           30 |  10.3    |      10.6    |   0.0283 |  -0.2323 |   0.241  |       0.25 | no concluyente                             |
| Precisión (MAE +24 h, todas las células)                         | H2          | fedprox                   |          395 |   2.9141 |       2.8944 |  -0.0068 |  -0.0105 |  -0.0041 |       0.1  | perjudica · sin relevancia práctica (<1 %) |
| Precisión en células no IID (CoI-FL, notebook 06)                | H2          | fedprox                   |          123 |   2.8525 |       2.8404 |  -0.0043 |  -0.007  |  -0.0017 |       0.1  | perjudica · sin relevancia práctica (<1 %) |
| Precisión en dispositivos de vida corta (CoI-FL, notebook 06)    | H2          | coi_estatica              |          298 |   2.9883 |       2.9681 |  -0.0068 |  -0.0096 |  -0.0041 |       0.1  | perjudica · sin relevancia práctica (<1 %) |
| Transferencia (MAE del órgano con sinapsis frente a sin enlaces) | H2          | órgano sin enlaces        |           40 |   2.9388 |       2.9379 |  -0.0003 |  -0.0019 |   0.0012 |       0    | sin pérdida ni ganancia distinguibles      |
| Contención de fallos (células sanas afectadas por fallo)         | H3          | sistema_recortada         |           80 |   1.3125 |       0.4    |  -2.2812 |  -5.3162 |  -0.6875 |       0.5  | perjudica                                  |
| Comunicación por dispositivo (relativa a FedAvg)                 | H1, H2      | nan                       |          nan |   0.9349 |     nan      | nan      |   0.9152 |   0.9531 |       1    | cumple el objetivo                         |
| Comunicación total con tráfico lateral (relativa a FedAvg)       | H1, H2      | nan                       |          nan |   2.5505 |     nan      | nan      |   2.5313 |   2.568  |       1    | no cumple el objetivo                      |
| Huella (kB de modelo + corrección)                               | H0          | nan                       |          nan |   3.1094 |     nan      | nan      |   0.7773 |   3.1094 |     256    | informativo                                |

Detalle frente a cada línea base registrada:

- **Arranque en frío (MAE primera semana, +24 h)**: fedavg -1.6 % [-2.6, -0.6]; coi_estatica -1.6 % [-2.2, -1.1]
- **Recuperación (días, definición literal, +24 h)**: fedavg +37.3 % [+10.0, +67.4]; coi_estatica +13.5 % [-2.0, +40.4]
- **Recuperación (días, frente a la gemela, +24 h)**: fedavg +22.7 % [-2.9, +52.0]; coi_estatica -5.7 % [-33.3, +13.6]
- **Recuperación (días, definición literal, +1 h)**: fedavg -1.0 % [-48.2, +32.0]; coi_estatica +5.1 % [-1.0, +14.9]
- **Recuperación (días, frente a la gemela, +1 h)**: fedavg +4.6 % [+0.0, +13.4]; coi_estatica +2.8 % [-23.2, +24.1]
- **Precisión (MAE +24 h, todas las células)**: fedavg -0.6 % [-1.0, -0.3]; fedprox -0.7 % [-1.1, -0.4]; ifca +0.8 % [+0.4, +1.2]; cfl -0.3 % [-0.7, -0.1]; coi_estatica -0.7 % [-1.0, -0.4]
- **Precisión en células no IID (CoI-FL, notebook 06)**: fedavg -0.4 % [-0.7, -0.2]; fedprox -0.4 % [-0.7, -0.2]; ifca +1.9 % [+1.2, +2.8]; cfl -0.1 % [-0.4, +0.1]; coi_estatica -0.4 % [-0.6, -0.1]
- **Precisión en dispositivos de vida corta (CoI-FL, notebook 06)**: fedavg -0.3 % [-0.5, -0.0]; fedprox -0.4 % [-0.6, -0.1]; ifca +0.9 % [+0.2, +1.7]; cfl -0.0 % [-0.3, +0.2]; coi_estatica -0.7 % [-1.0, -0.4]
- **Transferencia (MAE del órgano con sinapsis frente a sin enlaces)**: objetivo de la memoria: sin pérdida, con ganancia en órganos afines
- **Contención de fallos (células sanas afectadas por fallo)**: sistema_mediana -69.4 % [-191.7, +1.6]; sistema_recortada -228.1 % [-531.6, -68.8]
- **Comunicación por dispositivo (relativa a FedAvg)**: bytes por dispositivo y día relativos a FedAvg (mín–máx entre semillas)
- **Comunicación total con tráfico lateral (relativa a FedAvg)**: todo el tráfico (dispositivo, célula, órgano, lateral) por dispositivo y día, relativo a FedAvg
- **Huella (kB de modelo + corrección)**: modelo 794 + corrección 2 parámetros; float32 (int8 en ic_inf); memoria real en MCU no evaluada

## 2. Puntos de control

- **CP1**: NO superado — variante: prototipos; mejora_celula: {'0.25': 0.0, '0.5': 0.0, '0.75': 0.0}; ic_inf: {'0.25': 0.0, '0.5': 0.0, '0.75': 0.0}; ic_sup: {'0.25': 0.0, '0.5': 0.0, '0.75': 0.0}; entrenables_empeoran: False; relevancia_practica: False. si no se supera, los dispositivos que solo infieren quedan servidos por réplica o por el servicio de inferencia y no aportan a la corrección
- **CP2**: NO superado — variante: coifl_hdbscan; mejor_linea_base_no_iid: fedprox; mejora_no_iid: -0.004275842465364388; ic_inf: -0.0069950792773875725; ic_sup: -0.0017256725940616717; veredicto_no_iid: perjudica; mejor_linea_base_todas: fedprox; mejora_todas: -0.004698324272655707; ic_inf_todas: -0.005677521822086601; ic_sup_todas: -0.0037282148447216885; bytes_relativos: 0.995999745992094. si no se supera, los órganos vuelven a las comunidades estáticas con agregación por datos y se anota
- **CP3**: NO superado — mejora_vs_mediana: -1.0; mejora_vs_recortada: -3.3076923076923075; aislamiento_falso: 0.010966122729824565; hay_danio_que_contener: True; auc_p3: 0.6645372645372646. si no se supera, el aislamiento se limita a desviar la inferencia y alertar, y los órganos conservan agregación robusta (contingencia de la memoria)

## 3. Las tres predicciones del principio de funcionamiento

| prediccion                                                                            | evidencia                                                                                                                                                                                                                                 | se_cumple     |
|:--------------------------------------------------------------------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:--------------|
| P1 · la ganancia del tejido crece con la autocorrelación espacial                     | Spearman ganancia~coherencia de las vecinas: ρ = -0.19 [-0.52, 0.20] (n = 25 células reservadas); corrección predicha por las vecinas frente a la aprendida: ρ = 0.10 [-0.05, 0.25]; tejido frente a placebo (día 1): +0.1 % [-1.4, +1.9] | no demostrada |
| P2 · la ganancia es máxima con pocos datos y tiende a cero con muchos                 | Spearman ganancia media~días desde el nacimiento: ρ = 0.66 [0.39, 0.83]; ganancia~nº de dispositivos de la célula: ρ = -0.01 [-0.44, 0.39]                                                                                                | no (refutada) |
| P3 · un fallo rompe el patrón espacial; un cambio real lo desplaza de forma coherente | AUC del I de Moran local (cambio > fallo): 0.66 [0.58, 0.74]; I medio: fallo -0.23, cambio 0.91 (60 fallos, 120 células con cambio)                                                                                                       | sí            |

## 4. Resultado por mecanismo y recomendación

| mecanismo                                    | ayuda_en                   | perjudica_en                                                   | frente_a_version_ingenua                                                                               | recomendacion                                                                        |
|:---------------------------------------------|:---------------------------|:---------------------------------------------------------------|:-------------------------------------------------------------------------------------------------------|:-------------------------------------------------------------------------------------|
| Tejido (sinapsis anatómicas)                 | —                          | arranque_semana (-1.2 %), recuperacion_dias (-20.0 %)          | la completa es mejor                                                                                   | retirar o replantear (perjudica)                                                     |
| Correcciones locales                         | —                          | —                                                              | no aplica                                                                                              | retirar del plan o replantear (sin efecto distinguible)                              |
| Ponderación por persistencia                 | —                          | recuperacion_dias_gemela (-20.5 %)                             | la ingenua es mejor                                                                                    | retirar o replantear (perjudica)                                                     |
| Sinapsis funcionales                         | —                          | recuperacion_dias_gemela (-37.3 %), celdas_afectadas (-20.8 %) | la completa es mejor                                                                                   | retirar o replantear (perjudica)                                                     |
| Control inmunitario                          | exceso_cambio_10d (+9.6 %) | aislamiento_falso (-100.0 %)                                   | la completa es mejor                                                                                   | simplificar o replantear (ayuda en unos indicadores y perjudica en otros)            |
| Órganos dinámicos (HDBSCAN / ST-DBSCAN)      | —                          | —                                                              | ver «órganos → comunidades estáticas»: equivalentes, la ingenua es mejor, la versión completa es mejor | simplificar: comunidades estáticas (CP2 no superado)                                 |
| Aportación de dispositivos que solo infieren | —                          | —                                                              | no aplica                                                                                              | retirar la aportación; servirlos por réplica o inferencia delegada (CP1 no superado) |

## 5. Criterio final

**1. ¿Aporta CelLIA un beneficio medible frente a la mejor línea base, en qué indicadores y de qué tamaño?**

En ningún indicador de error el IC excluye el cero a favor de CelLIA frente a la línea base más exigente. En contra: Arranque en frío (MAE primera semana, +24 h); Contención de fallos (células sanas afectadas por fallo). Distinguibles de cero pero menores del 1 %: Precisión (MAE +24 h, todas las células); Precisión en células no IID (CoI-FL, notebook 06); Precisión en dispositivos de vida corta (CoI-FL, notebook 06). Arranque en frío: -1.6 % [-2.2, -1.1] frente a coi_estatica → **perjudica**. Recuperación (literal): +13.5 % [-2.0, +40.4] frente a coi_estatica → **no concluyente**. Precisión: -0.7 % [-1.1, -0.4] frente a fedprox → **perjudica · sin relevancia práctica (<1 %)**. Contención: -228.1 % [-531.6, -68.8] frente a sistema_recortada → **perjudica**.

**2. ¿Qué mecanismos explican ese beneficio y cuáles no aportan nada?**

Tejido (sinapsis anatómicas): retirar o replantear (perjudica); ayuda en —; perjudica en arranque_semana (-1.2 %), recuperacion_dias (-20.0 %). Correcciones locales: retirar del plan o replantear (sin efecto distinguible); ayuda en —; perjudica en —. Ponderación por persistencia: retirar o replantear (perjudica); ayuda en —; perjudica en recuperacion_dias_gemela (-20.5 %). Sinapsis funcionales: retirar o replantear (perjudica); ayuda en —; perjudica en recuperacion_dias_gemela (-37.3 %), celdas_afectadas (-20.8 %). Control inmunitario: simplificar o replantear (ayuda en unos indicadores y perjudica en otros); ayuda en exceso_cambio_10d (+9.6 %); perjudica en aislamiento_falso (-100.0 %). Órganos dinámicos (HDBSCAN / ST-DBSCAN): simplificar: comunidades estáticas (CP2 no superado); ayuda en —; perjudica en —. Aportación de dispositivos que solo infieren: retirar la aportación; servirlos por réplica o inferencia delegada (CP1 no superado); ayuda en —; perjudica en —.

**3. ¿Se cumplen las tres predicciones del principio de funcionamiento?**

P1 · la ganancia del tejido crece con la autocorrelación espacial: **no demostrada** (Spearman ganancia~coherencia de las vecinas: ρ = -0.19 [-0.52, 0.20] (n = 25 células reservadas); corrección predicha por las vecinas frente a la aprendida: ρ = 0.10 [-0.05, 0.25]; tejido frente a placebo (día 1): +0.1 % [-1.4, +1.9]). P2 · la ganancia es máxima con pocos datos y tiende a cero con muchos: **no (refutada)** (Spearman ganancia media~días desde el nacimiento: ρ = 0.66 [0.39, 0.83]; ganancia~nº de dispositivos de la célula: ρ = -0.01 [-0.44, 0.39]). P3 · un fallo rompe el patrón espacial; un cambio real lo desplaza de forma coherente: **sí** (AUC del I de Moran local (cambio > fallo): 0.66 [0.58, 0.74]; I medio: fallo -0.23, cambio 0.91 (60 fallos, 120 células con cambio)).

**4. ¿Qué experimento es la evidencia más convincente, a favor o en contra?**

El arranque en frío de células reservadas con placebo de enlaces permutados (notebook 05): compara el tejido real con el mismo mecanismo apuntando a células al azar, sobre células que no intervinieron en ninguna selección. Tejido real frente a placebo con los mismos pesos y enlaces a células al azar: arranque_frio_semana_mae24: +0.1 % [-0.2, +0.4]; arranque_frio_dia1_mae24: +0.1 % [-1.4, +1.9]. La incertidumbre se calcula sobre células o eventos, nunca sobre lecturas. I de Moran de las correcciones con pesos anatómicos: 0.046 (p = 0.119). Junto a él, la comparación con la persistencia: Arranque en frío a +24 h, mejora del tejido frente a cada alternativa: celula_mas_cercana +0.1 % [-0.4, +0.7]; placebo_permutado +0.1 % [-0.2, +0.4]; persistencia -2.9 % [-4.0, -1.8]; climatologia +33.4 % [+27.7, +38.9]; media_vecinos +12.3 % [+8.0, +16.8]. MAE a +24 h en el periodo estable (°C): fedprox 2.530; fedavg 2.533; cfl 2.533; hierfl 2.533; persistencia 2.536; coi_estatica 2.555.

**5. ¿Qué explicación alternativa podría invalidar la conclusión y qué control la descarta?**

(1) El beneficio viene de una fuga entre células o periodos de entrenamiento y de evaluación: no se sostiene — ninguna. (2) CelLIA recibió más ajuste, más parámetros o más comunicación que las líneas base: parcialmente válida — las decisiones de diseño se declaran como selección adicional; el veredicto de comunicación distingue tráfico por dispositivo y total; ver la tabla de recursos igualados. (3) Una alternativa trivial (persistencia, media de vecinos, climatología, célula más cercana) da lo mismo: válida — RESULTADO PRINCIPAL: a +24 h la persistencia del último valor iguala o supera a todos los métodos aprendidos; las comparaciones entre métodos federados se hacen sobre un margen muy estrecho. (4) Depende de una resolución H3, un umbral o unas semillas elegidos a posteriori: no se sostiene — el signo del efecto no cambia dentro del rango explorado. (5) Es un artefacto de los fallos inyectados, más fáciles que los reales: válida — la detección medida con fallos inyectados sobrestima la de anomalías reales de magnitud comparable; se informa de ambas. (6) Refleja la autocorrelación temporal de las series y no la organización espacial: válida — el tejido no supera al placebo: lo que aporta es un promedio regional, no la vecindad. (7) Solo aparece en esta región, esta variable o esta red: válida — no puede descartarse con estos datos: el alcance de toda afirmación se limita a temperatura en esta región; hace falta repetir en otra región y con otra variable. (8) El presupuesto se respeta solo porque no se cuenta el tráfico lateral: válida — el presupuesto por dispositivo se respeta, pero el tráfico total del sistema supera al de FedAvg: el veredicto de comunicación se da por separado para ambos. (9) No sobreviviría a las restricciones que el notebook ignora: memoria, energía, latencia y red real: válida (no evaluable aquí) — nada de esto se afirma: ver la lista de lo no evaluado.

**6. ¿Se respeta el presupuesto de comunicación de FedAvg contando también el tráfico lateral?**

Por dispositivo: 0.935 × FedAvg (se respeta). Contando todo el tráfico entre capas y el lateral: 2.550 × FedAvg (NO se respeta). Fracción lateral: 1.3 %. La aspiración de −20 % de la memoria no se alcanza.

**7. ¿Dónde deja de funcionar: con qué densidad de dispositivos, qué autocorrelación espacial, qué tipo de fallo?**

Detección por magnitud del desplazamiento: 0.5 °C → 0 %, 1 °C → 0 %, 2 °C → 4 %, 4 °C → 17 %, 8 °C → 54 %; deriva: 0.5 °C → 0 %, 1 °C → 0 %, 2 °C → 0 %, 4 °C → 8 %, 8 °C → 38 %; atascado: 58 %. Autocorrelación espacial de las correcciones: I de Moran 0.046 (p = 0.119), dispersión de la corrección entre células 0.232 °C. Densidad: las células de un solo dispositivo (162 de 406) solo generan alertas; los huecos no se aíslan.

**8. ¿Qué parte del resultado depende de esta región y de estas redes?**

precisión frente a FedAvg: mitad de células más céntrica -0.2 % (n = 198), mitad periférica -0.9 % (n = 197); horizonte de +1 h: -1.9 % [-2.3, -1.6]. Una sola región (Stuttgart), una variable (temperatura) y, en la práctica, una red de bajo coste con 9 estaciones de referencia; PM2.5 solo de forma descriptiva. no puede descartarse con estos datos: el alcance de toda afirmación se limita a temperatura en esta región; hace falta repetir en otra región y con otra variable

**9. ¿Podría otro grupo reproducir los resultados solo con los notebooks?**

Sí, con acceso a internet: los notebooks descargan los datos públicos, fijan semillas y calendarios y escriben todas las tablas y figuras; el entorno está en `requirements.txt`. La cadena completa se ha ejecutado desde cero sin intervención. Riesgo: el archivo de Sensor.Community puede cambiar o cortar conexiones; los originales descargados quedan en `data/raw`.

**10. ¿Qué queda sin resolver y qué no puede responderse sin hardware ni red real?**

Sin resolver: si con una tarea con más margen sobre la persistencia (ventanas más largas, variables exógenas, otras variables) la organización aporta más; si los órganos dinámicos son estables a escala mayor; el desaprendizaje cuando el daño es apreciable. Sin hardware ni red: Energía por inferencia y por actualización; Latencia de inferencia, de ronda y de delegación; Memoria real en microcontrolador (RAM de entrenamiento incluida); Conversión a runtimes embebidos y pérdida real de cuantización; Red real: pérdidas a ráfagas, particiones, reordenación, ancho de banda; Firma, sellado de tiempo y cifrado de artefactos; Privacidad diferencial y agregación segura; Ataques de inferencia de pertenencia y fuga de los resúmenes diarios.

## 6. Enmiendas al protocolo y experimentos descartados

- Enmienda 1 (2026-11-26T10:02:21): tarea.principal: las entradas temporales pasan de «hora y día del año» a «hora del día» (modelo.n_tiempo: 4 → 2). Motivo: Detectado al depurar la cadena en la escala dev, antes de cualquier ejecución de evaluación en la escala mínima: con un solo año de datos, las variables de día del año no pueden aprenderse y el modelo base extrapola fuera del intervalo visto (MAE a +24 h de más de 10 °C al cambiar de mes). Afecta por igual a todos los métodos. En la misma depuración se ampliaron hacia arriba las tasas de aprendizaje de la rejilla común de ajuste (bloque no registrado), porque con las iniciales ningún método alcanzaba a la persistencia.
- Enmienda 2 (2026-11-27T01:15:55): Versión 2 EXPLORATORIA (escala minimo_v2). No sustituye a la v1, que sigue siendo el resultado confirmatorio.. Motivo: Mejoras diseñadas DESPUÉS de ver los resultados de la v1 en la escala mínima, por eso se evalúan con semillas y calendarios nuevos (base 2000, ajuste 177) y toda selección sigue haciéndose en el periodo estable. Cambios: (a) defectos: filtro de región por posición mediana; ajuste en dos etapas, porque la rejilla de la v1 no cruzaba la tasa de aprendizaje con el parámetro propio y nunca probó lr=2 con agregación diaria en los métodos jerárquicos (CelLIA heredaba ese ajuste); hilos de las bibliotecas numéricas limitados en los trabajadores. (b) diseño: corrección local por agrupamiento parcial explícito en lugar de SGD; aislamiento solo con dos señales persistentes; delegación en el órgano; sinapsis con validación del 30 %, sin margen y poda más lenta. Los cambios (b) son posteriores a ver los resultados y pueden estar sesgados a favor de CelLIA: sus resultados se leen como exploratorios.

|   notebook | experimento                                                   | motivo                                                                                                                                                        |
|-----------:|:--------------------------------------------------------------|:--------------------------------------------------------------------------------------------------------------------------------------------------------------|
|          4 | aportación de dispositivos que solo infieren (prototipos)     | CP1 no superado: el error de la célula no baja de forma significativa o el de los entrenables sube                                                            |
|          5 | premisa del tejido                                            | las correcciones de células vecinas no muestran autocorrelación espacial significativa en el periodo estable; se sigue midiendo, pero la premisa no se cumple |
|          6 | CoI-FL (coifl_hdbscan) frente a la mejor línea base (fedprox) | CP2 no superado: mejora -0.43 % [-0.70, -0.17] en células no IID                                                                                              |
|          8 | control inmunitario frente a agregación robusta               | CP3 no superado                                                                                                                                               |

## 7. Figuras

- `figures/minimo_v2/fig1_veredicto.pdf`
- `figures/minimo_v2/fig2_arranque_tejido.pdf`
- `figures/minimo_v2/fig3_coifl_bytes.pdf`
- `figures/minimo_v2/fig4_fallo_cambio.pdf`
- `figures/minimo_v2/fig5_ablaciones.pdf`

Anexo: figuras `anexo_*` de los notebooks 03, 04, 05, 07 y 09.