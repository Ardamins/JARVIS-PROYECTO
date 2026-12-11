# core/command_parser.py
import re

class ParserComandos:
    def __init__(self, controlador):
        self.ctrl = controlador

    def procesar(self, texto: str):
        """
        Devuelve (accion_ejecutada: str | None, respuesta: str | None).
        Si no es comando, devuelve (None, None) para que el cerebro converse.
        """
        t = texto.lower().strip()

        # Abrir aplicaciones
        for verbo in ("abre", "abrir", "lanza", "ejecuta"):
            if t.startswith(verbo):
                app = t.replace(verbo, "", 1).strip()
                # Normalizar nombres comunes
                equivalencias = {
                    "vs code": "vscode", "vscode": "vscode", "code": "vscode",
                    "intellij": "intellij", "idea": "intellij",
                    "brave": "brave", "navegador": "brave",
                    "terminal": "terminal", "consola": "terminal",
                    "explorador": "explorador", "archivos": "explorador",
                }
                app_key = equivalencias.get(app, app)
                return self.ctrl.abrir_app(app_key), "accion"

        # Comandos de sistema
        if "apaga" in t or "apagar" in t:
            return self.ctrl.ejecutar_comando("apagar"), "accion"
        if "reinicia" in t or "reiniciar" in t:
            return self.ctrl.ejecutar_comando("reiniciar"), "accion"
        if "cancela" in t and ("apagado" in t or "apagar" in t):
            return self.ctrl.ejecutar_comando("cancelar_apagado"), "accion"

        # Buscar archivos
        m = re.match(r"(busca|buscar|encuentra)\s+(el\s+)?archivo\s+(.+)", t)
        if m:
            nombre = m.group(3).strip()
            resultados = self.ctrl.buscar_archivo(nombre)
            if resultados:
                return "Encontré estos archivos:\n" + "\n".join(resultados[:5]), "accion"
            return f"No encontré archivos con '{nombre}'.", "accion"

        # Info del sistema
        if "información del sistema" in t or "info del sistema" in t or "estado del pc" in t:
            return self.ctrl.info_sistema(), "accion"

        # No es comando → que converse el cerebro
        return None, None