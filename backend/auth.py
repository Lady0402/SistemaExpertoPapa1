"""
🔐 Módulo de Autenticación - Versión Producción

Maneja:
- Registro de usuarios
- Login
- Verificación de token JWT
- Autenticación Firebase
"""

from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, Usuario
from firebase_config import USE_FIREBASE
from firebase_db import firebase_db
import jwt
import os
from datetime import datetime, timedelta
from functools import wraps

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

JWT_SECRET = os.getenv('JWT_SECRET_KEY', 'cambiar-en-produccion-xxx')
JWT_EXPIRE_HOURS = int(os.getenv('JWT_EXPIRATION_HOURS', 24))

# ==================== HELPERS ====================

def generar_token_jwt(usuario_id):
    """Genera un token JWT para autenticación sin sesión"""
    payload = {
        'usuario_id': usuario_id,
        'iat': datetime.utcnow(),
        'exp': datetime.utcnow() + timedelta(hours=JWT_EXPIRE_HOURS)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm='HS256')

def verificar_token_jwt(token):
    """Verifica y decodifica un token JWT"""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=['HS256'])
        return payload.get('usuario_id')
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def token_requerido(f):
    """Decorador para proteger endpoints con JWT"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = None
        
        # Obtener token del header Authorization
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(" ")[1]
            except IndexError:
                return jsonify({'error': 'Token inválido'}), 401
        
        if not token:
            return jsonify({'error': 'Token requerido'}), 401
        
        usuario_id = verificar_token_jwt(token)
        if not usuario_id:
            return jsonify({'error': 'Token expirado o inválido'}), 401
        
        # Pasar usuario_id a la función
        request.usuario_id = usuario_id
        return f(*args, **kwargs)
    
    return decorated_function

# ==================== ENDPOINTS ====================

@auth_bp.route('/registro', methods=['POST'])
def registro():
    """
    Registra un nuevo usuario
    
    Cuerpo JSON:
    {
        "usuario": "juan",
        "email": "juan@example.com",
        "password": "password123",
        "nombre_completo": "Juan Pérez"
    }
    """
    try:
        data = request.get_json()
        
        # Validaciones
        if not data or not all(k in data for k in ['usuario', 'email', 'password']):
            return jsonify({'error': 'Campos requeridos: usuario, email, password'}), 400
        
        usuario = data.get('usuario', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password', '')
        nombre_completo = data.get('nombre_completo', usuario).strip()
        
        # Validar formato
        if len(usuario) < 3:
            return jsonify({'error': 'Usuario debe tener mínimo 3 caracteres'}), 400
        
        if len(password) < 6:
            return jsonify({'error': 'Contraseña debe tener mínimo 6 caracteres'}), 400
        
        if '@' not in email:
            return jsonify({'error': 'Email inválido'}), 400
        
        if not USE_FIREBASE or not firebase_db.esta_listo():
            return jsonify({
                'error': 'Firebase no disponible',
                'detalle': firebase_db.last_error,
            }), 503

        existe, _ = firebase_db.usuario_existe(usuario, email)
        if existe:
            return jsonify({'error': 'Usuario o email ya registrado'}), 409

        password_hash = generate_password_hash(password)
        nuevo_uid = f"user_{int(datetime.utcnow().timestamp())}"
        exito, resultado = firebase_db.crear_usuario(
            nuevo_uid,
            usuario,
            email,
            nombre_completo,
            password_hash=password_hash,
        )

        if not exito:
            return jsonify({'error': f'Error Firebase: {resultado}'}), 500

        return jsonify({
            'success': True,
            'mensaje': 'Usuario registrado en Firebase',
            'redirigir': '/login',
        }), 201

    except Exception as e:
        return jsonify({'error': f'Error: {str(e)}'}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Inicia sesión y retorna un token JWT
    
    Cuerpo JSON:
    {
        "usuario": "juan",
        "password": "password123"
    }
    """
    try:
        data = request.get_json()
        
        if not data or not all(k in data for k in ['usuario', 'password']):
            return jsonify({'error': 'Usuario y contraseña requeridos'}), 400
        
        usuario = data.get('usuario', '')
        password = data.get('password', '')
        
        if USE_FIREBASE:
            usuario_data = firebase_db.obtener_usuario_por_usuario(usuario)
            if not usuario_data:
                return jsonify({'error': 'Usuario o contraseña incorrectos'}), 401

            stored_hash = usuario_data.get('password_hash')
            if not stored_hash or not check_password_hash(stored_hash, password):
                return jsonify({'error': 'Usuario o contraseña incorrectos'}), 401

            user_id = usuario_data.get('id')
            token = generar_token_jwt(user_id)

            return jsonify({
                'success': True,
                'token': token,
                'usuario': {
                    'id': user_id,
                    'usuario': usuario_data.get('usuario'),
                    'email': usuario_data.get('email'),
                    'nombre_completo': usuario_data.get('nombre_completo')
                },
                'expira_en': f'{JWT_EXPIRE_HOURS} horas'
            }), 200

        if USE_FIREBASE:
            usuario_data = firebase_db.obtener_usuario_por_usuario(usuario)
            if not usuario_data or 'password_hash' not in usuario_data:
                return jsonify({'error': 'Usuario o contraseña incorrectos'}), 401

            if not check_password_hash(usuario_data['password_hash'], password):
                return jsonify({'error': 'Usuario o contraseña incorrectos'}), 401

            token = generar_token_jwt(usuario_data['id'])
            return jsonify({
                'success': True,
                'token': token,
                'usuario': {
                    'id': usuario_data['id'],
                    'usuario': usuario_data['usuario'],
                    'email': usuario_data['email'],
                    'nombre_completo': usuario_data.get('nombre_completo', '')
                },
                'expira_en': f'{JWT_EXPIRE_HOURS} horas'
            }), 200

        # Buscar usuario (SQLite fallback)
        usuario_obj = Usuario.query.filter_by(usuario=usuario).first()
        
        if not usuario_obj or not usuario_obj.check_password(password):
            return jsonify({'error': 'Usuario o contraseña incorrectos'}), 401
        
        token = generar_token_jwt(usuario_obj.id)
        
        return jsonify({
            'success': True,
            'token': token,
            'usuario': {
                'id': usuario_obj.id,
                'usuario': usuario_obj.usuario,
                'email': usuario_obj.email,
                'nombre_completo': usuario_obj.nombre_completo
            },
            'expira_en': f'{JWT_EXPIRE_HOURS} horas'
        }), 200
    
    except Exception as e:
        return jsonify({'error': f'Error: {str(e)}'}), 500

@auth_bp.route('/verificar-token', methods=['POST'])
def verificar_token():
    """
    Verifica si un token JWT es válido
    
    Header requerido:
    Authorization: Bearer <token>
    """
    token = None
    
    if 'Authorization' in request.headers:
        auth_header = request.headers['Authorization']
        try:
            token = auth_header.split(" ")[1]
        except IndexError:
            return jsonify({'valid': False, 'error': 'Token inválido'}), 401
    
    if not token:
        return jsonify({'valid': False, 'error': 'Token requerido'}), 401
    
    usuario_id = verificar_token_jwt(token)
    
    if usuario_id:
        if USE_FIREBASE:
            usuario_data = firebase_db.obtener_usuario_por_id(usuario_id)
            if usuario_data:
                return jsonify({
                    'valid': True,
                    'usuario_id': usuario_id,
                    'usuario': usuario_data.get('usuario')
                }), 200
        else:
            usuario = Usuario.query.get(usuario_id)
            if usuario:
                return jsonify({
                    'valid': True,
                    'usuario_id': usuario_id,
                    'usuario': usuario.usuario
                }), 200

    return jsonify({'valid': False, 'error': 'Token expirado o inválido'}), 401

@auth_bp.route('/logout', methods=['POST'])
@token_requerido
def logout():
    """
    Cierra sesión (en JWT es principalmente del lado del cliente)
    """
    return jsonify({
        'success': True,
        'mensaje': 'Sesión cerrada. Elimina el token local.'
    }), 200

@auth_bp.route('/perfil', methods=['GET'])
@token_requerido
def obtener_perfil():
    """
    Obtiene el perfil del usuario autenticado
    """
    if USE_FIREBASE:
        usuario_data = firebase_db.obtener_usuario_por_id(request.usuario_id)
        if not usuario_data:
            return jsonify({'error': 'Usuario no encontrado'}), 404

        return jsonify({
            'success': True,
            'usuario': {
                'id': usuario_data.get('id'),
                'usuario': usuario_data.get('usuario'),
                'email': usuario_data.get('email'),
                'nombre_completo': usuario_data.get('nombre_completo'),
                'fecha_registro': usuario_data.get('fecha_registro')
            }
        }), 200

    usuario = Usuario.query.get(request.usuario_id)
    
    if not usuario:
        return jsonify({'error': 'Usuario no encontrado'}), 404
    
    return jsonify({
        'success': True,
        'usuario': {
            'id': usuario.id,
            'usuario': usuario.usuario,
            'email': usuario.email,
            'nombre_completo': usuario.nombre_completo,
            'fecha_registro': usuario.fecha_registro.isoformat()
        }
    }), 200

@auth_bp.route('/perfil', methods=['PUT'])
@token_requerido
def actualizar_perfil():
    """
    Actualiza el perfil del usuario
    """
    data = request.get_json()

    if USE_FIREBASE:
        usuario_data = firebase_db.obtener_usuario_por_id(request.usuario_id)
        if not usuario_data:
            return jsonify({'error': 'Usuario no encontrado'}), 404

        updates = {}
        if 'nombre_completo' in data:
            updates['nombre_completo'] = data['nombre_completo']

        if 'email' in data:
            # Verificar que no esté registrado por otro usuario
            existe, _ = firebase_db.usuario_existe(usuario_data.get('usuario'), data['email'])
            if existe and data['email'] != usuario_data.get('email'):
                return jsonify({'error': 'Email ya registrado'}), 409
            updates['email'] = data['email']

        if updates:
            firebase_db.actualizar_usuario(request.usuario_id, **updates)

        usuario_actualizado = firebase_db.obtener_usuario_por_id(request.usuario_id)

        return jsonify({
            'success': True,
            'mensaje': 'Perfil actualizado',
            'usuario': {
                'usuario': usuario_actualizado.get('usuario'),
                'email': usuario_actualizado.get('email'),
                'nombre_completo': usuario_actualizado.get('nombre_completo')
            }
        }), 200

    usuario = Usuario.query.get(request.usuario_id)

    if not usuario:
        return jsonify({'error': 'Usuario no encontrado'}), 404

    if 'nombre_completo' in data:
        usuario.nombre_completo = data['nombre_completo']

    if 'email' in data:
        otro = Usuario.query.filter(
            Usuario.email == data['email'],
            Usuario.id != usuario.id
        ).first()

        if otro:
            return jsonify({'error': 'Email ya registrado'}), 409

        usuario.email = data['email']

    db.session.commit()

    return jsonify({
        'success': True,
        'mensaje': 'Perfil actualizado',
        'usuario': {
            'usuario': usuario.usuario,
            'email': usuario.email,
            'nombre_completo': usuario.nombre_completo
        }
    }), 200
