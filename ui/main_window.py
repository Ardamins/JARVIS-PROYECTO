# ui/main_window.py
import sys
import signal
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QLabel, QFrame, QVBoxLayout
)
from PySide6.QtGui import QPixmap, QShortcut, QKeySequence
from PySide6.QtCore import Qt, QTimer, Signal


class AvatarWindow(QMainWindow):
    estado_cambiado = Signal(str)
    hablar_iniciado = Signal()
    hablar_terminado = Signal()
    configuracion_solicitada = Signal()

    IMAGENES_ESTADO = {
        "idle": "alya.png",
        "escuchando": "alya_escuchando.png",
        "pensando": "alya_pensando.png",
        "hablando": "alya_hablando1.png",
        "asustada": "alya_asustada.png",
        "coqueta": "alya_coqueta.png",
        "sonrojada": "alya_sonrojada.png",
    }

    SECUENCIA_HABLA = [
        "alya_hablando1.png",
        "alya_hablando2.png",
        "alya_hablando3.png",
        "alya_hablando4.png",
        "alya.png",
    ]

    ALTO_BURBUJA = 100
    ALTO_AVATAR = 400
    ANCHO = 300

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

        alto_total = self.ALTO_BURBUJA + self.ALTO_AVATAR
        self.resize(self.ANCHO, alto_total)

        # --- Burbuja ---
        self.burbuja = QFrame(self)
        self._borde_parpadeo = False
        self._aplicar_estilo_burbuja()

        # Timer para el parpadeo del borde (no arranca hasta que se muestra)
        self._timer_borde = QTimer(self)
        self._timer_borde.timeout.connect(self._parpadear_borde)

        burbuja_layout = QVBoxLayout(self.burbuja)
        burbuja_layout.setContentsMargins(10, 8, 10, 8)
        self.texto_burbuja = QLabel("")
        self.texto_burbuja.setWordWrap(True)
        self.texto_burbuja.setAlignment(
            Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft
        )
        burbuja_layout.addWidget(self.texto_burbuja)
        self.burbuja.setGeometry(0, 0, self.ANCHO, self.ALTO_BURBUJA)
        self.burbuja.hide()

        # Timer para auto-ocultar la burbuja
        self._timer_burbuja = QTimer(self)
        self._timer_burbuja.setSingleShot(True)
        self._timer_burbuja.timeout.connect(self.ocultar_burbuja)

        # --- Avatar ---
        self.label = QLabel(self)
        self.label.setScaledContents(True)
        self.label.setGeometry(0, self.ALTO_BURBUJA, self.ANCHO, self.ALTO_AVATAR)

        self.cambiar_estado("idle")

        screen = QApplication.primaryScreen().geometry()
        self.move(screen.width() - self.ANCHO - 50, screen.height() - alto_total - 50)

        QShortcut(QKeySequence(Qt.Key.Key_Escape), self, self.close)

        self._timer_boca = QTimer(self)
        self._timer_boca.timeout.connect(self._siguiente_frame_habla)
        self._indice_habla = 0

        self.estado_cambiado.connect(self.cambiar_estado)
        self.hablar_iniciado.connect(self.empezar_hablar)
        self.hablar_terminado.connect(self.parar_hablar)

    # ---------- Burbuja ----------
    def _aplicar_estilo_burbuja(self):
        if self._borde_parpadeo:
            borde = "#D07080"   # rosa claro (parpadeo)
        else:
            borde = "#B65A6A"   # rosa carmesí
        self.burbuja.setStyleSheet(f"""
            QFrame {{
                background-color: rgba(26, 14, 18, 235);
                border: 2px solid {borde};
                border-radius: 14px;
            }}
        """)
        if hasattr(self, "texto_burbuja"):
            self.texto_burbuja.setStyleSheet(
                "color: #FFFFFF; font-size: 12px; font-weight: 500;"
            )

    def _parpadear_borde(self):
        self._borde_parpadeo = not self._borde_parpadeo
        self._aplicar_estilo_burbuja()

    def mostrar_burbuja(self, texto: str, duracion_ms: int = 0):
        if not texto:
            return
        self.texto_burbuja.setText(
            texto[:250] + ("…" if len(texto) > 250 else "")
        )
        self.burbuja.setGeometry(0, 0, self.width(), self.ALTO_BURBUJA)
        self.burbuja.show()
        self.burbuja.raise_()
        self._timer_borde.start(700)
        if duracion_ms > 0:
            self._timer_burbuja.start(duracion_ms)

    def ocultar_burbuja(self):
        self.burbuja.hide()
        self._timer_borde.stop()
        if self._timer_burbuja.isActive():
            self._timer_burbuja.stop()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.burbuja.setGeometry(0, 0, self.width(), self.ALTO_BURBUJA)
        self.label.setGeometry(
            0, self.ALTO_BURBUJA, self.width(), self.height() - self.ALTO_BURBUJA
        )

    # ---------- Estados ----------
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
        self._timer_boca.start(120)

    def parar_hablar(self):
        self._timer_boca.stop()
        self.cambiar_estado("idle")

    def _siguiente_frame_habla(self):
        archivo = self.SECUENCIA_HABLA[self._indice_habla % len(self.SECUENCIA_HABLA)]
        pixmap = self._cargar_pixmap(archivo)
        if pixmap:
            self.label.setPixmap(pixmap)
        self._indice_habla += 1

    # ---------- Arrastrar ----------
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if hasattr(self, "_drag_pos") and event.buttons() & Qt.MouseButton.LeftButton:
            delta = event.globalPosition().toPoint() - self._drag_pos
            self.move(self.pos() + delta)
            self._drag_pos = event.globalPosition().toPoint()

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.configuracion_solicitada.emit()


if __name__ == "__main__":
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    app = QApplication(sys.argv)
    window = AvatarWindow()
    window.show()
    sys.exit(app.exec())