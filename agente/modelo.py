"""El modelo vive DENTRO de este programa (OpenVINO GenAI): no hay servidor, ni puerto, ni copia en la nube."""
import json
import time

import openvino as ov
import openvino_genai as genai

from .politica import RAIZ


class Modelo:
    def __init__(self, politica):
        self.ruta, self.dispositivo = politica.ruta_modelo(), politica.dispositivo
        if not (self.ruta / "openvino_model.xml").exists():
            raise SystemExit(f"🔴 No encuentro el modelo en {self.ruta}\n   Sigue el paso «Descargar el modelo» del README.")
        nucleo = ov.Core()
        disponibles = nucleo.available_devices
        if not any(d.split(".")[0] == self.dispositivo for d in disponibles):
            raise SystemExit(f"🔴 Esta máquina no tiene {self.dispositivo}. OpenVINO encontró: {', '.join(disponibles)}.\n"
                             "   Cambia «dispositivo» en politica/ajustable.json.")
        self.nombre_dispositivo = nucleo.get_property(self.dispositivo, "FULL_DEVICE_NAME")
        t = time.perf_counter()
        # En GPU y NPU se guarda el modelo ya compilado: el primer arranque tarda más y los siguientes menos.
        cache = {} if self.dispositivo == "CPU" else {"CACHE_DIR": str(RAIZ / "salidas" / "cache")}
        self.tuberia = genai.LLMPipeline(str(self.ruta), self.dispositivo, **cache)
        self.segundos_de_carga = time.perf_counter() - t
        self.max_tokens = politica.max_tokens
        self.ultimo = {}

    def pedir_json(self, sistema, usuario, esquema):
        """Una pregunta al modelo. La salida está obligada a cumplir el esquema: el modelo no puede contestar otra cosa."""
        c = genai.GenerationConfig()
        c.max_new_tokens, c.do_sample = self.max_tokens, False              # sin azar: mismo mensaje, misma respuesta
        s = genai.StructuredOutputConfig()
        s.json_schema = json.dumps(esquema, ensure_ascii=False)
        c.structured_output_config = s
        chat = genai.ChatHistory([{"role": "system", "content": sistema}, {"role": "user", "content": usuario}])
        t = time.perf_counter()
        r = self.tuberia.generate(chat, c)
        self.ultimo = {"segundos": round(time.perf_counter() - t, 2), "tokens_entrada": r.perf_metrics.get_num_input_tokens(),
                       "tokens_salida": r.perf_metrics.get_num_generated_tokens(),
                       "tokens_por_segundo": round(r.perf_metrics.get_throughput().mean, 1)}
        try:
            return json.loads(r.texts[0])
        except json.JSONDecodeError:                                        # se acabaron los tokens a media respuesta
            return None
