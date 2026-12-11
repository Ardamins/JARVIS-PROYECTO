# main.py
import sys
import signal
import threading
import random

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer

from core.brain import Cerebro
from core.command_parser import ParserComandos
from system.controller import ControladorPC
from voice.tts import VozTTS
from voice.stt import VozSTT
from ui.main_window import AvatarWindow


def main():
    print("Iniciando sistema...")
    try:
        yui = Cerebro()
        yui.cargar_memoria()
        ctrl = ControladorPC()
        parser = ParserComandos(ctrl)
        tts = VozTTS()
    except Exception as e:
        print(f"Error al iniciar: {e}")
        return

    app = QApplication(sys.argv)
    avatar = AvatarWindow()
    avatar.show()

    stt = None
    def obtener_stt():
        nonlocal stt
        if stt is None:
            print("[STT] Cargando modelo (primera vez)...")
            stt = VozSTT()
        return stt

    def hablar(texto):
        avatar.hablar_iniciado.emit()
        tts.hablar(texto)
        avatar.hablar_terminado.emit()

    def bucle_asistente():
        saludo = yui.personality['saludo_inicial']
        print(saludo)
        hablar(saludo)

        while True:
            try:
                comando = input("\n[Enter para hablar, 'q' para salir] ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                break
            if comando == 'q':
                despedida = yui.personality['frases_despedida'][0]
                print(despedida)
                hablar(despedida)
                break

            avatar.estado_cambiado.emit("escuchando")
            entrada = obtener_stt().escuchar(5)

            if not entrada:
                avatar.estado_cambiado.emit("idle")
                print("[STT] No se detectó voz. Intenta de nuevo.")
                continue

            print(f"Tú (voz): {entrada}")

            if entrada.lower().strip() in ("salir", "exit", "quit", "q"):
                despedida = yui.personality['frases_despedida'][0]
                print(despedida)
                hablar(despedida)
                break

            respuesta_ctrl, tipo = parser.procesar(entrada)
            if tipo == "accion":
                hablar(respuesta_ctrl)
                avatar.estado_cambiado.emit("idle")
                continue

            avatar.estado_cambiado.emit("pensando")
            respuesta = yui.pensar(entrada)
            print(f"{yui.personality['name']}: {respuesta}")

            estado = yui.estado_sugerido(respuesta)
            avatar.estado_cambiado.emit(estado)
            hablar(respuesta)
            avatar.estado_cambiado.emit("idle")

    hilo = threading.Thread(target=bucle_asistente, daemon=True)
    hilo.start()

    app.aboutToQuit.connect(lambda: yui.guardar_memoria())

    signal.signal(signal.SIGINT, signal.SIG_DFL)
    timer = QTimer()
    timer.timeout.connect(lambda: None)
    timer.start(100)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()