# CelLIA · prueba inicial en notebooks

Primera prueba, hecha solo en notebooks de Jupyter, de si la organización del aprendizaje que propone CelLIA (células, tejido, órganos, sinapsis funcionales
y control inmunitario) aporta un beneficio medible frente al aprendizaje federado habitual. Caso de uso: piloto P1 (temperatura y calidad del aire) en Stuttgart
y alrededores, con Sensor.Community, DWD y UBA.

No es un prototipo ni un artículo: sirve para decidir, mecanismo a mecanismo, si merece la pena seguir con el plan de la memoria.

**Resultado (escala mínima, 10 semillas):** en esta tarea CelLIA no mejora a la mejor línea base en ningún indicador de error, y en varios es peor. La persistencia del último valor iguala a todos los métodos aprendidos. Veredicto por indicador y por mecanismo en [docs/informe_final.md](docs/informe_final.md); lista de entregables en [docs/entregables.md](docs/entregables.md).

**Versión 2 exploratoria** (`notebooks_v2/`, escala `minimo_v2`, semillas nuevas). Corrige un defecto del ajuste de la v1 y mejora los mecanismos. La desventaja de CelLIA baja casi a cero (precisión −0,7 %), pero sigue sin haber beneficio en ningún indicador de error. Detalle en §9 del informe final y en [docs/comparacion_v1_v2.md](docs/comparacion_v1_v2.md). El resultado confirmatorio sigue siendo el de la v1.

## Dónde está cada cosa

| Carpeta | Contenido |
|---|---|
| `notebooks_v2/` | Versión 2 exploratoria: los mismos notebooks con las mejoras (enmienda 2) y `12_comparacion_v1_v2.ipynb`; por defecto usan la escala `minimo_v2` |
| `notebooks/` | `_utilidades.ipynb` (funciones compartidas, cargadas con `%run`) y los doce notebooks `00`–`11`, ejecutados y con sus salidas |
| `config/` | `config.yaml` (configuración única), `protocolo_congelado.json` (hash y fecha del protocolo), `enmiendas.yaml`, `plantilla_organismo_<escala>.yaml` |
| `data/raw/` | Originales descargados (solo lectura): zips de Sensor.Community por tipo y mes, ficheros DWD, respuestas UBA, rásteres de entorno |
| `data/processed/<escala>/` | Tablas horarias, dispositivos, células, particiones y tensores |
| `results/<escala>/` | Tablas de resultados (CSV y Parquet), puntos de control, ajuste de hiperparámetros, calendarios de perturbación |
| `figures/<escala>/` | Figuras principales (`fig1`–`fig5`) y anexos, en PDF, SVG y PNG |
| `docs/` | Informe de datos, informe de veredicto, lista de lo no evaluado e informe final |

## Cómo ejecutarlo

```powershell
python -m pip install -r requirements.txt
```

Los notebooks se ejecutan en orden, de principio a fin, sin intervención:

```powershell
cd notebooks; foreach ($n in "00_protocolo","01_datos","02_tarea_y_lineas_base","03_celulas","04_solo_inferencia","05_tejido","06_organos_coifl","07_sinapsis_funcionales","08_control_inmunitario","09_organismo","10_ablaciones","11_veredicto") { python -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 "$n.ipynb" }
```

La escala se elige en `config/config.yaml` (`escala_activa`) o con la variable de entorno `CELLIA_ESCALA`:

- `dev`: 4 meses, 160 dispositivos, 2 semillas. Completa la cadena en minutos; sirve para comprobar que todo funciona.
- `minimo`: 12 meses (2018-10 a 2019-09), todos los dispositivos, 10 semillas y 10 calendarios. Es la que sostiene el veredicto.

La primera ejecución descarga unos 3 GB de Sensor.Community (≈1 h). La cadena de la escala mínima tarda unas 15 h en este portátil; en elcano (CPU, 4 trabajadores) tardó 5 h: variables `CELLIA_TRABAJOS` y `CELLIA_HILOS`. Los resultados actuales salen de elcano para `00` y `02`–`11`, y del portátil para `01`, que tiene los datos brutos. Las ejecuciones de los experimentos se guardan en una caché de cómputo fuera del proyecto
(`%TEMP%\cellia_cache`, o la ruta de `CELLIA_CACHE`); si se borra, todo se recalcula. Los notebooks no dependen de esa caché entre sí: se pasan los resultados
por las tablas de `results/`.

## Reglas de la prueba

- El protocolo (hipótesis, indicadores, umbrales, particiones, semillas, exclusiones) se congela en `00_protocolo.ipynb` antes de tocar los datos; los cambios posteriores están en `config/enmiendas.yaml` con su motivo.
- Todas las líneas base comparten código, modelo compacto, particiones, presupuesto de ajuste y bytes por dispositivo y día.
- Con todos los mecanismos apagados el motor reproduce el aprendizaje federado jerárquico sobre comunidades estáticas (prueba numérica en `02`).
- Un punto de control no superado apaga ese mecanismo en el resto de la cadena y queda anotado en `results/experimentos_descartados.csv`.
- Fuera de alcance (no evaluado en notebooks): energía, latencia, memoria real en microcontrolador, conversión a runtimes embebidos, red real, firma y cifrado, privacidad diferencial e inferencia de pertenencia. Ver `docs/no_evaluado.md`.

## Datos y licencias

Sensor.Community (DbCL v1.0), DWD Climate Data Center (GeoNutzV / CC BY 4.0), Umweltbundesamt (dl-de/by-2-0), Copernicus DEM GLO-30 y ESA WorldCover (CC BY 4.0).
Detalle y condiciones en `results/<escala>/licencias.csv` y en el informe de datos. Conviene confirmar el texto vigente de cada licencia antes de redistribuir datos derivados.

## Prueba 2 (noviembre de 2026): calibración de PM2,5, celdas vacías, fallos y predicción

Una segunda prueba, con 4 bloques (A calibración, R celdas vacías, B detección de fallos, C predicción con ICON), dos regiones (Stuttgart, con Berlín como validación externa), datos de 2017 a 2025 y 5 resoluciones H3. El protocolo se congeló antes de evaluar.
- Informe final: [`docs/informe_final_prueba2.md`](docs/informe_final_prueba2.md).
- Resultados de la evaluación: [`docs/resultados_evaluacion_prueba2.md`](docs/resultados_evaluacion_prueba2.md).
- Protocolo: [`docs/protocolo_prueba2.md`](docs/protocolo_prueba2.md), con [`config/protocolo_p2_hash.json`](config/protocolo_p2_hash.json) y [`config/enmiendas_p2.yaml`](config/enmiendas_p2.yaml).
- Diseño y selección: [`docs/plan_prueba2.md`](docs/plan_prueba2.md) y [`docs/procedimiento_prueba2.md`](docs/procedimiento_prueba2.md).
- Scripts: `results/prueba2_desarrollo/`. Resultados: `results/prueba2_seleccion/` y `results/prueba2_evaluacion/`.

**En una línea:**
- **Funcionan** la LKC latente (mejor que el kriging en celdas vacías), la corrección local por célula y, débilmente, la organización federada (nunca peor que el FL estándar).
- **No funcionan** el órgano como contexto ni el sistema inmunitario: este no se generaliza a otra ciudad.

## Confirmación registrada (diciembre de 2026): Fráncfort

Once predicciones derivadas de la prueba 2 se registraron antes de descargar ningún dato nuevo (`docs/registro_confirmacion.md`, huellas en `docs/registro_confirmacion.sha256`) y se evaluaron una sola vez en una tercera región, Fráncfort (2022–2025), con las configuraciones congeladas y sin ajustar nada. La parte del año 2026 queda aplazada hasta que se puedan descargar esos datos.

- Cobertura, publicada antes de evaluar: `docs/cobertura_frankfurt.md`.
- Resultados: `docs/resultados_confirmacion.md` y §8 de `docs/informe_final_prueba2.md`.
- Código, salidas de la evaluación y análisis: `results/prueba2_confirmacion/`.

De los 26 contrastes, 12 se cumplen, 4 se cumplen sin la corrección de Holm, 6 quedan indeterminados y 4 no se cumplen.
