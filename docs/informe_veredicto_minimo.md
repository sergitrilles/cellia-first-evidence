# Informe de veredicto · prueba inicial de CelLIA en notebooks · escala `minimo`

Recorte 2018-10-01 → 2019-09-30 (estable hasta 2019-03-31); 865 dispositivos de temperatura en 426 células (25 reservadas); 10 semillas emparejadas con 10 calendarios de perturbación. Tarea: temperatura propia a +1 h y +24 h. Todos los métodos comparten modelo compacto (794 parámetros), particiones, presupuesto de ajuste y bytes por dispositivo y día.

> No hay veredicto global por mayoría. Cada indicador y cada mecanismo llevan el suyo.

## 1. Resultado por indicador

| indicador                                                        | hipotesis   | linea_base_mas_exigente   |   n_unidades |   cellia |   linea_base |   mejora |   ic_inf |   ic_sup |   objetivo | veredicto             |
|:-----------------------------------------------------------------|:------------|:--------------------------|-------------:|---------:|-------------:|---------:|---------:|---------:|-----------:|:----------------------|
| Arranque en frío (MAE primera semana, +24 h)                     | H1          | coi_estatica              |           25 |   3.0928 |       3.0014 |  -0.0305 |  -0.0396 |  -0.0216 |       0.15 | perjudica             |
| Recuperación (días, definición literal, +24 h)                   | H1          | fedavg                    |           30 |   1.8    |       1.3333 |  -0.35   |  -1.3641 |   0.0211 |       0.25 | no concluyente        |
| Recuperación (días, frente a la gemela, +24 h)                   | H1          | coi_estatica              |           30 |   7.3    |       6.7667 |  -0.0788 |  -0.5206 |   0.2995 |       0.25 | no concluyente        |
| Recuperación (días, definición literal, +1 h)                    | H1          | fedavg                    |           30 |   9.1667 |       6.9333 |  -0.3221 |  -1.061  |   0.0476 |       0.25 | no concluyente        |
| Recuperación (días, frente a la gemela, +1 h)                    | H1          | coi_estatica              |           30 |  10.6    |      10.6    |   0      |  -0.0674 |   0.0496 |       0.25 | no concluyente        |
| Precisión (MAE +24 h, todas las células)                         | H2          | coi_estatica              |          390 |   3.0404 |       2.9085 |  -0.0453 |  -0.0579 |  -0.0373 |       0.1  | perjudica             |
| Precisión en células no IID (CoI-FL, notebook 06)                | H2          | fedavg                    |          122 |   2.8895 |       2.851  |  -0.0135 |  -0.0204 |  -0.0048 |       0.1  | perjudica             |
| Precisión en dispositivos de vida corta (CoI-FL, notebook 06)    | H2          | coi_estatica              |          314 |   3.0639 |       2.9915 |  -0.0242 |  -0.0288 |  -0.0194 |       0.1  | perjudica             |
| Transferencia (MAE del órgano con sinapsis frente a sin enlaces) | H2          | órgano sin enlaces        |           40 |   3.0107 |       3.0141 |   0.0011 |   0.0006 |   0.0018 |       0    | ganancia demostrada   |
| Contención de fallos (células sanas afectadas por fallo)         | H3          | sistema_recortada         |           80 |   0.3125 |       0.75   |   0.5833 |   0.2727 |   0.76   |       0.5  | beneficio demostrado  |
| Aislamiento falso (fracción diaria de células sanas aisladas)    | H3          | nan                       |          nan |   0.018  |     nan      | nan      |   0.0169 |   0.0192 |       0.05 | cumple el objetivo    |
| Comunicación por dispositivo (relativa a FedAvg)                 | H1, H2      | nan                       |          nan |   0.9074 |     nan      | nan      |   0.9037 |   0.9115 |       1    | cumple el objetivo    |
| Comunicación total con tráfico lateral (relativa a FedAvg)       | H1, H2      | nan                       |          nan |   1.2294 |     nan      | nan      |   1.2262 |   1.232  |       1    | no cumple el objetivo |
| Huella (kB de modelo + corrección)                               | H0          | nan                       |          nan |   3.1094 |     nan      | nan      |   0.7773 |   3.1094 |     256    | informativo           |

Detalle frente a cada línea base registrada:

- **Arranque en frío (MAE primera semana, +24 h)**: fedavg -2.6 % [-3.7, -1.4]; coi_estatica -3.0 % [-4.0, -2.2]
- **Recuperación (días, definición literal, +24 h)**: fedavg -35.0 % [-136.4, +2.1]; coi_estatica -31.7 % [-140.0, +4.9]
- **Recuperación (días, frente a la gemela, +24 h)**: fedavg -4.8 % [-49.3, +30.2]; coi_estatica -7.9 % [-52.1, +30.0]
- **Recuperación (días, definición literal, +1 h)**: fedavg -32.2 % [-106.1, +4.8]; coi_estatica -6.2 % [-29.0, +11.7]
- **Recuperación (días, frente a la gemela, +1 h)**: fedavg +1.2 % [-0.7, +3.9]; coi_estatica +0.0 % [-6.7, +5.0]
- **Precisión (MAE +24 h, todas las células)**: fedavg -4.5 % [-5.8, -3.7]; fedprox -4.2 % [-5.5, -3.2]; ifca -4.1 % [-5.4, -3.4]; cfl -4.3 % [-5.5, -3.5]; coi_estatica -4.5 % [-5.8, -3.7]
- **Precisión en células no IID (CoI-FL, notebook 06)**: fedavg -1.3 % [-2.0, -0.5]; fedprox +0.6 % [-0.9, +2.4]; ifca -1.1 % [-1.6, -0.5]; cfl -1.1 % [-1.8, -0.4]; coi_estatica -1.3 % [-2.0, -0.5]
- **Precisión en dispositivos de vida corta (CoI-FL, notebook 06)**: fedavg -2.1 % [-2.6, -1.6]; fedprox -1.9 % [-2.9, -0.8]; ifca -2.4 % [-2.8, -1.9]; cfl -2.0 % [-2.5, -1.6]; coi_estatica -2.4 % [-2.9, -1.9]
- **Transferencia (MAE del órgano con sinapsis frente a sin enlaces)**: objetivo de la memoria: sin pérdida, con ganancia en órganos afines
- **Contención de fallos (células sanas afectadas por fallo)**: sistema_mediana +69.1 % [+48.4, +82.6]; sistema_recortada +58.3 % [+27.3, +76.0]
- **Aislamiento falso (fracción diaria de células sanas aisladas)**: fracción diaria de células sanas aisladas; IC sobre días
- **Comunicación por dispositivo (relativa a FedAvg)**: bytes por dispositivo y día relativos a FedAvg (mín–máx entre semillas)
- **Comunicación total con tráfico lateral (relativa a FedAvg)**: todo el tráfico (dispositivo, célula, órgano, lateral) por dispositivo y día, relativo a FedAvg
- **Huella (kB de modelo + corrección)**: modelo 794 + corrección 2 parámetros; float32 (int8 en ic_inf); memoria real en MCU no evaluada

## 2. Puntos de control

- **CP1**: superado — variante: prototipos; mejora_celula: {'0.25': 0.00031, '0.5': 0.00047, '0.75': 0.00039}; ic_inf: {'0.25': 0.00024, '0.5': 0.00039, '0.75': 0.0003}; ic_sup: {'0.25': 0.00038, '0.5': 0.00056, '0.75': 0.00048}; entrenables_empeoran: False; relevancia_practica: False
- **CP2**: NO superado — variante: coifl_stdbscan; mejor_linea_base_no_iid: fedavg; mejora_no_iid: -0.013498132705251686; ic_inf: -0.02041992609724122; ic_sup: -0.004822068028432328; veredicto_no_iid: perjudica; mejor_linea_base_todas: coi_estatica; mejora_todas: -0.02138961881007906; ic_inf_todas: -0.023881066410051645; ic_sup_todas: -0.01842042966115046; bytes_relativos: 0.9958327212068695. si no se supera, los órganos vuelven a las comunidades estáticas con agregación por datos y se anota
- **CP3**: superado — mejora_vs_mediana: 0.6296296296296297; mejora_vs_recortada: 0.6153846153846154; aislamiento_falso: 0.017874481520214893; hay_danio_que_contener: True; auc_p3: 0.5873819163292847

## 3. Las tres predicciones del principio de funcionamiento

| prediccion                                                                            | evidencia                                                                                                                                                                                                                                  | se_cumple     |
|:--------------------------------------------------------------------------------------|:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:--------------|
| P1 · la ganancia del tejido crece con la autocorrelación espacial                     | Spearman ganancia~coherencia de las vecinas: ρ = -0.07 [-0.42, 0.30] (n = 25 células reservadas); corrección predicha por las vecinas frente a la aprendida: ρ = -0.03 [-0.15, 0.10]; tejido frente a placebo (día 1): -0.6 % [-1.6, +0.4] | no demostrada |
| P2 · la ganancia es máxima con pocos datos y tiende a cero con muchos                 | Spearman ganancia media~días desde el nacimiento: ρ = -0.18 [-0.71, 0.33]; ganancia~nº de dispositivos de la célula: ρ = 0.20 [-0.21, 0.56]                                                                                                | no demostrada |
| P3 · un fallo rompe el patrón espacial; un cambio real lo desplaza de forma coherente | AUC del I de Moran local (cambio > fallo): 0.59 [0.50, 0.68]; I medio: fallo -0.15, cambio 0.27 (60 fallos, 120 células con cambio)                                                                                                        | no demostrada |

## 4. Resultado por mecanismo y recomendación

| mecanismo                                    | ayuda_en                     | perjudica_en                                          | frente_a_version_ingenua                                                                               | recomendacion                                                                                                                       |
|:---------------------------------------------|:-----------------------------|:------------------------------------------------------|:-------------------------------------------------------------------------------------------------------|:------------------------------------------------------------------------------------------------------------------------------------|
| Tejido (sinapsis anatómicas)                 | —                            | —                                                     | la ingenua es mejor                                                                                    | retirar del plan o replantear (sin efecto distinguible)                                                                             |
| Correcciones locales                         | exceso_cambio_10d (+3.4 %)   | precision_mae24 (-1.5 %), precision_mae1 (-1.1 %)     | no aplica                                                                                              | simplificar o replantear (ayuda en unos indicadores y perjudica en otros)                                                           |
| Ponderación por persistencia                 | —                            | —                                                     | equivalentes                                                                                           | retirar del plan o replantear (sin efecto distinguible)                                                                             |
| Sinapsis funcionales                         | exceso_cambio_10d (+6.5 %)   | —                                                     | la completa es mejor                                                                                   | mantener                                                                                                                            |
| Control inmunitario                          | danio_celda_fallo (+113.0 %) | precision_mae1 (-3.2 %), aislamiento_falso (-100.0 %) | la completa es mejor                                                                                   | simplificar o replantear (ayuda en unos indicadores y perjudica en otros)                                                           |
| Órganos dinámicos (HDBSCAN / ST-DBSCAN)      | —                            | —                                                     | ver «órganos → comunidades estáticas»: equivalentes, la ingenua es mejor, la versión completa es mejor | simplificar: comunidades estáticas (CP2 no superado)                                                                                |
| Aportación de dispositivos que solo infieren | —                            | —                                                     | no aplica                                                                                              | simplificar: CP1 se supera por un efecto distinguible de cero pero menor del 1 %; servirlos por réplica o inferencia delegada basta |

## 5. Criterio final

**1. ¿Aporta CelLIA un beneficio medible frente a la mejor línea base, en qué indicadores y de qué tamaño?**

Con IC que excluye el cero a favor: Contención de fallos (células sanas afectadas por fallo). En contra: Arranque en frío (MAE primera semana, +24 h); Precisión (MAE +24 h, todas las células); Precisión en células no IID (CoI-FL, notebook 06); Precisión en dispositivos de vida corta (CoI-FL, notebook 06). Arranque en frío: -3.0 % [-4.0, -2.2] frente a coi_estatica → **perjudica**. Recuperación (literal): -35.0 % [-136.4, +2.1] frente a fedavg → **no concluyente**. Precisión: -4.5 % [-5.8, -3.7] frente a coi_estatica → **perjudica**. Contención: +58.3 % [+27.3, +76.0] frente a sistema_recortada → **beneficio demostrado**.

**2. ¿Qué mecanismos explican ese beneficio y cuáles no aportan nada?**

Tejido (sinapsis anatómicas): retirar del plan o replantear (sin efecto distinguible); ayuda en —; perjudica en —. Correcciones locales: simplificar o replantear (ayuda en unos indicadores y perjudica en otros); ayuda en exceso_cambio_10d (+3.4 %); perjudica en precision_mae24 (-1.5 %), precision_mae1 (-1.1 %). Ponderación por persistencia: retirar del plan o replantear (sin efecto distinguible); ayuda en —; perjudica en —. Sinapsis funcionales: mantener; ayuda en exceso_cambio_10d (+6.5 %); perjudica en —. Control inmunitario: simplificar o replantear (ayuda en unos indicadores y perjudica en otros); ayuda en danio_celda_fallo (+113.0 %); perjudica en precision_mae1 (-3.2 %), aislamiento_falso (-100.0 %). Órganos dinámicos (HDBSCAN / ST-DBSCAN): simplificar: comunidades estáticas (CP2 no superado); ayuda en —; perjudica en —. Aportación de dispositivos que solo infieren: simplificar: CP1 se supera por un efecto distinguible de cero pero menor del 1 %; servirlos por réplica o inferencia delegada basta; ayuda en —; perjudica en —.

**3. ¿Se cumplen las tres predicciones del principio de funcionamiento?**

P1 · la ganancia del tejido crece con la autocorrelación espacial: **no demostrada** (Spearman ganancia~coherencia de las vecinas: ρ = -0.07 [-0.42, 0.30] (n = 25 células reservadas); corrección predicha por las vecinas frente a la aprendida: ρ = -0.03 [-0.15, 0.10]; tejido frente a placebo (día 1): -0.6 % [-1.6, +0.4]). P2 · la ganancia es máxima con pocos datos y tiende a cero con muchos: **no demostrada** (Spearman ganancia media~días desde el nacimiento: ρ = -0.18 [-0.71, 0.33]; ganancia~nº de dispositivos de la célula: ρ = 0.20 [-0.21, 0.56]). P3 · un fallo rompe el patrón espacial; un cambio real lo desplaza de forma coherente: **no demostrada** (AUC del I de Moran local (cambio > fallo): 0.59 [0.50, 0.68]; I medio: fallo -0.15, cambio 0.27 (60 fallos, 120 células con cambio)).

**4. ¿Qué experimento es la evidencia más convincente, a favor o en contra?**

El arranque en frío de células reservadas con placebo de enlaces permutados (notebook 05): compara el tejido real con el mismo mecanismo apuntando a células al azar, sobre células que no intervinieron en ninguna selección. Tejido real frente a placebo con los mismos pesos y enlaces a células al azar: arranque_frio_semana_mae24: -0.1 % [-0.3, +0.0]; arranque_frio_dia1_mae24: -0.6 % [-1.6, +0.4]. La incertidumbre se calcula sobre células o eventos, nunca sobre lecturas. I de Moran de las correcciones con pesos anatómicos: -0.018 (p = 0.615). Junto a él, la comparación con la persistencia: Arranque en frío a +24 h, mejora del tejido frente a cada alternativa: celula_mas_cercana +1.0 % [+0.7, +1.3]; placebo_permutado -0.1 % [-0.3, +0.0]; persistencia -4.6 % [-5.6, -3.7]; climatologia +30.6 % [+26.2, +34.7]; media_vecinos +9.7 % [+5.5, +13.7]. MAE a +24 h en el periodo estable (°C): coi_estatica 2.527; persistencia 2.537; fedavg 2.557; ifca 2.560; cfl 2.561; modelo base (lineal) 2.567.

**5. ¿Qué explicación alternativa podría invalidar la conclusión y qué control la descarta?**

(1) El beneficio viene de una fuga entre células o periodos de entrenamiento y de evaluación: no se sostiene — ninguna. (2) CelLIA recibió más ajuste, más parámetros o más comunicación que las líneas base: parcialmente válida — las decisiones de diseño se declaran como selección adicional; el veredicto de comunicación distingue tráfico por dispositivo y total; ver la tabla de recursos igualados. (3) Una alternativa trivial (persistencia, media de vecinos, climatología, célula más cercana) da lo mismo: válida — RESULTADO PRINCIPAL: a +24 h la persistencia del último valor iguala o supera a todos los métodos aprendidos; las comparaciones entre métodos federados se hacen sobre un margen muy estrecho. (4) Depende de una resolución H3, un umbral o unas semillas elegidos a posteriori: no se sostiene — el signo del efecto no cambia dentro del rango explorado. (5) Es un artefacto de los fallos inyectados, más fáciles que los reales: válida — la detección medida con fallos inyectados sobrestima la de anomalías reales de magnitud comparable; se informa de ambas. (6) Refleja la autocorrelación temporal de las series y no la organización espacial: válida — el tejido no supera al placebo: lo que aporta es un promedio regional, no la vecindad. (7) Solo aparece en esta región, esta variable o esta red: válida — no puede descartarse con estos datos: el alcance de toda afirmación se limita a temperatura en esta región; hace falta repetir en otra región y con otra variable. (8) El presupuesto se respeta solo porque no se cuenta el tráfico lateral: válida — el presupuesto por dispositivo se respeta, pero el tráfico total del sistema supera al de FedAvg: el veredicto de comunicación se da por separado para ambos. (9) No sobreviviría a las restricciones que el notebook ignora: memoria, energía, latencia y red real: válida (no evaluable aquí) — nada de esto se afirma: ver la lista de lo no evaluado.

**6. ¿Se respeta el presupuesto de comunicación de FedAvg contando también el tráfico lateral?**

Por dispositivo: 0.907 × FedAvg (se respeta). Contando todo el tráfico entre capas y el lateral: 1.229 × FedAvg (NO se respeta). Fracción lateral: 1.2 %. La aspiración de −20 % de la memoria no se alcanza.

**7. ¿Dónde deja de funcionar: con qué densidad de dispositivos, qué autocorrelación espacial, qué tipo de fallo?**

Detección por magnitud del desplazamiento: 0.5 °C → 0 %, 1 °C → 0 %, 2 °C → 0 %, 4 °C → 12 %, 8 °C → 46 %; deriva: 0.5 °C → 0 %, 1 °C → 0 %, 2 °C → 0 %, 4 °C → 0 %, 8 °C → 38 %; atascado: 62 %. Autocorrelación espacial de las correcciones: I de Moran -0.018 (p = 0.615), dispersión de la corrección entre células 0.319 °C. Densidad: las células de un solo dispositivo (166 de 401) solo generan alertas; los huecos no se aíslan.

**8. ¿Qué parte del resultado depende de esta región y de estas redes?**

precisión frente a FedAvg: mitad de células más céntrica -4.3 % (n = 195), mitad periférica -4.7 % (n = 195); horizonte de +1 h: -14.1 % [-18.3, -11.5]. Una sola región (Stuttgart), una variable (temperatura) y, en la práctica, una red de bajo coste con 9 estaciones de referencia; PM2.5 solo de forma descriptiva. no puede descartarse con estos datos: el alcance de toda afirmación se limita a temperatura en esta región; hace falta repetir en otra región y con otra variable

**9. ¿Podría otro grupo reproducir los resultados solo con los notebooks?**

Sí, con acceso a internet: los notebooks descargan los datos públicos, fijan semillas y calendarios y escriben todas las tablas y figuras; el entorno está en `requirements.txt`. La cadena completa se ha ejecutado desde cero sin intervención. Riesgo: el archivo de Sensor.Community puede cambiar o cortar conexiones; los originales descargados quedan en `data/raw`.

**10. ¿Qué queda sin resolver y qué no puede responderse sin hardware ni red real?**

Sin resolver: si con una tarea con más margen sobre la persistencia (ventanas más largas, variables exógenas, otras variables) la organización aporta más; si los órganos dinámicos son estables a escala mayor; el desaprendizaje cuando el daño es apreciable. Sin hardware ni red: Energía por inferencia y por actualización; Latencia de inferencia, de ronda y de delegación; Memoria real en microcontrolador (RAM de entrenamiento incluida); Conversión a runtimes embebidos y pérdida real de cuantización; Red real: pérdidas a ráfagas, particiones, reordenación, ancho de banda; Firma, sellado de tiempo y cifrado de artefactos; Privacidad diferencial y agregación segura; Ataques de inferencia de pertenencia y fuga de los resúmenes diarios.

## 6. Enmiendas al protocolo y experimentos descartados

- Enmienda 1 (2026-11-26T10:02:21): tarea.principal: las entradas temporales pasan de «hora y día del año» a «hora del día» (modelo.n_tiempo: 4 → 2). Motivo: Detectado al depurar la cadena en la escala dev, antes de cualquier ejecución de evaluación en la escala mínima: con un solo año de datos, las variables de día del año no pueden aprenderse y el modelo base extrapola fuera del intervalo visto (MAE a +24 h de más de 10 °C al cambiar de mes). Afecta por igual a todos los métodos. En la misma depuración se ampliaron hacia arriba las tasas de aprendizaje de la rejilla común de ajuste (bloque no registrado), porque con las iniciales ningún método alcanzaba a la persistencia.

|   notebook | experimento                                                             | motivo                                                                                                                                                        |
|-----------:|:------------------------------------------------------------------------|:--------------------------------------------------------------------------------------------------------------------------------------------------------------|
|          6 | CoI-FL (coifl_hdbscan) frente a la mejor línea base (fedavg)            | CP2 no superado: mejora -1.16 % [-1.94, -0.50] en células no IID                                                                                              |
|          8 | control inmunitario frente a agregación robusta                         | CP3 no superado: los fallos inyectados apenas elevan el error de las células sanas con ningún método, no hay propagación que contener                         |
|          3 | corrección local (desplazamiento) frente a no corregir, periodo estable | no mejora al modelo comunitario: -1.40 % [-1.54, -1.27]; se mantiene la más pequeña como soporte del tejido y se vuelve a medir en las ablaciones             |
|          5 | premisa del tejido                                                      | las correcciones de células vecinas no muestran autocorrelación espacial significativa en el periodo estable; se sigue midiendo, pero la premisa no se cumple |
|          6 | CoI-FL (coifl_stdbscan) frente a la mejor línea base (fedavg)           | CP2 no superado: mejora -1.35 % [-2.04, -0.48] en células no IID                                                                                              |

## 7. Figuras

- `figures/minimo/fig1_veredicto.pdf`
- `figures/minimo/fig2_arranque_tejido.pdf`
- `figures/minimo/fig3_coifl_bytes.pdf`
- `figures/minimo/fig4_fallo_cambio.pdf`
- `figures/minimo/fig5_ablaciones.pdf`

Anexo: figuras `anexo_*` de los notebooks 03, 04, 05, 07 y 09.