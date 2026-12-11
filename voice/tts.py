# voice/tts.py
import json
import os
import wave
import winsound
import tempfile
from pathlib import Path

from piper_tts import PiperVoice, SynthesisConfig


class VozTTS:
    def __init__(self, config_path="config/settings.json"):
        base = Path(__file__).parent.parent
        with open(base / config_path, "r", encoding="utf-8") as f:
            settings = json.load(f)
        voz_cfg = settings.get("voz", {})
        self.modelo = base / voz_cfg.get("tts_modelo", "voice/modelos/es_ES-sharvard-medium.onnx")

        if not self.modelo.exists():
            raise FileNotFoundError(f"No encuentro el modelo TTS en {self.modelo}")

        # Cargar el modelo una sola vez (más eficiente que cargarlo en cada llamada)
        self.voice = PiperVoice.load(str(self.modelo))

        # Voz femenina (speaker 1 en es_ES-sharvard-medium)
        self.speaker_id = 1

    def hablar(self, texto: str):
        """Genera audio con Piper y lo reproduce."""
        if not texto or not texto.strip():
            return

        wav_path = None
        try:
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                wav_path = tmp.name

            with wave.open(wav_path, "wb") as wav_file:
                config = SynthesisConfig(speaker_id=self.speaker_id)
                self.voice.synthesize_wav(texto, wav_file, syn_config=config)

            winsound.PlaySound(wav_path, winsound.SND_FILENAME)
        except Exception as e:
            print(f"[TTS] Error: {e}")
        finally:
            if wav_path and os.path.exists(wav_path):
                os.unlink(wav_path)