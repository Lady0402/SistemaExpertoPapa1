"""
Motor de Inferencia del Sistema Experto de Plagas de Papa
Implementa el algoritmo de encadenamiento hacia adelante para diagnostico
"""

from base_conocimiento.plagas import plagas
from sistema_experto.nlp import calcular_confianza_sintomas

# Sinonimos y equivalencias de sintomas para mejor matching
_ALIASES_SINTOMAS = {
    'marchita': 'planta_debil',
    'amarillamiento': 'hoja_amarilla',
    'deforme': 'tuberculos_danados',
    'costroso': 'protuberancias',
    'pegajoso': 'melaza',
    'descomposicion': 'pudricion',
    'hojas_moradas': 'hojas_moradas',
    'enrollamiento_hojas': 'hoja_enrollada',
    'manchas_concentricas': 'anillos_concentricos',
    'minas_hojas': 'galerias_hojas',
}

# Sintomas criticos que aumentan confianza si estan presentes
SINTOMAS_CRITICOS = {
    'tizon_tardio': ['manchas_negras', 'lesiones_acuosas', 'micelio_blanco'],
    'tizon_temprano': ['anillos_concentricos', 'manchas_concentricas'],
    'punta_morada': ['hojas_moradas', 'tuberculos_aereos', 'proliferacion_brotes'],
    'gusano_blanco': ['raices_danadas', 'galerias_tuberculos'],
    'polilla_papa': ['galerias_hojas', 'tuberculos_minados'],
    'rizoctonia': ['costras_negras', 'estrangulamiento_tallo'],
    'nematodo_quiste': ['manchones_campo', 'raices_danadas'],
    'pudricion_blanda': ['olor_desagradable', 'exudado_viscoso'],
}


def _normalizar_hechos(hechos):
    """Normaliza los hechos usando aliases para mejorar matching"""
    normalizados = []
    for s in hechos or []:
        canon = _ALIASES_SINTOMAS.get(s, s)
        if canon not in normalizados:
            normalizados.append(canon)
    return normalizados


def _calcular_confianza_avanzada(coincidencias, total_sintomas, confianza_base, 
                                 sintomas_criticos_presentes, sintomas_faltantes):
    """
    Calcula la confianza usando multiples factores:
    - Porcentaje de sintomas coincidentes
    - Confianza base de la enfermedad
    - Presencia de sintomas criticos
    - Penalizacion por sintomas faltantes importantes
    """
    if total_sintomas == 0:
        return 0.0
    
    # Factor base: porcentaje de coincidencias
    factor_coincidencias = coincidencias / total_sintomas
    
    # Factor de confianza base de la enfermedad
    factor_base = confianza_base
    
    # Bonus por sintomas criticos (aumenta hasta 20%)
    factor_criticos = 1.0 + (sintomas_criticos_presentes * 0.1)
    
    # Penalizacion por muchos sintomas faltantes
    factor_penalizacion = 1.0
    if len(sintomas_faltantes) > coincidencias:
        factor_penalizacion = 0.85
    
    # Formula final ponderada
    confianza = (
        (factor_coincidencias * 0.50) +  # 50% peso a coincidencias
        (factor_base * 0.30)              # 30% peso a confianza base
    ) * factor_criticos * factor_penalizacion
    
    # Bonus adicional por multiples coincidencias
    if coincidencias >= 3:
        confianza = min(confianza * 1.15, 0.98)
    elif coincidencias >= 2:
        confianza = min(confianza * 1.08, 0.95)
    
    return round(min(confianza, 1.0), 3)


def diagnosticar(hechos):
    """
    Motor de inferencia que diagnostica plagas basado en sintomas.
    Usa encadenamiento hacia adelante con multiples factores de confianza.
    
    Args:
        hechos (list): Lista de sintomas detectados
    
    Returns:
        list: Lista de diagnosticos ordenados por confianza
    """
    hechos = _normalizar_hechos(hechos)
    resultados = []
    
    if not hechos:
        # Sin hechos, retornar diagnostico por defecto
        return _diagnostico_por_defecto()
    
    # Aplicar reglas de inferencia a cada plaga
    for clave_plaga, plaga in plagas.items():
        if clave_plaga == "sin_diagnostico":
            continue
        
        sintomas_plaga = plaga.get("sintomas", [])
        if not sintomas_plaga:
            continue
        
        # Contar coincidencias
        coincidencias = 0
        sintomas_coincidentes = []
        sintomas_faltantes = []
        
        for sintoma in sintomas_plaga:
            if sintoma in hechos:
                coincidencias += 1
                sintomas_coincidentes.append(sintoma)
            else:
                sintomas_faltantes.append(sintoma)
        
        # Solo considerar si hay al menos una coincidencia
        if coincidencias > 0:
            # Contar sintomas criticos presentes
            criticos = SINTOMAS_CRITICOS.get(clave_plaga, [])
            criticos_presentes = sum(1 for c in criticos if c in hechos)
            
            # Calcular confianza avanzada
            confianza_base = plaga.get("confianza_base", 0.5)
            confianza_final = _calcular_confianza_avanzada(
                coincidencias=coincidencias,
                total_sintomas=len(sintomas_plaga),
                confianza_base=confianza_base,
                sintomas_criticos_presentes=criticos_presentes,
                sintomas_faltantes=sintomas_faltantes
            )
            
            resultados.append({
                'clave': clave_plaga,
                'nombre': plaga['nombre'],
                'descripcion': plaga.get('descripcion', ''),
                'causa': plaga.get('causa', ''),
                'condiciones': plaga.get('condiciones', ''),
                'confianza': confianza_final,
                'sintomas_coincidentes': sintomas_coincidentes,
                'sintomas_faltantes': sintomas_faltantes,
                'tratamiento': plaga.get('tratamiento', []),
                'receta_tratamiento': plaga.get('receta_tratamiento', {}),
                'prevencion': plaga.get('prevencion', []),
                'severidad': plaga.get('severidad', 'Desconocida'),
                'coincidencias': coincidencias,
                'total_sintomas': len(sintomas_plaga),
                'sintomas_criticos_encontrados': criticos_presentes
            })
    
    # Ordenar por confianza descendente
    resultados.sort(key=lambda x: x['confianza'], reverse=True)
    
    # Filtrar: mostrar solo diagnosticos con confianza razonable
    umbral_confianza = 0.25
    resultados_filtrados = [r for r in resultados if r['confianza'] > umbral_confianza]
    
    # Si no hay resultados sobre el umbral, mostrar los mejores candidatos
    if not resultados_filtrados:
        if resultados:
            # Tomar los 2 mejores aunque tengan baja confianza
            resultados_filtrados = resultados[:2]
        else:
            return _diagnostico_por_defecto()
    
    return resultados_filtrados


def _diagnostico_por_defecto():
    """Retorna diagnostico cuando no hay suficiente informacion"""
    plaga_default = plagas.get("sin_diagnostico", {})
    return [{
        'clave': 'sin_diagnostico',
        'nombre': plaga_default.get('nombre', 'Sin diagnostico claro'),
        'descripcion': plaga_default.get('descripcion', 'No se identificaron sintomas caracteristicos'),
        'causa': plaga_default.get('causa', 'Informacion insuficiente'),
        'condiciones': plaga_default.get('condiciones', ''),
        'confianza': 0.0,
        'sintomas_coincidentes': [],
        'sintomas_faltantes': [],
        'tratamiento': plaga_default.get('tratamiento', []),
        'receta_tratamiento': plaga_default.get('receta_tratamiento', {}),
        'prevencion': plaga_default.get('prevencion', []),
        'severidad': plaga_default.get('severidad', 'Desconocida'),
    }]


def evaluar_diagnostico_diferencial(sintomas, diagnosticos_previos):
    """
    Realiza diagnostico diferencial comparando multiples posibilidades.
    Util cuando hay sintomas que coinciden con varias enfermedades.
    
    Args:
        sintomas (list): Sintomas detectados
        diagnosticos_previos (list): Diagnosticos anteriores
    
    Returns:
        dict: Analisis diferencial con preguntas de clarificacion
    """
    if len(diagnosticos_previos) < 2:
        return None
    
    # Tomar los dos diagnosticos mas probables
    diag1, diag2 = diagnosticos_previos[:2]
    
    # Encontrar sintomas distintivos
    sintomas_d1 = set(diag1.get('sintomas_faltantes', []))
    sintomas_d2 = set(diag2.get('sintomas_faltantes', []))
    
    # Sintomas que diferenciarian entre las dos enfermedades
    distintivos_d1 = sintomas_d1 - sintomas_d2
    distintivos_d2 = sintomas_d2 - sintomas_d1
    
    preguntas_clarificacion = []
    
    if distintivos_d1:
        sintoma = list(distintivos_d1)[0]
        preguntas_clarificacion.append({
            'sintoma': sintoma,
            'favorece': diag1['nombre'],
            'pregunta': f"La planta presenta {sintoma.replace('_', ' ')}?"
        })
    
    if distintivos_d2:
        sintoma = list(distintivos_d2)[0]
        preguntas_clarificacion.append({
            'sintoma': sintoma,
            'favorece': diag2['nombre'],
            'pregunta': f"La planta presenta {sintoma.replace('_', ' ')}?"
        })
    
    return {
        'diagnosticos_comparados': [diag1['nombre'], diag2['nombre']],
        'diferencia_confianza': abs(diag1['confianza'] - diag2['confianza']),
        'preguntas_clarificacion': preguntas_clarificacion[:3],
        'recomendacion': 'Se requieren mas datos para diferenciar entre estas enfermedades'
    }


def obtener_reglas_activas(hechos):
    """
    Retorna las reglas que se activaron con los hechos dados.
    Util para explicar el razonamiento del sistema experto.
    
    Args:
        hechos (list): Lista de sintomas
    
    Returns:
        list: Reglas activadas con su explicacion
    """
    hechos = _normalizar_hechos(hechos)
    reglas_activas = []
    
    for clave_plaga, plaga in plagas.items():
        if clave_plaga == "sin_diagnostico":
            continue
        
        sintomas_plaga = plaga.get("sintomas", [])
        coincidencias = [s for s in sintomas_plaga if s in hechos]
        
        if coincidencias:
            regla = {
                'plaga': plaga['nombre'],
                'regla': f"SI {' Y '.join(coincidencias)} ENTONCES posible {plaga['nombre']}",
                'sintomas_activadores': coincidencias,
                'sintomas_requeridos': sintomas_plaga,
                'cobertura': len(coincidencias) / len(sintomas_plaga) if sintomas_plaga else 0
            }
            reglas_activas.append(regla)
    
    return sorted(reglas_activas, key=lambda x: x['cobertura'], reverse=True)
