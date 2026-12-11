# system/controller.py
import json
import os
import subprocess
from pathlib import Path

class ControladorPC:
    def __init__(self, config_path="config/settings.json"):
        base = Path(__file__).parent.parent
        with open(base / config_path, "r", encoding="utf-8") as f:
            self.settings = json.load(f)
        self.apps = self.settings.get("aplicaciones", {})
        self.comandos = self.settings.get("comandos_sistema", {})

    def abrir_app(self, nombre: str) -> str:
        """Abre una aplicación por su clave en settings.json."""
        nombre = nombre.lower().strip()
        ruta = self.apps.get(nombre)
        if not ruta:
            return f"No tengo registrada la aplicación '{nombre}'."
        try:
            subprocess.Popen(ruta, shell=True)
            return f"Abriendo {nombre}."
        except Exception as e:
            return f"No pude abrir {nombre}: {e}"

    def ejecutar_comando(self, clave: str) -> str:
        """Ejecuta un comando de sistema predefinido (apagar, reiniciar, etc.)."""
        clave = clave.lower().strip()
        cmd = self.comandos.get(clave)
        if not cmd:
            return f"No tengo registrado el comando '{clave}'."
        try:
            subprocess.Popen(cmd, shell=True)
            return f"Ejecutando: {clave}."
        except Exception as e:
            return f"Error al ejecutar {clave}: {e}"

    def buscar_archivo(self, nombre: str, carpeta_inicio: str = None) -> list:
        """Busca archivos por nombre en una carpeta (por defecto, el usuario)."""
        if carpeta_inicio is None:
            carpeta_inicio = str(Path.home())
        resultados = []
        for root, dirs, files in os.walk(carpeta_inicio):
            # Evitar carpetas pesadas del sistema
            dirs[:] = [d for d in dirs if d not in ("AppData", "node_modules", ".git", "venv", "__pycache__")]
            for f in files:
                if nombre.lower() in f.lower():
                    resultados.append(os.path.join(root, f))
                    if len(resultados) >= 10:
                        return resultados
        return resultados

    def info_sistema(self) -> str:
        """Devuelve información básica del sistema."""
        import platform
        import shutil
        total, usado, libre = shutil.disk_usage("/")
        return (
            f"Sistema: {platform.system()} {platform.release()}\n"
            f"CPU: {platform.processor()}\n"
            f"Disco C: {libre // (1024**3)} GB libres de {total // (1024**3)} GB"
        )