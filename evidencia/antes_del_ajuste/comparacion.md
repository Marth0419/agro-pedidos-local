# FP16 contra INT4, con los mismos mensajes

| Versión | Dispositivo | Tamaño (GB) | Carga (s) | Aciertos | Latencia mediana (s) | Latencia máxima (s) | Tokens/s |
|---|---|---|---|---|---|---|---|
| FP16 | GPU | 3.09 | 7.3 | 10/12 | 1.32 | 2.41 | 27.2 |
| INT4 | GPU | 0.91 | 1.0 | 9/12 | 0.64 | 1.74 | 67.5 |
| INT4 | CPU | 0.91 | 1.5 | 7/12 | 1.54 | 3.24 | 54.6 |
| INT4 | NPU | 0.91 | 27.5 | 8/12 | 1.62 | 2.65 | 35.8 |
