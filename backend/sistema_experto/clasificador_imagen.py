"""
Punto único de clasificación por imagen.

Orden de prioridad:
1. Modelo entrenado (Teachable Machine) del usuario
2. CNN PyTorch (cnn_plagas.pt)
3. Heurística de color (respaldo)
"""

from sistema_experto.modelo_entrenado import clasificador_entrenado
from sistema_experto.cnn_plagas import clasificador_cnn


def clasificar_imagen(imagen_bgr):
    """Clasifica una imagen BGR y devuelve dict estándar para el motor experto."""
    if imagen_bgr is None:
        return {'exito': False, 'error': 'Imagen vacía'}

    if clasificador_entrenado.cargado:
        resultado = clasificador_entrenado.predecir(imagen_bgr)
        if resultado.get('exito'):
            return resultado

    return clasificador_cnn.predecir(imagen_bgr)
