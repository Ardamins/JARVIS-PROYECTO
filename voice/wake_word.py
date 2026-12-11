# voice/wake_word.py
import openwakeword
from openwakeword.model import Model
import sounddevice as sd
import numpy as np


class DetectorWakeWord:
    def __init__(self, umbral=0.35):
        # Descargar modelos si no existen (solo la primera vez)
        openwakeword.utils.download_models()

        # Cargar solo el modelo "hey_jarvis"
        self.modelo = Model(wakeword_models=["hey_jarvis"])
        self.umbral = umbral
        self.sample_rate = 16000
        self.frame_length = 1280  # 80ms a 16kHz, tamaño recomendado por openWakeWord

    def esperar_palabra(self):
        """Bucle bloqueante que escucha hasta detectar 'Hey Jarvis'."""
        print("[WakeWord] Esperando 'Hey Jarvis'... (Ctrl+C para salir)")

        try:
            with sd.InputStream(
                samplerate=self.sample_rate,
                channels=1,
                dtype='int16',
                blocksize=self.frame_length
            ) as stream:
                while True:
                    frame, overflowed = stream.read(self.frame_length)
                    if overflowed:
                        print("[WakeWord] Aviso: overflow de audio (puede afectar la detección)")

                    # openWakeWord espera un array 1D
                    prediccion = self.modelo.predict(frame.flatten())
                    score = prediccion.get("hey_jarvis", 0.0)

                    # Diagnóstico: muestra el score cuando sube un poco
                    if score > 0.1:
                        print(f"[WakeWord] score: {score:.3f}")

                    if score > self.umbral:
                        print(f"[WakeWord] ¡Detectado! (confianza: {score:.2f})")
                        return True

        except KeyboardInterrupt:
            print("\n[WakeWord] Detenido por el usuario.")
            return False
        except Exception as e:
            print(f"[WakeWord] Error: {e}")
            return False