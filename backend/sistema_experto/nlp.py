"""
Modulo de Procesamiento de Lenguaje Natural (NLP) para el Sistema Experto de Papa
Extrae sintomas y contexto de descripciones en lenguaje natural
"""

import re
from collections import Counter

# Mapeo expandido de palabras clave a sintomas
# Organizado por categorias para mejor mantenimiento
MAPA_SINTOMAS = {
    # ========== DANO EN RAICES ==========
    "raices": "raices_danadas",
    "raices danadas": "raices_danadas",
    "raices podridas": "raices_danadas",
    "raices negras": "raices_danadas",
    "raiz danada": "raices_danadas",
    "raiz podrida": "raices_danadas",
    "sistema radicular": "raices_danadas",
    "problemas en raiz": "raices_danadas",
    
    # ========== MANCHAS EN HOJAS ==========
    "manchas": "manchas_hojas",
    "manchas en hojas": "manchas_hojas",
    "hojas manchadas": "manchas_hojas",
    "manchas oscuras": "manchas_hojas",
    "manchas marrones": "manchas_hojas",
    "manchas cafes": "manchas_hojas",
    "manchas verdes oscuras": "manchas_hojas",
    "lesiones en hojas": "manchas_hojas",
    "lesiones foliares": "manchas_hojas",
    "necrosis foliar": "manchas_hojas",
    "areas necroticas": "manchas_hojas",
    
    # ========== MANCHAS NEGRAS ==========
    "manchas negras": "manchas_negras",
    "hojas negras": "manchas_negras",
    "ennegrecimiento": "manchas_negras",
    "partes negras": "manchas_negras",
    "tejido negro": "manchas_negras",
    "necrosis negra": "manchas_negras",
    
    # ========== MANCHAS CONCENTRICAS ==========
    "manchas circulares": "manchas_concentricas",
    "manchas concentricas": "manchas_concentricas",
    "anillos concentricos": "anillos_concentricos",
    "ojo de buey": "anillos_concentricos",
    "patron de diana": "anillos_concentricos",
    "circulos concentricos": "anillos_concentricos",
    
    # ========== PLANTAS DEBILES ==========
    "planta debil": "planta_debil",
    "plantas debiles": "planta_debil",
    "debil": "planta_debil",
    "debilitada": "planta_debil",
    "tallos debiles": "planta_debil",
    "tallo debil": "planta_debil",
    "decaida": "planta_debil",
    "decaimiento": "planta_debil",
    "poco vigor": "planta_debil",
    "sin fuerza": "planta_debil",
    
    # ========== MARCHITEZ ==========
    "marchita": "marchita",
    "marchitez": "marchita",
    "marchitamiento": "marchita",
    "planta marchita": "marchita",
    "hojas marchitas": "marchita",
    "flacida": "marchita",
    "flacidez": "marchita",
    "caida": "marchita",
    "wilting": "marchita",
    
    # ========== MARCHITEZ UNILATERAL ==========
    "marchitez unilateral": "marchitez_unilateral",
    "marchita de un lado": "marchitez_unilateral",
    "medio lado marchito": "marchitez_unilateral",
    "un lado de la planta": "marchitez_unilateral",
    
    # ========== AMARILLAMIENTO ==========
    "amarillo": "hoja_amarilla",
    "amarillamiento": "amarillamiento",
    "hojas amarillas": "hoja_amarilla",
    "amarillento": "hoja_amarilla",
    "clorosis": "hoja_amarilla",
    "clorotico": "hoja_amarilla",
    "perdida de color verde": "hoja_amarilla",
    "descolorido": "hoja_amarilla",
    
    # ========== HOJAS PALIDAS ==========
    "hojas palidas": "hoja_palida",
    "palido": "hoja_palida",
    "palidas": "hoja_palida",
    "descoloridas": "hoja_palida",
    "sin color": "hoja_palida",
    
    # ========== HOJAS ENROLLADAS ==========
    "enrollada": "hoja_enrollada",
    "enrolladas": "hoja_enrollada",
    "enrollamiento": "enrollamiento_hojas",
    "hojas enrolladas": "hoja_enrollada",
    "enrollamiento hacia arriba": "enrollamiento_hojas",
    "rizado": "hoja_enrollada",
    "curvada": "hoja_enrollada",
    "curvadas": "hoja_enrollada",
    "hojas curvas": "hoja_enrollada",
    
    # ========== HOJAS MORADAS/PURPURA ==========
    "hojas moradas": "hojas_moradas",
    "coloracion morada": "hojas_moradas",
    "coloracion purpura": "hojas_moradas",
    "purpura": "hojas_moradas",
    "morado": "hojas_moradas",
    "rojizo en hojas": "hojas_moradas",
    "color rojo": "hojas_moradas",
    "enrojecimiento": "hojas_moradas",
    "punta morada": "hojas_moradas",
    
    # ========== HOJAS SECAS ==========
    "hojas secas": "hojas_secas",
    "secas": "hojas_secas",
    "tejido seco": "hojas_secas",
    "quemado": "hojas_secas",
    "hojas quemadas": "hojas_secas",
    
    # ========== HOJAS RIGIDAS ==========
    "hojas rigidas": "rigidez_hojas",
    "rigidas": "rigidez_hojas",
    "crujientes": "rigidez_hojas",
    "quebradizas": "rigidez_hojas",
    
    # ========== CRECIMIENTO LENTO ==========
    "crecimiento lento": "crecimiento_lento",
    "lento crecimiento": "crecimiento_lento",
    "no crece": "crecimiento_lento",
    "crecimiento retardado": "crecimiento_lento",
    "poco desarrollo": "crecimiento_lento",
    
    # ========== ENANISMO ==========
    "enana": "enanismo",
    "enanas": "enanismo",
    "enanismo": "enanismo",
    "plantas pequenas": "enanismo",
    "muy pequena": "enanismo",
    "achaparrada": "enanismo",
    "reducida": "enanismo",
    
    # ========== HUMEDAD ALTA ==========
    "humedad": "humedad_alta",
    "humedad alta": "humedad_alta",
    "humedo": "humedad_alta",
    "mojado": "humedad_alta",
    "mucha agua": "humedad_alta",
    "lluvia": "humedad_alta",
    "lluvias": "humedad_alta",
    "riego excesivo": "humedad_alta",
    "encharcado": "humedad_alta",
    "encharcamiento": "humedad_alta",
    "rocio": "humedad_alta",
    
    # ========== DANOS EN TUBERCULOS ==========
    "tuberculo": "tuberculos_danados",
    "tuberculos": "tuberculos_danados",
    "tuberculos danados": "tuberculos_danados",
    "tuberculo danado": "tuberculos_danados",
    "papa danada": "tuberculos_danados",
    "papas danadas": "tuberculos_danados",
    "deforme": "deforme",
    "deformado": "deforme",
    "deformacion": "deforme",
    "tuberculos deformes": "deforme",
    
    # ========== COSTRAS EN TUBERCULOS ==========
    "costras": "costras_tuberculos",
    "costroso": "costroso",
    "costra en papa": "costras_tuberculos",
    "superficie rugosa": "piel_rugosa",
    "piel rugosa": "piel_rugosa",
    "lesiones en piel": "lesiones_superficiales",
    
    # ========== PUSTULAS ==========
    "pustulas": "pustulas_tuberculos",
    "ampollas": "pustulas_tuberculos",
    "bultos en tuberculo": "pustulas_tuberculos",
    
    # ========== COSTRAS NEGRAS ==========
    "costras negras": "costras_negras",
    "esclerocios": "costras_negras",
    "costra negra": "costras_negras",
    "puntos negros en papa": "costras_negras",
    
    # ========== PROTUBERANCIAS ==========
    "protuberancia": "protuberancias",
    "protuberancias": "protuberancias",
    "nodulo": "protuberancias",
    "nodulos": "protuberancias",
    "bultos": "protuberancias",
    "verrugas": "protuberancias",
    "agallas": "protuberancias",
    
    # ========== TUBERCULOS AEREOS ==========
    "tuberculos aereos": "tuberculos_aereos",
    "papas en el tallo": "tuberculos_aereos",
    "papitas en axilas": "tuberculos_aereos",
    "tuberculos en tallo": "tuberculos_aereos",
    
    # ========== PUDRICION ==========
    "pudricion": "pudricion",
    "podredumbre": "pudricion",
    "podrido": "pudricion",
    "descomposicion": "descomposicion",
    "blanda": "pudricion",
    "blandura": "pudricion",
    "aguada": "pudricion",
    "pudricion seca": "pudricion",
    "pudricion blanda": "pudricion",
    "pudricion humeda": "pudricion",
    
    # ========== CAVIDADES ==========
    "cavidades": "cavidades_tuberculo",
    "huecos internos": "cavidades_tuberculo",
    "agujeros en pulpa": "cavidades_tuberculo",
    
    # ========== OLOR DESAGRADABLE ==========
    "olor": "olor_desagradable",
    "olor desagradable": "olor_desagradable",
    "mal olor": "olor_desagradable",
    "olor fetido": "olor_desagradable",
    "hediondo": "olor_desagradable",
    "apesta": "olor_desagradable",
    "huele mal": "olor_desagradable",
    
    # ========== EXUDADO ==========
    "exudado": "exudado_viscoso",
    "liquido viscoso": "exudado_viscoso",
    "sustancia viscosa": "exudado_viscoso",
    "secrecion": "exudado_viscoso",
    
    # ========== GALERIAS ==========
    "galeria": "galerias_hojas",
    "galerias": "galerias_hojas",
    "galerias en hojas": "galerias_hojas",
    "tunel": "galerias_hojas",
    "tuneles": "galerias_hojas",
    "perforacion": "galerias_hojas",
    "perforaciones": "galerias_hojas",
    "minas": "minas_hojas",
    "minas en hojas": "minas_hojas",
    "minado": "minas_hojas",
    
    # ========== GALERIAS EN TUBERCULOS ==========
    "galerias en tuberculo": "galerias_tuberculos",
    "tuneles en papa": "galerias_tuberculos",
    "perforado por dentro": "galerias_tuberculos",
    "tuberculos minados": "tuberculos_minados",
    
    # ========== AGUJEROS ==========
    "agujero": "agujeros_hojas",
    "agujeros": "agujeros_hojas",
    "hoyo": "agujeros_hojas",
    "hoyos": "agujeros_hojas",
    "orificios": "agujeros_hojas",
    "comidas": "agujeros_hojas",
    "mordidas": "agujeros_hojas",
    
    # ========== LINEAS/MINAS BLANCAS ==========
    "lineas blancas": "lineas_blancas",
    "marcas blancas": "lineas_blancas",
    "rayas blancas": "lineas_blancas",
    "serpentinas": "lineas_blancas",
    "caminos blancos": "lineas_blancas",
    
    # ========== LESIONES ACUOSAS ==========
    "lesiones acuosas": "lesiones_acuosas",
    "manchas humedas": "lesiones_acuosas",
    "manchas acuosas": "lesiones_acuosas",
    "aspecto mojado": "lesiones_acuosas",
    
    # ========== MICELIO ==========
    "micelio": "micelio_blanco",
    "micelio blanco": "micelio_blanco",
    "pelusa blanca": "micelio_blanco",
    "algodon blanco": "micelio_blanco",
    "hongo blanco": "micelio_blanco",
    "moho blanco": "micelio_blanco",
    
    # ========== NECROSIS VASCULAR ==========
    "necrosis vascular": "necrosis_vascular",
    "vasos oscuros": "necrosis_vascular",
    "oscurecimiento vascular": "necrosis_vascular",
    "vasos marrones": "necrosis_vascular",
    
    # ========== INSECTOS ==========
    "insectos": "insectos_visibles",
    "bichos": "insectos_visibles",
    "gusano": "insectos_visibles",
    "gusanos": "insectos_visibles",
    "larva": "insectos_visibles",
    "larvas": "insectos_visibles",
    "polilla": "insectos_visibles",
    "polillas": "insectos_visibles",
    "afido": "insectos_visibles",
    "afidos": "insectos_visibles",
    "pulgon": "insectos_visibles",
    "pulgones": "insectos_visibles",
    "mosca": "insectos_visibles",
    "moscas": "insectos_visibles",
    "trips": "insectos_visibles",
    "acaros": "insectos_visibles",
    "chicharrita": "insectos_visibles",
    "chicharritas": "insectos_visibles",
    "gorgojo": "insectos_visibles",
    "gorgojos": "insectos_visibles",
    "gusano blanco": "insectos_visibles",
    "larva blanca": "insectos_visibles",
    
    # ========== MELAZA/PEGAJOSO ==========
    "melaza": "melaza",
    "pegajoso": "pegajoso",
    "sustancia pegajosa": "melaza",
    "brillo pegajoso": "melaza",
    "miel": "melaza",
    "hormigas": "melaza",
    
    # ========== FUMAGINA ==========
    "fumagina": "fumagina",
    "hollin negro": "fumagina",
    "capa negra": "fumagina",
    "polvo negro": "fumagina",
    
    # ========== BROTES DANADOS ==========
    "brotes danados": "brotes_danados",
    "brotes no emergen": "brotes_danados",
    "emergencia desigual": "brotes_danados",
    "brotes podridos": "brotes_danados",
    
    # ========== ESTRANGULAMIENTO ==========
    "estrangulamiento": "estrangulamiento_tallo",
    "tallo estrangulado": "estrangulamiento_tallo",
    "cuello danado": "estrangulamiento_tallo",
    "cancro en tallo": "estrangulamiento_tallo",
    
    # ========== PROLIFERACION DE BROTES ==========
    "muchos brotes": "proliferacion_brotes",
    "exceso de brotes": "proliferacion_brotes",
    "brotes laterales": "proliferacion_brotes",
    "escoba de bruja": "proliferacion_brotes",
    
    # ========== MANCHONES EN CAMPO ==========
    "manchones en campo": "manchones_campo",
    "parches": "manchones_campo",
    "areas afectadas": "manchones_campo",
    "zonas con plantas enfermas": "manchones_campo",
}

# Sinonimos y variaciones de enfermedades para deteccion directa
ENFERMEDADES_MENCIONADAS = {
    "tizon tardio": "tizon_tardio",
    "tizon temprano": "tizon_temprano",
    "alternaria": "tizon_temprano",
    "phytophthora": "tizon_tardio",
    "rancha": "tizon_tardio",
    "punta morada": "punta_morada",
    "purple top": "punta_morada",
    "fitoplasma": "punta_morada",
    "gusano blanco": "gusano_blanco",
    "premnotrypes": "gusano_blanco",
    "polilla": "polilla_papa",
    "phthorimaea": "polilla_papa",
    "verticillium": "marchites_verticilum",
    "verticilosis": "marchites_verticilum",
    "sarna comun": "sarna_comun",
    "streptomyces": "sarna_comun",
    "sarna polvosa": "sarna_fungosa",
    "spongospora": "sarna_fungosa",
    "rizoctonia": "rizoctonia",
    "rhizoctonia": "rizoctonia",
    "costra negra": "rizoctonia",
    "fusarium": "pudricion_seca",
    "pudricion seca": "pudricion_seca",
    "pudricion blanda": "pudricion_blanda",
    "erwinia": "pudricion_blanda",
    "pectobacterium": "pudricion_blanda",
    "nematodo": "nematodo_quiste",
    "globodera": "nematodo_quiste",
    "quiste": "nematodo_quiste",
    "afido": "pulgon_afido",
    "pulgon": "pulgon_afido",
    "minador": "minador_hoja",
    "liriomyza": "minador_hoja",
    "enrollamiento": "virus_enrollamiento",
    "plrv": "virus_enrollamiento",
}

# Stopwords en espanol que ignoramos
STOPWORDS = {
    'el', 'la', 'los', 'las', 'un', 'una', 'unos', 'unas', 'de', 'del', 'en', 'a',
    'y', 'o', 'pero', 'ni', 'porque', 'para', 'por', 'con', 'sin', 'sobre', 'entre',
    'que', 'cual', 'cuales', 'mi', 'ti', 'si', 'esta', 'estas', 'estamos',
    'estais', 'estan', 'estoy', 'eres', 'sois', 'soy', 'somos', 'sean', 'sea', 'siendo',
    'sido', 'habria', 'habrian', 'habrias', 'habriamos', 'habriais', 'hay', 'haya',
    'seria', 'serias', 'seriamos', 'seriais', 'serian', 'sere', 'seras',
    'sera', 'seremos', 'sereis', 'seran', 'mis', 'tu', 'tus', 'su', 'sus',
    'nuestro', 'nuestra', 'nuestros', 'nuestras', 'vuestro', 'vuestra', 'vuestros',
    'vuestras', 'tiene', 'tenido', 'tengo', 'tienes', 'tenemos', 'teneis', 'tienen',
    'al', 'como', 'donde', 'cuando', 'muy', 'bien', 'mal', 'mas', 'menos', 'solo',
    'solamente', 'nada', 'algo', 'alguien', 'otro', 'mismo', 'tal', 'tambien',
    'tampoco', 'no', 'jamas', 'nunca', 'cada', 'cualquier', 'cualquiera', 'es',
    'fue', 'era', 'fueron', 'eran', 'he', 'has', 'ha', 'hemos', 'habeis', 'han',
    'haya', 'hayas', 'hayamos', 'hayais', 'hayan', 'este', 'esta', 'estos', 'estas',
    'ese', 'esa', 'esos', 'esas', 'aquel', 'aquella', 'aquellos', 'aquellas',
    'le', 'les', 'lo', 'me', 'nos', 'se', 'te', 'vos', 'yo', 'nosotros', 'ellos',
    'ellas', 'usted', 'ustedes', 'vosotros', 'vosotras', 'ayuda', 'ayudar',
    'quiero', 'quisiera', 'necesito', 'tengo', 'puedo', 'puede', 'podria',
    'favor', 'hola', 'gracias', 'bueno', 'buena', 'buenos', 'buenas'
}


def normalizar_texto(texto):
    """Normaliza el texto removiendo acentos y caracteres especiales"""
    if not texto:
        return ""
    
    texto = texto.lower().strip()
    
    # Remover acentos
    acentos = {
        'a': 'a', 'e': 'e', 'i': 'i', 'o': 'o', 'u': 'u',
        'n': 'n', 'u': 'u'
    }
    for acento, letra in acentos.items():
        texto = texto.replace(acento, letra)
    
    # Remover caracteres especiales excepto espacios
    texto = re.sub(r'[^a-z0-9\s]', ' ', texto)
    
    # Normalizar espacios multiples
    texto = re.sub(r'\s+', ' ', texto).strip()
    
    return texto


def extraer_palabras_clave(texto):
    """Extrae palabras clave significativas del texto"""
    palabras = texto.split()
    palabras_clave = [p for p in palabras if p not in STOPWORDS and len(p) > 2]
    return palabras_clave


def detectar_enfermedad_directa(texto):
    """Detecta si el usuario menciona directamente una enfermedad conocida"""
    texto_norm = normalizar_texto(texto)
    enfermedades_detectadas = []
    
    for nombre, clave in ENFERMEDADES_MENCIONADAS.items():
        if nombre in texto_norm:
            if clave not in enfermedades_detectadas:
                enfermedades_detectadas.append(clave)
    
    return enfermedades_detectadas


def buscar_sintomas_en_texto(texto_normalizado, palabras_clave):
    """Busca sintomas en el texto usando el mapa de sintomas"""
    sintomas = []
    texto_con_espacios = ' ' + texto_normalizado + ' '
    
    # Ordenar el mapa por longitud de frase (mas largo primero para mejor precision)
    mapa_ordenado = sorted(MAPA_SINTOMAS.items(), key=lambda x: len(x[0]), reverse=True)
    
    # Buscar frases completas primero
    for frase, sintoma in mapa_ordenado:
        if ' ' + frase + ' ' in texto_con_espacios or frase == texto_normalizado:
            if sintoma not in sintomas:
                sintomas.append(sintoma)
    
    # Si no hay coincidencias de frase, buscar palabras individuales
    if len(sintomas) < 2:
        for palabra in palabras_clave:
            if len(palabra) > 3:  # Solo palabras significativas
                for clave, sintoma in MAPA_SINTOMAS.items():
                    # Coincidencia parcial para palabras largas
                    if palabra in clave or clave in palabra:
                        if sintoma not in sintomas:
                            sintomas.append(sintoma)
    
    return sintomas


def inferir_sintomas_adicionales(sintomas_detectados):
    """Infiere sintomas relacionados basados en los ya detectados"""
    inferencias = {
        'pudricion': ['olor_desagradable', 'tuberculos_danados'],
        'micelio_blanco': ['humedad_alta', 'lesiones_acuosas'],
        'hojas_moradas': ['enrollamiento_hojas', 'tuberculos_aereos'],
        'melaza': ['insectos_visibles', 'fumagina'],
        'galerias_hojas': ['minas_hojas'],
        'costras_negras': ['brotes_danados'],
        'manchas_negras': ['lesiones_acuosas', 'humedad_alta'],
    }
    
    sintomas_adicionales = []
    for sintoma in sintomas_detectados:
        if sintoma in inferencias:
            for relacionado in inferencias[sintoma]:
                if relacionado not in sintomas_detectados and relacionado not in sintomas_adicionales:
                    sintomas_adicionales.append(relacionado)
    
    return sintomas_adicionales


def extraer_sintomas(texto):
    """
    Funcion principal para extraer sintomas de un texto en lenguaje natural.
    
    Args:
        texto (str): Descripcion del problema de la planta
    
    Returns:
        list: Lista de sintomas detectados
    """
    if not texto or not isinstance(texto, str):
        return []
    
    # Normalizar texto
    texto_normalizado = normalizar_texto(texto)
    
    if not texto_normalizado:
        return []
    
    # Extraer palabras clave
    palabras_clave = extraer_palabras_clave(texto_normalizado)
    
    # Buscar sintomas en el texto
    sintomas = buscar_sintomas_en_texto(texto_normalizado, palabras_clave)
    
    # Inferir sintomas relacionados (opcional, para mejorar deteccion)
    # sintomas_inferidos = inferir_sintomas_adicionales(sintomas)
    # sintomas.extend(sintomas_inferidos)
    
    # Remover duplicados manteniendo orden
    sintomas = list(dict.fromkeys(sintomas))
    
    return sintomas


def extraer_contexto_ambiental(texto):
    """Extrae informacion sobre condiciones ambientales mencionadas"""
    texto_norm = normalizar_texto(texto)
    contexto = {}
    
    # Detectar humedad
    if any(p in texto_norm for p in ['humedo', 'mojado', 'lluvia', 'encharcado', 'riego']):
        contexto['humedad'] = 'alta'
    elif any(p in texto_norm for p in ['seco', 'sequia', 'falta de agua']):
        contexto['humedad'] = 'baja'
    
    # Detectar temperatura
    if any(p in texto_norm for p in ['calor', 'caliente', 'caluroso', 'verano']):
        contexto['temperatura'] = 'alta'
    elif any(p in texto_norm for p in ['frio', 'helada', 'invierno', 'fresco']):
        contexto['temperatura'] = 'baja'
    
    # Detectar ubicacion en planta
    partes = []
    if any(p in texto_norm for p in ['hoja', 'hojas', 'foliar', 'follaje']):
        partes.append('hojas')
    if any(p in texto_norm for p in ['tallo', 'tallos', 'tronco']):
        partes.append('tallos')
    if any(p in texto_norm for p in ['raiz', 'raices', 'radicular']):
        partes.append('raices')
    if any(p in texto_norm for p in ['tuberculo', 'papa', 'papas']):
        partes.append('tuberculos')
    if any(p in texto_norm for p in ['flor', 'flores']):
        partes.append('flores')
    
    if partes:
        contexto['partes_afectadas'] = partes
    
    return contexto


def calcular_confianza_sintomas(sintomas_detectados, sintomas_esperados):
    """
    Calcula la confianza de los sintomas detectados vs esperados
    
    Args:
        sintomas_detectados (list): Sintomas extraidos del texto
        sintomas_esperados (list): Sintomas de la plaga en la base de conocimiento
    
    Returns:
        float: Porcentaje de coincidencia (0-1)
    """
    if not sintomas_esperados:
        return 0.0
    
    if not sintomas_detectados:
        return 0.0
    
    # Contar coincidencias
    coincidencias = sum(1 for s in sintomas_detectados if s in sintomas_esperados)
    
    # Calcular score considerando tanto precision como cobertura
    precision = coincidencias / len(sintomas_detectados) if sintomas_detectados else 0
    cobertura = coincidencias / len(sintomas_esperados) if sintomas_esperados else 0
    
    # F1 score ponderado (favorecemos un poco mas la cobertura)
    if precision + cobertura > 0:
        confianza = (1.5 * precision * cobertura) / (0.5 * precision + cobertura)
    else:
        confianza = 0.0
    
    return min(confianza, 1.0)


def analizar_consulta_completa(texto):
    """
    Analiza una consulta completa extrayendo sintomas, contexto y posibles enfermedades
    
    Args:
        texto (str): Texto de la consulta del usuario
    
    Returns:
        dict: Analisis completo de la consulta
    """
    sintomas = extraer_sintomas(texto)
    contexto = extraer_contexto_ambiental(texto)
    enfermedades_mencionadas = detectar_enfermedad_directa(texto)
    
    return {
        'sintomas': sintomas,
        'contexto': contexto,
        'enfermedades_mencionadas': enfermedades_mencionadas,
        'texto_original': texto,
        'texto_normalizado': normalizar_texto(texto)
    }
