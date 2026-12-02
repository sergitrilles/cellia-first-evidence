# CelLIA · prueba inicial en notebooks · informe final

27 de noviembre de 2026 · escala `minimo` (Stuttgart, 2018-10 → 2019-09, estable hasta 2019-03-31) · 865 dispositivos de temperatura (856 de Sensor.Community y 9 estaciones DWD), 426 células H3, 25 reservadas para el arranque en frío · 10 semillas emparejadas con 10 calendarios de perturbación (los análisis secundarios, con 5).

Este informe es la lectura crítica de las tablas que produce `11_veredicto.ipynb` (`docs/informe_veredicto_minimo.md`, `results/minimo/`). Donde las reglas automáticas de ese notebook simplifican, aquí se dice. Todas las cifras vienen de ejecuciones reales. La incertidumbre se calcula sobre células, eventos o calendarios, nunca sobre lecturas.

## 1. Respuesta corta

**En esta prueba, CelLIA no aporta un beneficio medible frente a la mejor línea base en los indicadores de error. En varios es peor.** El sistema completo empeora el arranque en frío un 3,0 % [−4,0, −2,2] frente a las comunidades estáticas y la precisión a +24 h un 4,5 % [−5,8, −3,7] frente a FedAvg. A +1 h empeora un 14 %. No alcanza ninguno de los objetivos de error de la Tabla 2.

El resultado es robusto. No cambia de signo en ninguna de las 13 variantes de diseño exploradas. Tampoco cambia al dar a las líneas base el mismo tráfico total o el doble de cómputo. Y se mantiene al quitar la delegación de inferencia, que explica una parte de la pérdida.

Hay tres resultados favorables, todos pequeños o con matices:
- la contención de fallos frente a la agregación robusta;
- el control de los aislamientos falsos (1,8 % de las células sanas al día, por debajo del 5 %);
- la comunicación por dispositivo (0,91 × FedAvg).

**Resultado principal, que condiciona todo lo demás:** con la tarea registrada (temperatura propia a +24 h con las 24 h previas), la persistencia del último valor (MAE 2,54 °C) iguala a todos los métodos aprendidos. La mejor línea base federada se queda en 2,53 °C. El margen sobre el que se comparan los métodos es de un 1–2 %. Los objetivos del 10–15 % de la memoria no son alcanzables para ningún método en esta tarea, y no solo para CelLIA.

> **Corrección posterior (27 de noviembre).** Al preparar la versión 2 se encontró un defecto en la rejilla de ajuste de la v1: para los métodos con un parámetro propio, la tasa de aprendizaje y ese parámetro no se cruzaban. Al FL jerárquico, y por tanto a CelLIA, nunca se le probó la combinación buena (tasa 2,0 con agregación diaria). Con la misma tasa, jerárquico y comunidades estáticas son equivalentes. Una parte de la desventaja de CelLIA en precisión y en arranque en frío (del orden del 2 % de los 3–4,5 %) se debe a este defecto y no a la organización. Los veredictos de la v1 no cambian de signo por ello: incluso sin ese 2 %, CelLIA no alcanza ningún objetivo de error. Pero «perjudica» debe leerse como un límite superior de la pérdida. Lo corrige la versión 2 (exploratoria), en `notebooks_v2/` y `docs/comparacion_v1_v2.md`.

## 2. Resultado por indicador

| Indicador (Tabla 2) | CelLIA | Línea base más exigente | Mejora [IC 95 %] | Objetivo | Veredicto |
|---|---|---|---|---|---|
| Arranque en frío, primera semana, +24 h | 3,09 °C | comunidades estáticas 3,00 | −3,0 % [−4,0, −2,2] | ≥ +15 % | **perjudica** |
| Arranque en frío, día 1 | 2,16 °C | FedAvg 2,20 | +1,6 % [−0,6, +3,9] | ≥ +15 % | no concluyente |
| Recuperación tras cambio local (cuatro definiciones) | — | FedAvg / comunidades estáticas | todos los IC incluyen el cero | ≥ +25 % | no concluyente |
| Precisión, todas las células, +24 h | 3,04 °C | FedAvg 2,90 | −4,5 % [−5,8, −3,7] | ≥ +10 % | **perjudica** |
| Precisión con CoI-FL, células no IID | 2,89 °C | FedAvg 2,85 | −1,3 % [−2,0, −0,5] | ≥ +10 % | **perjudica** (CP2 no superado) |
| Precisión con CoI-FL, dispositivos de vida corta | 3,06 °C | comunidades estáticas 2,99 | −2,4 % [−2,9, −1,9] | ≥ +10 % | **perjudica** |
| Transferencia por sinapsis funcionales | 3,011 °C | órgano sin enlaces 3,014 | +0,1 % [+0,06, +0,18] | sin pérdida | sin pérdida; ganancia sin relevancia práctica (ver §3) |
| Contención de fallos (células sanas afectadas por fallo) | 0,31 | media recortada 0,75 | +58 % [+27, +76] | ≥ +50 % | beneficio formal, con matices (ver §3) |
| Aislamiento falso | 1,8 % diario | — | — | ≤ 5 % | cumple |
| Comunicación por dispositivo | 0,91 × FedAvg | — | — | ≤ 1 (aspiración 0,8) | cumple; no alcanza la aspiración |
| Comunicación total (con célula↔órgano y lateral) | 1,23 × FedAvg | — | — | ≤ 1 | **no cumple** |
| Huella | 3,1 kB (0,8 kB en int8) | — | la cuantización a 8 bits sube el MAE +0,010 °C | MCU | informativo; memoria real no evaluada |

**Puntos de control.**
- **CP1** se supera formalmente, por un efecto del 0,03–0,05 %. No tiene relevancia práctica.
- **CP2** no se supera.
- **CP3** se supera según su regla (menos células afectadas que con agregación robusta, aislamiento falso ≤ 5 %), con los matices de §3.

## 3. Por mecanismo: mantener, simplificar o retirar

| Mecanismo | Qué se ha medido | Recomendación |
|---|---|---|
| **Tejido** (sinapsis anatómicas) | Su efecto sobre el arranque en frío y la precisión es distinguible de cero pero ínfimo: +0,3–0,4 % en las ablaciones. No supera al placebo con enlaces permutados (−0,1 % [−0,3, 0,0]). La premisa no se cumple: las correcciones de células vecinas no se parecen (I de Moran −0,02, p = 0,62) y el entorno no las predice (p = 0,67). Pesar por el parecido del entorno equivale a pesar solo por distancia. | **Replantear antes de construirlo.** Con esta tarea no hay nada local que transferir. Probarlo primero con una tarea cuyo sesgo local sea grande y estable (calibración en campo, relleno de huecos). |
| **Corrección local** | Empeora la precisión (−1,5 % a +24 h) y el arranque en frío (−0,6 %). Solo ayuda a absorber un cambio local (+3,4 % menos de exceso de error). Ningún rango del adaptador (1, 2, 4) mejora a no corregir. | **Simplificar.** Activarla solo tras un cambio detectado, o retirarla si la tarea no tiene sesgo local. |
| **Ponderación por persistencia** | Sin efecto distinguible en ningún indicador. | **Retirar de este piloto.** No hay dispositivos móviles y la persistencia apenas varía. Evaluarla donde los haya (P3, o kits portátiles en P1). |
| **Órganos dinámicos y CoI-FL** | Más imprecisos que las comunidades estáticas y que FedAvg (CP2 no superado). Pertenencia poco estable (índice de Rand ajustado 0,28–0,48 entre revisiones). | **Simplificar:** comunidades estáticas, que son ya la mejor línea base. |
| **Sinapsis funcionales** | La plasticidad poda todos los enlaces durante el periodo estable: 24 transferencias en 10 semillas, 9 revertidas y ninguna en el periodo de perturbaciones. Los enlaces fijos sí transfieren y dan +0,17 % entre órganos, pero en el sistema completo hacen divergir los modelos. Sumar vectores de tarea de 1–3 donantes mejora al receptor un 0,1–0,5 %. | **Mantener la plasticidad como salvaguarda**, pero sin esperar ganancia. La pregunta de la Tarea 4.3 tiene respuesta positiva pero pequeña. |
| **Control inmunitario** | Frente a un umbral fijo, la coherencia espacial divide por tres los aislamientos falsos y casi por dos las células afectadas. Detecta valores atascados (62 %) y desplazamientos grandes (46 % a 8 °C), pero no desplazamientos de 0,5–2 °C ni derivas de hasta 4 °C. Precisión de las cuarentenas muy baja: el 6 % coincide con un fallo inyectado, el 13 % con una anomalía real etiquetada y el 81 % con nada conocido.  La delegación a la réplica empeora la precisión (−1,3 % a +24 h, −4,4 % a +1 h). | **Simplificar:** alertar sin aislar, como prevé la contingencia de CP3. Rehacer la réplica, porque hoy es peor que el propio dispositivo. |
| **Aportación de los dispositivos que solo infieren** | Efecto del 0,03–0,05 %. | **Retirar la aportación;** basta con servirlos. |

**Matices de la contención (CP3).** El daño que un fallo hace a las células sanas es diminuto con cualquier método: entre 0,2 y 1,0 células de unas 220 sanas. La «mejora del 58–69 %» compara 0,31 con 0,75–1,01. FedAvg, sin ninguna protección, deja 0,19. En esta tarea autorregresiva un fallo apenas se propaga. El indicador no discrimina, y el resultado no debe leerse como evidencia a favor de H3.

## 4. Las tres predicciones del principio de funcionamiento

- **P1** (la ganancia del tejido crece con la autocorrelación espacial): **no se cumple.** ρ = −0,07 [−0,42, 0,30]. No hay autocorrelación de las correcciones que aprovechar.
- **P2** (la ganancia es máxima con pocos datos): **no se cumple.** La ganancia no decae con los días de datos (ρ = −0,18 [−0,71, 0,33]).
- **P3** (un fallo rompe el patrón espacial; un cambio lo desplaza): **dirección correcta, separación débil.** El I de Moran local medio es −0,15 en los fallos y +0,27 en los cambios, pero el AUC es solo 0,59 [0,50, 0,68].

Que el principio de agrupamiento parcial no se manifieste es coherente con lo anterior. Cuando las células apenas se diferencian entre sí, no hay nada que tomar prestado.

## 5. Revisión adversarial: qué se sostiene

En resumen:
1. **Fuga entre entrenamiento y evaluación:** descartada. Ningún mensaje toca dispositivos reservados antes de su nacimiento, y toda la selección se hizo en el periodo estable.
2. **Más ajuste para CelLIA:** cierto. CelLIA tuvo más decisiones de diseño seleccionadas, y aun así pierde.
3. **Una referencia trivial iguala a todos:** cierto. Es el resultado principal.
4. **Elección a posteriori:** descartada. El signo es estable en las 13 variantes.
5. **Fallos inyectados fáciles:** en parte. La detección de los inyectados es baja, y la de desplazamientos reales etiquetados es aún menor: se aísla el 12 %, frente al 75 % de los valores atascados reales.
6. **Autocorrelación temporal:** el placebo no distingue el tejido real de uno aleatorio.
7. **Región, variable y red únicas:** no se puede descartar. Todo lo afirmado vale para temperatura en Stuttgart.
8. **Tráfico lateral:** cierto. El total supera a FedAvg (1,23×).
9. **Hardware y red:** no evaluado.

## 6. Criterio final: diez preguntas

1. **¿Beneficio medible?** No en error. Contención y aislamiento falso cumplen, con los matices de §3. La comunicación por dispositivo cumple (0,91×), pero la total no (1,23×).
2. **¿Qué mecanismos lo explican?** La coherencia espacial del control inmunitario es el único que supera claramente a su alternativa ingenua. Los demás no aportan, o aportan menos del 1 %.
3. **¿Se cumplen las predicciones?** No: P1 y P2 no; P3 apunta en la dirección correcta, pero con separación débil.
4. **¿Evidencia más convincente?** El arranque en frío de células reservadas frente al placebo de enlaces permutados (−0,1 %), junto con la persistencia igualando a todos los métodos.
5. **¿Alternativa que lo invalidaría?** Que la tarea no deje margen a ningún método. El control lo confirma más que lo descarta: la persistencia está al nivel de la mejor línea base.
6. **¿Presupuesto de FedAvg con el tráfico lateral?** Por dispositivo sí (0,91×); en total no (1,23×). El tráfico lateral es solo el 1,2 %. El exceso viene del tráfico célula↔órgano.
7. **¿Dónde deja de funcionar?** En esta tarea, en todas partes. El control inmunitario no ve desplazamientos de menos de 4 °C ni derivas de menos de 8 °C. El 41 % de las células tienen un solo dispositivo y solo pueden alertar.
8. **¿Qué depende de la región y las redes?** Todo. Una región, una variable y una red de bajo coste con 9 estaciones de referencia. Hay 4 dispositivos de 865 cuya posición mediana cae fuera de la región (uno en Hamburgo): el filtro se aplicó a la primera posición observada. Es una corrección pendiente en `01`, sin efecto apreciable en los resultados.
9. **¿Reproducible?** Sí, con matices. Los notebooks descargan los datos públicos y fijan semillas y calendarios. En esta ejecución el `01` se ejecutó en el portátil, y el `00` y del `02` al `11` en elcano, con las salidas procesadas copiadas y verificadas. La cadena no se ha ejecutado de una sola vez en una máquina. Versiones de cada máquina en `requirements.txt` y en §7.
10. **¿Qué queda sin resolver?** Si con una tarea con margen sobre la persistencia la organización aporta algo. Energía, latencia, memoria real, red real, firma, privacidad diferencial e inferencia de pertenencia no pueden evaluarse aquí (`docs/no_evaluado.md`).

## 7. Cómo se ejecutó y qué se corrigió por el camino

- **Enmienda 1 (antes de la evaluación):** se retiró el día del año de las entradas.
- **Corrección importante, descubierta tras una primera ejecución en la escala mínima:** las comunidades estáticas salían degeneradas (252 de 256 células en una). Se cambió el agrupamiento, con un criterio que no mira el error de ningún método, y se repitió la cadena entera. Los resultados de aquella ejecución se descartaron. Detalle en `docs/registro_experimentos_descartados.md`, entrada 14. En `results/experimentos_descartados.csv`, la columna `ejecucion` indica qué filas pertenecen a esa ejecución descartada. Sus notebooks, tablas y figuras están apartados, sin borrar, en `descartado_2026-11-26_comunidades_degeneradas/`.
- **Máquinas:** el `01` y la depuración se hicieron en el portátil (Windows, Python 3.10.7, torch 2.0.1, CPU). El `00` y del `02` al `11` se ejecutaron en elcano (Linux, Python 3.12.3, torch 2.7.0 de NVIDIA, numpy 1.26.4, h3 4.5.1, en CPU con 4 trabajadores). Las cifras de las dos máquinas no son idénticas bit a bit; todas las de este informe son de elcano.

## 8. Qué cambiaría en el plan de la memoria

1. **Tarea 2.2/2.3:** antes de publicar el protocolo, escoger para P1 tareas donde lo local importe: calibración en campo frente a referencia, relleno de huecos, o predicción con variables exógenas. Exigir en el protocolo que la mejor línea base supere a la persistencia por un margen mayor que los objetivos de la Tabla 2.
2. **Tarea 3.3:** comprobar la premisa del tejido (autocorrelación de las correcciones) como paso previo en cada piloto y no construir el tejido donde no se cumpla.
3. **Tareas 4.1/4.2:** usar las comunidades estáticas como base de los órganos. Llevar la ponderación por persistencia a P3, donde hay movilidad real.
4. **Tareas 5.1–5.3:** limitar el control inmunitario a alertas hasta mejorar la precisión de las cuarentenas, y rehacer la réplica de delegación. Redefinir el indicador de contención: en tareas autorregresivas un fallo no se propaga.
5. **Indicador de comunicación:** fijar si «≤ FedAvg» se refiere al dispositivo o al sistema completo.
6. **Usar elcano para la emulación:** su CPU es unas 6 veces más rápida por proceso que el portátil, y portar el motor a la GPU daría unas 100 veces más velocidad en el paso de entrenamiento. Eso hace viable la escala 2017–2025 y varias regiones.

## 9. Versión 2 exploratoria (27 de noviembre)

> **Exploratoria.** Las mejoras se diseñaron después de ver la v1 (enmienda 2). Se evaluaron con semillas y calendarios nuevos (base 2000, ajuste 177), y toda selección se hizo en el periodo estable. Lo que mejore aquí indica qué probar en un protocolo nuevo, registrado antes. **La v1 sigue siendo el resultado confirmatorio.** Tablas: `results/minimo_v2/`, `docs/informe_veredicto_minimo_v2.md` y `docs/comparacion_v1_v2.md`. Notebooks: `notebooks_v2/` (el 00 y el 01 en el portátil; del 02 al 12 en elcano, con 0 errores).

**Qué cambió.**
- Defectos corregidos:
  - el ajuste pasa a dos etapas: primero la tasa, luego el parámetro propio;
  - se excluyen 4 dispositivos cuya posición mediana cae fuera de la región (quedan 861);
  - se limitan los hilos de las bibliotecas numéricas.
- Corrección local: se estima por agrupamiento parcial explícito, (S_c + λ·v)/(N_c + λ).
- Control inmunitario: aísla solo con dos señales persistentes (si no, alerta) y delega en el órgano.
- Sinapsis: validan con el 30 % de los dispositivos, sin margen y con una poda más lenta.

**Resultado en una frase: la v2 reduce la desventaja de CelLIA casi a cero, pero no la convierte en ventaja en ningún indicador de error.**

| Indicador (frente a la línea base más exigente) | v1 | v2 |
|---|---|---|
| Precisión, MAE a +24 h | −4,5 % [−5,8, −3,7] | −0,7 % [−1,1, −0,4], perjudica pero sin relevancia práctica |
| Arranque en frío, primera semana | −3,0 % [−4,0, −2,2] | −1,6 % [−2,2, −1,1], perjudica |
| CoI-FL en células no IID (CP2) | −1,3 % | −0,4 % [−0,7, −0,2]: CP2 sigue sin superarse |
| Recuperación tras un cambio | no concluyente | no concluyente (+13,5 % [−2,0, +40,4] a +24 h) |
| Transferencia por sinapsis | +0,1 % | 0,0 % [−0,2, +0,1] |
| Contención de fallos | +58 % frente a la media recortada | −228 % [−532, −69]: CP3 no superado |
| Aislamiento falso (notebook 08) | 1,8 % | 1,1 % |
| Comunicación por dispositivo | 0,91 × FedAvg | 0,93 × FedAvg |
| Comunicación total | 1,23 × FedAvg | 2,55 × FedAvg |

**Lectura crítica.**
1. **La mayor parte de la mejora viene de arreglar el ajuste, no de los mecanismos nuevos.**
   - Con el ajuste en dos etapas, el FL jerárquico elige la tasa 2,0 con agregación diaria (`hier_k = 1`). Las líneas base federadas quedan casi empatadas (FedAvg, CFL y FL jerárquico: 2,533 °C en el periodo estable).
   - Esto confirma lo que se vio tras la v1: buena parte de su «perjudica» era un artefacto del ajuste.
2. **La comunicación total de 2,55× no es un coste de las mejoras, sino de la agregación diaria.**
   - La línea base jerárquica con la misma agregación paga lo mismo (2,63×).
   - El ajuste elige la opción más precisa sin mirar el tráfico. En un protocolo nuevo, el tráfico total debería entrar como restricción en la selección.
3. **Corrección local por agrupamiento parcial: es la primera variante que mejora a no corregir, pero la mejora es mínima.**
   - En el periodo estable mejora un +0,26 % [+0,11, +0,43]. Las variantes por SGD empeoran entre un 3,6 % y un 4,8 %.
   - λ se elige en 30 000, el extremo de la rejilla. La corrección queda casi en la media de las vecinas: lo local apenas pesa.
   - En el sistema completo, la ablación no distingue su efecto de cero. Coincide con la premisa del tejido, que sigue sin cumplirse (I de Moran de las correcciones 0,046, p = 0,12).
4. **Control inmunitario: la regla de dos señales cambia contención por aislamientos falsos, y sale perdiendo.**
   - Los aislamientos falsos bajan del 1,8 % al 1,1 %. Las cuarentenas sin explicación apenas bajan (81 % → 78 %).
   - En cambio, la agregación con media recortada deja menos células sanas afectadas (0,40 frente a 1,31).
   - CP3 no se supera; según la contingencia de la memoria, el aislamiento queda reducido a alertas.
   - Lo único nuevo y favorable: **P3 se cumple**. El I de Moran local separa los cambios reales de los fallos (AUC 0,66 [0,58, 0,74]; en la v1 fue 0,59). La señal espacial existe, pero aún no basta para decidir cuarentenas.
5. **Sinapsis: ya no se podan solas, pero no transfieren nada.**
   - Los enlaces viven todo el año (hasta el día 364; en la v1 se apagaban hacia el día 120).
   - Sin embargo, el error de validación con y sin el enlace es el mismo (0,091 frente a 0,091). Las ablaciones las marcan como perjudiciales en la recuperación.
   - Arreglar la poda no basta: los órganos no tienen nada útil que intercambiar en esta tarea.
6. **Ningún mecanismo pasa a «mantener».**
   - El tejido, la persistencia y las sinapsis salen «perjudica».
   - La corrección local sale «sin efecto».
   - El control inmunitario sale «mixto».
   - Los órganos dinámicos y la aportación de los dispositivos que solo infieren (CP1) se simplifican.
   - P2 queda refutada: la ganancia crece con la edad de la célula (ρ = 0,66), al revés de lo que predice.

**Qué se aprende para el plan.** La v2 refuerza la conclusión de la v1 por la vía contraria. Al quitar el defecto de ajuste y mejorar los mecanismos, CelLIA converge con el FL jerárquico, pero no lo supera. En esta tarea, la organización no añade información que la persistencia y FedAvg no tengan ya. Los dos hallazgos que merecen un protocolo propio son:
- la separación espacial entre fallo y cambio (P3), probada en una tarea con fallos reales etiquetados;
- el agrupamiento parcial explícito como forma de la corrección local, probado en una tarea donde lo local importe, como la calibración en campo frente a referencia.

**Incidencia de la ejecución.** En el notebook 10, una versión ingenua dio descriptores de célula no finitos y HDBSCAN falló. Se añadió una guarda que solo actúa en ese caso y el 10 se recalculó entero (registro de descartados, entrada 20; trazas en `results/minimo_v2/logs_elcano/`).
