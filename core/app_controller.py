# core/app_controller.py
from PySide6.QtCore import QObject, Signal

from core.brain import Cerebro
from core.command_parser import ParserComandos
from system.controller import ControladorPC
from voice.tts import VozTTS
from voice.stt import VozSTT


class AppController(QObject):
    respuesta_lista = Signal(str)       # texto que Yui responde
    estado_cambiado = Signal(str)       # para el avatar
    hablar_iniciado = Signal()
    hablar_terminado = Signal()
    error = Signal(str)

    def __init__(self):
        super().__init__()
        self.yui = Cerebro()
        self.yui.cargar_memoria()
        self.parser = ParserComandos(ControladorPC())
        self.tts = VozTTS()
        self._stt = None

    def _obtener_stt(self):
        if self._stt is None:
            self._stt = VozSTT()
        return self._stt

    def procesar_texto(self, texto: str):
        """Procesa un mensaje escrito o dictado."""
        if not texto.strip():
            return
        try:
            respuesta_ctrl, tipo = self.parser.procesar(texto)
            if tipo == "accion":
                self._responder(respuesta_ctrl)
                return

            self.estado_cambiado.emit("pensando")
            respuesta = self.yui.pensar(texto)
            self._responder(respuesta)
        except Exception as e:
            self.error.emit(str(e))

    def procesar_voz(self, segundos=5):
        """Graba, transcribe y procesa."""
        self.estado_cambiado.emit("escuchando")
        texto = self._obtener_stt().escuchar(segundos)
        if not texto:
            self.estado_cambiado.emit("idle")
            return
        self.procesar_texto(texto)

    def _responder(self, texto: str):
        self.respuesta_lista.emit(texto)
        estado = self.yui.estado_sugerido(texto)
        self.estado_cambiado.emit(estado)
        self.hablar_iniciado.emit()
        self.tts.hablar(texto)
        self.hablar_terminado.emit()
        self.estado_cambiado.emit("idle")

    def guardar(self):
        self.yui.guardar_memoria()