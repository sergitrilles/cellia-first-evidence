# Informe de datos · escala `minimo_v2`

Recorte 2018-10-01 → 2019-09-30; región Stuttgart y alrededores (48.5–49.05 N, 8.8–9.7 E). Periodo estable hasta 2019-03-31.

## Comprobaciones en la fuente

| comprobacion                         | resultado                                                                                                                                                                                                                                                                                       |
|:-------------------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Intervalo nativo de Sensor.Community | mediana 148 s (p10 147, p90 155); ≈584 lecturas/día                                                                                                                                                                                                                                             |
| Estructura de ficheros               | un CSV (gzip) por sensor y día en /AAAA/AAAA-MM-DD/; separador ';'; columnas sensor_id;sensor_type;location;lat;lon;timestamp;+variables. También un zip mundial por tipo y mes, ordenado por tiempo                                                                                            |
| Nodo físico                          | el campo `location` es común al sensor de partículas (SDS011) y al de temperatura/humedad (DHT22/BME280) del mismo nodo: se usa como identificador de dispositivo                                                                                                                               |
| Precisión de coordenadas             | 2018-10: 3 decimales; 2018-11: 3 decimales; 2018-12: 3 decimales; 2019-01: 3 decimales; 2019-02: 3 decimales; 2019-03: 3 decimales; 2019-04: 3 decimales; 2019-05: 3 decimales; 2019-06: 3 decimales; 2019-07: 3 decimales; 2019-08: 3 decimales; 2019-09: 3 decimales (3 decimales ≈ 70–110 m) |
| Marca interior/exterior              | en el recorte, ficheros con sufijo _indoor el día 15 de cada mes: 569 de 184,473. En 2024-01-15: 836 de 23,555. La marca no existe en el archivo del periodo elegido: los interiores se etiquetan por comportamiento                                                                            |
| Estaciones DWD 10 min en el recorte  | 9: Kaisersbach-Cronhütte, Metzingen, Mühlacker, Renningen-Ihinger Hof, Sachsenheim, Stuttgart (Schnarrenberg), Stuttgart-Echterdingen, Großerlach-Mannenweiler, Notzingen                                                                                                                       |
| Red de clima urbano de DWD           | 6 estaciones en Alemania (ninguna en la región), resolución horaria, solo directorio 'recent': no utilizable aquí                                                                                                                                                                               |
| Calidad del aire UBA                 | 11 estaciones en la región; medidas horarias en hora centroeuropea (se pasan a UTC)                                                                                                                                                                                                             |

## Licencias

| red                                 | licencia_segun_la_fuente                                              | referencia                                                       | condiciones                                                                   |
|:------------------------------------|:----------------------------------------------------------------------|:-----------------------------------------------------------------|:------------------------------------------------------------------------------|
| Sensor.Community                    | Open Database License / Database Contents License (DbCL) v1.0         | https://archive.sensor.community                                 | reutilizable con atribución; confirmar el texto vigente antes de redistribuir |
| DWD Climate Data Center             | GeoNutzV / CC BY 4.0, atribución «Datenbasis: Deutscher Wetterdienst» | https://opendata.dwd.de/climate_environment/CDC/Terms_of_use.pdf | reutilizable con atribución e indicación de modificaciones                    |
| Umweltbundesamt (UBA), API air_data | Datenlizenz Deutschland – Namensnennung – 2.0                         | https://www.umweltbundesamt.de/daten/luft/luftdaten/doc          | reutilizable con atribución; datos de las redes de los Länder (aquí LUBW)     |
| Copernicus DEM GLO-30               | licencia Copernicus DEM (uso libre con atribución)                    | https://registry.opendata.aws/copernicus-dem/                    | —                                                                             |
| ESA WorldCover 2021 v200            | CC BY 4.0                                                             | https://registry.opendata.aws/esa-worldcover-vito/               | —                                                                             |

## Redes y cobertura

| red   |   dispositivos |   horas |   con_temp |   con_pm25 |
|:------|---------------:|--------:|-----------:|-----------:|
| DWD   |              9 |   78706 |      78706 |          0 |
| SC    |           1000 | 6059258 |    5147724 |    5821077 |
| UBA   |             11 |   95452 |          0 |      51896 |

## Auditoría

|                          |          valor |
|:-------------------------|---------------:|
| dispositivos_temp        |   905          |
| sc                       |   896          |
| dwd                      |     9          |
| excluidos_interior       |     6          |
| excluidos_pocos_dias     |    34          |
| excluidos_fuera_region   |     4          |
| cobertura_mediana        |     0.763      |
| con_huecos_mas_6h        |   828          |
| con_saltos               |   705          |
| con_atascados            |     2          |
| desfase_mas_2h           |     5          |
| movidos_mas_200m         |     5          |
| lecturas_duplicadas      |   134          |
| lecturas_imposibles      |     1.7435e+06 |
| episodios_desplazamiento |   302          |
| episodios_atascado       |     9          |
| episodios_hueco_mas_24h  |  3286          |
| saltos_totales           | 40496          |

Las anomalías no se borran: quedan etiquetadas en `anomalias.parquet` y se usan como fallos reales.

## Decisiones de limpieza

- temp_min_c: -35.0
- temp_max_c: 50.0
- hum_min: 0.0
- hum_max: 100.0
- pm_max: 1000.0
- min_lecturas_hora_sc: 6
- min_lecturas_hora_dwd: 4
- interp_max_h: 2
- interior_amplitud_c: 2.5
- interior_media_invierno_c: 14.0
- salto_c_h: 8.0
- atascado_h: 12
- desfase_max_h: 2
- sesgo_anomalo_c: 4.0

- dispositivos etiquetados como interior (no se borran: quedan en la tabla con la etiqueta)
- dispositivos con menos de 14 días con datos en todo el recorte
- ventanas con entradas incompletas tras la interpolación o sin objetivo
- las anomalías etiquetadas NO se excluyen del entrenamiento: son los fallos reales

## Viabilidad por resolución H3

|   resolucion |   arista_km |   celulas_pobladas |   con_2_o_mas |   con_3_o_mas |   con_2_redes |   con_vecinas |   grupos_vecinos_de_3_o_mas |   mayor_grupo |   dispositivos_en_multi | viable   |
|-------------:|------------:|-------------------:|--------------:|--------------:|--------------:|--------------:|----------------------------:|--------------:|------------------------:|:---------|
|            5 |        9.85 |                 22 |            21 |            21 |            12 |            21 |                           1 |            21 |                     860 | False    |
|            6 |        3.72 |                 97 |            76 |            67 |            13 |            76 |                           1 |            76 |                     840 | True     |
|            7 |        1.41 |                280 |           151 |            97 |            14 |           147 |                           8 |            75 |                     732 | True     |
|            8 |        0.53 |                529 |           177 |            75 |             9 |           156 |                           9 |            60 |                     509 | True     |
|            9 |        0.2  |                737 |           101 |            19 |             3 |            75 |                           6 |             9 |                     225 | True     |

Resoluciones candidatas: [7, 8, 9]. Bloqueo de particiones a resolución 8.

## Particiones

- Células elegibles: 123; reservadas para arranque en frío: 25 (74 dispositivos).
- Dispositivos de entrenamiento: 787 (DWD: 9).
- Peso relativo de cada red en los agregadores (inverso de la varianza de alta frecuencia en el periodo estable, acotado a [1, 4]): {'DWD': 2.343232180299185, 'SC': 1.0}.

## Tarea secundaria (PM2.5)

Estaciones UBA con PM2.5 horario: 8; pares con sensores de bajo coste a menos de 1,5 km: 154.