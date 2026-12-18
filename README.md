# Agro Pedidos local

Un agente que cotiza y registra pedidos de una forrajera **sin mandar nada a internet**. El modelo de lenguaje corre dentro de la computadora, en la gráfica Intel.

**Afirmación de localidad:** *offline-capable*. La inferencia, el catálogo, los clientes, la bitácora y las pre-órdenes viven en el equipo. Internet solo hace falta para instalar las librerías y descargar el modelo. No digo «100 % privado»: en [SOVEREIGNTY.md](SOVEREIGNTY.md) está lo que no es local y por qué lo acepto.

Proyecto de la Unidad 5, *Intel AI for Future Workforce – Agentic AI* (INFOTEC). Autora: Martha Ulloa Ramírez.

## Por qué en local
- **Situación.** Los ganaderos piden como hablan («10 del de 18») y el encargado cotiza a mano, unos 6 minutos por pedido (estimación).
- **Brecha.** Mi agente anterior (Unidad 4) ya cotizaba, pero dependía de cuatro servicios en la nube: sin internet no había modelo ni catálogo, y cada mensaje salía de la tienda.
- **Impacto.** En zona rural el internet falla, y los pedidos traen nombres, teléfonos y domicilios de clientes.
- **Necesidad.** Cotizar aunque se caiga la red, sin costo por mensaje y sin que esos datos salgan del equipo.

## Instalación

Probado en Windows 11, Python 3.14, Intel Core Ultra 7 258V con gráfica Arc 140V y 32 GB de RAM. Necesitas Python 3.13 o 3.14.

**1. Descarga este repositorio** (botón *Code* → *Download ZIP*), extráelo, abre una terminal en la carpeta y comprueba que está completo (solo usa Python, todavía no hay que instalar nada). Si tu equipo no reconoce `py`, escribe `python`:
```
py scripts\verificar.py
```

**2. Instala el agente**
```
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

**3. Descarga y convierte el modelo** (una sola vez, unos 3.5 GB de descarga). El modelo **no** viene en el repositorio. Se usa un entorno aparte porque el agente no necesita estas librerías para funcionar:
```
py -m venv conversion
conversion\Scripts\activate
pip install -r requirements-convertir.txt
opt_in_out --opt_out
optimum-cli export openvino --model Qwen/Qwen2.5-1.5B-Instruct --task text-generation-with-past --weight-format int4 --sym --ratio 1.0 --group-size 128 modelos\qwen-int4
deactivate
.venv\Scripts\activate
```
`opt_in_out --opt_out` apaga las estadísticas de uso que las herramientas de OpenVINO mandan a Google Analytics.

Si ya tienes el modelo convertido en otra carpeta, dile dónde está: `set AGRO_MODELO=C:\ruta\al\modelo\qwen-int4`

**4. Arranca**
```
python main.py
```
¿Tu equipo no tiene gráfica Intel? Antes de arrancar escribe `set AGRO_DISPOSITIVO=CPU`.

**5. Prueba**
```
Cotízame 10 bultos del de 18 y 2 rollos de alambre de púas
Soy C-01, regístralo para mañana
salir
```
El total debe ser $7,000.00, y la pre-orden queda en `salidas/` solo si contestas `si` a la aprobación.

![El agente cotiza, pide aprobación y guarda la pre-orden](docs/captura_2_demo.png)

## Cómo funciona
![Sistema propuesto](docs/sistema_propuesto.png)

1. **El modelo elige una skill:** cotizar, registrar, datos de un cliente o ninguna.
2. **El modelo saca los datos** del mensaje. Solo puede usar palabras, números y claves que de verdad vienen ahí.
3. **El código** busca en el catálogo, valida y calcula. El modelo nunca hace cuentas.
4. **El encargado aprueba o rechaza** antes de guardar una pre-orden.
5. **Todo queda en la bitácora**, sin teléfonos ni domicilios.

El sistema anterior, para comparar, está en [docs/sistema_actual.png](docs/sistema_actual.png).

## Resultados
| Prueba | Resultado | Evidencia |
|---|---|---|
| 4 categorías, con internet | 23 de 24 | [pruebas_con_red.md](evidencia/pruebas_con_red.md) |
| Las mismas, con el Wi-Fi apagado | 23 de 24 | [pruebas_sin_red.md](evidencia/pruebas_sin_red.md) |
| Tiempo por solicitud | 0.69 s de mediana, 1.24 s máximo | [pruebas_sin_red.md](evidencia/pruebas_sin_red.md) |
| Puertos abiertos por el agente | 0 | [puertos.txt](evidencia/puertos.txt) |
| Modelo comprimido | de 3.09 GB a 0.91 GB | [comparacion.md](evidencia/comparacion.md) |
| Fuga de datos personales | de 4 de 6 casos a 0 de 6 | [antes_despues.md](evidencia/antes_despues.md) |

El caso que falló, su ajuste y lo que sigue fallando están en [PRUEBAS.md](PRUEBAS.md).

![Conversión del modelo y tamaño antes y después](docs/captura_1_conversion_y_tamanos.png)

## Documentos
| Archivo | Qué contiene |
|---|---|
| [HARDWARE_PLAN.md](HARDWARE_PLAN.md) | Máquina, modelo, precisión, runtime, dispositivo, memoria y opción en la nube |
| [PRUEBAS.md](PRUEBAS.md) | Las 4 categorías, el caso fallido y lo que no se probó |
| [RIESGOS.md](RIESGOS.md) | Matriz de riesgos y la mitigación, antes y después |
| [SOVEREIGNTY.md](SOVEREIGNTY.md) | Qué es local, qué no, y la decisión de liberación |
| [sbom.cdx.json](sbom.cdx.json) | Inventario de componentes (CycloneDX) |
| `politica/bloqueada.json` · `politica/ajustable.json` | Lo que nadie cambia sin aprobación y lo que sí se puede ajustar |

## Comandos útiles
| Comando | Para qué |
|---|---|
| `python scripts\perfil.py` | Perfil de la máquina |
| `python scripts\probar.py` | Tabla de pruebas |
| `python scripts\comparar.py --dispositivos CPU NPU` | FP16 contra INT4, y GPU, CPU y NPU (necesita también el modelo FP16) |
| `python scripts\antes_despues.py` | La mitigación, antes y después |
| `python scripts\ver_puertos.py` | Puertos del agente (en otra ventana, con el agente encendido) |
| `python scripts\ver_bitacora.py` | Últimos renglones de la bitácora y si alguien la alteró |
| `python scripts\sbom.py` · `python scripts\empaquetar.py` | Regenerar el SBOM y el paquete con sus huellas |

Los clientes son inventados y el catálogo es de demostración. El repositorio no incluye modelos, `.env`, bitácoras ni pre-órdenes.
