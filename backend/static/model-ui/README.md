# AgroDetect - Sistema Experto en Plagas de Papa
Sistema inteligente de detección y asesoramiento sobre plagas en cultivos de papa, desarrollado con HTML, CSS, JavaScript y IA conversacional.

## Características principales
- **Detección de plagas** usando modelo de TensorFlow.js / Teachable Machine.
- **Motor experto híbrido** con reglas y base de conocimiento sobre plagas de papa.
- **Chat conversacional con IA** usando Ollama y modelo Llama 2 para respuestas naturales.
- **Guardado de detecciones** en localStorage para revisión futura.
- **Navegación intuitiva** entre Dashboard, Detección, Cultivos y Chat IA Experto.

## Requisitos previos
- Navegador web moderno (Chrome, Firefox, Edge).
- **Ollama instalado** para el chat conversacional con IA.
- Servidor web local (Live Server de VS Code recomendado).

## Instalación y configuración
1. **Instalar Ollama**:
   ```bash
   winget install Ollama.Ollama
   ```
   
2. **Ejecutar modelo de IA**:
   ```bash
   $env:OLLAMA_HOST="127.0.0.1:11435"
   ollama serve  # Inicia el servidor en puerto 11435
   ```
   El modelo Llama 2 se descarga automáticamente al primer uso.

## Estructura de archivos
- `index.html` - página de inicio principal.
- `assets/pages/` - páginas internas (`dashboard.html`, `deteccion.html`, `chat.html`, etc.).
- `css/styles.css` - estilos generales.
- `js/app.js` - lógica de detección, cámara y almacenamiento.
- `js/expertSystem.js` - motor experto con reglas y conocimiento base.
- `js/chat.js` - interfaz conversacional conectada a Ollama API.
- `model/` - modelo de ML y metadata para detección.

## Uso
1. **Ejecutar el proyecto**:
   - Abre VS Code y carga la carpeta del proyecto.
   - Instala la extensión "Live Server".
   - Haz clic derecho en `index.html` > "Open with Live Server".

2. **Navegar el sistema**:
   - Entra a `Ingresar al Sistema` para acceder al dashboard.
   - Ve a `Detección de Plagas` para subir imagen o usar cámara.
   - Después de detectar, guarda la detección y abre `Chat IA Experto`.
   - En el chat pregunta sobre síntomas, recomendaciones o la última detección.

## Chat con IA
El chat utiliza Ollama para generar respuestas conversacionales basadas en:
- Última detección guardada.
- Conocimiento experto sobre plagas de papa (Lancha, Babosa, etc.).
- Respuestas naturales y contextuales.

Si Ollama no está disponible, el sistema usa un fallback basado en reglas.

## Notas técnicas
- El modelo de IA se ejecuta localmente (no requiere internet para el chat).
- Las detecciones se guardan en localStorage del navegador.
- Compatible con dispositivos móviles para captura de imágenes.
- El sistema experto puede expandirse con más plagas y condiciones.

