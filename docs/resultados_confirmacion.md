# CelLIA · prueba 2 · confirmación · resultados de la unidad F (Fráncfort)

**Fecha:** 4 de diciembre de 2026.

**Registro:** `docs/registro_confirmacion.md`, con las enmiendas 1–4 y las anotaciones técnicas del 3 de diciembre:
- la corrección del script de ICON de F;
- la nota de ejecución sobre ICON descargado desde el portátil;
- la corrección técnica del bloque C (`disp`).

Las huellas están en `docs/registro_confirmacion.sha256`.

**Alcance:** solo la unidad F. La unidad T (2026) sigue aplazada (enmienda 3) y se analizará por separado, con su propia corrección de Holm.

**Ficheros**
- Evaluación: `results/prueba2_confirmacion/eval/`, con sus huellas en `eval_F.sha256`, fijadas antes del análisis.
- Análisis: `analisis_F.txt`, `predicciones_F.csv` y `descriptivo_F.csv`.
- Cobertura: `docs/cobertura_frankfurt.md`, publicada antes de evaluar.

## 1. Ejecución

**Controles previos**
- **Control de datos:** superado con la enmienda 4.
- **Cobertura de Fráncfort:** publicada a las 19:52 UTC del 3 de diciembre. La regla de desviación se cumple: hay de 7 a 9 estaciones con sensores emparejados cada año.
- **Control de reproducción:** superado a las 20:12 UTC. A, B y R de Berlín dan las mismas cifras que la evaluación registrada, con diferencias máximas de 4·10⁻¹⁶ en MAE y de 0 en recall.

**Evaluación:** de 20:12 a 23:17 UTC.
- El bloque C falló en su primer segundo por un error del generador de copias. Se corrigió, se anotó y se repitió entero antes de leer ningún resultado.
- Ningún otro trabajo falló.

**Pliegues de A:** todos superan el mínimo de 336 filas de evaluación. El menor tiene 1710 filas: DERP009, en 2025.
- Congelado (2019–2021 → 2022–2025): 10 estaciones.
- Anual 2022–2025: de 7 a 9 estaciones por año.

**Datos que faltan:** son los ficheros de Sensor.Community que fallaron y no se volvieron a pedir (enmienda 3). El principal es el 21 % de marzo de 2021 de los SDS011, dentro del periodo de entrenamiento.

## 2. Predicciones

**Convención:** la diferencia es la primera estrategia menos la segunda. Una diferencia negativa va en la dirección prevista; en P4 el signo está invertido en el código para seguir esa convención. Los intervalos son IC 95 % por bootstrap. Holm se aplica sobre los p de Wilcoxon de P2, P4, P6, P7 y P8 dentro de F, con 14 contrastes.

| Id | Régimen | Comparación | n | Diferencia | IC 95 % | p (Holm) | Valoración |
|---|---|---|---|---|---|---|---|
| P1 | congelado | CelLIA lineal − FedProx lineal (margen +0,05) | 10 est. | +0,018 | [−0,107; +0,183] | – | No cumplida |
| P1 | anual | ídem | 10 est. | −0,048 | [−0,103; +0,009] | – | **Cumplida** |
| P2 | congelado | CelLIA lineal − sin sinapsis | 10 est. | −0,181 | [−0,337; −0,038] | 0,049 (0,440) | Cumplida sin Holm |
| P2 | congelado | CelLIA MLP − sin sinapsis | 10 est. | −0,183 | [−0,259; −0,112] | 0,002 (0,023) | **Cumplida** |
| P2 | anual | CelLIA lineal − sin sinapsis | 10 est. | −0,232 | [−0,410; −0,064] | 0,027 (0,273) | Cumplida sin Holm |
| P2 | anual | CelLIA MLP − sin sinapsis | 10 est. | −0,152 | [−0,250; −0,035] | 0,049 (0,440) | Cumplida sin Holm |
| P3 | congelado | Árbol global − FedProx lineal (margen +0,05) | 10 est. | −0,245 | [−0,544; −0,029] | – | **Cumplida** |
| P3 | anual | ídem | 10 est. | −0,185 | [−0,316; −0,060] | – | **Cumplida** |
| P4 | congelado | CelLIA con árboles peor que árbol global | 10 est. | +0,050 | [−0,013; +0,127] | 0,275 (1) | Indeterminada |
| P4 | anual | ídem | 10 est. | +0,023 | [−0,037; +0,088] | 0,695 (1) | Indeterminada |
| P5 | congelado | Árbol global con corrección − árbol global (margen +0,03) | 10 est. | +0,006 | [−0,031; +0,048] | – | No cumplida |
| P5 | anual | ídem | 10 est. | −0,005 | [−0,013; +0,001] | – | **Cumplida** |
| P6 | congelado | CelLIA por órgano (17) − CUSUM (03), fallos detectados | 1010 ev. (196 sens.) | −0,039 | [−0,065; −0,013] | 0,004 (0,040) | **Cumplida** |
| P6 | anual | ídem | 1033 ev. (461 cong.) | −0,017 | [−0,039; +0,004] | 0,091 (0,634) | Indeterminada |
| P7 | congelado | CUSUM del residuo (19) − CUSUM (03), cambios reales marcados | 1345 ev. (171 sens.) | −0,118 | [−0,156; −0,086] | < 10⁻⁴ (< 10⁻⁴) | **Cumplida** |
| P7 | anual | ídem | 1390 ev. (486 cong.) | −0,116 | [−0,144; −0,089] | < 10⁻⁴ (< 10⁻⁴) | **Cumplida** |
| P8 | congelado, res. 8 | LKC (E5) − kriging (E2) | 50 sens. | −0,023 | [−0,053; +0,002] | 0,579 (1) | Indeterminada |
| P8 | congelado, res. 9 | ídem | 55 sens. | −0,040 | [−0,090; +0,000] | 0,508 (1) | Indeterminada |
| P8 | anual, res. 8 | ídem | 50 sens. | −0,041 | [−0,080; −0,007] | 0,215 (1) | Cumplida sin Holm |
| P8 | anual, res. 9 | ídem | 55 sens. | −0,027 | [−0,063; +0,005] | 0,657 (1) | Indeterminada |
| P9 | congelado, res. 8 | E7_E6 − IDW (margen +0,005) | 50 sens. | −0,002 | [−0,006; +0,003] | – | **Cumplida** |
| P9 | congelado, res. 9 | E7_E6 − IDW | 55 sens. | +0,001 | [−0,004; +0,005] | – | No cumplida |
| P9 | anual, res. 8 | E7_E6 − LKC sin órgano | 50 sens. | −0,004 | [−0,018; +0,011] | – | No cumplida |
| P9 | anual, res. 9 | E7_E6 − IDW | 55 sens. | −0,001 | [−0,005; +0,002] | – | **Cumplida** |
| P10 | 2024 → 2025 | Ditto lineal − CelLIA lineal | 5 grupos | −0,076 | [−0,118; −0,054] | – | **Cumplida** (5 de 5) |
| P11 | 2024 → 2025 | CelLIA con cabeza personal − CelLIA | 5 grupos | −0,053 | [−0,100; −0,023] | – | **Cumplida** (5 de 5) |

**Notas a la tabla**
- En P9, el texto del registro usa como referencia el mejor de IDW y LKC en cada caso (enmienda 2). Las comparaciones de P9 están en la escala log(1 + PM2.5).
- En P6 y P7 anuales, los conglomerados son sensor-año.
- En P10, «CelLIA» es el lineal y la mejor personalizada es Ditto lineal, ambos elegidos por MAE medio (enmienda 2).

**Recuento (26 contrastes):** 12 cumplidas, 4 cumplidas sin Holm, 6 indeterminadas y 4 no cumplidas.

## 3. Lectura por predicción

**P2, las sinapsis.** Es la conclusión central de CelLIA. Se confirma en dirección en los cuatro contrastes, con los dos modelos y los dos regímenes: quitar el intercambio entre órganos empeora el modelo federado entre 0,15 y 0,23 µg/m³, y los cuatro intervalos excluyen el cero. Con la corrección de Holm solo sobrevive el MLP en el régimen congelado (p corregido 0,023). Los otros tres quedan como «cumplida sin Holm», porque con 10 estaciones el p mínimo de Wilcoxon está cerca de 0,002 y catorce contrastes son exigentes. Es la misma dirección que en Stuttgart, Berlín y el escenario exploratorio de Rouen.

**P3, P7, P10 y P11.** Se cumplen en todos sus contrastes:
- **P3:** el árbol federado global no solo no es peor que FedProx lineal, sino que es mejor, en 0,19–0,25 µg/m³.
- **P7:** el CUSUM sobre el residuo marca muchos menos cambios reales como fallo que el CUSUM directo, en 12 puntos porcentuales y con p < 10⁻⁴ en los dos regímenes.
- **P10 y P11:** las estrategias personalizadas y la cabeza personal de CelLIA mejoran a CelLIA en los cinco grupos del bloque C con ICON.

**P1, P5 y P6.** Se cumplen en un régimen y no en el otro: P1 y P5 en el anual, y P6 en el congelado.
- **P1:** CelLIA lineal queda prácticamente empatado con FedProx lineal (+0,02 en congelado y −0,05 en anual). En el régimen congelado, el intervalo es demasiado ancho para garantizar el margen de +0,05.
- **P5:** la corrección por órgano no cambia el árbol global en ningún régimen (+0,006 y −0,005), pero en el congelado el intervalo supera el margen estrecho de +0,03.
- **P6:** como se había previsto, CUSUM detecta más fallos por evento que CelLIA por órgano en el congelado (3,9 puntos). En el anual la diferencia (1,7 puntos) no alcanza significación.

**P4.** Queda indeterminada en los dos regímenes, y la estimación va en contra de lo previsto. CelLIA con árboles no es peor que el árbol global; en el descriptivo es la mejor estrategia del régimen congelado (1,657 µg/m³) y la segunda del anual. La previsión salía de que la configuración por órgano congelada en Stuttgart no se trasladaba a Berlín. En Fráncfort esa configuración funciona al menos tan bien como el árbol global.

**P8 y P9 (bloque R).**
- **P8:** la LKC mejora al kriging en las llegadas reales en los cuatro contrastes, entre −0,02 y −0,04 en log. Solo el anual en resolución 8 excluye el cero, y no sobrevive a Holm.
- **P9:** la combinación E7 queda pegada al mejor de sus componentes, con diferencias de ±0,004 en log. Cumple el margen de +0,005 en la mitad de los casos. En el congelado de resolución 9 lo roza (+0,0054), y en el anual de resolución 8 el intervalo es ancho (+0,011).

Con 50–55 llegadas reales por resolución, R tiene poca potencia en Fráncfort.

## 4. Descriptivo del bloque A

Las cifras son el MAE medio por estación, en µg/m³:

| Estrategia | Congelado | Anual |
|---|---|---|
| Árbol CelLIA | **1,657** | 1,797 |
| Árbol jerárquico | 1,662 | **1,787** |
| Árbol global | 1,706 | 1,820 |
| Árbol global con corrección | 1,712 | 1,815 |
| Central lineal | 1,757 | 1,891 |
| CelLIA MLP | 1,779 | 1,943 |

Los árboles federados son la familia más precisa en Fráncfort, y las dos variantes con estructura de órganos (CelLIA y jerárquico) encabezan los dos regímenes. Entre los modelos no arbóreos, CelLIA MLP es el primero de los federados en el régimen congelado. Las demás comparaciones descriptivas de A, B, R y C están en `descriptivo_F.csv`.

## 5. Balance de la unidad F

En una tercera región, con datos que no se usaron para diseñar nada, se confirman en dirección las conclusiones principales de la prueba 2:
- el intercambio sináptico mejora CelLIA federado;
- los árboles federados no pierden frente a los modelos lineales;
- el CUSUM sobre el residuo reduce las falsas alarmas;
- la personalización mejora la predicción a 24 h.

La prueba es exigente. Con la corrección de Holm, la evidencia de las sinapsis queda firme solo con el MLP congelado. Las predicciones de no inferioridad con márgenes estrechos (P1, P5 y P9) dependen del régimen. Y la única predicción formulada en contra de CelLIA, P4, no se confirma: en Fráncfort la configuración de árboles por órgano funciona.

El bloque R sigue siendo el menos concluyente por su escaso número de llegadas.

La unidad T (2026) completará la confirmación cuando se pueda descargar 2026 de Sensor.Community.

## 6. Corrección de redacción (4 de diciembre de 2026)

En la primera redacción de §3, el texto sobre P6 contradecía la tabla de §2: decía que CelLIA por órgano detectaba más fallos que CUSUM y que la predicción se cumplía en el régimen anual y no en el congelado. Lo correcto es lo que dan la tabla y `analisis_F.txt`: CUSUM detecta más fallos, y P6 se cumple en el congelado y queda indeterminada en el anual. Se ha corregido el texto de §3. No cambia ninguna cifra, ninguna valoración ni el recuento.
