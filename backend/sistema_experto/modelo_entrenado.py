"""
Modelo de imagen entrenado (Teachable Machine) integrado al backend Flask.

Carga model.json + weights.bin y mapea etiquetas al sistema experto.
"""

import json
import os
from datetime import datetime

try:
    import cv2
    import numpy as np
except ImportError as e:
    cv2 = None
    np = None
    print(f"[WARN] Dependencias del modelo entrenado no instaladas: {e}")

from sistema_experto.cnn_plagas import MAPA_CLASE_SINTOMAS, NOMBRES_LEGIBLES

TM_MODEL_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), '..', 'static', 'model-ui', 'model')
)

MAPEO_ETIQUETAS_TM = {
    'deroceras reticulatum': 'gusano_blanco',
    'phytophthora infestans': 'tizon_tardio',
    'planta de papa sana': 'sano',
}


def _normalizar_etiqueta(texto):
    return (texto or '').strip().lower()


def _mapear_clase(etiqueta_tm):
    clave = MAPEO_ETIQUETAS_TM.get(_normalizar_etiqueta(etiqueta_tm))
    if clave:
        return clave
    texto = _normalizar_etiqueta(etiqueta_tm)
    if 'phytophthora' in texto or 'infestans' in texto or 'tizon' in texto:
        return 'tizon_tardio'
    if 'deroceras' in texto or 'gusano' in texto or 'babosa' in texto:
        return 'gusano_blanco'
    if 'sana' in texto or 'healthy' in texto:
        return 'sano'
    return None


def _cargar_pesos_tfjs(model_json_path, weights_path):
    """Lee weights.bin según el manifiesto de model.json."""
    with open(model_json_path, encoding='utf-8') as f:
        artefacto = json.load(f)

    manifest = artefacto.get('weightsManifest', [])
    with open(weights_path, 'rb') as f:
        buffer_pesos = f.read()

    pesos = []
    offset = 0
    for grupo in manifest:
        for item in grupo.get('weights', []):
            shape = item['shape']
            count = int(np.prod(shape))
            chunk = buffer_pesos[offset: offset + count * 4]
            offset += count * 4
            arr = np.frombuffer(chunk, dtype=np.float32).reshape(shape)
            pesos.append(arr)
    return artefacto, pesos


def _construir_modelo_keras(artefacto):
    import tensorflow as tf

    try:
        import tensorflowjs as tfjs

        return tfjs.converters.load_keras_model(TM_MODEL_DIR)
    except ImportError:
        pass

    topology = artefacto.get('modelTopology')
    if not topology:
        raise ValueError('model.json sin modelTopology')

    return tf.keras.models.model_from_json(json.dumps(topology))


class ClasificadorModeloEntrenado:
    """Inferencia con el modelo Teachable Machine exportado."""

    def __init__(self):
        self.modelo = None
        self.etiquetas = []
        self.cargado = False
        self._cargar()

    def _cargar(self):
        model_json = os.path.join(TM_MODEL_DIR, 'model.json')
        metadata_path = os.path.join(TM_MODEL_DIR, 'metadata.json')
        weights_path = os.path.join(TM_MODEL_DIR, 'weights.bin')

        if not all(os.path.exists(p) for p in (model_json, metadata_path, weights_path)):
            print('[INFO] Modelo TM: faltan model.json, metadata.json o weights.bin')
            return

        try:
            with open(metadata_path, encoding='utf-8') as f:
                meta = json.load(f)
            self.etiquetas = meta.get('labels', [])

            artefacto, pesos = _cargar_pesos_tfjs(model_json, weights_path)
            self.modelo = _construir_modelo_keras(artefacto)
            self.modelo.set_weights(pesos)
            self.cargado = True
            print(f'[OK] Modelo entrenado cargado: {len(self.etiquetas)} clases')
        except Exception as exc:
            print(f'[WARN] No se pudo cargar modelo TM: {exc}')

    def _preprocesar(self, imagen_bgr):
        img_rgb = cv2.cvtColor(imagen_bgr, cv2.COLOR_BGR2RGB)
        img_rgb = cv2.resize(img_rgb, (224, 224))
        arr = img_rgb.astype(np.float32)
        arr = (arr / 127.5) - 1.0
        return np.expand_dims(arr, axis=0)

    def predecir(self, imagen_bgr):
        if imagen_bgr is None:
            return {'exito': False, 'error': 'Imagen vacía'}
        if cv2 is None or np is None:
            return {'exito': False, 'error': 'OpenCV/NumPy no instalados'}

        if not self.cargado or self.modelo is None:
            return {'exito': False, 'error': 'Modelo entrenado no disponible'}

        try:
            entrada = self._preprocesar(imagen_bgr)
            probs = self.modelo.predict(entrada, verbose=0)[0]
            idx = int(np.argmax(probs))
            conf = float(probs[idx]) * 100.0
            etiqueta_tm = self.etiquetas[idx] if idx < len(self.etiquetas) else f'clase_{idx}'
            clase = _mapear_clase(etiqueta_tm)

            if not clase:
                return {'exito': False, 'error': f'Etiqueta no mapeada: {etiqueta_tm}'}

            return {
                'exito': True,
                'clase': clase,
                'nombre': NOMBRES_LEGIBLES.get(clase, etiqueta_tm),
                'etiqueta_modelo': etiqueta_tm,
                'confianza': round(conf, 1),
                'sintomas_sugeridos': MAPA_CLASE_SINTOMAS.get(clase, []),
                'metodo': 'modelo_entrenado',
                'timestamp': datetime.utcnow().isoformat(),
            }
        except Exception as exc:
            return {'exito': False, 'error': str(exc)}


clasificador_entrenado = ClasificadorModeloEntrenado()
