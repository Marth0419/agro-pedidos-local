# Plan de hardware

## La máquina
Salida de `python scripts\perfil.py`:
```
CPU   Intel Core Ultra 7 258V
GPU   Intel Arc 140V · 16.4 GB disponibles (memoria compartida con la RAM)
NPU   Intel AI Boost
RAM   31.5 GB en total · 17.4 GB libres al medir
```

## Qué elegí y qué descarté
| Decisión | Elegí | Descarté | Por qué |
|---|---|---|---|
| Modelo | Qwen2.5-1.5B-Instruct, licencia Apache 2.0 | Uno de 7 mil millones de parámetros | La tarea es corta: elegir una skill y copiar productos y cantidades. Este tamaño la completa, deja memoria libre y contesta en cerca de un segundo. No probé uno más pequeño. |
| Precisión | INT4 simétrico, grupos de 128 | FP16 | Ocupa 3.4 veces menos y contesta 2.6 veces más rápido. Simétrico, porque así el mismo archivo corre también en la NPU. |
| Runtime | OpenVINO GenAI, dentro del programa | OpenVINO Model Server | Hay una sola aplicación. Un servidor abriría un puerto que habría que proteger. Con varias cajas o varios agentes convendría OVMS, enlazado a 127.0.0.1. |
| Dispositivo | GPU | CPU y NPU | Fue el más rápido, con los mismos aciertos. |

Ficha del modelo: https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct

## Antes y después de comprimir
```
optimum-cli export openvino --model Qwen/Qwen2.5-1.5B-Instruct --task text-generation-with-past --weight-format int4 --sym --ratio 1.0 --group-size 128 modelos\qwen-int4
```
`openvino_model.bin`: 3,087,429,024 bytes en FP16 → 909,864,672 bytes en INT4 (70.5 % menos). NNCF dejó 85 % de los parámetros en 4 bits y 15 % en 8 bits.

Mismos 12 mensajes en cada fila (`evidencia/comparacion.md`):

| Versión | Dispositivo | Aciertos | Tiempo, mediana | Tiempo, máximo | Tokens/s |
|---|---|---|---|---|---|
| FP16 | GPU | 10/12 | 1.46 s | 2.14 s | 27.2 |
| **INT4** | **GPU** | **9/12** | **0.57 s** | **1.10 s** | **73.7** |
| INT4 | CPU | 9/12 | 2.58 s | 3.08 s | 49.6 |
| INT4 | NPU | 9/12 | 1.65 s | 2.42 s | 36.4 |

## Mi hipótesis
> Si cambio FP16 por INT4, el agente contestará más rápido y entenderá igual.

**Se cumplió a medias.** Contestó 2.6 veces más rápido, pero no entendió igual. En la primera corrida INT4 leyó «papas» donde el cliente decía «pastura», y FP16 no cometió ese error. Lo corregí en el código, no en el modelo ([PRUEBAS.md](PRUEBAS.md)). Aun así queda un acierto de diferencia, con solo 12 mensajes.

## Memoria
| Concepto | Cálculo | Estimado |
|---|---|---|
| Pesos en INT4 | tamaño del archivo | 0.91 GB |
| Caché de contexto | 28 capas × 2 (K y V) × 2 cabezas × 128 × 2 bytes = 28 KB por token; con 2,000 tokens | 0.06 GB |
| Programa y librerías | margen | 0.5 a 1 GB |
| **Total** | | **1.5 a 2 GB** |

Medido en el proceso: **1.4 GB**. Cabe de sobra en los 16.4 GB de la gráfica.

## Si no cupiera
Para un modelo mucho más grande, o para varias sucursales, rentaría una máquina virtual con GPU **bajo demanda** y ahí pondría OpenVINO Model Server detrás de una VPN. El costo: los pedidos viajarían a infraestructura ajena, sin internet no habría servicio y la afirmación *offline-capable* dejaría de ser cierta. Antes de eso probaría un modelo intermedio en INT4 en esta misma máquina.

## Limitaciones
- Todo se midió en **una sola computadora**, con otros programas abiertos.
- El primer arranque compila el modelo para la gráfica y tardó 8.6 s; los siguientes, alrededor de 1 s gracias a la caché.
- En CPU cada respuesta tarda unas 4.5 veces más. En un equipo sin gráfica Intel funciona, pero se nota.
