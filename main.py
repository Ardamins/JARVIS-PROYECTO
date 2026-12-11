# main.py
import sys
import signal
import threading

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer, QObject, Signal

from core.brain import Cerebro
from core.command_parser import ParserComandos
from system.controller import ControladorPC
from voice.tts import VozTTS
from voice.stt import VozSTT
from ui.main_window import AvatarWindow
from ui.chat_window import ChatWindow
from ui.config_window import ConfigWindow
from ui.control_bar import ControlBar


class AppController(QObject):
    respuesta_lista = Signal(str)
    estado_cambiado = Signal(str)
    hablar_iniciado = Signal()
    hablar_terminado = Signal()

    def __init__(self):
        super().__init__()
        self.yui = Cerebro()
        self.yui.cargar_memoria()
        self.parser = ParserComandos(ControladorPC())
        self.tts = VozTTS()
        self._stt = None
        self._lock_habla = threading.Lock()

    def _obtener_stt(self):
        if self._stt is None:
            print("[STT] Cargando modelo (primera vez)...")
            self._stt = VozSTT()
        return self._stt

    def _hablar(self, texto: str):
        with self._lock_habla:
            self.respuesta_lista.emit(texto)
            self.estado_cambiado.emit(self.yui.estado_sugerido(texto))
            self.hablar_iniciado.emit()
            self.tts.hablar(texto)
            self.hablar_terminado.emit()
            self.estado_cambiado.emit("idle")

    def procesar_texto(self, texto: str):
        if not texto.strip():
            return
        threading.Thread(target=self._procesar_texto_hilo, args=(texto,), daemon=True).start()

    def _procesar_texto_hilo(self, texto: str):
        try:
            respuesta_ctrl, tipo = self.parser.procesar(texto)
            if tipo == "accion":
                self._hablar(respuesta_ctrl)
                return
            self.estado_cambiado.emit("pensando")
            respuesta = self.yui.pensar(texto)
            self._hablar(respuesta)
        except Exception as e:
            self._hablar(f"[Error: {e}]")

    def procesar_voz(self):
        threading.Thread(target=self._procesar_voz_hilo, daemon=True).start()

    def _procesar_voz_hilo(self):
        try:
            self.estado_cambiado.emit("escuchando")
            texto = self._obtener_stt().escuchar(5)
            if not texto:
                self.estado_cambiado.emit("idle")
                self.respuesta_lista.emit("(No se detectó voz)")
                return
            self.respuesta_lista.emit(f"🎤 {texto}")
            self._procesar_texto_hilo(texto)
        except Exception as e:
            self._hablar(f"[Error STT: {e}]")

    def guardar(self):
        try:
            self.yui.guardar_memoria()
        except Exception:
            pass


def main():
    print("Iniciando sistema...")

    app = QApplication(sys.argv)
    # Clave: no cerrar la app al cerrar una ventana secundaria
    app.setQuitOnLastWindowClosed(False)

    controlador = AppController()

    avatar = AvatarWindow()
    chat = ChatWindow()
    config = ConfigWindow()
    barra = ControlBar()

    # Posicionar la barra encima del avatar
    barra.colocar_junto_a(avatar)

    # Señales del chat
    chat.mensaje_enviado.connect(controlador.procesar_texto)
    chat.voz_solicitada.connect(controlador.procesar_voz)
    chat.configuracion_solicitada.connect(config.show)

    # Señales de la barra
    barra.chat_solicitado.connect(chat.show)
    barra.configuracion_solicitada.connect(config.show)

    # Señales del controlador a la UI
    controlador.respuesta_lista.connect(lambda t: chat.agregar_mensaje("Yui", t))
    controlador.respuesta_lista.connect(avatar.mostrar_burbuja)
    controlador.estado_cambiado.connect(avatar.estado_cambiado.emit)
    controlador.hablar_iniciado.connect(avatar.hablar_iniciado.emit)
    controlador.hablar_terminado.connect(avatar.hablar_terminado.emit)

    # Doble clic en Alya -> configuración
    avatar.configuracion_solicitada.connect(config.show)

    # Mostrar todo
    avatar.show()
    barra.show()
    # El chat lo abres desde la barra o con doble clic en Alya
    # chat.show()

    # Saludo inicial en hilo aparte
    def saludo_inicial():
        saludo = controlador.yui.personality['saludo_inicial']
        print(saludo)
        controlador.respuesta_lista.emit(saludo)
        controlador.hablar_iniciado.emit()
        controlador.tts.hablar(saludo)
        controlador.hablar_terminado.emit()

    threading.Thread(target=saludo_inicial, daemon=True).start()

    # Cierre limpio
    def cerrar_todo(*_):
        print("\n[Salida] Cerrando Yui...")
        controlador.guardar()
        app.quit()

    app.aboutToQuit.connect(controlador.guardar)
    signal.signal(signal.SIGINT, cerrar_todo)

    timer = QTimer()
    timer.timeout.connect(lambda: None)
    timer.start(100)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()