from base_conocimiento.plagas import plagas
from sistema_experto.nlp import calcular_confianza_sintomas

# Síntomas equivalentes en la base de conocimiento
_ALIASES_SINTOMAS = {
    'marchita': 'planta_debil',
    'amarillamiento': 'hoja_amarilla',
    'deforme': 'tuberculos_danados',
    'costroso': 'protuberancias',
    'pegajoso': 'melaza',
    'descomposicion': 'pudricion',
}


def _normalizar_hechos(hechos):
    normalizados = []
    for s in hechos or []:
        canon = _ALIASES_SINTOMAS.get(s, s)
        if canon not in normalizados:
            normalizados.append(canon)
    return normalizados


def diagnosticar(hechos):
    """
    Motor de inferencia que diagnostica plagas basado en síntomas.
    Usa reglas de inferencia como un sistema experto tradicional.
    
    Args:
        hechos (list): Lista de síntomas detectados
    
    Returns:
        list: Lista de diagnósticos ordenados por confianza
    """
    hechos = _normalizar_hechos(hechos)
    resultados = []
    
    if not hechos:
        # Si no hay hechos, retornar diagnóstico por defecto
        plaga_default = plagas.get("sin_diagnostico", {})
        return [{
            'nombre': plaga_default.get('nombre', 'Sin diagnóstico'),
            'descripcion': plaga_default.get('descripcion', ''),
            'confianza': 0.0,
            'sintomas_coincidentes': [],
            'sintomas_faltantes': [],
            'tratamiento': plaga_default.get('tratamiento', []),
            'severidad': plaga_default.get('severidad', 'Desconocida'),
            'causa': plaga_default.get('causa', ''),
            'condiciones': plaga_default.get('condiciones', ''),
        }]
    
    # Aplicar reglas de inferencia a cada plaga
    for clave_plaga, plaga in plagas.items():
        if clave_plaga == "sin_diagnostico":
            continue
        
        # Contar coincidencias
        coincidencias = 0
        sintomas_coincidentes = []
        sintomas_faltantes = plaga.get("sintomas", [])[:]
        
        for sintoma in plaga["sintomas"]:
            if sintoma in hechos:
                coincidencias += 1
                sintomas_coincidentes.append(sintoma)
                sintomas_faltantes.remove(sintoma)
        
        # Calcular confianza usando diferentes métodos
        if coincidencias > 0:
            # Método 1: Porcentaje de síntomas coincidentes
            confianza_sintomas = coincidencias / len(plaga["sintomas"]) if plaga["sintomas"] else 0
            
            # Método 2: Factor de confianza base de la plaga
            confianza_base = plaga.get("confianza_base", 0.5)
            
            # Combinación ponderada (70% síntomas, 30% confianza base)
            confianza_final = (confianza_sintomas * 0.7) + (confianza_base * 0.3)
            
            # Aumentar confianza si tenemos múltiples síntomas coincidentes
            if coincidencias >= 2:
                confianza_final = min(confianza_final * 1.1, 1.0)
            
            # Aplicar penalización si faltan síntomas críticos
            if len(sintomas_faltantes) > len(sintomas_coincidentes):
                confianza_final = confianza_final * 0.85
            
            resultados.append({
                'clave': clave_plaga,
                'nombre': plaga['nombre'],
                'descripcion': plaga.get('descripcion', ''),
                'confianza': round(confianza_final, 3),
                'sintomas_coincidentes': sintomas_coincidentes,
                'sintomas_faltantes': sintomas_faltantes,
                'tratamiento': plaga.get('tratamiento', []),
                'severidad': plaga.get('severidad', 'Desconocida'),
                'causa': plaga.get('causa', ''),
                'condiciones': plaga.get('condiciones', ''),
                'coincidencias': coincidencias,
                'total_sintomas': len(plaga.get('sintomas', []))
            })
    
    # Ordenar por confianza descendente
    resultados.sort(key=lambda x: x['confianza'], reverse=True)
    
    # Filtrar resultados: solo mostrar los con confianza > 0.30
    resultados_filtrados = [r for r in resultados if r['confianza'] > 0.30]
    
    # Si no hay resultados, sugerir diagnóstico por defecto
    if not resultados_filtrados:
        plaga_default = plagas.get("sin_diagnostico", {})
        resultados_filtrados.append({
            'nombre': plaga_default.get('nombre', 'Sin diagnóstico claro'),
            'descripcion': plaga_default.get('descripcion', 'No se pudieron identificar síntomas característicos'),
            'confianza': 0.0,
            'sintomas_coincidentes': [],
            'sintomas_faltantes': [],
            'tratamiento': plaga_default.get('tratamiento', []),
            'severidad': plaga_default.get('severidad', 'Desconocida'),
            'causa': plaga_default.get('causa', ''),
            'condiciones': plaga_default.get('condiciones', ''),
        })
    
    return resultados_filtrados
