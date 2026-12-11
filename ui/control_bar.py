# ui/control_bar.py
from PySide6.QtWidgets import QWidget, QHBoxLayout, QPushButton
from PySide6.QtCore import Qt, Signal


QSS_BARRA = """
QWidget {
    background-color: transparent;
}

QPushButton {
    background-color: #1A0E12;
    color: #FFFFFF;
    border: 2px solid #B65A6A;
    border-radius: 18px;
    padding: 6px 16px;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.5px;
}
QPushButton:hover {
    background-color: #B65A6A;
    color: #FFFFFF;
}
QPushButton:pressed {
    background-color: #803842;
}
"""


class ControlBar(QWidget):
    chat_solicitado = Signal()
    configuracion_solicitada = Signal()

    def __init__(self):
        super().__init__()
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setStyleSheet(QSS_BARRA)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(8)

        self.boton_chat = QPushButton("💬  Chat")
        self.boton_chat.setToolTip("Abrir chat")
        self.boton_chat.clicked.connect(self.chat_solicitado.emit)
        layout.addWidget(self.boton_chat)

        self.boton_config = QPushButton("⚙  Config")
        self.boton_config.setToolTip("Abrir configuración")
        self.boton_config.clicked.connect(self.configuracion_solicitada.emit)
        layout.addWidget(self.boton_config)

    def colocar_junto_a(self, ventana_avatar):
        geo = ventana_avatar.frameGeometry()
        self.adjustSize()
        x = geo.x() + (geo.width() - self.width()) // 2
        y = geo.y() - self.height() - 8
        self.move(x, y)