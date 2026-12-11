# ui/config_window.py
import json
from pathlib import Path

from PySide6.QtWidgets import (
    QWidget, QFormLayout, QLineEdit, QSpinBox, QDoubleSpinBox,
    QComboBox, QPushButton, QVBoxLayout, QLabel, QMessageBox, QFrame
)
from PySide6.QtCore import Signal, Qt, QPropertyAnimation, QEasingCurve


QSS_CONFIG = """
QWidget {
    background-color: #1A0E12;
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
    padding: 8px;
    letter-spacing: 1px;
}

QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {
    background-color: #2A151B;
    color: #FFFFFF;
    border: 2px solid #6A6A6A;
    border-radius: 12px;
    padding: 6px 10px;
    font-size: 13px;
    min-height: 22px;
    selection-background-color: #B65A6A;
}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {
    border: 2px solid #B65A6A;
}

QLabel#campo {
    color: #FFFFFF;
    font-weight: 600;
}

QPushButton#guardar {
    background-color: #B65A6A;
    color: #FFFFFF;
    border: none;
    border-radius: 16px;
    padding: 10px 18px;
    font-weight: 700;
    font-size: 14px;
}
QPushButton#guardar:hover {
    background-color: #D07080;
}
QPushButton#guardar:pressed {
    background-color: #803842;
}

QLabel#aviso {
    color: #B65A6A;
    font-size: 11px;
    font-style: italic;
}
"""


class ConfigWindow(QWidget):
    configuracion_guardada = Signal(dict)

    def __init__(self, settings_path="config/settings.json"):
        super().__init__()
        self.setWindowTitle("Yui — Configuración")
        self.resize(480, 560)
        self.setStyleSheet(QSS_CONFIG)

        self.settings_path = Path(__file__).parent.parent / settings_path
        with open(self.settings_path, "r", encoding="utf-8") as f:
            self.settings = json.load(f)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        # Cabecera
        self.cabecera = QFrame()
        self.cabecera.setObjectName("cabecera")
        cab_layout = QVBoxLayout(self.cabecera)
        cab_layout.setContentsMargins(10, 6, 10, 6)

        titulo = QLabel("⚙  Configuración de Yui")
        titulo.setObjectName("titulo")
        titulo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        cab_layout.addWidget(titulo)
        layout.addWidget(self.cabecera)

        # Animación fade-in
        self._anim = QPropertyAnimation(self.cabecera, b"windowOpacity")
        self._anim.setDuration(900)
        self._anim.setStartValue(0.5)
        self._anim.setEndValue(1.0)
        self._anim.setEasingCurve(QEasingCurve.Type.InOutSine)
        self._anim.start()

        # Formulario
        form = QFormLayout()
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        form.setFormAlignment(Qt.AlignmentFlag.AlignTop)
        form.setVerticalSpacing(10)

        self.api_key = QLineEdit(self.settings["api"].get("api_key", ""))
        self.api_key.setEchoMode(QLineEdit.EchoMode.Password)
        form.addRow(self._label("API key (Groq):"), self.api_key)

        self.modelo = QComboBox()
        self.modelo.addItems([
            "openai/gpt-oss-120b",
            "llama-3.1-8b-instant",
            "openai/gpt-oss-20b",
        ])
        actual = self.settings["api"].get("modelo", "")
        if actual in [self.modelo.itemText(i) for i in range(self.modelo.count())]:
            self.modelo.setCurrentText(actual)
        form.addRow(self._label("Modelo:"), self.modelo)

        self.temperatura = QDoubleSpinBox()
        self.temperatura.setRange(0.0, 1.5)
        self.temperatura.setSingleStep(0.1)
        self.temperatura.setValue(float(self.settings["api"].get("temperatura", 0.7)))
        form.addRow(self._label("Creatividad (0–1.5):"), self.temperatura)

        self.tamano_avatar = QSpinBox()
        self.tamano_avatar.setRange(150, 800)
        self.tamano_avatar.setSingleStep(10)
        self.tamano_avatar.setValue(int(self.settings.get("avatar", {}).get("tamano", 300)))
        form.addRow(self._label("Tamaño del avatar (px):"), self.tamano_avatar)

        self.volumen = QSpinBox()
        self.volumen.setRange(0, 100)
        self.volumen.setValue(int(self.settings.get("voz", {}).get("volumen", 100)))
        form.addRow(self._label("Volumen de voz (%):"), self.volumen)

        self.velocidad = QDoubleSpinBox()
        self.velocidad.setRange(0.5, 2.0)
        self.velocidad.setSingleStep(0.1)
        self.velocidad.setValue(float(self.settings["voz"].get("velocidad_tts", 1.0)))
        form.addRow(self._label("Velocidad de voz:"), self.velocidad)

        layout.addLayout(form)

        self.boton_guardar = QPushButton("💾  Guardar configuración")
        self.boton_guardar.setObjectName("guardar")
        self.boton_guardar.clicked.connect(self._guardar)
        layout.addWidget(self.boton_guardar)

        self.aviso = QLabel("Los cambios se aplican al reiniciar Yui.")
        self.aviso.setObjectName("aviso")
        self.aviso.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.aviso)

    def _label(self, texto: str) -> QLabel:
        lbl = QLabel(texto)
        lbl.setObjectName("campo")
        return lbl

    def _guardar(self):
        self.settings["api"]["api_key"] = self.api_key.text().strip()
        self.settings["api"]["modelo"] = self.modelo.currentText()
        self.settings["api"]["temperatura"] = self.temperatura.value()
        self.settings.setdefault("avatar", {})["tamano"] = self.tamano_avatar.value()
        self.settings.setdefault("voz", {})["volumen"] = self.volumen.value()
        self.settings["voz"]["velocidad_tts"] = self.velocidad.value()

        try:
            with open(self.settings_path, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, ensure_ascii=False, indent=2)
            self.configuracion_guardada.emit(self.settings)
            QMessageBox.information(self, "Guardado", "Configuración guardada correctamente.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo guardar: {e}")