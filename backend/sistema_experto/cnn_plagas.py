"""
Red neuronal convolucional (CNN) para clasificación de enfermedades en papa.

Usa PyTorch (incluido con ultralytics). Si existe el modelo entrenado en
`sistema_experto/cnn_plagas.pt`, clasifica la imagen; si no, usa análisis
heurístico de color/textura como respaldo.
"""

import os
from datetime import datetime

try:
    import cv2
    import numpy as np
except ImportError as e:
    cv2 = None
    np = None
    print(f"[WARN] Dependencias de imagen no instaladas: {e}")

MODELO_CNN_PATH = os.path.join(os.path.dirname(__file__), 'cnn_plagas.pt')
IMG_SIZE = 224

# Clases alineadas con la base de conocimiento del sistema experto
CLASES_ENFERMEDAD = [
    'tizon_tardio',
    'sarna_fungosa',
    'gusano_blanco',
    'marchites_verticilum',
    'polilla_papa',
    'pudricion_seca',
    'sano',
]

MAPA_CLASE_SINTOMAS = {
    'tizon_tardio': ['manchas_hojas', 'humedad_alta'],
    'sarna_fungosa': ['tuberculos_danados', 'protuberancias'],
    'gusano_blanco': ['raices_danadas', 'planta_debil'],
    'marchites_verticilum': ['planta_debil', 'hoja_amarilla'],
    'polilla_papa': ['galerias_hojas', 'agujeros_hojas'],
    'pudricion_seca': ['tuberculos_danados', 'pudricion'],
    'sano': [],
}

NOMBRES_LEGIBLES = {
    'tizon_tardio': 'Tizón Tardío',
    'sarna_fungosa': 'Sarna Fungosa',
    'gusano_blanco': 'Gusano Blanco',
    'marchites_verticilum': 'Marchitez (Verticillium)',
    'polilla_papa': 'Polilla de la Papa',
    'pudricion_seca': 'Pudrición Seca Bacteriana',
    'sano': 'Planta sana (sin enfermedad evidente)',
}


def _crear_modelo_cnn(num_clases):
    """CNN ligera: convoluciones + capas densas."""
    import torch
    import torch.nn as nn

    class CNNPlagas(nn.Module):
        def __init__(self, n_classes):
            super().__init__()
            self.features = nn.Sequential(
                nn.Conv2d(3, 32, 3, padding=1),
                nn.ReLU(),
                nn.MaxPool2d(2),
                nn.Conv2d(32, 64, 3, padding=1),
                nn.ReLU(),
                nn.MaxPool2d(2),
                nn.Conv2d(64, 128, 3, padding=1),
                nn.ReLU(),
                nn.AdaptiveAvgPool2d((7, 7)),
            )
            self.classifier = nn.Sequential(
                nn.Flatten(),
                nn.Linear(128 * 7 * 7, 256),
                nn.ReLU(),
                nn.Dropout(0.3),
                nn.Linear(256, n_classes),
            )

        def forward(self, x):
            x = self.features(x)
            return self.classifier(x)

    return CNNPlagas(num_clases)


class ClasificadorCNNPlagas:
    """Clasificador CNN para imágenes de cultivo de papa."""

    def __init__(self):
        self.modelo = None
        self.dispositivo = 'cpu'
        self.cargado = False
        self.clases = list(CLASES_ENFERMEDAD)
        self._cargar()

    def _cargar(self):
        try:
            import torch
            self.dispositivo = 'cuda' if torch.cuda.is_available() else 'cpu'
            if os.path.exists(MODELO_CNN_PATH):
                checkpoint = torch.load(MODELO_CNN_PATH, map_location=self.dispositivo, weights_only=False)
                clases = CLASES_ENFERMEDAD
                if isinstance(checkpoint, dict) and 'state_dict' in checkpoint:
                    clases = checkpoint.get('clases', CLASES_ENFERMEDAD)
                    estado = checkpoint['state_dict']
                else:
                    estado = checkpoint
                self.modelo = _crear_modelo_cnn(len(clases))
                self.modelo.load_state_dict(estado)
                self.modelo.to(self.dispositivo)
                self.modelo.eval()
                self.clases = clases
                self.cargado = True
                print(f'[OK] CNN cargada: {MODELO_CNN_PATH} ({len(clases)} clases)')
            else:
                print('[INFO] CNN: sin cnn_plagas.pt. Usando analisis heuristico.')
        except Exception as e:
            print(f'[WARN] Error cargando CNN: {e}')
            self.cargado = False

    def _preprocesar(self, imagen_bgr):
        import torch
        from torchvision import transforms

        img_rgb = cv2.cvtColor(imagen_bgr, cv2.COLOR_BGR2RGB)
        img_rgb = cv2.resize(img_rgb, (IMG_SIZE, IMG_SIZE))
        transform = transforms.Compose([
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
        ])
        tensor = transform(img_rgb).unsqueeze(0)
        return tensor.to(self.dispositivo)

    def _heuristica(self, imagen_bgr):
        """Respaldo sin modelo: análisis de color para sugerir síntomas."""
        if cv2 is None:
            return {
                'clase': 'sano',
                'confianza': 0,
                'metodo': 'heuristica_color',
                'detalle': 'OpenCV no disponible para análisis de imagen.',
            }
        hsv = cv2.cvtColor(imagen_bgr, cv2.COLOR_BGR2HSV)
        # Manchas marrones/oscuras en hojas
        mask_marron = cv2.inRange(hsv, (10, 40, 40), (30, 255, 200))
        mask_amarillo = cv2.inRange(hsv, (20, 80, 80), (35, 255, 255))
        pct_marron = np.count_nonzero(mask_marron) / mask_marron.size
        pct_amarillo = np.count_nonzero(mask_amarillo) / mask_amarillo.size

        if pct_marron > 0.08:
            return {
                'clase': 'tizon_tardio',
                'confianza': min(55 + pct_marron * 200, 78),
                'metodo': 'heuristica_color',
                'detalle': 'Se detectaron zonas oscuras/marrones compatibles con manchas foliares.',
            }
        if pct_amarillo > 0.12:
            return {
                'clase': 'marchites_verticilum',
                'confianza': min(50 + pct_amarillo * 150, 72),
                'metodo': 'heuristica_color',
                'detalle': 'Zonas amarillentas; posible estrés o marchitez.',
            }
        return {
            'clase': 'sano',
            'confianza': 45,
            'metodo': 'heuristica_color',
            'detalle': 'No se detectaron patrones claros de enfermedad. Describe más síntomas o sube otra foto.',
        }

    def predecir(self, imagen_bgr):
        """
        Clasifica una imagen OpenCV BGR.

        Returns:
            dict con clase, confianza, sintomas_sugeridos, metodo
        """
        if imagen_bgr is None:
            return {'exito': False, 'error': 'Imagen vacía'}
        if cv2 is None or np is None:
            return {'exito': False, 'error': 'OpenCV/NumPy no instalados'}

        if self.cargado and self.modelo is not None:
            try:
                import torch
                with torch.no_grad():
                    entrada = self._preprocesar(imagen_bgr)
                    logits = self.modelo(entrada)
                    probs = torch.softmax(logits, dim=1)[0]
                    conf, idx = torch.max(probs, dim=0)
                    clases = getattr(self, 'clases', CLASES_ENFERMEDAD)
                    clase = clases[int(idx)] if int(idx) < len(clases) else CLASES_ENFERMEDAD[int(idx)]
                    return {
                        'exito': True,
                        'clase': clase,
                        'nombre': NOMBRES_LEGIBLES.get(clase, clase),
                        'confianza': round(float(conf) * 100, 1),
                        'sintomas_sugeridos': MAPA_CLASE_SINTOMAS.get(clase, []),
                        'metodo': 'cnn',
                        'timestamp': datetime.utcnow().isoformat(),
                    }
            except Exception as e:
                print(f'[WARN] Error inferencia CNN: {e}')

        h = self._heuristica(imagen_bgr)
        clase = h['clase']
        return {
            'exito': True,
            'clase': clase,
            'nombre': NOMBRES_LEGIBLES.get(clase, clase),
            'confianza': h['confianza'],
            'sintomas_sugeridos': MAPA_CLASE_SINTOMAS.get(clase, []),
            'metodo': h['metodo'],
            'detalle': h.get('detalle', ''),
            'timestamp': datetime.utcnow().isoformat(),
        }

    def entrenar_desde_carpetas(self, ruta_dataset, epochs=15, batch_size=16, lr=1e-3):
        """
        Entrena la CNN con estructura:
        dataset/
          tizon_tardio/
          sarna_fungosa/
          ...
        """
        import torch
        from torch.utils.data import DataLoader
        from torchvision import datasets, transforms

        if not os.path.isdir(ruta_dataset):
            return {'exito': False, 'error': f'Carpeta no encontrada: {ruta_dataset}'}

        transform_train = transforms.Compose([
            transforms.Resize((IMG_SIZE, IMG_SIZE)),
            transforms.RandomHorizontalFlip(),
            transforms.ToTensor(),
            transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
        ])

        dataset = datasets.ImageFolder(ruta_dataset, transform=transform_train)
        if len(dataset.classes) < 2:
            return {'exito': False, 'error': 'Se necesitan al menos 2 clases en el dataset.'}

        loader = DataLoader(dataset, batch_size=batch_size, shuffle=True, num_workers=0)
        modelo = _crear_modelo_cnn(len(dataset.classes))
        modelo.to(self.dispositivo)
        optimizador = torch.optim.Adam(modelo.parameters(), lr=lr)
        criterio = torch.nn.CrossEntropyLoss()

        modelo.train()
        for ep in range(epochs):
            total_loss = 0.0
            for imgs, labels in loader:
                imgs, labels = imgs.to(self.dispositivo), labels.to(self.dispositivo)
                optimizador.zero_grad()
                salida = modelo(imgs)
                loss = criterio(salida, labels)
                loss.backward()
                optimizador.step()
                total_loss += loss.item()
            print(f'  Época {ep + 1}/{epochs} — loss: {total_loss / max(len(loader), 1):.4f}')

        torch.save({
            'state_dict': modelo.state_dict(),
            'clases': dataset.classes,
        }, MODELO_CNN_PATH)
        self._cargar()
        return {
            'exito': True,
            'modelo_path': MODELO_CNN_PATH,
            'clases': dataset.classes,
            'epochs': epochs,
            'mensaje': f'CNN entrenada y guardada en {MODELO_CNN_PATH}',
            'timestamp': datetime.utcnow().isoformat(),
        }


clasificador_cnn = ClasificadorCNNPlagas()
