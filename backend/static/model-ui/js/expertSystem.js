window.ExpertSystem = (function() {
  const knowledge = {
    plagas: {
      'Lancha': {
        nombre: 'Lancha (Phytophthora infestans)',
        clasificacion: 'Enfermedad fúngica / oomiceto',
        sintomas: [
          'Manchas marrones o negras en las hojas',
          'Bordes quemados',
          'Moho blanco o gris en el envés',
          'Tallos ennegrecidos',
          'Pudrición de tubérculos'
        ],
        control: [
          'Aplicar fungicidas preventivos y curativos',
          'Eliminar plantas infectadas inmediatamente',
          'Rotación de cultivo con especies no susceptibles',
          'Usar semilla certificada',
          'Mejorar drenaje y ventilación del cultivo'
        ],
        severidad: 'Crítica'
      },
      'Babosa de la papa': {
        nombre: 'Babosa de la papa (Deroceras reticulatum)',
        clasificacion: 'Plaga de molusco',
        sintomas: [
          'Agujeros irregulares en hojas',
          'Hojas mordidas',
          'Rastros brillantes de baba',
          'Daños nocturnos',
          'Heces oscuras cerca de plantas'
        ],
        control: [
          'Usar cebos específicos para babosas',
          'Crear barreras de cobre alrededor de plantas',
          'Control biológico con depredadores naturales',
          'Reducir humedad excesiva',
          'Retirar restos vegetales en descomposición'
        ],
        severidad: 'Alta'
      },
      'Papa sana': {
        nombre: 'Papa sana',
        clasificacion: 'Cultivo saludable',
        sintomas: [
          'Hojas verdes uniformes',
          'Sin manchas ni decoloración',
          'Tallos firmes',
          'Ausencia de baba o moho',
          'Crecimiento uniforme'
        ],
        control: [
          'Monitoreo periódico',
          'Riego uniforme',
          'Ventilación adecuada',
          'Uso de semillas certificadas',
          'Mantener buenas prácticas de fertilización'
        ],
        severidad: 'Baja'
      }
    }
  };

  const reglas = [
    {
      nombre: 'Lancha',
      patron: ['lancha', 'phytophthora', 'tizon', 'tizón', 'moho', 'manchas marrones', 'manchas negras', 'bordes quemados', 'pudricion', 'tallos ennegrecidos']
    },
    {
      nombre: 'Babosa de la papa',
      patron: ['babosa', 'baba', 'deroceras', 'huecos', 'hojas mordidas', 'orificios', 'caracoles', 'agujeros', 'nocturno']
    },
    {
      nombre: 'Papa sana',
      patron: ['sana', 'saludable', 'sin plagas', 'bien', 'normal', 'bueno']
    }
  ];

  function normalize(text) {
    return text
      .toLowerCase()
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .replace(/[^a-z0-9\s]/g, ' ')
      .trim();
  }

  function containsAny(text, keywords) {
    return keywords.some(keyword => text.includes(keyword));
  }

  function inferirPlaga(text) {
    const normalized = normalize(text);
    for (const regla of reglas) {
      if (containsAny(normalized, regla.patron)) {
        return regla.nombre;
      }
    }
    return null;
  }

  function formatList(items) {
    return items.map(item => `• ${item}`).join('\n');
  }

  function crearRespuestaPara(plaga) {
    const data = knowledge.plagas[plaga];
    if (!data) {
      return 'No tengo suficiente información para identificar esa condición. Cuéntame más detalles: ¿manchas, baba, moho, agujeros o algún síntoma visible?';
    }

    return `🔎 Identificación probable: ${data.nombre}

Síntomas comunes:
${formatList(data.sintomas)}

Recomendaciones de control:
${formatList(data.control)}

Severidad: ${data.severidad}.`;
  }

  function getRecommendationFor(plaga) {
    const data = knowledge.plagas[plaga];
    if (!data) {
      return 'Necesito más información. Describe los síntomas con palabras como manchas, humedad, babas, hojas mordidas o moho.';
    }

    return `Según el sistema experto, la mejor acción es:
${formatList(data.control)}

Además, monitorea el cultivo cada 2-3 días y evita riegos excesivos.`;
  }

  function getResponse(mensaje, context = {}) {
    const texto = normalize(mensaje);
    const saludos = ['hola', 'buenas', 'buen dia', 'buenos dias', 'buenas tardes', 'buenas noches'];
    if (saludos.some(s => texto.startsWith(s))) {
      return 'Hola, soy el asistente experto de AgroDetect. Describe los síntomas de tu cultivo o pregunta por una plaga específica. Por ejemplo: “¿Qué hacer si hay manchas marrones en las hojas?”';
    }

    if (texto.includes('experto') || texto.includes('chat')) {
      return 'Soy el motor experto. Puedo ayudarte a identificar plagas de papa y recomendar acciones basadas en síntomas, condiciones y resultados de análisis.';
    }

    if (containsAny(texto, ['recomend', 'control', 'tratamient', 'qué hago', 'que hago', 'ayuda', 'accion', 'acciones'])) {
      const posiblePlaga = context.prediction || inferirPlaga(texto);
      if (posiblePlaga) {
        return getRecommendationFor(posiblePlaga);
      }
      return 'Para darte una recomendación necesito saber qué síntomas observas o cuál es la plaga probable. Describe si hay manchas, baba, agujeros, moho o si ya tienes un resultado de detección.';
    }

    if (context.prediction && containsAny(texto, ['ultima deteccion', 'última deteccion', 'ultima detección', 'última detección', 'resultado', 'deteccion', 'detección', 'mi plaga', 'mi resultado'])) {
      const data = knowledge.plagas[context.prediction.className];
      if (data) {
        return `🧾 Última detección guardada:\nPlaga probable: ${data.nombre}\nConfianza: ${(context.prediction.probability * 100).toFixed(1)}%\n\n${data.nombre} se identifica por:\n${formatList(data.sintomas)}\n\nRecomendaciones:\n${formatList(data.control)}`;
      }
      return 'No tengo información suficiente de tu última detección, pero puedo ayudarte si describes los síntomas.';
    }

    const posiblePlaga = context.prediction ? context.prediction.className : inferirPlaga(texto);
    if (posiblePlaga) {
      return crearRespuestaPara(posiblePlaga);
    }

    if (containsAny(texto, ['manchas', 'moho', 'baba', 'babosa', 'huecos', 'agujeros', 'tizon', 'tizón', 'phytophthora', 'deroceras'])) {
      const inferencia = inferirPlaga(texto);
      if (inferencia) {
        return crearRespuestaPara(inferencia);
      }
    }

    return 'No entendí completamente. ¿Puedes describir los síntomas con más precisión? Ejemplo: “Hay manchas marrones en las hojas”, “veo baba y agujeros”, “hay moho blanco en el envés”.';
  }

  return {
    getResponse
  };
})();
