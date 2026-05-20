#!/usr/bin/env python3
"""
🎯 Script para entrenar modelo YOLOv8 con dataset de plagas de papa

Uso:
    python entrenar_yolo.py --data ruta/data.yaml --epochs 50

Requiere:
- Dataset en formato YOLO (imágenes + labels)
- Archivo data.yaml con configuración
"""

import argparse
import os
import sys
from pathlib import Path

# Agregar el directorio actual al path para importar módulos
sys.path.append(os.path.dirname(__file__))

from sistema_experto.vision import analizador_visual

def main():
    parser = argparse.ArgumentParser(description='Entrenar modelo YOLOv8 para detección de plagas de papa')
    parser.add_argument('--data', required=True, help='Ruta al archivo data.yaml del dataset')
    parser.add_argument('--epochs', type=int, default=50, help='Número de épocas (default: 50)')
    parser.add_argument('--imgsz', type=int, default=640, help='Tamaño de imagen (default: 640)')
    parser.add_argument('--batch', type=int, default=16, help='Tamaño del batch (default: 16)')

    args = parser.parse_args()

    # Verificar que el archivo data.yaml existe
    if not os.path.exists(args.data):
        print(f"❌ Error: Archivo data.yaml no encontrado: {args.data}")
        print("\nEjemplo de data.yaml:")
        print("""
train: ../dataset_papa/images/train
val: ../dataset_papa/images/val

nc: 5  # número de clases
names: ['tizon_tardio', 'rancho', 'trips', 'afidos', 'gusano_blanco']
        """)
        return 1

    print("🚀 Iniciando entrenamiento del modelo YOLOv8...")
    print(f"📁 Dataset: {args.data}")
    print(f"🔄 Épocas: {args.epochs}")
    print(f"📏 Tamaño imagen: {args.imgsz}")
    print(f"📦 Batch size: {args.batch}")
    print("-" * 50)

    # Entrenar el modelo
    resultado = analizador_visual.entrenar_modelo(
        ruta_data_yaml=args.data,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch_size=args.batch
    )

    if resultado['exito']:
        print("✅ Entrenamiento completado exitosamente!")
        print(f"📍 Modelo guardado en: {resultado['modelo_path']}")
        print("\n💡 Próximos pasos:")
        print("1. Reinicia la aplicación Flask")
        print("2. Prueba subir una imagen con plagas")
        print("3. El sistema ahora usará tu modelo entrenado")
    else:
        print(f"❌ Error en entrenamiento: {resultado['error']}")
        return 1

    return 0

if __name__ == "__main__":
    exit(main())