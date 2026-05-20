#!/usr/bin/env python
"""
Entrena la red neuronal convolucional (CNN) para enfermedades de papa.

Estructura del dataset (carpetas por clase):
  data/dataset_papa/
    tizon_tardio/
    sarna_fungosa/
    gusano_blanco/
    marchites_verticilum/
    polilla_papa/
    pudricion_seca/
    sano/

Uso:
  cd backend
  python entrenar_cnn.py
  python entrenar_cnn.py --dataset ruta/a/carpetas --epochs 20
"""
import argparse
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)

from dotenv import load_dotenv

load_dotenv(os.path.join(BASE, '..', '.env'))

from sistema_experto.cnn_plagas import clasificador_cnn, CLASES_ENFERMEDAD


def _generar_dataset_demo(ruta):
    """Genera imágenes sintéticas por clase para poder entrenar la CNN sin fotos."""
    import numpy as np
    from PIL import Image

    os.makedirs(ruta, exist_ok=True)
    por_clase = 40
    configs = {
        'tizon_tardio': ((15, 80, 60), (35, 200, 120)),
        'sarna_fungosa': ((0, 0, 80), (180, 50, 200)),
        'gusano_blanco': ((40, 40, 40), (90, 90, 90)),
        'marchites_verticilum': ((25, 120, 120), (35, 255, 255)),
        'polilla_papa': ((100, 100, 0), (140, 140, 80)),
        'pudricion_seca': ((0, 0, 40), (20, 80, 100)),
        'sano': ((35, 80, 80), (85, 255, 200)),
    }
    for clase in CLASES_ENFERMEDAD:
        carpeta = os.path.join(ruta, clase)
        os.makedirs(carpeta, exist_ok=True)
        low, high = configs.get(clase, ((0, 0, 0), (255, 255, 255)))
        for i in range(por_clase):
            img = np.random.randint(low[0], high[0] + 1, (224, 224, 3), dtype=np.uint8)
            ruido = np.random.randint(0, 40, (224, 224, 3), dtype=np.uint8)
            img = np.clip(img.astype(np.int16) + ruido, 0, 255).astype(np.uint8)
            Image.fromarray(img).save(os.path.join(carpeta, f'{clase}_{i:03d}.jpg'), 'JPEG')
    print(f'[OK] Dataset demo generado en {ruta} ({por_clase} img/clase)')


def main():
    parser = argparse.ArgumentParser(description='Entrenar CNN de plagas de papa')
    parser.add_argument(
        '--dataset',
        default=os.path.join(BASE, '..', 'data', 'dataset_papa'),
        help='Carpeta con subcarpetas por enfermedad',
    )
    parser.add_argument('--epochs', type=int, default=12)
    parser.add_argument('--batch', type=int, default=16)
    parser.add_argument('--demo', action='store_true', help='Generar dataset sintético si no existe')
    args = parser.parse_args()

    ruta = os.path.abspath(args.dataset)

    _EXT = {'.jpg', '.jpeg', '.png', '.bmp', '.webp'}

    def _tiene_imagenes(path):
        if not os.path.isdir(path):
            return False
        for d in os.listdir(path):
            sub = os.path.join(path, d)
            if not os.path.isdir(sub) or d.startswith('.'):
                continue
            for f in os.listdir(sub):
                if os.path.splitext(f)[1].lower() in _EXT:
                    return True
        return False

    if not _tiene_imagenes(ruta):
        if args.demo:
            _generar_dataset_demo(ruta)
        else:
            print('No hay dataset. Usa --demo o coloca fotos en:', ruta)
            print('Estructura: dataset_papa/tizon_tardio/*.jpg ...')
            sys.exit(1)

    print('Entrenando CNN convolucional...')
    resultado = clasificador_cnn.entrenar_desde_carpetas(
        ruta, epochs=args.epochs, batch_size=args.batch,
    )
    if resultado.get('exito'):
        print(resultado.get('mensaje'))
        print('Clases:', resultado.get('clases'))
    else:
        print('Error:', resultado.get('error'))
        sys.exit(1)


if __name__ == '__main__':
    main()
