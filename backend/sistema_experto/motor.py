"""
Motor del Sistema Experto de Plagas de Papa
Coordina NLP, inferencia y generacion de respuestas con tratamientos detallados
"""

import json
from datetime import datetime
from sistema_experto.nlp import extraer_sintomas, analizar_consulta_completa, detectar_enfermedad_directa
from sistema_experto.inferencia import diagnosticar
from base_conocimiento.plagas import plagas, obtener_sintoma_legible, SINTOMAS_LEGIBLES


def procesar_consulta(texto, usuario_id=None):
    """
    Procesa una consulta en lenguaje natural y retorna un diagnostico completo.
    
    Args:
        texto (str): Consulta del usuario
        usuario_id (int): ID del usuario (opcional)
    
    Returns:
        dict: Diagnostico con estructura completa
    """
    if not texto or not isinstance(texto, str):
        return {
            'exito': False,
            'respuesta': 'Por favor ingresa una descripcion valida del problema.',
            'respuesta_plana': 'Por favor ingresa una descripcion valida del problema.',
            'sintomas_detectados': [],
            'diagnosticos': [],
            'timestamp': datetime.utcnow().isoformat()
        }
    
    # Analizar consulta completa (sintomas + contexto + enfermedades mencionadas)
    analisis = analizar_consulta_completa(texto)
    sintomas = analisis['sintomas']
    enfermedades_mencionadas = analisis.get('enfermedades_mencionadas', [])
    
    # Diagnosticar usando reglas de inferencia
    resultados = diagnosticar(sintomas)
    
    # Si el usuario menciono una enfermedad directamente, priorizarla
    if enfermedades_mencionadas:
        resultados = priorizar_enfermedades_mencionadas(resultados, enfermedades_mencionadas, sintomas)
    
    # Formatear respuesta con tratamientos detallados
    respuesta = _formatear_respuesta(resultados, sintomas)
    
    return {
        'exito': True,
        'consulta': texto,
        'respuesta': respuesta,
        'respuesta_plana': formatear_respuesta_plana(resultados, sintomas),
        'sintomas_detectados': sintomas,
        'diagnosticos': resultados,
        'contexto': analisis.get('contexto', {}),
        'timestamp': datetime.utcnow().isoformat()
    }


def priorizar_enfermedades_mencionadas(resultados, enfermedades_mencionadas, sintomas):
    """Ajusta resultados cuando el usuario menciona una enfermedad especifica"""
    for enfermedad_clave in enfermedades_mencionadas:
        if enfermedad_clave in plagas:
            plaga_info = plagas[enfermedad_clave]
            
            # Verificar si ya esta en resultados
            ya_incluida = any(r.get('clave') == enfermedad_clave for r in resultados)
            
            if not ya_incluida:
                # Agregar la enfermedad mencionada con confianza moderada
                sintomas_plaga = set(plaga_info.get('sintomas', []))
                sintomas_set = set(sintomas)
                coincidencias = sintomas_plaga.intersection(sintomas_set)
                
                nuevo_diag = {
                    'clave': enfermedad_clave,
                    'nombre': plaga_info['nombre'],
                    'descripcion': plaga_info.get('descripcion', ''),
                    'causa': plaga_info.get('causa', ''),
                    'condiciones': plaga_info.get('condiciones', ''),
                    'confianza': max(0.6, len(coincidencias) / max(len(sintomas_plaga), 1)),
                    'severidad': plaga_info.get('severidad', 'Desconocida'),
                    'tratamiento': plaga_info.get('tratamiento', []),
                    'receta_tratamiento': plaga_info.get('receta_tratamiento', {}),
                    'prevencion': plaga_info.get('prevencion', []),
                    'sintomas_coincidentes': list(coincidencias),
                    'sintomas_faltantes': list(sintomas_plaga - sintomas_set),
                    'mencionada_por_usuario': True
                }
                resultados.insert(0, nuevo_diag)
            else:
                # Aumentar confianza de la enfermedad mencionada
                for r in resultados:
                    if r.get('clave') == enfermedad_clave:
                        r['confianza'] = min(r['confianza'] + 0.15, 0.95)
                        r['mencionada_por_usuario'] = True
    
    # Reordenar por confianza
    resultados.sort(key=lambda x: x.get('confianza', 0), reverse=True)
    return resultados


def _formatear_respuesta(diagnosticos, sintomas_detectados):
    """
    Formatea los diagnosticos en una respuesta HTML legible con tratamientos detallados.
    """
    if not diagnosticos:
        return _respuesta_sin_diagnostico(sintomas_detectados)
    
    respuesta = "<div class='diagnostico-container'>\n"
    
    # Seccion de sintomas detectados
    respuesta += "<div class='sintomas-section'>\n"
    respuesta += "<h4>Sintomas Detectados:</h4>\n"
    if sintomas_detectados:
        respuesta += "<ul class='sintomas-lista'>\n"
        for sintoma in sintomas_detectados:
            sintoma_legible = obtener_sintoma_legible(sintoma)
            respuesta += f"<li>{sintoma_legible}</li>\n"
        respuesta += "</ul>\n"
    else:
        respuesta += "<p><em>No se detectaron sintomas especificos en la descripcion.</em></p>\n"
    respuesta += "</div>\n"
    
    # Seccion de diagnosticos
    respuesta += "<div class='diagnosticos-section'>\n"
    respuesta += "<h4>Diagnosticos Sugeridos:</h4>\n"
    
    for i, plaga in enumerate(diagnosticos[:3], 1):
        confianza_pct = int(plaga.get('confianza', 0) * 100)
        color_confianza = _get_color_confianza(plaga.get('confianza', 0))
        severidad = plaga.get('severidad', 'Desconocida')
        severidad_color = _get_color_severidad(severidad)
        
        respuesta += f"<div class='diagnostico-item' style='border-left: 4px solid {color_confianza}'>\n"
        respuesta += f"<h5>{i}. {plaga['nombre']}</h5>\n"
        respuesta += f"<div class='diagnostico-meta'>"
        respuesta += f"<span class='badge' style='background-color: {color_confianza}'>{confianza_pct}% Confianza</span> "
        respuesta += f"<span class='badge' style='background-color: {severidad_color}'>Severidad: {severidad}</span>"
        respuesta += "</div>\n"
        
        if plaga.get('descripcion'):
            respuesta += f"<p><strong>Descripcion:</strong> {plaga['descripcion']}</p>\n"
        
        if plaga.get('causa'):
            respuesta += f"<p><strong>Causa:</strong> {plaga['causa']}</p>\n"
        
        if plaga.get('condiciones'):
            respuesta += f"<p><strong>Condiciones favorables:</strong> {plaga['condiciones']}</p>\n"
        
        # Sintomas coincidentes y faltantes
        if plaga.get('sintomas_coincidentes'):
            sintomas_str = ", ".join([obtener_sintoma_legible(s) for s in plaga['sintomas_coincidentes']])
            respuesta += f"<p><strong>Sintomas coincidentes:</strong> {sintomas_str}</p>\n"
        
        if plaga.get('sintomas_faltantes') and confianza_pct < 90:
            sintomas_str = ", ".join([obtener_sintoma_legible(s) for s in plaga['sintomas_faltantes'][:4]])
            respuesta += f"<p><strong>Sintomas esperados no mencionados:</strong> {sintomas_str}</p>\n"
        
        # Tratamiento recomendado
        tratamientos = plaga.get('tratamiento', [])
        if tratamientos:
            respuesta += "<div class='tratamiento-section'>\n"
            respuesta += "<p><strong>Tratamiento Recomendado:</strong></p>\n"
            respuesta += "<ul>\n"
            for tratamiento in tratamientos[:5]:
                respuesta += f"<li>{tratamiento}</li>\n"
            respuesta += "</ul>\n"
            respuesta += "</div>\n"
        
        # Receta de tratamiento detallada (si existe)
        recetas = plaga.get('receta_tratamiento', {})
        if recetas:
            respuesta += "<div class='receta-section'>\n"
            respuesta += "<details>\n"
            respuesta += "<summary><strong>Ver recetas detalladas de tratamiento</strong></summary>\n"
            for tipo_receta, receta in recetas.items():
                respuesta += f"<div class='receta-item'>\n"
                respuesta += f"<h6>{receta.get('nombre', tipo_receta.replace('_', ' ').title())}</h6>\n"
                if receta.get('ingredientes'):
                    respuesta += "<p><strong>Ingredientes:</strong></p><ul>\n"
                    for ing in receta['ingredientes']:
                        respuesta += f"<li>{ing}</li>\n"
                    respuesta += "</ul>\n"
                if receta.get('preparacion'):
                    respuesta += f"<p><strong>Preparacion:</strong> {receta['preparacion']}</p>\n"
                if receta.get('aplicacion'):
                    respuesta += f"<p><strong>Aplicacion:</strong> {receta['aplicacion']}</p>\n"
                if receta.get('precauciones'):
                    respuesta += f"<p><strong>Precauciones:</strong> {receta['precauciones']}</p>\n"
                respuesta += "</div>\n"
            respuesta += "</details>\n"
            respuesta += "</div>\n"
        
        # Medidas de prevencion
        prevencion = plaga.get('prevencion', [])
        if prevencion:
            respuesta += "<div class='prevencion-section'>\n"
            respuesta += "<details>\n"
            respuesta += "<summary><strong>Medidas de prevencion</strong></summary>\n"
            respuesta += "<ul>\n"
            for medida in prevencion[:5]:
                respuesta += f"<li>{medida}</li>\n"
            respuesta += "</ul>\n"
            respuesta += "</details>\n"
            respuesta += "</div>\n"
        
        respuesta += "</div>\n"
    
    respuesta += "</div>\n</div>\n"
    
    return respuesta


def _respuesta_sin_diagnostico(sintomas_detectados):
    """Genera respuesta cuando no hay diagnostico claro"""
    if sintomas_detectados:
        sintomas_str = ", ".join([obtener_sintoma_legible(s) for s in sintomas_detectados])
        return f"""
        <div class='diagnostico-container'>
            <div class='alerta-info'>
                <h4>Analisis Parcial</h4>
                <p>Detecte estos sintomas: <strong>{sintomas_str}</strong></p>
                <p>Sin embargo, no puedo determinar un diagnostico claro con esta informacion.</p>
                <h5>Recomendaciones:</h5>
                <ul>
                    <li>Describe con mas detalle la ubicacion del problema (hojas superiores, inferiores, tallos, tuberculos)</li>
                    <li>Indica el color especifico de las manchas o lesiones</li>
                    <li>Menciona las condiciones ambientales (humedad, temperatura, lluvias recientes)</li>
                    <li>Sube una fotografia de la planta afectada</li>
                </ul>
            </div>
        </div>
        """
    
    return """
    <div class='diagnostico-container'>
        <div class='alerta-info'>
            <h4>Necesito mas informacion</h4>
            <p>No pude identificar sintomas especificos en tu descripcion.</p>
            <h5>Por favor describe:</h5>
            <ul>
                <li>Manchas en hojas (color, forma, ubicacion)</li>
                <li>Estado de los tallos (debiles, con lesiones, marchitos)</li>
                <li>Condicion de los tuberculos (manchas, pudricion, deformaciones)</li>
                <li>Presencia de insectos o plagas visibles</li>
                <li>Condiciones del clima (humedad, lluvias, temperaturas)</li>
            </ul>
            <p>Tambien puedes subir una foto de la planta afectada para un diagnostico mas preciso.</p>
        </div>
    </div>
    """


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


def _get_color_severidad(severidad):
    """Retorna un color basado en la severidad"""
    severidad_lower = severidad.lower() if severidad else ''
    if 'muy alta' in severidad_lower:
        return '#dc3545'  # Rojo
    elif 'alta' in severidad_lower:
        return '#fd7e14'  # Naranja
    elif 'media' in severidad_lower:
        return '#ffc107'  # Amarillo
    else:
        return '#6c757d'  # Gris


def syntoma_legible(sintoma):
    """Convierte un codigo de sintoma a texto legible (wrapper para compatibilidad)"""
    return obtener_sintoma_legible(sintoma)


def formatear_respuesta_plana(diagnosticos, sintomas_detectados):
    """Version en texto plano para el chatbot (sin HTML)."""
    if not diagnosticos:
        if sintomas_detectados:
            sintomas = ', '.join(obtener_sintoma_legible(s) for s in sintomas_detectados)
            return (
                f'Detecte estos sintomas: {sintomas}. '
                'Aun no tengo un diagnostico claro. Describe con mas detalles: '
                'color de manchas, parte de la planta afectada, condiciones de humedad, '
                'o sube una foto para analizar.'
            )
        return (
            'No identifique una plaga o enfermedad concreta. '
            'Describe sintomas como: manchas en hojas (indicando el color), '
            'tallos debiles o marchitos, tuberculos con danos, insectos visibles, '
            'condiciones de humedad, etc.'
        )

    lineas = []
    
    # Sintomas detectados
    if sintomas_detectados:
        sintomas = ', '.join(obtener_sintoma_legible(s) for s in sintomas_detectados)
        lineas.append(f'SINTOMAS DETECTADOS: {sintomas}')
        lineas.append('')

    lineas.append('DIAGNOSTICOS SUGERIDOS:')
    lineas.append('')
    
    for i, plaga in enumerate(diagnosticos[:3], 1):
        confianza_pct = int(plaga.get('confianza', 0) * 100)
        severidad = plaga.get('severidad', 'Desconocida')
        
        lineas.append(f"{i}. {plaga['nombre']}")
        lineas.append(f"   Confianza: {confianza_pct}% | Severidad: {severidad}")
        
        if plaga.get('descripcion'):
            lineas.append(f"   {plaga['descripcion']}")
        
        if plaga.get('causa'):
            lineas.append(f"   Causa: {plaga['causa']}")
        
        tratamientos = plaga.get('tratamiento') or []
        if tratamientos:
            lineas.append('   ')
            lineas.append('   TRATAMIENTO RECOMENDADO:')
            for t in tratamientos[:4]:
                lineas.append(f'   - {t}')
        
        # Agregar informacion de recetas si existe
        recetas = plaga.get('receta_tratamiento', {})
        if recetas:
            lineas.append('   ')
            lineas.append('   RECETA DETALLADA:')
            for tipo, receta in list(recetas.items())[:1]:  # Solo primera receta en texto plano
                if receta.get('ingredientes'):
                    lineas.append(f"   Ingredientes: {', '.join(receta['ingredientes'][:3])}")
                if receta.get('aplicacion'):
                    lineas.append(f"   Aplicacion: {receta['aplicacion'][:150]}...")
        
        lineas.append('')

    lineas.append('---')
    lineas.append('Puedes preguntar: "por que se da esto?", "como lo trato?", "como prevenirlo?"')
    
    return '\n'.join(lineas).strip()


def procesar_desde_cnn(resultado_cnn, texto_adicional=''):
    """
    Combina prediccion CNN + motor experto por reglas.
    La CNN aporta la clase detectada; el experto da diagnostico completo y tratamiento.
    """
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
            'causa': plaga_kb.get('causa', ''),
            'condiciones': plaga_kb.get('condiciones', ''),
            'confianza': round(boost, 3),
            'sintomas_coincidentes': [s for s in plaga_kb.get('sintomas', []) if s in sintomas],
            'sintomas_faltantes': [s for s in plaga_kb.get('sintomas', []) if s not in sintomas],
            'tratamiento': plaga_kb.get('tratamiento', []),
            'receta_tratamiento': plaga_kb.get('receta_tratamiento', {}),
            'prevencion': plaga_kb.get('prevencion', []),
            'severidad': plaga_kb.get('severidad', 'Desconocida'),
            'fuente_cnn': True,
        }
        
        # Remover si ya existe y agregar al inicio
        claves = {r.get('clave') for r in resultados}
        if clase_cnn in claves:
            resultados = [r for r in resultados if r.get('clave') != clase_cnn]
        resultados.insert(0, diag_cnn)
        resultados.sort(key=lambda x: x['confianza'], reverse=True)

    metodo = resultado_cnn.get('metodo', 'cnn')
    nombre_cnn = resultado_cnn.get('nombre', clase_cnn or '')
    consulta = texto_adicional or f'Analisis de imagen - CNN: {nombre_cnn}'

    respuesta = _formatear_respuesta(resultados, sintomas)
    
    # Agregar prefijo segun el metodo de deteccion
    prefijo = ''
    if metodo == 'modelo_entrenado':
        prefijo = (
            f"<div class='alerta-modelo'><strong>Modelo entrenado:</strong> "
            f"{resultado_cnn.get('etiqueta_modelo', nombre_cnn)} - {nombre_cnn} "
            f"({resultado_cnn.get('confianza', 0)}% confianza)</div>"
        )
    elif metodo == 'cnn':
        prefijo = (
            f"<div class='alerta-modelo'><strong>Red Neuronal (CNN):</strong> "
            f"{nombre_cnn} ({resultado_cnn.get('confianza', 0)}% confianza)</div>"
        )
    elif metodo == 'heuristica_color':
        prefijo = (
            f"<div class='alerta-modelo'><strong>Analisis visual preliminar:</strong> "
            f"{nombre_cnn}. Para mayor precision, entrena la CNN con fotos reales.</div>"
        )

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


def obtener_tratamiento_detallado(clave_plaga):
    """
    Obtiene informacion detallada de tratamiento para una plaga especifica.
    
    Args:
        clave_plaga (str): Clave de la plaga en la base de conocimiento
    
    Returns:
        dict: Informacion de tratamiento detallada
    """
    if clave_plaga not in plagas:
        return None
    
    plaga = plagas[clave_plaga]
    
    return {
        'nombre': plaga['nombre'],
        'tratamiento_general': plaga.get('tratamiento', []),
        'recetas': plaga.get('receta_tratamiento', {}),
        'prevencion': plaga.get('prevencion', []),
        'condiciones': plaga.get('condiciones', ''),
        'severidad': plaga.get('severidad', 'Desconocida')
    }


def obtener_info_plaga(clave_plaga):
    """
    Obtiene toda la informacion de una plaga para mostrar en enciclopedia.
    
    Args:
        clave_plaga (str): Clave de la plaga
    
    Returns:
        dict: Informacion completa de la plaga
    """
    if clave_plaga not in plagas:
        return None
    
    plaga = plagas[clave_plaga]
    
    # Convertir sintomas a legibles
    sintomas_legibles = [obtener_sintoma_legible(s) for s in plaga.get('sintomas', [])]
    sintomas_detallados = plaga.get('sintomas_detallados', [])
    
    return {
        'clave': clave_plaga,
        'nombre': plaga['nombre'],
        'nombre_cientifico': plaga.get('nombre_cientifico', ''),
        'tipo': plaga.get('tipo', ''),
        'descripcion': plaga.get('descripcion', ''),
        'causa': plaga.get('causa', ''),
        'condiciones': plaga.get('condiciones', ''),
        'sintomas': sintomas_legibles,
        'sintomas_detallados': sintomas_detallados,
        'tratamiento': plaga.get('tratamiento', []),
        'receta_tratamiento': plaga.get('receta_tratamiento', {}),
        'prevencion': plaga.get('prevencion', []),
        'severidad': plaga.get('severidad', 'Desconocida'),
        'imagen_referencia': plaga.get('imagen_referencia', '')
    }


def listar_todas_plagas():
    """
    Lista todas las plagas disponibles en la base de conocimiento.
    
    Returns:
        list: Lista de diccionarios con informacion basica de cada plaga
    """
    lista = []
    for clave, plaga in plagas.items():
        if clave == 'sin_diagnostico':
            continue
        lista.append({
            'clave': clave,
            'nombre': plaga['nombre'],
            'tipo': plaga.get('tipo', ''),
            'severidad': plaga.get('severidad', 'Desconocida'),
            'descripcion': plaga.get('descripcion', '')[:150] + '...' if len(plaga.get('descripcion', '')) > 150 else plaga.get('descripcion', '')
        })
    
    # Ordenar por severidad y nombre
    orden_severidad = {'Muy Alta': 0, 'Alta': 1, 'Media-Alta': 2, 'Media': 3, 'Desconocida': 4}
    lista.sort(key=lambda x: (orden_severidad.get(x['severidad'], 4), x['nombre']))
    
    return lista
