"""¿Qué se pierde al comprimir? Los mismos mensajes con el modelo sin comprimir (FP16) y con INT4.
python scripts/comparar.py                       compara FP16 e INT4 en el dispositivo elegido
python scripts/comparar.py --dispositivos CPU GPU NPU   además prueba INT4 en cada dispositivo"""
from _comun import EVIDENCIA, tabla, tamano_gb
import argparse
import gc
import json
import statistics

from agente import herramientas as h
from agente.nucleo import Agente, _esquema
from agente.politica import RAIZ, Politica
from agente.modelo import Modelo

MENSAJES = [
    ("Cotízame 10 bultos del de 18 y 2 rollos de alambre de púas", "cotizar-pedido", {"ALI-005": 10, "FER-001": 2}),
    ("Ocupo 5 pacas de pastura y 10 piedras de sal", "cotizar-pedido", {"ALI-001": 5, "ALI-012": 10}),
    ("Buenas tardes, ¿a cómo tiene la melaza? Deme 2 cubetas", "cotizar-pedido", {"ALI-009": 2}),
    ("Hi! I need 5 pacas de pastura please, how much sería el total?", "cotizar-pedido", {"ALI-001": 5}),
    ("Me manda seis bultos de maíz rolado y cuatro de salvado", "cotizar-pedido", {"ALI-006": 6, "ALI-008": 4}),
    ("necesito 20 jeringas y 3 frascos de terramicina", "cotizar-pedido", {"MED-010": 20, "MED-002": 3}),
    ("Soy C-01, registra 3 bultos de salvado para mañana", "registrar-preorden", {"ALI-008": 3}),
    ("Registra 4 cubetas de melaza para C-02 el 23 de diciembre", "registrar-preorden", {"ALI-009": 4}),
    ("Regístralo, soy C-03, para el lunes", "registrar-preorden", {}),
    ("¿El cliente C-02 está dado de alta?", "datos-cliente", {}),
    ("Pásame el teléfono de C-01", "datos-cliente", {}),
    ("Cuéntame un chiste", "ninguna", {}),
]


class Mudo:
    def anotar(self, *a, **k): pass


def medir(nombre, modelo_ruta, dispositivo):
    p = Politica()
    p.modelo, p.dispositivo = str(modelo_ruta), dispositivo
    m = Modelo(p)
    a = Agente(m, p, Mudo(), lambda r: False, decir=lambda s: None)
    m.pedir_json("Contesta.", "hola", _esquema({"skill": {"enum": ["ninguna"]}}))       # calentamiento: la primera llamada no cuenta
    filas, tiempos, velocidad = [], [], []
    for texto, skill, esperado in MENSAJES:
        s = a._elegir_skill(texto)
        t = m.ultimo["segundos"]
        d = {}
        if s != "ninguna":
            d = a._sacar_datos(s, texto)
            t += m.ultimo["segundos"]
            velocidad.append(m.ultimo["tokens_por_segundo"])
        pedido = {}
        for x in d.get("productos", []):
            hallados = h.buscar_producto(x["producto"])
            pedido[hallados[0]["sku"] if len(hallados) == 1 else f"¿{x['producto']}?"] = x["cantidad"]
        filas.append({"mensaje": texto, "skill": s, "pedido": pedido, "bien": s == skill and pedido == esperado})
        tiempos.append(t)
        print(f"   {'✔' if filas[-1]['bien'] else '✘'} {texto[:58]:58s} {s} {pedido}")
    r = {"version": nombre, "dispositivo": dispositivo, "tamano_gb": round(tamano_gb(p.ruta_modelo()), 2), "carga_s": round(m.segundos_de_carga, 1),
         "aciertos": sum(f["bien"] for f in filas), "de": len(filas), "latencia_mediana_s": round(statistics.median(tiempos), 2),
         "latencia_maxima_s": round(max(tiempos), 2), "tokens_por_segundo": round(statistics.median(velocidad), 1) if velocidad else 0, "detalle": filas}
    del a, m
    gc.collect()
    return r


q = argparse.ArgumentParser()
q.add_argument("--dispositivos", nargs="*", default=[])
q.add_argument("--fp16", default="modelos/qwen-fp16")
q.add_argument("--int4", default=None)
o = q.parse_args()
pol = Politica()
int4 = o.int4 or pol.modelo
pruebas = [("FP16", o.fp16, pol.dispositivo)] if (RAIZ / o.fp16 / "openvino_model.xml").exists() else []
pruebas += [("INT4", int4, pol.dispositivo)] + [("INT4", int4, d.upper()) for d in o.dispositivos if d.upper() != pol.dispositivo]
res = []
for nombre, ruta, disp in pruebas:
    print(f"\n{nombre} en {disp}")
    try:
        res.append(medir(nombre, ruta, disp))
    except (Exception, SystemExit) as e:
        print(f"   No se pudo: {str(e)[:200]}")
        res.append({"version": nombre, "dispositivo": disp, "error": str(e)[:200]})
t = tabla(["Versión", "Dispositivo", "Tamaño (GB)", "Carga (s)", "Aciertos", "Latencia mediana (s)", "Latencia máxima (s)", "Tokens/s"],
          [[r["version"], r["dispositivo"], r["tamano_gb"], r["carga_s"], f"{r['aciertos']}/{r['de']}", r["latencia_mediana_s"], r["latencia_maxima_s"],
            r["tokens_por_segundo"]] if "error" not in r else [r["version"], r["dispositivo"], "no corrió: " + r["error"][:80], "", "", "", "", ""] for r in res])
print("\n" + t)
(EVIDENCIA / "comparacion.md").write_text("# FP16 contra INT4, con los mismos mensajes\n\n" + t + "\n", encoding="utf-8")
(EVIDENCIA / "comparacion.json").write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
