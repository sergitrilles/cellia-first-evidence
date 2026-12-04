# CelLIA · Prueba 2: calibración de PM2,5, celdas vacías, detección de fallos y predicción

**Informe final (29 de noviembre de 2026)**

Documentos de apoyo:
- Diseño y selección: `plan_prueba2.md` (§0–§23).
- Datos: `procedimiento_prueba2.md`.
- Protocolo congelado: `protocolo_prueba2.md`, con sus hashes en `config/protocolo_p2_hash.json`.
- Enmiendas: `config/enmiendas_p2.yaml` (4 enmiendas).
- Resultados de la evaluación: `resultados_evaluacion_prueba2.md`.

## 1. Qué se quería saber

La prueba 1 (predicción de temperatura en Stuttgart) concluyó que CelLIA no mejora a las líneas base federadas. La prueba 2 comprueba dos cosas:
- si esa conclusión dependía de la tarea;
- si alguna pieza de CelLIA aporta en otras tareas: la LKC, el tejido, los órganos, las sinapsis, el sistema inmunitario o la organización federada.

Para ello se usaron cuatro bloques de tareas, dos regiones (Stuttgart, con Berlín como validación externa sin ningún ajuste), 9 años de datos (2017–2025) y 5 resoluciones H3.

## 2. Cómo se hizo

- **Datos:**
  - Sensor.Community: 4,9 M ficheros diarios, sin ningún fallo de descarga.
  - Referencias oficiales: UBA y EEA (PM2,5).
  - Meteorología: DWD.
  - Pronósticos ICON a un día vista (Open-Meteo, previous runs, sin fuga temporal).
  - Auditoría anual de sensores con las reglas de la prueba 1.
- **Selección:** en Stuttgart, entrenamiento 2019–2020 y validación 2021, salvo C con ICON (2024).
  - 6 197 configuraciones válidas evaluadas: A 2 021 (modelos, órganos × H3 y federado), R 516, B 460 (detección y respuesta) y C 3 200; aparte quedan las del desarrollo descartado.
  - El mismo presupuesto para cada familia y estrategia, con la rejilla ampliada para todos cuando un ganador quedaba en el borde.
  - Selección anidada, para no quedarse con el ganador por azar.
  - Controles triviales y placebo (órganos aleatorios) y ablación pieza a pieza.
- **Protocolo:**
  - Congelado antes de mirar la evaluación, con 12 hipótesis, la predicción de cada una sacada de la selección y su efecto mínimo detectable.
  - Evaluación de un solo disparo en 2022–2025 (2025 en el caso de ICON), en Stuttgart y Berlín, en régimen congelado y con reentrenamiento anual, más una prueba hacia atrás en 2017–2018.

## 3. Resultados principales

| Bloque | Pregunta | Selección | Evaluación | Veredicto |
|---|---|---|---|---|
| **A** Calibración PM2,5 | ¿Aporta el **órgano** como contexto sobre la región? (H-A1) | No (+0,001) | **No**: igual o peor en 10 de 10 casos; hacia atrás, nada en Berlín | ❌ |
| **A** | ¿Aporta el **contexto local** (LKC y tejido)? (H-A2) | Sí (−0,135) | **Stuttgart sí** (−4 a −8 %; también hacia atrás). **Berlín no** | ◐ |
| **A** | ¿Supera alguna estrategia a la **red oficial interpolada** en más de un 10 %? (H-A0) | No (−8 %) | No: entre −7,7 % y +2,6 % | ❌ |
| **A** federado | ¿Mejora **CelLIA federado** al FL estándar? (H-A3) | Empate | Frente a **FedProx**: empate, con tendencia favorable (−3 a −4 %, 3 de 4 casos). Frente a **FedAvg y el jerárquico**: **mejor**; en Berlín con MLP es significativo tras Holm (−0,25 a −0,34 µg/m³). Nunca peor | ✅ (débil) |
| **R** Celdas vacías | ¿Estima la **LKC latente** las celdas vacías al menos como el kriging? (H-R1/R2) | Sí, −2 a −3 % | **Sí**: mejor que el kriging en resoluciones 8–9, con significación tras Holm en Berlín (−0,03 a −0,10 en log). Empata con un IDW bien ajustado | ✅ |
| **R** | ¿Aporta el órgano a la LKC? (H-R3) | No | No | ❌ |
| **B** Fallos | ¿Detecta CelLIA mejor que la historia propia? (H-B1) | Sí (+0,02) | **Stuttgart sí** (+0,01 a +0,03). **Berlín no**: 0,39 frente a 0,60 | ❌ (no generaliza) |
| **B** | ¿Distingue fallo y cambio real? (H-B2) | No | No: confunde el 15–17 % de los cambios reales | ❌ |
| **B** | Mejor detector | Supervisado | **CUSUM** en las dos regiones; la selección no lo anticipó | — |
| **B** respuesta | ¿Hace falta contener a los sensores defectuosos en el FL? | — | No: los fallos realistas no contaminan el modelo federado. La respuesta útil es aislar sensores del **contexto agregado** | — |
| **C** Temperatura a +1 h | ¿Mejora CelLIA a FedAvg? (H-C1) | No | Lineal: algo mejor (≈ 1,5 %). MLP: algo peor | ◐ |
| **C** a +24 h | ¿Hay margen sobre la persistencia sin pronósticos? | No (2 %) | — | La prueba 1 a +24 h no tenía margen |
| **C** a +24 h con ICON | ¿CelLIA + LKC ≈ las personalizadas? (H-C2) ¿Aportan órgano y sinapsis? (H-C3) | Sí y sí | **No y no**: la LKC aporta, el órgano no; ganan Ditto, FedRep o el modelo local | ❌ |

## 4. Conclusiones

1. **Lo que sí funciona de CelLIA**
   - **La LKC latente aprendida.** Estima zonas sin sensores mejor que el kriging y como un buen IDW. Se generaliza a una región nueva.
   - **La corrección local por célula** en tareas con un sesgo propio de cada sensor (+24 h con ICON).
   - **La organización federada en órganos con sinapsis**, como forma de entrenar. Nunca empeora al FL estándar y estabiliza frente a FedAvg y al jerárquico, que a veces fallan. Frente al mejor rival estándar, FedProx, la ventaja es pequeña y no significativa.
2. **Lo que no funciona**
   - **El órgano como unidad de información.** No mejora a una mediana regional ni a órganos aleatorios, en ningún bloque. La forma de agruparlos y la resolución H3 importan poco.
   - **El sistema inmunitario.** No se generaliza a otra ciudad y no distingue un fallo de un cambio real. En la tarea federada no hay contaminación que contener.
3. **La conclusión de la prueba 1 era en parte cosa de la tarea.** A +24 h no hay margen sin pronósticos numéricos. Pero en las tareas con margen (+1 h, y +24 h con ICON) **CelLIA queda al nivel de las mejores federadas estándar, no por encima**.
4. **El rival más exigente casi nunca es el sensor sin corregir**, sino la red oficial interpolada (bloque A), las federadas personalizadas (bloque C) o reglas sencillas como CUSUM (bloque B).
5. **La selección predijo bien la mayoría de los resultados.** Se cumplieron las predicciones de H-A0, H-A1, H-A3, H-R1, H-R2, H-R3 y H-B2. Fallaron H-B1 en Berlín, H-C2, H-C3 y el ganador del bloque B. Todas se informan tal cual.

## 5. Errores propios corregidos durante la prueba (para la transparencia)

- En el desarrollo, los scripts no aplicaban la auditoría de la prueba 1, y 26 sensores excluidos contaminaban los órganos. Se descubrió, se corrigió y se descartaron esos resultados (registro de descartados, n.º 21 y 22).
- Faltaba el control de la red oficial interpolada. Se añadió y pasó a ser la línea base más exigente.
- La interpretación del aporte del órgano en §17 se corrigió con la ablación de §18: el efecto era de los vecinos.
- La ventaja inicial de CelLIA en el FL del bloque A era un artefacto de la rejilla. Se amplió para todos.
- Durante la evaluación hubo fallos operativos que se corrigieron sin tocar la metodología: pliegues vacíos, un comentario que anulaba código y la falta de llegadas en una resolución.
- **Enmienda 2**, decidida después de ver los resultados: mínimo de filas por estación y año, por los pliegues de Nochevieja de 1–120 horas. Se presentan las dos versiones.

## 6. Limitaciones

- Pocas estaciones de referencia en Stuttgart (7–9), con poca potencia en el bloque A.
- Sin PM2,5 horario en Stuttgart antes de 2019.
- ICON a un día vista solo existe desde 2024: un único año de entrenamiento.
- El bloque B registrado no guardaba puntuaciones por evento. Los intervalos por evento se añadieron después, como análisis exploratorio (§7).
- En el bloque C, la unidad son 5 grupos de clientes.
- Varios ganadores en el borde del número de rondas y de la tasa de aprendizaje, igual para todas las estrategias.
- Los árboles federados no estaban en el protocolo. Se añadieron después, como análisis exploratorio (§7).
- La red de sensores se ha reducido a la mitad entre 2019 y 2025.

## 7. Análisis exploratorios posteriores al registro

> Se decidieron y se hicieron **después** de congelar el protocolo y de ver la evaluación. No cambian ningún veredicto de §3 y no llevan corrección de Holm. Detalle en `resultados_evaluacion_prueba2.md`, sección «Análisis exploratorios posteriores al registro».

**E1 · ¿De dónde viene la ventaja de CelLIA federado?** Se quitaron las sinapsis (α = 0), con los mismos órganos y los mismos hiperparámetros congelados.
- Sin sinapsis, CelLIA empeora en los 8 casos (2 regiones × 2 regímenes × 2 modelos), entre 0,15 y 0,28 µg/m³. El intervalo excluye el cero en los dos casos de Stuttgart con reentrenamiento anual.
- Sin sinapsis, el FL por órganos es **peor que FedProx** en los 8 casos.
- Las α elegidas son 0,9–0,97: cada órgano toma casi todo de sus vecinos. **Las sinapsis aportan porque devuelven la puesta en común que los órganos aislados pierden**, no porque el órgano sea una buena partición. Esto es coherente con H-A1.

**E2 · Bloque B por evento, con intervalos por conglomerados de sensor.**
- Stuttgart: CelLIA por órgano **empata** con el z robusto propio (+0,006 [−0,003, +0,015]) y con la votación, y es **peor que CUSUM** (−0,032 [−0,043, −0,021]). H-B1 se sostiene en la región de selección solo como empate.
- Berlín: CelLIA queda **−0,29 [−0,34, −0,24]** por debajo de las reglas de historia propia. El fallo de generalización está muy lejos de ser azar.

**E3 · Árboles federados** (FL horizontal de histogramas, equivalente a un HGB ponderado; selección en dos rondas y evaluación en los 10 trabajos).
- **Stuttgart:** CelLIA con árboles (órganos «lugar8», α = 0,99) es lo mejor de todo el bloque A federado: 1,45–1,50 µg/m³, frente a 1,58–1,60 del árbol global y 1,61–1,65 del CelLIA lineal. Los intervalos excluyen el cero.
- **Berlín:** el resultado **se invierte**. Es peor que el árbol global (+0,14 a +0,16) y que el CelLIA lineal registrado (+0,20 en el anual). Sin sinapsis, es el mejor de los árboles.
- **Lectura:** una configuración por órgano extrema, elegida con 7 estaciones y en el borde de la rejilla, no se generaliza. Es el mismo patrón que el detector de CelLIA en el bloque B. Lo que sí es robusto es el **árbol federado global**: igual o mejor que FedProx en los 4 casos, y claramente mejor que el FL con MLP. Debería ser línea base en una prueba futura.

**Balance de los tres análisis exploratorios.** Confirman las conclusiones de §4 y las afinan:
- La pieza útil de CelLIA federado es la **puesta en común entre órganos** (las sinapsis), no la partición en órganos.
- Las configuraciones por órgano elegidas en Stuttgart **no se transfieren** a Berlín, ni en la detección (E2) ni en la calibración con árboles (E3).

**E4 · Cuatro mejoras dirigidas a los fallos anteriores.** Se seleccionaron solo en Stuttgart con las reglas del protocolo y el mismo presupuesto que los rivales, se congelaron y se evaluaron en los mismos trabajos y semillas. Advertencia: Berlín ya no es una validación ciega, porque las mejoras se diseñaron conociendo sus resultados.
- **A · Árbol global con corrección por órgano encogida.** Evita el hundimiento de CelLIA con árboles en Berlín (−0,15 a −0,16 µg/m³) y empata allí con el árbol global, pero en Stuttgart solo lo mejora en 0,02–0,03 (intervalo que roza el cero) y queda por detrás de CelLIA con árboles (+0,10). Es robusta, no la mejor.
- **B · CUSUM sobre el residuo frente a los vecinos.** Detecta un 20–25 % menos de fallos que CUSUM, pero marca como fallo solo el 4–7 % de los cambios reales, frente al 16–24 % de todos los detectores registrados, igual en las dos regiones. Resuelve lo que H-B2 dejó abierto y sugiere usar los dos detectores en cascada.
- **C · CelLIA con cabeza personal (+24 h con ICON).** Mejora a CelLIA en 3 de 4 casos, pero no alcanza a FedRep, al modelo local ni al central. H-C2 sigue sin cumplirse.
- **R · LKC combinada con IDW.** En cada región iguala al mejor de los dos componentes y mejora al otro, con intervalos que excluyen el cero en las resoluciones 8 y 9; nunca es peor que la LKC, el IDW o el kriging.

**Balance de E4.** Las mejoras que funcionan son las que **combinan una pieza robusta con una corrección que se apaga cuando no ayuda** (A, R) o que **cambian la referencia del residuo** (B). Ganan en robustez y en la distinción entre fallo y cambio real, no en el error medio frente al mejor rival. Confirmarlas exige una región o un periodo nuevos.

**Escenario exploratorio Rouen (bloque A).** Se registró aparte (`docs/registro_rouen.md`) y los resultados están en `docs/resultados_rouen.md`. Tiene 22 sensores AirSensEUR con OPC-N, referencias BAM, TEOM y FIDAS, y 42 días de datos de 2023. Las configuraciones congeladas se aplicaron sin reajustar.
- **R2, sinapsis:** se cumple en las 3 estaciones con los dos modelos. Quitarlas empeora en 0,32 µg/m³ con el lineal y en 0,55 µg/m³ con el MLP.
- **R5, árbol con corrección por órgano:** se cumple, sin efecto apreciable.
- **R1, CelLIA lineal frente a FedProx lineal:** indeterminada. CelLIA es mejor en JUS y QDP y peor en SUD3.
- **R3, árbol global frente a FedProx lineal:** no se cumple. El árbol es casi 3 µg/m³ peor en dos de las tres estaciones.

En esta red pequeña, la interpolación de las referencias es casi imbatible; CelLIA lineal la supera en QDP.

## 8. Confirmación preregistrada: unidad F (Fráncfort)

La confirmación se registró en `docs/registro_confirmacion.md`. Los resultados están en `docs/resultados_confirmacion.md`, y la cobertura, publicada antes de evaluar, en `docs/cobertura_frankfurt.md`. Es una región nueva con 16 estaciones UBA y 396 nodos. Las configuraciones y el código están congelados, y solo cambian las copias parcheadas de región y año. Tiene dos regímenes:
- **congelado:** entrena con 2019–2021 y evalúa 2022–2025;
- **anual:** cada año de 2022 a 2025.

La unidad T (2026) está aplazada porque el archivo de Sensor.Community bloquea las descargas.

De los 26 contrastes, 12 se cumplen, 4 se cumplen sin Holm (14 contrastes corregidos), 6 quedan indeterminados y 4 no se cumplen.

- **P2, sinapsis:** se confirman en dirección en los cuatro contrastes. Quitarlas empeora entre 0,15 y 0,23 µg/m³, y todos los intervalos excluyen el cero. Con Holm solo sobrevive el MLP congelado.
- **P3, árbol global frente a FedProx lineal:** se cumple en los dos regímenes; el árbol es mejor en 0,19–0,25 µg/m³.
- **P7, CUSUM sobre el residuo:** se cumple en los dos regímenes; marca unos 12 puntos menos de cambios reales como fallo, con p < 10⁻⁴.
- **P10 y P11, personalización a 24 h:** se cumplen en los cinco grupos.
- **P1 y P5:** se cumplen en el régimen anual, pero no en el congelado.
- **P6:** se cumple en el congelado (CUSUM detecta más fallos que CelLIA por órgano) y queda indeterminada en el anual.
- **P4:** indeterminada, y la estimación va en contra de lo previsto. En Fráncfort, CelLIA con árboles es la mejor estrategia del régimen congelado.
- **P8 y P9 (llegadas reales):** poco concluyentes, con 50–55 llegadas.

En la ejecución hubo tres incidencias técnicas, todas corregidas antes de leer ningún resultado y anotadas en el registro:
- la hora frontera de la UBA (enmienda 4);
- la descarga de ICON, sin salida a internet en elcano;
- un comentario del parcheador que anulaba una línea del bloque C.
