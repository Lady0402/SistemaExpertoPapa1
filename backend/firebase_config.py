import os

from bootstrap_ssl import configurar_certificados_ssl

configurar_certificados_ssl()

from dotenv import load_dotenv

BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.abspath(os.path.join(BACKEND_DIR, '..'))
load_dotenv(os.path.join(BASE_DIR, '.env'))
load_dotenv(os.path.join(BACKEND_DIR, '.env'), override=True)

FIREBASE_CONFIG = {
    'apiKey': os.getenv('FIREBASE_API_KEY', ''),
    'authDomain': os.getenv('FIREBASE_AUTH_DOMAIN', ''),
    'databaseURL': os.getenv('FIREBASE_DATABASE_URL', ''),
    'projectId': os.getenv('FIREBASE_PROJECT_ID', ''),
    'storageBucket': os.getenv('FIREBASE_STORAGE_BUCKET', ''),
    'messagingSenderId': os.getenv('FIREBASE_MESSAGING_SENDER_ID', ''),
    'appId': os.getenv('FIREBASE_APP_ID', ''),
}

_cred_default = os.path.join(BACKEND_DIR, 'firebase_credentials.json')
_cred_path = os.getenv('FIREBASE_CREDENTIALS_PATH', 'firebase_credentials.json')
if not os.path.isabs(_cred_path):
    _cred_path = os.path.join(BACKEND_DIR, _cred_path.lstrip('./'))

_env_firebase = os.getenv('USE_FIREBASE', 'true').lower() in ('1', 'true', 'yes')
_has_config = bool(FIREBASE_CONFIG.get('projectId') and FIREBASE_CONFIG.get('databaseURL'))
_has_creds = os.path.exists(_cred_path)

USE_FIREBASE = _env_firebase and _has_config and _has_creds

if USE_FIREBASE:
    print('✓ Firebase HABILITADO (solo Firebase, sin SQLite para usuarios)')
elif _env_firebase and not _has_creds:
    print(f'✗ Firebase: falta archivo de credenciales en {_cred_path}')
elif _env_firebase:
    print('✗ Firebase: revisa FIREBASE_PROJECT_ID y FIREBASE_DATABASE_URL en backend/.env')
else:
    print('✗ USE_FIREBASE=false — activa USE_FIREBASE=true en .env')
