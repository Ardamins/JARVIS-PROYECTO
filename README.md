# JARVIS Personal — Yui

Asistente de voz con personalidad de anime, control de PC y avatar animado.
Escucha, piensa (con IA en la nube), habla y reacciona con expresiones.

> **Estado:** proyecto personal en desarrollo. Funciona en Windows 10/11 con Python 3.12.

---

## ✨ Características

- 🎙️ **Reconocimiento de voz** local con `faster-whisper` (no envía tu voz a la nube).
- 🗣️ **Voz femenina** en español con `Piper` (TTS local, ligero).
- 🧠 **Conversación inteligente** con Groq (API compatible con OpenAI).
- 🖥️ **Control del PC**: abrir apps, buscar archivos, info del sistema, apagar/reiniciar.
- 👧 **Avatar animado** con PySide6 (ventana flotante, expresiones, boca al hablar).
- 💾 **Memoria persistente** entre sesiones.
- 🎭 **Personalidad configurable** (nombre, tono, frases, expresiones).

---

## 📋 Requisitos

| Componente | Versión |
|------------|---------|
| Python | **3.12** (recomendado; 3.14 da problemas con algunas librerías) |
| Sistema | Windows 10/11 |
| RAM | 8 GB mínimo (16 GB recomendado) |
| Micrófono | Cualquiera funcional |
| Internet | Solo para el cerebro (Groq). Voz y STT son locales. |

> ⚠️ **No uses Python 3.13/3.14.** `piper-tts` y `faster-whisper` pueden fallar con esas versiones.

---

## 🚀 Instalación

### 1. Clona el repositorio

```powershell
git clone https://github.com/TU_USUARIO/jarvis-yui.git
cd jarvis-yui












2. Crea y activa el entorno virtual
powershell
py -3.12 -m venv venv
.\venv\Scripts\activate
Si 
py -3.12
 no funciona, verifica que Python 3.12 esté instalado y en el PATH:

powershell
py -0
3. Instala las dependencias
powershell
pip install -r requirements.txt
Si 
requirements.txt
 no existe, instala manualmente:

powershell
pip install openai PySide6 faster-whisper sounddevice numpy piper-tts
4. Configura tu API key de Groq (gratis)
Ve a https://console.groq.com/

Regístrate con Google o email (no pide tarjeta).

Ve a API Keys → Create API Key → copia la clave (empieza con gsk_).

Copia la plantilla de configuración:

powershell
copy config\settings.example.json config\settings.json
Abre config/settings.json y reemplaza:

json
"api_key": "PEGA_TU_CLAVE_AQUI"
por tu clave real:

json
"api_key": "gsk_tu_clave_aqui"
🔒 No subas config/settings.json a GitHub. Ya está en .gitignore.

5. Descarga la voz de Piper (femenina, español)
Crea la carpeta y descarga los dos archivos:

powershell
mkdir voice\modelos -Force

curl.exe -L -o voice/modelos/es_ES-sharvard-medium.onnx "https://huggingface.co/rhasspy/piper-voices/resolve/main/es/es_ES/sharvard/medium/es_ES-sharvard-medium.onnx?download=true"

curl.exe -L -o voice/modelos/es_ES-sharvard-medium.onnx.json "https://huggingface.co/rhasspy/piper-voices/resolve/main/es/es_ES/sharvard/medium/es_ES-sharvard-medium.onnx.json?download=true"
Verifica que existen:

powershell
dir voice\modelos
Debes ver:

es_ES-sharvard-medium.onnx (~77 MB)

es_ES-sharvard-medium.onnx.json

6. Añade las imágenes del avatar
Coloca en ui/ al menos estas imágenes PNG con fondo transparente:

Archivo	Estado
alya.png	idle (obligatoria)
alya_hablando1.png … alya_hablando4.png	hablando (opcionales, para animar boca)
alya_pensando.png	pensando (opcional)
alya_escuchando.png	escuchando (opcional)
alya_coqueta.png, alya_sonrojada.png, alya_asustada.png	expresiones extra (opcionales)
Si falta alguna, el código cae a alya.png sin romperse.

▶️ Ejecutar
Con el entorno virtual activado y desde la raíz del proyecto:

powershell
python main.py
Flujo de uso
Aparece la ventana de Alya en la esquina inferior derecha.

Yui saluda por voz: "Sistema en línea. ¿Qué necesitas, Adrian?".

En consola verás: [Enter para hablar, 'q' para salir].

Pulsa Enter → Alya cambia a "escuchando" y graba 5 segundos.

Habla claro: "abre Brave", "cuéntame un chiste", "información del sistema".

Yui piensa, responde con voz y Alya cambia de expresión.

Escribe q + Enter para salir.

Comandos de ejemplo
Dices	Acción
abre Brave	Abre Brave
abre VS Code	Abre VS Code
abre IntelliJ	Abre IntelliJ
abre terminal	Abre Windows Terminal
información del sistema	Muestra OS, CPU y disco
busca archivo tesis	Busca archivos con "tesis"
apaga el pc	Programa apagado en 60 s
cancela el apagado	Cancela el apagado
cuéntame un chiste	Conversa con la IA
🗂️ Estructura del proyecto
text
JARVIS/
├── config/
│   ├── personality.json       # Personalidad, frases, system prompt
│   ├── settings.json          # API key, rutas de apps, voz (NO subir)
│   ├── settings.example.json  # Plantilla de settings
│   └── memoria.json           # Historial persistente (NO subir)
│
├── core/
│   ├── brain.py               # Conexión con Groq + memoria + estados
│   └── command_parser.py      # Detecta comandos locales vs conversación
│
├── system/
│   └── controller.py          # Abrir apps, comandos, buscar archivos
│
├── voice/
│   ├── tts.py                 # Piper (texto a voz)
│   ├── stt.py                 # faster-whisper (voz a texto)
│   ├── wake_word.py           # openWakeWord (opcional, desactivado)
│   └── modelos/               # Modelos .onnx de Piper (NO subir)
│
├── ui/
│   ├── main_window.py         # Ventana del avatar con señales Qt
│   ├── avatar.py              # (reservado para animaciones futuras)
│   └── *.png                  # Imágenes del avatar
│
├── main.py                    # Punto de entrada
├── requirements.txt
├── .gitignore
└── README.md
⚙️ Configuración
Cambiar la personalidad
Edita config/personality.json:

json
{
  "name": "Yui",
  "saludo_inicial": "Sistema en línea. ¿Qué necesitas, Adrian?",
  "frases_activacion": ["¿Sí?", "Aquí estoy.", "Dime."],
  "system_prompt": "Eres Yui, una asistente de IA con personalidad de anime..."
}
Cambiar las apps que puede abrir
Edita config/settings.json en 
aplicaciones
:

json
"aplicaciones": {
  "vscode": "C:\\Users\\TuUsuario\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe",
  "brave": "C:\\Program Files\\BraveSoftware\\Brave-Browser\\Application\\brave.exe"
}
Usa doble barra \\ en las rutas de Windows dentro del JSON.

Cambiar el modelo de IA
En config/settings.json:

json
"modelo": "openai/gpt-oss-120b"
Alternativas en Groq: llama-3.1-8b-instant (más rápido), openai/gpt-oss-20b (más ligero).

🧪 Pruebas por módulo
Si algo falla, prueba cada pieza por separado desde la raíz del proyecto:

powershell
# 1. JSON válidos
python -c "import json; json.load(open('config/personality.json', encoding='utf-8')); print('OK')"

# 2. Imports
python -c "from core.brain import Cerebro; from voice.tts import VozTTS; from voice.stt import VozSTT; from ui.main_window import AvatarWindow; print('OK')"

# 3. Cerebro (Groq)
python -c "from core.brain import Cerebro; print(Cerebro().pensar('Hola, preséntate'))"

# 4. TTS (voz)
python -c "from voice.tts import VozTTS; VozTTS().hablar('Hola Adrian, soy Yui.')"

# 5. STT (micrófono)
python -c "from voice.stt import VozSTT; print(VozSTT().escuchar(5))"

# 6. Avatar
python ui/main_window.py
🛠️ Solución de problemas
No module named piper
El paquete piper-tts usa piper_tts como módulo. El tt
s.py
 ya usa la API de Python (PiperVoice), no el comando piper.

La voz suena masculina
En voice/tts.py, cambia self.speaker_id = 1 por 0 (o viceversa). El modelo sharvard es multihablante.

401 Unauthorized con Groq
La API key está mal copiada o caducada. Revócala y crea una nueva en la consola de Groq.

404 model_not_found
El modelo cambió. Usa openai/gpt-oss-120b en settings.json.

El micrófono no graba
Verifica que Windows permita el acceso al micrófono:
Configuración → Privacidad → Micrófono → Permitir que las aplicaciones accedan.

La ventana del avatar no se cierra
Pulsa 
Esc
 con la ventana enfocada. Si no, en otra terminal:

powershell
taskkill /F /IM python.exe
openwakeword falla o no detecta "Hey Jarvis"
En esta versión la wake word está desactivada. La activación es con Enter. Si quieres reactivarla, revisa voice/wake_word.py y ajusta el umbral a 0.25–0.35.

🔒 Seguridad
Nunca subas config/settings.json ni config/memoria.json.

Si pegas tu API key en un chat o en un commit por error, revócala inmediatamente en Groq.

.gitignore ya excluye venv/, modelos, imágenes y configuración sensible.

📦 Empaquetar como ejecutable (opcional)
Si quieres lanzarlo sin abrir VS Code, crea iniciar.bat en la raíz:

bat
@echo off
cd /d "%~dp0"
call venv\Scripts\activate
python main.py
pause
Doble clic en iniciar.bat y arranca.

Para un .exe real:

powershell
pip install pyinstaller
pyinstaller --onefile --noconsole --name Yui main.py
⚠️ --noconsole oculta la terminal; para depurar, quítalo.

🗺️ Roadmap
☑ Cerebro con Groq
☑ Control del PC
☑ TTS (Piper)
☑ STT (faster-whisper)
☑ Avatar animado con señales Qt
☑ Memoria persistente
□ Wake word "Hey Jarvis" estable
□ Más comandos (volumen, capturas, búsquedas web)
□ Empaquetado .exe
📄 Licencia
MIT. Puedes usarlo, modificarlo y compartirlo.

🙏 Créditos
Groq — IA gratuita y rápida.

Piper — TTS local.

faster-whisper — STT local.

openWakeWord — Wake word (opcional).

PySide6 — Interfaz.

text

---

### Notas finales

1. **Reemplaza `TU_USUARIO`** en el clone por tu usuario real de GitHub.
2. Si no tienes `requirements.txt`, créalo con las dependencias directas (el README ya las lista).
3. El `.gitignore` que te di antes es clave para que no se suba la API key ni los modelos pesados.
4. Si quieres que el README sea aún más visual, puedes añadir capturas de Alya en `docs/` y enlazarlas con `![Alya](docs/alya.png)`.

¿Quieres que te prepare también el `iniciar.bat` y el `requirements.txt` listos para pegar?