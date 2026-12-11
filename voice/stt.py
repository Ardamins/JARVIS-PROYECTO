# voice/stt.py
import sounddevice as sd
import numpy as np
from faster_whisper import WhisperModel
import json
from pathlib import Path

class VozSTT:
    def __init__(self, config_path="config/settings.json"):
        base = Path(__file__).parent.parent
        with open(base / config_path, "r", encoding="utf-8") as f:
            settings = json.load(f)
        voz_cfg = settings.get("voz", {})
        
        # Modelo "base" es un buen equilibrio para CPU
        modelo_size = voz_cfg.get("stt_modelo", "base")
        print(f"[STT] Cargando modelo '{modelo_size}'... (la primera vez puede tardar)")
        self.model = WhisperModel(modelo_size, device="cpu", compute_type="int8")
        self.sample_rate = 16000  # Whisper espera 16kHz

    def escuchar(self, duracion_segundos=5):
        """Graba audio del micrófono y devuelve el texto transcrito."""
        print(f"[STT] Escuchando por {duracion_segundos} segundos...")
        try:
            # Grabar audio
            grabacion = sd.rec(
                int(duracion_segundos * self.sample_rate),
                samplerate=self.sample_rate,
                channels=1,
                dtype='float32'
            )
            sd.wait()  # Esperar a que termine la grabación
            
            # Convertir a formato que faster-whisper entiende (numpy array 1D)
            audio = grabacion.flatten()
            
            # Transcribir
            segments, info = self.model.transcribe(audio, beam_size=5, language="es")
            texto = "".join([segment.text for segment in segments]).strip()
            
            if texto:
                print(f"[STT] Tú: {texto}")
            return texto
            
        except Exception as e:
            print(f"[STT] Error: {e}")
            return ""