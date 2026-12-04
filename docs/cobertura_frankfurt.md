# CelLIA · confirmación, unidad F · cobertura de Fráncfort (publicada antes de evaluar)

**Fecha:** 3 de diciembre de 2026, 19:52 UTC. La fase de datos terminó a las 19:50 UTC y el control de reproducción empezó entonces. No se ha calculado ni leído ningún resultado de evaluación de Fráncfort.

**Registro:** `docs/registro_confirmacion.md` §4.3 y §5, con las enmiendas 3 y 4, la corrección técnica de ICON y la nota de ejecución de las 19:25 UTC.

**Ficheros de origen:** las salidas de la cadena de datos, copiadas en `results/prueba2_confirmacion/datos_F/` (`procesa.out`, `control_datos.txt`, `pares.txt` y `conj_ev_frankfurt.txt`). En elcano están en `resultados_conf/datos/`.

## 1. Control de datos

El control de datos se superó con la enmienda 4 (`control_datos.txt`). Los datos de Stuttgart y Berlín hasta 2025 coinciden con la copia de la prueba 2. Las únicas filas nuevas son las de la hora frontera 2025-12-31 23:00 UTC en la UBA: 11 en Stuttgart y 24 en Berlín.

## 2. Auditoría anual de Sensor.Community

| Año | Sensores | Excluidos |
|---|---|---|
| 2017 | 105 | 7 |
| 2018 | 178 | 9 |
| 2019 | 264 | 27 |
| 2020 | 272 | 23 |
| 2021 | 237 | 21 |
| 2022 | 215 | 16 |
| 2023 | 186 | 18 |
| 2024 | 153 | 7 |
| 2025 | 138 | 10 |

Las exclusiones de todos los años se reparten así:
- 104 por tener menos de 14 días con datos;
- 33 por sospecha de sensor de interior;
- 1 por posición mediana fuera de la región.

La red de Fráncfort crece hasta 2020 y luego mengua. En 2025 quedan la mitad de los sensores de 2020.

## 3. Conjunto de trabajo `ev_frankfurt` (2019–2025)

**Tamaño:** 9 229 154 filas horarias y 396 nodos. Hay 16 estaciones UBA con PM2.5. La tabla de tipos de `pares.txt` clasifica 15: 10 de fondo urbanas, 1 de fondo suburbana y 4 de tráfico urbanas.

**Pares:** 110 pares sensor–estación a menos de 1,5 km. Quedan 86 sensores emparejados con su estación más cercana, 9 de ellos a menos de 300 m.

**Estaciones con sensores emparejados (< 1,5 km) por año**, contando solo los sensores y estaciones con PM2.5 ese año:

| Año | Estaciones | Sensores emparejados |
|---|---|---|
| 2019 | 7 | 47 |
| 2020 | 7 | 42 |
| 2021 | 8 | 35 |
| 2022 | 9 | 31 |
| 2023 | 9 | 22 |
| 2024 | 7 | 14 |
| 2025 | 7 | 15 |

En total, 12 estaciones tienen algún sensor emparejado en algún año.

**Regla de desviación (§5):** se cumple. Todos los años tienen al menos 4 estaciones con sensores emparejados (el mínimo es 7), así que ningún año se informa sin las predicciones del bloque A.

Los sensores emparejados bajan de 47 en 2019 a 14–15 en 2024–2025. Los pliegues de A siguen sujetos al mínimo registrado de 336 filas de evaluación. Las filas por pliegue se publicarán en `filas_por_pliegue.csv` cuando termine la evaluación.

## 4. Órganos por resolución H3

| Resolución | Órganos (celdas con sensores) |
|---|---|
| 7 | 201 |
| 8 | 293 |
| 9 | 343 |

## 5. Puntos ICON

Son 124 puntos (`raw/icon_confF/puntos.csv`):
- 114 celdas H3 de resolución 7 con sensores en 2024–2025;
- 10 estaciones DWD.

Los 124 ficheros están completos. Cada uno tiene 17 112 horas, del 2024-01-19 00:00 al 2025-12-31 23:00 UTC. Se descargaron desde el portátil porque elcano no tenía salida a internet (nota de ejecución), y sus sumas sha256 se comprobaron en elcano (`raw/icon_confF/sumas_portatil.txt`).

El log de elcano registra 8 fallos. Son celdas que el proceso de elcano intentó, sin red, antes de que llegaran los ficheros del portátil. No falta ninguna.
