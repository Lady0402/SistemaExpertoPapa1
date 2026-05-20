plagas = {
    "gusano_blanco": {
        "nombre": "Gusano Blanco 🐛",
        "sintomas": ["raices_danadas", "planta_debil", "crecimiento_lento"],
        "descripcion": "Larvas de Premnotrypes spp. que destruyen las raíces de la papa.",
        "causa": "Presencia de larvas en el suelo que atacan las raíces.",
        "condiciones": "Suelos húmedos y temperatura 15-20°C.",
        "tratamiento": [
            "Aplicar control biológico (entomopatógenos)",
            "Rotación de cultivos por 3 años",
            "Desinfección de semilla",
            "Aplicar insecticidas en drench si es necesario",
            "Mantener drenaje adecuado"
        ],
        "confianza_base": 0.8,
        "severidad": "Alta"
    },
    "tizon_tardio": {
        "nombre": "Tizón Tardío 🍂",
        "sintomas": ["manchas_hojas", "humedad_alta", "manchas_negras", "pudricion"],
        "descripcion": "Enfermedad causada por Phytophthora infestans, hongo destructivo.",
        "causa": "Humedad alta y temperaturas moderadas (12-25°C).",
        "condiciones": "Lluvia frecuente, rocío matinal, riego por aspersión.",
        "tratamiento": [
            "Aplicar fungicidas cúpricos o mancozeb",
            "Evitar exceso de humedad y mejorar ventilación",
            "Eliminar hojas infectadas",
            "Aplicar preventivos en temporada de riesgo",
            "Usar variedades resistentes"
        ],
        "confianza_base": 0.85,
        "severidad": "Muy Alta"
    },
    "polilla_papa": {
        "nombre": "Polilla de la Papa 🦋",
        "sintomas": ["galerias_hojas", "pudricion", "agujeros_hojas", "planta_debil"],
        "descripcion": "Larvas de Phthorimaea operculella que hacen galerías en tubérculos.",
        "causa": "Insecto que perfora hojas y tubérculos.",
        "condiciones": "Temperaturas cálidas (18-25°C) y humedad moderada.",
        "tratamiento": [
            "Usar trampas de feromonas",
            "Aplicar Bacillus thuringiensis",
            "Insecticidas sintéticos si es necesario",
            "Mejorar almacenamiento con baja temperatura",
            "Control de malezas hospederas"
        ],
        "confianza_base": 0.75,
        "severidad": "Media"
    },
    "marchites_verticilum": {
        "nombre": "Marchitez por Verticillium 🌱",
        "sintomas": ["marchita", "amarillamiento", "crecimiento_lento", "hoja_palida"],
        "descripcion": "Enfermedad vascular causada por Verticillium albo-atrum.",
        "causa": "Hongo del suelo que bloquea los vasos vasculares.",
        "condiciones": "Suelos contaminados, temperatura 18-22°C.",
        "tratamiento": [
            "Rotación de cultivos por 4+ años",
            "Usar semilla certificada",
            "Mejorar drenaje del suelo",
            "Aplicar abonos orgánicos para vigencia",
            "Control de malezas"
        ],
        "confianza_base": 0.70,
        "severidad": "Alta"
    },
    "sarna_fungosa": {
        "nombre": "Sarna Fungosa 🥔",
        "sintomas": ["tuberculos_danados", "protuberancias", "deforme", "costroso"],
        "descripcion": "Enfermedad de los tubérculos causada por Rhizoctonia solani.",
        "causa": "Hongo presente en el suelo que ataca tubérculos.",
        "condiciones": "Suelos fríos, húmedos y ácidos.",
        "tratamiento": [
            "Usar semilla certificada de variedades resistentes",
            "Encalado para aumentar pH del suelo",
            "Rotación de cultivos",
            "Drenaje adecuado",
            "Evitar heridas en tubérculos durante cosecha"
        ],
        "confianza_base": 0.65,
        "severidad": "Media"
    },
    "pulgon_afido": {
        "nombre": "Áfido/Pulgón 🔴",
        "sintomas": ["hoja_enrollada", "hoja_amarilla", "pegajoso", "melaza"],
        "descripcion": "Pulgones que chupan savia de las hojas.",
        "causa": "Insectos pequeños que se alimentan de savia vegetal.",
        "condiciones": "Temperaturas cálidas (15-25°C).",
        "tratamiento": [
            "Aplicar insecticidas naturales (jabón, neem)",
            "Usar depredadores naturales (mariquitas)",
            "Aplicar insecticidas sintéticos si es grave",
            "Mejorar ventilación",
            "Control de malezas"
        ],
        "confianza_base": 0.70,
        "severidad": "Media"
    },
    "minador_hoja": {
        "nombre": "Minador de Hojas 🌿",
        "sintomas": ["galerias_hojas", "agujeros_hojas", "líneas_blancas"],
        "descripcion": "Larvas que crean galerías dentro de las hojas.",
        "causa": "Insecto que perfora y se alimenta dentro del tejido foliar.",
        "condiciones": "Invernaderos y temperaturas moderadas.",
        "tratamiento": [
            "Remover hojas infectadas",
            "Aplicar insecticidas sistémicos",
            "Control biológico con parasitoides",
            "Ventilación adecuada",
            "Cuarentena de plantas infectadas"
        ],
        "confianza_base": 0.68,
        "severidad": "Media"
    },
    "pudricion_seca": {
        "nombre": "Pudrición Seca Bacteriana 💀",
        "sintomas": ["pudricion", "tuberculos_danados", "olor_desagradable", "descomposicion"],
        "descripcion": "Enfermedad bacteriana que causa pudrición seca de tubérculos.",
        "causa": "Bacterias Dickeya o Pectobacterium en tubérculos.",
        "condiciones": "Heridas en tubérculos, almacenamiento en calor.",
        "tratamiento": [
            "Usar semilla certificada libre de bacterias",
            "Evitar heridas durante cosecha",
            "Almacenar en frío (4-8°C) y baja humedad",
            "Desinfectar equipos",
            "Eliminar tubérculos infectados"
        ],
        "confianza_base": 0.72,
        "severidad": "Alta"
    },
    "nematodo_quiste": {
        "nombre": "Nematodo del Quiste de Papa 🧬",
        "sintomas": ["crecimiento_lento", "raices_danadas", "planta_debil", "amarillamiento"],
        "descripcion": "Nematodos parásitos que atacan raíces causando quistes.",
        "causa": "Globodera pallida o Globodera rostochiensis en el suelo.",
        "condiciones": "Suelos contaminados con el patógeno.",
        "tratamiento": [
            "Usar variedades resistentes",
            "Rotación de cultivos por 5+ años",
            "Usar semilla certificada",
            "Análisis de suelo previo",
            "Desinfección de herramientas",
            "Solarización del suelo si es posible"
        ],
        "confianza_base": 0.80,
        "severidad": "Muy Alta"
    },
    "sin_diagnostico": {
        "nombre": "Sin diagnóstico claro",
        "sintomas": [],
        "descripcion": "No se pudieron identificar síntomas característicos.",
        "causa": "Información insuficiente o síntomas atípicos.",
        "condiciones": "Varios posibles factores.",
        "tratamiento": [
            "Proporcionar más detalles sobre los síntomas",
            "Tomar fotografías de las plantas afectadas",
            "Considerar estrés hídrico, problemas nutricionales o factores ambientales",
            "Consultar con un especialista agrícola local"
        ],
        "confianza_base": 0.0,
        "severidad": "Desconocida"
    }
}
