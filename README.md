# Sistema Experto de Plagas de Papa

Sistema híbrido para diagnóstico de enfermedades y plagas en cultivo de papa:

- **Motor experto** (reglas + base de conocimiento)
- **Modelo de imagen entrenado** (Teachable Machine en `backend/static/model-ui/model/`)
- **Ollama** (chat conversacional en español)

## Requisitos

- Python 3.10+
- [Ollama](https://ollama.com/) (opcional, para chat): `ollama pull tinyllama`

## Instalación

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Configura variables en `.env` (raíz del proyecto):

```env
USE_OLLAMA=true
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=tinyllama
```

## Ejecutar

```bash
cd backend
python app.py
```

Abre: **http://localhost:5000**

1. Regístrate / inicia sesión
2. **Chatbot Experto** → texto (síntomas) o imagen (foto de la planta)
3. Preguntas de seguimiento: «¿por qué se da?», «¿cómo lo trato?»

## Modelos de imagen

**Principal (ya incluido):** `backend/sistema_experto/cnn_plagas.pt` — CNN PyTorch con 7 clases.

**Opcional (Teachable Machine):** `backend/static/model-ui/model/` con `model.json`, `metadata.json`, `weights.bin`.  
Si no carga por versión de Keras, el sistema usa la CNN automáticamente.

Verifica estado en: `GET /api/estado` (con sesión iniciada).

## Entrenar CNN adicional (opcional)

```bash
cd backend
python entrenar_cnn.py --demo
```

Genera `sistema_experto/cnn_plagas.pt` como respaldo si TensorFlow no está disponible.

## Estructura

```
backend/
  app.py                 # Entrada Flask
  api/routes.py          # Rutas web y API
  base_conocimiento/     # Reglas y plagas
  sistema_experto/
    motor.py             # Orquestación
    inferencia.py        # Motor de reglas
    nlp.py               # Síntomas desde texto
    modelo_entrenado.py  # Teachable Machine
    clasificador_imagen.py
    conversacional.py    # Ollama
  templates/chatbot.html # Interfaz principal
```
