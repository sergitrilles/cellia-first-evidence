# Informe de veredicto · prueba inicial de CelLIA en notebooks · escala `dev_v2`

> **VERSIÓN 2 EXPLORATORIA** (enmienda 2): mejoras diseñadas tras ver la v1, evaluadas con semillas y calendarios nuevos. El resultado confirmatorio es el de la escala `minimo`.

Recorte 2019-01-01 → 2019-04-30 (estable hasta 2019-03-10); 160 dispositivos de temperatura en 91 células (24 reservadas); 2 semillas emparejadas con 2 calendarios de perturbación. Tarea: temperatura propia a +1 h y +24 h. Todos los métodos comparten modelo compacto (794 parámetros), particiones, presupuesto de ajuste y bytes por dispositivo y día.

> No hay veredicto global por mayoría. Cada indicador y cada mecanismo llevan el suyo.

## 1. Resultado por indicador

| indicador                                                        | hipotesis   | linea_base_mas_exigente   |   n_unidades |   cellia |   linea_base |   mejora |   ic_inf |   ic_sup |   objetivo | veredicto                                         |
|:-----------------------------------------------------------------|:------------|:--------------------------|-------------:|---------:|-------------:|---------:|---------:|---------:|-----------:|:--------------------------------------------------|
| Arranque en frío (MAE primera semana, +24 h)                     | H1          | coi_estatica              |           24 |   2.9405 |       2.971  |   0.0103 |  -0.0018 |   0.0225 |       0.15 | no concluyente                                    |
| Recuperación (días, definición literal, +24 h)                   | H1          | fedavg                    |            6 |   0.3333 |       0.3333 |   0      |   0      |   0      |       0.25 | no medible (la línea base se recupera en < 1 día) |
| Recuperación (días, frente a la gemela, +24 h)                   | H1          | fedavg                    |            6 |  10      |       5.8333 |  -0.7143 |  -5      |   0      |       0.25 | no concluyente                                    |
| Recuperación (días, definición literal, +1 h)                    | H1          | fedavg                    |            6 |   3.5    |       2      |  -0.75   |  -2      |   0      |       0.25 | no concluyente                                    |
| Recuperación (días, frente a la gemela, +1 h)                    | H1          | coi_estatica              |            6 |   8.5    |       7.6667 |  -0.1087 |  -0.625  |   0      |       0.25 | no concluyente                                    |
| Precisión (MAE +24 h, todas las células)                         | H2          | fedavg                    |           67 |   2.8031 |       2.803  |  -0      |  -0.0049 |   0.0046 |       0.1  | no concluyente                                    |
| Precisión en células no IID (CoI-FL, notebook 06)                | H2          | fedavg                    |           23 |   2.7249 |       2.7441 |   0.007  |  -0.0005 |   0.0168 |       0.1  | no concluyente                                    |
| Precisión en dispositivos de vida corta (CoI-FL, notebook 06)    | H2          | ifca                      |            3 |   2.7742 |       2.67   |  -0.039  |  -0.0837 |   0.0043 |       0.1  | no concluyente                                    |
| Transferencia (MAE del órgano con sinapsis frente a sin enlaces) | H2          | órgano sin enlaces        |            6 |   2.8102 |       2.8059 |  -0.0015 |  -0.0129 |   0.0095 |       0    | sin pérdida ni ganancia distinguibles             |
| Contención de fallos (células sanas afectadas por fallo)         | H3          | sistema_recortada         |           16 |   1.0625 |       0.625  |  -0.7    |  -2.6    |   0      |       0.5  | no concluyente                                    |
| Comunicación por dispositivo (relativa a FedAvg)                 | H1, H2      | nan                       |          nan |   0.9905 |     nan      | nan      |   0.988  |   0.993  |       1    | cumple el objetivo                                |
| Comunicación total con tráfico lateral (relativa a FedAvg)       | H1, H2      | nan                       |          nan |   2.5612 |     nan      | nan      |   2.5479 |   2.5746 |       1    | no cumple el objetivo                             |
| Huella (kB de modelo + corrección)                               | H0          | nan                       |          nan |   3.1094 |     nan      | nan      |   0.7773 |   3.1094 |     256    | informativo                                       |

Detalle frente a cada línea base registrada:

- **Arranque en frío (MAE primera semana, +24 h)**: fedavg +2.1 % [+0.2, +4.1]; coi_estatica +1.0 % [-0.2, +2.3]
- **Recuperación (días, definición literal, +24 h)**: fedavg +0.0 % [+0.0, +0.0]; coi_estatica +0.0 % [+0.0, +0.0]
- **Recuperación (días, frente a la gemela, +24 h)**: fedavg -71.4 % [-500.0, +0.0]; coi_estatica -5.3 % [-15.4, +100.0]
- **Recuperación (días, definición literal, +1 h)**: fedavg -75.0 % [-200.0, +0.0]; coi_estatica -75.0 % [-200.0, +0.0]
- **Recuperación (días, frente a la gemela, +1 h)**: fedavg -6.2 % [-122.2, +46.7]; coi_estatica -10.9 % [-62.5, +0.0]
- **Precisión (MAE +24 h, todas las células)**: fedavg -0.0 % [-0.5, +0.5]; fedprox +0.5 % [+0.0, +1.0]; ifca +2.0 % [+1.2, +2.7]; cfl -0.0 % [-0.5, +0.5]; coi_estatica +0.3 % [-0.2, +0.8]
- **Precisión en células no IID (CoI-FL, notebook 06)**: fedavg +0.7 % [-0.1, +1.7]; fedprox +1.4 % [+0.6, +2.5]; ifca +1.1 % [+0.0, +2.2]; cfl +0.7 % [-0.1, +1.7]; coi_estatica +0.9 % [+0.1, +2.1]
- **Precisión en dispositivos de vida corta (CoI-FL, notebook 06)**: fedavg -0.2 % [-0.5, +0.1]; fedprox -0.4 % [-0.9, +0.1]; ifca -3.9 % [-8.4, +0.4]; cfl -0.2 % [-0.5, +0.1]; coi_estatica +0.6 % [-0.9, +3.0]
- **Transferencia (MAE del órgano con sinapsis frente a sin enlaces)**: objetivo de la memoria: sin pérdida, con ganancia en órganos afines
- **Contención de fallos (células sanas afectadas por fallo)**: sistema_mediana +37.0 % [+16.7, +55.2]; sistema_recortada -70.0 % [-260.0, +0.0]
- **Comunicación por dispositivo (relativa a FedAvg)**: bytes por dispositivo y día relativos a FedAvg (mín–máx entre semillas)
- **Comunicación total con tráfico lateral (relativa a FedAvg)**: todo el tráfico (dispositivo, célula, órgano, lateral) por dispositivo y día, relativo a FedAvg
- **Huella (kB de modelo + corrección)**: modelo 794 + corrección 2 parámetros; float32 (int8 en ic_inf); memoria real en MCU no evaluada

## 2. Puntos de control

- **CP1**: NO superado — variante: prototipos; mejora_celula: {'0.25': 0.0, '0.5': 0.0, '0.75': 0.0}; ic_inf: {'0.25': 0.0, '0.5': 0.0, '0.75': 0.0}; ic_sup: {'0.25': 0.0, '0.5': 0.0, '0.75': 0.0}; entrenables_empeoran: False; relevancia_practica: False. si no se supera, los dispositivos que solo infieren quedan servidos por réplica o por el servicio de inferencia y no aportan a la corrección
- **CP2**: NO superado — variante: coifl_stdbscan; mejor_linea_base_no_iid: fedavg; mejora_no_iid: 0.0070012922635278585; ic_inf: -0.0005088349575136429; ic_sup: 0.016796119627188362; veredicto_no_iid: no concluyente; mejor_linea_base_todas: fedavg; mejora_todas: 0.0017127750112059248; ic_inf_todas: -0.0022431595315735514; ic_sup_todas: 0.005859094209907312; bytes_relativos: 0.9948748970812606. si no se supera, los órganos vuelven a las comunidades estáticas con agregación por datos y se anota
- **CP3**: NO superado — mejora_vs_mediana: -0.4545454545454546; mejora_vs_recortada: 0.30434782608695654; aislamiento_falso: 0.006581176503043065; hay_danio_que_contener: True; auc_p3: 0.42424242424242425. si no se supera, el aislamiento se limita a desviar la inferencia y alertar, y los órganos conservan agregación robusta (contingencia de la memoria)

## 3. Las tres predicciones del principio de funcionamiento

| prediccion                                                                            | evidencia                                                                                                                                                                                                                                 | se_cumple     |
|:--------------------------------------------------------------------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:--------------|
| P1 · la ganancia del tejido crece con la autocorrelación espacial                     | Spearman ganancia~coherencia de las vecinas: ρ = -0.16 [-0.56, 0.23] (n = 24 células reservadas); corrección predicha por las vecinas frente a la aprendida: ρ = 0.04 [-0.29, 0.37]; tejido frente a placebo (día 1): +3.4 % [-0.0, +7.4] | no demostrada |
| P2 · la ganancia es máxima con pocos datos y tiende a cero con muchos                 | Spearman ganancia media~días desde el nacimiento: ρ = -0.18 [-0.58, 0.24]; ganancia~nº de dispositivos de la célula: ρ = -0.17 [-0.59, 0.34]                                                                                              | no demostrada |
| P3 · un fallo rompe el patrón espacial; un cambio real lo desplaza de forma coherente | AUC del I de Moran local (cambio > fallo): 0.42 [0.23, 0.63]; I medio: fallo 0.77, cambio 0.03 (12 fallos, 24 células con cambio)                                                                                                         | no demostrada |

## 4. Resultado por mecanismo y recomendación

| mecanismo                                    | ayuda_en   | perjudica_en   | frente_a_version_ingenua                            | recomendacion                                                                        |
|:---------------------------------------------|:-----------|:---------------|:----------------------------------------------------|:-------------------------------------------------------------------------------------|
| Tejido (sinapsis anatómicas)                 | —          | —              | equivalentes                                        | retirar del plan o replantear (sin efecto distinguible)                              |
| Correcciones locales                         | —          | —              | no aplica                                           | retirar del plan o replantear (sin efecto distinguible)                              |
| Ponderación por persistencia                 | —          | —              | equivalentes                                        | retirar del plan o replantear (sin efecto distinguible)                              |
| Sinapsis funcionales                         | —          | —              | equivalentes                                        | retirar del plan o replantear (sin efecto distinguible)                              |
| Control inmunitario                          | —          | —              | equivalentes                                        | retirar del plan o replantear (sin efecto distinguible)                              |
| Órganos dinámicos (HDBSCAN / ST-DBSCAN)      | —          | —              | ver «órganos → comunidades estáticas»: equivalentes | simplificar: comunidades estáticas (CP2 no superado)                                 |
| Aportación de dispositivos que solo infieren | —          | —              | no aplica                                           | retirar la aportación; servirlos por réplica o inferencia delegada (CP1 no superado) |

## 5. Criterio final

**1. ¿Aporta CelLIA un beneficio medible frente a la mejor línea base, en qué indicadores y de qué tamaño?**

En ningún indicador de error el IC excluye el cero a favor de CelLIA frente a la línea base más exigente. Arranque en frío: +1.0 % [-0.2, +2.3] frente a coi_estatica → **no concluyente**. Recuperación (literal): +0.0 % [+0.0, +0.0] frente a fedavg → **no medible (la línea base se recupera en < 1 día)**. Precisión: -0.0 % [-0.5, +0.5] frente a fedavg → **no concluyente**. Contención: -70.0 % [-260.0, +0.0] frente a sistema_recortada → **no concluyente**.

**2. ¿Qué mecanismos explican ese beneficio y cuáles no aportan nada?**

Tejido (sinapsis anatómicas): retirar del plan o replantear (sin efecto distinguible); ayuda en —; perjudica en —. Correcciones locales: retirar del plan o replantear (sin efecto distinguible); ayuda en —; perjudica en —. Ponderación por persistencia: retirar del plan o replantear (sin efecto distinguible); ayuda en —; perjudica en —. Sinapsis funcionales: retirar del plan o replantear (sin efecto distinguible); ayuda en —; perjudica en —. Control inmunitario: retirar del plan o replantear (sin efecto distinguible); ayuda en —; perjudica en —. Órganos dinámicos (HDBSCAN / ST-DBSCAN): simplificar: comunidades estáticas (CP2 no superado); ayuda en —; perjudica en —. Aportación de dispositivos que solo infieren: retirar la aportación; servirlos por réplica o inferencia delegada (CP1 no superado); ayuda en —; perjudica en —.

**3. ¿Se cumplen las tres predicciones del principio de funcionamiento?**

P1 · la ganancia del tejido crece con la autocorrelación espacial: **no demostrada** (Spearman ganancia~coherencia de las vecinas: ρ = -0.16 [-0.56, 0.23] (n = 24 células reservadas); corrección predicha por las vecinas frente a la aprendida: ρ = 0.04 [-0.29, 0.37]; tejido frente a placebo (día 1): +3.4 % [-0.0, +7.4]). P2 · la ganancia es máxima con pocos datos y tiende a cero con muchos: **no demostrada** (Spearman ganancia media~días desde el nacimiento: ρ = -0.18 [-0.58, 0.24]; ganancia~nº de dispositivos de la célula: ρ = -0.17 [-0.59, 0.34]). P3 · un fallo rompe el patrón espacial; un cambio real lo desplaza de forma coherente: **no demostrada** (AUC del I de Moran local (cambio > fallo): 0.42 [0.23, 0.63]; I medio: fallo 0.77, cambio 0.03 (12 fallos, 24 células con cambio)).

**4. ¿Qué experimento es la evidencia más convincente, a favor o en contra?**

El arranque en frío de células reservadas con placebo de enlaces permutados (notebook 05): compara el tejido real con el mismo mecanismo apuntando a células al azar, sobre células que no intervinieron en ninguna selección. Tejido real frente a placebo con los mismos pesos y enlaces a células al azar: arranque_frio_semana_mae24: +0.4 % [-0.3, +1.1]; arranque_frio_dia1_mae24: +3.4 % [-0.0, +7.4]. La incertidumbre se calcula sobre células o eventos, nunca sobre lecturas. I de Moran de las correcciones con pesos anatómicos: -0.086 (p = 0.655). Junto a él, la comparación con la persistencia: Arranque en frío a +24 h, mejora del tejido frente a cada alternativa: celula_mas_cercana -0.1 % [-1.0, +0.8]; placebo_permutado +0.4 % [-0.3, +1.1]; persistencia -1.1 % [-2.9, +0.4]; climatologia +26.6 % [+20.1, +32.8]; media_vecinos +17.8 % [+13.3, +22.1]. MAE a +24 h en el periodo estable (°C): persistencia 2.393; cfl 2.419; fedavg 2.419; hierfl 2.419; fedprox 2.420; coi_estatica 2.428.

**5. ¿Qué explicación alternativa podría invalidar la conclusión y qué control la descarta?**

(1) El beneficio viene de una fuga entre células o periodos de entrenamiento y de evaluación: no se sostiene — ninguna. (2) CelLIA recibió más ajuste, más parámetros o más comunicación que las líneas base: parcialmente válida — las decisiones de diseño se declaran como selección adicional; el veredicto de comunicación distingue tráfico por dispositivo y total; ver la tabla de recursos igualados. (3) Una alternativa trivial (persistencia, media de vecinos, climatología, célula más cercana) da lo mismo: parcialmente válida — se informa la comparación con cada referencia trivial junto a cada indicador. (4) Depende de una resolución H3, un umbral o unas semillas elegidos a posteriori: válida — el signo del efecto cambia con la decisión de diseño: no cuenta como demostrado. (5) Es un artefacto de los fallos inyectados, más fáciles que los reales: parcialmente válida — se informa la curva detección–magnitud junto a las anomalías reales; los reales no tienen verdad de referencia. (6) Refleja la autocorrelación temporal de las series y no la organización espacial: válida — el tejido no supera al placebo: lo que aporta es un promedio regional, no la vecindad. (7) Solo aparece en esta región, esta variable o esta red: válida — no puede descartarse con estos datos: el alcance de toda afirmación se limita a temperatura en esta región; hace falta repetir en otra región y con otra variable. (8) El presupuesto se respeta solo porque no se cuenta el tráfico lateral: válida — el presupuesto por dispositivo se respeta, pero el tráfico total del sistema supera al de FedAvg: el veredicto de comunicación se da por separado para ambos. (9) No sobreviviría a las restricciones que el notebook ignora: memoria, energía, latencia y red real: válida (no evaluable aquí) — nada de esto se afirma: ver la lista de lo no evaluado.

**6. ¿Se respeta el presupuesto de comunicación de FedAvg contando también el tráfico lateral?**

Por dispositivo: 0.991 × FedAvg (se respeta). Contando todo el tráfico entre capas y el lateral: 2.561 × FedAvg (NO se respeta). Fracción lateral: 0.9 %. La aspiración de −20 % de la memoria no se alcanza.

**7. ¿Dónde deja de funcionar: con qué densidad de dispositivos, qué autocorrelación espacial, qué tipo de fallo?**

Detección por magnitud del desplazamiento: 0.5 °C → 6 %, 1 °C → 6 %, 2 °C → 12 %, 4 °C → 50 %, 8 °C → 81 %; deriva: 0.5 °C → 0 %, 1 °C → 0 %, 2 °C → 0 %, 4 °C → 31 %, 8 °C → 75 %; atascado: 94 %. Autocorrelación espacial de las correcciones: I de Moran -0.086 (p = 0.655), dispersión de la corrección entre células 0.220 °C. Densidad: las células de un solo dispositivo (53 de 67) solo generan alertas; los huecos no se aíslan.

**8. ¿Qué parte del resultado depende de esta región y de estas redes?**

precisión frente a FedAvg: mitad de células más céntrica +0.5 % (n = 34), mitad periférica -0.5 % (n = 33); horizonte de +1 h: -2.0 % [-2.7, -1.2]. Una sola región (Stuttgart), una variable (temperatura) y, en la práctica, una red de bajo coste con 9 estaciones de referencia; PM2.5 solo de forma descriptiva. no puede descartarse con estos datos: el alcance de toda afirmación se limita a temperatura en esta región; hace falta repetir en otra región y con otra variable

**9. ¿Podría otro grupo reproducir los resultados solo con los notebooks?**

Sí, con acceso a internet: los notebooks descargan los datos públicos, fijan semillas y calendarios y escriben todas las tablas y figuras; el entorno está en `requirements.txt`. La cadena completa se ha ejecutado desde cero sin intervención. Riesgo: el archivo de Sensor.Community puede cambiar o cortar conexiones; los originales descargados quedan en `data/raw`.

**10. ¿Qué queda sin resolver y qué no puede responderse sin hardware ni red real?**

Sin resolver: si con una tarea con más margen sobre la persistencia (ventanas más largas, variables exógenas, otras variables) la organización aporta más; si los órganos dinámicos son estables a escala mayor; el desaprendizaje cuando el daño es apreciable. Sin hardware ni red: Energía por inferencia y por actualización; Latencia de inferencia, de ronda y de delegación; Memoria real en microcontrolador (RAM de entrenamiento incluida); Conversión a runtimes embebidos y pérdida real de cuantización; Red real: pérdidas a ráfagas, particiones, reordenación, ancho de banda; Firma, sellado de tiempo y cifrado de artefactos; Privacidad diferencial y agregación segura; Ataques de inferencia de pertenencia y fuga de los resúmenes diarios.

## 6. Enmiendas al protocolo y experimentos descartados

- Enmienda 1 (2026-11-26T10:02:21): tarea.principal: las entradas temporales pasan de «hora y día del año» a «hora del día» (modelo.n_tiempo: 4 → 2). Motivo: Detectado al depurar la cadena en la escala dev, antes de cualquier ejecución de evaluación en la escala mínima: con un solo año de datos, las variables de día del año no pueden aprenderse y el modelo base extrapola fuera del intervalo visto (MAE a +24 h de más de 10 °C al cambiar de mes). Afecta por igual a todos los métodos. En la misma depuración se ampliaron hacia arriba las tasas de aprendizaje de la rejilla común de ajuste (bloque no registrado), porque con las iniciales ningún método alcanzaba a la persistencia.
- Enmienda 2 (2026-11-27T01:15:55): Versión 2 EXPLORATORIA (escala minimo_v2). No sustituye a la v1, que sigue siendo el resultado confirmatorio.. Motivo: Mejoras diseñadas DESPUÉS de ver los resultados de la v1 en la escala mínima, por eso se evalúan con semillas y calendarios nuevos (base 2000, ajuste 177) y toda selección sigue haciéndose en el periodo estable. Cambios: (a) defectos: filtro de región por posición mediana; ajuste en dos etapas, porque la rejilla de la v1 no cruzaba la tasa de aprendizaje con el parámetro propio y nunca probó lr=2 con agregación diaria en los métodos jerárquicos (CelLIA heredaba ese ajuste); hilos de las bibliotecas numéricas limitados en los trabajadores. (b) diseño: corrección local por agrupamiento parcial explícito en lugar de SGD; aislamiento solo con dos señales persistentes; delegación en el órgano; sinapsis con validación del 30 %, sin margen y poda más lenta. Los cambios (b) son posteriores a ver los resultados y pueden estar sesgados a favor de CelLIA: sus resultados se leen como exploratorios.

|   notebook | experimento                                                                   | motivo                                                                                                                                                        |
|-----------:|:------------------------------------------------------------------------------|:--------------------------------------------------------------------------------------------------------------------------------------------------------------|
|          3 | corrección local (agrupamiento parcial) frente a no corregir, periodo estable | no mejora al modelo comunitario: -0.02 % [-0.07, +0.03]; se mantiene la más pequeña como soporte del tejido y se vuelve a medir en las ablaciones             |
|          4 | aportación de dispositivos que solo infieren (prototipos)                     | CP1 no superado: el error de la célula no baja de forma significativa o el de los entrenables sube                                                            |
|          5 | premisa del tejido                                                            | las correcciones de células vecinas no muestran autocorrelación espacial significativa en el periodo estable; se sigue midiendo, pero la premisa no se cumple |
|          6 | CoI-FL (coifl_stdbscan) frente a la mejor línea base (fedavg)                 | CP2 no superado: mejora +0.70 % [-0.05, +1.68] en células no IID                                                                                              |
|          8 | control inmunitario frente a agregación robusta                               | CP3 no superado                                                                                                                                               |

## 7. Figuras

- `figures/dev_v2/fig1_veredicto.pdf`
- `figures/dev_v2/fig2_arranque_tejido.pdf`
- `figures/dev_v2/fig3_coifl_bytes.pdf`
- `figures/dev_v2/fig4_fallo_cambio.pdf`
- `figures/dev_v2/fig5_ablaciones.pdf`

Anexo: figuras `anexo_*` de los notebooks 03, 04, 05, 07 y 09.