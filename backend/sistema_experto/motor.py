import json
from datetime import datetime
from sistema_experto.nlp import extraer_sintomas
from sistema_experto.inferencia import diagnosticar

def procesar_consulta(texto, usuario_id=None):
    """
    Procesa una consulta en lenguaje natural y retorna un diagnóstico.
    
    Args:
        texto (str): Consulta del usuario
        usuario_id (int): ID del usuario (opcional, para guardar en BD)
    
    Returns:
        dict: Diagnóstico con estructura completa
    """
    if not texto or not isinstance(texto, str):
        return {
            'exito': False,
            'respuesta': 'Por favor ingresa una descripción válida del problema.',
            'respuesta_plana': 'Por favor ingresa una descripción válida del problema.',
            'sintomas_detectados': [],
            'diagnosticos': [],
            'timestamp': datetime.utcnow().isoformat()
        }
    
    # Extraer síntomas usando NLP
    sintomas = extraer_sintomas(texto)
    
    # Diagnosticar usando reglas de inferencia
    resultados = diagnosticar(sintomas)
    
    # Formatear respuesta
    respuesta = _formatear_respuesta(resultados, sintomas)
    
    return {
        'exito': True,
        'consulta': texto,
        'respuesta': respuesta,
        'respuesta_plana': formatear_respuesta_plana(resultados, sintomas),
        'sintomas_detectados': sintomas,
        'diagnosticos': resultados,
        'timestamp': datetime.utcnow().isoformat()
    }

def _formatear_respuesta(diagnosticos, sintomas_detectados):
    """
    Formatea los diagnósticos en una respuesta legible.
    
    Args:
        diagnosticos (list): Lista de diagnósticos
        sintomas_detectados (list): Síntomas que se detectaron
    
    Returns:
        str: Respuesta formateada
    """
    if not diagnosticos:
        return "No se pudo determinar la plaga. Describe mejor los síntomas."
    
    respuesta = "<div class='diagnostico-container'>\n"
    
    # Mostrar síntomas detectados
    respuesta += "<div class='sintomas-section'>\n"
    respuesta += "<h4>📋 Síntomas Detectados:</h4>\n"
    if sintomas_detectados:
        respuesta += "<ul>\n"
        for sintoma in sintomas_detectados:
            sintoma_legible = syntoma_legible(sintoma)
            respuesta += f"<li>{sintoma_legible}</li>\n"
        respuesta += "</ul>\n"
    else:
        respuesta += "<p><em>No se detectaron síntomas específicos.</em></p>\n"
    respuesta += "</div>\n"
    
    # Mostrar diagnósticos
    respuesta += "<div class='diagnosticos-section'>\n"
    respuesta += "<h4>🔍 Diagnósticos Sugeridos:</h4>\n"
    
    for i, plaga in enumerate(diagnosticos, 1):
        confianza_pct = int(plaga['confianza'] * 100)
        color_confianza = _get_color_confianza(plaga['confianza'])
        
        respuesta += f"<div class='diagnostico-item' style='border-left: 4px solid {color_confianza}'>\n"
        respuesta += f"<h5>{i}. {plaga['nombre']}</h5>\n"
        respuesta += f"<p><strong>Confianza:</strong> <span style='color: {color_confianza}'>{confianza_pct}%</span></p>\n"
        respuesta += f"<p><strong>Severidad:</strong> {plaga.get('severidad', 'Desconocida')}</p>\n"
        respuesta += f"<p><strong>Descripción:</strong> {plaga.get('descripcion', '')}</p>\n"
        respuesta += f"<p><strong>Causa:</strong> {plaga.get('causa', '')}</p>\n"
        respuesta += f"<p><strong>Condiciones:</strong> {plaga.get('condiciones', '')}</p>\n"
        
        # Síntomas coincidentes
        if plaga.get('sintomas_coincidentes'):
            respuesta += "<p><strong>✓ Síntomas coincidentes:</strong> "
            sintomas_str = ", ".join([syntoma_legible(s) for s in plaga['sintomas_coincidentes']])
            respuesta += f"{sintomas_str}</p>\n"
        
        # Síntomas faltantes
        if plaga.get('sintomas_faltantes') and confianza_pct < 100:
            respuesta += "<p><strong>⚠ Síntomas esperados no detectados:</strong> "
            sintomas_str = ", ".join([syntoma_legible(s) for s in plaga['sintomas_faltantes']])
            respuesta += f"{sintomas_str}</p>\n"
        
        # Tratamiento
        respuesta += "<p><strong>💊 Tratamiento Recomendado:</strong></p>\n"
        respuesta += "<ul>\n"
        for tratamiento in plaga.get('tratamiento', []):
            respuesta += f"<li>{tratamiento}</li>\n"
        respuesta += "</ul>\n"
        
        respuesta += "</div>\n"
    
    respuesta += "</div>\n</div>\n"
    
    return respuesta

def syntoma_legible(sintoma):
    """Convierte un código de síntoma a texto legible"""
    mapa = {
        'raices_danadas': 'Raíces dañadas',
        'planta_debil': 'Planta débil',
        'manchas_hojas': 'Manchas en hojas',
        'humedad_alta': 'Humedad alta',
        'crecimiento_lento': 'Crecimiento lento',
        'tuberculos_danados': 'Tubérculos dañados',
        'pudricion': 'Pudrición',
        'galerias_hojas': 'Galerías en hojas',
        'agujeros_hojas': 'Agujeros en hojas',
        'hoja_amarilla': 'Hojas amarillas',
        'hoja_enrollada': 'Hojas enrolladas',
        'hoja_palida': 'Hojas pálidas',
        'insectos_visibles': 'Insectos visibles',
        'manchas_negras': 'Manchas negras',
        'líneas_blancas': 'Líneas blancas',
        'protuberancias': 'Protuberancias',
        'olor_desagradable': 'Olor desagradable',
        'melaza': 'Sustancia pegajosa',
    }
    return mapa.get(sintoma, sintoma.replace('_', ' ').title())

def _get_color_confianza(confianza):
    """Retorna un color basado en el nivel de confianza"""
    if confianza >= 0.8:
        return '#28a745'  # Verde - Alta confianza
    elif confianza >= 0.6:
        return '#ffc107'  # Amarillo - Confianza media
    elif confianza >= 0.4:
        return '#fd7e14'  # Naranja - Confianza baja
    else:
        return '#dc3545'  # Rojo - Muy baja confianza


def formatear_respuesta_plana(diagnosticos, sintomas_detectados):
    """Versión en texto plano para el chatbot (sin HTML)."""
    if not diagnosticos:
        if sintomas_detectados:
            sintomas = ', '.join(syntoma_legible(s) for s in sintomas_detectados)
            return (
                f'Detecté estos síntomas: {sintomas}. '
                'Aún no alcanzo un diagnóstico claro; describe más detalles '
                '(color de manchas, parte de la planta afectada, humedad del suelo).'
            )
        return (
            'No identifiqué una plaga concreta. Describe síntomas como: '
            'manchas en hojas, tallos débiles, tubérculos dañados, insectos visibles, etc.'
        )

    lineas = []
    if sintomas_detectados:
        sintomas = ', '.join(syntoma_legible(s) for s in sintomas_detectados)
        lineas.append(f'Síntomas detectados: {sintomas}')
        lineas.append('')

    lineas.append('Diagnósticos sugeridos:')
    for i, plaga in enumerate(diagnosticos[:3], 1):
        confianza_pct = int(plaga.get('confianza', 0) * 100)
        lineas.append(f"{i}. {plaga['nombre']} ({confianza_pct}% confianza)")
        if plaga.get('descripcion'):
            lineas.append(f"   {plaga['descripcion']}")
        if plaga.get('causa'):
            lineas.append(f"   Causa: {plaga['causa']}")
        tratamientos = plaga.get('tratamiento') or []
        if tratamientos:
            lineas.append('   Tratamiento:')
            for t in tratamientos[:4]:
                lineas.append(f'   - {t}')
        lineas.append('')

    lineas.append('Puedes preguntar: "¿por qué se da esto?" o "¿cómo lo trato?"')
    return '\n'.join(lineas).strip()


def procesar_desde_cnn(resultado_cnn, texto_adicional=''):
    """
    Combina predicción CNN + motor experto por reglas.
    La CNN aporta síntomas; el experto da diagnóstico y tratamiento.
    """
    from base_conocimiento.plagas import plagas

    sintomas_cnn = list(resultado_cnn.get('sintomas_sugeridos') or [])
    sintomas_texto = extraer_sintomas(texto_adicional) if texto_adicional else []
    sintomas = list(dict.fromkeys(sintomas_cnn + sintomas_texto))

    resultados = diagnosticar(sintomas)
    clase_cnn = resultado_cnn.get('clase')
    conf_cnn = float(resultado_cnn.get('confianza', 0)) / 100.0

    if clase_cnn and clase_cnn != 'sano' and clase_cnn in plagas:
        plaga_kb = plagas[clase_cnn]
        boost = max(conf_cnn, 0.55)
        diag_cnn = {
            'clave': clase_cnn,
            'nombre': plaga_kb['nombre'],
            'descripcion': plaga_kb.get('descripcion', ''),
            'confianza': round(boost, 3),
            'sintomas_coincidentes': [s for s in plaga_kb.get('sintomas', []) if s in sintomas],
            'sintomas_faltantes': [s for s in plaga_kb.get('sintomas', []) if s not in sintomas],
            'tratamiento': plaga_kb.get('tratamiento', []),
            'severidad': plaga_kb.get('severidad', 'Desconocida'),
            'causa': plaga_kb.get('causa', ''),
            'condiciones': plaga_kb.get('condiciones', ''),
            'fuente_cnn': True,
        }
        claves = {r.get('clave') for r in resultados}
        if clase_cnn in claves:
            resultados = [r for r in resultados if r.get('clave') != clase_cnn]
        resultados.insert(0, diag_cnn)
        resultados.sort(key=lambda x: x['confianza'], reverse=True)

    metodo = resultado_cnn.get('metodo', 'cnn')
    nombre_cnn = resultado_cnn.get('nombre', clase_cnn or '')
    consulta = texto_adicional or f'Análisis de imagen — CNN: {nombre_cnn}'

    respuesta = _formatear_respuesta(resultados, sintomas)
    prefijo = ''
    if metodo == 'modelo_entrenado':
        prefijo = (
            f"🧠 Modelo entrenado: {resultado_cnn.get('etiqueta_modelo', nombre_cnn)} "
            f"→ {nombre_cnn} ({resultado_cnn.get('confianza', 0)}%)\n\n"
        )
    elif metodo == 'cnn':
        prefijo = f"🧠 Red neuronal convolucional (CNN): {nombre_cnn} ({resultado_cnn.get('confianza', 0)}%)\n\n"
    elif metodo == 'heuristica_color':
        prefijo = f"🔬 Análisis visual preliminar: {nombre_cnn}. Entrena la CNN con fotos reales para mayor precisión.\n\n"

    return {
        'exito': True,
        'consulta': consulta,
        'respuesta': prefijo + respuesta if prefijo else respuesta,
        'respuesta_plana': formatear_respuesta_plana(resultados, sintomas),
        'sintomas_detectados': sintomas,
        'diagnosticos': resultados,
        'cnn': resultado_cnn,
        'timestamp': datetime.utcnow().isoformat(),
    }
