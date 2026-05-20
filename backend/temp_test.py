from firebase_db import firebase_db
from werkzeug.security import check_password_hash

usuario = 'ladydm'
password = 'TU_PASS_AQUI'  # Reemplaza con tu contraseña real
u = firebase_db.obtener_usuario_por_usuario(usuario)
print('usuario', u)
print('hash', u.get('password_hash') if u else None)
print('check', check_password_hash(u.get('password_hash'), password) if u else None)
