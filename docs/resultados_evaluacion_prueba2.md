# Prueba 2 · Resultados de la evaluación (un solo disparo, protocolo congelado)

Protocolo: `docs/protocolo_prueba2.md`, con sus hashes en `config/protocolo_p2_hash.json`. Enmiendas en `config/enmiendas_p2.yaml`:
- **Enmienda 1**, decidida antes de ver resultados: firma de los nodos nuevos y escala de distancias por región.
- **Enmienda 2**, decidida **después** de verlos: mínimo de 336 filas de evaluación por estación y año. Se presentan las dos versiones.

## Bloque A · calibración (H-A0, H-A1 y H-A2)

**Datos**
- Stuttgart: 7–9 estaciones con sensores emparejados según el año.
- Berlín: 11–16 estaciones.
- Entrenamiento con 2019–2021 (régimen congelado) o con todos los años anteriores (reentrenamiento anual).
- MAE en µg/m³, como media de HGB y ET, que son los modelos fijos de §18.
- Unidad de análisis: la estación. Wilcoxon emparejado con Holm dentro de cada región y régimen; intervalos de confianza por bootstrap de estaciones.

### Con la enmienda 2 (estaciones con al menos 336 filas en el año)

| Región, régimen | H-A0: S8 frente a IDW (umbral −10 %) | H-A1: órgano (S5) frente a región (S6) | H-A2: S8 frente a S1 | H-A2b: vecinos (S3) frente a S1 |
|---|---|---|---|---|
| Stuttgart, congelado (n = 7) | −2,1 % [−0,19, +0,10] | +0,017 [−0,02, +0,05] | **−5,9 %, −0,099 [−0,19, −0,01]** | −0,023 |
| Stuttgart, 2022 | −4,8 % | +0,019 | −0,128 [−0,24, +0,00] | −0,079 |
| Stuttgart, 2023 | −0,3 % | +0,021 | **−0,122 [−0,24, −0,01]** | −0,048 |
| Stuttgart, 2024 | +1,6 % | **+0,114 [+0,03, +0,22]**, 0 de 7 mejoran; p = 0,016 y p de Holm = 0,06 | −0,091 | −0,050 |
| Stuttgart, 2025 (n = 6) | +1,7 % | +0,001 | −0,065 | −0,064 |
| Berlín, congelado (n = 16) | −7,0 % [−0,27, +0,04] | **+0,027 [+0,006, +0,047]**; p = 0,034 y p de Holm = 0,13 | −0,016 | +0,009 |
| Berlín, 2022 | −7,7 % | +0,020 | −0,039 | −0,029 |
| Berlín, 2023 | −6,8 % | +0,024 | −0,001 | +0,038 |
| Berlín, 2024 | +2,6 % | +0,014 | +0,042 | +0,026 |
| Berlín, 2025 | −1,7 % | **+0,044 [+0,002, +0,099]** | +0,038 | +0,036 |

Ninguna diferencia es significativa tras la corrección de Holm: el p de Holm más bajo es 0,06. Con 7 estaciones en Stuttgart la potencia es baja, como se anunció en el protocolo.

**MAE medio por conjunto de variables, con reentrenamiento anual (media de 2022–2025):**

| Conjunto | Stuttgart | Berlín |
|---|---|---|
| IDW de las estaciones de referencia | 1,626 | 1,679 |
| S1 sensor + IDW | 1,721 | 1,574 |
| S6 + vecinos + región | **1,591** | 1,563 |
| S8 + vecinos + órgano + celda | 1,610 | 1,577 |
| S5 + vecinos + órgano | 1,632 | 1,586 |
| S9 + celda | 1,626 | **1,550** |

### Sin la enmienda 2

Los resultados se dan para que se vea su efecto: `results/prueba2_evaluacion/A/analisis_eval_A_min0.csv`. Las conclusiones sobre H-A1 y H-A2 no cambian. H-A0 en Berlín 2022 y en Stuttgart 2025 (y en el congelado) queda dominado por los pliegues de 1–120 filas con Nochevieja, con valores de MAE entre 3,5 y 15.

### Veredicto frente a las predicciones registradas

| Hipótesis | Predicción registrada | Resultado | ¿Coincide? |
|---|---|---|---|
| **H-A0** (> 10 % sobre el IDW) | No | No en ningún caso: entre −7,7 % y +2,6 % | Sí |
| **H-A1** (órgano > región) | Nula | **Nula o en contra:** el órgano es igual o peor que la región en los 10 casos, por +0,001 a +0,114 | Sí, nula; el signo es desfavorable al órgano |
| **H-A2** (contexto > nada) | Positiva, −0,135 | **Stuttgart:** −0,07 a −0,13 (−4 % a −8 %), significativa en el congelado y en 2023 antes de Holm. **Berlín:** sin efecto (−0,04 a +0,04) | En parte: se reproduce en Stuttgart, no en Berlín |

**Lectura**
- El **órgano de CelLIA no aporta** en la calibración, ni en Stuttgart ni en la región externa, y en varios años es peor que la mediana regional.
- El **contexto local** (vecinos y celda) ayuda en Stuttgart, de forma coherente con la selección, pero **no generaliza a Berlín**. En Berlín el sensor propio con el IDW ya rinde como las mejores combinaciones, y la celda H3 (S9) es la mejor.
- Ninguna estrategia supera en un 10 % a la red oficial interpolada.
- En Berlín, con 23 estaciones, los sensores sí mejoran al IDW solo, entre un 6 y un 7 %, pero sin significación.

## Bloque A federado (H-A3): CelLIA frente a las federadas estándar

**Montaje.** Las 12 configuraciones congeladas (6 estrategias × 2 modelos), con 3 semillas cada una, en los 10 trabajos: Stuttgart y Berlín, en régimen congelado y con reentrenamiento anual 2022–2025. Se aplica la enmienda 2. Diferencia CelLIA − rival en µg/m³: un valor negativo indica que CelLIA es mejor.

**Reentrenamiento anual, agregado por estación** (media de los 4 años; Wilcoxon por estación con Holm sobre las 16 comparaciones; `results/prueba2_evaluacion/A_fl/HA3_agregado_anual.csv`):

| Región | Modelo | Frente a FedProx | Frente a FedAvg | Frente al jerárquico | Frente al central |
|---|---|---|---|---|---|
| Stuttgart (7) | lineal | −0,055 [−0,12, +0,02], 5 de 7 | −0,069 [−0,13, +0,00] | **−0,124 [−0,19, −0,05]**, 6 de 7 | −0,063 |
| Stuttgart (7) | MLP | +0,013 [−0,04, +0,09] | −0,125 | −0,031 | +0,001 |
| Berlín (16) | lineal | −0,048 [−0,15, +0,05], 8 de 16 | −0,055 | −0,016 | −0,017 |
| Berlín (16) | MLP | −0,069 [−0,18, +0,04], 10 de 16 | **−0,265 [−0,42, −0,12]**, p de Holm = 0,021 | **−0,249 [−0,47, −0,09]**, p de Holm = 0,040 | +0,062 |

**Régimen congelado:**
- Stuttgart, lineal: −0,053 frente a FedProx y −0,129 [−0,19, −0,06] frente al jerárquico.
- Berlín, MLP: −0,340 [−0,58, −0,15] frente a FedAvg, con p de Holm = 0,012.

**Frente a la predicción registrada.** La predicción era «nula: 0 ± 0,15». Contra la línea base más exigente, FedProx, el resultado es **compatible con nulo**: ningún intervalo excluye el cero. Pero el signo favorece a CelLIA en 3 de los 4 casos, entre −0,05 y −0,07 µg/m³, lo que supone un 3–4 %. Frente a FedAvg y al jerárquico, CelLIA es claramente mejor en MLP en Berlín, con las únicas diferencias del bloque que sobreviven a la corrección de Holm. En lineal es mejor en Stuttgart frente al jerárquico.

**Lectura**
- **El aprendizaje federado organizado en órganos con sinapsis no es peor que el FL estándar en ningún caso** y tiende a ser algo mejor. Es más robusto que FedAvg y que el jerárquico estándar, que a veces fallan con la red MLP: +0,2–0,4 µg/m³ en Berlín. Frente a FedProx, que es la rival más fuerte, la ventaja es pequeña y no significativa.
- **El resultado se generaliza a Berlín**, una región que no se usó para elegir nada.
- Como en la selección, CelLIA no supera al modelo central, que es el techo sin privacidad.
- Este resultado **contrasta con H-A1**: el órgano no aporta como **variable** de contexto, pero sí algo como **forma de organizar el entrenamiento federado**, sobre todo como estabilizador frente a FedAvg.

## Bloque R · celdas vacías y llegada de sensores (H-R1, H-R2, H-R3)

**Montaje**
- 40 trabajos: 2 regiones × 4 resoluciones H3 × (régimen congelado + 4 años con reentrenamiento anual), con las configuraciones congeladas de §20.1.
- Las variables y el entrenamiento de E5/E6 usan hasta el año anterior al evaluado (o hasta 2021 en el régimen congelado). Las llegadas son sensores que aparecen entre 2022 y 2025 en una celda vacía durante al menos 12 meses.
- La verdad es el log(1 + PM2,5) que mide el propio sensor durante sus 8 primeras semanas.
- Comparación emparejada por sensor llegado, con bootstrap y Wilcoxon, y Holm por región sobre las 32 pruebas.
- Un trabajo (Stuttgart, resolución 6, 2023) no tuvo ninguna llegada. Se corrigió el código para que esos casos queden sin dato en lugar de fallar.

**LKC latente de CelLIA (E5) frente al kriging (H-R1 y H-R2).** Las cifras son diferencias en log; un valor negativo indica que E5 es mejor.

| Región | Res. 6 | Res. 7 | Res. 8 | Res. 9 |
|---|---|---|---|---|
| Stuttgart, congelado | −0,17 (5 llegadas) | −0,013 (36) | **−0,030 [−0,049, −0,011]** (51) | −0,007 (74) |
| Stuttgart, anual | −0,24 (5) | −0,022 (37) | **−0,033 [−0,058, −0,010]** (52) | −0,010 (74) |
| Berlín, congelado | −0,053 (6) | −0,001 (32) | **−0,029 [−0,056, −0,003]** (66) | **−0,051 [−0,076, −0,028]**, p de Holm = 0,003 (109) |
| Berlín, anual | −0,062 (6) | +0,015 (32) | **−0,105 [−0,18, −0,04]**, p de Holm = 0,013 (66) | **−0,059 [−0,090, −0,032]**, p de Holm = 0,004 (109) |

**E5 frente al IDW** (64–128 vecinas):
- Berlín: entre −0,020 y +0,007, casi siempre a favor de E5. En resolución 9 con el régimen congelado, −0,020 [−0,037, −0,004].
- Stuttgart: entre +0,003 y +0,027, a favor del IDW. En resolución 8 congelado y en resolución 9, +0,014 a +0,022, con el intervalo excluyendo el cero.
- Ninguna diferencia sobrevive a Holm.

**E5 frente a E6** (lo que aporta el órgano, H-R3): de −0,023 a +0,004 en todos los casos, sin significación. Es ≈ 0.

**Celdas pseudo-vacías** (MAE en log, media de 2022–2025):
- En Berlín, E5 es el mejor o empata con el mejor en las resoluciones 8 y 9 (0,435–0,452, frente a 0,463 del IDW y 0,476–0,521 del kriging).
- En Stuttgart, el IDW es el mejor en las resoluciones 6 y 7, y E5 ≈ IDW en las 8 y 9.

**Frente a las predicciones registradas**

| Hipótesis | Predicción | Resultado | ¿Coincide? |
|---|---|---|---|
| **H-R1/H-R2** (E5 ≤ kriging en res. 8–9) | De 0 a −0,015 | **Sí, y más de lo previsto:** −0,007 a −0,105. Significativo tras Holm en Berlín, en las resoluciones 8 y 9 | Sí |
| **H-R1** (E5 ≈ IDW) | ≈ 0 | Berlín: algo mejor (≈ −0,015). Stuttgart: algo peor (≈ +0,015) | Sí, empate en promedio |
| **H-R3** (el órgano aporta a la LKC) | Nula | Nula | Sí |

**Lectura.** La **LKC latente aprendida de CelLIA estima la contaminación de una celda vacía al menos tan bien como la geoestadística clásica**. Supera con claridad al kriging en las resoluciones finas, sobre todo en Berlín, la región externa, y empata con un IDW bien ajustado. La parte que aporta es el **modelo aprendido** con contexto local, kriging, IDW, entorno y hora, no el órgano.

## Bloque B · detección de fallos (H-B1, H-B2)

**Montaje.**
- Calendario nuevo de fallos y cambios reales, con la semilla 4000, inyectado en 2019–2025.
- Los detectores supervisados se entrenan con el periodo previo: 2019–2021 en el régimen congelado, o todos los años anteriores en el anual.
- Se mide en 2022–2025 o en el año evaluado, con la configuración congelada de cada una de las 18 familias.
- La métrica principal es la exhaustividad con un 5 % de días sanos marcados, sin contar los huecos, igual que en la selección.
- Limitación: el script guarda agregados, no puntuaciones por evento. Por eso no hay bootstrap por evento. La consistencia se juzga por los 5 regímenes de cada región: el congelado y los cuatro años del anual. `results/prueba2_evaluacion/B/resumen_eval_B.csv`.

**Exhaustividad al 5 %, sin huecos.** «Cambios reales» es la fracción de días con cambio real que se marcan como fallo.

| Familia | Stuttgart, congelado | Stuttgart, anual (media) | Berlín, congelado | Berlín, anual (media) | Cambios reales, Stuttgart / Berlín | AUC fallo frente a cambio, Stuttgart / Berlín |
|---|---|---|---|---|---|---|
| 03 CUSUM | **0,663** | **0,644** | **0,686** | **0,662** | 0,19 / 0,23 | 0,71 / 0,71 |
| **17 CelLIA por órgano** | 0,579 | 0,588 | **0,393** | **0,395** | 0,17 / 0,15 | 0,78 / 0,66 |
| 15 Votación 2 de 3 | 0,566 | 0,576 | 0,584 | 0,566 | 0,13 / 0,15 | 0,80 / 0,79 |
| 02 z robusto propio | 0,565 | 0,573 | 0,617 | 0,602 | 0,17 / 0,20 | 0,78 / 0,77 |
| 18 HGB supervisado | 0,534 | 0,540 | 0,360 | 0,376 | 0,09 / 0,08 | 0,78 / 0,65 |
| 14 Dos señales (CelLIA v2) | 0,463 | 0,472 | 0,521 | 0,506 | 0,09 / 0,10 | 0,81 / 0,82 |
| 13 Una señal persistente | 0,460 | 0,474 | 0,488 | 0,483 | 0,06 / 0,07 | **0,84 / 0,84** |
| 07 Moran local | 0,262 | 0,268 | 0,255 | 0,241 | **0,02 / 0,02** | 0,81 / 0,81 |
| 01 Umbral fijo (base) | 0,241 | 0,250 | 0,246 | 0,240 | 0,05 / 0,05 | 0,79 / 0,79 |

**CelLIA por órgano menos el z robusto propio** (diferencia de exhaustividad):
- Stuttgart: +0,014 en el congelado; en el anual, +0,016, −0,007, +0,021 y +0,030. Es mejor en 4 de 5 regímenes.
- Berlín: entre **−0,16 y −0,28** en los 5 regímenes.

**Frente a las predicciones registradas**

| Hipótesis | Predicción | Resultado | ¿Coincide? |
|---|---|---|---|
| **H-B1** (CelLIA por órgano ≥ z robusto propio) | Igual o algo mejor | **Stuttgart: sí** (+0,01 a +0,03). **Berlín: no**: mucho peor (0,39 frente a 0,60) | Solo en la región de selección |
| (CelLIA < HGB supervisado) | Sí | **No:** CelLIA lo supera en Stuttgart (+0,05), y en Berlín los dos caen a 0,36–0,39 | No |
| **H-B2** (CelLIA distingue fallo y cambio real) | No | **No:** marca entre el 15 y el 17 % de los cambios reales. Las señales espaciales marcan el 2 % | Sí |

**Lectura**
1. **El detector de CelLIA no se generaliza.** En Stuttgart está en cabeza de los no supervisados, después de CUSUM. En Berlín se hunde a 0,39, por debajo de las reglas simples de historia propia. Su configuración (órganos de lugar + entorno, k = 8) se eligió en Stuttgart, y la referencia que da el órgano no funciona igual en otra ciudad. El HGB supervisado también cae en Berlín.
2. **CUSUM es el mejor detector en evaluación en las dos regiones** (0,64–0,69). En la selección había quedado quinto (0,51). Es un cambio de orden importante: la selección no anticipó al ganador.
3. **Distinguir fallo y cambio real sigue siendo un compromiso.** Moran y la diferencia con los vecinos apenas confunden (2 %), pero detectan poco. «Una señal persistente», la versión v1 de CelLIA, tiene el mejor AUC fallo/cambio en las dos regiones (0,84).

## Bloque C · predicción de temperatura (H-C1, H-C2, H-C3)

**Montaje.**
- Clientes: los sensores con al menos un 80 % de cobertura en la ventana (enmienda 3). Son 159–238 en Stuttgart y 69–116 en Berlín.
- Configuraciones congeladas, con 3 semillas cada una.
- +1 h, entradas C2: régimen congelado (entrenamiento 2019–2021, evaluación 2022–2025) y reentrenamiento anual 2022–2025.
- +24 h con ICON, entradas C4: entrenamiento 2024-01-19 – 2024-12, evaluación en 2025.
- Unidad: 5 grupos de clientes (los resultados guardan medias por grupo, no por cliente). La consistencia se juzga por regímenes y grupos. `results/prueba2_evaluacion/C/`.

### +1 h (H-C1). MAE en °C, media de los 4 años anuales

| Estrategia | Stuttgart, lineal | Stuttgart, MLP | Berlín, lineal | Berlín, MLP |
|---|---|---|---|---|
| Central | 0,663 | **0,585** | 0,545 | **0,487** |
| Ditto | **0,651** | 0,601 | **0,542** | 0,505 |
| Local | 0,649 | 0,636 | 0,543 | 0,548 |
| FedRep | 0,675 | **0,580** | 0,563 | 0,490 |
| FedAvg | 0,675 | 0,599 | 0,558 | 0,492 |
| FedProx | 0,675 | 0,622 | 0,558 | 0,516 |
| Jerárquico | 0,669 | 0,607 | 0,550 | 0,499 |
| **CelLIA** | 0,666 | 0,615 | 0,546 | 0,505 |
| **CelLIA + LKC** | 0,668 | 0,604 | 0,552 | 0,499 |

**Diferencias de CelLIA en los 5 regímenes:**
- **Lineal:** mejor que FedAvg, FedProx y FedRep en 5 de 5, en las dos regiones (Stuttgart −0,009 a −0,010; Berlín −0,011 a −0,017).
- **MLP:** peor que FedAvg (+0,012 a +0,016) y que FedRep (+0,013 a +0,035) en 5 de 5; mejor que FedProx (−0,006 a −0,010).

### +24 h con ICON en 2025 (H-C2, H-C3). MAE en °C

| Estrategia | Stuttgart, lineal | Stuttgart, MLP | Berlín, lineal | Berlín, MLP |
|---|---|---|---|---|
| Local | 1,349 | 1,490 | **1,265** | 1,861 |
| Ditto | **1,329** | 1,358 | 1,688 | 1,439 |
| FedRep | 1,415 | **1,298** | 1,414 | 1,420 |
| Central | 1,429 | 1,390 | 1,356 | **1,313** |
| **CelLIA + LKC** | 1,386 | 1,342 | 1,634 | 1,502 |
| FedAvg + LKC | 1,386 | 1,340 | 1,625 | 1,439 |
| CelLIA | 1,437 | 1,436 | 1,684 | 1,407 |
| FedAvg / FedProx | 1,443–1,444 | 1,396–1,397 | 1,588–1,589 | 1,447–1,453 |

### Frente a las predicciones registradas

| Hipótesis | Predicción | Resultado | ¿Coincide? |
|---|---|---|---|
| **H-C1** (CelLIA frente a FedAvg a +1 h) | Nula o negativa | **Lineal: CelLIA algo mejor** (−0,009 a −0,011, 5 de 5, ≈ 1,5 %). **MLP: peor** (+0,012 a +0,016, 5 de 5) | En MLP sí; en lineal CelLIA queda mejor de lo previsto |
| **H-C2** (CelLIA + LKC ≈ mejor personalizada a +24 h, ±0,04) | ±0,04 | **Stuttgart:** +0,057 frente a Ditto (lineal) y +0,044 frente a FedRep (MLP), justo fuera del margen. **Berlín:** +0,22 (lineal) y +0,08 (MLP) | No |
| **H-C3** (órgano + sinapsis aportan sobre FedAvg + LKC a +24 h) | −0,008 a −0,017 | **Stuttgart: 0** (−0,000 y +0,002). **Berlín: en contra** (+0,009 y +0,064) | No |

**Lectura**
1. **A +1 h, CelLIA es competitivo pero no superior.** En lineal mejora un poco y de forma consistente a FedAvg, FedProx y FedRep. En MLP queda por detrás de FedAvg y FedRep. El techo central y las personalizadas (Ditto en lineal, FedRep en MLP) son las mejores.
2. **A +24 h con ICON, la ventaja de la selección no se confirma.** La corrección LKC sigue siendo la pieza útil: CelLIA + LKC mejora a CelLIA solo, en −0,05 en lineal y −0,09 en MLP en Stuttgart. Pero el órgano y las sinapsis ya no aportan nada sobre FedAvg + LKC, y en Berlín perjudican. Las federadas personalizadas (Ditto, FedRep) o el modelo local por sensor son mejores.
3. **En Berlín, a +24 h, las federadas lineales fallan:** de 1,59 a 1,70, frente a 1,27 del local. Solo hay 116 clientes y un único año de entrenamiento con ICON. Es una limitación del diseño de este bloque, con una ventana de entrenamiento muy corta.

## Prueba hacia atrás 2017–2018 (§15; enmienda 4)

Se entrena con 2019–2021 y se aplica a 2017–2018, con la ablación S0–S9 y el IDW. La regla mínima es de 14 días por estación en Stuttgart, a escala diaria, y de 336 filas en Berlín, a escala horaria. `results/prueba2_evaluacion/atras/`.

| Contraste | Stuttgart, diario (3 estaciones EEA con sensores emparejados) | Berlín, horario (9 estaciones) |
|---|---|---|
| H-A0: S8 frente al IDW de referencias | −0,104 (−4,4 %) [−0,40, +0,34] | −0,091 (−5,1 %) [−0,41, +0,24] |
| H-A1: órgano (S5) frente a región (S6) | −0,134 (−5,5 %) [−0,27, +0,06], mejora en 2 de 3 | +0,007 (+0,4 %) [−0,03, +0,05] |
| H-A2: S8 frente a S1 | −0,155 (−6,4 %) [−0,34, +0,03] | −0,029 (−1,7 %) [−0,08, +0,04] |
| H-A2b: vecinos (S3) frente a S1 | **−0,146 (−6,0 %) [−0,20, −0,11]**, 3 de 3 | +0,004 |
| Mejor conjunto | S9, + celda: 2,23 µg/m³ | S6, + vecinos + región: 1,69 µg/m³ |

**Lectura**
- Hacia atrás, con una red distinta y más densa en 2017–2018, **el contexto local sigue ayudando en Stuttgart** (−6 %), con el intervalo excluyendo el cero para los vecinos. **En Berlín no**, igual que en 2022–2025.
- El órgano solo mejora a la región en Stuttgart, y únicamente con 3 estaciones (sin significación). En Berlín, nada.
- Ninguna estrategia supera al IDW en un 10 %.

**Limitaciones**
- Stuttgart tiene solo 3 estaciones con sensores emparejados y datos diarios suficientes.
- En 2017–2018, el IDW de entrada en Stuttgart se calcula con valores diarios (enmienda 4c).

## Análisis exploratorios posteriores al registro

> **Todo lo de esta sección es exploratorio.** Se decidió y se hizo después de congelar el protocolo y de ver los resultados de la evaluación. No cambia ningún veredicto de las 12 hipótesis, no lleva corrección de Holm y debe leerse como generador de hipótesis para una prueba futura, no como confirmación.

### E1 · Ablación de las sinapsis en el bloque A federado

**Montaje.** La configuración congelada de CelLIA (lineal y MLP) frente a la misma con α = 0: los mismos órganos y los mismos hiperparámetros, pero sin mezcla entre órganos. Son los 10 trabajos de evaluación, con 3 semillas y la enmienda 2; el régimen anual se agrega por estación sobre los 4 años. Diferencia CelLIA − variante en µg/m³; IC 95 % por bootstrap de estaciones (semilla 3000). Script: `results/prueba2_desarrollo/analiza_explor_sinapsis.py`; tabla: `results/prueba2_exploratorio/sinapsis/analisis_sinapsis.csv`.

**Reproducibilidad.** El CelLIA recalculado coincide con el de la evaluación registrada con una diferencia ≤ 0,004 µg/m³ en todos los casos.

| Región | Régimen | Modelo | CelLIA − sin sinapsis | Mejor en | Sin sinapsis − FedProx |
|---|---|---|---|---|---|
| Stuttgart (7) | congelado | lineal | −0,164 [−0,37, +0,07] | 5 de 7 | +0,112 [−0,05, +0,29] |
| Stuttgart (7) | congelado | MLP | −0,224 [−0,44, +0,03] | 5 de 7 | **+0,267 [+0,07, +0,48]** |
| Stuttgart (7) | anual | lineal | **−0,191 [−0,36, −0,02]** | 5 de 7 | **+0,132 [+0,01, +0,26]** |
| Stuttgart (7) | anual | MLP | **−0,277 [−0,45, −0,10]** | 6 de 7 | **+0,289 [+0,10, +0,47]** |
| Berlín (16) | congelado | lineal | −0,207 [−0,55, +0,07] | 9 de 16 | +0,165 [−0,10, +0,48] |
| Berlín (16) | congelado | MLP | −0,146 [−0,49, +0,14] | 9 de 16 | +0,111 [−0,13, +0,40] |
| Berlín (16) | anual | lineal | −0,271 [−0,61, +0,00] | 8 de 16 | +0,224 [−0,04, +0,54] |
| Berlín (16) | anual | MLP | −0,180 [−0,45, +0,06] | 9 de 16 | +0,112 [−0,10, +0,36] |

**Lectura**
- Quitar las sinapsis empeora a CelLIA en los 8 casos, entre 0,15 y 0,28 µg/m³. El intervalo excluye el cero en los dos casos de Stuttgart con reentrenamiento anual.
- Sin sinapsis, el FL por órganos es peor que FedProx en los 8 casos. Es decir, **la ventaja de CelLIA federado sobre el FL estándar viene de las sinapsis, no de los órganos.**
- Matiz importante: las α congeladas son 0,9 (lineal) y 0,97 (MLP), así que cada órgano toma el 90–97 % de sus vecinos. CelLIA funciona como un modelo casi común, suavizado entre órganos parecidos. Las sinapsis aportan sobre todo porque **devuelven la puesta en común** que los órganos aislados pierden. Esto es coherente con H-A1: el órgano como partición tampoco aporta aquí.
- En Berlín la media está tirada por unas pocas estaciones: el signo favorece a CelLIA solo en 8–9 de 16.

### E2 · Bloque B por evento, con intervalos de confianza

**Montaje.** Se repitió la evaluación del régimen congelado de las 18 familias (la misma semilla 4000 y las mismas configuraciones congeladas) guardando, para cada evento, si recibe al menos una marca al umbral del 5 % de falsos. La unidad es el evento: un fallo inyectado sin contar los huecos, o un cambio real. IC 95 % por bootstrap pareado **por conglomerados de sensor** (los eventos de un mismo sensor salen juntos; 5000 réplicas, semilla 3000). Script: `results/prueba2_desarrollo/analiza_explor_B_evento.py`; tabla: `results/prueba2_exploratorio/B/analisis_B_porevento.csv`.

Esta tasa por evento («el evento recibe alguna marca») es más alta que la exhaustividad por día del registro, que cuenta los días marcados dentro del evento. Por eso las cifras no son comparables con la tabla de H-B1, aunque el orden sí lo es.

**Fallos detectados por evento** (CelLIA por órgano − rival):

| Región | Eventos (sensores) | CelLIA | − z robusto | − CUSUM | − votación | − HGB supervisado |
|---|---|---|---|---|---|---|
| Stuttgart | 3 453 (573) | 0,791 | +0,006 [−0,003, +0,015] | **−0,032 [−0,043, −0,021]** | +0,001 [−0,009, +0,013] | **+0,072 [+0,047, +0,099]** |
| Berlín | 1 856 (335) | 0,524 | **−0,290 [−0,34, −0,24]** | **−0,288 [−0,34, −0,24]** | **−0,255 [−0,31, −0,20]** | **+0,054 [+0,027, +0,083]** |

Por tipo de fallo, en Stuttgart, CUSUM saca la mayor ventaja en las derivas (−0,062 [−0,086, −0,038]). En Berlín, CelLIA es peor que las reglas de historia propia en los tres tipos: atascado −0,33, deriva −0,24 y desplazamiento −0,30.

**Cambios reales marcados como fallo** (por evento; un valor más bajo es mejor):
- Stuttgart: CelLIA 0,198 frente a 0,194 del z robusto (+0,004 [−0,000, +0,009]) y 0,207 de CUSUM; es peor que la votación (+0,034 [+0,025, +0,044]) y el HGB (+0,079).
- Berlín: CelLIA marca menos cambios reales que el z robusto (−0,064) y CUSUM (−0,075), pero porque marca menos de todo.

**Lectura**
- **La conclusión registrada se confirma con intervalos.** En Stuttgart, CelLIA por órgano empata con el z robusto propio y con la votación, y es peor que CUSUM con un intervalo que excluye el cero. H-B1 («igual o algo mejor») se sostiene solo como empate. En Berlín, el hundimiento (−0,29) está muy lejos de ser azar.
- CelLIA confunde los cambios reales tanto como las reglas de historia propia en la región de selección (H-B2), y no hay ninguna región donde detecte más y confunda menos a la vez.

### E3 · Árboles federados en el bloque A

**Montaje.**
- **FL horizontal de histogramas.** Los bins son globales; en cada nodo, cada cliente envía histogramas de gradiente y hessiano. Con los mismos bins equivale exactamente a un HGB entrenado con los datos juntos y ponderados, y así se simula (HGB con `sample_weight`). Usa las mismas variables S8 que el FL registrado.
- **Estrategias:**
  - árbol global;
  - jerárquico: k-medias de posición y objetivo (1−β)·grupo + β·todos;
  - CelLIA con árboles: un ensemble por órgano con sinapsis como mezcla de objetivos, (1−α)·L_o + α·Σ S[o,j]·L_j.
- **Selección** en Stuttgart (entrenamiento 2019–2020, validación 2021): 40 configuraciones por estrategia, más una 2.ª ronda de 20 con la rejilla ampliada para todas, porque había ganadores en el borde. Ganadores:
  - CelLIA: «lugar8», α = 0,99 — 1,548;
  - global: 1 600 árboles, hoja mínima 1 000 — 1,607;
  - jerárquico: β = 0,99 — 1,629.
- **Varios ganadores siguen en el borde** (α y β = 0,99; 1 600 árboles; hoja 1 000). No se hizo una 3.ª ronda.
- **Evaluación:** los 10 trabajos con 3 semillas, la enmienda 2 y la ablación sin sinapsis (α = 0).
- Script `results/prueba2_desarrollo/fl_arboles.py`; análisis `analiza_explor_arboles.py`; tabla `results/prueba2_exploratorio/arboles/analisis_arboles.csv`.

**MAE (µg/m³), media por estación** (régimen anual = media de 2022–2025):

| Estrategia | Stuttgart, congelado | Stuttgart, anual | Berlín, congelado | Berlín, anual |
|---|---|---|---|---|
| Árbol CelLIA (α = 0,99) | **1,450** | **1,504** | 1,673 | 1,684 |
| Árbol CelLIA sin sinapsis | 1,830 | 1,770 | **1,502** | 1,513 |
| Árbol global | 1,578 | 1,598 | 1,518 | 1,543 |
| Árbol jerárquico | 1,580 | 1,613 | 1,504 | 1,524 |
| CelLIA lineal (registrado) | 1,647 | 1,614 | 1,514 | **1,488** |
| FedProx lineal (registrado) | 1,700 | 1,669 | 1,554 | 1,536 |
| FedProx MLP (registrado) | 1,740 | 1,705 | 1,667 | 1,660 |
| Central MLP (registrado) | 1,710 | 1,717 | 1,533 | 1,530 |

**Diferencias emparejadas por estación** (IC 95 %; «mejor en» = estaciones donde la primera es mejor):

| Comparación | Stuttgart, congelado | Stuttgart, anual | Berlín, congelado | Berlín, anual |
|---|---|---|---|---|
| Árbol CelLIA − árbol global | **−0,128 [−0,20, −0,06]**, 6 de 7 | **−0,094 [−0,18, −0,01]** | +0,155 [−0,02, +0,34], 6 de 16 | +0,140 [−0,04, +0,32] |
| Árbol CelLIA − sin sinapsis | **−0,380 [−0,62, −0,14]** | **−0,266 [−0,47, −0,07]** | +0,171 [−0,08, +0,42] | +0,171 [−0,07, +0,41] |
| Árbol CelLIA − FedProx lineal | **−0,250 [−0,32, −0,19]**, 7 de 7 | **−0,164 [−0,29, −0,04]** | +0,119 [−0,16, +0,38] | +0,148 [−0,10, +0,38] |
| Árbol CelLIA − CelLIA lineal | **−0,197 [−0,27, −0,11]** | −0,110 [−0,21, +0,00] | +0,159 [−0,02, +0,32] | **+0,196 [+0,03, +0,36]** |
| Árbol global − FedProx lineal | **−0,122 [−0,17, −0,06]** | −0,071 [−0,15, +0,02] | −0,036 [−0,19, +0,08] | +0,008 [−0,10, +0,10] |
| Árbol global − FedProx MLP | **−0,162 [−0,23, −0,09]** | −0,107 [−0,21, +0,01] | **−0,149 [−0,26, −0,04]** | −0,117 [−0,24, +0,00] |

**Lectura**
1. **En Stuttgart, la región de selección, CelLIA con árboles es lo mejor de toda la prueba 2 en calibración federada.** Supera al árbol global, al jerárquico, a FedProx y al CelLIA lineal registrado, con intervalos que excluyen el cero; en el congelado gana en 6–7 de 7 estaciones. Sin sinapsis se hunde.
2. **En Berlín el resultado se invierte.** CelLIA con árboles es peor que el árbol global (+0,14 a +0,16) y peor que el CelLIA lineal registrado (+0,20 en el anual, con un intervalo que excluye el cero). La versión **sin** sinapsis es la mejor de los árboles en Berlín.
3. **Por qué, como hipótesis.** Con α = 0,99, el ensemble de cada órgano se entrena casi solo con los otros órganos parecidos. Elegido con 7 estaciones en Stuttgart, ese ajuste extremo (en el borde de la rejilla) no se transfiere. Es el mismo patrón que el detector de CelLIA en el bloque B: una configuración por órgano que funciona en la región de selección y falla en la externa.
4. **El árbol federado global sí es una mejora robusta sobre el FL con redes.** Es mejor o igual que FedProx en los 4 casos, claramente frente al MLP y en Stuttgart también frente al lineal. En Berlín empata con el lineal. Es una línea base que el protocolo registrado no tenía y que una prueba futura debería incluir.
5. **En Berlín, el mejor resultado sigue siendo el CelLIA lineal registrado (1,488)**, empatado con los árboles sin órganos o con órganos poco mezclados.

### E4 · Cuatro mejoras propuestas a la vista de los resultados

**Por qué y cómo.** Después de ver la evaluación se propusieron cuatro cambios, cada uno dirigido a un fallo concreto de la prueba 2. Se probaron con el mismo procedimiento que las estrategias registradas:
- **Selección solo en Stuttgart** (periodo de selección) y con la misma regla de elección del protocolo. En A y C, la regla anidada; en B, la máxima exhaustividad al 5 %; en R, el mínimo MAE en celdas pseudovacías.
- **Mismo presupuesto de búsqueda** que los rivales y **rejilla ampliada cuando el ganador quedaba en el borde**. En B también se amplió la del CUSUM registrado, que volvió a ganar con su configuración congelada.
- **Congelado antes de evaluar** (`results/prueba2_exploratorio/mejoras/mejoras_congeladas.json`).
- **Evaluación en los mismos trabajos, semillas y regímenes** que la registrada.

Advertencia: **Berlín ya no es una validación ciega.** Las mejoras se diseñaron conociendo sus resultados, aunque no se ajustó nada con sus datos. Una confirmación limpia exige una región o un periodo nuevos.

Código:
- Copias modificadas de los scripts registrados, generadas con `results/prueba2_desarrollo/mejoras_parchea.py`; los originales no se tocan.
- Congelación: `congela_mejoras.py`.
- Análisis: `analiza_mejoras.py`.
- Tabla: `results/prueba2_exploratorio/mejoras/analisis_mejoras.csv`.

#### A · Árbol global con corrección por órgano

**Idea.** E3 mostró que el árbol federado global es robusto y que CelLIA con árboles gana en Stuttgart pero se hunde en Berlín. La mejora parte del árbol global congelado y añade, para cada órgano, un árbol pequeño que corrige el residuo. Ese árbol se entrena con los pesos de las sinapsis y su corrección se encoge hacia cero: el factor ν solo se aplica si mejora el MAE de un 25 % de clientes de entrenamiento reservados de ese órgano; si no, la corrección se apaga y queda el árbol global. Así se busca la ganancia local de CelLIA sin su riesgo de transferencia.

**Selección.** 80 configuraciones en 2 rondas; la segunda amplió τ, la tasa de aprendizaje, la hoja mínima y ν porque la ganadora de la primera tocaba el borde. Ganadora, interior tras la ampliación: órganos entorno8, α = 0,9, τ = 2, ν = 1, árbol de residuo con 100 iteraciones, 15 hojas, hoja mínima de 1000 y L2 = 10. MAE de selección: 1,577, frente a 1,607 del árbol global y 1,548 de CelLIA con árboles.

**Control.** El árbol global se reproduce exactamente en los 10 trabajos (máx. |Δ| por pliegue = 0).

**MAE (µg/m³; por estación, enmienda 2, media de 3 semillas; anual = media de 2022–2025):**

| Estrategia | Stuttgart congelado | Stuttgart anual | Berlín congelado | Berlín anual |
|---|---|---|---|---|
| Árbol global + corrección por órgano | 1,553 | 1,570 | 1,514 | 1,538 |
| Árbol global (E3) | 1,578 | 1,598 | 1,518 | 1,543 |
| CelLIA con árboles (E3) | **1,450** | **1,504** | 1,673 | 1,684 |
| Árbol jerárquico (E3) | 1,580 | 1,613 | **1,504** | 1,524 |
| CelLIA lineal (registrado) | 1,647 | 1,614 | 1,514 | **1,488** |
| FedProx lineal (registrado) | 1,700 | 1,669 | 1,554 | 1,536 |

**Diferencias** (mejora − rival; IC 95 % bootstrap por estación; entre paréntesis, estaciones en que gana la mejora):

| Rival | Stuttgart congelado | Stuttgart anual | Berlín congelado | Berlín anual |
|---|---|---|---|---|
| Árbol global | −0,024 [−0,064, +0,007] (2/7) | −0,028 [−0,067, +0,002] (3/7) | −0,004 [−0,034, +0,031] (5/16) | −0,005 [−0,022, +0,008] (4/16) |
| CelLIA con árboles | **+0,104 [+0,032, +0,179]** | +0,066 [−0,009, +0,154] | −0,159 [−0,329, +0,004] (10/16) | −0,145 [−0,320, +0,031] (10/16) |
| FedProx lineal | **−0,146 [−0,206, −0,075]** | **−0,099 [−0,193, −0,003]** | −0,040 [−0,206, +0,087] | +0,003 [−0,107, +0,096] |
| CelLIA lineal | **−0,094 [−0,190, −0,010]** | −0,044 [−0,149, +0,074] | +0,000 [−0,107, +0,100] | +0,051 [−0,035, +0,157] |
| FedProx MLP | **−0,186 [−0,238, −0,132]** | **−0,135 [−0,229, −0,027]** | **−0,153 [−0,274, −0,036]** | **−0,122 [−0,250, −0,001]** |

**Lectura**
- **Cumple lo que se pedía en la transferencia.** En Berlín no reproduce el hundimiento de CelLIA con árboles (0,15–0,16 µg/m³ mejor, con el intervalo tocando el cero) y queda prácticamente igual que el árbol global. El encogimiento hace su trabajo: donde la corrección por órgano no ayuda, se apaga.
- **Pero la ganancia local es pequeña.** En Stuttgart mejora al árbol global en 0,02–0,03 µg/m³, con el intervalo rozando el cero y concentrada en 2–3 de las 7 estaciones, y queda lejos de CelLIA con árboles (+0,10 en el congelado, intervalo que excluye el cero).
- **Es la opción robusta entre los árboles,** como E7 en el bloque R: nunca es la peor, mejora siempre al FL con MLP y a FedProx en Stuttgart, y en Berlín empata con el árbol global, el jerárquico y el CelLIA lineal. No llega a ser la mejor en ninguna región.

#### B · CUSUM sobre el residuo espacial (familia 19)

**Idea.** Es el mismo CUSUM que gana en las dos regiones, pero aplicado al residuo de cada sensor frente a sus vecinos, no frente a la mediana regional. Un cambio real afecta también a los vecinos y se cancela en el residuo; un fallo no.

**Selección.** 52 configuraciones en 3 rondas (ampliando k y la ventana para las dos familias). Ganadora: los 8 vecinos más cercanos, k = 3 y ventana de 60 días, sin confirmación por el punto de rocío. Exhaustividad de selección: 0,387, frente a 0,440 del CUSUM.

**Control.** El CUSUM congelado se reproduce exactamente: 0 eventos con distinta detección en las dos regiones.

**Por día** (umbral del 5 % de falsos; «real marcado» = fracción de días de cambio real marcados como fallo; un valor más bajo es mejor; régimen congelado):

| Familia | Stuttgart: exhaustividad / real marcado | Berlín: exhaustividad / real marcado |
|---|---|---|
| 03 CUSUM (registrado) | **0,572** / 0,193 | **0,596** / 0,226 |
| 17 CelLIA por órgano (registrado) | 0,494 / 0,168 | 0,336 / 0,149 |
| 19 CUSUM sobre el residuo | 0,372 / **0,039** | 0,413 / **0,049** |

El régimen anual da lo mismo: 0,389 / 0,038 en Stuttgart y 0,412 / 0,062 en Berlín.

**Por evento** (19 − rival; IC 95 % por conglomerados de sensor):

| Región | Fallos detectados − CUSUM | Cambios reales marcados − CUSUM | Fallos − CelLIA | Cambios reales − CelLIA |
|---|---|---|---|---|
| Stuttgart | **−0,249 [−0,27, −0,23]** (0,574 frente a 0,823) | **−0,159 [−0,18, −0,14]** (0,049 frente a 0,207) | **−0,217** | **−0,150** |
| Berlín | **−0,206 [−0,23, −0,18]** (0,606 frente a 0,812) | **−0,173 [−0,20, −0,14]** (0,066 frente a 0,239) | **+0,082 [+0,02, +0,14]** | **−0,098 [−0,12, −0,07]** |

**Lectura**
- **No es mejor según el criterio registrado.** Detecta entre un 20 y un 25 % menos de fallos que CUSUM, en las dos regiones y en los tres tipos de fallo.
- **Pero resuelve el problema que H-B2 dejó abierto.** Marca como fallo solo el 4–7 % de los cambios reales, frente al 16–24 % de CUSUM, el z robusto y CelLIA, y lo hace igual en Stuttgart y en Berlín.
- **Se transfiere a Berlín sin perder nada**, como CUSUM y a diferencia de CelLIA por órgano. En Berlín supera a CelLIA en las dos cosas a la vez: detecta más fallos y confunde menos cambios reales, cosa que ningún detector registrado conseguía frente a él.
- **Uso práctico: los dos detectores en cascada.** CUSUM da el aviso y el residuo espacial decide si se aísla el sensor o si es un cambio real del entorno.
- El AUC global fallo frente a cambio real del 19 es más bajo (0,67–0,68 frente a 0,71). La ventaja está en la zona de umbral bajo, que es la que se usa.

#### C · CelLIA con cabeza personal (+24 h con ICON)

**Idea.** El cuerpo del modelo se federa por órganos con sinapsis, como en CelLIA; la última capa es propia de cada cliente y nunca se comparte, como en FedRep. Lleva además la corrección LKC opcional. El objetivo es juntar lo que ganó en H-C2 (la personalización) con la puesta en común de CelLIA.

**Selección.** 40 configuraciones por conjunto y modelo, igual que las demás. Ganadoras en C4 (con ICON):
- lineal: entorno8, α = 0,1, corrección de sesgo y pendiente;
- MLP: lugar8, α = 0,3, λ = 10 000.

Varios hiperparámetros quedan en el borde (τ = 0,25; λ = 10 000), igual que en la selección registrada del bloque C, donde no se amplió la rejilla.

**MAE en 2025 (°C), C4, media de 3 semillas:**

| Estrategia | Stuttgart, lineal | Stuttgart, MLP | Berlín, lineal | Berlín, MLP |
|---|---|---|---|---|
| CelLIA (registrado) | 1,437 | 1,437 | 1,685 | 1,409 |
| CelLIA + LKC (registrado) | 1,386 | 1,342 | 1,635 | 1,504 |
| **CelLIA con cabeza personal** | 1,400 | 1,320 | 1,480 | 1,531 |
| FedRep | 1,415 | **1,298** | 1,416 | 1,422 |
| Ditto | **1,328** | 1,358 | 1,687 | 1,441 |
| Local | 1,349 | 1,490 | **1,266** | 1,861 |
| Central | 1,429 | 1,390 | 1,358 | **1,316** |

**Diferencias por grupo de clientes** (5 grupos; rango entre grupos):
- Frente a CelLIA registrado: mejora en Stuttgart, −0,037 (lineal) y −0,117 (MLP), y en Berlín lineal, −0,205, en los 5 grupos. Empeora en Berlín MLP: +0,124.
- Frente a FedRep MLP en Stuttgart: +0,022 [+0,019, +0,026], peor en los 5 grupos.
- Frente al mejor de Berlín, el local lineal: +0,214.

**Lectura**
- La cabeza personal **mejora a CelLIA** en 3 de los 4 casos. Confirma que lo que faltaba a CelLIA en +24 h era la personalización.
- **No llega a las mejores.** En Stuttgart queda segunda, a 0,02 °C de FedRep; en Berlín, lejos del modelo local y del central.
- H-C2 sigue sin cumplirse.
- Las α elegidas son bajas (0,1–0,3): con cabeza personal, el cuerpo prefiere compartir poco entre órganos.
- Sin ICON (C0) no hay margen: todas las estrategias quedan entre 2,42 y 2,53 °C.

#### R · LKC combinada con el IDW (E7)

**Idea.** La LKC latente supera al kriging y empata con un IDW bien ajustado (H-R1). Si sus errores no coinciden, su media debería superar a las dos. E7 = w·LKC + (1 − w)·IDW, con w ∈ {0; 0,25; 0,5; 0,75; 1} elegida en la selección. La LKC usada es la congelada, con órgano (E5) o sin él (E6).

**w congelada:**
- resoluciones 6 y 7: w = 0, es decir, el IDW solo;
- resolución 8: w = 0,25;
- resolución 9: 0,5 con órgano (E5) y 0,25 sin él (E6).

En la selección, la mejora sobre el IDW era de solo 0,001–0,002 en log.

**Llegadas reales, emparejadas por sensor** (E7 sin órgano − rival; diferencia en log(1+PM2,5); IC 95 %):

| Región, resolución (llegadas) | Régimen | − IDW | − LKC sin órgano | − kriging |
|---|---|---|---|---|
| Stuttgart, 8 (51–52) | congelado | +0,003 [−0,003, +0,009] | **−0,021 [−0,039, −0,005]** | **−0,048** |
| Stuttgart, 8 | anual | +0,001 [−0,003, +0,006] | **−0,017 [−0,029, −0,004]** | **−0,047** |
| Stuttgart, 9 (74) | congelado | −0,001 [−0,004, +0,003] | **−0,011 [−0,021, −0,001]** | **−0,022** |
| Stuttgart, 9 | anual | +0,000 [−0,003, +0,003] | **−0,013 [−0,022, −0,004]** | **−0,026** |
| Berlín, 8 (66) | congelado | **−0,006 [−0,011, −0,001]** | +0,001 [−0,015, +0,016] | **−0,023** |
| Berlín, 8 | anual | **−0,009 [−0,015, −0,004]** | +0,007 [−0,008, +0,023] | **−0,099** |
| Berlín, 9 (109) | congelado | **−0,010 [−0,014, −0,005]** | +0,008 [−0,005, +0,022] | **−0,041** |
| Berlín, 9 | anual | **−0,008 [−0,013, −0,004]** | +0,005 [−0,008, +0,019] | **−0,051** |

Con la LKC con órgano (E5) el resultado es el mismo. En las resoluciones 6 y 7, E7 es el IDW.

**Lectura**
- **La combinación es la opción robusta.** En cada región iguala al mejor de los dos componentes y supera al otro con un intervalo que excluye el cero. En Stuttgart, la LKC sola era peor que el IDW y E7 la mejora; en Berlín, el IDW era peor que la LKC y E7 lo mejora.
- **Nunca es peor que ninguno de los dos.** Supera al kriging en todos los casos de las resoluciones 8 y 9.
- **No supera a la vez a los dos componentes.** La ganancia es la de no tener que elegir a ciegas entre LKC e IDW en una región nueva.
