# Revisión de soberanía

**Arquitectura:** totalmente local al usarse. **Afirmación:** *offline-capable*, comprobada con el Wi-Fi apagado.

## Conteo de componentes: 10 de 14 son locales y los controlo
| # | Componente | ¿Dónde está? | ¿Lo controlo? |
|---|---|---|---|
| 1 | Código del agente | Mi disco | Sí |
| 2 | Pesos del modelo (INT4) | Mi disco | Sí, es una copia fija con huella en el SBOM |
| 3 | Tokenizador | Mi disco | Sí |
| 4 | OpenVINO GenAI | Mi disco, dentro del programa | Sí, versión fija y código abierto |
| 5 | Catálogo | Mi disco | Sí |
| 6 | Clientes (sintéticos) | Mi disco | Sí |
| 7 | Skills | Mi disco | Sí, con huella |
| 8 | Política | Mi disco | Sí, con huella |
| 9 | Bitácora | Mi disco | Sí |
| 10 | Pre-órdenes | Mi disco | Sí |
| 11 | Windows y el controlador de la gráfica | Mi equipo | **No.** Son cerrados y se actualizan por su cuenta |
| 12 | Hugging Face (descarga del modelo) | Internet, solo al instalar | **No** |
| 13 | PyPI (librerías) | Internet, solo al instalar | **No** |
| 14 | GitHub (publicación) | Internet, solo al instalar | **No** |

**Por qué los acepto.** Los tres de internet se usan una vez y no reciben pedidos ni clientes. El undécimo lo acepto porque sin él no hay gráfica, pero es el límite de lo que puedo demostrar.

## ¿Qué datos sí salen de la máquina?
- **Al instalar:** mi dirección IP y el nombre de lo que descargo. Las herramientas de conversión también mandan estadísticas a Google Analytics; las apagué con `opt_in_out --opt_out` antes de convertir.
- **Al usar el agente:** ninguna conexión observada del proceso (0 en `netstat`). No puedo afirmar lo mismo de Windows.
- **Al publicar:** este repositorio, con datos inventados.

## ¿Por qué un modelo local no basta para ser soberana?
Porque el modelo es solo un componente. No decidí con qué datos se entrenó, la licencia la puso otra empresa y, si sale una versión mejor, dependo de que la publiquen. Soberanía es controlar también los datos, la infraestructura y quién sabe operarlo, y hoy la única persona que sabe operar este agente soy yo.

| Frente | Estado |
|---|---|
| Datos | Controlados: viven en el equipo y la bitácora no guarda datos personales |
| Modelo | Copia propia con huella, pero entrenado por un tercero |
| Infraestructura | Equipo propio; sistema operativo y controlador, ajenos |
| Talento | **Débil:** una sola persona |

## Lista de verificación
| Pregunta | Resultado | Evidencia |
|---|---|---|
| ¿El agente abre puertos? | No, 0 | `evidencia/puertos.txt` |
| ¿Funciona sin red? | Sí, 23 de 24, igual que con red | `evidencia/pruebas_sin_red.md` |
| ¿Bloquea salidas no permitidas? | Sí, 4 de 4 intentos | `evidencia/pruebas_sin_red.md` |
| ¿La bitácora guarda datos personales? | No | `evidencia/antes_despues.md` |
| ¿Hay SBOM con versiones fijas? | Sí | `sbom.cdx.json`, `requirements.txt` |
| ¿El paquete es el que publiqué? | Se comprueba con huellas | `SHA256SUMS.txt`, `scripts/verificar.py` |
| ¿Hay aprobación humana antes de guardar? | Sí | `evidencia/pruebas_sin_red.md` |
| ¿Se probó en otro equipo? | **No** | — |
| ¿Se cifra el disco donde viven los datos? | **No verificado** | — |

## Decisión de liberación
**Liberado solo como piloto:** en una computadora, con datos inventados y con el encargado aprobando cada pre-orden.

**No liberado con clientes reales.** Antes haría falta:
1. Cifrar el disco y poner contraseña al equipo, porque los datos están en archivos sin cifrar.
2. Probarlo en otra computadora y con el encargado de verdad.
3. Analizar el tráfico con una herramienta externa.
4. Dar aviso de privacidad a los clientes y definir cuánto tiempo se guarda la bitácora.
5. Que al menos otra persona sepa operarlo.

La decisión se apoya en las pruebas de arriba, no en confianza. Donde no tengo evidencia, la respuesta es «no».

Responsable: Martha Ulloa Ramírez · 18 de diciembre de 2026 · Versión 1.0
