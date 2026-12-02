# Propuesta de confirmación limpia (región o periodo nuevos) · 2 dic 2026

**Motivo.** Berlín ya no es ciego para las mejoras de E4 ni para las conclusiones de E1–E3. Para confirmarlas hace falta un dato que nadie haya visto, evaluado una sola vez con las configuraciones ya congeladas en Stuttgart.

## Censo de candidatas

Recorte de 61 × 61 km centrado en cada ciudad, igual que Stuttgart y Berlín.
- **Sensores:** censo de Sensor.Community (`data/raw/sensor_community/censo`).
- **Estaciones UBA:** metadatos de la API v4.
- **Estaciones DWD:** lista de estaciones de 10 min.

**Control del método.** Reproduce los valores documentados de las dos regiones conocidas:
- Berlín: 287 SDS011 en 2019 y 261 en 2025.
- Estaciones UBA con PM2,5: 10 en Stuttgart y 24 en Berlín.

**Censo por región**

Definición de las columnas:
- **SDS011:** sensores activos, media mensual de 2019 a 2025.
- **UBA con PM2,5 en 2019–2025:** estaciones con PM2,5 horario durante todo el periodo.
- **SDS a < 1,5 km de UBA:** sensores SDS011 a menos de 1,5 km de esas estaciones, en junio de 2020 y en junio de 2024.
- **DWD de 10 min:** estaciones activas todo el periodo frente a total de estaciones en el recorte.

| Región | SDS011 (2019 / 2025) | UBA con PM2,5 en 2019–2025 (fondo / tráfico) | UBA con algún SDS a < 1,5 km (2020 / 2024) | SDS a < 1,5 km de UBA (2020 / 2024) | DWD de 10 min (todo el periodo / total) |
|---|---|---|---|---|---|
| Stuttgart (selección) | 663 / 375 | 8 (5 / 3) | 8 / 8 | 97 / 44 | 7 / 8 |
| Berlín (ya vista) | 287 / 261 | 16 (10 / 6) | 12 / 10 | 81 / 67 | 6 / 9 |
| **Fráncfort / Rin-Meno** | 180 / 146 | **8 (5 / 3)** | **6 / 6** | **43 / 17** | **10 / 10** |
| **Hamburgo** | 272 / 187 | 5 (2 / 2, más 1 industrial) | 4 / 4 | 47 / 27 | 5 / 5 |
| Múnich | 226 / 175 | 5 (3 / 2) | 4 / 2 | 39 / 19 | 9 / 9 |
| Colonia | 297 / 234 | 2 | 2 / 2 | 16 / 17 | 4 / 7 |
| Ruhr (Essen) | 359 / 238 | 8 | 3 / 1 | 4 / 3 | 7 / 8 |
| Düsseldorf | 379 / 263 | 7 | 3 / 1 | 10 / 3 | 4 / 7 |

**Lectura del censo**
- **El bloque A es el que manda.** Sin sensores cerca de estaciones UBA no hay calibración evaluable. Por eso el Ruhr, Düsseldorf y Colonia quedan descartados para A, aunque son las zonas más densas de la red.
- **Fráncfort** es la única candidata que iguala a Stuttgart en estaciones de referencia (8, con la misma mezcla de fondo y tráfico) y además tiene la mejor cobertura DWD. Su punto débil es la menor densidad de sensores: unos 150–200 SDS011, la mitad que Berlín.
- **Hamburgo** tiene más sensores y un clima distinto (marítimo y del norte), lo que pone más a prueba la transferencia, pero solo tiene 4–5 estaciones de referencia útiles y 5 estaciones DWD.
- **Múnich** se queda corto en A: en 2024 solo hay 2 estaciones con sensores cerca.

## Opciones

1. **Fráncfort con los cuatro bloques** (recomendada). Es la única región nueva donde A tiene una potencia comparable a la de Stuttgart. Volumen estimado de descarga: unos 4 GB, la mitad que Berlín, proporcional al número de sensores.
2. **Fráncfort con A, B, C y R, más Hamburgo con B, C y R.** Hamburgo añade el contraste climático en los bloques que no dependen de UBA. Volumen estimado: unos 10 GB.
3. **Periodo nuevo: 2026 (enero–noviembre) en Stuttgart y Berlín.** Es el más barato y ningún dato de 2026 se ha mirado. Da una confirmación temporal, no espacial, y en C añade un segundo año con ICON. Se puede combinar con la opción 1.

## Reglas para que sea limpia (registrar antes de descargar)

- Se usan las configuraciones congeladas que ya existen, sin tocarlas:
  - `protocolo_p2_congelado.json`;
  - `arboles_congelados.json`;
  - `mejoras_congeladas.json`.
- Un solo disparo, con las mismas métricas, semillas, regímenes y comparaciones que la evaluación de Berlín. Las hipótesis se fijan antes de ver ningún dato de la región o del periodo nuevos.
- Los órganos territoriales y los rásteres de entorno de la región nueva se construyen con el mismo procedimiento, sin elegir nada a la vista de sus resultados.
- Las tablas de cobertura se publican antes de evaluar.

## Riesgo técnico

La API v3 de UBA, que usan los scripts de la prueba 2, se retira el 1 de febrero de 2027 y ya devuelve un 20 % de respuestas 410. Hay que migrar la descarga de UBA a la v4 antes de usarla.
