# CelLIA · prueba 2 · procedimiento completo, paso a paso

Qué se hará, en qué orden y con qué controles, para que el estudio pueda repetirse desde cero. El diseño y sus motivos están en `docs/plan_prueba2.md`.

## Fase 0 · Preparación (sin mirar resultados)

1. **Carpeta propia.** Todo va en `notebooks_p2/`, `results/p2/`, `figures/p2/` y `docs/*_p2.md`. La prueba 1 (v1 y v2) no se modifica.
2. **Entorno.**
   - Fichero de requisitos con versiones exactas (`requirements_p2.txt`).
   - Elcano con su venv propio (`~/CelLIA_Meteo/.venv`), en CPU y sin usar la RTX 5090.
   - Se anota la versión de Python, numpy, torch, scikit-learn y h3 de cada máquina.
3. **Semillas.**
   - Base 3000 para calendarios y particiones.
   - 3000 para la búsqueda de hiperparámetros.
   - 10 semillas por estrategia en la evaluación.
   - Ninguna se ha usado en la prueba 1.
4. **Datos.**
   - Se reutilizan los ya descargados: Sensor.Community (SDS011, DHT22, BME280), UBA (PM2.5, PM10, NO₂, O₃) y DWD (10 min), del 2018-10-01 al 2019-09-30.
   - Se guarda el MD5 de cada fichero bruto en `data/raw/manifiesto_p2.csv`.
   - Si no están, el notebook 01 los descarga con el mismo código de la prueba 1.

## Fase 1 · Datos y estructura (notebooks 00–02)

5. **00_protocolo.** Lee la configuración. Comprueba que el bloque registrado no ha cambiado (hash). Escribe la fecha y la versión del código.
6. **01_datos.** Carga y depura:
   - **SDS011:**
     - lecturas fuera de 0–999 µg/m³ fuera;
     - PM2.5 > PM10 marcadas;
     - huecos, saltos y rachas atascadas detectados como en la prueba 1.
   - **Humedad y temperatura del mismo nodo** (emparejadas por posición, < 2 m), con HR limitada a 0–100 %.
   - **UBA:** PM2.5 horaria de las 8 estaciones con sensores cerca; las horas sin dato se excluyen.
   - **Pares sensor–estación:** cada sensor se asigna a su estación más cercana a < 1,5 km. DEBW099 y DEBW118 (a 1 km) forman un solo grupo.
   - **Informe de datos:** cobertura, número de pares, distancias, episodios de HR > 80 % y PM > 25 µg/m³ por periodo.
7. **02_territorio.** Construye el organismo completo:
   - **Teselado H3 de toda la región:**
     - resolución 7 donde no hay sensores;
     - 7/8/9 donde los hay, con la fusión y la división de la prueba 1.
   - **Descriptor de entorno de cada celda**, sacado de los rásteres: elevación, pendiente, posición topográfica, fracción urbana, arbolada, herbácea, de cultivo y de agua.
   - **Órganos territoriales** sobre todas las celdas, con o sin datos. Hay una variante por cada definición (lugar + entorno, solo lugar, solo entorno) y por cada número de órganos (3, 4, 5, 6, 8). Los órganos de menos del 5 % se fusionan con el más cercano.
   - **Tejido:** pesos entre celdas por distancia y por similitud de entorno.
   - Se guardan mapas del teselado, de los órganos y de las celdas vacías.

## Fase 2 · Búsqueda en el periodo de selección (notebooks 03–05)

En esta fase solo se usan datos de **octubre 2018 – marzo 2019**. Cada notebook comprueba con una aserción que no lee nada posterior.

8. **03_busqueda_calibracion (bloque A).**
   - **Particiones:**
     - entrenamiento con oct–ene;
     - validación con feb–mar;
     - en cada pliegue se deja fuera una estación (o el grupo del centro), cuyos sensores pasan a ser «sin referencia».
   - **Variables:**
     - propias: PM2.5, PM10, cociente, HR, término higroscópico h²/(1−h), T y hora;
     - del órgano: medianas horarias de PM2.5, PM10 y HR, y desviación frente al órgano y a los vecinos;
     - regionales: medianas horarias de toda la red.
   - **Familias:** lineal robusto, árboles por gradiente, árboles extremadamente aleatorios y red pequeña; versiones federadas (FedAvg y FedProx del lineal, árboles con histogramas federados); el modelo κ-Köhler; kriging/IDW; y el control trivial.
   - **Presupuesto:** 40 configuraciones por familia, muestreadas con la semilla 3000. Se buscan a la vez los hiperparámetros del algoritmo y la estructura (órganos, vecinos, variables, objetivo, modelo global o por órgano).
   - **Salida:** tabla con todas las configuraciones probadas, incluidas las que fallan, y la mejor de cada familia.
9. **04_busqueda_deteccion (bloque B).**
   - Se generan calendarios de fallos y de cambios reales con la semilla 3000 dentro de oct–mar.
   - Señales diarias: residuo propio, diferencia con vecinos, I de Moran local, Getis-Ord, coherencia del punto de rocío y forma de la señal.
   - Se buscan umbrales, ventana N, combinación de señales y modelo (reglas, Isolation Forest, autocodificador, logística), con 40 configuraciones por familia.
   - Criterio de elección: exhaustividad con un 5 % de aislamiento falso.
10. **05_busqueda_prediccion (bloque C).**
    - **Compuerta de margen, lo primero:** con los conjuntos de entrada C0–C3, ¿supera algún método a la persistencia por más del 10 %? Si ninguno lo hace, el bloque C se informa como «sin margen» y no se evalúa CelLIA en él.
    - Si pasa la compuerta, la búsqueda se hace con el mismo presupuesto para todas las líneas base federadas y para CelLIA, usando el ajuste en dos etapas.
11. **Compuerta de margen también en A y B.**
    - En A, la mejor estrategia no trivial debe superar a la mejor trivial por más del 10 % en el periodo de selección.
    - En B, la mejor debe superar al umbral fijo.

## Fase 3 · Registro (notebook 06)

12. **06_protocolo_congelado.** Se fija por escrito y con hash, antes de abrir abril–septiembre:
    - la configuración ganadora de cada familia en cada bloque (sin poder cambiarla después);
    - la línea base más exigente de cada indicador, elegida en el periodo de selección;
    - las hipótesis:
      - H-A1: el contexto del órgano mejora frente al contexto regional;
      - H-A2: el contexto del órgano mejora frente a no tener contexto;
      - H-R1: la LKC latente mejora el arranque de un sensor que llega a una celda vacía;
      - H-R2: el estado latente estima las celdas vacías al menos tan bien como el kriging;
      - H-B: las señales espaciales y entre variables mejoran la detección con el mismo aislamiento falso;
    - el efecto mínimo detectable de cada hipótesis, calculado con la varianza entre pliegues del periodo de selección;
    - la tabla de lecturas de cada resultado posible (§5 del plan).
    - Cualquier cambio posterior se registra como enmienda, con fecha y motivo, como en la prueba 1.

## Fase 4 · Evaluación, un solo disparo (notebooks 07–10)

13. **07_evaluacion_calibracion (A).**
    - Cada configuración congelada se reentrena con oct–mar y se evalúa en **abril–septiembre 2019**, dejando fuera cada estación o grupo.
    - Métricas: MAE (principal), sesgo, R², MAE con HR > 80 % y con PM2.5 > 25, y subconjunto a < 500 m.
    - Comunicación: bytes de pesos más bytes de contexto horario (lecturas compartidas con el órgano), por dispositivo y en total.
14. **08_reubicacion_y_mapa (R1–R4).**
    - **R1 (reubicaciones simuladas):** cada sensor se «instala» en una fecha del calendario en una celda tratada como vacía. Se mide el error en la primera hora, el día 1, la semana 1 y el mes 1, y los días hasta igualar a un sensor veterano. Se hace en temperatura y en PM2.5.
    - **R2 (celdas vacías):** se dejan fuera celdas enteras y se comparan el estado latente, kriging, IDW, la mediana del órgano y la regional. Se mide el MAE y si los intervalos cubren lo que dicen.
    - **R3:** los 5 traslados reales, de forma descriptiva.
    - **R4:** órganos territoriales frente a órganos solo con datos. Se mide su estabilidad (ARI) y su efecto en R1 y R2.
15. **09_evaluacion_deteccion (B).**
    - Calendarios nuevos en abril–septiembre.
    - Métricas: AUC fallo/cambio, exhaustividad con un 1 % y un 5 % de aislamiento falso, latencia, resultados por tipo y magnitud, y anomalías reales etiquetadas aparte.
    - Respuesta al fallo: solo alerta, agregación robusta (media recortada, mediana, Krum, mediana geométrica), aislar y desviar la inferencia, o desaprender. Se mide la contención y el coste en precisión.
16. **10_evaluacion_prediccion (C).** Solo si pasó la compuerta. Prequencial en abril–septiembre, como en la prueba 1.

## Fase 5 · Análisis y control (notebooks 11–12)

17. **11_ablaciones_y_controles.**
    - Cada pieza (contexto del órgano, tejido, modelo por órgano, LKC latente, control inmunitario), quitada de una en una y por pares.
    - Placebo de enlaces permutados.
    - Recursos igualados: mismo tráfico total y mismo cómputo.
    - Comprobación de fugas: ningún sensor de la estación dejada fuera interviene en el ajuste.
    - Sensibilidad: el ganador frente a las 5 configuraciones siguientes de su familia, para ver si el resultado depende de un hiperparámetro concreto.
18. **12_veredicto.**
    - Estadística: Wilcoxon con corrección de Holm dentro de cada bloque; IC por bootstrap por conglomerados (estación en A, sensor o evento en R1 y B, célula en R2).
    - Veredicto de cuatro valores por indicador y por mecanismo.
    - Comparación con la prueba 1.
    - Figuras: mapa del organismo con las celdas vacías, calibración por estación, curva de arranque tras la llegada de un sensor, ROC fallo/cambio, ablaciones.

## Fase 6 · Revisión y entrega

19. **Revisión adversarial.** ¿Qué explicación alternativa invalidaría cada resultado? Por ejemplo: «la referencia es de fondo y por eso gana la mediana», o «el periodo de evaluación es de verano y no tiene episodios húmedos». Para cada una, qué control la descarta.
20. **Informe final** (`docs/informe_final_p2.md`):
    - lectura crítica;
    - qué funciona, qué no y qué cambiar en el plan de la memoria;
    - lo no evaluado sin hardware ni red real.
21. **Registro de descartes y enmiendas**, al día.
22. **Reproducibilidad.**
    - Los notebooks ejecutados con sus salidas.
    - Una orden única para repetir todo, que ejecuta de 00 a 12 en orden en la escala `p2`.
    - Una escala de depuración pequeña (`p2_dev`) que corre en minutos en un portátil.

## Qué necesita otro grupo para repetirlo

- Los notebooks de `notebooks_p2/`, `config/config.yaml` y `requirements_p2.txt`.
- Acceso a internet la primera vez (el 01 descarga los datos públicos), o la carpeta `data/raw` con su manifiesto de MD5.
- Ejecutarlos en orden, 00 → 12. Tiempo estimado: unas 10–12 h en una CPU de 12 núcleos y unas 2 h la escala de depuración.
- Las cifras pueden variar algo entre máquinas (versiones de bibliotecas y número de hilos), pero no los veredictos. Se comprobará ejecutando el 01 y el 03 en las dos máquinas.

## Decisiones pendientes que cambian el procedimiento

1. **¿Qué bloques?** A + B, o A + B + C.
2. **¿Una segunda región para validación externa?** Por regla, no se cambia de región sin consultarte.
3. **¿Se amplía el periodo de PM2.5 (2017–2025)?** Daría más episodios húmedos, pero exige una descarga grande.
4. **¿Se añaden pronósticos ICON de DWD al bloque C?** También es una descarga nueva.

## Decisiones tomadas (27 nov)

1. **Bloques:** A + B + C.
2. **Segunda región para validación externa:** sí. Falta elegir cuál; los candidatos son regiones alemanas para mantener las mismas redes (Sensor.Community, UBA, DWD).
3. **PM2.5 ampliado a 2017–2025:** sí.
4. **Pronósticos ICON en el bloque C:** sí, con una limitación comprobada.
   - DWD solo publica en abierto las últimas pasadas de ICON.
   - Según la documentación de Open-Meteo, su archivo de pronósticos históricos tiene ICON Global desde el 24-11-2022 e ICON-EU desde el 29-07-2025.
   - Por tanto, el bloque C con ICON solo puede evaluarse a partir de finales de 2022. Para 2017–2022 se usará el bloque C sin ICON (C0–C3).
5. **Cómputo:**
   - **GPU:** la RTX 4070 Ti SUPER de elcano (libre; 16 GB sobran para estos modelos) para el motor federado portado a GPU y para las redes.
   - **CPU** (12 núcleos) para los árboles, el kriging y la estadística.
   - **RTX 5090:** solo si se confirma que está libre (ahora tiene un trabajo del usuario al 30 %).
6. **Disco en elcano:** quedan 76 GB libres (91 % ocupado).
   - Las descargas de 2017–2025 se filtran a las regiones al descargarlas.
   - Se convierten a Parquet y los brutos se guardan comprimidos.
   - Se hace un censo y una estimación del volumen antes de lanzarlas.

## Berlín: recorte y estaciones (27 nov)

- **Recorte:** 52,25–52,80 °N y 12,95–13,85 °E (unos 61 × 61 km, del mismo tamaño que el de Stuttgart).
- **UBA:** 29 estaciones dentro del recorte (Stuttgart: 14). Están en `data/raw/uba_p2/estaciones.json`. Las que miden PM2.5 se fijan con sus medidas.
- **DWD de 10 min:** 9 estaciones, varias cerradas antes de 2025 (Alexanderplatz en 2015, Kaniswall en 2020, Tegel en 2021). Con el periodo 2017–2025 quedan 6 activas todo el tiempo.
- **Riesgo de reproducibilidad detectado:** la API de UBA se ha trasladado de `www.umweltbundesamt.de/api/air_data/v3` a `luftdaten.umweltbundesamt.de/api/air-data/v3`. Las descargas de la prueba 1 dejarían de funcionar con la URL antigua. La prueba 2 usa la nueva, y la prueba 1 lo anotará en su README.

## Censo de Sensor.Community 2017–2025 (27 nov)

Censo hecho con la cabecera de cada zip mensual, que lista los sensores activos a principio de mes, para Stuttgart y Berlín. Resumen en `data/raw/sensor_community/censo/censo_p2_resumen.csv`.

**Sensores activos de media por mes**

| Región | Tipo | 2017 | 2019 | 2021 | 2023 | 2025 |
|---|---|---|---|---|---|---|
| Stuttgart | SDS011 (PM) | 269 | 677 | 642 | 506 | 382 |
| Stuttgart | DHT22 (T/HR) | 246 | 532 | 433 | 297 | 210 |
| Stuttgart | BME280 (T/HR/p) | 8 | 77 | 133 | 134 | 116 |
| Berlín | SDS011 | 52 | 287 | 353 | 312 | 261 |
| Berlín | DHT22 | 47 | 212 | 223 | 163 | 110 |
| Berlín | BME280 | 2 | 34 | 91 | 93 | 93 |

**Lectura**
- Berlín tiene **unas 2 veces menos sensores que Stuttgart** (Stuttgart es la ciudad donde nació la red), pero el doble de estaciones UBA.
- La red llega a su máximo en 2019–2020 y decrece después.
- En 2017 hay pocos sensores en Berlín (52 SDS011): el año útil para Berlín empieza en 2018.

**Volumen estimado de descarga** (ficheros diarios de los sensores de la región, con el tamaño medio medido en la prueba 1):
- Stuttgart: unos 14,8 GB.
- Berlín: unos 7,5 GB.
- Total: unos **22 GB**.

**Limitaciones**
- **SPS30 y SHT31 no tienen zip mensual** en el archivo, así que no entran en este censo. Se mantienen los tipos de la prueba 1 (SDS011, DHT22, BME280); los sensores de los otros tipos quedan fuera y se anota.
- **Dos cabeceras fallan siempre** (2021-04 DHT22 y 2021-06 BME280). Para esos meses se usa la unión de los sensores del mes anterior y del siguiente.

## Datos 2017–2025: descarga, procesado horario y auditoría (27–28 nov)

**Descarga** (en elcano, `data_p2/raw`). Están los 645 bloques mensuales por región y tipo, con 4,9 millones de ficheros diarios por sensor y **ningún fallido**:
- 3,33 millones de ficheros en Stuttgart y 1,60 millones en Berlín;
- un 7 % de días-sensor sin fichero, porque el sensor no emitía;
- en total 23 GB.

Tipos de sensor: en las dos regiones solo hay SDS011, DHT22 y BME280; no hay ningún SPS30 ni SHT31. Las redes oficiales:
- DWD: 9 estaciones en Stuttgart y 8 en Berlín.
- UBA con PM2.5: **10 estaciones en Stuttgart y 24 en Berlín**.

**Procesado horario** (`procesa_p2.py`). Usa las mismas reglas que la prueba 1:
- se descartan los valores fuera de rango físico;
- media horaria con al menos 6 lecturas para Sensor.Community y 4 de 6 para DWD;
- UBA pasa de CET a UTC con la hora de inicio del intervalo.

Se procesaron los 645 zips sin errores (1,1 GB).

**Auditoría año a año** (`audita_p2.py`). Las reglas de exclusión son las de la prueba 1:
- interior: amplitud diurna mediana menor de 2,5 °C y más de 14 °C en los días fríos;
- menos de 14 días con al menos 18 h de datos;
- posición mediana fuera de la región.

Además, un nodo PM sin sensor de temperatura y humedad no puede auditarse y queda excluido, igual que en la prueba 1. No se usa ninguna referencia de PM.

| Región | Año | Nodos T/HR | Interior | Menos de 14 días | Fuera | Nodos PM | PM válidos | PM sin T/HR | Horas PM válidas |
|---|---|---|---|---|---|---|---|---|---|
| Stuttgart | 2017 | 558 | 7 | 47 | 0 | 590 | 496 | 44 | 2,23 M |
| Stuttgart | 2018 | 812 | 7 | 26 | 1 | 878 | 767 | 78 | 4,57 M |
| Stuttgart | 2019 | 902 | 6 | 57 | 2 | 1 005 | 825 | 118 | 5,04 M |
| Stuttgart | 2020 | 888 | 4 | 57 | 0 | 970 | 797 | 118 | 4,99 M |
| Stuttgart | 2021 | 741 | 7 | 31 | 1 | 837 | 676 | 128 | 4,65 M |
| Stuttgart | 2022 | 639 | 6 | 22 | 0 | 739 | 585 | 129 | 3,98 M |
| Stuttgart | 2023 | 542 | 7 | 15 | 0 | 640 | 498 | 123 | 3,48 M |
| Stuttgart | 2024 | 483 | 6 | 20 | 0 | 561 | 435 | 103 | 3,01 M |
| Stuttgart | 2025 | 403 | 5 | 13 | 0 | 472 | 359 | 97 | 2,47 M |
| Berlín | 2017 | 142 | 1 | 13 | 0 | 155 | 126 | 15 | 0,45 M |
| Berlín | 2018 | 267 | 5 | 12 | 0 | 300 | 246 | 39 | 1,31 M |
| Berlín | 2019 | 437 | 2 | 46 | 0 | 504 | 384 | 74 | 2,08 M |
| Berlín | 2020 | 478 | 2 | 35 | 0 | 528 | 424 | 72 | 2,58 M |
| Berlín | 2021 | 408 | 5 | 17 | 1 | 458 | 368 | 67 | 2,47 M |
| Berlín | 2022 | 347 | 2 | 17 | 0 | 425 | 322 | 84 | 2,12 M |
| Berlín | 2023 | 325 | 5 | 22 | 0 | 415 | 289 | 102 | 1,96 M |
| Berlín | 2024 | 285 | 3 | 10 | 0 | 371 | 265 | 93 | 1,78 M |
| Berlín | 2025 | 247 | 2 | 8 | 0 | 322 | 225 | 87 | 1,54 M |

**Coherencia con la prueba 1.** La prueba 1 abarcaba octubre de 2018 a septiembre de 2019; aquí se audita por año natural.
- En 2019 hay 837 nodos T/HR válidos, frente a 852 en la prueba 1; 803 son comunes a las dos.
- 13 nodos válidos en la prueba 1 quedan excluidos en 2019, casi todos por tener menos de 14 días dentro del año natural.
- Interiores: 6 en la prueba 1 y 6 en 2019, con 4 comunes.

Las diferencias se explican por la ventana temporal, no por las reglas.

**Observaciones**
- La red de Sensor.Community alcanza su máximo en 2019–2020 y en 2025 ha bajado casi a la mitad: Stuttgart pasa de 825 nodos PM válidos a 359 y Berlín de 424 a 225.
- Entre el 10 y el 25 % de los nodos PM no tienen sensor de temperatura y humedad. Si se quisiera recuperarlos, habría que tomar la humedad de un nodo vecino; eso sería una variante que se registraría aparte.

Ficheros: `data_p2/processed/<región>/horario_pm/<año>.parquet` (PM, T y HR por nodo y hora, con la marca de exclusión), `auditoria_anual.parquet` y `results/prueba2_datos/auditoria_resumen.csv`.

## Pares sensor–estación de referencia (UBA PM2.5), 2017–2025

Cuenta los nodos PM válidos a menos de 300 m, 1 km y 3 km de una estación con PM2.5, con al menos 14 días de horas en común (`pares_p2.py`, `results/prueba2_datos/pares_uba.csv`).

| Año | Stuttgart <300 m (est./sens.) | Stuttgart <1 km | Stuttgart <3 km | Berlín <300 m | Berlín <1 km | Berlín <3 km |
|---|---|---|---|---|---|---|
| 2017 | — | — | — | 4 / 5 | 7 / 22 | 10 / 58 |
| 2018 | — | — | — | 3 / 6 | 9 / 40 | 13 / 122 |
| 2019 | 4 / 8 | 8 / 54 | 8 / 221 | 5 / 6 | 11 / 50 | 17 / 182 |
| 2020 | 4 / 6 | 8 / 48 | 8 / 196 | 5 / 9 | 13 / 60 | 17 / 205 |
| 2021 | 2 / 4 | 8 / 41 | 8 / 163 | 7 / 10 | 14 / 49 | 19 / 176 |
| 2022 | 3 / 6 | 7 / 38 | 8 / 140 | 6 / 9 | 12 / 45 | 18 / 150 |
| 2023 | 3 / 6 | 7 / 30 | 8 / 109 | 6 / 8 | 14 / 48 | 19 / 144 |
| 2024 | 3 / 5 | 7 / 23 | 8 / 85 | 7 / 9 | 12 / 41 | 18 / 120 |
| 2025 | 3 / 5 | 6 / 18 | 8 / 68 | 5 / 5 | 11 / 28 | 19 / 100 |

Estaciones con PM2.5:
- Stuttgart: 8, de las que 5 son de fondo y 3 de tráfico.
- Berlín: 21, de las que 9 son de fondo y 12 de tráfico.

**Limitación descubierta: Stuttgart no tiene PM2.5 horario de UBA antes del 1 de enero de 2019.** La API devuelve datos vacíos para 2017 y 2018; el PM10 sí existe desde 2017. La prueba 1 tenía la misma limitación: sus ficheros de octubre de 2018 a septiembre de 2019 empiezan el 1 de enero de 2019.

En consecuencia:
- En las búsquedas de desarrollo de `plan_prueba2.md`, §12–§14, el «entrenamiento de octubre a enero» solo tuvo etiquetas de **enero**. Fue un único mes de entrenamiento frente a los dos de validación, febrero y marzo. Esas búsquedas siguen siendo válidas como comparación entre métodos, porque todos tuvieron el mismo dato, pero los niveles absolutos de error son pesimistas.
- Con 2019–2025 en Stuttgart y 2017–2025 en Berlín, el protocolo definitivo usará años completos y los periodos se fijarán de nuevo antes del registro.
- Opción pendiente de decidir: el portal propio de LUBW podría tener PM2.5 horario de Stuttgart anterior a 2019.

### Búsqueda de PM2.5 de Stuttgart anterior a 2019 (28 nov)

**Qué se buscó**
1. **Archivo descargable de LUBW.** No se encontró ninguno con valores horarios históricos. LUBW publica medias anuales por estación en PDF («Jahreswerte») y datos actuales en su web.
2. **API de UBA con otros ámbitos:** media diaria (1), media horaria (2) y otro ámbito (6). Para 2018 devuelve vacío en DEBW013, DEBW099 y DEBW118.
3. **EEA Air Quality Download Service** (API `eeadmz1-downloads-api-appservice`, ficheros Parquet en `airquality-p-e1a`).
   - **dataGroup1, horario:** las estaciones de Stuttgart empiezan en 2021, y Berlín (DEBE010) en 2020. El PM2.5 horario de la API de UBA, que en Stuttgart arranca en 2019 y en Berlín en 2017, es la fuente más completa.
   - **dataGroup2, diario:** hay **PM2.5 diario desde 2013** en 4 estaciones de Stuttgart: DEBW013 y DEBW107, de fondo, y DEBW099 y DEBW118, de tráfico. Faltan entre 1 y 24 días al año. Copia en elcano: `data_p2/raw/eea_diario/`.
   - **Airbase (dataset 3):** datos diarios anteriores a 2013. No sirve.

**Conclusión: el PM2.5 horario de Stuttgart anterior a 2019 no existe en ninguna fuente pública consultada.** Todo indica que hasta 2019 LUBW medía el PM2.5 con captadores diarios y que entonces pasó a monitores continuos.

**Validez del dato diario.** Entre 2019 y 2025 se comparó el valor diario de la EEA con la media de los valores horarios de UBA del mismo día civil (CET, con al menos 18 h):

| Estación | Días | r | Media del diario | Media de los horarios | Diferencia media absoluta |
|---|---|---|---|---|---|
| DEBW013 | 2 548 | 0,970 | 8,86 | 8,96 | 0,98 |
| DEBW099 | 2 547 | 0,970 | 9,94 | 9,93 | 1,03 |
| DEBW107 | 2 541 | 0,986 | 8,43 | 8,28 | 0,55 |
| DEBW118 | 2 529 | 0,963 | 10,11 | 9,72 | 1,26 |

Las dos series son coherentes: sin sesgo apreciable y con una diferencia típica de alrededor de 1 µg/m³.

**Uso propuesto (a decidir antes del registro)**
- Stuttgart se calibra y se evalúa a escala horaria en 2019–2025.
- Los años 2017–2018 de Stuttgart se usan como **prueba adicional a escala diaria**: el modelo entrenado con datos posteriores se evalúa sobre la media diaria de 2017–2018 en esas 4 estaciones. Así se mide cómo generaliza hacia atrás en el tiempo, con una red de sensores distinta y más densa.
- Berlín tiene datos horarios desde 2017.
- Licencia: datos de la EEA, reutilizables con atribución según su política estándar de reutilización. Se confirmará el texto vigente antes de redistribuir.
