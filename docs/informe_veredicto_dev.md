# Informe de veredicto · prueba inicial de CelLIA en notebooks · escala `dev`

Recorte 2019-01-01 → 2019-04-30 (estable hasta 2019-03-10); 160 dispositivos de temperatura en 90 células (24 reservadas); 2 semillas emparejadas con 2 calendarios de perturbación. Tarea: temperatura propia a +1 h y +24 h. Todos los métodos comparten modelo compacto (794 parámetros), particiones, presupuesto de ajuste y bytes por dispositivo y día.

> No hay veredicto global por mayoría. Cada indicador y cada mecanismo llevan el suyo.

## 1. Resultado por indicador

| indicador                                                        | hipotesis   | linea_base_mas_exigente   |   n_unidades |   cellia |   linea_base |   mejora |   ic_inf |   ic_sup |   objetivo | veredicto                                         |
|:-----------------------------------------------------------------|:------------|:--------------------------|-------------:|---------:|-------------:|---------:|---------:|---------:|-----------:|:--------------------------------------------------|
| Arranque en frío (MAE primera semana, +24 h)                     | H1          | fedavg                    |           24 |   3.0104 |       2.985  |  -0.0085 |  -0.0239 |   0.0072 |       0.15 | no concluyente                                    |
| Recuperación (días, definición literal, +24 h)                   | H1          | fedavg                    |            6 |   0      |       0.1667 |   1      |   1      |   1      |       0.25 | no medible (la línea base se recupera en < 1 día) |
| Recuperación (días, frente a la gemela, +24 h)                   | H1          | fedavg                    |            6 |   7.3333 |       4.8333 |  -0.5172 |  -0.5789 |  -0.4    |       0.25 | perjudica                                         |
| Recuperación (días, definición literal, +1 h)                    | H1          | coi_estatica              |            6 |   3.6667 |       3.6667 |   0      |  -0.1304 |   0.1429 |       0.25 | no concluyente                                    |
| Recuperación (días, frente a la gemela, +1 h)                    | H1          | fedavg                    |            6 |  10.5    |       6.6667 |  -0.575  |  -2.6    |   0      |       0.25 | no concluyente                                    |
| Precisión (MAE +24 h, todas las células)                         | H2          | coi_estatica              |           66 |   2.8645 |       2.8241 |  -0.0143 |  -0.019  |  -0.0095 |       0.1  | perjudica                                         |
| Precisión en células no IID (CoI-FL, notebook 06)                | H2          | fedavg                    |           22 |   2.7503 |       2.7598 |   0.0034 |  -0.0031 |   0.0112 |       0.1  | no concluyente                                    |
| Precisión en dispositivos de vida corta (CoI-FL, notebook 06)    | H2          | coi_estatica              |            3 |   3.1875 |       3.1487 |  -0.0123 |  -0.035  |   0.0129 |       0.1  | no concluyente                                    |
| Transferencia (MAE del órgano con sinapsis frente a sin enlaces) | H2          | órgano sin enlaces        |            8 |   2.8421 |       2.8473 |   0.0018 |  -0.0071 |   0.0095 |       0    | sin pérdida ni ganancia distinguibles             |
| Contención de fallos (células sanas afectadas por fallo)         | H3          | sistema_mediana           |           16 |   0.875  |       0.25   |  -2.5    | -14      |   0      |       0.5  | no concluyente                                    |
| Comunicación por dispositivo (relativa a FedAvg)                 | H1, H2      | nan                       |          nan |   0.9183 |     nan      | nan      |   0.9166 |   0.92   |       1    | cumple el objetivo                                |
| Comunicación total con tráfico lateral (relativa a FedAvg)       | H1, H2      | nan                       |          nan |   2.4766 |     nan      | nan      |   2.4591 |   2.4941 |       1    | no cumple el objetivo                             |
| Huella (kB de modelo + corrección)                               | H0          | nan                       |          nan |   3.1094 |     nan      | nan      |   0.7773 |   3.1094 |     256    | informativo                                       |

Detalle frente a cada línea base registrada:

- **Arranque en frío (MAE primera semana, +24 h)**: fedavg -0.9 % [-2.4, +0.7]; coi_estatica -0.4 % [-1.8, +0.9]
- **Recuperación (días, definición literal, +24 h)**: fedavg +100.0 % [+100.0, +100.0]; coi_estatica +nan % [+nan, +nan]
- **Recuperación (días, frente a la gemela, +24 h)**: fedavg -51.7 % [-57.9, -40.0]; coi_estatica -37.5 % [-66.7, +0.0]
- **Recuperación (días, definición literal, +1 h)**: fedavg +4.3 % [+0.0, +15.0]; coi_estatica +0.0 % [-13.0, +14.3]
- **Recuperación (días, frente a la gemela, +1 h)**: fedavg -57.5 % [-260.0, +0.0]; coi_estatica -5.0 % [-30.0, +0.0]
- **Precisión (MAE +24 h, todas las células)**: fedavg -1.0 % [-1.6, -0.6]; fedprox -1.1 % [-1.7, -0.5]; ifca -0.9 % [-1.6, -0.2]; cfl -1.0 % [-1.6, -0.6]; coi_estatica -1.4 % [-1.9, -1.0]
- **Precisión en células no IID (CoI-FL, notebook 06)**: fedavg +0.3 % [-0.3, +1.1]; fedprox +0.8 % [-0.2, +2.2]; ifca +0.4 % [-1.1, +1.8]; cfl +0.3 % [-0.3, +1.1]; coi_estatica +0.7 % [-0.5, +2.1]
- **Precisión en dispositivos de vida corta (CoI-FL, notebook 06)**: fedavg -0.1 % [-1.3, +0.7]; fedprox -0.7 % [-2.2, +0.5]; ifca +0.6 % [-2.1, +6.9]; cfl -0.1 % [-1.3, +0.7]; coi_estatica -1.2 % [-3.5, +1.3]
- **Transferencia (MAE del órgano con sinapsis frente a sin enlaces)**: objetivo de la memoria: sin pérdida, con ganancia en órganos afines
- **Contención de fallos (células sanas afectadas por fallo)**: sistema_mediana -250.0 % [-1400.0, +0.0]; sistema_recortada +51.7 % [+18.5, +82.1]
- **Comunicación por dispositivo (relativa a FedAvg)**: bytes por dispositivo y día relativos a FedAvg (mín–máx entre semillas)
- **Comunicación total con tráfico lateral (relativa a FedAvg)**: todo el tráfico (dispositivo, célula, órgano, lateral) por dispositivo y día, relativo a FedAvg
- **Huella (kB de modelo + corrección)**: modelo 794 + corrección 2 parámetros; float32 (int8 en ic_inf); memoria real en MCU no evaluada

## 2. Puntos de control

- **CP1**: superado — variante: proyeccion; mejora_celula: {'0.25': 7e-05, '0.5': 9e-05, '0.75': 2e-05}; ic_inf: {'0.25': 3e-05, '0.5': 3e-05, '0.75': -1e-05}; ic_sup: {'0.25': 0.00013, '0.5': 0.00017, '0.75': 5e-05}; entrenables_empeoran: False
- **CP2**: NO superado — variante: coifl_hdbscan; mejor_linea_base_no_iid: fedavg; mejora_no_iid: 0.003423466442784906; ic_inf: -0.0030809211282167457; ic_sup: 0.011213615554110967; veredicto_no_iid: no concluyente; mejor_linea_base_todas: coi_estatica; mejora_todas: -0.0013161818722142726; ic_inf_todas: -0.006826486565131251; ic_sup_todas: 0.004316027417282553; bytes_relativos: 0.9949299628851541. si no se supera, los órganos vuelven a las comunidades estáticas con agregación por datos y se anota
- **CP3**: NO superado — mejora_vs_mediana: -1.5; mejora_vs_recortada: 0.2592592592592593; aislamiento_falso: 0.014817785274568441; hay_danio_que_contener: True; auc_p3: 0.4351851851851852. si no se supera, el aislamiento se limita a desviar la inferencia y alertar, y los órganos conservan agregación robusta (contingencia de la memoria)

## 3. Las tres predicciones del principio de funcionamiento

| prediccion                                                                            | evidencia                                                                                                                                                                                                                                | se_cumple     |
|:--------------------------------------------------------------------------------------|:-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:--------------|
| P1 · la ganancia del tejido crece con la autocorrelación espacial                     | Spearman ganancia~coherencia de las vecinas: ρ = 0.36 [-0.06, 0.67] (n = 24 células reservadas); corrección predicha por las vecinas frente a la aprendida: ρ = 0.08 [-0.25, 0.40]; tejido frente a placebo (día 1): -0.0 % [-1.7, +1.5] | no demostrada |
| P2 · la ganancia es máxima con pocos datos y tiende a cero con muchos                 | Spearman ganancia media~días desde el nacimiento: ρ = -0.16 [-0.53, 0.23]; ganancia~nº de dispositivos de la célula: ρ = 0.06 [-0.41, 0.50]                                                                                              | no demostrada |
| P3 · un fallo rompe el patrón espacial; un cambio real lo desplaza de forma coherente | AUC del I de Moran local (cambio > fallo): 0.44 [0.23, 0.66]; I medio: fallo 0.00, cambio 0.02 (12 fallos, 24 células con cambio)                                                                                                        | no demostrada |

## 4. Resultado por mecanismo y recomendación

| mecanismo                                    | ayuda_en   | perjudica_en   | frente_a_version_ingenua                            | recomendacion                                           |
|:---------------------------------------------|:-----------|:---------------|:----------------------------------------------------|:--------------------------------------------------------|
| Tejido (sinapsis anatómicas)                 | —          | —              | equivalentes                                        | retirar del plan o replantear (sin efecto distinguible) |
| Correcciones locales                         | —          | —              | no aplica                                           | retirar del plan o replantear (sin efecto distinguible) |
| Ponderación por persistencia                 | —          | —              | equivalentes                                        | retirar del plan o replantear (sin efecto distinguible) |
| Sinapsis funcionales                         | —          | —              | equivalentes                                        | retirar del plan o replantear (sin efecto distinguible) |
| Control inmunitario                          | —          | —              | equivalentes                                        | retirar del plan o replantear (sin efecto distinguible) |
| Órganos dinámicos (HDBSCAN / ST-DBSCAN)      | —          | —              | ver «órganos → comunidades estáticas»: equivalentes | simplificar: comunidades estáticas (CP2 no superado)    |
| Aportación de dispositivos que solo infieren | —          | —              | no aplica                                           | mantener                                                |

## 5. Criterio final

**1. ¿Aporta CelLIA un beneficio medible frente a la mejor línea base, en qué indicadores y de qué tamaño?**

En ningún indicador de error el IC excluye el cero a favor de CelLIA frente a la línea base más exigente. En contra: Recuperación (días, frente a la gemela, +24 h); Precisión (MAE +24 h, todas las células). Arranque en frío: -0.9 % [-2.4, +0.7] frente a fedavg → **no concluyente**. Recuperación (literal): +100.0 % [+100.0, +100.0] frente a fedavg → **no medible (la línea base se recupera en < 1 día)**. Precisión: -1.4 % [-1.9, -1.0] frente a coi_estatica → **perjudica**. Contención: -250.0 % [-1400.0, +0.0] frente a sistema_mediana → **no concluyente**.

**2. ¿Qué mecanismos explican ese beneficio y cuáles no aportan nada?**

Tejido (sinapsis anatómicas): retirar del plan o replantear (sin efecto distinguible); ayuda en —; perjudica en —. Correcciones locales: retirar del plan o replantear (sin efecto distinguible); ayuda en —; perjudica en —. Ponderación por persistencia: retirar del plan o replantear (sin efecto distinguible); ayuda en —; perjudica en —. Sinapsis funcionales: retirar del plan o replantear (sin efecto distinguible); ayuda en —; perjudica en —. Control inmunitario: retirar del plan o replantear (sin efecto distinguible); ayuda en —; perjudica en —. Órganos dinámicos (HDBSCAN / ST-DBSCAN): simplificar: comunidades estáticas (CP2 no superado); ayuda en —; perjudica en —. Aportación de dispositivos que solo infieren: mantener; ayuda en —; perjudica en —.

**3. ¿Se cumplen las tres predicciones del principio de funcionamiento?**

P1 · la ganancia del tejido crece con la autocorrelación espacial: **no demostrada** (Spearman ganancia~coherencia de las vecinas: ρ = 0.36 [-0.06, 0.67] (n = 24 células reservadas); corrección predicha por las vecinas frente a la aprendida: ρ = 0.08 [-0.25, 0.40]; tejido frente a placebo (día 1): -0.0 % [-1.7, +1.5]). P2 · la ganancia es máxima con pocos datos y tiende a cero con muchos: **no demostrada** (Spearman ganancia media~días desde el nacimiento: ρ = -0.16 [-0.53, 0.23]; ganancia~nº de dispositivos de la célula: ρ = 0.06 [-0.41, 0.50]). P3 · un fallo rompe el patrón espacial; un cambio real lo desplaza de forma coherente: **no demostrada** (AUC del I de Moran local (cambio > fallo): 0.44 [0.23, 0.66]; I medio: fallo 0.00, cambio 0.02 (12 fallos, 24 células con cambio)).

**4. ¿Qué experimento es la evidencia más convincente, a favor o en contra?**

El arranque en frío de células reservadas con placebo de enlaces permutados (notebook 05): compara el tejido real con el mismo mecanismo apuntando a células al azar, sobre células que no intervinieron en ninguna selección. Tejido real frente a placebo con los mismos pesos y enlaces a células al azar: arranque_frio_semana_mae24: -0.0 % [-0.3, +0.3]; arranque_frio_dia1_mae24: -0.0 % [-1.7, +1.5]. La incertidumbre se calcula sobre células o eventos, nunca sobre lecturas. I de Moran de las correcciones con pesos anatómicos: 0.253 (p = 0.058). Junto a él, la comparación con la persistencia: Arranque en frío a +24 h, mejora del tejido frente a cada alternativa: celula_mas_cercana +0.6 % [+0.1, +1.1]; placebo_permutado -0.0 % [-0.3, +0.3]; persistencia -2.8 % [-5.2, -1.0]; climatologia +22.2 % [+18.4, +26.0]; media_vecinos +13.3 % [+9.8, +16.7]. MAE a +24 h en el periodo estable (°C): fedprox 2.400; persistencia 2.406; hierfl 2.406; cfl 2.406; fedavg 2.406; hier_estatica 2.425.

**5. ¿Qué explicación alternativa podría invalidar la conclusión y qué control la descarta?**

(1) El beneficio viene de una fuga entre células o periodos de entrenamiento y de evaluación: no se sostiene — ninguna. (2) CelLIA recibió más ajuste, más parámetros o más comunicación que las líneas base: parcialmente válida — las decisiones de diseño se declaran como selección adicional; el veredicto de comunicación distingue tráfico por dispositivo y total; ver la tabla de recursos igualados. (3) Una alternativa trivial (persistencia, media de vecinos, climatología, célula más cercana) da lo mismo: válida — RESULTADO PRINCIPAL: a +24 h la persistencia del último valor iguala o supera a todos los métodos aprendidos; las comparaciones entre métodos federados se hacen sobre un margen muy estrecho. (4) Depende de una resolución H3, un umbral o unas semillas elegidos a posteriori: válida — el signo del efecto cambia con la decisión de diseño: no cuenta como demostrado. (5) Es un artefacto de los fallos inyectados, más fáciles que los reales: parcialmente válida — se informa la curva detección–magnitud junto a las anomalías reales; los reales no tienen verdad de referencia. (6) Refleja la autocorrelación temporal de las series y no la organización espacial: válida — el tejido no supera al placebo: lo que aporta es un promedio regional, no la vecindad. (7) Solo aparece en esta región, esta variable o esta red: válida — no puede descartarse con estos datos: el alcance de toda afirmación se limita a temperatura en esta región; hace falta repetir en otra región y con otra variable. (8) El presupuesto se respeta solo porque no se cuenta el tráfico lateral: válida — el presupuesto por dispositivo se respeta, pero el tráfico total del sistema supera al de FedAvg: el veredicto de comunicación se da por separado para ambos. (9) No sobreviviría a las restricciones que el notebook ignora: memoria, energía, latencia y red real: válida (no evaluable aquí) — nada de esto se afirma: ver la lista de lo no evaluado.

**6. ¿Se respeta el presupuesto de comunicación de FedAvg contando también el tráfico lateral?**

Por dispositivo: 0.918 × FedAvg (se respeta). Contando todo el tráfico entre capas y el lateral: 2.477 × FedAvg (NO se respeta). Fracción lateral: 0.5 %. La aspiración de −20 % de la memoria no se alcanza.

**7. ¿Dónde deja de funcionar: con qué densidad de dispositivos, qué autocorrelación espacial, qué tipo de fallo?**

Detección por magnitud del desplazamiento: 0.5 °C → 6 %, 1 °C → 6 %, 2 °C → 19 %, 4 °C → 38 %, 8 °C → 69 %; deriva: 0.5 °C → 6 %, 1 °C → 6 %, 2 °C → 12 %, 4 °C → 31 %, 8 °C → 69 %; atascado: 81 %. Autocorrelación espacial de las correcciones: I de Moran 0.253 (p = 0.058), dispersión de la corrección entre células 0.220 °C. Densidad: las células de un solo dispositivo (51 de 66) solo generan alertas; los huecos no se aíslan.

**8. ¿Qué parte del resultado depende de esta región y de estas redes?**

precisión frente a FedAvg: mitad de células más céntrica -1.0 % (n = 33), mitad periférica -1.0 % (n = 33); horizonte de +1 h: -1.7 % [-2.8, -0.7]. Una sola región (Stuttgart), una variable (temperatura) y, en la práctica, una red de bajo coste con 9 estaciones de referencia; PM2.5 solo de forma descriptiva. no puede descartarse con estos datos: el alcance de toda afirmación se limita a temperatura en esta región; hace falta repetir en otra región y con otra variable

**9. ¿Podría otro grupo reproducir los resultados solo con los notebooks?**

Sí, con acceso a internet: los notebooks descargan los datos públicos, fijan semillas y calendarios y escriben todas las tablas y figuras; el entorno está en `requirements.txt`. La cadena completa se ha ejecutado desde cero sin intervención. Riesgo: el archivo de Sensor.Community puede cambiar o cortar conexiones; los originales descargados quedan en `data/raw`.

**10. ¿Qué queda sin resolver y qué no puede responderse sin hardware ni red real?**

Sin resolver: si con una tarea con más margen sobre la persistencia (ventanas más largas, variables exógenas, otras variables) la organización aporta más; si los órganos dinámicos son estables a escala mayor; el desaprendizaje cuando el daño es apreciable. Sin hardware ni red: Energía por inferencia y por actualización; Latencia de inferencia, de ronda y de delegación; Memoria real en microcontrolador (RAM de entrenamiento incluida); Conversión a runtimes embebidos y pérdida real de cuantización; Red real: pérdidas a ráfagas, particiones, reordenación, ancho de banda; Firma, sellado de tiempo y cifrado de artefactos; Privacidad diferencial y agregación segura; Ataques de inferencia de pertenencia y fuga de los resúmenes diarios.

## 6. Enmiendas al protocolo y experimentos descartados

- Enmienda 1 (2026-11-26T10:02:21): tarea.principal: las entradas temporales pasan de «hora y día del año» a «hora del día» (modelo.n_tiempo: 4 → 2). Motivo: Detectado al depurar la cadena en la escala dev, antes de cualquier ejecución de evaluación en la escala mínima: con un solo año de datos, las variables de día del año no pueden aprenderse y el modelo base extrapola fuera del intervalo visto (MAE a +24 h de más de 10 °C al cambiar de mes). Afecta por igual a todos los métodos. En la misma depuración se ampliaron hacia arriba las tasas de aprendizaje de la rejilla común de ajuste (bloque no registrado), porque con las iniciales ningún método alcanzaba a la persistencia.

|   notebook | experimento                                                             | motivo                                                                                                                                                        |
|-----------:|:------------------------------------------------------------------------|:--------------------------------------------------------------------------------------------------------------------------------------------------------------|
|          5 | premisa del tejido                                                      | las correcciones de células vecinas no muestran autocorrelación espacial significativa en el periodo estable; se sigue midiendo, pero la premisa no se cumple |
|          4 | aportación de dispositivos que solo infieren (prototipos)               | CP1 no superado: el error de la célula no baja de forma significativa o el de los entrenables sube                                                            |
|          3 | corrección local (desplazamiento) frente a no corregir, periodo estable | no mejora al modelo comunitario: -0.03 % [-0.25, +0.19]; se mantiene la más pequeña como soporte del tejido y se vuelve a medir en las ablaciones             |
|          6 | CoI-FL (coifl_hdbscan) frente a la mejor línea base (fedavg)            | CP2 no superado: mejora +0.34 % [-0.31, +1.12] en células no IID                                                                                              |
|          8 | control inmunitario frente a agregación robusta                         | CP3 no superado                                                                                                                                               |

## 7. Figuras

- `figures/dev/fig1_veredicto.pdf`
- `figures/dev/fig2_arranque_tejido.pdf`
- `figures/dev/fig3_coifl_bytes.pdf`
- `figures/dev/fig4_fallo_cambio.pdf`
- `figures/dev/fig5_ablaciones.pdf`

Anexo: figuras `anexo_*` de los notebooks 03, 04, 05, 07 y 09.