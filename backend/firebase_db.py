"""
Integración con Firebase Realtime Database (solo Firebase cuando USE_FIREBASE=true).
"""

import os
from datetime import datetime

# SSL antes de google / firebase
from bootstrap_ssl import configurar_certificados_ssl

configurar_certificados_ssl()

import firebase_admin
from firebase_admin import credentials, db

from firebase_config import FIREBASE_CONFIG, USE_FIREBASE

BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))


def _ruta_credenciales():
    ruta = os.getenv('FIREBASE_CREDENTIALS_PATH', 'firebase_credentials.json')
    if not os.path.isabs(ruta):
        ruta = os.path.join(BACKEND_DIR, ruta.lstrip('./'))
    return ruta


def _como_dict(snapshot):
    """firebase-admin 6.x devuelve dict | None en .get(), no objetos con .val()."""
    if snapshot is None:
        return None
    if isinstance(snapshot, dict):
        return snapshot
    if hasattr(snapshot, 'val'):
        return snapshot.val()
    return None


class FirebaseDB:
    """Operaciones con Firebase Realtime Database."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
            cls._instance.last_error = None
            cls._instance.db = None
        return cls._instance

    def __init__(self):
        if self._initialized or not USE_FIREBASE:
            return
        self._conectar()

    def _conectar(self):
        cred_path = _ruta_credenciales()
        try:
            if not os.path.exists(cred_path):
                raise FileNotFoundError(
                    f'No se encontró el archivo de credenciales: {cred_path}. '
                    'Descárgalo desde Firebase Console → Configuración → Cuentas de servicio.'
                )

            database_url = FIREBASE_CONFIG.get('databaseURL')
            if not database_url:
                raise ValueError('Falta FIREBASE_DATABASE_URL en backend/.env')

            cred = credentials.Certificate(cred_path)
            if not firebase_admin._apps:
                firebase_admin.initialize_app(cred, {'databaseURL': database_url})

            self.db = db.reference()
            self._initialized = True
            self.last_error = None
            print('✓ Firebase Realtime Database inicializado')
        except Exception as exc:
            self._initialized = False
            self.db = None
            self.last_error = str(exc)
            print(f'✗ Error Firebase: {exc}')

    def esta_listo(self):
        return USE_FIREBASE and self._initialized and self.db is not None

    def _requiere_firebase(self):
        if not USE_FIREBASE:
            raise RuntimeError('Firebase está deshabilitado (USE_FIREBASE=false).')
        if not self.esta_listo():
            raise RuntimeError(
                self.last_error
                or 'Firebase no está conectado. Revisa credenciales y FIREBASE_DATABASE_URL.'
            )

    # ==================== USUARIOS ====================

    def crear_usuario(self, uid, usuario, email, nombre_completo, password_hash=None):
        try:
            self._requiere_firebase()
            data = {
                'usuario': usuario,
                'email': email,
                'nombre_completo': nombre_completo,
                'fecha_registro': datetime.utcnow().isoformat(),
                'activo': True,
                'id': uid,
            }
            if password_hash:
                data['password_hash'] = password_hash

            self.db.child('usuarios').child(uid).set(data)
            self.db.child('usuarios_por_nombre').child(usuario).set(uid)
            self.db.child('usuarios_por_email').child(email.replace('.', ',')).set(uid)
            return True, uid
        except Exception as exc:
            return False, str(exc)

    def obtener_usuario_por_usuario(self, usuario):
        try:
            self._requiere_firebase()
            uid = self.db.child('usuarios_por_nombre').child(usuario).get()
            if uid:
                return self.obtener_usuario_por_id(uid)
            todos = _como_dict(self.db.child('usuarios').get())
            if todos:
                for user_id, datos in todos.items():
                    if isinstance(datos, dict) and datos.get('usuario') == usuario:
                        datos['id'] = user_id
                        return datos
            return None
        except Exception as exc:
            print(f'Error obteniendo usuario por nombre: {exc}')
            return None

    def obtener_usuario_por_id(self, uid):
        try:
            self._requiere_firebase()
            datos = _como_dict(self.db.child('usuarios').child(uid).get())
            if datos:
                datos['id'] = uid
                return datos
            return None
        except Exception as exc:
            print(f'Error obteniendo usuario por id: {exc}')
            return None

    def usuario_existe(self, usuario, email):
        try:
            self._requiere_firebase()
            if self.db.child('usuarios_por_nombre').child(usuario).get():
                uid = self.db.child('usuarios_por_nombre').child(usuario).get()
                return True, uid
            email_key = email.replace('.', ',')
            if self.db.child('usuarios_por_email').child(email_key).get():
                uid = self.db.child('usuarios_por_email').child(email_key).get()
                return True, uid
            todos = _como_dict(self.db.child('usuarios').get())
            if todos:
                for user_id, datos in todos.items():
                    if not isinstance(datos, dict):
                        continue
                    if datos.get('usuario') == usuario or datos.get('email') == email:
                        return True, user_id
            return False, None
        except Exception as exc:
            print(f'Error verificando usuario: {exc}')
            return False, str(exc)

    def actualizar_usuario(self, uid, **kwargs):
        try:
            self._requiere_firebase()
            self.db.child('usuarios').child(uid).update(kwargs)
            return True
        except Exception as exc:
            print(f'Error actualizando usuario: {exc}')
            return False

    # ==================== DIAGNÓSTICOS ====================

    def crear_diagnostico(self, usuario_id, consulta, sintomas, diagnosticos, confianza):
        try:
            self._requiere_firebase()
            diag_id = str(datetime.utcnow().timestamp()).replace('.', '_')
            data = {
                'usuario_id': usuario_id,
                'consulta': consulta,
                'sintomas_detectados': sintomas,
                'diagnosticos': diagnosticos,
                'confianza': confianza,
                'fecha_creacion': datetime.utcnow().isoformat(),
            }
            self.db.child('diagnosticos').child(diag_id).set(data)
            return True, diag_id
        except Exception as exc:
            print(f'Error creando diagnóstico: {exc}')
            return False, str(exc)

    def obtener_diagnosticos(self, usuario_id, limite=20):
        try:
            self._requiere_firebase()
            todos = _como_dict(self.db.child('diagnosticos').get())
            diagnosticos = []
            if todos:
                for diag_id, datos in todos.items():
                    if isinstance(datos, dict) and datos.get('usuario_id') == usuario_id:
                        datos['id'] = diag_id
                        diagnosticos.append(datos)
            diagnosticos.sort(key=lambda x: x.get('fecha_creacion', ''), reverse=True)
            return diagnosticos[:limite]
        except Exception as exc:
            print(f'Error obteniendo diagnósticos: {exc}')
            return []

    def obtener_diagnostico(self, diag_id, usuario_id):
        try:
            self._requiere_firebase()
            datos = _como_dict(self.db.child('diagnosticos').child(diag_id).get())
            if datos and datos.get('usuario_id') == usuario_id:
                datos['id'] = diag_id
                return datos
            return None
        except Exception as exc:
            print(f'Error obteniendo diagnóstico: {exc}')
            return None

    # ==================== MUESTRAS DE ENTRENAMIENTO ====================

    def agregar_training_sample(self, usuario_id, texto, sintomas, plaga_esperada):
        try:
            self._requiere_firebase()
            sample_id = str(datetime.utcnow().timestamp()).replace('.', '_')
            data = {
                'usuario_id': usuario_id,
                'texto': texto,
                'sintomas': sintomas,
                'plaga_esperada': plaga_esperada,
                'fecha_creacion': datetime.utcnow().isoformat(),
            }
            self.db.child('training_samples').child(sample_id).set(data)
            return True, sample_id
        except Exception as exc:
            print(f'Error agregando muestra: {exc}')
            return False, str(exc)

    def obtener_training_samples(self, usuario_id=None):
        try:
            self._requiere_firebase()
            todos = _como_dict(self.db.child('training_samples').get())
            samples = []
            if todos:
                for sample_id, datos in todos.items():
                    if isinstance(datos, dict) and (
                        usuario_id is None or datos.get('usuario_id') == usuario_id
                    ):
                        datos['id'] = sample_id
                        samples.append(datos)
            return samples
        except Exception as exc:
            print(f'Error obteniendo muestras: {exc}')
            return []

    # ==================== ESTADÍSTICAS ====================

    def obtener_estadisticas(self, usuario_id):
        try:
            diagnosticos = self.obtener_diagnosticos(usuario_id, limite=1000)
            total = len(diagnosticos)
            plagas_frecuentes = {}
            confianza_total = 0
            for diag in diagnosticos:
                confianza_total += diag.get('confianza', 0)
                diags = diag.get('diagnosticos', [])
                if diags:
                    plaga_nombre = diags[0].get('nombre', 'Desconocida')
                    plagas_frecuentes[plaga_nombre] = plagas_frecuentes.get(plaga_nombre, 0) + 1
            confianza_promedio = (confianza_total / total * 100) if total > 0 else 0
            plagas_top = sorted(plagas_frecuentes.items(), key=lambda x: x[1], reverse=True)[:5]
            return {
                'total_diagnosticos': total,
                'plagas_frecuentes': plagas_top,
                'confianza_promedio': round(confianza_promedio, 2),
            }
        except Exception as exc:
            print(f'Error obteniendo estadísticas: {exc}')
            return {
                'total_diagnosticos': 0,
                'plagas_frecuentes': [],
                'confianza_promedio': 0,
            }


firebase_db = FirebaseDB()
