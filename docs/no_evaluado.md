# Lo no evaluado en notebooks y qué haría falta

| no_evaluado_en_notebooks                                                | que_haria_falta                                                                                                                                |
|:------------------------------------------------------------------------|:-----------------------------------------------------------------------------------------------------------------------------------------------|
| Energía por inferencia y por actualización                              | medidores de potencia (Nordic PPK II, USB-C) sobre ESP32-S3, Cortex-M y Raspberry Pi con los modelos convertidos                               |
| Latencia de inferencia, de ronda y de delegación                        | banco de pruebas con red real o emulación con control de tráfico (tc/netem)                                                                    |
| Memoria real en microcontrolador (RAM de entrenamiento incluida)        | conversión a ESP-DL / LiteRT / ExecuTorch y medida en placa; aquí solo se da el tamaño de los parámetros                                       |
| Conversión a runtimes embebidos y pérdida real de cuantización          | exportación a ONNX y cuantización con las herramientas de cada placa; aquí se simula la cuantización simétrica por tensor en PyTorch           |
| Red real: pérdidas a ráfagas, particiones, reordenación, ancho de banda | emulación a gran escala con contenedores y netem; aquí la pérdida es independiente por mensaje                                                 |
| Firma, sellado de tiempo y cifrado de artefactos                        | implementación sobre MQTT/TLS y medida de su sobrecoste en bytes y energía                                                                     |
| Privacidad diferencial y agregación segura                              | recorte y ruido calibrado, y su efecto en la precisión y en la detección de fallos (que necesita procedencia)                                  |
| Ataques de inferencia de pertenencia y fuga de los resúmenes diarios    | ataque sobre actualizaciones, prototipos y resúmenes; aquí solo se comprueba el tipo de artefacto que viaja                                    |
| Dispositivos móviles y testigos reales                                  | kits portátiles o trayectorias (enviroCar, autobuses de Ruan); aquí los testigos son sintéticos y la persistencia varía solo por altas y bajas |
| Enlaces funcionales entre células distantes                             | solo se emulan sinapsis entre órganos                                                                                                          |
| Otras regiones, variables y pilotos (P2, P3)                            | repetir el protocolo con AVAMET, Madrid, UJIIndoorLoc y Amazon Last Mile; la cláusula «≥2 pilotos» no puede evaluarse aquí                     |
| Escalabilidad a 10³–10⁴ dispositivos                                    | emulación a gran escala; aquí hay unos cientos de dispositivos                                                                                 |
