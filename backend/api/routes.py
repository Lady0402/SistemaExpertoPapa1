from flask import Blueprint, request, jsonify, render_template, redirect, url_for, session
import re
from flask_login import login_user, logout_user, login_required, current_user, UserMixin
from models import db, Usuario, Diagnostico, TrainingSample
from base_conocimiento.plagas import plagas
from sistema_experto.motor import procesar_consulta, formatear_respuesta_plana, procesar_desde_cnn
from sistema_experto.conversacional import conversador
from sistema_experto.nlp import extraer_sintomas
from sistema_experto.seguimiento import (
    detectar_intencion,
    es_pregunta_seguimiento,
    formatear_respuesta_seguimiento,
)
from sistema_experto.vision import analizador_visual
from firebase_config import USE_FIREBASE
from firebase_db import firebase_db
from werkzeug.security import generate_password_hash, check_password_hash
import json
from datetime import datetime
import os
from werkzeug.utils import secure_filename

api = Blueprint('api', __name__)


class FirebaseUser(UserMixin):
    def __init__(self, uid, usuario, email, nombre_completo):
        self.id = uid
        self.usuario = usuario
        self.email = email
        self.nombre_completo = nombre_completo

    def get_id(self):
        return str(self.id)

# ============= RUTAS DE AUTENTICACIÓN =============

@api.route('/')
def home():
    if current_user.is_authenticated:
        return redirect(url_for('api.dashboard'))
    return render_template('login.html')

@api.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'POST':
        usuario = request.form.get('usuario')
        email = request.form.get('email')
        password = request.form.get('password')
        nombre_completo = request.form.get('nombre_completo')
        
        # Validaciones
        if not usuario or not email or not password:
            return render_template('registro.html', error='Todos los campos son requeridos'), 400

        if not USE_FIREBASE:
            return render_template(
                'registro.html',
                error='Firebase no está configurado. Coloca firebase_credentials.json en backend/ y USE_FIREBASE=true',
            ), 503

        if not firebase_db.esta_listo():
            return render_template(
                'registro.html',
                error=f'No hay conexión con Firebase: {firebase_db.last_error or "revisa credenciales"}',
            ), 503

        existe, info = firebase_db.usuario_existe(usuario, email)
        if existe:
            return render_template('registro.html', error='El usuario o email ya existe'), 400

        uid = f'user_{int(datetime.utcnow().timestamp())}'
        password_hash = generate_password_hash(password)
        success, resultado = firebase_db.crear_usuario(
            uid, usuario, email, nombre_completo or usuario, password_hash=password_hash
        )
        if not success:
            msg = str(resultado)
            if len(msg) > 200:
                msg = msg[:200] + '...'
            return render_template(
                'registro.html',
                error=f'Error al guardar en Firebase: {msg}',
            ), 500

        return redirect(url_for('api.login'))
    
    return render_template('registro.html')

@api.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('api.dashboard'))
    
    if request.method == 'POST':
        usuario = request.form.get('usuario')
        password = request.form.get('password')

        if not USE_FIREBASE or not firebase_db.esta_listo():
            return render_template(
                'login.html',
                error='Firebase no está conectado. Revisa backend/firebase_credentials.json',
            ), 503

        usuario_data = firebase_db.obtener_usuario_por_usuario(usuario)
        if not usuario_data:
            return render_template('login.html', error='Usuario no registrado en Firebase'), 401

        if 'password_hash' not in usuario_data:
            return render_template(
                'login.html',
                error='Cuenta incompleta en Firebase. Vuelve a registrarte.',
            ), 401

        if not check_password_hash(usuario_data['password_hash'], password):
            return render_template('login.html', error='Contraseña incorrecta'), 401

        temp_user = FirebaseUser(
            usuario_data['id'],
            usuario_data['usuario'],
            usuario_data['email'],
            usuario_data['nombre_completo'],
        )
        login_user(temp_user, remember=request.form.get('remember'))
        return redirect(url_for('api.dashboard'))
    
    return render_template('login.html')

@api.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('api.login'))

# ============= RUTAS DEL DASHBOARD =============

@api.route('/dashboard')
@login_required
def dashboard():
    diagnosticos_recientes = []
    total = 0
    if USE_FIREBASE and firebase_db.esta_listo():
        diagnosticos_recientes = firebase_db.obtener_diagnosticos(current_user.id, limite=10)
        total = len(firebase_db.obtener_diagnosticos(current_user.id, limite=10000))

    plagas_ordenadas = [
        {
            'nombre': plaga.get('nombre'),
            'descripcion': plaga.get('descripcion'),
            'causa': plaga.get('causa'),
            'tratamiento': plaga.get('tratamiento', [])[:3],
            'severidad': plaga.get('severidad'),
            'condiciones': plaga.get('condiciones'),
        }
        for clave, plaga in sorted(
            plagas.items(),
            key=lambda item: item[1].get('confianza_base', 0),
            reverse=True,
        )
        if clave != 'sin_diagnostico'
    ]

    stats = {
        'total_diagnosticos': total,
        'diagnosticos_recientes': diagnosticos_recientes,
        'firebase_activo': USE_FIREBASE and firebase_db.esta_listo(),
        'plagas': plagas_ordenadas[:4],
        'plagas_totales': max(len(plagas) - 1, 0),
    }
    
    return render_template('dashboard.html', stats=stats)

@api.route('/deteccion')
@login_required
def deteccion():
    """Detección por imagen integrada en el chatbot conversacional."""
    return redirect(url_for('api.chatbot', modo='imagen'))


@api.route('/enciclopedia')
@login_required
def enciclopedia():
    """Enciclopedia completa de plagas y enfermedades con tratamientos."""
    plagas_lista = []
    for clave, plaga in plagas.items():
        if clave == 'sin_diagnostico':
            continue
        plagas_lista.append({
            'id': clave,
            'nombre': plaga.get('nombre', clave),
            'nombre_cientifico': plaga.get('nombre_cientifico', ''),
            'descripcion': plaga.get('descripcion', ''),
            'tipo': plaga.get('tipo', 'desconocido'),
            'severidad': plaga.get('severidad', 'Media'),
            'sintomas': plaga.get('sintomas', []),
            'afecta_hojas': plaga.get('afecta_hojas', False),
            'afecta_tuberculo': plaga.get('afecta_tuberculo', False),
            'afecta_tallo': plaga.get('afecta_tallo', False),
            'tratamientos': plaga.get('tratamientos', []),
            'prevencion': plaga.get('prevencion', []),
            'temperatura_favorable': plaga.get('temperatura_favorable', ''),
            'humedad_favorable': plaga.get('humedad_favorable', ''),
            'epoca_riesgo': plaga.get('epoca_riesgo', ''),
        })
    
    # Ordenar por severidad y nombre
    severidad_orden = {'Alta': 0, 'Media': 1, 'Baja': 2}
    plagas_lista.sort(key=lambda x: (severidad_orden.get(x['severidad'], 1), x['nombre']))
    
    return render_template('enciclopedia.html', plagas_json=json.dumps(plagas_lista, ensure_ascii=False))


# ============= UTILIDADES DEL SISTEMA EXPERTO =============

def procesar_y_guardar_consulta(usuario_id, texto):
    """Procesa la consulta con el motor experto y guarda el diagnóstico en Firebase."""
    resultado = procesar_consulta(texto, usuario_id)
    confianza_valor = max([d.get('confianza', 0) for d in resultado.get('diagnosticos', [])], default=0.0)

    if USE_FIREBASE and firebase_db.esta_listo():
        firebase_db.crear_diagnostico(
            usuario_id,
            texto,
            resultado.get('sintomas_detectados', []),
            resultado.get('diagnosticos', []),
            confianza_valor,
        )

    return resultado

# ============= RUTAS DEL SISTEMA EXPERTO =============

@api.route('/chat', methods=['GET', 'POST'])
@login_required
def chat():
    """Interfaz clásica de formulario para consulta y diagnóstico"""
    if request.method == 'GET':
        return render_template('chat.html', mensaje='', resultado=None, diagnosticos=None, sintomas=None)

    mensaje = request.form.get('mensaje', '').strip()
    if not mensaje:
        return render_template('chat.html', error='Por favor ingresa una descripción'), 400

    resultado = procesar_y_guardar_consulta(current_user.id, mensaje)

    return render_template(
        'chat.html',
        mensaje=mensaje,
        resultado=resultado,
        diagnosticos=resultado.get('diagnosticos', []),
        sintomas=resultado.get('sintomas_detectados', [])
    )


@api.route('/chatbot', methods=['GET'])
@login_required
def chatbot():
    """Vista de estilo chatbot conversacional"""
    modo_inicial = request.args.get('modo', 'texto')
    return render_template('chatbot.html', modo_inicial=modo_inicial)


@api.route('/api/chatbot', methods=['POST'])
@login_required
def api_chatbot():
    """API JSON para chatbot conversacional"""
    data = request.get_json() or {}
    texto = data.get('texto', '').strip()

    if not texto:
        return jsonify({'success': False, 'error': 'Debes enviar un texto para diagnosticar'}), 400

    resultado = procesar_y_guardar_consulta(current_user.id, texto)
    
    return jsonify({
        'success': True,
        'consulta': resultado.get('consulta', ''),
        'respuesta': resultado.get('respuesta', ''),
        'sintomas_detectados': resultado.get('sintomas_detectados', []),
        'diagnosticos': resultado.get('diagnosticos', []),
        'confianza': max([d.get('confianza', 0) for d in resultado.get('diagnosticos', [])], default=0.0),
        'timestamp': resultado.get('timestamp')
    }), 200


# ============= ENDPOINTS DE CONVERSACIÓN + OLLAMA =============

def _use_ollama():
    """Ollama enriquece las respuestas; el diagnóstico lo define el sistema experto."""
    return os.getenv('USE_OLLAMA', 'true').lower() in ('1', 'true', 'yes')


def _es_pregunta_enfermedad_generica(pregunta):
    texto = (pregunta or '').lower().strip()
    patrones = [
        r'qué enfermedad',
        r'qué plaga',
        r'qué tiene mi papa',
        r'qué le pasa a mi papa',
        r'enfermedad tiene mi papa',
        r'qué problema tiene mi papa',
    ]
    return any(re.search(p, texto) for p in patrones)


def _es_diagnostico_indeterminado(diagnosticos):
    if not diagnosticos:
        return True
    if len(diagnosticos) == 1 and float(diagnosticos[0].get('confianza', 0)) == 0.0:
        return True
    return False


def _enriquecer_con_ollama(pregunta, texto_experto, sintomas=None, diagnosticos=None):
    if not _use_ollama() or not texto_experto:
        return texto_experto, 'sistema_experto'
    enriquecida = conversador.enriquecer_diagnostico(
        pregunta, texto_experto, sintomas_detectados=sintomas, diagnosticos=diagnosticos
    )
    if enriquecida and enriquecida.get('exito'):
        return enriquecida['respuesta'], 'ollama+experto'
    return texto_experto, 'sistema_experto'


def _guardar_ctx_chat(consulta, sintomas, diagnosticos):
    session['chat_ctx'] = {
        'consulta': consulta,
        'sintomas': sintomas or [],
        'diagnosticos': diagnosticos or [],
        'timestamp': datetime.utcnow().isoformat(),
    }
    session.modified = True


def _obtener_ctx_chat():
    return session.get('chat_ctx') or {}


def _es_consulta_agricola(pregunta):
    """Detecta si conviene usar el motor experto (respuesta rápida)."""
    if extraer_sintomas(pregunta):
        return True
    claves = (
        'papa', 'papas', 'plaga', 'plagas', 'mancha', 'hoja', 'tallo',
        'tuberculo', 'síntoma', 'sintoma', 'rancha', 'gusano', 'cochinilla',
        'roya', 'tizón', 'pudrición', 'pudricion', 'cultivo', 'fertiliz',
        'tratamiento', 'fumig', 'sembr', 'cosech', 'debil', 'dañad', 'danad',
        'porque', 'causa', 'enfermedad', 'enfermedades',
    )
    texto = pregunta.lower()
    if detectar_intencion(pregunta):
        return True
    return any(k in texto for k in claves)


def _respuesta_chat_con_fallback(pregunta, usuario_id, sintomas=None, diagnosticos=None):
    """
    Saludos → local.
    Seguimiento (¿por qué?, ¿cómo trato?) → sistema experto con contexto previo.
    Consultas agrícolas → motor experto + reglas (sin Ollama por defecto).
    """
    if conversador._es_saludo(pregunta):
        return conversador._respuesta_saludo(), 'local'

    ctx = _obtener_ctx_chat()
    tiene_ctx = bool(ctx.get('diagnosticos'))
    intencion = detectar_intencion(pregunta)

    if es_pregunta_seguimiento(pregunta, tiene_ctx) or (intencion and tiene_ctx and not extraer_sintomas(pregunta)):
        texto = formatear_respuesta_seguimiento(
            intencion or 'causa',
            ctx.get('diagnosticos', []),
            ctx.get('sintomas', []),
            ctx.get('consulta', ''),
        )
        return {
            'exito': True,
            'respuesta': texto,
            'modelo': 'sistema_experto',
            'timestamp': datetime.utcnow().isoformat(),
            'fuente': 'sistema_experto',
        }, 'sistema_experto'

    if _es_pregunta_enfermedad_generica(pregunta) and not extraer_sintomas(pregunta) and not diagnosticos:
        return {
            'exito': True,
            'respuesta': (
                'No puedo determinar la enfermedad sin síntomas específicos. ' 
                'Describe manchas, hojas amarillas, tallos débiles, tubérculos dañados o sube una foto.'
            ),
            'modelo': 'sistema_experto',
            'timestamp': datetime.utcnow().isoformat(),
            'fuente': 'sistema_experto',
        }, 'sistema_experto'

    consulta_agricola = _es_consulta_agricola(pregunta) or bool(sintomas) or bool(diagnosticos)

    if consulta_agricola:
        resultado = procesar_consulta(pregunta, usuario_id)
        sintomas_det = sintomas or resultado.get('sintomas_detectados', [])
        diags = diagnosticos or resultado.get('diagnosticos', [])
        texto_experto = formatear_respuesta_plana(diags, sintomas_det)

        if diags or sintomas_det:
            _guardar_ctx_chat(pregunta, sintomas_det, diags)
            if usuario_id and diags:
                confianza_valor = max([d.get('confianza', 0) for d in diags], default=0.0)
                if USE_FIREBASE:
                    firebase_db.crear_diagnostico(
                        usuario_id, pregunta, sintomas_det, diags, confianza_valor
                    )
                else:
                    diag_row = Diagnostico(
                        usuario_id=usuario_id,
                        consulta=pregunta,
                        sintomas_detectados=json.dumps(sintomas_det),
                        diagnostico=json.dumps([
                            {
                                'nombre': d.get('nombre'),
                                'confianza': d.get('confianza'),
                                'severidad': d.get('severidad'),
                            }
                            for d in diags
                        ]),
                        confianza=confianza_valor,
                    )
                    db.session.add(diag_row)
                    db.session.commit()

        if _es_diagnostico_indeterminado(diags):
            texto_final, fuente = texto_experto, 'sistema_experto'
        else:
            texto_final, fuente = _enriquecer_con_ollama(
                pregunta, texto_experto, sintomas_det, diags
            )
        modelo = 'ollama+experto' if fuente == 'ollama+experto' else 'sistema_experto'

        return {
            'exito': True,
            'respuesta': texto_final,
            'modelo': modelo,
            'timestamp': resultado.get('timestamp', datetime.utcnow().isoformat()),
            'fuente': fuente,
        }, fuente

    if _use_ollama():
        respuesta_ia = conversador.generar_respuesta(pregunta)
        if respuesta_ia.get('exito'):
            return respuesta_ia, respuesta_ia.get('fuente', 'ollama')

    resultado = procesar_consulta(pregunta, usuario_id)
    texto = formatear_respuesta_plana(
        resultado.get('diagnosticos', []),
        resultado.get('sintomas_detectados', []),
    )
    if resultado.get('diagnosticos'):
        _guardar_ctx_chat(pregunta, resultado.get('sintomas_detectados', []), resultado.get('diagnosticos', []))

    return {
        'exito': True,
        'respuesta': texto,
        'modelo': 'sistema_experto',
        'timestamp': resultado.get('timestamp', datetime.utcnow().isoformat()),
        'fuente': 'sistema_experto',
    }, 'sistema_experto'


@api.route('/api/chat-texto', methods=['POST'])
@login_required
def api_chat_texto():
    """
    Chat conversacional: Ollama + respaldo del sistema experto.
    """
    data = request.get_json() or {}
    pregunta = data.get('pregunta', '').strip()

    if not pregunta:
        return jsonify({'success': False, 'error': 'Envía una pregunta'}), 400

    respuesta, fuente = _respuesta_chat_con_fallback(pregunta, current_user.id)

    return jsonify({
        'success': True,
        'pregunta': pregunta,
        'respuesta': respuesta.get('respuesta'),
        'modelo': respuesta.get('modelo'),
        'fuente': fuente,
        'timestamp': respuesta.get('timestamp'),
    }), 200


@api.route('/api/chat-imagen', methods=['POST'])
@login_required
def api_chat_imagen():
    """
    Análisis de imagen + conversación
    Sube una foto y el sistema detecta plagas + responde preguntas
    """
    
    # Validar archivo
    if 'imagen' not in request.files:
        return jsonify({'success': False, 'error': 'Archivo de imagen requerido'}), 400
    
    archivo_imagen = request.files['imagen']
    pregunta = request.form.get('pregunta', '').strip()
    
    if not analizador_visual.es_imagen_valida(archivo_imagen):
        return jsonify({'success': False, 'error': 'Formato de imagen no válido (jpg, png, etc.)'}), 400
    
    # Analizar imagen (detecciones YOLO + clasificación CNN por ROI)
    result_vision = analizador_visual.analizar_combinado(archivo_imagen, aplicar_cnn=True)
    
    if not result_vision.get('exito'):
        return jsonify({
            'success': False,
            'error': result_vision.get('detalles', 'Error analizando imagen')
        }), 500
    
    detecciones = result_vision.get('detecciones', [])
    # Si las detecciones incluyen predicciones CNN por ROI, elegir la de mayor confianza
    resultado_cnn = result_vision.get('cnn') or {}
    if not resultado_cnn and detecciones:
        mejores = [d.get('cnn') for d in detecciones if isinstance(d, dict) and d.get('cnn')]
        if mejores:
            def _conf_val(r):
                try:
                    return float(r.get('confianza', 0))
                except Exception:
                    return 0.0
            resultado_cnn = max(mejores, key=_conf_val)
        else:
            resultado_cnn = {}

    # Diagnóstico: CNN convolucional + motor experto (reglas + tratamiento)
    resultado_motor = procesar_desde_cnn(resultado_cnn, pregunta)
    texto_experto = resultado_motor.get('respuesta_plana') or formatear_respuesta_plana(
        resultado_motor.get('diagnosticos', []),
        resultado_motor.get('sintomas_detectados', []),
    )
    if _es_diagnostico_indeterminado(resultado_motor.get('diagnosticos', [])):
        texto_respuesta, fuente_chat = texto_experto, 'sistema_experto'
    else:
        texto_respuesta, fuente_chat = _enriquecer_con_ollama(
            pregunta or '¿Qué enfermedad tiene mi papa?',
            texto_experto,
            resultado_motor.get('sintomas_detectados', []),
            resultado_motor.get('diagnosticos', []),
        )

    if resultado_motor.get('diagnosticos'):
        _guardar_ctx_chat(
            pregunta or 'Análisis de imagen de papa',
            resultado_motor.get('sintomas_detectados', []),
            resultado_motor.get('diagnosticos', []),
        )

    confianza_valor = max(
        [d.get('confianza', 0) for d in resultado_motor.get('diagnosticos', [])],
        default=0.0,
    )

    if resultado_motor.get('diagnosticos'):
        consulta_guardada = pregunta or f"Imagen — {resultado_cnn.get('nombre', 'análisis CNN')}"
        if USE_FIREBASE:
            firebase_db.crear_diagnostico(
                current_user.id,
                consulta_guardada,
                resultado_motor.get('sintomas_detectados', []),
                resultado_motor.get('diagnosticos', []),
                confianza_valor,
            )
        else:
            diagnostico = Diagnostico(
                usuario_id=current_user.id,
                consulta=consulta_guardada,
                sintomas_detectados=json.dumps(resultado_motor.get('sintomas_detectados', [])),
                diagnostico=json.dumps([
                    {
                        'nombre': d.get('nombre'),
                        'confianza': d.get('confianza'),
                        'severidad': d.get('severidad'),
                    }
                    for d in resultado_motor.get('diagnosticos', [])
                ]),
                confianza=confianza_valor,
            )
            db.session.add(diagnostico)
            db.session.commit()

    return jsonify({
        'success': True,
        'imagen_info': result_vision.get('imagen_info'),
        'detecciones': detecciones,
        'cnn': resultado_cnn,
        'cantidad_detecciones': result_vision.get('cantidad', 0),
        'detalles_vision': result_vision.get('detalles'),
        'respuesta': texto_respuesta,
        'respuesta_conversacional': texto_respuesta,
        'diagnosticos': resultado_motor.get('diagnosticos', []),
        'sintomas_detectados': resultado_motor.get('sintomas_detectados', []),
        'fuente': fuente_chat if fuente_chat != 'sistema_experto' else 'modelo+sistema_experto',
        'timestamp': datetime.utcnow().isoformat(),
    }), 200

# ============= API REST (Para aplicación móvil) =============

@api.route('/api/diagnostico', methods=['POST'])
@login_required
def api_diagnostico():
    """API REST para diagnóstico (usada por app móvil)"""
    data = request.get_json()
    
    if not data or 'texto' not in data:
        return jsonify({'error': 'Campo "texto" requerido'}), 400
    
    texto = data.get('texto', '').strip()
    
    if not texto:
        return jsonify({'error': 'El texto no puede estar vacío'}), 400
    
    # Procesar consulta
    resultado = procesar_consulta(texto, current_user.id)
    
    # Guardar diagnóstico
    diags_list = resultado.get('diagnosticos', [])
    confianza_valor = max([d.get('confianza', 0) for d in diags_list], default=0.0)

    if USE_FIREBASE:
        firebase_db.crear_diagnostico(
            current_user.id,
            texto,
            resultado.get('sintomas_detectados', []),
            resultado.get('diagnosticos', []),
            confianza_valor
        )
    else:
        diagnostico = Diagnostico(
            usuario_id=current_user.id,
            consulta=texto,
            sintomas_detectados=json.dumps(resultado.get('sintomas_detectados', [])),
            diagnostico=json.dumps([
                {
                    'nombre': d['nombre'],
                    'confianza': d['confianza'],
                    'severidad': d.get('severidad'),
                    'tratamiento': d.get('tratamiento', [])
                }
                for d in resultado.get('diagnosticos', [])
            ]),
            confianza=confianza_valor
        )
        db.session.add(diagnostico)
        db.session.commit()
    
    diagnostico_id = None
    if not USE_FIREBASE:
        diagnostico_id = diagnostico.id

    return jsonify({
        'success': True,
        'diagnostico_id': diagnostico_id,
        'texto': texto,
        'sintomas_detectados': resultado.get('sintomas_detectados', []),
        'diagnosticos': [
            {
                'nombre': d['nombre'],
                'confianza': round(d['confianza'] * 100, 2),
                'severidad': d.get('severidad'),
                'descripcion': d.get('descripcion'),
                'tratamiento': d.get('tratamiento', []),
                'causa': d.get('causa'),
                'condiciones': d.get('condiciones')
            }
            for d in resultado.get('diagnosticos', [])
        ]
    }), 200

@api.route('/api/historial', methods=['GET'])
@login_required
def api_historial():
    """Obtiene el historial de diagnósticos del usuario"""
    limite = request.args.get('limit', 20, type=int)
    
    if USE_FIREBASE:
        diagnosticos = firebase_db.obtener_diagnosticos(current_user.id, limite=limite)
        return jsonify({
            'success': True,
            'total': len(diagnosticos),
            'diagnosticos': [
                {
                    'id': d.get('id'),
                    'consulta': d.get('consulta', '')[:100] + '...' if len(d.get('consulta', '')) > 100 else d.get('consulta', ''),
                    'confianza': round(d.get('confianza', 0) * 100, 2),
                    'fecha': d.get('fecha_creacion'),
                    'diagnostico': d.get('diagnosticos', [])
                }
                for d in diagnosticos
            ]
        }), 200

    diagnosticos = Diagnostico.query.filter_by(usuario_id=current_user.id)\
        .order_by(Diagnostico.fecha_creacion.desc()).limit(limite).all()
    
    return jsonify({
        'success': True,
        'total': len(diagnosticos),
        'diagnosticos': [
            {
                'id': d.id,
                'consulta': d.consulta[:100] + '...' if len(d.consulta) > 100 else d.consulta,
                'confianza': round(d.confianza * 100, 2),
                'fecha': d.fecha_creacion.strftime('%Y-%m-%d %H:%M:%S'),
                'diagnostico': json.loads(d.diagnostico) if d.diagnostico else []
            }
            for d in diagnosticos
        ]
    }), 200

@api.route('/api/diagnostico/<string:id>', methods=['GET'])
@login_required
def api_diagnostico_detalle(id):
    """Obtiene los detalles de un diagnóstico específico"""
    if USE_FIREBASE:
        diagnostico = firebase_db.obtener_diagnostico(id, current_user.id)
        if not diagnostico:
            return jsonify({'error': 'Diagnóstico no encontrado'}), 404

        return jsonify({
            'success': True,
            'id': diagnostico.get('id'),
            'consulta': diagnostico.get('consulta'),
            'sintomas_detectados': diagnostico.get('sintomas_detectados', []),
            'diagnosticos': diagnostico.get('diagnosticos', []),
            'confianza': round(diagnostico.get('confianza', 0) * 100, 2),
            'fecha': diagnostico.get('fecha_creacion')
        }), 200

    diagnostico = Diagnostico.query.get(id)
    
    if not diagnostico or diagnostico.usuario_id != current_user.id:
        return jsonify({'error': 'Diagnóstico no encontrado'}), 404
    
    return jsonify({
        'success': True,
        'id': diagnostico.id,
        'consulta': diagnostico.consulta,
        'sintomas_detectados': json.loads(diagnostico.sintomas_detectados) if diagnostico.sintomas_detectados else [],
        'diagnosticos': json.loads(diagnostico.diagnostico) if diagnostico.diagnostico else [],
        'confianza': round(diagnostico.confianza * 100, 2),
        'fecha': diagnostico.fecha_creacion.strftime('%Y-%m-%d %H:%M:%S')
    }), 200

# ============= ENTRENAMIENTO DEL MODELO =============

@api.route('/api/training/agregar', methods=['POST'])
@login_required
def agregar_training_sample():
    """Agrega una muestra de entrenamiento"""
    data = request.get_json()
    
    campos_requeridos = ['texto', 'sintomas', 'plaga_esperada']
    if not all(campo in data for campo in campos_requeridos):
        return jsonify({'error': f'Campos requeridos: {", ".join(campos_requeridos)}'}), 400
    
    # Crear muestra de entrenamiento
    if USE_FIREBASE:
        success, sample_id = firebase_db.agregar_training_sample(
            current_user.id,
            data['texto'],
            data['sintomas'],
            data['plaga_esperada']
        )
        if not success:
            return jsonify({'error': 'Error al guardar muestra de entrenamiento'}), 500

        return jsonify({
            'success': True,
            'id': sample_id,
            'mensaje': 'Muestra de entrenamiento agregada correctamente'
        }), 201

    sample = TrainingSample(
        texto=data['texto'],
        sintomas=json.dumps(data['sintomas']) if isinstance(data['sintomas'], list) else data['sintomas'],
        plaga_esperada=data['plaga_esperada'],
        usuario_id=current_user.id
    )
    
    db.session.add(sample)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'id': sample.id,
        'mensaje': 'Muestra de entrenamiento agregada correctamente'
    }), 201

@api.route('/api/training/muestras', methods=['GET'])
@login_required
def obtener_training_samples():
    """Obtiene las muestras de entrenamiento del usuario"""
    if USE_FIREBASE:
        samples = firebase_db.obtener_training_samples(current_user.id)
        return jsonify({
            'success': True,
            'total': len(samples),
            'muestras': [
                {
                    'id': s.get('id'),
                    'texto': s.get('texto'),
                    'sintomas': s.get('sintomas', []),
                    'plaga_esperada': s.get('plaga_esperada'),
                    'fecha': s.get('fecha_creacion')
                }
                for s in samples
            ]
        }), 200

    samples = TrainingSample.query.filter_by(usuario_id=current_user.id)\
        .order_by(TrainingSample.fecha_creacion.desc()).all()
    
    return jsonify({
        'success': True,
        'total': len(samples),
        'muestras': [
            {
                'id': s.id,
                'texto': s.texto,
                'sintomas': json.loads(s.sintomas) if isinstance(s.sintomas, str) else s.sintomas,
                'plaga_esperada': s.plaga_esperada,
                'fecha': s.fecha_creacion.strftime('%Y-%m-%d %H:%M:%S')
            }
            for s in samples
        ]
    }), 200

# ============= RUTAS DE PERFIL =============

@api.route('/perfil')
@login_required
def perfil():
    return render_template('perfil.html', usuario=current_user)

@api.route('/api/perfil/actualizar', methods=['POST'])
@login_required
def actualizar_perfil():
    """Actualiza la información del perfil del usuario"""
    data = request.get_json()
    
    if 'nombre_completo' in data:
        current_user.nombre_completo = data['nombre_completo']
    
    if 'email' in data:
        # Verificar que el email no esté registrado por otro usuario
        if Usuario.query.filter_by(email=data['email']).filter(Usuario.id != current_user.id).first():
            return jsonify({'error': 'El email ya está en uso'}), 400
        current_user.email = data['email']
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'mensaje': 'Perfil actualizado correctamente',
        'usuario': {
            'usuario': current_user.usuario,
            'email': current_user.email,
            'nombre_completo': current_user.nombre_completo
        }
    }), 200

# ============= ESTADO DEL SISTEMA =============

@api.route('/api/estado', methods=['GET'])
def api_estado():
    """Indica qué componentes están activos (modelos, Ollama)."""
    from sistema_experto.modelo_entrenado import clasificador_entrenado
    from sistema_experto.cnn_plagas import clasificador_cnn
    from sistema_experto.vision import analizador_visual

    return jsonify({
        'success': True,
        'modelo_entrenado_tm': clasificador_entrenado.cargado,
        'cnn_pytorch': clasificador_cnn.cargado,
        'yolo_custom': analizador_visual.cargado,
        'ollama': conversador._verificar_ollama(),
        'use_ollama': _use_ollama(),
        'etiquetas_tm': clasificador_entrenado.etiquetas,
    }), 200


# ============= ESTADÍSTICAS =============

@api.route('/api/estadisticas', methods=['GET'])
@login_required
def estadisticas():
    """Obtiene estadísticas de diagnósticos del usuario"""
    if USE_FIREBASE:
        stats = firebase_db.obtener_estadisticas(current_user.id)
        return jsonify({
            'success': True,
            'total_diagnosticos': stats.get('total_diagnosticos', 0),
            'plagas_frecuentes': stats.get('plagas_frecuentes', []),
            'confianza_promedio': stats.get('confianza_promedio', 0)
        }), 200

    total_diagnosticos = Diagnostico.query.filter_by(usuario_id=current_user.id).count()
    
    # Diagnóstico más frecuente
    diagnosticos_raw = Diagnostico.query.filter_by(usuario_id=current_user.id).all()
    plagas_frecuentes = {}
    
    for diag in diagnosticos_raw:
        try:
            diags = json.loads(diag.diagnostico)
            if diags:
                plaga = diags[0]['nombre']
                plagas_frecuentes[plaga] = plagas_frecuentes.get(plaga, 0) + 1
        except:
            pass
    
    return jsonify({
        'success': True,
        'total_diagnosticos': total_diagnosticos,
        'plagas_frecuentes': sorted(plagas_frecuentes.items(), key=lambda x: x[1], reverse=True)[:5],
        'confianza_promedio': round(
            sum(d.confianza for d in diagnosticos_raw) / len(diagnosticos_raw) * 100
            if diagnosticos_raw else 0, 2
        )
    }), 200
