import os

from bootstrap_ssl import configurar_certificados_ssl

configurar_certificados_ssl()

from dotenv import load_dotenv


# Cargar variables de entorno desde la raíz del proyecto
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
load_dotenv(os.path.join(BASE_DIR, '.env'))
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'), override=True)

from flask import Flask
from flask_login import LoginManager, UserMixin
from config import *
from models import db, Usuario
from api.routes import api
from auth import auth_bp
from firebase_config import USE_FIREBASE
from firebase_db import firebase_db


class FirebaseUser(UserMixin):
    def __init__(self, uid, usuario, email, nombre_completo):
        self.id = uid
        self.usuario = usuario
        self.email = email
        self.nombre_completo = nombre_completo

    def get_id(self):
        return str(self.id)

# Cargar variables de entorno
load_dotenv()

# Crear instancia de la aplicación
app = Flask(__name__, template_folder='templates', static_folder='static')

# Cargar configuración
app.config.from_object('config')

# Inicializar extensiones
db.init_app(app)

# Configurar LoginManager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'api.login'
login_manager.login_message = 'Por favor inicia sesión para acceder'

@login_manager.user_loader
def load_user(user_id):
    if USE_FIREBASE:
        usuario_data = firebase_db.obtener_usuario_por_id(user_id)
        if usuario_data:
            return FirebaseUser(
                uid=usuario_data.get('id'),
                usuario=usuario_data.get('usuario'),
                email=usuario_data.get('email'),
                nombre_completo=usuario_data.get('nombre_completo')
            )
        return None

    return Usuario.query.get(int(user_id))

# Registrar blueprints
app.register_blueprint(api)
app.register_blueprint(auth_bp)

# Crear contexto de la aplicación y tablas
with app.app_context():
    db.create_all()
    print("✓ Base de datos inicializada")

if __name__ == '__main__':
    from sistema_experto.conversacional import conversador
    modelo_chat = conversador._resolver_modelo() if conversador._verificar_ollama() else 'sin Ollama'
    print("\n" + "="*50)
    print("🌱 SISTEMA EXPERTO DE PLAGAS DE PAPA")
    print("="*50)
    print("✓ Iniciando servidor en http://localhost:5000")
    print("✓ API disponible en http://localhost:5000/api")
    print("✓ Autenticación en http://localhost:5000/api/auth")
    print(f"✓ Chat IA: modelo={modelo_chat}, timeout={conversador.timeout}s")
    print("="*50 + "\n")

    app.run(debug=True, host='0.0.0.0', port=5000)