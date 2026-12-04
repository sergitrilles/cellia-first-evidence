# CelLIA · prueba 2 · registro de la confirmación (Fráncfort y 2026)

**Fecha de registro:** 2 de diciembre de 2026, antes de descargar ningún dato de Fráncfort ni de 2026.

**Decisión del investigador principal:** Fráncfort (Rin-Meno) como región nueva, con los cuatro bloques, y el año 2026 como periodo nuevo. Censo y motivos en `docs/propuesta_confirmacion_region.md`.

**Huella:** `docs/registro_confirmacion.sha256`.

## 1. Qué se confirma

Las conclusiones de la evaluación registrada y de los análisis exploratorios E1–E4 (`docs/resultados_evaluacion_prueba2.md`), con datos que no se han visto:

- **Unidad F:** Fráncfort, 2019–2025, con los mismos regímenes que Berlín:
  - congelado: entrena con 2019–2021 y evalúa 2022–2025;
  - anual: para cada año de 2022 a 2025, entrena con todo lo anterior y evalúa ese año;
  - bloque C con ICON: entrena con 2024 y evalúa 2025.
- **Unidad T:** el año 2026 (de enero a noviembre) en Stuttgart, Berlín y Fráncfort:
  - régimen **anual2026**: entrena con 2019–2025 y evalúa 2026;
  - régimen **congelado2026**: entrena con 2019–2021 y evalúa 2026;
  - bloque C con ICON: entrena con 2025 (un año, como en la evaluación registrada) y evalúa 2026.

## 2. Qué no se toca

- **Configuraciones:** se usan los ficheros ya congelados, sin cambiar ningún valor:
  - `protocolo_p2_congelado.json`;
  - `arboles_congelados.json`;
  - `mejoras_congeladas.json`.
- **Código:** los scripts de evaluación y de análisis son los mismos que en Berlín. Solo cambian:
  - la tabla de regiones de cada script, donde se añade el recorte de Fráncfort;
  - los años, para incluir 2026;
  - la descarga de UBA, que se migra a la API v4 (§4).
  - Los cambios se generan con un parcheador; los originales no se tocan.
- **Semillas, métricas, pliegues y estadísticos:** los mismos que en la evaluación registrada.
  - Bootstrap con semilla 3000; Wilcoxon.
  - A: por estación, con la enmienda 2 (≥ 336 filas de evaluación por pliegue) y 3 semillas en el FL.
  - B: semilla 4000, por evento, con conglomerados por sensor.
  - R: llegadas reales emparejadas por sensor.
  - C: 5 grupos de clientes y 3 semillas.
- **Construcción de la región nueva:** el mismo procedimiento que en Berlín, sin elegir nada a la vista de los resultados:
  - recorte;
  - auditoría anual (interiores, menos de 14 días, fuera de la región);
  - pares sensor–estación (< 1,5 km);
  - rásteres Copernicus DEM GLO-30 y ESA WorldCover 2021;
  - órganos;
  - puntos ICON.

**Recorte de Fráncfort:** 49,835–50,385 °N y 8,25–9,11 °E, unos 61 × 61 km centrados en (50,11; 8,68), del mismo tamaño que Stuttgart y Berlín.

## 3. Predicciones confirmatorias

Cada predicción sale de lo observado en Stuttgart y Berlín. Se contrastan por separado en F (congelado y anual) y en T (anual2026 en cada región).

**Criterio de cumplimiento**
- **Direccionales:** se cumplen si el IC 95 % excluye el cero en la dirección prevista.
- **De no inferioridad:** se cumplen si el extremo desfavorable del IC 95 % queda dentro del margen.
- **Corrección de Holm** sobre los p de Wilcoxon de las predicciones direccionales, dentro de cada unidad: F por un lado y T por otro.

| Id | Bloque | Predicción | Tipo |
|---|---|---|---|
| P1 | A (H-A3) | CelLIA federado lineal **no peor** que FedProx lineal (margen +0,05 µg/m³) | No inferioridad |
| P2 | A (E1) | Quitar las sinapsis (α = 0) **empeora** CelLIA federado (lineal y MLP) | Direccional |
| P3 | A (E3) | Árbol federado global **no peor** que FedProx lineal (margen +0,05 µg/m³) | No inferioridad |
| P4 | A (E3) | En Fráncfort, CelLIA con árboles es **peor** que el árbol federado global (la configuración por órgano de Stuttgart no se transfiere). Solo en F | Direccional |
| P5 | A (E4) | Árbol global con corrección por órgano **no peor** que el árbol global (margen +0,03 µg/m³) | No inferioridad |
| P6 | B | CUSUM (03) detecta **más** fallos por evento que CelLIA por órgano (17) | Direccional |
| P7 | B (E4) | El CUSUM sobre el residuo (19) marca **menos** cambios reales como fallo que CUSUM, por evento | Direccional |
| P8 | R | En resoluciones 8 y 9, la LKC (E5) es **mejor** que el kriging en las llegadas reales | Direccional |
| P9 | R (E4) | En resoluciones 8 y 9, E7 (LKC + IDW) **no peor** que el mejor de IDW y LKC (margen +0,005 en log) | No inferioridad |
| P10 | C (+24 h, ICON) | La mejor personalizada (mínimo de FedRep, Ditto y local) es **mejor** que CelLIA, en los 5 grupos | Direccional (5 de 5) |
| P11 | C (E4) | CelLIA con cabeza personal es **mejor** que CelLIA (media de lineal y MLP) | Direccional (≥ 4 de 5 grupos) |

**Valoración por predicción**
- **Cumplida:** se cumple en la unidad.
- **No cumplida:** el resultado va en la dirección contraria o queda fuera del margen.
- **Indeterminada:** el IC incluye el cero, en una predicción direccional.

**Informe complementario.** Todas las demás comparaciones de la evaluación registrada y de E1–E4 se repiten igual y se informan sin corrección, como descriptivas.

## 4. Controles previos (antes de evaluar)

1. **Migración de UBA a la v4.** Se vuelven a descargar con la v4 dos estaciones-año de Berlín ya descargadas con la v3 (una de fondo y una de tráfico). Deben coincidir hora a hora; si no, se para y se consulta.
2. **Reproducción.** Con los scripts parcheados se repite un trabajo de Berlín ya evaluado (A congelado, B congelado y R en resolución 8 congelado). Debe dar las mismas cifras.
3. **Cobertura de Fráncfort**, publicada antes de evaluar: auditoría anual, pares sensor–estación por año, órganos por resolución y puntos ICON.
4. **Datos de 2026:** cobertura mensual de Sensor.Community, UBA, DWD (carpeta «recent») e ICON hasta el 30 de noviembre de 2026.

## 5. Reglas de parada

- **No hay segundo disparo.** Si un trabajo falla por un error técnico, se corrige el error y se repite ese trabajo, y se anota. No se repite nada por su resultado.
- **Desviaciones.** Si Fráncfort no alcanza 4 estaciones UBA con sensores emparejados en algún año, ese año se informa sin las predicciones del bloque A, y se anota antes de evaluar.

## 6. Enmiendas

**Enmienda 1 (2 dic 2026).** Se hizo antes de procesar ningún dato nuevo; la descarga estaba en curso.

**Motivo.** Los scripts de B, R y C definen el entrenamiento y la evaluación con un único corte: entrenan antes del corte y evalúan después. El régimen congelado2026 (entrenar con 2019–2021 y evaluar 2026) dejaría dentro de la evaluación los años 2022–2025, salvo que se cambiara la lógica de los calendarios de eventos de B y de los periodos de R y C. Ese cambio va más allá de lo que permite §2.

**Cambios en el régimen congelado2026**
- **Bloque A** (evaluación registrada, FL, árboles y mejora A): **se mantiene**, sin cambiar el código. Se usa un conjunto de trabajo `ev26c_<región>` que contiene solo 2019–2021 y 2026; con corte en 2022-01-01 y fin en 2026-12-01, el script entrena con 2019–2021 y evalúa 2026.
- **Bloques B, R y C:** **se suprime**. En la unidad T se evalúan solo con anual2026.

**Efecto en las predicciones:** ninguno, porque todas las de la unidad T usan anual2026.

**Enmienda 2 (2 dic 2026).** Se hizo antes de procesar ningún dato nuevo. Fija las definiciones operativas de §3 que el texto dejaba abiertas; el código es `results/prueba2_confirmacion/codigo/analiza_conf.py`.

**Régimen anual en F**
- **A:** se promedia por estación la diferencia de los 4 años.
- **R:** se promedia por sensor.
- **B:** se juntan los eventos de los 4 años, con un conglomerado por sensor y año. El p de Wilcoxon se calcula sobre las medias por conglomerado.

**Definiciones por predicción**
- **P2:** se contrasta por separado para el modelo lineal y para el MLP.
- **P9:** se usa la variante E7_E6 (LKC sin órgano + IDW), la que se informó en E4. «El mejor de IDW y LKC» es el de menor error medio en las llegadas de cada unidad y resolución.
- **P10:** en el conjunto C4, con la media de 3 semillas por grupo:
  - «CelLIA» es el mejor de sus dos modelos por MAE medio;
  - «la mejor personalizada» es la combinación de estrategia (FedRep, Ditto o local) y modelo (lineal o MLP) con menor MAE medio.
- **P10 y P11:** «no cumplida» si la diferencia va en contra en al menos 3 de los 5 grupos; «indeterminada» en los demás casos.

**Holm:** se aplica a las predicciones direccionales con p de Wilcoxon (P2, P4, P6, P7 y P8), por unidad. Una predicción que cumple con su IC pero no con el p corregido se informa como «cumplida sin Holm».

**Otro cambio de código que exige la fecha de fin** (2026-12-01, porque solo hay datos hasta noviembre): los scripts de B leen los años del intervalo [INI, FIN). Se parchean para incluir también el año de FIN cuando FIN no es el 1 de enero.

**Enmienda 3 (3 dic 2026).** Se hizo antes de procesar ningún dato nuevo; ningún trabajo de la confirmación se ha ejecutado.

**Motivo.** archive.sensor.community dejó de aceptar conexiones primero desde elcano (2 dic, 19:48 UTC, tras unas 1,5 h con 32 conexiones) y después desde el portátil del investigador principal (3 dic, hacia las 13:50 UTC, tras unas 15 h con 8 conexiones). El resto de servicios de Sensor.Community y la red seguían funcionando, así que el bloqueo parece deliberado. No se intenta saltar desde otra red.

**Estado de la descarga** (234 de 325 grupos mes–región–tipo):
- **Unidad F (Fráncfort 2017–2025):** completa, salvo ficheros diarios que fallaron tras 3 intentos:
  - en 2021-03 sds011, 1400 de 6510 (21 %), en el periodo de entrenamiento;
  - en 2023-12 dht22, 3 de 2666;
  - en 2024-04 bme280, 8 de 1560;
  - en 2024-09 sds011, 1 de 4890;
  - en 2024-12 sds011, 12 de 4929.
- **Unidad T (2026):** solo enero de Berlín y de Fráncfort; faltan 91 grupos.

**Decisión del investigador principal.**
- **Unidad F:** se evalúa ahora con los datos descargados, sin volver a pedir los ficheros fallidos. Es su única evaluación (no hay segundo disparo): aunque el archivo vuelva a responder, F no se repite.
- **Unidad T:** queda aplazada hasta que se complete la descarga de 2026. Usará los mismos datos de 2017–2025 que F, también sin los ficheros fallidos.
- **Holm:** la corrección se aplica por unidad, como estaba previsto, así que separar F y T en el tiempo no la cambia.

**Cambios de ejecución** (no de método):
- **Auditoría:** se ejecuta solo para Fráncfort 2017–2025 (`audita_confF.py`, la misma copia de `audita_conf.py` con la tabla de regiones y años restringida). La auditoría de 2026 se hará con T.
- **Conjuntos:** solo se construye `ev_frankfurt`.
- **Evaluación:** se ejecutan solo los trabajos de F de `corre_conf_eval.sh` (`corre_conf_evalF.sh`).
- **Control de reproducción:** se mantiene igual.
- **Análisis:** `analiza_conf.py` acepta la variable `CONF_UNIDADES` para analizar solo las unidades indicadas, con «F,T» por defecto. Ningún cálculo cambia.
- **Meses de 2026:** el procesado convierte también los meses de 2026 ya descargados, pero F no los usa.

**Enmienda 4 (3 dic 2026).** Se hizo antes de evaluar nada. Su origen es la parada del control de datos de la unidad F, a las 16:09 UTC.

**Qué detectó el control.** Al reprocesar, los datos UBA de Stuttgart y Berlín hasta 2025 tenían filas nuevas: 11 y 24, una por estación, todas en la hora 2025-12-31 23:00 UTC. Todas las filas antiguas eran idénticas, y los datos DWD y las auditorías no cambiaron.

**Causa.** El procesado pasa el sello horario de la UBA (hora de Europa central) a UTC restando una hora. Por eso la primera hora del fichero de 2026 (00–01 CET del 1 de enero) cae en 2025. En la prueba 2 no se descargó 2026, así que esa hora faltaba. Los valores son reales: PM2.5 por encima de 100 µg/m³ en la noche de fin de año.

**Cambio.** El control de datos (`control_datos_conf.py`) admite en UBA solo esas filas: las de la hora 2025-12-31 23:00 UTC que faltaban en la copia antigua. Las cuenta aparte, y cualquier otra diferencia sigue parando la cadena.

**Efecto en F:** ninguno.
- Todos los datos de Fráncfort son nuevos.
- El control de reproducción usa el conjunto `ev_berlin` de la prueba 2, que no se reconstruye.

**Corrección técnica de la enmienda 3 (3 dic 2026, 18:05 UTC).** Se hizo antes de evaluar nada.

**Qué falló.** La cadena de datos de F se paró en su último paso, la descarga de ICON. El script elegía las celdas a partir de los sensores de Stuttgart y Berlín de 2025–2026, y con la enmienda 3 los de 2026 no están auditados.

**Corrección.** Se añade `descarga_icon_confF.py`, la misma copia restringida a Fráncfort. Tiene las mismas variables y la misma API, y cambia tres cosas:
- celdas con sensores en 2024–2025;
- tramos de 2024-01-19 a 2025-12-31;
- carpeta propia, `raw/icon_confF`.

El bloque C de F lee esa carpeta. La unidad T usará después `descarga_icon_conf.py` tal como estaba.

**Repetición.** Se repite la cadena de datos de F. Los pasos ya hechos son deterministas: el procesado salta lo ya convertido, y la auditoría, los pares y `ev_frankfurt` se reconstruyen igual.

**Nota de ejecución (3 dic 2026, 19:25 UTC).** Se hizo antes de evaluar nada y no cambia ningún método.

**Qué pasó.** Hacia las 18:16 UTC elcano perdió toda salida a internet: no llega a Open-Meteo, a PyPI ni a Google. Desde entonces la descarga de ICON de F falla en cada celda tras cinco reintentos.

**Solución.** El mismo bucle de `descarga_icon_confF.py`, sin cambios, se ejecuta desde el portátil con la lista de puntos (`puntos.csv`, 124 puntos) que el script generó en elcano. Los ficheros se suben a `raw/icon_confF`, igual que se hizo con Sensor.Community. El proceso de elcano salta los ficheros que ya existen.

**Comprobación.** Antes del bloque C se comprueba que están los 124 ficheros. La cadena de F no lo verifica por sí misma.

**Corrección técnica del bloque C (3 dic 2026, 20:51 UTC).** Se hizo sin haber leído ningún resultado de F. Tampoco existía ninguno de C.

**Qué falló.** Los siete trabajos de C de la unidad F (c24, c24mej y c1 congelado y anuales 2022–2025) fallaron en el primer segundo, a las 20:12 UTC, con «NameError: name 'disp' is not defined».

**Causa.** El generador de copias (`parchea_conf.py`) sustituía el principio de la línea `CJD = …; disp = pd.read_parquet(…)` de `fl_C.py`, `fl_C24.py` y `fl_C24_mej.py` por un texto que terminaba en «# CONFIRMACIÓN». Ese comentario anulaba el resto de la línea, es decir, la lectura de `dispositivos.parquet`. El control de reproducción no ejecuta el bloque C y por eso no lo detectó.

**Corrección.** El texto de sustitución ya no lleva el comentario.
- Las tres copias de `gen/` se regeneraron. Se comprobó en elcano que el generador corregido, aplicado a los originales, produce exactamente estas tres copias.
- Las demás copias generadas no cambian, salvo en los finales de línea; `descarga_conf.py` conserva el parche de plazo ya anotado.
- No cambia ningún método, ningún parámetro ni ninguna configuración congelada.

**Repetición.**
- Las salidas fallidas se apartaron en `resultados_conf/eval/C_fallido_disp`. Solo contienen el error.
- El bloque C se repite entero con `corre_conf_C_F.sh`, que es el bloque de `corre_conf_evalF.sh` copiado sin cambios.
- La cadena principal espera a su `TODO_FIN` antes de lanzar el aprendizaje federado de A en la GPU 0, como estaba previsto.
