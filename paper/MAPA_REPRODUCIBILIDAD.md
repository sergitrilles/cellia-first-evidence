# Mapa de reproducibilidad del vision paper

Qué figura o tabla del artículo sale de qué script y de qué ficheros de resultados. Las rutas son relativas a la raíz del proyecto.

| Elemento | Script | Ficheros de resultados | Salida |
|---|---|---|---|
| Fig. 3 (evidencia por mecanismo y ciudad) | `paper/figuras/fig3_evidencia.py` | `results/prueba2_evaluacion/A_fl/analisis_eval_flA.csv`, `results/prueba2_evaluacion/A/analisis_eval_A_min336.csv`, `results/prueba2_evaluacion/R/analisis_eval_R.csv`, `results/prueba2_exploratorio/sinapsis/analisis_sinapsis.csv`, `results/prueba2_exploratorio/B/analisis_B_porevento.csv` | `paper/figuras/fig3_evidencia.pdf` y `.png`; los 36 valores dibujados, en `paper/figuras/fig3_evidencia_datos.csv` |
| **Fig. 2 del artículo** (primera evidencia) | el mismo script, sin argumentos | las mismas tablas, salvo la de detección de fallos | `paper/figuras/fig_evidencia_articulo.pdf` y `.png`; valores en `fig_evidencia_articulo_datos.csv` |
| Fig. 1 (organización) | `paper/figuras/fig1_organizacion.py` | ninguno: es un esquema, no usa datos. Segunda versión (2 de diciembre de 2026), con el lenguaje visual de las figuras 2 a 5 de la memoria del proyecto; la primera está en `paper/figuras/anteriores/` | `paper/figuras/fig1_organizacion.pdf` y `.png` |
| Tabla 1 (niveles) | texto, sin datos | memoria del proyecto, sección de la propuesta tecnológica | — |

## Dos versiones de la figura de evidencia

- **Completa** (`python paper/figuras/fig3_evidencia.py --completa`): los 36 contrastes, incluidos el órgano como contexto y la detección de fallos. No va en el artículo; es el registro completo.
- **Del artículo** (sin argumentos): solo los tres mecanismos que el artículo presenta (intercambio entre órganos, células latentes y contexto local). Dentro de cada uno se conservan todos los comparadores y las dos ciudades, también donde el resultado es desfavorable o nulo (FedProx con MLP en Stuttgart, IDW en Stuttgart, contexto local en Berlín).
- Decisión del 2 de diciembre de 2026: el artículo se centra en lo que mejora. El apartado «Scope» del texto dice en una frase qué mecanismos no mostraron beneficio y remite al repositorio para los resultados completos.

## Notas sobre la figura completa

- Todo es del régimen congelado: entrenamiento con 2019–2021 y evaluación en 2022–2025.
- Los paneles (a) sin la ablación, (b) y (c) son contrastes del protocolo registrado. La ablación de las sinapsis y el panel (d) son análisis exploratorios posteriores al registro y van con marcador hueco.
- En el panel (d) la tabla de origen da la diferencia de fallos detectados; el script le cambia el signo para que, como en los demás paneles, un valor negativo favorezca a CelLIA.
- Los intervalos son los del 95 % por bootstrap que ya estaban en las tablas; el script no recalcula nada.

## Cifras del texto pendientes de auditar

Las cifras del texto se tomaron de `docs/informe_final_prueba2.md` y `docs/resultados_evaluacion_prueba2.md`, no directamente de los CSV. Falta una pasada que compruebe cada una contra su fichero.
