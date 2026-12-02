# CelLIA · prueba 2 · plan para revisar antes de registrar

27 de noviembre de 2026 · borrador. **No se ejecuta nada hasta que lo apruebes.** Una vez aprobado, se congela como protocolo, con hash y fecha, igual que en la prueba 1.

## 0. Por qué una prueba 2 y qué cambia

La prueba 1 (v1 confirmatoria y v2 exploratoria) mostró que, en la tarea elegida, la organización de CelLIA no aporta nada. Esa tarea era predecir la temperatura de cada sensor a +24 h, y en ella la persistencia del último valor iguala a todos los métodos aprendidos, así que no hay margen.

Por eso la prueba 2 cambia la **tarea**, no la idea. Busca tareas donde lo local sí importe y prueba ahí las tres piezas que salieron prometedoras o neutras:
1. la corrección local por agrupamiento parcial;
2. la distinción entre un fallo y un cambio real por su patrón espacial (P3);
3. las comunidades estáticas como base de los órganos.

**Regla nueva, aprendida de la prueba 1.** Antes de comparar CelLIA, cada tarea debe superar una **compuerta de margen**. En el periodo de selección, la mejor estrategia no trivial tiene que superar a la mejor trivial por más del objetivo de la memoria (10 %). Si no lo hace, la tarea se informa como «sin margen» y CelLIA no se evalúa en ella.

Se mantienen la región (Stuttgart), los datos ya descargados y la estadística de la prueba 1:
- unidad de inferencia: sensor, estación, célula o evento, nunca la lectura;
- Wilcoxon con corrección de Holm;
- IC por bootstrap por conglomerados;
- veredicto de cuatro valores.

## 1. Datos disponibles (comprobado)

| Recurso | Cantidad | Uso |
|---|---|---|
| Sensores SDS011 (PM2.5) a < 1,5 km de una estación UBA | 126 sensores, 8 estaciones (78 pares a < 1 km) | Bloque A: calibración con referencia real |
| Estaciones UBA con PM2.5 horario | 11 en la región (8 con sensores cerca) | Referencia del bloque A |
| Sensores de temperatura SC a < 2 km / < 5 km de DWD | 26 / 192 | Bloque A′ (secundario): sesgo de temperatura |
| Sensores de temperatura SC | 852, 1 año (2018-10 → 2019-09) | Bloques B y C |
| Fallos reales etiquetados y calendarios de fallos inyectados | Los de la prueba 1, con semillas nuevas | Bloque B |
| Estaciones DWD de 10 min | 9 | Entradas exógenas del bloque C y referencia de A′ |

**Limitación de potencia.** Solo hay 8 estaciones UBA. El bootstrap se hace por estación, así que solo se podrán distinguir efectos grandes. Calcularé el efecto mínimo detectable con los datos del periodo de selección y lo registraré antes de evaluar.

## 2. Bloques

### Bloque A · Calibración de PM2.5 de bajo coste frente a referencia (tarea principal)

**Tarea.** Estimar la PM2.5 «de referencia» de cada sensor SDS011, hora a hora, a partir de su lectura bruta y de la humedad y la temperatura de su mismo nodo.

**Por qué aquí importa lo local.** El SDS011 sobreestima mucho con humedad alta, por crecimiento higroscópico, y la magnitud depende del tipo de aerosol del sitio, de la instalación y del propio sensor.

**El caso de uso realista.** Solo unos pocos sensores tienen referencia al lado. La calibración tiene que **transferirse a los que no la tienen**. Eso es exactamente lo que el tejido y los órganos de CelLIA dicen hacer.

**Esquema de evaluación: dejar una estación fuera.** Para cada una de las 8 estaciones:
- sus sensores cercanos se tratan como **sin referencia**;
- se calibran solo con lo aprendido del resto de la red;
- se evalúan contra esa estación.

La unidad de evaluación es la estación y, dentro de ella, el sensor.

**Métricas.**
- Principales: MAE y sesgo frente a UBA.
- Secundarias: R² y error en episodios de humedad > 80 % y de PM2.5 > 25 µg/m³.

### Bloque A′ · Sesgo de temperatura de cada sensor (secundario)

**Tarea.** Estimar el sesgo sistemático de cada sensor de temperatura (instalación, sol, carcasa), evaluándolo con los 26–68 sensores que tienen una estación DWD a 2–3 km.

**Alcance.** Es más débil que A, porque la distancia mezcla el sesgo del sensor con la diferencia real entre sitios. Se informa de forma descriptiva si no supera la compuerta.

### Bloque B · Detección de fallos y distinción fallo / cambio real

**Tarea.** Clasificar cada día de cada sensor en tres clases: sano, fallo (desplazamiento, deriva, atascado o huecos) o cambio real (local, coherente con el entorno).

**Datos.** Se usan los fallos inyectados con calendarios nuevos y las anomalías reales etiquetadas.

**Métricas.**
- AUC fallo frente a cambio.
- Exhaustividad con una tasa fija de aislamiento falso del 1 % y del 5 %.
- Latencia de detección.
- Resultados por tipo y magnitud del fallo.

**Segunda parte: qué hacer tras detectar.** Se mide la contención (células sanas afectadas) y el coste en precisión.

### Bloque C · Predicción con información exógena (repetición de P1 con margen)

**Tarea.** Repetir la predicción de temperatura a +1 h y +24 h, añadiendo como entradas las observaciones recientes de las estaciones DWD.

**Compuerta.** Solo se evalúa CelLIA si algún método supera a la persistencia por más del 10 %.

**Propósito.** Comprobar si la conclusión de la prueba 1 era cosa de la tarea.

## 2bis. Qué se predice, con qué variables y con qué modelos

Variables disponibles, comprobadas en `data/processed/minimo_v2/horario.parquet` (resolución horaria):
- **Sensor.Community (SC):**
  - PM2.5 y PM10 brutos (SDS011): 986 sensores;
  - temperatura y humedad relativa (DHT22/BME280): unos 860 sensores;
  - presión (BME280): unos 65.
- **UBA:** PM2.5 (8 estaciones), PM10, NO₂ y O₃.
- **DWD:** temperatura a 2 m y a 5 cm, humedad relativa, punto de rocío y presión (9 estaciones).

De los 126 SDS011 a < 1,5 km de una estación UBA, **110 tienen sensor de humedad y temperatura en el mismo punto**: son los sensores evaluables del bloque A.

### Bloque A · calibración de PM2.5

**Qué se predice.** La PM2.5 horaria «de referencia» (µg/m³) en la posición del sensor y **en la misma hora**. Es una corrección, no un pronóstico.

**Verdad.** La PM2.5 horaria de la estación UBA más cercana. La distancia sensor-estación (0,07–1,5 km) añade un error de representatividad igual para todos los métodos. Además se informa del subconjunto a menos de 500 m.

**Entradas** (iguales para todas las estrategias):

| Variable | Fuente | Por qué |
|---|---|---|
| PM2.5 bruta | SDS011 del sensor | Señal a corregir |
| PM10 bruta y cociente PM2.5/PM10 | SDS011 del sensor | El cociente delata el crecimiento higroscópico y el tipo de aerosol |
| Humedad relativa | DHT22/BME280 del mismo nodo | Causa principal del sesgo del SDS011 |
| Temperatura y punto de rocío derivado | DHT22/BME280 del mismo nodo | Condensación y estado del aerosol |
| Hora del día (seno y coseno) | — | Ciclo de emisiones y de mezcla |
| Variante: humedad de la estación DWD más cercana | DWD | Para los 16 nodos sin sensor de humedad, y como control de la calidad del DHT22 |

No se usan NO₂, O₃ ni PM de la UBA como entrada: son la referencia, o solo existen en las estaciones.

**Modelos** (una misma familia para todas las estrategias federadas; los parámetros locales se indican aparte):

| Modelo | Forma | Parámetros |
|---|---|---|
| M0 · sin calibrar | ŷ = PM2.5 bruta | 0 |
| M1 · físico κ-Köhler | ŷ = a · PM2.5 / (1 + κ · h / (1 − h)), con h = HR/100 truncada en 0,98 | 2 |
| M2 · lineal ampliado | ŷ = β₀ + β₁·PM2.5 + β₂·PM2.5·h²/(1−h) + β₃·PM10 + β₄·T + β₅·h | 6 |
| M3 · red pequeña (MLP) | 2 capas ocultas de 16, con las entradas de la tabla | ≈ 450 |
| M4 · LightGBM | Solo centralizado, como cota superior | — |

**Qué es local en cada sensor.** Un desplazamiento y un factor de escala (2 parámetros) sobre la salida del modelo compartido. Es lo que estiman la corrección local de CelLIA (agrupamiento parcial) y las variantes personalizadas de FL.

**Quién entrena con etiqueta.** Solo los sensores de las 7 estaciones que no se dejan fuera (unos 95). Los demás SDS011 de la región no tienen verdad. En las estrategias que lo permiten (tejido de CelLIA, kriging, GWR, modelo jerárquico) reciben la calibración por transferencia. En las federadas simples reciben el modelo global. Variante semisupervisada: coherencia con los vecinos como pérdida adicional para los sensores sin etiqueta.

**Métricas.** MAE (principal), sesgo y R² frente a UBA, y MAE con HR > 80 % y con PM2.5 > 25 µg/m³.

### Bloque A′ · sesgo de temperatura

**Qué se estima.** El sesgo sistemático de cada sensor SC: la mediana en el periodo de selección de T_sensor − T_DWD, con T_DWD corregida por altitud con 6,5 K/km.

**Verdad.** La misma diferencia en el periodo de evaluación, solo para los sensores a < 3 km de una estación DWD (68).

**Entradas.** Serie del sensor, serie DWD más cercana, altitud, entorno (urbano, arbolado…) y hora del día (el sesgo por sol es diurno).

**Estimadores.**
- Cero.
- Media global.
- Sesgo propio sin agrupar.
- Agrupamiento parcial con vecinos por distancia, por entorno o por ambos (tejido).
- Kriging del sesgo.
- Modelo jerárquico por tipo de entorno.

### Bloque B · detección de fallos

**Qué se predice.** Para cada sensor de temperatura y cada día, una de tres clases: sano, fallo o cambio real. Se obtiene una puntuación continua y una decisión.

**Verdad.**
- Fallos inyectados (desplazamiento, deriva, atascado, huecos) y cambios reales inyectados (desplazamiento coherente en una célula y sus vecinas), con calendarios nuevos.
- Las anomalías reales etiquetadas, como prueba aparte.

**Entradas** (resumen diario por sensor):

| Señal | Cálculo |
|---|---|
| Residuo propio | Error del predictor a +1 h del sensor (el modelo compacto de la prueba 1) frente a su historia: z robusto |
| Residuo frente a vecinos | Diferencia con la mediana de los sensores a < 3 km o de la misma célula |
| Coherencia espacial | I de Moran local y Getis-Ord Gi* de los residuos |
| Coherencia entre variables | Punto de rocío del sensor (T, HR) frente al de la DWD más cercana |
| Indicadores de forma | Varianza intradiaria (atascado), fracción de huecos, pendiente de la deriva en 7 días |

**Modelos.**
- Las reglas de la tabla de estrategias.
- Isolation Forest y un autocodificador sobre el vector de señales.
- Regresión logística supervisada, como cota superior, entrenada con los fallos inyectados del periodo de selección.

**Métricas.**
- AUC fallo/cambio.
- Exhaustividad con un 1 % y un 5 % de aislamiento falso.
- Latencia en días.
- Contención (células sanas afectadas) y coste en precisión de cada respuesta.

### Bloque C · predicción de temperatura con información exógena

**Qué se predice.** La temperatura horaria del propio sensor a **+1 h y +24 h**, como en la prueba 1.

**Entradas.**

| Conjunto | Variables |
|---|---|
| C0 (prueba 1) | Últimas 24 h de la temperatura del sensor y hora del día |
| C1 | C0 + últimas 24 h de la humedad del sensor |
| C2 | C1 + últimas 24 h de las 3 estaciones DWD más cercanas: temperatura, humedad, punto de rocío y tendencia de presión |
| C3 | C2 + altitud y entorno de la célula (estáticos) |

**Modelos.**
- Persistencia, climatología horaria y media de vecinos.
- Autorregresivo lineal con exógenas (ARX).
- La red compacta de la prueba 1 (convoluciones dilatadas) con más canales de entrada.
- LightGBM centralizado, como cota superior.

**Limitación conocida.** Sin pronósticos numéricos (por ejemplo DWD ICON), predecir a +24 h a partir solo de observaciones tiene poco margen sobre la persistencia, y es probable que C no supere la compuerta. Añadir ICON supondría una descarga nueva que no está en este plan.

## 3. Estrategias que se comparan

Se incluyen todas las familias razonables con los datos disponibles. Todas comparten:
- particiones y periodo de selección;
- presupuesto de ajuste: mismo número de configuraciones, con ajuste en dos etapas;
- presupuesto de comunicación, informado por dispositivo y por sistema, y usado también como restricción al elegir configuraciones.

### Bloque A (calibración)

| Familia | Estrategias |
|---|---|
| Triviales | (1) sin calibrar; (2) factor global constante; (3) corrección higroscópica física (κ-Köhler) con κ global; (4) corrección de la estación de referencia más cercana |
| Centralizadas (cota superior, sin privacidad) | (5) regresión lineal global (bruto, HR, HR², T); (6) κ-Köhler con κ ajustado; (7) potenciación por gradiente (LightGBM); (8) red pequeña (MLP) |
| Locales | (9) calibración individual solo para los sensores con referencia (oráculo, cota superior); no transferible |
| Espaciales y estadísticas, sin FL | (10) interpolación IDW de la corrección; (11) kriging de la corrección; (12) regresión geográficamente ponderada (GWR); (13) modelo jerárquico bayesiano: sensor ⊂ sitio ⊂ tipo de entorno; (14) vecino más similar en entorno, no en distancia |
| Federadas | (15) FedAvg; (16) FedProx; (17) SCAFFOLD; (18) Ditto (personalizado); (19) IFCA; (20) CFL; (21) FL jerárquico por distancia; (22) FL con comunidades estáticas; (23) FL con capa local fija (FedRep / FedPer) |
| CelLIA y variantes | (24) completo; (25) solo corrección por agrupamiento parcial con λ de la rejilla; (26) agrupamiento parcial con pesos del tejido por distancia, por entorno o por ambos; (27) comunidades estáticas frente a órganos dinámicos; (28) con y sin sinapsis; (29) con y sin control inmunitario sobre los sensores de calibración |
| Ablaciones | Cada mecanismo de CelLIA, de uno en uno y por pares, y su versión ingenua (como en la prueba 1) |

Modelos: lineal con términos de humedad y la red compacta de la prueba 1 adaptada. La misma familia de modelo para todos los métodos federados.

### Bloque B (detección y respuesta)

| Familia | Estrategias de **detección** |
|---|---|
| Por sensor | (1) umbral fijo; (2) z robusto (MAD) sobre su propia historia; (3) CUSUM; (4) umbral conforme por sensor |
| Frente a vecinos | (5) diferencia con la mediana de los vecinos; (6) diferencia con la predicción del tejido; (7) I de Moran local (P3); (8) Getis-Ord Gi* |
| Entre variables | (9) coherencia temperatura / punto de rocío / humedad |
| Aprendidas | (10) Isolation Forest; (11) autocodificador pequeño; (12) regresión logística sobre todas las señales (cota superior) |
| Combinaciones | (13) una señal persistente (CelLIA v1); (14) dos señales (CelLIA v2); (15) votación 2 de 3; (16) Moran + entre variables |

| Familia | Estrategias de **respuesta** |
|---|---|
| Sin aislar | (a) solo alerta; (b) media recortada; (c) mediana; (d) Krum; (e) mediana geométrica |
| Aislando | (f) aislar y desviar la inferencia al órgano; (g) aislar y desaprender (restar o reentrenar) |
| Mixtas | (h) agregación robusta + alerta (contingencia de la memoria) |

### Bloque C (predicción con información exógena)

Se comparan:
- las líneas base de la prueba 1: persistencia, climatología, media de vecinos, local, central, FedAvg, FedProx, Ditto, IFCA, CFL, jerárquico y comunidades estáticas;
- CelLIA v2;
- con y sin las entradas DWD, para separar el efecto de la información del efecto de la organización.

## 4. Diseño estadístico y controles

- **Semillas:** nuevas (base 3000) y 10 por estrategia; en el bloque A, además, las 8 particiones de dejar una estación fuera.
- **Selección e informe:**
  - Toda la selección se hace en el periodo octubre 2018 – marzo 2019 (ajuste, λ, umbrales).
  - La evaluación se hace en abril – septiembre 2019, que nunca se mira antes.
  - En el bloque A, también en la estación que se deja fuera.
- **Línea base más exigente:** en cada indicador, CelLIA se compara con la mejor estrategia no oráculo en el periodo de selección, elegida antes de evaluar.
- **Controles de alternativas:**
  - placebo de enlaces permutados para el tejido;
  - recursos igualados (mismo tráfico total y mismo cómputo);
  - estrategia trivial más fuerte;
  - fuga entre estaciones (se comprueba que ningún sensor de la estación dejada fuera interviene en el ajuste).
- **Compuerta de margen** por tarea (§0) y efecto mínimo detectable registrado.
- **Multiplicidad:** Holm dentro de cada bloque. Las comparaciones entre familias se marcan como exploratorias.

## 5. Qué significará cada resultado (fijado antes)

| Resultado | Lectura para el plan |
|---|---|
| A supera la compuerta y CelLIA (agrupamiento parcial + tejido) gana a FL y a kriging/GWR | La transferencia de correcciones es el valor de CelLIA; P1 debería centrarse en calibración |
| A supera la compuerta, pero kriging, GWR o el modelo jerárquico bayesiano igualan a CelLIA | La idea sirve, pero no necesita FL ni la organización completa; simplificar |
| A supera la compuerta y gana el FL simple (FedAvg / FedRep) | La organización sobra también donde lo local importa; recortar el plan |
| B: Moran o entre variables mejora la detección a igual aislamiento falso | El control inmunitario tiene base; rediseñar su decisión con esas señales |
| C no supera la compuerta ni con DWD | Confirma que la predicción de temperatura no es una tarea útil para P1 |

## 6. Ejecución y coste estimado

- **Desarrollo:** notebooks nuevos en `notebooks_p2/`, sin tocar la prueba 1. Primero una escala de depuración en el portátil y después la ejecución en elcano (CPU, sin la RTX 5090).
- **Estimación en elcano:**
  - A: modelos pequeños, unas 2–3 h para todas las estrategias y particiones;
  - B: reutiliza el motor, unas 3–4 h;
  - C: unas 5 h.
- **Datos:**
  - A necesita procesar los SDS011, humedad del mismo nodo incluida (ya descargados);
  - C necesita las series DWD de 10 min (ya descargadas).
  - No hay descargas nuevas.
- **Entregables:** notebooks ejecutados, tablas, figuras por bloque, informe de veredicto por bloque, comparación con la prueba 1 y registro de lo descartado.

## 7. Decisiones abiertas

1. ¿Los tres bloques, o empezar por A (el más prometedor) y B?
2. ¿Se queda la región (Stuttgart) o se añade otra para validación externa? Antes del cambio de región se consulta, como en la prueba 1.
3. ¿Se amplía el periodo (2017–2025) en el bloque A? Con un año, las 8 estaciones dan pocos episodios de humedad alta con PM elevada.

## 8. Desarrollo del bloque A: algoritmos probados (27 nov, solo periodo de selección)

> **Qué es y qué no es.** Esto es desarrollo, no evaluación. Sirve para decidir qué algoritmos entran en el protocolo:
> - entrenamiento con oct 2018 – ene 2019 y medida en feb – mar 2019;
> - la estación (o el par DEBW099 + DEBW118, a 1 km) se deja fuera, así que sus sensores no tienen referencia;
> - **abril – septiembre 2019 no se ha tocado** y queda para la evaluación registrada.
>
> 88 sensores evaluables (con humedad en el nodo y datos en el periodo) y 7 pliegues. IC por bootstrap sobre los pliegues.
>
> Código: `results/prueba2_desarrollo/dev_calib.py`. Tablas: `results/prueba2_desarrollo/dev_calibracion_*.csv`.

**Algoritmos nuevos**

Todos usan datos brutos de la red, nunca la referencia de los sensores evaluados.
- **Variables del órgano:** en cada hora, la mediana de PM2.5, PM10 y humedad de los sensores del mismo órgano, y la desviación del sensor frente a esa mediana y frente a sus 8 vecinos.
- **Firma higroscópica sin referencia:** para cada sensor, la pendiente de su desviación frente a los vecinos según la humedad, estimada en oct – ene. Mide cuánto exagera ese sensor con humedad alta sin necesitar referencia.
- **Órganos:** k-medias sobre lugar y entorno, con fusión de los de menos del 5 %. Dan 4 órganos de 127 a 287 nodos.

**Resultado (MAE medio por pliegue, µg/m³)**

| Estrategia | MAE | Frente al lineal global (~FedAvg) |
|---|---|---|
| A2 · árboles con variables propias + variables del órgano | **3,54** | +44,9 % [+33,9, +51,4] |
| A3 · A2 + firma higroscópica | 3,54 | +44,9 % |
| A5 · A2 con un modelo por órgano | 3,62 | +43,6 % |
| A1 · lineal + variables del órgano | 3,65 | +43,2 % |
| C1 · **solo** la mediana del órgano, sin el propio sensor | 3,71 | +42,2 % |
| A4 · A1 + tejido (corrección prestada por las vecinas) | 3,74 | +41,8 % |
| C4 · árboles + mediana de toda la región, sin órgano | 3,79 | +41,1 % |
| C3 · solo la mediana regional | 4,05 | +37,0 % |
| S4 · árboles solo con variables propias (central) | 4,75 | +26,0 % |
| S0 · sin calibrar | 5,98 | +7,0 % |
| S3 · lineal global (~FedAvg) | 6,43 | 0 |
| S7 · lineal por órgano + tejido (CelLIA v2) | 6,53 | −1,6 % |
| S6 · lineal por órgano (comunidades estáticas) | 6,68 | −3,9 % |
| S5 · lineal + interpolación IDW del desplazamiento | 6,69 | −4,1 % |
| S2 · κ-Köhler global | 7,04 | −9,4 % |

**Comparaciones que deciden la lectura**

| Pregunta | Comparación | Diferencia | Pliegues a favor |
|---|---|---|---|
| ¿Aporta el contexto del órgano? | A2 frente a S4 | **+23,2 % [+11,5, +34,1]** | 6/7 |
| ¿Es mejor el órgano que la región entera? | C1 frente a C3 | **+8,3 % [+2,6, +14,4]** | 6/7 |
| ¿Lo es también con el propio sensor? | A2 frente a C4 | +6,6 % [+0,2, +12,8] | 5/7 |
| ¿Aporta el propio sensor además del órgano? | A2 frente a C1 | +4,8 % [+0,9, +9,0] | 6/7 |
| ¿Es mejor un modelo por órgano que uno global? | A5 frente a A2 | −3,0 % [−17,7, +10,3] | 4/7 |
| ¿Aporta el tejido? | A4 frente a A1 | −2,1 % [−10,3, +3,3] | 5/7 |
| ¿Son mejores 8 vecinos que el órgano? | C2 frente a C1 | −4,7 % [−13,6, +3,9] | 2/7 |

**Lectura**
1. **Lo que más ayuda es lo que el órgano sabe en cada hora, no un modelo propio por órgano ni el tejido.** La mediana del órgano predice la referencia mejor que el propio sensor: 3,71 frente a 4,75. Juntar las dos fuentes da el mejor resultado.
   Tiene sentido físico: a escala de kilómetro, la PM2.5 horaria la domina el fondo regional, y la mediana de muchos sensores baratos promedia su ruido.
2. **Agrupar en órganos aporta frente a usar toda la región: +8 %, con el IC por encima de cero.** Es la primera evidencia favorable a la idea de órgano en las dos pruebas, aunque en un papel distinto del de la memoria: el órgano como **proveedor de contexto**, no como unidad de modelo.
3. **El tejido y el modelo por órgano no aportan**, igual que en la prueba 1. La corrección prestada por las vecinas (S7, A4) no mejora nada.
4. **La física κ-Köhler y los modelos lineales generalizan mal de invierno (oct–ene) a final de invierno (feb–mar)**: sesgo de −5 a −7 µg/m³. Los árboles con contexto lo reducen a −0,7 / −1,0.
5. **La firma higroscópica no añade nada** a las variables del órgano.

**Cautelas**
- 7 pliegues y 88 sensores: los IC son anchos.
- El periodo de desarrollo es corto y de invierno.
- La verdad es una estación a 0,1–1,5 km, que mide un fondo urbano o de tráfico. Una parte del éxito de la mediana del órgano puede deberse a que la referencia también es «de fondo».
- **Comunicación y privacidad:** las variables del órgano exigen que cada sensor comparta cada hora su lectura bruta (o una agregación segura) con el órgano. Es otro tipo de tráfico que el FL de pesos: unos pocos bytes por hora y sensor, que se contarán en el indicador de comunicación.

**Propuesta para el protocolo del bloque A**
- Registrar como estrategias principales A2, C1, C4, A5 y A4, y como referencias S0, S3, S4 y S6–S7.
- Hipótesis registrada: «el contexto del órgano mejora la calibración frente al contexto regional (A2 > C4) y frente a no tener contexto (A2 > S4)».
- La versión federada de A2 entrena los árboles con FL (histogramas federados) o, como alternativa más simple y comparable, el lineal A1 con FedAvg.

## 9. Cobertura completa: células y órganos también donde no hay datos

**Idea (del investigador principal).**
- Ninguna zona del área de interés se queda sin LKC.
- Las células sin sensores existen igualmente y pertenecen a un órgano.
- Cuando un sensor llega a una de esas zonas (nuevo o reubicado), toma desde el primer momento el modelo del órgano y el estado de su célula.

**Situación actual (comprobada).**
- Con H3 de resolución 8, la región tiene 5 573 celdas y solo 521 (9 %) tienen sensor.
- Con resolución 7: 797 celdas, 275 con sensor (35 %).
- En la prueba 1, las células y los órganos solo existían donde había datos.
- El entorno (elevación, pendiente, posición topográfica, usos del suelo) sí está disponible en toda la región (`data/raw/entorno/rasters_region.npz`).

**Cómo se construye**
1. **Teselado completo.** Todas las celdas del área tienen LKC: resolución 7 donde no hay sensores y la de la prueba 1 (7/8/9, con fusión y división) donde los hay. Cada LKC lleva su descriptor de entorno, calculado de los rásteres.
2. **Órganos territoriales.** Los órganos se definen sobre todas las celdas, con o sin datos, a partir de lugar y entorno. Así cada celda vacía pertenece a uno (o a dos, con pertenencia múltiple en las fronteras). Las celdas con datos pueden afinar después la pertenencia.
3. **Estado de una LKC sin datos ("latente").**
   - El modelo de su órgano.
   - Una corrección *a priori*: la media de las células con datos más parecidas por entorno y distancia (tejido), con su varianza.
   - El contexto del órgano en cada hora (la mediana de sus sensores), que en la calibración de PM2.5 fue lo que más ayudó (§8).
   - Con eso, la célula produce una estimación con incertidumbre aunque no tenga sensores. Como subproducto se obtiene un **mapa de toda la región**.
4. **Llegada o traslado de un sensor.**
   - El sensor se registra en la LKC de su nueva posición y descarga el modelo del órgano y el estado de la célula.
   - Predice desde la primera hora.
   - La corrección local se actualiza con sus datos por agrupamiento parcial: pesa poco al principio y más a medida que acumula datos.
   - Si se traslada a otro órgano, su historia no se arrastra: la célula de origen conserva lo que aprendió y la de destino lo recibe con el estado de su sitio.

**Cómo se prueba**

| Prueba | Qué se simula | Verdad | Estrategias comparadas |
|---|---|---|---|
| **R1 · reubicación simulada** | Un sensor se «instala» en una celda que hasta entonces se trataba como vacía: su historia y la de su celda se ocultan al organismo. Una o dos reubicaciones por sensor, en fechas del calendario | Las lecturas del propio sensor (temperatura, prueba 1) o la UBA (PM2.5, sensores cerca de una estación) | Modelo global; copia de la celda ocupada más cercana; modelo del órgano sin corrección; órgano + corrección a priori del tejido; órgano + contexto horario; órgano + tejido + contexto (completo) |
| **R2 · mapa en celdas vacías** | Validación cruzada dejando fuera celdas enteras: se estima cada hora el valor de una celda con sensor sin usar sus datos | Lectura de ese sensor (temperatura); UBA en las celdas de estación (PM2.5) | IDW; kriging; mediana del órgano; órgano + entorno (estado latente); mediana regional |
| **R3 · traslados reales** | Los 5 sensores que se movieron de verdad | Sus lecturas tras el traslado | Las mismas que en R1 (solo descriptivo: n = 5) |
| **R4 · órganos territoriales frente a órganos con datos** | Mismas células con datos, con órganos definidos sobre todo el territorio o solo sobre las celdas ocupadas | — | Estabilidad de los órganos (ARI) y efecto en R1 y R2 |

**Métricas.**
- R1: error en la primera hora, en el día 1, en la semana 1 y en el mes 1 tras la llegada; días hasta igualar a un sensor «veterano».
- R2: MAE y cobertura de los intervalos (si la incertidumbre de la LKC latente está bien calibrada).
- R4: también el coste en memoria y en mensajes de mantener LKC sin datos.

**Hipótesis que se registrarían**
- H-R1: un sensor que llega a una celda vacía predice mejor desde el primer día con el estado de la LKC latente (órgano + tejido + contexto) que con el modelo global o copiando la celda ocupada más cercana.
- H-R2: el estado latente estima las celdas vacías al menos igual de bien que el kriging, y con incertidumbre calibrada.

## 10. Búsqueda de algoritmos e hiperparámetros (regla general de la prueba 2)

**Objetivo.** Probar muchas combinaciones de algoritmo, hiperparámetros y estructura del organismo, y quedarse con las mejores, sin que la búsqueda en sí favorezca a nadie.

**Reglas**
1. **El mismo presupuesto para cada familia**: igual número de configuraciones (40), muestreadas al azar con semilla fija (3000) de su espacio de búsqueda. Una estrategia no puede parecer mejor solo por haberse ajustado más.
2. **Elección solo en el periodo de selección.** En el bloque A se entrena con oct–ene y se valida con feb–mar sobre la estación dejada fuera. El código comprueba que no lee nada a partir del 1 de abril de 2019.
3. **Un único disparo en evaluación.** La mejor configuración de cada familia se congela y se registra con su hash. Se evalúa una sola vez en abril–septiembre. La cifra de desarrollo del ganador es optimista (maldición del ganador) y no se informa como resultado.
4. **La estructura también se busca, y con el mismo muestreo para todas las familias**:
   - definición del órgano (lugar + entorno, solo lugar, solo entorno) y número de órganos (3–8);
   - número de vecinos (4, 8, 16);
   - conjunto de variables (propias; + regionales; + del órgano; + órgano y región; solo órgano);
   - transformación del objetivo (bruto o logarítmico);
   - un modelo global o uno por órgano.
5. **Todo se guarda**, incluidas las configuraciones que fallan o salen peor (`busqueda_calibracion.csv`), para poder ver cuánto depende el resultado de los hiperparámetros.

**Familias y espacio del bloque A**

| Familia | Hiperparámetros |
|---|---|
| Lineal robusto (Huber) | ε, regularización, interacciones con la humedad |
| Árboles por gradiente (HGB) | tasa, hojas, iteraciones, mínimo por hoja, L2, pérdida absoluta o cuadrática |
| Árboles extremadamente aleatorios | profundidad, mínimo por hoja, fracción de variables |
| Red pequeña (MLP) | capas ocultas, regularización, tasa |
| Control trivial | Solo el contexto del órgano calibrado linealmente; 5 configuraciones de estructura |

En los bloques B y C se aplica la misma regla:
- B: umbrales, ventanas N, señales y combinaciones;
- C: modelo, ventana de entrada, tasa, conjunto de variables exógenas.

Las líneas base federadas (FedAvg, FedProx, Ditto, IFCA, CFL, jerárquico) reciben el mismo presupuesto que CelLIA, con el ajuste en dos etapas de la v2.

## 11. Réplica con distintas resoluciones H3

**Idea (del investigador principal).** Repetir todo el estudio con distintos tamaños de célula, porque la resolución define qué es «local» y el resultado podría depender de ella.

**Resoluciones en Stuttgart (comprobado)**

| H3 | Lado | Celdas en la región | Con sensor | Sensores por celda (mediana) | Celdas con ≥ 2 sensores |
|---|---|---|---|---|---|
| 5 | 9,9 km | 17 | todas | 20 | 21 |
| 6 | 3,7 km | 119 | 97 (82 %) | 5 | 76 |
| 7 | 1,4 km | 833 | 280 (34 %) | 2 | 151 |
| 8 | 0,5 km | 5 836 | 529 (9 %) | 1 | 177 |
| 9 | 0,2 km | 40 848 | 737 (2 %) | 1 | 101 |

**Niveles que se prueban**
- **Fijos:** 6, 7, 8 y 9. La 5 se descarta: con 17 celdas, cada célula sería casi un órgano.
- **Adaptativo:** el de la prueba 1, que fusiona celdas con un solo sensor en su celda padre y divide las heterogéneas entre 7, 8 y 9. **Es el nivel principal registrado.** Los demás son la réplica.

**Qué se repite en cada nivel**
- El organismo entero:
  - teselado completo, con LKC latentes donde no hay sensores;
  - órganos territoriales redefinidos para ese nivel;
  - tejido.
- Los bloques A, B, C y R, en Stuttgart y en Berlín.
- La búsqueda de hiperparámetros, con el mismo presupuesto en cada nivel.

Las líneas base que no usan células (FedAvg, kriging…) se calculan una sola vez y valen para todos los niveles.

**Cómo se decide, para que la resolución no se elija a posteriori**
1. La resolución **no** se elige por el resultado de evaluación. Se informan **todos** los niveles.
2. Las hipótesis se contrastan en el nivel adaptativo, con Holm dentro de cada bloque.
3. **Criterio de robustez registrado:** una conclusión se considera robusta a la resolución si el signo del efecto coincide en al menos 4 de los 5 niveles y en las dos regiones. Si solo aparece en un nivel, se informa como dependiente de la escala.
4. Como análisis aparte se estudia la **curva efecto frente a tamaño de célula**:
   - ¿El tejido aporta más con células pequeñas (más vecinas) o grandes (más datos por célula)?
   - ¿Coincide el óptimo con la escala de autocorrelación del fenómeno?
   - Esto responde a P1 y P2 de la memoria.

**Coste**
- Unas 5 veces el cálculo de un solo nivel, en cada región.
- Las LKC latentes en el nivel 9 son unas 41 000 en Stuttgart. Cada una pesa poco (descriptor y 2 parámetros), pero el grafo del tejido crece. Se guarda disperso, con solo las vecinas a menos de un radio dado.

## 12. Resultado de la búsqueda del bloque A en desarrollo (27 nov, solo oct–mar)

> Búsqueda con 40 configuraciones por familia, semilla 3000, entrenamiento con oct–ene y validación con feb–mar sobre la estación dejada fuera. Abril–septiembre sigue sin usar.
> Ficheros: `results/prueba2_desarrollo/busca_calib.py`, y `busqueda_calibracion.csv` (las 163 configuraciones).

**Mejor configuración de cada familia (MAE medio por pliegue, µg/m³)**

| Familia | MAE mínimo | Mediana de sus 40 configuraciones | Configuración ganadora |
|---|---|---|---|
| Árboles extremadamente aleatorios | **3,14** | 4,17 | solo variables del órgano; 8 órganos por lugar y entorno; 16 vecinos; objetivo en log; profundidad 16 |
| Árboles por gradiente (HGB) | 3,21 | 4,32 | propias + órgano; 8 órganos por lugar y entorno; 8 vecinos; pérdida absoluta |
| Lineal robusto | 3,58 | 7,38 | propias + órgano + región; 3 órganos por entorno; un modelo por órgano; log |
| Red pequeña (MLP) | 4,17 | 5,82 | propias + órgano; 6 órganos por lugar y entorno |
| Control trivial | 4,57 | — | (solo se evaluaron 3 configuraciones por un límite del bucle; se corrige) |

**Mejor resultado según las variables usadas (todas las familias)**

| Variables | Mejor MAE | Mediana |
|---|---|---|
| Solo el órgano (sin el propio sensor) | 3,14 | 4,38 |
| Propias + órgano | 3,21 | 4,43 |
| Propias + órgano + región | 3,49 | 4,82 |
| Propias + región | 3,63 | 5,90 |
| Solo propias | 4,90 | 5,87 |

**Lectura**
1. **Se confirma lo de §8, con más fuerza:** el contexto del órgano es lo que mejora la estimación. Sin él, el mejor resultado es 4,90; con él, 3,14–3,21, una mejora de alrededor del 35 %.
2. **El propio sensor no añade nada a escala horaria**, ni siquiera en el grupo de estaciones de tráfico del centro (3,64 con solo el órgano frente a 3,76 con propias + órgano). La referencia UBA horaria a 0,1–1,5 km se estima mejor con el consenso del órgano que con el sensor de al lado.
   - Consecuencia: lo que se mide aquí es una **estimación espacial de la PM2.5 de referencia**, más que la calibración de un sensor concreto.
   - Para medir de verdad la parte local, el protocolo añadirá:
     - **sensores a < 300 m** de la estación, que en Stuttgart son solo 7; Berlín y 2017–2025 darán más;
     - el **error de la anomalía local**, es decir, si el método reproduce las diferencias entre la estación y la mediana de su órgano.
3. **Los hiperparámetros importan mucho.** Dentro de cada familia, la mediana es entre un 25 % y un 100 % peor que el mínimo. Por eso es imprescindible el mismo presupuesto para todas las familias.
4. **Dos ganadores están en el borde de la rejilla:** 8 órganos (el máximo probado) y 16 vecinos (el máximo). Antes del registro se amplía la rejilla a 10, 12 y 16 órganos y a 32 vecinos. Lo decide este resultado de desarrollo, no la evaluación.
5. **Un modelo por órgano no mejora a uno global con contexto del órgano** (mínimo 3,27 frente a 3,14). Se confirma que el órgano aporta como proveedor de contexto, no como unidad de modelo.
6. **Cautela, la maldición del ganador:** el mínimo de 40 configuraciones con 7 pliegues es optimista. La cifra válida será la de abril–septiembre.

## 13. Primeros órganos territoriales (27 nov, desarrollo)

- **Cómo se forman:** teselado H3 completo de cada región; entorno de cada celda (Copernicus DEM GLO-30 y ESA WorldCover 2021); k-medias por lugar y entorno con 8 órganos y fusión de los de menos del 5 %. Celdas con sensor: las de sensores activos entre oct 2018 y sep 2019.
- **Archivos:**
  - tablas: `results/prueba2_desarrollo/organos/organos_<región>_h3_<res>.csv`;
  - mapas: `figures/mapas/organos_territoriales_{stuttgart,berlin}.png`;
  - rásteres de Berlín: `data/raw/entorno/rasters_berlin.npz`.
- **Teselado adaptativo:** en estos mapas es una aproximación por densidad (resolución 7 sin sensores, 8 con sensores, 9 si la celda 8 tiene ≥ 4). En la cadena se aplicará además la regla de la prueba 1: fusionar las células con un solo sensor y dividir las heterogéneas.

| Región | H3 | LKC | Con sensor | Órganos (tras fusión) |
|---|---|---|---|---|
| Stuttgart | 6 | 126 | 100 (79 %) | 8 |
| Stuttgart | 7 | 835 | 290 (35 %) | 7 |
| Stuttgart | 8 | 5 839 | 564 (10 %) | 7 |
| Stuttgart | 9 | 40 849 | 800 (2 %) | 7 |
| Stuttgart | adaptativa | 3 617 | 778 (22 %) | 6 |
| Berlín | 6 | 115 | 67 (58 %) | 8 |
| Berlín | 7 | 810 | 179 (22 %) | 7 |
| Berlín | 8 | 5 676 | 313 (6 %) | 7 |
| Berlín | 9 | 39 733 | 407 (1 %) | 7 |
| Berlín | adaptativa | 2 286 | 388 (17 %) | 7 |

**Problema detectado:** con celdas pequeñas (8, 9 y adaptativa), el k-medias agrupa sobre todo por **uso del suelo**: un órgano urbano y otros de bosque o cultivo. Los sensores están casi todos en el urbano.
- Stuttgart H3 9: un órgano reúne 510 de las 800 celdas con sensor, y otro tiene 2 690 celdas con solo 3 sensores.
- Berlín H3 8: el órgano 3 tiene 212 de las 313 celdas con sensor.

Un órgano casi sin sensores no puede entrenar su modelo ni dar contexto horario.

**Variantes a decidir en desarrollo, antes del registro, con el mismo presupuesto de búsqueda:**
1. **Mínimo de sensores por órgano:** se fusiona con el órgano más parecido el que tenga menos de N celdas con sensor (N = 10, 20, 40).
2. **k-medias ponderado:** las celdas con sensor pesan más, para que los órganos se repartan los datos.
3. **Más peso al lugar frente al entorno:** órganos más compactos en el espacio.
4. **Órgano de contexto distinto del órgano de modelo:** el contexto horario de una LKC latente sale de las celdas con sensor más parecidas de su órgano o, si no hay bastantes, de los órganos vecinos (sinapsis).

## 14. Qué método de agrupamiento forma los órganos (búsqueda en desarrollo, 27 nov)

**Pregunta.** ¿Importa cómo se forman los órganos? Y si importa, ¿qué método es mejor?

**Diseño.** El modelo de calibración se fija para que la diferencia venga solo del órgano. Se usan los dos mejores de §12, extra_trees y arboles_hgb, y la puntuación de cada configuración es la media de ambos. Solo se usan datos de octubre a marzo: se entrena con octubre–enero y se valida con febrero–marzo, dejando fuera cada vez una estación o el grupo «centro». Cada método recibe las mismas 30 configuraciones muestreadas al azar (semilla 3000).

| Método | Hiperparámetros propios |
|---|---|
| k-medias | — |
| Ward | — |
| Ward con contigüidad espacial (grafo de vecinos) | vecinos del grafo 6, 10 o 16 |
| Enlace promedio con contigüidad | ídem |
| Mezcla gaussiana (GMM) | covarianza completa, diagonal o esférica |
| Espectral | vecinos de afinidad 8, 15 o 30 |
| BIRCH | umbral 0,3, 0,6 o 1,0 |
| HDBSCAN (el nº de órganos lo decide él) | tamaño mínimo 5–80; muestras mínimas 2–10 |
| Correlación de series (agrupamiento jerárquico sobre 1 − correlación de PM2.5 horario + distancia) | enlace promedio o completo; peso de la distancia 0–2 |
| **Control:** órganos aleatorios | — |
| **Control:** rejilla cuadrada | — |
| **Control:** celdas H3 de resolución 4–7 como órganos | resolución |
| **Control:** un solo órgano (contexto regional) | — |

**Común a todos los métodos**
- Variables: lugar; entorno (3 u 8 variables); «firma» temporal (MDS de la correlación de PM2.5 horario de octubre a enero, solo entrenamiento); y sus combinaciones.
- Peso del lugar: 0,5, 1, 2 o 4.
- Número de órganos: 2–32.
- Fusión de órganos pequeños: ninguna, menos del 5 %, menos de 10 nodos o menos de 20 nodos.

Los controles responden a una pregunta clave: si los órganos aleatorios o la rejilla rinden igual que los métodos de agrupamiento, el beneficio no viene de **cómo** se forman los órganos, sino de tener alguna mediana local.

**Prueba rápida, una configuración por método** (anecdótica, no sirve para elegir): MAE entre 3,06 y 3,56 µg/m³. La mejor fue H3 de resolución 5, con 3,06; los aleatorios dieron 3,30 y un solo órgano 3,40. Las diferencias son pequeñas comparadas con la variación entre configuraciones, así que hace falta estimar el ruido antes de elegir.

### 14.1 Resultado de la primera búsqueda (347 configuraciones, ningún error)

MAE en µg/m³. Selección anidada: la configuración se elige con 6 pliegues y se mide en el 7.º.

| Método | Mejor | Mediana | Anidado | Diferencia anidada frente a órganos aleatorios [IC 95 %, bootstrap de pliegues] |
|---|---|---|---|---|
| GMM | 2,96 | 3,25 | 2,96 | −0,38 [−0,64, −0,13] |
| Ward | 3,11 | 3,32 | 3,15 | −0,19 [−0,40, +0,02] |
| H3 de resolución 5 (control) | 3,06 | 3,32 | 3,20 | −0,14 [−0,47, +0,17] |
| Ward con contigüidad | 3,18 | 3,40 | 3,27 | −0,07 |
| k-medias | 3,12 | 3,33 | 3,32 | −0,02 |
| Espectral | 3,12 | 3,28 | 3,33 | −0,01 |
| Aleatorio (control) | 3,23 | 3,34 | 3,34 | — |
| Rejilla (control) | 3,35 | 3,35 | 3,35 | +0,02 |
| Promedio con contigüidad | 3,38 | 3,40 | 3,38 | +0,05 (forma un órgano con el 99 % de los sensores) |
| Un solo órgano (control) | 3,40 | — | 3,40 | +0,06 |
| Correlación de series | 3,21 | 3,34 | 3,43 | +0,09 |
| HDBSCAN | 3,19 | 3,34 | 3,53 | +0,19 |
| BIRCH | 3,11 | 3,30 | 3,56 | +0,22 |

**Estabilidad.** La GMM ganadora usa el entorno con 3 variables, covarianza completa, k = 10 y fusión de órganos de menos de 10 nodos. Repetida con 10 semillas da 2,98 ± 0,04. Los órganos aleatorios con el mismo k y 20 semillas dan 3,31 ± 0,05, y k-medias con las mismas variables, 3,26 ± 0,04. Con k = 12 y k = 16 la GMM da 2,97, pero con k = 8 sube a 3,11 y con k = 6 a 3,20.

La GMM empeora mucho si se añade el lugar a las variables (3,35) o si la covarianza es diagonal (3,17). Por estación, la mejora frente a los órganos aleatorios va del −20 % (DEBW112) al +5 % (DEBW107).

**Artefacto encontrado.** Había 26 nodos PM sin entorno en `dispositivos.parquet`, y se habían rellenado con la mediana. La GMM con covarianza completa los aisló en un órgano propio, con todos sus valores de entorno idénticos. Solo había 4 sensores etiquetados en ese órgano: 2 de DEBW107, que es la única estación donde la GMM pierde, y 2 del centro. Así que el artefacto no explica la ganancia.

Aun así, se corrigió: se recalculó el entorno de **todos** los nodos con los rásteres, en un radio de 300 m, que reproduce el entorno original con r ≥ 0,99. Después se repiten la búsqueda completa y la prueba de estabilidad (`org_v2`). La primera búsqueda queda descartada como resultado y se conserva solo como registro.

### 14.2 Error de la cadena de la prueba 2: se usaban sensores excluidos por la auditoría

**Qué pasaba.** Al corregir el entorno, la ventaja de la GMM desapareció: pasó de 2,96 a 3,11. La razón es que los 26 sensores «sin entorno» no faltaban por azar. Son sensores que la auditoría de la prueba 1 había **excluido**:
- 4 tienen la posición fuera de la región (uno está en Hamburgo);
- otros tienen menos de 14 días de datos;
- otros parecen estar en interiores.

`horario.parquet` los conserva, pero `dev_calib.py`, `busca_calib.py` y `busca_organos.py` no aplicaban esa exclusión. Frente a la mediana regional horaria, tienen un sesgo mediano del −19 % y una discrepancia doble (0,39 frente a 0,19 en logaritmo).

La GMM ganaba porque los **aislaba en un órgano propio**, lo que limpiaba el contexto de los demás órganos. Es justo la función del control inmunitario de CelLIA, pero aquí actuaba por accidente.

**Qué se hizo.**
- Los tres scripts aplican ahora la auditoría: solo se usan los sensores con `excluido = False` en `auditoria_dispositivos.parquet`. La auditoría usa solo variables meteorológicas, sin ninguna referencia de PM.
- Se descartan como resultado todos los números de desarrollo anteriores: §8, §12, §14 y §14.1.
- Se repiten la búsqueda de órganos (`org_v3`) y la de modelos (`calib_v3`).

**Hallazgo que se conserva como hipótesis.** Apartar del contexto del órgano los sensores discrepantes puede mejorar la calibración. Se probará de forma explícita como control inmunitario: excluir del contexto los sensores cuya discrepancia con la mediana regional en octubre–enero supere un umbral. Habrá varios umbrales con el mismo presupuesto y sin usar ninguna referencia.

### 14.3 Búsqueda de métodos de agrupamiento con datos limpios (`org_v3`, 347 configuraciones, ningún error)

Es la búsqueda válida: sin los sensores excluidos por la auditoría. MAE en µg/m³, solo octubre–marzo. Selección anidada: la configuración se elige con 6 pliegues y se mide en el séptimo.

| Método | Mejor | Mediana | Anidado | Frente a órganos aleatorios [IC 95 %] | Frente a un solo órgano [IC 95 %] |
|---|---|---|---|---|---|
| BIRCH | 3,09 | 3,28 | 3,09 | −0,19 [−0,37, −0,00] | −0,27 [−0,55, −0,05] |
| k-medias | 3,08 | 3,26 | 3,10 | −0,17 [−0,31, −0,03] | −0,25 [−0,51, −0,02] |
| H3 de resolución 5 (control) | 3,01 | 3,30 | 3,15 | −0,12 [−0,35, +0,14] | −0,20 [−0,58, +0,13] |
| Ward con contigüidad | 3,07 | 3,30 | 3,20 | −0,07 | −0,15 |
| GMM | 3,08 | 3,24 | 3,23 | −0,04 | −0,12 |
| Aleatorio (control) | 3,15 | 3,29 | 3,27 | — | −0,08 |
| Un solo órgano (control) | 3,35 | — | 3,35 | +0,08 | — |
| Rejilla (control) | 3,09 | 3,39 | 3,38 | +0,11 | +0,03 |
| Espectral | 3,08 | 3,26 | 3,43 | +0,16 | +0,08 |
| Correlación de series | 3,21 | 3,33 | 3,47 | +0,19 | +0,12 |
| Ward | 3,08 | 3,26 | 3,48 | +0,21 | +0,13 |
| HDBSCAN | 3,19 | 3,30 | 3,60 | +0,33 | +0,25 |
| Promedio con contigüidad | 3,34 | 3,35 | 3,65 | +0,38 | +0,30 |

**Lectura**
1. **Tener órganos ayuda, pero poco.** El mejor método anidado mejora a un solo órgano en un 7–8 % (−0,25 a −0,27 µg/m³). El intervalo de confianza apenas excluye el cero, y solo hay 7 pliegues.
2. **El método de agrupamiento importa todavía menos.** Las mejores configuraciones de casi todos los métodos quedan entre 3,07 y 3,09. Solo BIRCH y k-medias superan a los órganos aleatorios con un intervalo que no cruza el cero, y por muy poco. Con 13 métodos comparados, esto no sobreviviría a una corrección por comparaciones múltiples.
3. **Varios métodos se derrumban en la selección anidada** (Ward, espectral y HDBSCAN): su mejor configuración no es estable entre pliegues. Las celdas H3 de resolución 5, sin ningún aprendizaje, quedan al nivel de los mejores.
4. **La ventaja de la GMM en §14.1 era el artefacto de §14.2.** Con datos limpios, la GMM es del montón.

**Decisión para el protocolo**
- Método principal: k-medias, que es el más sencillo de los dos que ganan a los aleatorios y además es estable.
- Se registran BIRCH y H3 de resolución 5 como alternativas que se informarán.
- La afirmación «la forma de los órganos importa» **no se sostiene** en desarrollo. Se informará como resultado negativo.
- Pendiente: estabilidad con semillas de k-medias (k = 12–32) y BIRCH, y el control inmunitario sobre k-medias, aleatorio y un solo órgano.

### 14.4 Estabilidad y control inmunitario con datos limpios (124 evaluaciones, ningún error)

**Estabilidad**
- k-medias sobre la «firma» temporal, sin fusión, con varias semillas:

| k | Semillas | MAE |
|---|---|---|
| 8 | 3 | 3,16 ± 0,03 |
| 12 | 3 | 3,17 ± 0,02 |
| 16 | 10 | **3,12 ± 0,03** |
| 24 | 3 | 3,26 ± 0,05 |
| 32 | 3 | 3,25 ± 0,06 |

- Referencias:
  - Órganos aleatorios con k = 16 (20 semillas): 3,23 ± 0,05.
  - Un solo órgano: 3,35.
  - H3 de resolución 5 con fusión de órganos de menos del 5 %: 3,01. Es determinista, pero se eligió a posteriori entre 16 variantes; el valor anidado de §14.3 es 3,15.
- Lectura:
  - Frente a los órganos aleatorios, k-medias mejora un 3,5 % (−0,11). Frente a un solo órgano, un 7 % (−0,24).
  - El óptimo está en k = 16: no está en el borde de la rejilla, porque k = 24 y k = 32 empeoran.

**Control inmunitario**
- Qué se probó: se excluyen del contexto del órgano los sensores discrepantes, con 10 reglas. Se comparó en pares, con la misma semilla, sobre k-medias, aleatorio (5 semillas), un solo órgano y H3.
- Resultado: **no ayuda una vez aplicada la auditoría.**
  - El efecto medio por regla va de −0,002 a +0,027 µg/m³.
  - La mejor regla en k-medias (dis > 0,4) da −0,04, pero empeora 3 de las 7 estaciones.
  - En los controles aleatorio y de un solo órgano casi todas las reglas empeoran.
- Conclusión: lo que mejoraba el contexto en §14.1 era retirar los 26 sensores que la auditoría ya marca. Lo hace la auditoría de la prueba 1, que mira cobertura, posición y comportamiento de interior. Una regla de discrepancia de PM no añade nada a eso.
- Para CelLIA: el control inmunitario solo puede aportar si hace **en línea** lo que la auditoría hace a posteriori, es decir, detectar sensores averiados, movidos o en interiores a medida que aparecen. Eso se medirá en el bloque R con fallos inyectados, no aquí.

## 15. Prueba adicional: generalización hacia atrás a escala diaria en Stuttgart, 2017–2018 (decidido el 28 nov)

**Motivo.** Stuttgart no tiene PM2.5 horario de referencia antes de 2019 (ver `procedimiento_prueba2.md`). Sí tiene PM2.5 diario de la EEA en 4 estaciones: DEBW013, DEBW107, DEBW099 y DEBW118. Entre 2019 y 2025 ese diario coincide con la media de los valores horarios de UBA con r = 0,96–0,99 y una diferencia de alrededor de 1 µg/m³.

**Diseño**
- **Modelos:** los que se congelen en el protocolo, todas las estrategias del bloque A incluidas, entrenados **solo con datos de 2019 en adelante** y con los mismos periodos que el bloque A.
- **Predicción:** se calibran los sensores de 2017–2018 hora a hora, con su propio contexto de órgano en esos años. Los órganos se recalculan con la red de entonces, siguiendo la misma regla congelada.
- **Medida:** la predicción se promedia por día civil (CET) para los sensores emparejados con cada una de las 4 estaciones, con la misma regla de emparejamiento que el bloque A. Solo cuentan los días con al menos 18 h de sensor.
- **Métrica:** MAE diario por sensor, con la media por estación y el intervalo de confianza por bootstrap de estaciones.
- **Comparación:** las mismas estrategias y los mismos controles triviales del bloque A: sensor bruto, corrección higroscópica fija y mediana del órgano.

**Qué responde.** Si la ventaja del contexto de órgano se mantiene en una red diferente: más densa, con otros sensores y en otros años. Es una prueba de robustez temporal y de cambio de red, no un sustituto de la evaluación horaria.

**Limitaciones**
- La escala diaria suaviza los errores horarios, así que el MAE no es comparable en valor absoluto con el horario.
- Solo hay 4 estaciones, por lo que el intervalo de confianza será ancho.
- El dato diario puede ser gravimétrico, de un método distinto al continuo. Su sesgo se midió en 2019–2025 y es pequeño: entre −0,4 y +0,4 µg/m³ de media.

**Regla.** Se evalúa una única vez, después del bloque A, con los modelos congelados. Si contradice al bloque A, se informa tal cual.

## 16. Periodos de selección y de evaluación con 2017–2025 (aprobado por el usuario el 28 nov)

Sustituye a las particiones de octubre 2018 – septiembre 2019 de §3–§7 y de `procedimiento_prueba2.md`, fases 2 a 4. Se fija **antes de calcular ningún error de modelo en 2022–2025**.

**Qué se ha visto ya de 2022–2025:**
- recuentos de sensores, pares y horas;
- la auditoría, que solo usa temperatura y humedad;
- la concordancia entre el PM2.5 diario y el horario de las propias estaciones de referencia.

No se ha visto ningún error de calibración, detección ni predicción en esos años.

### Principio
- La división es temporal y hacia delante: se selecciona con los años antiguos y se evalúa con los recientes, una sola vez.
- **Stuttgart** es la región de selección.
- **Berlín** es validación externa: no se usa para elegir nada. Recibe las configuraciones congeladas en Stuttgart y se evalúa una vez con la misma división temporal.

### Periodos

| Uso | Stuttgart | Berlín |
|---|---|---|
| **Selección** (búsquedas de los bloques A, B, C y R; compuertas de margen; efecto mínimo detectable) | 2019–2021: entrenamiento 2019–2020, validación 2021 | No se usa |
| **Evaluación, un solo disparo** | 2022–2025 | 2022–2025, entrenando con 2019–2021 |
| **Prueba diaria hacia atrás (§15)** | 2017–2018, a escala diaria, modelos entrenados con 2019–2021 | 2017–2018 a escala **horaria**: misma prueba hacia atrás, pero horaria |

Motivos:
- **2021 completo como validación:** cubre todas las estaciones del año, de modo que la humedad alta del invierno y el verano seco pesan como en la evaluación.
- **2020, con la COVID:** queda en el entrenamiento y no en la validación, para no elegir configuraciones con un año atípico.
- **2022–2025:** son 4 años con una red que cambia mucho. En 2023 siguen el 64 % de los sensores de 2021 en Stuttgart y el 59 % en Berlín, y aparecen 112 y 136 sensores nuevos. La evaluación mide la robustez frente a esa deriva.

### Dos regímenes de evaluación (los dos registrados)
1. **Congelado:** el modelo se entrena con 2019–2021 y se aplica a 2022–2025 sin tocarlo. Mide cuánto aguanta la calibración con el paso del tiempo.
2. **Reentrenamiento anual con ventana creciente:** cada año se reentrena con todos los años anteriores, usando la misma configuración congelada y sin buscar de nuevo, y se evalúa ese año. Es el modo de funcionamiento real de CelLIA, que aprende de forma continua.

### Particularidades por bloque
- **A (calibración):**
  - Pliegues por estación: se deja fuera una estación, o el grupo del centro, en selección y en evaluación.
  - Métrica principal: MAE horario. También se informan el sesgo, la humedad mayor del 80 %, el PM2.5 mayor de 25 y el subconjunto a menos de 300 m.
- **R (celdas vacías y arranque en frío):**
  - Experimento natural: los sensores que aparecen en 2022–2025 en una celda H3 sin sensores en los 12 meses anteriores.
  - La selección usa las llegadas equivalentes de 2020–2021.
  - Se mide el error en sus primeras 1, 2, 4 y 8 semanas: con la LKC latente del órgano, con la mediana regional y con kriging.
- **B (detección):**
  - Fallos inyectados con la semilla 3000 en 2019–2021 para seleccionar, y con la semilla 4000 en 2022–2025 para evaluar.
  - Fallos reales: las anomalías de la auditoría de cada año.
- **C (predicción de temperatura):**
  - Sin ICON: selección 2019–2021 y evaluación 2022–2025.
  - **Con ICON**, solo disponible desde noviembre de 2022: selección de noviembre de 2022 a octubre de 2023 y evaluación de noviembre de 2023 a diciembre de 2025.
  - Esa ventana de selección se solapa con la evaluación de los otros bloques. Se acepta porque C predice temperatura con ICON, una tarea distinta, y no se mira ningún error de PM. Se informará así.
- **Resoluciones H3 (6, 7, 8, 9 y adaptativa):** la búsqueda se hace por resolución en el periodo de selección. La regla de robustez de §11 se aplica en la evaluación.

### Qué se rehace en el periodo de selección nuevo
Las búsquedas de §12–§14 se hicieron con enero–marzo de 2019: un mes de entrenamiento y dos de validación. Son desarrollo y sirvieron para depurar la cadena y la lista de familias. Se repiten con 2019–2020 → 2021, con el mismo presupuesto por familia y la rejilla ampliada:
- k de 8 a 32;
- vecinos 4, 8, 16 y 32;
- familias federadas, κ-Köhler y kriging.

Antes se fija el reparto de cómputo: elcano, con 12 núcleos y la GPU 4070 Ti.

## 17. Bloque A en el periodo de selección aprobado (Stuttgart, entrenamiento 2019–2020, validación 2021; 28 nov)

256 configuraciones, todas sin error: 40 por familia, salvo IDW, que solo tiene 16 combinaciones posibles. El entrenamiento se submuestrea a 300 000 filas en todas las familias. Hay 132 sensores etiquetados y 1,48 M filas. MAE en µg/m³, con selección anidada sobre 7 pliegues por estación y bootstrap de pliegues.

| Estrategia | Configuraciones | Anidado | Frente a IDW de referencias [IC 95 %] | Pliegues en que es peor que IDW |
|---|---|---|---|---|
| **IDW de las otras estaciones de referencia** (sin sensores) | 16 | **1,81** | — | — |
| κ-Köhler (físico) | 40 | 3,35 | +85 % | 7/7 |
| Sensor propio solo | 22 | 2,44 | +35 % [+19, +54] | 7/7 |
| Sensor + región | 32 | 2,23 | +23 % | 7/7 |
| Órgano sin el sensor propio (sin IDW) | 17 | 2,22 | +23 % | 6/7 |
| Mediana del órgano calibrada (control) | 40 | 2,22 | +22 % | 6/7 |
| Sensor + órgano (sin IDW) | 42 | 1,99 | +10 % [−4, +27] | 4/7 |
| IDW calibrado (IDW, humedad y hora) | 15 | 1,89 | +4 % | 7/7 |
| Sensor + IDW (sin órgano) | 21 | 1,81 | +0 % [−6, +10] | 2/7 |
| Órgano + IDW (sin el sensor propio) | 27 | 1,68 | −7 % [−15, +3] | 2/7 |
| **Sensor + órgano + IDW** | 24 | **1,67** | **−8 % [−17, +2]** | 2/7 |

Por familias, la mejor es gradient boosting (1,64 sin anidar y 1,67 anidado). Le siguen MLP (1,68), Extra Trees (1,71) y Huber (1,75). Las cuatro rinden parecido cuando reciben las mismas variables.

**Comparaciones emparejadas** (anidadas, bootstrap de pliegues):
- **El órgano aporta sobre la interpolación de referencias:** sensor + órgano + IDW frente a sensor + IDW da −0,14 [−0,22, −0,07] y mejora en 6 de 7 pliegues.
- **El órgano aporta sobre el contexto regional:** sensor + órgano frente a sensor + región da −0,23 [−0,37, −0,09], también en 6 de 7. **Esto apoya H-A1 en la selección.**
- **El órgano aporta también sin el sensor:** órgano + IDW frente a IDW calibrado da −0,21 [−0,33, −0,07], en 5 de 7.
- **El sensor propio no aporta una vez hay órgano e IDW:** −0,01 [−0,10, +0,06], mejora solo en 3 de 7. Como en el desarrollo, la «calibración» horaria se comporta como una estimación espacial.

**Lectura**
1. **El control más exigente no es el sensor bruto, sino la red oficial interpolada.** Sin los sensores baratos, el IDW de las otras estaciones ya da 1,81 µg/m³. Ninguna estrategia que solo use la red de sensores la supera: la mejor, sensor + órgano, da 1,99.
2. **Los sensores, organizados en órganos, sí añaden información a la red oficial:** el −8 % de la mejor estrategia. Pero el intervalo incluye el cero y empeora en 2 de 7 estaciones: en DEBW013 da 1,79 frente a 1,51, y en DEBW136 da 2,25 frente a 2,33 del IDW, que en ese caso es peor. **No supera el umbral de margen del 10 % frente al IDW.**
3. **El comprobante pendiente queda resuelto.** Con dos años de entrenamiento, los modelos que reciben el IDW como entrada sí lo superan. La anomalía de la prueba rápida se debía a que solo había un mes de entrenamiento.

**Decisión sobre la línea base (endurece el protocolo, no lo relaja)**
- El IDW de las estaciones de referencia se registra como **línea base más exigente** del bloque A.
- La compuerta de margen se evalúa frente a la mejor trivial registrada y frente al IDW, y se informan las dos.
  - Frente a la mejor trivial registrada, la mediana del órgano calibrada (2,22), la mejor estrategia mejora un 25 %: **pasa**.
  - Frente al IDW (1,81), mejora un 8 %: **no pasa**.
- El bloque A sigue adelante, porque H-A1 y H-A2 se formulan frente a los contextos regional y nulo. El resultado frente al IDW se informará en primer plano.

**Pendiente en el periodo de selección**
- Búsqueda de métodos de agrupamiento con el periodo nuevo, incluyendo el IDW.
- Las 5 resoluciones H3.
- Análisis por distancia a la estación más cercana. En los lugares lejos de cualquier estación oficial el IDW se degrada, y ahí es donde el órgano debería aportar más: el bloque R lo medirá directamente.

## 18. Qué pieza de contexto aporta: métodos × H3 y ablación (selección, 28 nov)

### 18.1 Métodos de agrupamiento × unidad H3
347 configuraciones, todas sin error (`results/prueba2_seleccion/A/busqueda_organos_h3.csv`). Los modelos son fijos, los mejores de §17 (HGB y ET con sensor + vecinos + órgano + IDW), y el error es la media de ambos.

**Por método** (MAE anidado):

| Método | MAE anidado |
|---|---|
| Aleatorio (control) | **1,62** |
| Ward con contigüidad | 1,67 |
| Un solo órgano (control) | 1,675 |
| BIRCH, rejilla, Ward, correlación de series, promedio con contigüidad, k-medias, espectral y GMM | 1,68–1,71 |
| HDBSCAN | 1,72 |
| H3 como órganos | 1,81 |

**Por unidad** (solo métodos reales):

| Unidad | MAE anidado |
|---|---|
| Resolución 6 | 1,67 |
| Resolución 7 | 1,68 |
| Resolución 9, adaptativa, nodo y resolución 8 | 1,73–1,75 |

Ningún método ni ninguna unidad mejora a un solo órgano con un intervalo que excluya el cero. Todas las configuraciones quedan entre 1,62 y 1,75.

### 18.2 Ablación
Siempre con el sensor propio y el IDW. Se añade una pieza cada vez, con tres órganos posibles: k-medias sobre la «firma» con k = 16, aleatorio con k = 16, o uno solo. Media de HGB y ET; diferencias emparejadas por pliegue con bootstrap (`ablacion_A.csv`).

| Conjunto | k-medias | Aleatorio | Uno |
|---|---|---|---|
| S0: solo IDW, hora y HR (sin sensor) | 1,930 | 1,930 | 1,930 |
| S1: sensor + IDW | 1,811 | 1,811 | 1,811 |
| S2: + región | 1,790 | 1,790 | 1,790 |
| S4: + órgano | 1,783 | 1,795 | 1,786 |
| S9: + celda H3 de resolución 7 (LKC) | 1,720 | 1,720 | 1,720 |
| S3: + vecinos (tejido, k más cercanos) | 1,739 | 1,739 | 1,739 |
| S7: + vecinos + celda | 1,744 | 1,744 | 1,744 |
| S6: + vecinos + región | 1,681 | 1,681 | 1,681 |
| S5: + vecinos + órgano | 1,682 | 1,681 | 1,674 |
| S8: + vecinos + órgano + celda | 1,676 | 1,678 | **1,668** |

Diferencias emparejadas con el órgano k-medias:

| Comparación | Diferencia [IC 95 %] | Estaciones que mejoran |
|---|---|---|
| Sensor propio sobre IDW (S1 − S0) | −0,12 [−0,19, −0,03] | 6/7 |
| Celda (LKC) sobre S1 (S9 − S1) | −0,09 [−0,14, −0,05] | 7/7 |
| Vecinos (tejido) sobre S1 (S3 − S1) | −0,07 [−0,13, −0,01] | 6/7 |
| Celda sobre vecinos (S7 − S3) | +0,005 [−0,006, +0,018] | 3/7 |
| Contexto amplio sobre vecinos, como órgano (S5 − S3) | −0,06 [−0,09, −0,03] | 7/7 |
| Contexto amplio sobre vecinos, como región (S6 − S3) | −0,06 [−0,07, −0,04] | 7/7 |
| Órgano k-medias frente a región (S4 − S2) | −0,007 [−0,04, +0,02] | 2/7 |

### Lectura (corrige la interpretación de §17)
1. **Los niveles locales de CelLIA llevan información.** La celda H3 (LKC) y los vecinos (tejido) mejoran al sensor + IDW entre un 4 y un 5 %. Son redundantes entre sí: los dos son contexto local, así que añadir uno sobre el otro no aporta.
2. **El nivel de órgano no añade nada sobre la región.** Un contexto amplio, añadido al local, sí mejora un 3,5 % en 7 de 7 estaciones. Pero da igual que sea un órgano de k-medias, un órgano aleatorio o la región entera: un órgano «inteligente» no gana a la mediana regional. Esto confirma §14 y §18.1.
3. **Corrección de §17.** Allí, la mejora de «sensor + órgano + IDW» sobre «sensor + IDW» (−0,14) se atribuyó al órgano. En realidad la explican **los vecinos (−0,07) más el contexto amplio (−0,06)**, que en §17 iban en el mismo conjunto de variables. La hipótesis H-A1, «el contexto del órgano mejora frente al contexto regional», **no se sostiene** en la selección.
4. **El sensor propio sí aporta sobre el IDW solo** (−0,12). Sin embargo, cuando ya hay contexto local de otros sensores, su aporte marginal es pequeño (§17).

### Consecuencias para el protocolo
- H-A1 se mantiene registrada tal cual, porque no se cambian las hipótesis por lo visto en la selección. Pero su predicción, según la selección, es **nula**, y así se dejará escrito en la tabla de lecturas.
- Se añade a la evaluación la ablación S0–S9 completa, para que el informe atribuya cada mejora a su nivel: LKC, tejido u órgano.
- Para las versiones federadas, la estructura de CelLIA que se probará es **«LKC y tejido locales + órgano»**, comparada con **«LKC y tejido locales + región»** y con las federadas estándar.

## 19. Bloque A federado: diseño (selección, 28 nov)

**Pregunta.** Con las mismas variables para todos, ¿entrenar de forma distribuida, organizados en órganos con sinapsis (CelLIA), es mejor que el aprendizaje federado estándar?

**Montaje** (`fl_A.py`, en la GPU RTX 4070 Ti)
- **Clientes:** los sensores etiquetados, es decir, los que tienen una estación a menos de 1,5 km, excluidos los del pliegue evaluado. Cada cliente entrena solo con sus filas de 2019–2020.
- **Evaluación:** los sensores del pliegue que se deja fuera, en 2021, que actúan como sensores sin referencia.
- **Variables iguales para todas las estrategias:**
  - sensor propio;
  - vecinos (k = 8);
  - región;
  - celda H3 de resolución 7;
  - IDW.

  Es el conjunto S8 de §18 con región en lugar de órgano, que rinde igual. Así lo único que cambia entre estrategias es **cómo se entrena y se comparte el modelo**.
- **Modelos:** lineal y MLP (32-16), con pérdida de Huber sobre el objetivo estandarizado y SGD local con recorte de gradiente.

| Estrategia | Qué hace | Modelo para un sensor sin referencia |
|---|---|---|
| Central (techo) | el mismo modelo con todos los datos juntos | el global |
| Local + vecinos (suelo) | cada cliente solo, sin agregar | media de sus k clientes más cercanos |
| FedAvg | un modelo global, media ponderada por número de filas | el global |
| FedProx | FedAvg con término proximal μ | el global |
| Jerárquico estándar | grupos por posición (k-medias); media dentro del grupo y mezcla β con el global | el de su grupo, por posición |
| **CelLIA** | un modelo por órgano (k-medias sobre firma, entorno o lugar). En cada ronda: media dentro del órgano y **sinapsis**, una mezcla α con los demás órganos ponderada por la similitud softmax(−d/τ) entre centroides. Los órganos sin clientes reciben solo la mezcla | el de su órgano, que existe aunque el órgano no tenga ningún cliente |

**Presupuesto.** Las mismas 40 configuraciones por estrategia y modelo, muestreadas con la semilla 3000.
- Hiperparámetros comunes: tasa de aprendizaje (4 valores), pasos locales (5, 10 o 20), rondas (30, 60 o 120) y lote (64 o 256).
- Hiperparámetros propios de cada estrategia: μ, número de grupos y β, órganos, α y τ.

**Salidas.** MAE por pliegue y bytes comunicados por pliegue. Se usará la misma selección anidada de antes.

**Referencias ya conocidas** (centralizadas, con árboles): HGB/ET S8 da 1,668 y el IDW solo, 1,81.

### 19.1 Primera ronda federada (480 configuraciones, ningún error)

MAE anidado en µg/m³. Bytes comunicados por pliegue, con la mediana de las configuraciones.

| Estrategia | Lineal | MLP | Bytes por pliegue |
|---|---|---|---|
| **CelLIA** (órganos + sinapsis) | **1,802** | 1,968 | 19,7 MB |
| Central (techo) | 1,822 | **1,817** | 0 |
| FedProx | 1,831 | 1,903 | 14,6 MB |
| FedAvg | 1,846 | 1,870 | 14,6 MB |
| Jerárquico estándar | 1,929 | 1,963 | 14,8 MB |
| Local + vecinos | 2,337 | 2,650 | 0 |

Comparaciones emparejadas, con el modelo lineal:

| CelLIA frente a | Diferencia [IC 95 %] | Estaciones que mejoran |
|---|---|---|
| FedAvg | −0,044 [−0,145, +0,072] | 4/7 |
| Jerárquico estándar | **−0,127 [−0,218, −0,050]** | 6/7 |

Con el modelo MLP, CelLIA es **peor** que FedAvg: +0,098 [+0,005, +0,204].

**Lectura provisional**
- En lineal, CelLIA supera claramente al federado jerárquico estándar e iguala o supera ligeramente a FedAvg. Incluso supera al lineal central, porque los modelos por órgano especializan un modelo que, si es único, se queda corto.
- En MLP no ayuda.
- Todas las estrategias federadas, de 1,80 a 1,85, quedan al nivel del IDW solo (1,81) y lejos del HGB central (1,668). Falta la versión federada de árboles, con histogramas, para comparar con lo mejor centralizado.
- CelLIA comunica un 35 % más.

**Ganadores en el borde de la rejilla.** La mayoría elige lr = 0,1 y 120 rondas. CelLIA elige α = 0,5, el máximo, y τ = 0,5, el mínimo. El jerárquico elige β = 0,3, el máximo.

**Segunda ronda.** Se amplía la rejilla en todos esos bordes y para **todas** las estrategias:
- lr de 0,01 a 0,3 y rondas hasta 240;
- CelLIA: α hasta 0,9 y τ desde 0,25;
- jerárquico: β hasta 0,7;
- FedProx: μ hasta 3.

Cada estrategia y modelo recibe 40 configuraciones nuevas, sin repetir ninguna, con la semilla 3001. El análisis final usará las dos rondas juntas.

### 19.2 Dos rondas juntas (960 configuraciones, ningún error)

MAE anidado en µg/m³.

| Estrategia | Lineal | MLP |
|---|---|---|
| **FedProx** | **1,761** | **1,770** |
| Jerárquico estándar | 1,816 | 1,897 |
| CelLIA | 1,829 | 1,775 |
| Central | 1,833 | 1,850 |
| FedAvg | 1,878 | 1,824 |
| Local + vecinos | 2,344 | 2,650 |

Comparaciones emparejadas de CelLIA:

| Modelo | Frente a | Diferencia [IC 95 %] | Estaciones que mejoran |
|---|---|---|---|
| Lineal | Jerárquico | +0,013 [−0,13, +0,16] | 4/7 |
| Lineal | FedProx | +0,067 [−0,08, +0,22] | 2/7 |
| MLP | FedProx | +0,005 [−0,14, +0,14] | 4/7 |

En lineal, FedProx mejora significativamente a FedAvg, al jerárquico y al central.

**Lectura**
- **La ventaja de CelLIA en la primera ronda era un artefacto de la rejilla.** Allí el jerárquico estaba limitado a β ≤ 0,3, y su mejor valor estaba justo en ese borde. Con β hasta 0,7, el jerárquico iguala a CelLIA. Es un ejemplo de por qué hay que ampliar la rejilla para **todos** cuando un ganador queda en el borde.
- **CelLIA tiene la mejor configuración aislada de todas** (1,731 en lineal), pero no es estable entre pliegues: con selección anidada queda en 1,83. Es la maldición del ganador.
- **CelLIA elige sinapsis muy fuertes** (α = 0,7–0,9) y órganos por entorno. Es decir, prefiere ser casi un modelo global: **la especialización por órgano no aporta**, lo mismo que se vio en §18 con las variables.
- **La mejor federada es FedProx**, con μ entre 0,01 y 0,1: un único modelo global con un ancla proximal.

**Tercera ronda.** Los ganadores de la segunda siguen en el borde de lr (0,3) y de rondas (240). Para todas las estrategias se amplía la rejilla:
- lr de 0,1 a 1,0 y rondas hasta 480;
- CelLIA: α hasta 0,97;
- jerárquico: β hasta 0,9.

Cada estrategia y modelo recibe 40 configuraciones nuevas, con la semilla 3002.

### 19.3 Tres rondas juntas: resultado de la selección (1 418 configuraciones, ningún error)

Hay entre 112 y 120 configuraciones por estrategia y modelo. Las que divergieron con lr = 1,0 cuentan con el error máximo, sin excluirlas. MAE en µg/m³.

**Modelo lineal**

| Estrategia | Mejor | Anidado | Frente a FedAvg [IC 95 %] | Frente al jerárquico |
|---|---|---|---|---|
| CelLIA | **1,693** | **1,741** | −0,010 [−0,165, +0,154] | −0,167 [−0,281, −0,044] |
| FedAvg | 1,751 | 1,751 | — | −0,157 [−0,296, −0,072] |
| FedProx | 1,761 | 1,761 | +0,010 | −0,146 |
| Central | 1,804 | 1,840 | +0,088 | −0,068 |
| Jerárquico estándar | 1,796 | 1,908 | +0,157 | — |
| Local + vecinos | 2,268 | 2,344 | +0,593 | +0,436 |

**MLP**

| Estrategia | Mejor | Anidado | Frente a FedAvg | Frente al jerárquico |
|---|---|---|---|---|
| Jerárquico estándar | 1,689 | **1,689** | −0,103 [−0,206, −0,020] | — |
| CelLIA | **1,676** | 1,730 | −0,062 [−0,228, +0,086] | +0,041 [−0,071, +0,175] |
| FedProx | 1,730 | 1,774 | −0,019 | +0,084 |
| FedAvg | 1,707 | 1,792 | — | +0,103 |
| Central | 1,710 | 1,934 | +0,142 | +0,245 |
| Local + vecinos | 2,458 | 2,803 | +1,011 | +1,114 |

**Lectura de la selección para el bloque A federado**
1. **CelLIA queda en el grupo de cabeza con los dos modelos, pero no supera de forma significativa a la mejor alternativa.**
   - En lineal empata con FedAvg y FedProx, y los tres superan con claridad al jerárquico estándar.
   - En MLP, el jerárquico estándar es el mejor y CelLIA no se distingue de él.
2. **Las sinapsis de CelLIA convergen a una mezcla casi total** (α = 0,9–0,97) en sus mejores configuraciones. CelLIA rinde bien porque se comporta casi como un modelo global con un pequeño sesgo por órgano de entorno. Coincide con §18: el órgano en sí no aporta.
3. **La rejilla importa más que la estrategia.** Entre la primera y la tercera ronda, los mejores bajan 0,05–0,15 µg/m³, más que cualquier diferencia entre estrategias. La ventaja aparente de CelLIA en la primera ronda (§19.1) desapareció al dar a todos el mismo margen.
4. **Las mejores federadas** (1,69–1,74) se acercan al HGB central con árboles (1,668) y superan al IDW solo (1,81), en un 4–7 %.
5. **Límite de la rejilla.** Varios ganadores siguen en 480 rondas. La mejora de 240 a 480 rondas es de 0,01–0,03, menor que las diferencias entre estrategias, así que no se amplía más. Se informa como limitación: el número de rondas queda en el borde para todos por igual.

**Predicción registrada para la evaluación**
- CelLIA federado ≈ la mejor federada estándar: diferencia esperada de 0 ± 0,15 µg/m³.
- CelLIA mejor que el federado jerárquico estándar en lineal; ninguna diferencia en MLP.

**Configuraciones congeladas** para el protocolo: la ganadora anidada de cada estrategia y modelo, tomada de las tres rondas.

## 20. Bloque R: celdas vacías y llegada de sensores (diseño en la selección, 28 nov)

**Por qué se cambia el diseño previsto en §16.** En 2020–2021 llegan sensores a celdas que llevaban al menos 12 meses vacías: 36 en resolución 7, 85 en resolución 8 y 151 en resolución 9. Pero casi ninguno está cerca de una estación de referencia: 0, 6 y 16 respectivamente. Por tanto, **no se puede medir la calibración de un sensor recién llegado**.

Lo que sí se puede medir es **si la LKC de una celda vacía conocía la contaminación antes de que llegara el sensor**. La verdad es lo que mide después el propio sensor, en log(1 + PM2,5). Es la hipótesis H-R2, y responde a la idea de «mover sensores a una zona y que tomen el modelo del órgano».

**Dos evaluaciones, ambas en la selección**
1. **Celdas pseudo-vacías:** cada celda poblada con al menos 14 días en 2021 se oculta y se estima con las demás. Se mide el error medio en 2021.
2. **Llegadas reales de 2020–2021:** se estima la celda con los demás sensores durante las 8 semanas posteriores a la llegada y se compara con lo que mide el sensor recién llegado. Se informa semana a semana.

**Estimadores.** Todos usan solo otras celdas a la misma hora.

| Estimador | Qué es | Hiperparámetros |
|---|---|---|
| E0 Región | media de todas las demás celdas | — |
| E1 IDW de celdas | interpolación por distancia inversa | potencia 1, 2 o 3; vecinas 4, 8, 16 o 32 |
| E2 Kriging ordinario | variograma exponencial ajustado en 2019–2020 | vecinas 8, 16 o 32 |
| E3 Tejido | celdas en los anillos H3 1–3 | anillo |
| E4 Órgano | media del órgano, que se forma con k-medias de lugar y entorno sobre el **teselado completo**, de modo que también las celdas vacías tienen órgano | k = 4, 8 o 16; peso del lugar 0,5 o 2 |
| **E5 LKC latente de CelLIA** | HGB con órgano, anillos, región, IDW, kriging, entorno de la celda y hora | 20 configuraciones |
| E6 = E5 sin el órgano | ablación | 20 configuraciones |

**Sin fuga de información.** E5 y E6 se entrenan con validación cruzada **por celdas**, en 3 grupos: la celda evaluada nunca está en el entrenamiento. Las variables excluyen siempre la propia celda.

**Resoluciones:** H3 7, 8 y 9.

**Lecturas previstas**
- H-R2 se sostiene si E5 es al menos tan bueno como E2 (kriging) y E1 (IDW).
- El órgano aporta si E5 es mejor que E6.
- El arranque de un sensor es la curva semana a semana de las llegadas.

### 20.1 Resultado del bloque R en la selección (dos rondas, 516 evaluaciones, ningún error)

- **Elección de la configuración:** se toma la mejor con las celdas pseudo-vacías de 2021. Con esa misma configuración se evalúan las llegadas reales de 2020–2021.
- **Métrica:** error absoluto en log(1 + PM2,5) frente a lo que mide el sensor recién llegado durante sus 8 primeras semanas. Es una media por sensor.
- **Comparación entre estimadores:** emparejada por sensor llegado, con bootstrap.

| Resolución | Llegadas | LKC latente CelLIA (E5) | IDW | Kriging | E5 − kriging [IC 95 %] | E5 − IDW | E5 − sin órgano (E6) |
|---|---|---|---|---|---|---|---|
| 6 | 5 | 0,487 | 0,491 | 0,543 | −0,056 [−0,122, +0,025] | −0,005 | −0,001 |
| 7 | 35 | 0,346 | 0,343 | 0,352 | −0,005 [−0,018, +0,007] | +0,004 | +0,001 |
| 8 | 85 | **0,362** | 0,365 | 0,373 | **−0,011 [−0,018, −0,004]** | −0,003 [−0,008, +0,003] | −0,000 |
| 9 | 151 | **0,342** | 0,343 | 0,350 | **−0,008 [−0,013, −0,002]** | −0,001 [−0,006, +0,004] | **−0,003 [−0,005, −0,000]** |

**Efecto de la segunda ronda.** Al ampliar la rejilla en los bordes, el IDW mejora mucho porque gana con 64–128 vecinas y potencia 0,5. Con eso pasa a ser el mejor estimador en las pseudo-vacías de las cuatro resoluciones. El kriging también mejora con 96 vecinas. La LKC latente no mejora: bajar la tasa de aprendizaje o el número de iteraciones la empeora, así que su óptimo ya estaba dentro de la rejilla.

**Lectura**
1. **H-R2 se sostiene, pero solo en el sentido débil.** La LKC latente de CelLIA estima las celdas vacías **al menos tan bien como el kriging**: en resoluciones 8 y 9 mejora un 2–3 %, con un intervalo que excluye el cero. Sin embargo, **empata con el IDW bien ajustado** en todas las resoluciones. Con la red de sensores de Stuttgart, que es densa, una interpolación sencilla con muchas vecinas ya recoge casi toda la información.
2. **El órgano casi no aporta.** E5 frente a E6 da −0,003 en resolución 9 y nada en las demás. El órgano sin aprendizaje (E4) queda al nivel de la mediana regional.
3. **El tejido literal**, los anillos H3, es el peor estimador en resolución fina, porque los anillos cercanos están casi vacíos. El contexto local útil es por distancia, no por anillo.
4. **No hay curva de arranque.** El error semana a semana sube o baja igual para todos los estimadores, por el tiempo meteorológico y la estación del año, no por aprendizaje. Esto es así porque los estimadores no usan el propio sensor.
5. **Las diferencias son pequeñas frente al error total**, alrededor de 0,34 en log, es decir, un 40 %. El sesgo propio de cada sensor barato domina el error. Sin ese sesgo, solo con la dinámica temporal, el error es de 0,22 y el orden se mantiene.

**Predicción registrada para la evaluación (2022–2025)**
- E5 ≤ kriging en resoluciones 8 y 9, con una diferencia de 0 a −0,015.
- E5 ≈ IDW.
- E5 ≈ E6.

**Límite.** Algunos ganadores siguen en el borde: kriging con 96 vecinas y tejido con anillo 6. No se amplía más, porque el tejido es el peor estimador y el kriging ya empata con el IDW. Se informa.

## 21. Bloque B: detección de fallos (diseño en la selección, 28 nov)

Sigue lo registrado en §2bis y en la tabla de estrategias de detección: sensores de temperatura y humedad, tres clases (sano, fallo y cambio real), exhaustividad con un 1 % y un 5 % de aislamiento falso, latencia y resultados por tipo y por magnitud.

**Datos.** Nodos válidos de Stuttgart en 2019–2021 con al menos 60 días de temperatura. El punto de rocío de referencia es el de la estación DWD más cercana.

**Inyección** (semilla 3000)
- **Fallos:** cada nodo sufre de media uno cada 120 días con datos. Duran 2, 3, 4, 7 o 14 días.
  - Desplazamiento de ±1, 2, 3 o 6 °C. El valor de 6 °C es la mediana de los desplazamientos reales de la prueba 1.
  - Deriva lineal hasta esos mismos valores.
  - Valor atascado, con la temperatura y la humedad congeladas.
  - Hueco de datos.
- **Cambios reales:** desplazamiento coherente de ±1 a 4 °C, durante 1 a 5 días, en todos los nodos a menos de 1 km de un centro elegido al azar. Debe **no** marcarse como fallo.

**Señales diarias**
- Residuo frente a la mediana regional.
- Residuo frente a los vecinos: radio de 1 o 3 km, o los 8 o 16 más cercanos.
- Residuo frente al tejido: IDW a menos de 3 km.
- Punto de rocío frente a la DWD.
- I de Moran local y Getis-Ord Gi* del residuo.
- Desviación típica intradiaria, para detectar valores atascados.
- Fracción de huecos.
- z robusto frente a la propia historia, usando solo días anteriores.

**Estrategias**, de 18 familias:
- las 16 de la tabla registrada;
- **17, CelLIA por órgano:** residuo frente al órgano, con z sobre la propia historia y exigencia graduable de confirmación entre variables (cruz = 0, 0,5 o 1);
- **18, HGB supervisado.**

Cada familia recibe como máximo 20 configuraciones de su rejilla. Las aprendidas se entrenan con 2019–2020 y la selección se hace con 2021.

**Métrica principal.** Exhaustividad en los días con fallo de 2021, con el umbral que marca el 5 % de los días sanos. Se informan también:
- la exhaustividad al 1 %;
- el AUC fallo frente a cambio real;
- la fracción de días con cambio real marcados como fallo;
- la latencia;
- la exhaustividad por tipo y por magnitud.

### 21.1 Resultado del bloque B en la selección (244 configuraciones de 18 familias, ningún error)

Días de fallo en 2021: 3 242 de desplazamiento, 2 098 de deriva, 1 844 de valor atascado y 1 240 de huecos.

**Los huecos no los detecta ninguna familia.** En un día sin ningún dato no hay señal que calcular, así que el detector no puntúa. Se informan aparte, porque detectarlos es trivial con una simple comprobación de disponibilidad. La métrica principal se da **sin los huecos**.

Mejor configuración de cada familia:

| Familia | Exhaustividad al 5 % (sin huecos) | Al 1 % | Cambios reales marcados como fallo (al 5 %) | AUC fallo frente a cambio real | Latencia (días) |
|---|---|---|---|---|---|
| 18 HGB supervisado (cota) | **0,594** | **0,416** | 0,179 | 0,732 | 0,72 |
| 15 Votación 2 de 3 | 0,542 | 0,289 | 0,246 | 0,699 | 0,92 |
| **17 CelLIA por órgano** | 0,539 | 0,271 | **0,313** | 0,661 | 0,93 |
| 02 z robusto sobre la propia historia | 0,519 | 0,269 | 0,309 | 0,659 | 1,00 |
| 12 Logística supervisada | 0,507 | 0,269 | 0,174 | 0,707 | 0,86 |
| 03 CUSUM | 0,507 | 0,074 | 0,275 | 0,608 | 0,95 |
| 14 Dos señales (CelLIA v2) | 0,451 | 0,241 | 0,159 | 0,719 | 1,20 |
| 13 Una señal persistente (CelLIA v1) | 0,447 | 0,224 | 0,099 | 0,766 | 1,72 |
| 04 Umbral conforme por sensor | 0,403 | 0,107 | 0,093 | 0,738 | 1,02 |
| 16 Moran + entre variables | 0,370 | 0,179 | 0,093 | 0,732 | 1,28 |
| 07 I de Moran local | 0,305 | 0,048 | **0,035** | **0,749** (0,811 como máximo) | 1,31 |
| 05 Diferencia con los vecinos | 0,273 | 0,030 | 0,032 | 0,752 | 1,46 |
| 01 Umbral fijo (base) | 0,261 | 0,025 | 0,089 | 0,688 | 1,43 |

El resto de familias queda entre 0,23 y 0,35.

**Por tipo y magnitud**, con la mejor configuración de cada familia:
- **Valor atascado:** es lo más fácil. El HGB detecta el 90 % y CelLIA el 66 %.
- **Deriva:** es lo más difícil. Ninguna familia pasa del 34 %.
- **Desplazamiento de 1 °C:** casi indetectable, entre el 4 y el 17 %.
- **Desplazamiento de 6 °C:** entre el 52 y el 84 %.

**Lectura**
1. **Entre los detectores no supervisados, CelLIA por órgano está en cabeza** (0,539), empatado con la votación 2 de 3 (0,542). Supera al z robusto sobre la propia historia (0,519), aunque por poco, y supera claramente al umbral fijo, que es la base (0,261): duplica su exhaustividad. Pero no llega al HGB supervisado (0,594), que es la cota superior porque conoce los tipos de fallo inyectados.
2. **CelLIA confunde los cambios reales con fallos.** Su mejor configuración elige **no** exigir la confirmación entre variables (cruz = 0) y marca como fallo el 31 % de los días con un cambio real local. Las señales espaciales, Moran y diferencia con vecinos, apenas confunden: entre el 3 y el 4 %. Pero detectan mucho menos.

   Hay un **compromiso claro entre exhaustividad y distinción**, y ninguna familia consigue las dos cosas a la vez. La versión v2 de CelLIA (14, dos señales) se sitúa en medio: 0,451 de exhaustividad y 16 % de cambios reales confundidos.
3. **El órgano frente a la propia historia** (17 frente a 02) aporta +0,02, una diferencia pequeña. El contexto del órgano mejora algo la referencia contra la que se compara cada sensor.
4. **La persistencia apenas sirve.** En casi todas las familias gana N = 1: exigir varios días seguidos retrasa la detección y no compensa con más precisión.

**Predicción registrada para la evaluación con fallos de semilla 4000 en 2022–2025**
- CelLIA por órgano ≥ z robusto sobre la propia historia.
- CelLIA por órgano < HGB supervisado.
- CelLIA marca como fallo los cambios reales más que las señales espaciales.

**Pendiente**
- La parte de **respuesta** (contención y coste en precisión de las estrategias a–h).
- Comparaciones emparejadas con intervalo de confianza por evento, que se harán en la evaluación.

## 22. Bloque C: compuerta de margen (selección, 28 nov)

**Montaje.** Se toman 250 sensores elegidos al azar (semilla 3000) entre los que tienen al menos un 80 % de cobertura en 2019–2021, y 4 000 instantes por sensor. Se entrena con 2019–2020 y se valida con 2021, unas 334 000 filas.
- **Objetivo:** la temperatura del propio sensor a +1 h y a +24 h, modelada como incremento sobre la actual.
- **Modelos:**
  - persistencia;
  - climatología de 14 días;
  - vecinos;
  - ARX (regresión ridge sobre retardos);
  - HGB centralizado como cota superior.
- **Conjuntos de entrada:** C0 a C3, según §2bis (`results/prueba2_seleccion/C/C_compuerta.csv`).

| Horizonte | Persistencia (MAE, °C) | Mejor ARX | Mejor HGB | Mejora sobre la persistencia | ¿Pasa la compuerta del 10 %? |
|---|---|---|---|---|---|
| **+1 h** | 0,959 | 0,692 (C2/C3) | **0,604** (C3) | **37 %** (ARX 28 %) | **Sí** |
| **+24 h** | 2,429 | 2,409 (C2) | 2,375 (C3) | 2,2 % | **No** |

Aporte de cada conjunto de entradas a +1 h, con HGB:

| Conjunto | MAE | Mejora sobre la persistencia |
|---|---|---|
| C0 | 0,625 | 34,9 % |
| C1 | 0,628 | 34,5 % |
| C2 (con DWD) | 0,610 | 36,4 % |
| C3 (con entorno) | 0,604 | 37,0 % |

Las observaciones DWD aportan 2 puntos. La humedad y el entorno, casi nada.

**Lectura**
- **A +1 h hay margen de sobra.** El bloque C se evalúa a ese horizonte.
- **A +24 h no hay margen sin pronósticos numéricos**, como ya se anticipaba en §2bis: ni con las observaciones de las estaciones DWD se pasa del 2 %. Así que **la conclusión de la prueba 1 a +24 h** (CelLIA ≈ persistencia) **era cosa de la tarea**: nadie puede superar a la persistencia a ese horizonte solo con observaciones.
- **+24 h con ICON:** la compuerta se repetirá con los pronósticos ICON. Solo existen desde noviembre de 2022, así que la selección iría de noviembre de 2022 a octubre de 2023, según §16. Antes hay que descargarlos (Open-Meteo, pronósticos históricos).

**Siguiente.** Comparación federada a +1 h con el mismo motor que el bloque A (`fl_A`), adaptado. Aquí **todos los sensores tienen su propia verdad**, así que es el escenario federado natural: cada sensor es un cliente.
- **Estrategias:** central, local, FedAvg, FedProx, jerárquico y CelLIA.
- **Modelos:** lineal y MLP.
- **Entradas:** C0 y C2, para separar el efecto de la información del efecto de la organización.

### 22.1 Bloque C federado a +1 h (960 configuraciones, ningún error)

Hay 250 clientes, que son sensores con su propia verdad. Se entrena con 2019–2020 y se valida con 2021. La selección es anidada sobre 5 grupos de clientes. MAE en °C. Persistencia: 0,959.

| Estrategia | C0 lineal | C0 MLP | C2 lineal | C2 MLP |
|---|---|---|---|---|
| Central (techo) | 0,729 | **0,619** | 0,675 | **0,591** |
| Local (cada sensor por su cuenta) | **0,721** | 0,641 | **0,661** | 0,650 |
| FedAvg | 0,732 | 0,628 | 0,687 | **0,611** (mejor federada) |
| FedProx | 0,732 | **0,626** (mejor federada) | 0,687 | 0,626 |
| Jerárquico estándar | 0,732 | 0,640 | 0,680 | 0,614 |
| **CelLIA** | 0,732 | 0,630 | 0,681 | 0,621 |

Comparaciones emparejadas de CelLIA en MLP:

| Conjunto | Frente a | Diferencia [IC 95 %] |
|---|---|---|
| C0 | FedAvg | +0,002 [+0,001, +0,003] |
| C0 | FedProx | +0,004 |
| C2 | FedAvg | +0,010 [+0,006, +0,015] |
| C2 | Jerárquico | +0,006 |

**Lectura**
1. **Hay margen sobre la persistencia, y todas las estrategias lo aprovechan.** CelLIA en MLP C2 mejora la persistencia un 35 %, pero **no supera a ninguna federada estándar**. En MLP queda ligeramente por detrás de FedAvg, por 0,002–0,010 °C, una diferencia significativa pero mínima. En lineal empata con FedAvg y con el jerárquico.
2. **En lineal gana el modelo local:** cada sensor con su propio ARX. En MLP gana el central. Con modelos sencillos, la personalización pesa más que compartir.
3. **La información pesa más que la organización.** Añadir las estaciones DWD (de C0 a C2) mejora entre 0,02 y 0,06 °C en todas las estrategias. Las diferencias entre estrategias federadas son de 0,00 a 0,02.
4. **Se confirma la prueba 1 en un horizonte con margen:** CelLIA iguala a las federadas estándar y no las mejora. Por tanto, la conclusión de la prueba 1 **no era solo cosa de la tarea a +24 h**. A +1 h, donde sí hay margen, tampoco aparece ventaja.

**Límite.** Varias ganadoras en MLP quedan en el borde de lr = 1,0 y 480 rondas, igual para todas las estrategias. No se amplía más, porque la mejora entre los últimos valores de la rejilla es menor que 0,01.

**Pendiente del bloque C:** la compuerta y la comparación a +24 h con pronósticos ICON (descarga desde noviembre de 2022).

### 22.2 Pronósticos ICON: qué hay y cómo se usan (29 nov)

**Fuente.** Open-Meteo, modelo `icon_seamless` (ICON-D2 combinado con ICON-EU y global), a través de la **API de ejecuciones previas** (`previous-runs-api`), con las variables `*_previous_day1`. Es el valor que predijo, para cada hora, la ejecución emitida **al menos un día antes**. Con eso, la predicción a +24 h solo usa información disponible en el momento de predecir.

**Fuente descartada.** La API de pronósticos históricos (`historical-forecast-api`), aunque tenga datos desde 2022, no sirve. Encadena los primeros pasos de cada ejecución, es decir, pronósticos a muy corto plazo. Usarla para +24 h sería **una fuga**: daría por pronóstico a 24 h algo emitido pocas horas antes.

**Disponibilidad comprobada.** El primer valor de `previous_day1` es del **2024-01-19 a las 12:00**, en las cuatro variantes de ICON. No hay nada en 2022–2023. En consecuencia, **cambia la ventana prevista en §16**, que iba de noviembre de 2022 a octubre de 2023 y es imposible.

| Uso | Periodo |
|---|---|
| Selección, entrenamiento | 2024-01-19 – 2024-08-31 |
| Selección, validación | 2024-09-01 – 2024-12-31 |
| Evaluación (un solo disparo) | 2025-01-01 – 2025-12-31 |

**Limitaciones**
- Solo hay unos 7 meses de entrenamiento, y la validación no cubre todas las estaciones del año.
- La selección de C con ICON usa datos de temperatura de 2024, que pertenecen al periodo de evaluación de los otros bloques (2022–2025). Se acepta porque es otra tarea, la predicción de temperatura con ICON, y no se mira ningún error de PM ni de detección. Se informará.

**Descarga** (`descarga_icon.py`). Un punto por celda H3 de resolución 7 con sensores en 2024–2025 (241 en Stuttgart y 149 en Berlín) y uno por estación DWD (17). Variables a un día vista: temperatura, humedad relativa, punto de rocío, viento a 10 m, nubosidad y radiación de onda corta. Cobertura comprobada en el primer punto: 99,9 %.

### 22.3 Compuerta a +24 h con ICON (selección: entrenamiento 2024-01-19 – 2024-08-31, validación 2024-09 – 2024-12)

250 sensores y 3 000 instantes por sensor; 273 568 filas de validación. Tabla en `results/prueba2_seleccion/C/C24_compuerta_icon.csv`. El conjunto C4 añade a C2 el pronóstico ICON a un día vista de la celda H3 de resolución 7 del sensor para la hora objetivo, más la diferencia con el pronóstico de ahora.

| Modelo | MAE (°C) | Mejora sobre la persistencia |
|---|---|---|
| Persistencia a 24 h | 2,420 | — |
| **ICON bruto** | 2,647 | **−9 %** |
| ARX C4 (ICON + historia del sensor + DWD) | **1,378** | **+43 %** |
| HGB C4 | 1,431 | +41 % |
| ARX / HGB C0 y C2 (sin ICON) | 2,48–2,66 | −2 a −10 % |

**Comprobación de la descarga.** El ICON a un día vista acierta la temperatura de las estaciones DWD con un MAE de 1,0–1,4 °C. En los sensores baratos, sin embargo, es peor que la persistencia, porque cada sensor tiene su propio sesgo por exposición al sol, ubicación y altura.

**Lectura**
- **La compuerta a +24 h pasa con ICON**, por un 43 %. Sin ICON, con solo 7 meses de entrenamiento y la validación en otoño, ningún modelo supera a la persistencia: la deriva estacional penaliza a los modelos aprendidos.
- Es el caso más favorable a un aprendizaje por sensor o por grupo: hay que **corregir localmente** un pronóstico global.
- Comparación federada en marcha con C0 y C4 (`fl_C24.py`, 960 configuraciones).

### 22.4 Bloque C federado a +24 h con ICON (960 configuraciones, ningún error)

250 clientes; selección anidada sobre 5 grupos de clientes. MAE en °C. La persistencia da 2,420 y la compuerta, ARX centralizado, 1,378.

| Estrategia | C0 lineal | C0 MLP | C4 lineal | C4 MLP |
|---|---|---|---|---|
| Central | 2,448 | **2,394** | 1,392 | **1,379** |
| **Local** (un MOS por sensor) | 2,492 | 2,443 | **1,321** | 1,472 |
| FedAvg | 2,467 | 2,437 | 1,401 | 1,424 |
| FedProx | 2,466 | 2,433 | 1,400 | 1,406 |
| Jerárquico estándar | 2,470 | 2,420 | 1,389 | 1,420 |
| **CelLIA** | 2,465 | 2,436 | 1,392 | 1,411 |

Comparaciones emparejadas de CelLIA con C4:

| Modelo | Frente a | Diferencia [IC 95 %] |
|---|---|---|
| Lineal | FedAvg | −0,009 [−0,011, −0,007] |
| Lineal | Jerárquico | +0,003 |
| Lineal | **Local** | **+0,071 [+0,033, +0,105]** |
| MLP | FedAvg | −0,013 [−0,018, −0,008] |
| MLP | Jerárquico | −0,009 [−0,020, −0,001] |
| MLP | FedProx | +0,005 [−0,001, +0,011] |

**Lectura**
1. **Con ICON, lo que gana es la personalización por sensor.** Un MOS lineal propio de cada sensor (local) da 1,321 °C: un 45 % mejor que la persistencia y un 5 % mejor que cualquier estrategia que comparta modelo. El sesgo de cada sensor (sol, ubicación, altura) es propio de ese sensor, y un modelo compartido no lo recoge.
2. **CelLIA mejora ligeramente a FedAvg**, entre un 0,6 y un 0,9 %, con un intervalo de confianza que excluye el cero. Empata con FedProx y con el jerárquico, y queda muy por detrás del local. El órgano es un punto intermedio entre global y personal, pero **la personalización total gana**.
3. **Sin ICON** (C0) nadie supera a la persistencia: valores de 2,39 a 2,49 frente a 2,42.

**Cuestión de justicia en la comparación.** La versión de CelLIA de esta búsqueda tiene un modelo por órgano y sinapsis, pero **no incluye la corrección local por célula** (LKC). Esa corrección es parte de CelLIA: es el agrupamiento parcial (S_c + λ·v)/(N_c + λ) de la prueba 1 v2 y las estrategias (24) y (25) registradas en §3. Tampoco se han probado las líneas base personalizadas registradas: Ditto y FedRep/FedPer.

En una tarea en la que gana la personalización, la comparación justa necesita las dos cosas:
- CelLIA con corrección local por célula;
- las federadas personalizadas estándar.

**Pendiente antes del registro:** añadir «CelLIA completo, con corrección local de la LKC», Ditto y FedRep a `fl_C24.py` y `fl_C.py`, con el mismo presupuesto.

### 22.5 Bloque C con CelLIA completo y federadas personalizadas (1 280 configuraciones más, ningún error)

Se añaden cuatro estrategias, con 40 configuraciones por estrategia, modelo y conjunto de entradas:
- **CelLIA completo:** órganos + sinapsis + **corrección local de la LKC**. Cada célula-cliente estima su propio sesgo, o su sesgo y su pendiente, sobre la predicción del órgano, encogidos hacia ella con λ, es decir, agrupamiento parcial. La corrección no sale del cliente.
- **FedAvg + corrección LKC:** la misma corrección sobre FedAvg, como ablación del órgano.
- **Ditto:** un modelo personal con ancla proximal al global.
- **FedRep:** cuerpo compartido y cabeza personal.

MAE anidado, con las entradas completas (C2 a +1 h, C4 a +24 h):

| Estrategia | +1 h lineal | +1 h MLP | +24 h ICON lineal | +24 h ICON MLP |
|---|---|---|---|---|
| Ditto | **0,660** | 0,607 | **1,301** | 1,355 |
| FedRep | 0,687 | **0,591** | 1,367 | **1,335** |
| Local | 0,661 | 0,650 | 1,321 | 1,472 |
| Central | 0,675 | 0,591 | 1,392 | 1,379 |
| **CelLIA completo (con LKC)** | 0,680 | 0,618 | 1,340 | **1,339** |
| CelLIA sin LKC | 0,681 | 0,621 | 1,392 | 1,411 |
| FedAvg + LKC | 0,682 | 0,616 | 1,348 | 1,356 |
| FedProx / FedAvg | 0,687 | 0,611–0,626 | 1,400 | 1,406–1,424 |

Comparaciones emparejadas de CelLIA completo a **+24 h con ICON**:

| Frente a | Lineal [IC 95 %] | MLP [IC 95 %] |
|---|---|---|
| CelLIA sin LKC | **−0,052 [−0,074, −0,030]** | **−0,072 [−0,098, −0,046]** |
| FedAvg + LKC (aporte del órgano y las sinapsis) | **−0,008 [−0,010, −0,006]** | **−0,017 [−0,025, −0,006]** |
| FedProx | −0,060 | −0,068 |
| FedRep | −0,027 [−0,040, −0,013] | +0,004 [−0,013, +0,018] |
| Ditto | +0,039 [+0,030, +0,048] | −0,016 [−0,034, −0,001] |
| Local | +0,020 [−0,007, +0,038] | −0,134 |

**Lectura**
1. **A +24 h con ICON, CelLIA completo entra en el grupo de cabeza.**
   - En MLP es, junto con FedRep, el mejor: empate sin diferencia significativa. Supera a Ditto, a FedAvg + LKC, a FedProx y al central.
   - En lineal solo lo supera Ditto, por 0,039, y empata con el modelo local.
   - Mejora la persistencia en un 45 %.
2. **La corrección local de la LKC es la pieza que más aporta:** de −0,05 a −0,07 °C. Es la parte personal de CelLIA.
3. **Primera evidencia positiva consistente del órgano y las sinapsis.** Combinados con la LKC, mejoran a «FedAvg + la misma corrección LKC» en los dos modelos, entre −0,008 y −0,017 °C, con intervalos que excluyen el cero. Es poco, un 0,6–1,3 %, pero es la primera vez que la estructura de órganos aporta algo de forma consistente. Ocurre precisamente en la tarea con un sesgo local que corregir.
4. **A +1 h, la corrección LKC casi no aporta** (−0,001 a −0,003): el último valor del propio sensor ya lleva su sesgo. CelLIA queda en mitad de la tabla. Ditto y el local ganan en lineal; FedRep y el central, en MLP.
5. **Las federadas personalizadas estándar** (Ditto y FedRep) son las rivales más exigentes del bloque C. Se registran como líneas base más exigentes, junto a FedProx.

**Predicción registrada para la evaluación (2025)**
- A +24 h con ICON: CelLIA completo ≈ la mejor personalizada (Ditto o FedRep), con una diferencia de ±0,04.
- CelLIA completo < CelLIA sin LKC y < FedAvg + LKC.

**Límite.** Varios ganadores siguen en el borde de lr y del número de rondas, igual para todas las estrategias. Se informa.

### 21.2 Bloque B, parte de respuesta (selección; 216 ejecuciones, ningún error)

**Montaje** (`fl_B_respuesta.py`). Es la tarea C a +1 h con las entradas C2 y los 250 clientes, con las mejores configuraciones de FedAvg y CelLIA de §22.1.
- **Fallos:** se inyectan en el entrenamiento (2019–2020) de un 0 %, 10 % o 30 % de los clientes y cubren el 25 % de sus horas. Son desplazamientos y derivas de ±2, 4 o 6 °C y valores atascados. 2021 queda limpio y es el periodo en que se mide el error.
- **Detección:** se simula con el punto de trabajo de CelLIA por órgano en §21.1, es decir, exhaustividad de 0,539 con un 5 % de falsos positivos.
- **Repeticiones:** 3 calendarios de fallos (semillas 4100–4102).
- **Respuestas:** las a–h registradas, más CelLIA sin respuesta y un oráculo que quita exactamente las filas con fallo.

MAE en °C en 2021, media de 3 calendarios. La desviación entre calendarios es ≤ 0,002, salvo en Krum.

| Respuesta | Lineal, 0 % | Lineal, 30 % | MLP, 0 % | MLP, 30 % |
|---|---|---|---|---|
| (a) Solo alerta (FedAvg sin cambios) | 0,687 | 0,682 | 0,613 | 0,607 |
| (b) Media recortada 10 % | 0,688 | 0,683 | 0,610 | 0,604 |
| (c) Mediana | 0,691 | 0,685 | 0,621 | 0,612 |
| (d) Krum | 0,710 | 0,698 | **0,681** | **0,706** |
| (e) Mediana geométrica | 0,689 | 0,683 | **0,608** | **0,602** |
| (f) Aislar y desviar al órgano (CelLIA) | **0,681** | **0,676** | 0,622 | 0,615 |
| (f/g) Aislar o desaprender con FedAvg | 0,687 | 0,683 | 0,614 | 0,611 |
| (h) Recortada + aislar | 0,688 | 0,684 | 0,610 | 0,606 |
| CelLIA sin respuesta | 0,681 | 0,674 | 0,622 | 0,613 |
| Oráculo: quitar exactamente los fallos | 0,687 | 0,687 | 0,613 | 0,612 |

**Lectura**
1. **Con fallos realistas, el modelo compartido no se contamina.** Con un 30 % de clientes defectuosos, FedAvg sin ninguna respuesta queda igual o incluso un poco mejor que sin fallos (−0,005), y que el oráculo. La causa es que el modelo predice el **incremento** de temperatura: un desplazamiento constante del sensor desplaza por igual los retardos y el objetivo y no cambia el incremento. Los atascados y las derivas son una parte pequeña de las filas.
2. **Por tanto, no hay nada que contener.** Las diferencias entre respuestas reflejan su efecto sobre el aprendizaje limpio, no sobre los fallos:
   - **Krum perjudica mucho**, de +0,02 a +0,09: tira la información de casi todos los clientes.
   - La mediana coordenada perjudica un poco.
   - La media recortada y la mediana geométrica mejoran algo en MLP (−0,003 a −0,005), con o sin fallos.
   - Aislar cuesta muy poco, porque quita un 5 % de filas sanas por los falsos positivos.
3. **La respuesta de CelLIA** (aislar y desviar al órgano) rinde como CelLIA sin respuesta: aislar ni ayuda ni perjudica.
4. **Dónde sí importa la respuesta:** en el **contexto** que se calcula agregando sensores, no en el entrenamiento federado. En el desarrollo del bloque A (§14.1–§14.2), dejar entrar sensores defectuosos en las medianas del órgano empeoraba la calibración en torno a un 5 %, y la auditoría o el aislamiento lo corregían. La respuesta útil de CelLIA es, por tanto, **aislar sensores del contexto agregado**.

**Para el protocolo**
- Se registra como respuesta por defecto la **mediana geométrica**: es la mejor sin aislar y no cuesta nada sin fallos.
- La comparación principal del bloque B queda en la detección de §21.1.
- Se informará de que, en esta tarea, los fallos realistas no contaminan el aprendizaje federado.

## 23. Protocolo congelado (29 nov 2026)

Aprobado por el investigador principal y congelado antes de calcular ningún error en el periodo de evaluación.
- Documento: `docs/protocolo_prueba2.md`.
- Configuraciones: `config/protocolo_p2_congelado.json`.
- Hashes: `config/protocolo_p2_hash.json`.
- Enmiendas: `config/enmiendas_p2.yaml`, vacío al congelar.
