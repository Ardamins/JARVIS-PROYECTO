# core/brain.py
import json
import os
from pathlib import Path
from openai import OpenAI

class Cerebro:
    def __init__(self, config_path="config/settings.json", personality_path="config/personality.json"):
        base = Path(__file__).parent.parent
        with open(base / config_path, "r", encoding="utf-8") as f:
            self.settings = json.load(f)
        with open(base / personality_path, "r", encoding="utf-8") as f:
            self.personality = json.load(f)
        self._base = base  # lo guardamos para memoria

        api_key = self.settings["api"].get("api_key") or os.getenv("GROQ_API_KEY")
        if not api_key or api_key == "PEGA_TU_CLAVE_AQUI":
            raise ValueError("Falta la API key. Ponla en config/settings.json o en la variable GROQ_API_KEY")

        self.client = OpenAI(
            base_url=self.settings["api"]["base_url"],
            api_key=api_key
        )
        self.modelo = self.settings["api"]["modelo"]
        self.historial = [
            {"role": "system", "content": self.personality["system_prompt"]}
        ]

    def pensar(self, mensaje_usuario: str) -> str:
        """Envía el mensaje a la IA y devuelve la respuesta en texto."""
        self.historial.append({"role": "user", "content": mensaje_usuario})

        if len(self.historial) > 11:
            self.historial = [self.historial[0]] + self.historial[-10:]

        try:
            respuesta = self.client.chat.completions.create(
                model=self.modelo,
                messages=self.historial,
                max_tokens=self.settings["api"]["max_tokens"],
                temperature=self.settings["api"]["temperatura"]
            )
            texto = respuesta.choices[0].message.content
            self.historial.append({"role": "assistant", "content": texto})
            return texto
        except Exception as e:
            return f"[Error de conexión: {e}]"

    def reiniciar_contexto(self):
        """Borra el historial de conversación (mantiene la personalidad)."""
        self.historial = [self.historial[0]]

    # ---------- NUEVO: estado sugerido para el avatar ----------
    def estado_sugerido(self, respuesta: str) -> str:
        """Sugiere un estado del avatar según el contenido de la respuesta."""
        r = respuesta.lower()
        if any(p in r for p in ["lo siento", "error", "no puedo", "fallo", "no entendí"]):
            return "asustada"
        if any(p in r for p in ["jaja", "gracioso", "divertido", "😄", "🌸", "✨"]):
            return "coqueta"
        if any(p in r for p in ["te quiero", "cariño", "bonito", "❤", "abrazo"]):
            return "sonrojada"
        return "idle"

    # ---------- NUEVO: memoria persistente ----------
    def guardar_memoria(self, ruta="config/memoria.json"):
        """Guarda el historial (sin el system prompt) en disco."""
        try:
            with open(self._base / ruta, "w", encoding="utf-8") as f:
                json.dump(self.historial[1:], f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[Memoria] No se pudo guardar: {e}")

    def cargar_memoria(self, ruta="config/memoria.json"):
        """Carga el historial guardado, si existe."""
        archivo = self._base / ruta
        if not archivo.exists():
            return
        try:
            with open(archivo, "r", encoding="utf-8") as f:
                guardado = json.load(f)
            # Mantener el system prompt al inicio
            self.historial = [self.historial[0]] + guardado[-20:]  # últimos 20 para no inflar
        except Exception as e:
            print(f"[Memoria] No se pudo cargar: {e}")