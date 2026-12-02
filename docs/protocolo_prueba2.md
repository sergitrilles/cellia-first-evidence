# Prueba 2 · Protocolo de evaluación CONGELADO

**Estado:** congelado el 29 de noviembre de 2026, con la aprobación del investigador principal. No se había calculado ningún error en el periodo de evaluación. Cualquier cambio posterior es una enmienda fechada y con su motivo (`config/enmiendas_p2.yaml`).

- **Configuraciones:** están en `config/protocolo_p2_congelado.json`. Su sha256 es `7cc327ce6ffbb580ce88307194d6a18214a0ff0c22e34ba63cf1b0d7914b3b48`.
- **Congelación:** hecha el 29 nov 2026. El hash y la fecha están en `config/protocolo_p2_hash.json`.
- **Selección de las configuraciones:** todas salen de la búsqueda en el periodo de selección (`plan_prueba2.md` §16–§22), con la regla anidada: la configuración que más veces gana cuando se deja fuera cada pliegue o grupo.

## 1. Periodos y regiones (aprobados en §16)

| Bloque | Selección (ya hecha) | Evaluación (un solo disparo) |
|---|---|---|
| A, R, B | Stuttgart: entrenamiento 2019–2020, validación 2021 | Stuttgart 2022–2025 y Berlín 2022–2025, entrenando con 2019–2021 |
| C a +1 h | Stuttgart: entrenamiento 2019–2020, validación 2021 | Stuttgart y Berlín 2022–2025 |
| C a +24 h con ICON | Stuttgart: 2024-01-19 – 2024-08 → 2024-09 – 2024-12 | Stuttgart y Berlín 2025 |
| Prueba hacia atrás (§15) | — | Stuttgart 2017–2018 a escala diaria (4 estaciones EEA) y Berlín 2017–2018 a escala horaria |

**Regímenes de evaluación**
1. **Congelado:** se entrena una vez con todo el periodo de selección.
2. **Reentrenamiento anual con ventana creciente**, con la misma configuración, sin volver a buscar.

**Berlín** es validación externa. No se ajusta nada en Berlín: se aplican las configuraciones de Stuttgart. Antes de la evaluación hay que construir sus conjuntos con las mismas reglas: auditoría, pares a menos de 1,5 km y órganos con la misma regla.

## 2. Hipótesis, línea base más exigente y predicción registrada

| Id | Hipótesis | Línea base más exigente | Predicción, según la selección | Efecto mínimo detectable |
|---|---|---|---|---|
| **H-A1** | El contexto del órgano mejora frente al contexto regional | Sensor + vecinos + región (S6 de §18) | **Nula**: S5 − S6 = +0,001 µg/m³ en la selección | 0,048 µg/m³ (S5 frente a S6, 7 pliegues) |
| **H-A2** | El contexto (órgano o local) mejora frente a no tener contexto | Sensor + IDW (S1) | Positiva: S8 − S1 = −0,135 µg/m³ | 0,129 µg/m³ (S8 frente a S1); 0,090 µg/m³ (S3 frente a S1) |
| **H-A3** | CelLIA federado mejora a la mejor federada estándar | FedProx o FedAvg (lineal) y jerárquico (MLP) | Nula: diferencia de 0 ± 0,15 | 0,08–0,19 µg/m³ (solo 7 estaciones en Stuttgart; Berlín añade 21) |
| **H-A0** | La mejor estrategia supera a la red oficial interpolada (IDW) por más del 10 % | IDW de las estaciones | **No** (−8 % en la selección) | — |
| **H-R1** | La LKC latente acierta mejor la celda de un sensor que llega a una zona vacía | Kriging e IDW con 64–128 vecinas | Mejor que el kriging en resoluciones 8 y 9 (−0,008 a −0,011 en log); igual que el IDW | Bootstrap por sensor llegado |
| **H-R2** | La LKC latente estima las celdas vacías al menos tan bien como el kriging | Kriging | Sí, en sentido débil | — |
| **H-R3** | El órgano aporta a la LKC latente | E6 (sin órgano) | Nula o mínima (−0,003 en resolución 9) | — |
| **H-B1** | CelLIA por órgano detecta más fallos que el z robusto sobre la propia historia, con un 5 % de aislamiento falso | z MAD propio y votación 2 de 3 | Igual o algo mejor (+0,02) | Bootstrap por evento |
| **H-B2** | CelLIA distingue un fallo de un cambio real | Moran local y diferencia con los vecinos | **No**: confunde el 31 % de los cambios reales | — |
| **H-C1** | CelLIA federado mejora a FedAvg a +1 h | FedAvg y FedRep | Nula o negativa (+0,002 a +0,010 °C) | Bootstrap por cliente |
| **H-C2** | CelLIA completo (con LKC) ≈ la mejor federada personalizada a +24 h con ICON | Ditto (lineal) y FedRep (MLP) | ±0,04 °C | Bootstrap por cliente |
| **H-C3** | El órgano y las sinapsis aportan sobre «FedAvg + la misma corrección LKC» a +24 h | FedAvg + LKC | Positiva y pequeña: −0,008 a −0,017 °C | Bootstrap por cliente |

Contrastes:
- Wilcoxon emparejado por unidad (estación, sensor o cliente), con corrección de Holm dentro de cada bloque.
- Intervalo de confianza del 95 % por bootstrap de unidades.
- El MDE se calcula con la varianza entre pliegues de la selección, con un 80 % de potencia y α = 0,05.

## 3. Configuraciones congeladas (resumen; el detalle está en el JSON)

- **A centralizado:** la ganadora anidada de cada una de las 7 familias, sobre todo HGB con sensor + órgano + IDW. Además, la ablación S0–S9 de §18 con sus modelos fijos.
- **A federado:** 6 estrategias × 2 modelos, de las tres rondas de §19.
- **Órganos:** k-medias sobre la «firma», k = 16, a nivel de nodo (§14.4 y §18). BIRCH y las celdas H3 de resolución 5 se informan como alternativas.
- **R:** el ganador de cada estimador en cada resolución H3 6–9 (§20.1).
- **B:** el ganador de cada una de las 18 familias de detección. La respuesta por defecto es la mediana geométrica (§21.2).
- **C:** 40 configuraciones, que salen de 10 estrategias × 2 modelos × 2 conjuntos de entradas, en cada horizonte (§22).

## 4. Tabla de lecturas (qué se concluirá según lo que salga)

| Resultado de la evaluación | Lectura |
|---|---|
| H-A1 nula, H-A2 positiva y H-R2 sí | Lo que aporta de CelLIA es su estructura **local** (LKC y tejido). El órgano no añade información |
| H-A3 y H-C1 nulas | Organizar el aprendizaje federado en órganos **no mejora** al FL estándar. Confirma la prueba 1 |
| H-C2 cumplida y H-C3 positiva | En tareas con un sesgo local que corregir, **CelLIA completo es competitivo** con las federadas personalizadas, y el órgano aporta algo cuando se combina con la LKC |
| H-B1 sí y H-B2 no | El sistema inmunitario detecta como los mejores detectores no supervisados, pero sin distinguir los cambios reales |
| Cualquier resultado que contradiga la selección | Se informa tal cual, sin reinterpretarlo |

## 5. Limitaciones que se informarán

- Stuttgart no tiene PM2,5 horario antes de 2019.
- ICON a un día vista solo existe desde enero de 2024, y su selección se solapa con años de evaluación de otros bloques.
- Varias ganadoras están en el borde de lr y del número de rondas, igual para todas las estrategias.
- El bloque A tiene solo 7 estaciones en Stuttgart, con poca potencia; Berlín la aumenta.
- Los huecos de datos no se tratan como fallo detectable.
- En la tarea C, los fallos realistas no contaminan el aprendizaje federado.
- Faltan los árboles federados.
