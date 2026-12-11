# ui/main_window.py
import sys
import signal
from pathlib import Path

from PySide6.QtWidgets import QApplication, QMainWindow, QLabel
from PySide6.QtGui import QPixmap, QShortcut, QKeySequence
from PySide6.QtCore import Qt, QTimer, Signal


class AvatarWindow(QMainWindow):
    estado_cambiado = Signal(str)
    hablar_iniciado = Signal()
    hablar_terminado = Signal()

    # Mapas de estado -> archivo
    IMAGENES_ESTADO = {
        "idle": "alya.png",
        "escuchando": "alya_escuchando.png",
        "pensando": "alya_pensando.png",
        "hablando": "alya_hablando1.png",  # se sobreescribe con la animación
        # extras que puedes activar manualmente
        "asustada": "alya_asustada.png",
        "coqueta": "alya_coqueta.png",
        "sonrojada": "alya_sonrojada.png",
    }

    # Secuencia de boca al hablar (ciclo)
    SECUENCIA_HABLA = [
        "alya_hablando1.png",
        "alya_hablando2.png",
        "alya_hablando3.png",
        "alya_hablando4.png",
        "alya.png",  # boca cerrada entre sílabas
    ]

    def __init__(self, base_dir=None):
        super().__init__()

        self.base_dir = Path(base_dir) if base_dir else Path(__file__).parent
        self.estado_actual = "idle"

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        self.label = QLabel(self)
        self.label.setScaledContents(True)
        self.label.resize(300, 400)
        self.resize(300, 400)

        self.cambiar_estado("idle")

        screen = QApplication.primaryScreen().geometry()
        self.move(screen.width() - 350, screen.height() - 450)

        QShortcut(QKeySequence(Qt.Key.Key_Escape), self, self.close)

        # Animación de boca
        self._timer_boca = QTimer(self)
        self._timer_boca.timeout.connect(self._siguiente_frame_habla)
        self._indice_habla = 0

        # Conexión de señales
        self.estado_cambiado.connect(self.cambiar_estado)
        self.hablar_iniciado.connect(self.empezar_hablar)
        self.hablar_terminado.connect(self.parar_hablar)

    def _cargar_pixmap(self, nombre_archivo: str):
        ruta = self.base_dir / nombre_archivo
        pixmap = QPixmap(str(ruta))
        return pixmap if not pixmap.isNull() else None

    def cambiar_estado(self, estado: str):
        self.estado_actual = estado
        archivo = self.IMAGENES_ESTADO.get(estado, "alya.png")
        pixmap = self._cargar_pixmap(archivo)
        if pixmap is None and estado != "idle":
            pixmap = self._cargar_pixmap("alya.png")
        if pixmap is None:
            self.label.setText("Alya")
            self.label.setStyleSheet("color: white; font-size: 24px;")
            return
        self.label.setPixmap(pixmap)

    def empezar_hablar(self):
        self.estado_actual = "hablando"
        self._indice_habla = 0
        self._timer_boca.start(120)  # cambia frame cada 120 ms

    def parar_hablar(self):
        self._timer_boca.stop()
        self.cambiar_estado("idle")

    def _siguiente_frame_habla(self):
        archivo = self.SECUENCIA_HABLA[self._indice_habla % len(self.SECUENCIA_HABLA)]
        pixmap = self._cargar_pixmap(archivo)
        if pixmap:
            self.label.setPixmap(pixmap)
        self._indice_habla += 1

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if hasattr(self, "_drag_pos") and event.buttons() & Qt.MouseButton.LeftButton:
            delta = event.globalPosition().toPoint() - self._drag_pos
            self.move(self.pos() + delta)
            self._drag_pos = event.globalPosition().toPoint()


if __name__ == "__main__":
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    app = QApplication(sys.argv)
    window = AvatarWindow()
    window.show()
    sys.exit(app.exec())