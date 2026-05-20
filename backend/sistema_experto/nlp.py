import re
from collections import Counter

# Mapeo expandido de palabras clave a síntomas
MAPA_SINTOMAS = {
    # Daño en raíces
    "raices": "raices_danadas",
    "raíces": "raices_danadas",
    "raiz": "raices_danadas",
    "raíz": "raices_danadas",
    "dañadas raices": "raices_danadas",
    "pudricion raices": "raices_danadas",
    "raices negras": "raices_danadas",
    "raices podridas": "raices_danadas",
    
    # Manchas en hojas
    "manchas": "manchas_hojas",
    "hojas negras": "manchas_hojas",
    "manchas oscuras": "manchas_hojas",
    "manchas marrones": "manchas_hojas",
    "manchas blancas": "manchas_hojas",
    "punteado": "manchas_hojas",
    "necrosis": "manchas_hojas",
    
    # Plantas débiles
    "planta debil": "planta_debil",
    "tallos debiles": "planta_debil",
    "tallo debil": "planta_debil",
    "tallos debil": "planta_debil",
    "débil": "planta_debil",
    "debil": "planta_debil",
    "marchita": "planta_debil",
    "marchitez": "planta_debil",
    "marchitamiento": "planta_debil",
    "amarillamiento": "hoja_amarilla",
    "clorosis": "hoja_amarilla",
    "decaimiento": "planta_debil",
    "flacidez": "planta_debil",
    "lento crecimiento": "crecimiento_lento",
    "crecimiento lento": "crecimiento_lento",
    "enano": "crecimiento_lento",
    
    # Humedad
    "humedad": "humedad_alta",
    "húmedo": "humedad_alta",
    "mojado": "humedad_alta",
    "agua": "humedad_alta",
    "lluvia": "humedad_alta",
    "riego": "humedad_alta",
    "encharcado": "humedad_alta",
    
    # Daños en tubérculos
    "tuberculo": "tuberculos_danados",
    "tubérculo": "tuberculos_danados",
    "tuberculos": "tuberculos_danados",
    "tubérculos": "tuberculos_danados",
    "tuberculo danado": "tuberculos_danados",
    "tuberculo dañado": "tuberculos_danados",
    "deforme": "tuberculos_danados",
    "deformed": "tuberculos_danados",
    
    # Pudrición
    "pudricion": "pudricion",
    "podredumbre": "pudricion",
    "podrido": "pudricion",
    "descomposicion": "pudricion",
    "blandura": "pudricion",
    "olor": "pudricion",
    
    # Galerías
    "galeria": "galerias_hojas",
    "galerías": "galerias_hojas",
    "tunel": "galerias_hojas",
    "túnel": "galerias_hojas",
    "perforación": "galerias_hojas",
    "perforaciones": "galerias_hojas",
    
    # Agujeros
    "agujero": "agujeros_hojas",
    "agujeros": "agujeros_hojas",
    "hoyo": "agujeros_hojas",
    "raspadura": "agujeros_hojas",
    
    # Amarillamiento
    "amarillo": "hoja_amarilla",
    "amarillamiento": "hoja_amarilla",
    "clorotico": "hoja_amarilla",
    "pálido": "hoja_palida",
    
    # Enrollamiento
    "enrollada": "hoja_enrollada",
    "enrollamiento": "hoja_enrollada",
    "rizado": "hoja_enrollada",
    "curvada": "hoja_enrollada",
    
    # Insectos visibles
    "pegajoso": "melaza",
    "sustancia pegajosa": "melaza",
    "insectos": "insectos_visibles",
    "gusano": "insectos_visibles",
    "larva": "insectos_visibles",
    "polilla": "insectos_visibles",
    "áfido": "insectos_visibles",
    "pulgón": "insectos_visibles",
    "mosca": "insectos_visibles",
    "acaros": "insectos_visibles",
    "trips": "insectos_visibles",
    "blanco": "insectos_visibles",
    
    # Manchas negras
    "manchas negras": "manchas_negras",
    "negro": "manchas_negras",
    "ennegrecimiento": "manchas_negras",
    "oscuridad": "manchas_negras",
    
    # Líneas blancas
    "línea blanca": "líneas_blancas",
    "líneas blancas": "líneas_blancas",
    "vena": "líneas_blancas",
    
    # Protuberancias
    "protuberancia": "protuberancias",
    "protuberancias": "protuberancias",
    "nódulo": "protuberancias",
    "costra": "protuberancias",
    "costroso": "protuberancias",
    "verruga": "protuberancias",
    
    # Desagradable olor
    "olor desagradable": "olor_desagradable",
    "mal olor": "olor_desagradable",
    "olor fétido": "olor_desagradable",
    "hediondo": "olor_desagradable",
}

# Stopwords en español que queremos ignorar
STOPWORDS = {
    'el', 'la', 'los', 'las', 'un', 'una', 'unos', 'unas', 'de', 'del', 'en', 'a',
    'y', 'o', 'pero', 'ni', 'porque', 'para', 'por', 'con', 'sin', 'sobre', 'entre',
    'que', 'cuál', 'cuales', 'qué', 'mí', 'ti', 'si', 'sí', 'está', 'estás', 'estamos',
    'estáis', 'están', 'estoy', 'eres', 'sois', 'soy', 'somos', 'sean', 'sea', 'siendo',
    'sido', 'habría', 'habrían', 'habrías', 'habríamos', 'habríais', 'hay', 'haya',
    'sean', 'sería', 'serías', 'seríamos', 'seríais', 'serían', 'seré', 'serás',
    'será', 'seremos', 'seréis', 'serán', 'mi', 'mi', 'mis', 'tu', 'tus', 'su', 'sus',
    'nuestro', 'nuestra', 'nuestros', 'nuestras', 'vuestro', 'vuestra', 'vuestros',
    'vuestras', 'tiene', 'tiene', 'tenido', 'tengo', 'tienes', 'tiene', 'tenemos',
    'tenéis', 'tienen', 'al', 'si', 'como', 'donde', 'cuando', 'muy', 'bien', 'mal',
    'más', 'menos', 'solo', 'solamente', 'nada', 'algo', 'alguien', 'otro', 'otro',
    'mismo', 'mismo', 'tal', 'también', 'tampoco', 'no', 'ni', 'jamás', 'nunca', 'ever',
    'cada', 'cual', 'cualquier', 'cualquiera', 'es', 'fue', 'era', 'fueron', 'eran', 'he',
    'has', 'ha', 'hemos', 'habéis', 'han', 'haya', 'hayas', 'hayamos', 'hayáis', 'hayan',
    'habría', 'habrías', 'habríamos', 'habríais', 'habrían'
}

def limpiar_texto(texto):
    """Limpia y normaliza el texto entrada"""
    # Convertir a minúsculas
    texto = texto.lower()
    
    # Remover acentos comunes
    acentos = {'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u', 'ñ': 'n'}
    for acento, letter in acentos.items():
        texto = texto.replace(acento, letter)
    
    # Remover caracteres especiales pero mantener espacios
    texto = re.sub(r'[^a-z0-9\s]', ' ', texto)
    
    # Remover espacios múltiples
    texto = re.sub(r'\s+', ' ', texto).strip()
    
    return texto

def extraer_palabras_clave(texto):
    """Extrae palabras clave del texto limpio"""
    palabras = texto.split()
    palabras_clave = [p for p in palabras if p not in STOPWORDS and len(p) > 2]
    return palabras_clave

def buscar_en_mapa(texto_limpio, palabras_clave):
    """Busca coincidencias en el mapa de síntomas"""
    sintomas = []
    texto_limpio = ' ' + texto_limpio + ' '
    
    # Primero buscar frases (mayor precisión)
    for frase, sintoma in MAPA_SINTOMAS.items():
        if frase in texto_limpio or frase in texto_limpio.replace(' ', ''):
            if sintoma not in sintomas:
                sintomas.append(sintoma)
    
    # Luego buscar palabras individuales si no hay coincidencias de frase
    if not sintomas:
        for palabra in palabras_clave:
            for clave, sintoma in MAPA_SINTOMAS.items():
                if palabra in clave.split():
                    if sintoma not in sintomas:
                        sintomas.append(sintoma)
    
    return sintomas

def extraer_sintomas(texto):
    """
    Función principal para extraer síntomas de un texto en lenguaje natural.
    
    Args:
        texto (str): Descripción del problema de la planta
    
    Returns:
        list: Lista de síntomas detectados
    """
    if not texto or not isinstance(texto, str):
        return []
    
    # Limpiar texto
    texto_limpio = limpiar_texto(texto)
    
    if not texto_limpio:
        return []
    
    # Extraer palabras clave
    palabras_clave = extraer_palabras_clave(texto_limpio)
    
    # Buscar síntomas
    sintomas = buscar_en_mapa(texto_limpio, palabras_clave)
    
    # Remover duplicados manteniendo orden
    sintomas = list(dict.fromkeys(sintomas))
    
    return sintomas

def calcular_confianza_sintomas(sintomas_detectados, sintomas_esperados):
    """
    Calcula la confianza de los síntomas detectados vs esperados
    
    Args:
        sintomas_detectados (list): Síntomas extraídos del texto
        sintomas_esperados (list): Síntomas de la plaga en la base de conocimiento
    
    Returns:
        float: Porcentaje de coincidencia (0-1)
    """
    if not sintomas_esperados:
        return 0.0
    
    coincidencias = sum(1 for s in sintomas_detectados if s in sintomas_esperados)
    confianza = coincidencias / len(sintomas_esperados)
    
    return min(confianza, 1.0)
