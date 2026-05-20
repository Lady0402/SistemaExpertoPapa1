"""
👁️ Módulo de Visión - Detección de Plagas en Imágenes con YOLOv8

Analiza imágenes de plantas y detecta plagas automáticamente.
"""

try:
    import cv2
    import numpy as np
    from ultralytics import YOLO
except ImportError as e:
    cv2 = None
    np = None
    YOLO = None
    print(f"[WARN] Dependencias de visión no instaladas: {e}")
import os
from datetime import datetime
from PIL import Image
import io

from sistema_experto.clasificador_imagen import clasificar_imagen

# Ruta del modelo YOLOv8 (solo si está entrenado para papa)
YOLO_MODEL_PATH = os.getenv('YOLO_MODEL_PATH', os.path.join(os.path.dirname(__file__), 'yolo_plagas.pt'))
MODELO_PATH = os.path.abspath(YOLO_MODEL_PATH) if not os.path.isabs(YOLO_MODEL_PATH) else YOLO_MODEL_PATH
YOLO_CONF = float(os.getenv('YOLO_CONFIDENCE', 0.5))
USE_YOLO_GENERICO = os.getenv('USE_YOLO_GENERICO', 'false').lower() in ('1', 'true', 'yes')

class AnalizadorVisual:
    """Analiza imágenes para detectar plagas de papa"""
    
    def __init__(self):
        self.modelo = None
        self.cargado = False
        self._cargar_modelo()
    
    def _cargar_modelo(self):
        """Carga YOLO solo si existe modelo fine-tuned para papa (evita detecciones COCO erróneas)."""
        if cv2 is None or np is None:
            self.cargado = False
            print("[WARN] OpenCV/NumPy no disponibles. Analizador visual desactivado.")
            return
        if YOLO is None:
            self.cargado = False
            print("[WARN] ultralytics no disponible. Analizador visual sin YOLO.")
            return
        try:
            if os.path.exists(MODELO_PATH):
                self.modelo = YOLO(MODELO_PATH)
                self.cargado = True
                print(f"✓ Modelo YOLOv8 custom cargado: {MODELO_PATH}")
            elif USE_YOLO_GENERICO:
                self.modelo = YOLO('yolov8n.pt')
                self.cargado = True
                print("[INFO] YOLO genérico activado (USE_YOLO_GENERICO=true)")
            else:
                self.cargado = False
                print("[INFO] YOLO desactivado: usa clasificador entrenado/CNN sobre imagen completa")
        except Exception as e:
            print(f"⚠ Error cargando modelo YOLOv8: {e}")
            self.cargado = False
    
    def es_imagen_valida(self, archivo):
        """Valida que sea una imagen"""
        formatos_validos = {'jpg', 'jpeg', 'png', 'bmp', 'webp'}
        if hasattr(archivo, 'filename'):
            ext = archivo.filename.rsplit('.', 1)[-1].lower()
            return ext in formatos_validos
        return False
    
    def leer_imagen(self, archivo_o_ruta):
        """Lee imagen desde archivo o ruta"""
        if cv2 is None or np is None:
            return None, "OpenCV/NumPy no están disponibles"
        try:
            if isinstance(archivo_o_ruta, str):
                # Es una ruta
                imagen = cv2.imread(archivo_o_ruta)
            else:
                # Es un archivo subido
                contenido = archivo_o_ruta.read()
                nparr = np.frombuffer(contenido, np.uint8)
                imagen = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if imagen is None:
                return None, "No se pudo decodificar la imagen"
            
            return imagen, None
        except Exception as e:
            return None, f"Error leyendo imagen: {str(e)}"
    
    def detectar_plagas(self, imagen_cv2, confianza=YOLO_CONF):
        """
        Detecta plagas en la imagen
        
        Args:
            imagen_cv2: imagen en formato OpenCV
            confianza: umbral de confianza (0-1)
        
        Returns:
            dict: {'exito': bool, 'detecciones': [...], 'detalles': str}
        """
        
        if not self.cargado:
            return {
                'exito': False,
                'detecciones': [],
                'detalles': 'Modelo YOLOv8 no cargado',
                'timestamp': datetime.utcnow().isoformat()
            }
        
        try:
            # Ejecutar detección
            resultados = self.modelo(imagen_cv2, conf=confianza, verbose=False)
            
            detecciones = []
            detalles = ""
            
            if resultados and len(resultados) > 0:
                resultado = resultados[0]
                
                if resultado.boxes is not None and len(resultado.boxes) > 0:
                    for i, box in enumerate(resultado.boxes):
                        # Extraer información
                        x1, y1, x2, y2 = box.xyxy[0].tolist()
                        conf = float(box.conf[0])
                        clase_id = int(box.cls[0])
                        
                        # Nombre de la clase (si está disponible)
                        clase_nombre = self.modelo.names.get(clase_id, f"Objeto_{clase_id}")
                        
                        detecciones.append({
                            'id': i,
                            'clase': clase_nombre,
                            'confianza': round(conf * 100, 2),
                            'bbox': {
                                'x1': int(x1),
                                'y1': int(y1),
                                'x2': int(x2),
                                'y2': int(y2),
                                'ancho': int(x2 - x1),
                                'alto': int(y2 - y1)
                            }
                        })
                    
                    detalles = f"Se detectaron {len(detecciones)} objeto(s) potencial(es)"
                else:
                    detalles = "No se detectaron plagas visibles en la imagen"
            else:
                detalles = "Análisis completado: sin detecciones"
            
            return {
                'exito': True,
                'detecciones': detecciones,
                'detalles': detalles,
                'cantidad': len(detecciones),
                'timestamp': datetime.utcnow().isoformat()
            }
        
        except Exception as e:
            return {
                'exito': False,
                'detecciones': [],
                'detalles': f'Error en detección: {str(e)}',
                'timestamp': datetime.utcnow().isoformat()
            }
    
    def analizar_imagen_completa(self, archivo_imagen):
        """
        Análisis completo: carga imagen + detecta plagas
        
        Args:
            archivo_imagen: archivo subido o ruta
        
        Returns:
            dict: resultado de análisis
        """
        
        # Leer imagen
        imagen, error = self.leer_imagen(archivo_imagen)
        if error:
            return {
                'exito': False,
                'error': error,
                'timestamp': datetime.utcnow().isoformat()
            }
        
        # Obtener información básica
        alto, ancho = imagen.shape[:2]
        
        # Detector plagas
        resultado_vision = self.detectar_plagas(imagen)
        
        resultado_vision['imagen_info'] = {
            'ancho': ancho,
            'alto': alto,
            'tamaño_pixeles': alto * ancho
        }
        
        return resultado_vision
    
    def guardar_imagen_anotada(self, imagen_cv2, detecciones, ruta_salida):
        """
        Guarda imagen con cuadros de detección
        
        Args:
            imagen_cv2: imagen original
            detecciones: lista de detecciones
            ruta_salida: dónde guardar
        """
        try:
            imagen_copia = imagen_cv2.copy()
            
            for det in detecciones:
                bbox = det['bbox']
                x1, y1, x2, y2 = bbox['x1'], bbox['y1'], bbox['x2'], bbox['y2']
                
                # Dibujar rectángulo
                cv2.rectangle(imagen_copia, (x1, y1), (x2, y2), (0, 255, 0), 2)
                
                # Etiqueta con clase y confianza
                etiqueta = f"{det['clase']} ({det['confianza']}%)"
                cv2.putText(
                    imagen_copia, etiqueta,
                    (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5, (0, 255, 0), 2
                )
            
            # Guardar
            cv2.imwrite(ruta_salida, imagen_copia)
            return True, ruta_salida
        
        except Exception as e:
            return False, str(e)
    
    def entrenar_modelo(self, ruta_data_yaml, epochs=50, imgsz=640, batch_size=16):
        """
        Entrena un modelo YOLOv8 con el dataset proporcionado
        
        Args:
            ruta_data_yaml: ruta al archivo data.yaml con configuración del dataset
            epochs: número de épocas de entrenamiento
            imgsz: tamaño de imagen para entrenamiento
            batch_size: tamaño del batch
        
        Returns:
            dict: resultado del entrenamiento
        """
        try:
            if not os.path.exists(ruta_data_yaml):
                return {
                    'exito': False,
                    'error': f'Archivo data.yaml no encontrado: {ruta_data_yaml}',
                    'timestamp': datetime.utcnow().isoformat()
                }
            
            print(f"🚀 Iniciando entrenamiento con dataset: {ruta_data_yaml}")
            print(f"📊 Épocas: {epochs}, Tamaño imagen: {imgsz}, Batch: {batch_size}")
            
            # Cargar modelo base (YOLOv8 nano para fine-tuning)
            modelo_base = YOLO('yolov8n.pt')
            
            # Entrenar
            resultados = modelo_base.train(
                data=ruta_data_yaml,
                epochs=epochs,
                imgsz=imgsz,
                batch=batch_size,
                project=os.path.dirname(MODELO_PATH),
                name='yolo_plagas',
                exist_ok=True,
                verbose=True
            )
            
            # El modelo entrenado se guarda automáticamente en runs/train/...
            # Copiar el mejor modelo a la ubicación esperada
            mejor_modelo_path = os.path.join(resultados.save_dir, 'weights', 'best.pt')
            
            if os.path.exists(mejor_modelo_path):
                import shutil
                shutil.copy2(mejor_modelo_path, MODELO_PATH)
                print(f"✓ Modelo entrenado guardado en: {MODELO_PATH}")
                
                # Recargar el modelo en la instancia
                self._cargar_modelo()
                
                return {
                    'exito': True,
                    'modelo_path': MODELO_PATH,
                    'resultados': str(resultados),
                    'mensaje': f'Entrenamiento completado. Modelo guardado en {MODELO_PATH}',
                    'timestamp': datetime.utcnow().isoformat()
                }
            else:
                return {
                    'exito': False,
                    'error': 'Entrenamiento completado pero no se encontró el modelo best.pt',
                    'timestamp': datetime.utcnow().isoformat()
                }
        
        except Exception as e:
            return {
                'exito': False,
                'error': f'Error en entrenamiento: {str(e)}',
                'timestamp': datetime.utcnow().isoformat()
            }

    def analizar_combinado(self, archivo_imagen, aplicar_cnn=True, margin=0.05):
        """
        Clasifica enfermedades en la imagen.
        - Sin YOLO custom: modelo entrenado / CNN sobre imagen completa.
        - Con YOLO custom: clasifica cada región detectada.
        """
        imagen, error = self.leer_imagen(archivo_imagen)
        if error:
            return {
                'exito': False,
                'error': error,
                'timestamp': datetime.utcnow().isoformat()
            }

        alto, ancho = imagen.shape[:2]
        info_imagen = {'ancho': ancho, 'alto': alto, 'tamaño_pixeles': alto * ancho}

        if not self.cargado or aplicar_cnn is False:
            cnn_res = clasificar_imagen(imagen) if aplicar_cnn else None
            return {
                'exito': True,
                'detecciones': [],
                'cnn': cnn_res,
                'imagen_info': info_imagen,
                'detalles': 'Clasificación directa (modelo entrenado o CNN)',
                'timestamp': datetime.utcnow().isoformat(),
            }

        resultado_vision = self.detectar_plagas(imagen)
        if not resultado_vision.get('exito'):
            cnn_res = clasificar_imagen(imagen)
            return {
                'exito': True,
                'detecciones': [],
                'cnn': cnn_res,
                'imagen_info': info_imagen,
                'detalles': resultado_vision.get('detalles', 'YOLO falló; clasificación directa'),
                'timestamp': datetime.utcnow().isoformat(),
            }

        detecciones = resultado_vision.get('detecciones', [])
        if len(detecciones) == 0:
            cnn_res = clasificar_imagen(imagen)
            return {
                'exito': True,
                'detecciones': [],
                'cnn': cnn_res,
                'imagen_info': info_imagen,
                'detalles': 'Sin regiones YOLO; clasificación sobre imagen completa',
                'timestamp': datetime.utcnow().isoformat(),
            }

        resultados_combinados = []
        for det in detecciones:
            bbox = det['bbox']
            x1 = max(0, bbox['x1'] - int(bbox['ancho'] * margin))
            y1 = max(0, bbox['y1'] - int(bbox['alto'] * margin))
            x2 = min(ancho, bbox['x2'] + int(bbox['ancho'] * margin))
            y2 = min(alto, bbox['y2'] + int(bbox['alto'] * margin))

            roi = imagen if y2 <= y1 or x2 <= x1 else imagen[y1:y2, x1:x2]
            cnn_res = clasificar_imagen(roi) if aplicar_cnn else None
            resultados_combinados.append({'deteccion': det, 'cnn': cnn_res})

        resultado_vision['detecciones'] = resultados_combinados
        resultado_vision['imagen_info'] = info_imagen
        return resultado_vision


# Instancia global
analizador_visual = AnalizadorVisual()
