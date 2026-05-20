"""
Detección de preguntas de seguimiento y respuestas basadas en el último diagnóstico.
"""
import re

_PATRONES_CAUSA = (
    r'\bpor\s*que\b', r'\bporque\b', r'\bcausa\b', r'\bmotivo\b',
    r'\borigen\b', r'\bse\s+da\b', r'\bpor\s+que\s+se\b',
)
_PATRONES_TRATAMIENTO = (
    r'\bcomo\s+trat', r'\btratamiento\b', r'\bque\s+hago\b', r'\bcontrolar\b',
    r'\beliminar\b', r'\bcurar\b', r'\bfumig', r'\baplicar\b',
)
_PATRONES_PREVENCION = (
    r'\bprevenir\b', r'\bevitar\b', r'\bprevencion\b', r'\bproteger\b',
)
_PATRONES_EXPLICACION = (
    r'\bexplic', r'\bno\s+entiendo\b', r'\bque\s+es\b', r'\bhablamos\b',
    r'\bestamos\s+hablando\b', r'\bno\s+te\s+entiendo\b',
)
_PATRONES_REFERENCIA = (
    r'\besto\b', r'\beso\b', r'\bella\b', r'\bese\b', r'\besas?\b',
    r'\bla\s+enfermedad\b', r'\bese\s+problema\b', r'\bmi\s+cultivo\b',
)


def detectar_intencion(pregunta):
    """Retorna: causa | tratamiento | prevencion | explicacion | None"""
    texto = (pregunta or '').lower()
    texto = re.sub(r'\s+', ' ', texto).strip()
    if not texto:
        return None

    for patron in _PATRONES_CAUSA:
        if re.search(patron, texto):
            return 'causa'
    for patron in _PATRONES_TRATAMIENTO:
        if re.search(patron, texto):
            return 'tratamiento'
    for patron in _PATRONES_PREVENCION:
        if re.search(patron, texto):
            return 'prevencion'
    for patron in _PATRONES_EXPLICACION:
        if re.search(patron, texto):
            return 'explicacion'
    return None


def es_pregunta_seguimiento(pregunta, tiene_contexto=False):
    """True si la pregunta parece referirse al diagnóstico anterior."""
    if not pregunta:
        return False
    texto = pregunta.lower().strip()
    intencion = detectar_intencion(pregunta)

    if intencion and tiene_contexto:
        return True

    for patron in _PATRONES_REFERENCIA:
        if re.search(patron, texto):
            return tiene_contexto

    # Preguntas cortas con intención clara
    if intencion and len(texto.split()) <= 12:
        return tiene_contexto

    return False


def formatear_respuesta_seguimiento(intencion, diagnosticos, sintomas_detectados, consulta_previa=''):
    """Genera respuesta del sistema experto según la intención del usuario."""
    from sistema_experto.motor import syntoma_legible

    if not diagnosticos:
        return (
            'Aún no tengo un diagnóstico previo en esta conversación. '
            'Describe los síntomas (manchas, tallos, tubérculos) o sube una foto.'
        )

    principal = diagnosticos[0]
    nombre = principal.get('nombre', 'Enfermedad')
    confianza_pct = int(principal.get('confianza', 0) * 100)

    if intencion == 'causa':
        texto = (
            f'El problema más probable es {nombre} ({confianza_pct}% confianza). '
            f'Esto ocurre porque {principal.get("causa", "la causa no está registrada")}.'
        )
        if principal.get('condiciones'):
            texto += f' Condiciones favorables: {principal.get("condiciones")}.'
        if principal.get('descripcion'):
            texto += f' {principal.get("descripcion")}.'
        return texto.strip()

    if intencion == 'tratamiento':
        tratamientos = principal.get('tratamiento', [])
        if tratamientos:
            texto = f'Para tratar {nombre}, recomiendo: '
            texto += ' '.join(f'{i+1}. {t}.' for i, t in enumerate(tratamientos[:4]))
        else:
            texto = f'Para {nombre}, no hay recomendaciones específicas disponibles en la base de conocimiento.'
        if len(diagnosticos) > 1:
            texto += f' También puede ser {diagnosticos[1].get("nombre", "otra enfermedad")}.'
        return texto.strip()

    if intencion == 'prevencion':
        texto = (
            f'Para prevenir {nombre}, evita {principal.get("condiciones", "las condiciones que favorecen la plaga")}.'
        )
        prev = [t for t in principal.get('tratamiento', []) if any(w in t.lower() for w in ('evitar', 'rotación', 'drenaje', 'ventilación', 'prevenir', 'semilla'))]
        if prev:
            texto += ' También puedes: ' + ' '.join(f'{p}.' for p in prev[:3])
        if principal.get('causa'):
            texto += f' Origen: {principal.get("causa", "no disponible")}.'
        return texto.strip()

    if intencion == 'explicacion':
        texto = (
            f'Te explico {nombre} ({confianza_pct}% confianza): {principal.get("descripcion", "")}.'
        )
        if sintomas_detectados:
            sintomas = ', '.join(sintoma_legible(s) for s in sintomas_detectados)
            texto += f' Síntomas mencionados: {sintomas}.'
        if principal.get('causa'):
            texto += f' Causa: {principal.get("causa", "")}.'
        texto += ' ¿Quieres saber el tratamiento o más detalles de la causa?'
        return texto.strip()

    texto = f'Según el diagnóstico, el problema es {nombre} ({confianza_pct}% confianza). '
    if principal.get('causa'):
        texto += f' Causa: {principal.get("causa", "")}.'
    tratamientos = principal.get('tratamiento', [])
    if tratamientos:
        texto += ' Tratamiento: ' + ' '.join(f'{t}.' for t in tratamientos[:3])
    return texto.strip()
    return '\n'.join(lineas).strip()
