# voice/tts.py (Fish Audio - gratuito)
import json
import os
import tempfile
from pathlib import Path

from fishaudio import FishAudio
from fishaudio.utils import save

try:
    from playsound import playsound
except ImportError:
    playsound = None


class VozTTS:
    def __init__(self, config_path="config/settings.json"):
        base = Path(__file__).parent.parent
        with open(base / config_path, "r", encoding="utf-8") as f:
            settings = json.load(f)
        voz_cfg = settings.get("voz", {})

        api_key = os.getenv("FISH_API_KEY") or voz_cfg.get("fish_api_key", "")
        if not api_key:
            raise ValueError("Falta la API Key de Fish Audio. Ponla en settings.json (voz.fish_api_key).")

        self.client = FishAudio(api_key=api_key)
        self.modelo = "s2.1-pro-free"  # Modelo gratuito # Modelo gratuito
        # ID de una voz femenina en español (puedes cambiarlo)
        self.reference_id = voz_cfg.get("fish_voz_id", None)
        self.speed = float(voz_cfg.get("velocidad_tts", 1.0))

    def hablar(self, texto: str):
        if not texto or not texto.strip():
            return
        if playsound is None:
            print("[TTS] Error: falta 'playsound'. Instala con: pip install playsound==1.2.2")
            return

        mp3_path = None
        try:
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
                mp3_path = tmp.name

            # Generar audio (gratis con s3-pro-free)
            audio = self.client.tts.convert(
                text=texto,
                model=self.modelo,
                reference_id=self.reference_id,
                speed=self.speed,
            )
            save(audio, mp3_path)
            playsound(mp3_path)
        except Exception as e:
            print(f"[TTS] Error: {e}")
        finally:
            if mp3_path and os.path.exists(mp3_path):
                os.unlink(mp3_path)