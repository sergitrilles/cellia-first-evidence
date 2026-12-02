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
