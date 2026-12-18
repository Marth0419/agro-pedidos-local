# FP16 contra INT4, con los mismos mensajes

| Versión | Dispositivo | Tamaño (GB) | Carga (s) | Aciertos | Latencia mediana (s) | Latencia máxima (s) | Tokens/s |
|---|---|---|---|---|---|---|---|
| FP16 | GPU | 3.09 | 1.5 | 10/12 | 1.46 | 2.14 | 27.2 |
| INT4 | GPU | 0.91 | 0.9 | 9/12 | 0.57 | 1.1 | 73.7 |
| INT4 | CPU | 0.91 | 1.5 | 9/12 | 2.58 | 3.08 | 49.6 |
| INT4 | NPU | 0.91 | 1.5 | 9/12 | 1.65 | 2.42 | 36.4 |
