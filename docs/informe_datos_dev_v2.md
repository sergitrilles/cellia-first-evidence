# Informe de datos · escala `dev_v2`

Recorte 2019-01-01 → 2019-04-30; región Stuttgart y alrededores (48.5–49.05 N, 8.8–9.7 E). Periodo estable hasta 2019-03-10.

## Comprobaciones en la fuente

| comprobacion                         | resultado                                                                                                                                                                                                         |
|:-------------------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Intervalo nativo de Sensor.Community | mediana 148 s (p10 147, p90 167); ≈584 lecturas/día                                                                                                                                                               |
| Estructura de ficheros               | un CSV (gzip) por sensor y día en /AAAA/AAAA-MM-DD/; separador ';'; columnas sensor_id;sensor_type;location;lat;lon;timestamp;+variables. También un zip mundial por tipo y mes, ordenado por tiempo              |
| Nodo físico                          | el campo `location` es común al sensor de partículas (SDS011) y al de temperatura/humedad (DHT22/BME280) del mismo nodo: se usa como identificador de dispositivo                                                 |
| Precisión de coordenadas             | 2019-01: 3 decimales; 2019-02: 3 decimales; 2019-03: 3 decimales; 2019-04: 3 decimales (3 decimales ≈ 70–110 m)                                                                                                   |
| Marca interior/exterior              | en el recorte, ficheros con sufijo _indoor el día 15 de cada mes: 0 de 57,970. En 2024-01-15: 836 de 23,555. La marca no existe en el archivo del periodo elegido: los interiores se etiquetan por comportamiento |
| Estaciones DWD 10 min en el recorte  | 9: Kaisersbach-Cronhütte, Metzingen, Mühlacker, Renningen-Ihinger Hof, Sachsenheim, Stuttgart (Schnarrenberg), Stuttgart-Echterdingen, Großerlach-Mannenweiler, Notzingen                                         |
| Red de clima urbano de DWD           | 6 estaciones en Alemania (ninguna en la región), resolución horaria, solo directorio 'recent': no utilizable aquí                                                                                                 |
| Calidad del aire UBA                 | 11 estaciones en la región; medidas horarias en hora centroeuropea (se pasan a UTC)                                                                                                                               |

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
| DWD   |              9 |   25920 |      25920 |          0 |
| SC    |            859 | 1994529 |    1705149 |    1904466 |
| UBA   |             11 |   31204 |          0 |      22645 |

## Auditoría

|                          |      valor |
|:-------------------------|-----------:|
| dispositivos_temp        |    767     |
| sc                       |    758     |
| dwd                      |      9     |
| excluidos_interior       |      5     |
| excluidos_pocos_dias     |     49     |
| excluidos_fuera_region   |      2     |
| cobertura_mediana        |      0.925 |
| con_huecos_mas_6h        |    546     |
| con_saltos               |    541     |
| con_atascados            |      1     |
| desfase_mas_2h           |      3     |
| movidos_mas_200m         |      3     |
| lecturas_duplicadas      |     56     |
| lecturas_imposibles      | 760802     |
| episodios_desplazamiento |    122     |
| episodios_atascado       |      4     |
| episodios_hueco_mas_24h  |   1028     |
| saltos_totales           |  13562     |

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
|            5 |        9.85 |                 22 |            21 |            21 |            12 |            21 |                           1 |            21 |                     710 | False    |
|            6 |        3.72 |                 92 |            72 |            63 |            13 |            72 |                           1 |            70 |                     691 | True     |
|            7 |        1.41 |                257 |           131 |            76 |            14 |           128 |                           6 |            70 |                     585 | True     |
|            8 |        0.53 |                473 |           139 |            52 |             8 |           122 |                           8 |            39 |                     377 | True     |
|            9 |        0.2  |                626 |            69 |            14 |             3 |            48 |                           3 |             4 |                     154 | True     |

Resoluciones candidatas: [7, 8, 9]. Bloqueo de particiones a resolución 8.

## Particiones

- Células elegibles: 118; reservadas para arranque en frío: 24 (74 dispositivos).
- Dispositivos de entrenamiento: 86 (DWD: 9).
- Peso relativo de cada red en los agregadores (inverso de la varianza de alta frecuencia en el periodo estable, acotado a [1, 4]): {'DWD': 1.9276828602323484, 'SC': 1.0}.

## Tarea secundaria (PM2.5)

Estaciones UBA con PM2.5 horario: 8; pares con sensores de bajo coste a menos de 1,5 km: 135.