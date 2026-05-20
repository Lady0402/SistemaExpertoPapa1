"""
Módulo de conversación natural con Ollama (opcional) + respaldo del sistema experto.
"""

import os
import re
try:
    import requests
except ImportError as e:
    requests = None
    print(f"[WARN] requests no instalado: {e}")
from datetime import datetime

# Preferencias por defecto: modelo pequeño y timeout amplio (carga en frío en Windows)
OLLAMA_URL = os.getenv('OLLAMA_URL', 'http://localhost:11434')
OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'tinyllama')
OLLAMA_TIMEOUT = int(os.getenv('OLLAMA_TIMEOUT', '120'))
OLLAMA_NUM_PREDICT = int(os.getenv('OLLAMA_NUM_PREDICT', '180'))
OLLAMA_TEMPERATURE = float(os.getenv('OLLAMA_TEMPERATURE', '0.15'))
OLLAMA_TOP_P = float(os.getenv('OLLAMA_TOP_P', '0.5'))
OLLAMA_MAX_TOKENS = int(os.getenv('OLLAMA_MAX_TOKENS', '256'))

# Modelos ligeros en orden de preferencia si el configurado no existe
MODELOS_PREFERIDOS = [
    'tinyllama',
    'orca-mini',
    'phi3',
    'gemma3',
    'mistral',
    'llama3',
    'llama2',
]

SALUDOS = {
    'hola', 'hola!', 'buenos dias', 'buenos días', 'buenas tardes',
    'buenas noches', 'hey', 'hi', 'hello', 'qué tal', 'que tal',
    'como estas', 'cómo estás', 'como estás',
}


class ConversadorExperto:
    """Conversador para diagnóstico de plagas de papa."""

    def __init__(self, modelo=None):
        self.url = os.getenv('OLLAMA_URL', OLLAMA_URL)
        self.timeout = int(os.getenv('OLLAMA_TIMEOUT', str(OLLAMA_TIMEOUT)))
        self.num_predict = int(os.getenv('OLLAMA_NUM_PREDICT', str(OLLAMA_NUM_PREDICT)))
        self.modelo = modelo or os.getenv('OLLAMA_MODEL', OLLAMA_MODEL)
        self._modelos_disponibles = None
        self.contexto_sistema = (
            "Eres un agrónomo experto en plagas de papa en Ecuador. "
            "Responde en español, de forma breve (máximo 3 oraciones), "
            "práctica y amable. Si preguntan fuera de cultivos de papa, "
            "indica que solo ayudas con ese cultivo."
        )

    def _es_saludo(self, pregunta):
        texto = re.sub(r'[^\w\sáéíóúñ]', '', pregunta.lower().strip())
        return texto in SALUDOS or texto.startswith('hola ')

    def _respuesta_saludo(self):
        return {
            'exito': True,
            'respuesta': (
                '¡Hola! Soy tu asistente agrónomo para cultivos de papa. '
                'Cuéntame qué síntomas ves (hojas, tallos, tubérculos) o sube una foto '
                'en el modo Imagen para ayudarte mejor.'
            ),
            'modelo': 'local',
            'timestamp': datetime.utcnow().isoformat(),
            'fuente': 'local',
        }

    def _listar_modelos(self):
        if self._modelos_disponibles is not None:
            return self._modelos_disponibles
        if requests is None:
            self._modelos_disponibles = []
            return []
        try:
            resp = requests.get(f'{self.url}/api/tags', timeout=5)
            if resp.status_code == 200:
                nombres = [m.get('name', '') for m in resp.json().get('models', [])]
                self._modelos_disponibles = nombres
                return nombres
        except requests.RequestException:
            pass
        self._modelos_disponibles = []
        return []

    def _resolver_modelo(self):
        """Usa el modelo del .env o el primero disponible de la lista preferida."""
        disponibles = self._listar_modelos()
        if not disponibles:
            return self.modelo

        def coincide(nombre_config, nombre_ollama):
            base = nombre_ollama.split(':')[0]
            return (
                nombre_config == nombre_ollama
                or nombre_config == base
                or nombre_ollama.startswith(f'{nombre_config}:')
            )

        for preferido in [self.modelo] + MODELOS_PREFERIDOS:
            for disponible in disponibles:
                if coincide(preferido, disponible):
                    return disponible.split(':')[0]

        return disponibles[0].split(':')[0]

    def _verificar_ollama(self):
        if requests is None:
            return False
        try:
            resp = requests.get(f'{self.url}/api/tags', timeout=5)
            return resp.status_code == 200
        except requests.RequestException:
            return False

    def _payload_generate(self, prompt):
        return {
            'model': self._resolver_modelo(),
            'prompt': prompt,
            'stream': False,
            'keep_alive': '10m',
            'options': {
                'temperature': OLLAMA_TEMPERATURE,
                'top_p': OLLAMA_TOP_P,
                'num_predict': self.num_predict,
                'max_tokens': OLLAMA_MAX_TOKENS,
                'stop': ['Usuario:', 'Asistente:'],
            },
        }

    def _normalizar_pregunta(self, pregunta):
        texto = (pregunta or '').strip()
        texto = re.sub(
            r'^(ayudame a responder|ayudame a contestar|ayudame a redactar|quiero que respondas|por favor ayuda|mira|por favor|favor),?\s*',
            '',
            texto,
            flags=re.I,
        ).strip()
        if not texto:
            return pregunta
        return texto

    def _limpiar_texto_experto(self, texto_experto):
        if not texto_experto:
            return texto_experto
        texto = texto_experto.strip()
        texto = re.sub(r'\n*Puedes preguntar:.*$', '', texto, flags=re.DOTALL)
        return texto.strip()

    def enriquecer_diagnostico(self, pregunta, texto_experto, sintomas_detectados=None, diagnosticos=None):
        """
        Toma el diagnóstico del sistema experto y lo reformula con Ollama
        sin cambiar los hechos agronómicos.
        """
        if not texto_experto or not self._verificar_ollama():
            return None

        pregunta_limpia = self._normalizar_pregunta(pregunta)
        texto_experto = self._limpiar_texto_experto(texto_experto)
        instruccion = (
            f"{self.contexto_sistema}\n\n"
            "Tienes este diagnóstico técnico del sistema experto (NO inventes otras plagas ni trates de adivinar más de lo que dice el texto):\n"
            f"{texto_experto}\n\n"
            "Ignora cualquier frase meta como 'ayúdame a responder' o 'quiero que contestes'. "
            "Responde directamente al agricultor con el diagnóstico real. "
            f"Pregunta del agricultor: {pregunta_limpia}\n\n"
            "Responde en español, amable y práctica, con frases claras y cortas. "
            "No repitas el texto de la pregunta ni expliques el proceso. "
            "Incluye el nombre de la enfermedad, su causa y 2-3 acciones de tratamiento. "
            "Si la información es insuficiente, di claramente que necesitas más datos."
        )
        modelo_usado = self._resolver_modelo()
        try:
            resp = requests.post(
                f'{self.url}/api/generate',
                json=self._payload_generate(instruccion),
                timeout=self.timeout,
            )
            if resp.status_code == 200:
                texto = resp.json().get('response', '').strip()
                if texto:
                    return {
                        'exito': True,
                        'respuesta': texto,
                        'modelo': modelo_usado,
                        'timestamp': datetime.utcnow().isoformat(),
                        'fuente': 'ollama+experto',
                    }
        except requests.RequestException:
            pass
        return None

    def generar_respuesta(self, pregunta, sintomas_detectados=None, diagnosticos=None):
        if self._es_saludo(pregunta):
            return self._respuesta_saludo()

        if not self._verificar_ollama():
            return {
                'exito': False,
                'respuesta': 'Ollama no está disponible. Ejecuta: ollama serve',
                'modelo': self.modelo,
                'timestamp': datetime.utcnow().isoformat(),
                'fuente': 'ollama',
            }

        pregunta_limpia = self._normalizar_pregunta(pregunta)
        contexto = self.contexto_sistema
        if sintomas_detectados:
            contexto += f"\nSíntomas detectados: {', '.join(sintomas_detectados)}"
        if diagnosticos:
            contexto += "\nDiagnósticos del sistema experto:"
            for diag in diagnosticos[:3]:
                contexto += f"\n- {diag.get('nombre')}: {diag.get('descripcion', '')}"

        contexto += (
            "\n\nUsa solo esta información para responder. "
            "Ignora frases como 'ayúdame a responder' en la pregunta. "
            "No inventes plagas nuevas ni tratamientos distintos a los del sistema experto. "
            "Responde en español, de forma clara, breve y práctica."
        )

        modelo_usado = self._resolver_modelo()
        prompt = f"{contexto}\n\nUsuario: {pregunta_limpia}\nAsistente:"

        try:
            resp = requests.post(
                f'{self.url}/api/generate',
                json=self._payload_generate(prompt),
                timeout=self.timeout,
            )

            if resp.status_code == 200:
                resultado = resp.json()
                respuesta = resultado.get('response', '').strip()
                if not respuesta:
                    return {
                        'exito': False,
                        'respuesta': 'Ollama devolvió una respuesta vacía.',
                        'modelo': modelo_usado,
                        'timestamp': datetime.utcnow().isoformat(),
                        'fuente': 'ollama',
                    }
                return {
                    'exito': True,
                    'respuesta': respuesta,
                    'modelo': modelo_usado,
                    'timestamp': datetime.utcnow().isoformat(),
                    'fuente': 'ollama',
                    'tokens': {
                        'generado': resultado.get('eval_count', 0),
                        'procesado': resultado.get('prompt_eval_count', 0),
                    },
                }

            return {
                'exito': False,
                'respuesta': f'Error Ollama ({resp.status_code}): {resp.text[:200]}',
                'modelo': modelo_usado,
                'timestamp': datetime.utcnow().isoformat(),
                'fuente': 'ollama',
            }

        except requests.Timeout:
            return {
                'exito': False,
                'respuesta': (
                    f'Timeout: el modelo "{modelo_usado}" tardó más de {self.timeout}s. '
                    'Prueba con tinyllama: ollama pull tinyllama y en .env OLLAMA_MODEL=tinyllama'
                ),
                'modelo': modelo_usado,
                'timestamp': datetime.utcnow().isoformat(),
                'fuente': 'ollama',
            }
        except requests.RequestException as e:
            return {
                'exito': False,
                'respuesta': f'Error de conexión con Ollama: {e}',
                'modelo': modelo_usado,
                'timestamp': datetime.utcnow().isoformat(),
                'fuente': 'ollama',
            }

    def chat_continuo(self, historial_mensajes):
        try:
            if not self._verificar_ollama():
                return {'exito': False, 'respuesta': 'Ollama no disponible'}

            historial_texto = self.contexto_sistema + "\n\n"
            for msg in historial_mensajes[-5:]:
                rol = 'Usuario' if msg['rol'] == 'usuario' else 'Asistente'
                historial_texto += f"{rol}: {msg['contenido']}\n"
            historial_texto += 'Asistente:'

            resp = requests.post(
                f'{self.url}/api/generate',
                json=self._payload_generate(historial_texto),
                timeout=self.timeout,
            )

            if resp.status_code == 200:
                respuesta = resp.json().get('response', '').strip()
                return {
                    'exito': True,
                    'respuesta': respuesta,
                    'timestamp': datetime.utcnow().isoformat(),
                }
            return {'exito': False, 'respuesta': f'Error ({resp.status_code})'}
        except Exception as e:
            return {'exito': False, 'respuesta': f'Error: {e}'}


def get_conversador():
    """Instancia única; lee variables de entorno en cada llamada inicial."""
    if not hasattr(get_conversador, '_instancia'):
        get_conversador._instancia = ConversadorExperto()
    return get_conversador._instancia


# Compatibilidad con imports existentes
conversador = ConversadorExperto()
