import os
from datetime import timedelta

# Rutas
basedir = os.path.abspath(os.path.dirname(__file__))

# Configuración de la base de datos
SQLALCHEMY_DATABASE_URI = f'sqlite:///{os.path.join(basedir, "sistema_experto.db")}'
SQLALCHEMY_TRACK_MODIFICATIONS = False

# Configuración de sesión
SECRET_KEY = 'tu_clave_secreta_super_segura_change_this_in_production'
REMEMBER_COOKIE_DURATION = timedelta(days=7)
REMEMBER_COOKIE_SECURE = False
REMEMBER_COOKIE_HTTPONLY = True

# Configuración de la aplicación
DEBUG = True
ENV = 'development'

# Otros
JSON_SORT_KEYS = False
