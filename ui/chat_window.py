# ui/chat_window.py
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit,
    QLineEdit, QPushButton, QLabel, QFrame
)
from PySide6.QtCore import Signal, Qt, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QFont


QSS_CHAT = """
QWidget {
    background-color: #1A0E12;   /* carmesí muy oscuro */
    color: #FFFFFF;
    font-family: 'Segoe UI', 'Poppins', 'Inter', sans-serif;
    font-size: 13px;
}

QFrame#cabecera {
    background-color: #2A151B;
    border-radius: 14px;
    border: 1px solid #B65A6A;
}

QLabel#titulo {
    color: #FFFFFF;
    font-size: 16px;
    font-weight: 700;
    padding: 10px;
    letter-spacing: 1px;
}

QTextEdit#historial {
    background-color: #2A151B;
    color: #FFFFFF;
    border: 2px solid #B65A6A;
    border-radius: 16px;
    padding: 10px;
    selection-background-color: #B65A6A;
}
QTextEdit#historial QScrollBar:vertical {
    background: #1A0E12;
    width: 10px;
    border-radius: 5px;
}
QTextEdit#historial QScrollBar::handle:vertical {
    background: #B65A6A;
    border-radius: 5px;
    min-height: 20px;
}

QLineEdit#entrada {
    background-color: #2A151B;
    color: #FFFFFF;
    border: 2px solid #6A6A6A;
    border-radius: 18px;
    padding: 8px 14px;
    font-size: 13px;
    selection-background-color: #B65A6A;
}
QLineEdit#entrada:focus {
    border: 2px solid #B65A6A;
}

QPushButton {
    background-color: #B65A6A;
    color: #FFFFFF;
    border: none;
    border-radius: 18px;
    padding: 8px 16px;
    font-weight: 700;
    font-size: 13px;
}
QPushButton:hover {
    background-color: #D07080;
}
QPushButton:pressed {
    background-color: #803842;
}

QPushButton#icono {
    background-color: #2A151B;
    color: #FFFFFF;
    border: 2px solid #B65A6A;
    border-radius: 18px;
    padding: 6px 10px;
    font-size: 15px;
}
QPushButton#icono:hover {
    background-color: #B65A6A;
}
QPushButton#icono:pressed {
    background-color: #803842;
}
"""


class ChatWindow(QWidget):
    mensaje_enviado = Signal(str)
    voz_solicitada = Signal()
    configuracion_solicitada = Signal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Yui — Chat")
        self.resize(480, 600)
        self.setStyleSheet(QSS_CHAT)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        # Cabecera
        self.cabecera = QFrame()
        self.cabecera.setObjectName("cabecera")
        cab_layout = QVBoxLayout(self.cabecera)
        cab_layout.setContentsMargins(10, 6, 10, 6)
        cab_layout.setSpacing(4)

        self.titulo = QLabel("✦  Conversación con Yui  ✦")
        self.titulo.setObjectName("titulo")
        self.titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cab_layout.addWidget(self.titulo)

        layout.addWidget(self.cabecera)

        # Animación de opacidad de la cabecera
        self._anim = QPropertyAnimation(self.cabecera, b"windowOpacity")
        self._anim.setDuration(900)
        self._anim.setStartValue(0.5)
        self._anim.setEndValue(1.0)
        self._anim.setEasingCurve(QEasingCurve.Type.InOutSine)
        self._anim.start()

        # Historial
        self.historial = QTextEdit()
        self.historial.setObjectName("historial")
        self.historial.setReadOnly(True)
        layout.addWidget(self.historial)

        # Fila de entrada
        fila = QHBoxLayout()
        fila.setSpacing(8)

        self.entrada = QLineEdit()
        self.entrada.setObjectName("entrada")
        self.entrada.setPlaceholderText("Escribe un mensaje…")
        self.entrada.returnPressed.connect(self._enviar_texto)
        fila.addWidget(self.entrada, 1)

        self.boton_enviar = QPushButton("Enviar")
        self.boton_enviar.clicked.connect(self._enviar_texto)
        fila.addWidget(self.boton_enviar)

        self.boton_voz = QPushButton("🎤")
        self.boton_voz.setObjectName("icono")
        self.boton_voz.setToolTip("Hablar por micrófono")
        self.boton_voz.clicked.connect(self.voz_solicitada.emit)
        fila.addWidget(self.boton_voz)

        self.boton_config = QPushButton("⚙")
        self.boton_config.setObjectName("icono")
        self.boton_config.setToolTip("Configuración")
        self.boton_config.clicked.connect(self.configuracion_solicitada.emit)
        fila.addWidget(self.boton_config)

        layout.addLayout(fila)

    def _enviar_texto(self):
        texto = self.entrada.text().strip()
        if not texto:
            return
        self.entrada.clear()
        self.agregar_mensaje("Tú", texto)
        self.mensaje_enviado.emit(texto)

    def agregar_mensaje(self, autor: str, texto: str):
        if autor == "Tú":
            color = "#D07080"
            icono = "🫵"
        else:
            color = "#B65A6A"
            icono = "💠"
        self.historial.append(
            f'<p style="margin:6px 0; font-size:13px;">'
            f'<b style="color:{color};">{icono} {autor}:</b> '
            f'<span style="color:#FFFFFF;">{texto}</span></p>'
        )
        self.historial.verticalScrollBar().setValue(
            self.historial.verticalScrollBar().maximum()
        )