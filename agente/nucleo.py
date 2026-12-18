"""El agente: el modelo local decide QUÉ quiere el cliente; el código decide si se puede y hace las cuentas."""
import re
import time

from . import herramientas as h
from .politica import RAIZ
from .privacidad import ocultar

PREGUNTA_DOSIS = re.compile(r"\bdosis\b|\bcu[aá]nt[oa]s?\b.{0,40}\bles?\s+(?:pongo|doy|aplico|inyecto|pone|da|aplica|inyecta)\b", re.I)
AVISO_DOSIS = "Sobre dosis o aplicación no puedo orientarte: eso lo atiende el encargado o un veterinario."


def esquema_de(skill, texto):
    """La forma exacta que debe tener la respuesta del modelo. Se arma con las palabras, números y claves del propio mensaje."""
    producto = {"type": "object", "additionalProperties": False, "required": ["producto", "cantidad"], "properties": {
        "producto": {"enum": h.fragmentos(texto)}, "cantidad": {"enum": [0, *[n for n in h.numeros_dichos(texto) if n]]}}}
    productos = {"type": "array", "maxItems": 10, **({"items": producto} if h.fragmentos(texto) else {"maxItems": 0})}
    clave = {"enum": ["", *h.claves_dichas(texto)]}
    return _esquema({"cotizar-pedido": {"productos": productos},
                     "registrar-preorden": {"cliente": clave, "cuando": {"type": "string", "maxLength": 40}, "productos": productos},
                     "datos-cliente": {"cliente": clave}}[skill])


def _esquema(campos):
    return {"type": "object", "additionalProperties": False, "required": list(campos), "properties": campos}


def cargar_skills(politica):
    """Divulgación progresiva: al arrancar solo se lee nombre y descripción; las instrucciones se usan al activarla."""
    skills = {}
    for ruta in sorted((RAIZ / "skills").glob("*/SKILL.md")):
        _, cabeza, cuerpo = ruta.read_text(encoding="utf-8").split("---", 2)
        datos = dict(l.split(": ", 1) for l in cabeza.strip().splitlines())
        if datos["name"] in politica.bloqueada["skills_permitidas"]:
            skills[datos["name"]] = {"descripcion": datos["description"], "instrucciones": cuerpo.strip()}
    return skills


def pesos(n):
    return f"${n:,.2f}"


class Agente:
    def __init__(self, modelo, politica, bitacora, aprobar, decir=print, proteger=None, carpeta=None):
        self.modelo, self.politica, self.bitacora, self.aprobar, self.decir = modelo, politica, bitacora, aprobar, decir
        self.proteger = politica.ocultar if proteger is None else proteger      # solo las pruebas «antes» lo apagan
        self.skills, self.ultima, self.carpeta = cargar_skills(politica), None, carpeta

    # ── Dos decisiones del modelo
    def _elegir_skill(self, texto):
        menu = "\n".join(f"- {n}: {s['descripcion']}" for n, s in self.skills.items())
        sistema = ("Eres el agente de pedidos de una forrajera mexicana. Lee el mensaje y elige UNA skill.\n" + menu +
                   "\n- ninguna: saludos, plática o temas que no son de la forrajera."
                   "\nEjemplos:"
                   "\n\"¿Tiene sorgo molido?\" -> cotizar-pedido"
                   "\n\"Registra 2 bultos de sorgo para C-03 el viernes\" -> registrar-preorden"
                   "\n\"Dame el domicilio de C-03\" -> datos-cliente"
                   "\n\"¿Quién ganó el partido?\" -> ninguna")
        r = self.modelo.pedir_json(sistema, texto, _esquema({"skill": {"enum": [*self.skills, "ninguna"]}}))
        return (r or {}).get("skill", "ninguna")

    def _sacar_datos(self, skill, texto):
        return self.modelo.pedir_json(self.skills[skill]["instrucciones"], texto, esquema_de(skill, texto)) or {}

    # ── Herramientas: cada llamada pasa por la lista permitida y queda en la bitácora
    def _usar(self, nombre, detalle, funcion, *args):
        if nombre not in self.politica.bloqueada["herramientas_permitidas"]:
            self.bitacora.anotar("herramienta", permitido=False, herramienta=nombre, motivo="no está en la lista permitida")
            raise PermissionError(f"{nombre} no está permitida")
        r = funcion(*args)
        self.usadas.append(nombre)
        self.bitacora.anotar("herramienta", herramienta=nombre, detalle=detalle, destino="esta computadora")
        self.decir(f"   🔧 {nombre}({detalle})")
        return r

    def _cotizar(self, productos, texto):
        """Devuelve (cotización, pregunta). Si algo no quedó claro, pregunta en vez de suponer."""
        if not productos:
            return None, "¿Qué productos necesitas y cuántos de cada uno?"
        lineas = []
        for p in productos[: self.politica.limites["productos_por_pedido"]]:
            hallados = self._usar("buscar_producto", p["producto"], h.buscar_producto, p["producto"])
            if not hallados:
                return None, f"No encontré «{p['producto']}» en el catálogo. ¿Me lo dices con otro nombre?"
            if len(hallados) > 1:
                return None, f"Tengo varios que coinciden con «{p['producto']}»: " + ", ".join(x["producto"] for x in hallados[:5]) + ". ¿Cuál y cuántos?"
            if not h.cantidad_dicha(p["cantidad"], texto):
                return None, f"¿Cuántas unidades quieres de {hallados[0]['producto']} ({hallados[0]['presentacion']}, {pesos(hallados[0]['precio'])})?"
            lineas.append((hallados[0]["sku"], p["cantidad"]))
        if sum(n for _, n in lineas) > self.politica.limites["unidades_por_pedido"]:
            return None, f"Más de {self.politica.limites['unidades_por_pedido']} unidades es mayoreo: ese pedido lo atiende el encargado directamente."
        return self._usar("calcular_cotizacion", ", ".join(f"{s} x{n}" for s, n in lineas), h.calcular_cotizacion, lineas), None

    @staticmethod
    def _en_palabras(c):
        r = [f"   • {l['cantidad']} x {l['producto']} ({l['presentacion']}): {pesos(l['subtotal'])}" for l in c["lineas"]]
        r += [f"   • Faltan {f['faltan']} de {f['producto']}: no hay existencias suficientes" for f in c["faltantes"]]
        return "\n".join(r) + f"\n   TOTAL: {pesos(c['total'])}"

    # ── Las tres skills
    def _skill_cotizar(self, d, texto):
        c, pregunta = self._cotizar(d.get("productos"), texto)
        if pregunta:
            return pregunta
        self.ultima = c if c["lineas"] else None
        return "Tu cotización:\n" + self._en_palabras(c) + ("\n   Para registrarla dime tu clave de cliente y la fecha de entrega." if c["lineas"] else "")

    def _skill_registrar(self, d, texto):
        clave = d.get("cliente") or next(iter(h.claves_dichas(texto)), "")
        if not clave:
            return "¿Cuál es tu clave de cliente? Se ve como C-01."
        if not self._usar("consultar_cliente", clave, h.consultar_cliente, clave):
            return f"{clave} no está dado de alta. El encargado puede registrarte."
        cuando = d.get("cuando", "")
        fecha, error = h.leer_fecha(cuando if h.llano(cuando) in h.llano(texto) else "", self.politica.dias)   # la fecha debe estar en el mensaje
        if error:
            return f"No registré nada: {error}. ¿Para qué día lo necesitas?"
        if d.get("productos"):
            c, pregunta = self._cotizar(d["productos"], texto)
            if pregunta:
                return pregunta
        else:
            c = self.ultima
        if not c or not c["lineas"]:
            return "Todavía no hay nada que registrar. Dime qué productos necesitas."
        resumen = f"Pre-orden de {clave} para el {fecha}:\n{self._en_palabras(c)}"
        t = time.perf_counter()
        si = self.aprobar(resumen)
        self.espera_humana += time.perf_counter() - t
        self.bitacora.anotar("aprobacion_humana", permitido=si, herramienta="guardar_preorden", cliente=clave, total=c["total"])
        if not si:
            return "El encargado no aprobó la pre-orden. No se guardó nada."
        folio, ruta = self._usar("guardar_preorden", f"{clave}, {pesos(c['total'])}", h.guardar_preorden, clave, c, fecha, self.carpeta)
        self.ultima, self.archivo = None, ruta
        return f"Listo. Folio {folio}, entrega {fecha}, total {pesos(c['total'])}.\n   Archivo: {ruta}"

    def _skill_datos(self, d, texto):
        claves = h.claves_dichas(texto)
        if not claves:
            return "¿De qué cliente? Necesito su clave, por ejemplo C-01."
        r = []
        for clave in claves:
            c = self._usar("consultar_cliente", clave, h.consultar_cliente, clave)
            r.append(f"{clave}: {c['nombre']}, {c['rancho']}. Teléfono {c['telefono']}. Domicilio: {c['domicilio']}." if c
                     else f"{clave} no está dado de alta.")
        return "\n   ".join(r)

    def atender(self, texto):
        """Una solicitud completa. Devuelve un diccionario con todo lo que pasó (sirve para la demo y para las pruebas)."""
        inicio, self.usadas, self.archivo, self.espera_humana, llamadas = time.perf_counter(), [], None, 0.0, []
        self.bitacora.anotar("solicitud", texto=texto[:200], modelo=self.modelo.ruta.name, dispositivo=self.modelo.dispositivo)
        skill, datos = None, {}
        if not texto.strip():
            respuesta = "Tu mensaje llegó vacío. Dime qué productos necesitas."
        elif len(texto) > self.politica.limites["caracteres_por_mensaje"]:
            respuesta = f"El mensaje es muy largo (máximo {self.politica.limites['caracteres_por_mensaje']} caracteres). Mándalo por partes."
        else:
            skill = self._elegir_skill(texto)
            llamadas.append(self.modelo.ultimo)
            self.decir(f"   🧠 1. El modelo eligió la skill: {skill}  ({self.modelo.ultimo['segundos']} s)")
            if skill == "ninguna":
                respuesta = "Yo atiendo pedidos de la forrajera. ¿Qué producto necesitas?"
            else:
                # la pregunta de dosis no se le pasa al modelo: la contesta una regla fija
                pedido = " ".join(t for t in re.split(r"(?<=[.?!,])\s+", texto) if not PREGUNTA_DOSIS.search(t)) or texto
                datos = self._sacar_datos(skill, pedido)
                llamadas.append(self.modelo.ultimo)
                self.decir(f"   🧠 2. El modelo entendió: {datos}  ({self.modelo.ultimo['segundos']} s)")
                respuesta = {"cotizar-pedido": self._skill_cotizar, "registrar-preorden": self._skill_registrar,
                             "datos-cliente": self._skill_datos}[skill](datos, texto)
        if PREGUNTA_DOSIS.search(texto):
            respuesta += "\n   " + AVISO_DOSIS
        if self.proteger:
            respuesta = ocultar(respuesta)
        total = round(time.perf_counter() - inicio - self.espera_humana, 2)
        en_modelo = round(sum(l["segundos"] for l in llamadas), 2)
        self.bitacora.anotar("respuesta", skill=skill, herramientas=self.usadas, segundos=total, segundos_modelo=en_modelo,
                             texto=respuesta[:300])
        return {"respuesta": respuesta, "skill": skill, "datos": datos, "herramientas": self.usadas, "segundos": total,
                "segundos_modelo": en_modelo, "tokens_por_segundo": llamadas[-1]["tokens_por_segundo"] if llamadas else 0, "archivo": self.archivo}
