"""
Base de conocimiento del Sistema Experto de Plagas de Papa
Incluye enfermedades, sintomas, tratamientos y recetas detalladas
"""

plagas = {
    "tizon_tardio": {
        "nombre": "Tizon Tardio (Phytophthora infestans)",
        "nombre_cientifico": "Phytophthora infestans",
        "tipo": "Enfermedad fungica",
        "sintomas": ["manchas_hojas", "humedad_alta", "manchas_negras", "pudricion", "lesiones_acuosas", "micelio_blanco"],
        "descripcion": "Enfermedad devastadora causada por el oomiceto Phytophthora infestans. Es una de las enfermedades mas destructivas del cultivo de papa a nivel mundial, capaz de destruir campos enteros en pocos dias bajo condiciones favorables.",
        "causa": "Propagacion del patogeno mediante esporas (esporangios) que se dispersan por viento y lluvia. El ciclo de infeccion puede completarse en 4-5 dias.",
        "condiciones": "Humedad relativa mayor al 90%, temperaturas entre 12-25 C, lluvias frecuentes, rocio matinal abundante, noches frias y dias templados.",
        "sintomas_detallados": [
            "Manchas irregulares de color verde oscuro a marron en hojas",
            "Lesiones acuosas que se tornan necroticas rapidamente",
            "Micelio blanquecino en el enves de las hojas (en condiciones humedas)",
            "Tallos con lesiones marrones que pueden rodear completamente el tallo",
            "Tuberculos con manchas irregulares marron-rojizas bajo la piel",
            "Pudricion seca granular de color marron en la pulpa del tuberculo"
        ],
        "tratamiento": [
            "Aplicar fungicidas cupricos preventivos (oxicloruro de cobre 2-3 kg/ha)",
            "Usar fungicidas sistemicos como Metalaxyl + Mancozeb",
            "Aplicar Clorotalonil 1.5-2 L/ha cada 7-10 dias",
            "Eliminar y quemar plantas infectadas inmediatamente",
            "Mejorar drenaje y ventilacion del cultivo",
            "Usar variedades resistentes certificadas"
        ],
        "receta_tratamiento": {
            "preventivo": {
                "nombre": "Aplicacion preventiva con cobre",
                "ingredientes": [
                    "Oxicloruro de cobre 85% WP: 2.5 kg/ha",
                    "Adherente agricola: 250 ml/200L agua",
                    "Agua: 200-400 L/ha segun equipo"
                ],
                "preparacion": "Mezclar el cobre con agua en el tanque, agregar adherente. Agitar constantemente.",
                "aplicacion": "Aplicar cada 7 dias en epocas de riesgo. Cubrir bien el enves de las hojas.",
                "precauciones": "Usar equipo de proteccion. No aplicar con temperaturas mayores a 28 C."
            },
            "curativo": {
                "nombre": "Tratamiento sistemico para infeccion activa",
                "ingredientes": [
                    "Metalaxyl-M + Mancozeb (Ridomil Gold): 2.5 kg/ha",
                    "Fosfito de potasio: 2 L/ha",
                    "Agua: 300-400 L/ha"
                ],
                "preparacion": "Disolver productos en orden: primero fosfito, luego Ridomil. Agitar bien.",
                "aplicacion": "Aplicar inmediatamente al detectar sintomas. Repetir a los 5-7 dias.",
                "precauciones": "Respetar periodo de carencia de 14 dias antes de cosecha."
            }
        },
        "prevencion": [
            "Usar semilla certificada libre de patogenos",
            "Rotar cultivos por minimo 2-3 anos",
            "Eliminar plantas voluntarias y malezas hospederas",
            "Evitar riego por aspersion en horas de la tarde",
            "Monitorear condiciones climaticas (usar alertas fitosanitarias)",
            "Cosechar en condiciones secas"
        ],
        "confianza_base": 0.85,
        "severidad": "Muy Alta",
        "imagen_referencia": "tizon_tardio.jpg"
    },
    
    "tizon_temprano": {
        "nombre": "Tizon Temprano (Alternaria solani)",
        "nombre_cientifico": "Alternaria solani",
        "tipo": "Enfermedad fungica",
        "sintomas": ["manchas_concentricas", "manchas_hojas", "hojas_secas", "anillos_concentricos"],
        "descripcion": "Enfermedad fungica causada por Alternaria solani. Produce manchas caracteristicas con anillos concentricos (ojo de buey). Afecta principalmente hojas viejas y plantas estresadas.",
        "causa": "El hongo sobrevive en residuos de cultivo y se propaga por viento y salpicadura de lluvia. El estres nutricional predispone a la planta.",
        "condiciones": "Temperaturas de 24-29 C, periodos alternos de humedad y sequia, deficiencia de nitrogeno, plantas debilitadas o senescentes.",
        "sintomas_detallados": [
            "Manchas circulares con anillos concentricos (patron de diana)",
            "Lesiones de 1-2 cm que inician en hojas basales",
            "Halo amarillo alrededor de las manchas",
            "Defoliacion prematura de hojas inferiores",
            "Lesiones oscuras y hundidas en tallos",
            "Pudricion seca en el extremo del pedunculo del tuberculo"
        ],
        "tratamiento": [
            "Aplicar Mancozeb 80% WP: 2-2.5 kg/ha",
            "Usar Clorotalonil 720 SC: 1.5-2 L/ha",
            "Aplicar Azoxystrobin + Difenoconazol",
            "Fertilizacion balanceada con enfasis en nitrogeno",
            "Eliminar hojas basales infectadas",
            "Mejorar vigor de la planta"
        ],
        "receta_tratamiento": {
            "preventivo": {
                "nombre": "Proteccion con fungicidas de contacto",
                "ingredientes": [
                    "Mancozeb 80% WP: 2.5 kg/ha",
                    "Adherente-penetrante: 200 ml/200L",
                    "Agua: 200-300 L/ha"
                ],
                "preparacion": "Disolver Mancozeb en agua, agregar adherente al final.",
                "aplicacion": "Iniciar aplicaciones cuando plantas tengan 15-20 cm. Repetir cada 10-14 dias.",
                "precauciones": "Rotar con fungicidas de diferente modo de accion."
            },
            "curativo": {
                "nombre": "Control con estrobirulinas",
                "ingredientes": [
                    "Azoxystrobin 250 SC: 400 ml/ha",
                    "Fertilizante foliar alto en N: 2 L/ha",
                    "Agua: 200-300 L/ha"
                ],
                "preparacion": "Mezclar en orden: agua, fertilizante, fungicida.",
                "aplicacion": "Aplicar al detectar primeros sintomas. Maximo 2 aplicaciones consecutivas.",
                "precauciones": "No exceder 3 aplicaciones de estrobirulinas por ciclo."
            }
        },
        "prevencion": [
            "Fertilizacion equilibrada NPK",
            "Riego adecuado sin estres hidrico",
            "Rotacion de cultivos",
            "Eliminar residuos de cosecha anterior",
            "Usar variedades tolerantes"
        ],
        "confianza_base": 0.80,
        "severidad": "Alta",
        "imagen_referencia": "tizon_temprano.jpg"
    },
    
    "punta_morada": {
        "nombre": "Punta Morada (Fitoplasma)",
        "nombre_cientifico": "Candidatus Phytoplasma",
        "tipo": "Enfermedad bacteriana (Fitoplasma)",
        "sintomas": ["hojas_moradas", "enrollamiento_hojas", "tuberculos_aereos", "enanismo", "amarillamiento", "proliferacion_brotes"],
        "descripcion": "Enfermedad causada por fitoplasmas transmitidos por insectos vectores (chicharritas). Provoca coloracion purpura en hojas apicales y graves perdidas economicas por deformacion de tuberculos.",
        "causa": "Transmision por chicharritas (Bactericera cockerelli, Macrosteles spp.) que inyectan fitoplasmas al alimentarse. No hay transmision por semilla infectada confirmada.",
        "condiciones": "Presencia de insectos vectores, temperaturas moderadas (15-25 C), cultivos cercanos infectados, ausencia de control de vectores.",
        "sintomas_detallados": [
            "Coloracion purpura o rojiza en hojas superiores (apicales)",
            "Enrollamiento hacia arriba de hojas jovenes",
            "Formacion de tuberculos aereos en axilas de hojas",
            "Enanismo y acortamiento de entrenudos",
            "Proliferacion de brotes laterales (escoba de bruja)",
            "Amarillamiento general de la planta",
            "Tuberculos con brotacion prematura y deforme",
            "Necrosis vascular en tuberculos (red vascular oscura)"
        ],
        "tratamiento": [
            "Control intensivo de chicharritas vectores",
            "Aplicar Imidacloprid 350 SC: 300-400 ml/ha",
            "Usar Tiametoxam 25 WG: 200-300 g/ha",
            "Eliminar plantas infectadas inmediatamente",
            "Aplicar aceites minerales para reducir transmision",
            "Usar barreras fisicas (mallas antiafidos)"
        ],
        "receta_tratamiento": {
            "preventivo": {
                "nombre": "Control preventivo de vectores",
                "ingredientes": [
                    "Imidacloprid 350 SC: 350 ml/ha",
                    "Aceite mineral agricola: 1 L/200L agua",
                    "Agua: 200-300 L/ha"
                ],
                "preparacion": "Mezclar insecticida con agua, agregar aceite al final.",
                "aplicacion": "Aplicar desde emergencia, repetir cada 10-15 dias. Enfatizar en bordes del cultivo.",
                "precauciones": "Rotar insecticidas para evitar resistencia. Monitorear con trampas amarillas."
            },
            "curativo": {
                "nombre": "Manejo de plantas infectadas",
                "ingredientes": [
                    "Tiametoxam 25 WG: 250 g/ha",
                    "Cipermetrina 25 EC: 300 ml/ha (para adultos)",
                    "Agua: 200-300 L/ha"
                ],
                "preparacion": "Mezclar productos en tanque con agua.",
                "aplicacion": "Aplicar al detectar primeros sintomas. Eliminar y enterrar plantas muy afectadas.",
                "precauciones": "Las plantas infectadas no se recuperan. El objetivo es proteger plantas sanas."
            }
        },
        "prevencion": [
            "Monitoreo constante con trampas amarillas pegajosas",
            "Eliminar malezas hospederas de chicharritas",
            "Usar semilla de zonas libres de la enfermedad",
            "Establecer barreras de cultivos trampa",
            "Evitar siembras escalonadas en la misma zona",
            "Sincronizar siembras con agricultores vecinos"
        ],
        "confianza_base": 0.82,
        "severidad": "Muy Alta",
        "imagen_referencia": "punta_morada.jpg"
    },
    
    "gusano_blanco": {
        "nombre": "Gusano Blanco (Premnotrypes spp.)",
        "nombre_cientifico": "Premnotrypes vorax, P. suturicallus",
        "tipo": "Plaga insectil",
        "sintomas": ["raices_danadas", "planta_debil", "crecimiento_lento", "tuberculos_danados", "galerias_tuberculos"],
        "descripcion": "Plaga de gran importancia economica en zonas andinas. Las larvas (gusanos blancos con cabeza marron) excavan galerias en los tuberculos, causando perdidas severas en calidad y rendimiento.",
        "causa": "Adultos (gorgojos) depositan huevos cerca del cuello de la planta. Las larvas eclosionan y migran al suelo donde atacan raices y tuberculos.",
        "condiciones": "Suelos humedos, temperaturas de 15-20 C, altitudes de 2800-4000 msnm, ausencia de rotacion de cultivos.",
        "sintomas_detallados": [
            "Plantas con crecimiento debil y clorotico",
            "Raices con mordeduras y danos superficiales",
            "Tuberculos con multiples galerias y agujeros",
            "Presencia de larvas blancas en forma de C en tuberculos",
            "Adultos negros de 6-8 mm escondidos bajo terrones",
            "Mayor dano en tuberculos profundos"
        ],
        "tratamiento": [
            "Aplicar Clorpirifos granulado al suelo: 25-30 kg/ha",
            "Usar Beauveria bassiana (control biologico): 2 kg/ha",
            "Aplicar Metarhizium anisopliae al suelo",
            "Recoleccion manual de adultos al anochecer",
            "Cosecha oportuna para reducir exposicion",
            "Rotacion de cultivos por 3+ anos"
        ],
        "receta_tratamiento": {
            "preventivo": {
                "nombre": "Control biologico con entomopatogenos",
                "ingredientes": [
                    "Beauveria bassiana (concentrado): 2 kg/ha",
                    "Melaza o azucar: 500 g/200L",
                    "Agua: 200-400 L/ha"
                ],
                "preparacion": "Disolver melaza en agua tibia, agregar Beauveria. Dejar reposar 30 min.",
                "aplicacion": "Aplicar al suelo en drench alrededor de las plantas. Realizar al atardecer. Repetir cada 15-20 dias.",
                "precauciones": "No mezclar con fungicidas. Almacenar producto biologico en frio."
            },
            "curativo": {
                "nombre": "Control quimico para infestacion severa",
                "ingredientes": [
                    "Clorpirifos 48% EC: 1.5-2 L/ha en drench",
                    "O Clorpirifos granulado 5%: 25-30 kg/ha",
                    "Agua: 400-600 L/ha (para drench)"
                ],
                "preparacion": "Diluir en agua para aplicacion en drench al suelo.",
                "aplicacion": "Aplicar al suelo dirigido a la base de plantas. Incorporar con riego.",
                "precauciones": "Extremadamente toxico. Usar EPP completo. Periodo de carencia 21 dias."
            }
        },
        "prevencion": [
            "Rotacion con cultivos no hospederos (cereales, habas)",
            "Uso de semilla limpia de zonas sin plaga",
            "Aporques altos para proteger tuberculos",
            "Trampas con plastico para captura de adultos",
            "Cosecha temprana si hay presion de plaga",
            "Destruccion de residuos de cosecha"
        ],
        "confianza_base": 0.80,
        "severidad": "Alta",
        "imagen_referencia": "gusano_blanco.jpg"
    },
    
    "polilla_papa": {
        "nombre": "Polilla de la Papa (Phthorimaea operculella)",
        "nombre_cientifico": "Phthorimaea operculella",
        "tipo": "Plaga insectil",
        "sintomas": ["galerias_hojas", "pudricion", "agujeros_hojas", "planta_debil", "minas_hojas", "tuberculos_minados"],
        "descripcion": "Plaga de importancia mundial. Las larvas minan hojas, tallos y tuberculos tanto en campo como en almacen. En almacenamiento puede destruir completamente la cosecha.",
        "causa": "Adultos (pequenas polillas grisaceas) ovipositan en hojas, tallos y ojos de tuberculos. Las larvas (orugas rosadas) excavan galerias alimentandose.",
        "condiciones": "Clima calido y seco (18-30 C), almacenamiento a temperatura ambiente, tuberculos expuestos en campo, ausencia de aporque.",
        "sintomas_detallados": [
            "Minas serpentinas en hojas (larvas jovenes)",
            "Galerias en tallos que causan marchitamiento",
            "Pequenos agujeros de entrada en tuberculos",
            "Galerias con excremento en pulpa del tuberculo",
            "Larvas rosadas de 10-12 mm en tuberculos",
            "Pudricion secundaria por hongos y bacterias"
        ],
        "tratamiento": [
            "Aplicar Bacillus thuringiensis var. kurstaki: 1 kg/ha",
            "Usar trampas de feromonas para monitoreo y captura",
            "Aplicar Spinosad 480 SC: 200-300 ml/ha",
            "Almacenar tuberculos a temperatura menor a 10 C",
            "Usar Baculovirus de polilla en almacen",
            "Tratamiento de tuberculos-semilla con insecticidas"
        ],
        "receta_tratamiento": {
            "campo": {
                "nombre": "Control biologico en campo",
                "ingredientes": [
                    "Bacillus thuringiensis kurstaki: 1 kg/ha",
                    "Melaza: 500 ml/200L agua",
                    "Agua: 200-300 L/ha"
                ],
                "preparacion": "Mezclar Bt con agua y melaza como protector UV.",
                "aplicacion": "Aplicar al atardecer cada 7-10 dias durante vuelo de adultos.",
                "precauciones": "Sensible a rayos UV. No mezclar con productos alcalinos."
            },
            "almacen": {
                "nombre": "Proteccion de tuberculos en almacen",
                "ingredientes": [
                    "Baculovirus de polilla (PhopGV): segun indicaciones",
                    "Hojas de muna o eucalipto: capa de 5 cm",
                    "Alternativa: Deltametrina 2.5% polvo: 50 g/100 kg"
                ],
                "preparacion": "Limpiar y secar almacen. Aplicar producto sobre tuberculos.",
                "aplicacion": "Cubrir tuberculos con plantas repelentes. Mantener oscuridad y ventilacion.",
                "precauciones": "No consumir tuberculos tratados con quimicos sin periodo de carencia."
            }
        },
        "prevencion": [
            "Aporques altos y frecuentes",
            "Cosecha oportuna sin exponer tuberculos",
            "Almacenamiento en frio (menor a 10 C)",
            "Uso de trampas de luz para adultos",
            "Destruccion de residuos infestados",
            "Seleccion de semilla sana"
        ],
        "confianza_base": 0.75,
        "severidad": "Media-Alta",
        "imagen_referencia": "polilla_papa.jpg"
    },
    
    "marchites_verticilum": {
        "nombre": "Marchitez por Verticillium",
        "nombre_cientifico": "Verticillium dahliae, V. albo-atrum",
        "tipo": "Enfermedad fungica",
        "sintomas": ["marchita", "amarillamiento", "crecimiento_lento", "hoja_palida", "marchitez_unilateral", "necrosis_vascular"],
        "descripcion": "Enfermedad vascular causada por hongos del genero Verticillium. Tapona los vasos xilematicos impidiendo el transporte de agua y nutrientes. Muy persistente en el suelo.",
        "causa": "Microesclerocios del hongo en el suelo que infectan raices. El patogeno coloniza el sistema vascular y produce toxinas.",
        "condiciones": "Suelos contaminados, temperaturas de 18-22 C, estres hidrico, suelos compactados, monocultivo de solanaceas.",
        "sintomas_detallados": [
            "Amarillamiento progresivo iniciando en hojas basales",
            "Marchitez unilateral (medio lado de la planta)",
            "Necrosis en forma de V en hojas",
            "Decoloracion vascular marron en tallos (corte transversal)",
            "Muerte prematura de plantas",
            "Tuberculos aparentemente sanos pero con menor calibre"
        ],
        "tratamiento": [
            "No existe tratamiento quimico efectivo durante el cultivo",
            "Solarizacion del suelo por 4-6 semanas",
            "Aplicar Trichoderma harzianum al suelo: 2 kg/ha",
            "Biofumigacion con residuos de brassicas",
            "Incorporar materia organica para actividad microbiana",
            "Encalado si pH es acido"
        ],
        "receta_tratamiento": {
            "preventivo": {
                "nombre": "Biocontrol con Trichoderma",
                "ingredientes": [
                    "Trichoderma harzianum (1x10^9 UFC/g): 2-3 kg/ha",
                    "Compost o humus: 1-2 t/ha",
                    "Agua para drench: 200-400 L/ha"
                ],
                "preparacion": "Mezclar Trichoderma con compost humedo. Dejar activar 24-48 horas.",
                "aplicacion": "Incorporar al suelo antes de siembra. Repetir aplicaciones en drench cada 30 dias.",
                "precauciones": "No aplicar fungicidas quimicos simultaneamente."
            },
            "manejo_suelo": {
                "nombre": "Solarizacion del suelo",
                "ingredientes": [
                    "Plastico transparente calibre 4-6",
                    "Agua para humedecer suelo",
                    "Materia organica fresca (opcional): 10 t/ha"
                ],
                "preparacion": "Incorporar materia organica, regar hasta saturacion.",
                "aplicacion": "Cubrir suelo con plastico, sellar bordes. Mantener 4-6 semanas en epoca calida.",
                "precauciones": "Realizar en epoca de mayor radiacion solar."
            }
        },
        "prevencion": [
            "Rotacion de cultivos por 4+ anos con no solanaceas",
            "Usar semilla certificada libre de patogenos",
            "Mejorar drenaje y estructura del suelo",
            "Eliminar residuos de cultivos enfermos",
            "Desinfectar herramientas de trabajo",
            "Control de nemtodos que facilitan entrada"
        ],
        "confianza_base": 0.70,
        "severidad": "Alta",
        "imagen_referencia": "verticillium.jpg"
    },
    
    "sarna_comun": {
        "nombre": "Sarna Comun (Streptomyces scabies)",
        "nombre_cientifico": "Streptomyces scabies",
        "tipo": "Enfermedad bacteriana",
        "sintomas": ["tuberculos_danados", "costras_tuberculos", "lesiones_superficiales", "piel_rugosa"],
        "descripcion": "Enfermedad causada por bacterias del genero Streptomyces. Produce lesiones costrosas en la superficie de los tuberculos que reducen su valor comercial aunque no afectan la parte interna.",
        "causa": "Bacterias del suelo que infectan a traves de lenticelas y heridas en la piel del tuberculo en formacion.",
        "condiciones": "Suelos alcalinos (pH mayor a 5.5), baja humedad durante tuberizacion, suelos arenosos, exceso de cal.",
        "sintomas_detallados": [
            "Lesiones superficiales de color marron corchoso",
            "Costras circulares o irregulares en piel del tuberculo",
            "Lesiones que pueden ser hundidas, elevadas o planas",
            "Piel agrietada y rugosa en casos severos",
            "No afecta la pulpa del tuberculo",
            "Reduce calidad comercial significativamente"
        ],
        "tratamiento": [
            "Acidificar el suelo con azufre elemental: 300-500 kg/ha",
            "Mantener humedad constante durante tuberizacion",
            "Aplicar sulfato de manganeso: 25-30 kg/ha",
            "Usar semilla certificada libre de sarna",
            "Tratar semilla con fungicidas antes de siembra",
            "Rotacion con cultivos acidificantes"
        ],
        "receta_tratamiento": {
            "preventivo": {
                "nombre": "Acidificacion del suelo",
                "ingredientes": [
                    "Azufre elemental: 300-500 kg/ha",
                    "Sulfato de amonio: como fuente de N",
                    "Evitar cal y cenizas"
                ],
                "preparacion": "Aplicar azufre al voleo 2-3 meses antes de siembra.",
                "aplicacion": "Incorporar al suelo con labranza. El azufre acidifica lentamente.",
                "precauciones": "Verificar pH periodicamente. No sobreacidificar."
            },
            "durante_cultivo": {
                "nombre": "Manejo de humedad y nutricion",
                "ingredientes": [
                    "Riego frecuente durante tuberizacion",
                    "Sulfato de manganeso: 25 kg/ha",
                    "Materia organica acida (turba): si disponible"
                ],
                "preparacion": "Programar riegos para mantener humedad constante.",
                "aplicacion": "Regar cada 3-4 dias durante formacion de tuberculos. Aplicar manganeso foliar.",
                "precauciones": "Evitar encharcamiento. Equilibrar con necesidades de tizon."
            }
        },
        "prevencion": [
            "Mantener pH del suelo entre 5.0 y 5.5",
            "Riego adecuado durante tuberizacion",
            "Evitar encalado excesivo",
            "Rotacion con cultivos no hospederos",
            "Usar variedades tolerantes",
            "Incorporar azufre al suelo"
        ],
        "confianza_base": 0.72,
        "severidad": "Media",
        "imagen_referencia": "sarna_comun.jpg"
    },
    
    "sarna_fungosa": {
        "nombre": "Sarna Fungosa (Spongospora subterranea)",
        "nombre_cientifico": "Spongospora subterranea",
        "tipo": "Enfermedad fungica",
        "sintomas": ["tuberculos_danados", "protuberancias", "deforme", "costroso", "pustulas_tuberculos"],
        "descripcion": "Enfermedad causada por un plasmodioforo que ataca tuberculos y raices. Produce pustulas caracteristicas y es vector del virus PMTV. Muy persistente en el suelo.",
        "causa": "Zoosporas del patogeno infectan a traves de pelos radiculares y lenticelas de tuberculos. Las esporas persisten mas de 10 anos en el suelo.",
        "condiciones": "Suelos frios y humedos, temperaturas de 12-18 C, pH entre 4.7 y 7.6, suelos pesados con mal drenaje.",
        "sintomas_detallados": [
            "Pustulas elevadas de 2-10 mm en tuberculos",
            "Al romperse las pustulas liberan polvo marron (esporas)",
            "Agallas en raices (rosetas blancas)",
            "Deformacion severa de tuberculos",
            "Cancros en estolones",
            "Puede transmitir el virus PMTV"
        ],
        "tratamiento": [
            "No hay tratamiento quimico efectivo",
            "Usar semilla certificada libre de sarna",
            "Encalar suelos muy acidos (pH menor a 5)",
            "Mejorar drasticamente el drenaje",
            "Aplicar Fluazinam preventivo: 2 L/ha",
            "Rotacion larga de 7+ anos"
        ],
        "receta_tratamiento": {
            "preventivo": {
                "nombre": "Tratamiento de semilla y suelo",
                "ingredientes": [
                    "Fluazinam 500 SC: 1-1.5 L/ha en drench",
                    "Flusulfamida 50% WP: 2 kg/ha",
                    "Agua: 400-600 L/ha"
                ],
                "preparacion": "Diluir producto en agua para aplicacion al suelo.",
                "aplicacion": "Aplicar en surco antes de siembra. Tratar semilla por inmersion.",
                "precauciones": "Efectividad limitada. La prevencion es clave."
            },
            "manejo_largo_plazo": {
                "nombre": "Saneamiento del suelo",
                "ingredientes": [
                    "Cal agricola: segun necesidad para subir pH",
                    "Arena o grava para drenaje",
                    "Cultivos de cobertura no hospederos"
                ],
                "preparacion": "Planificar rotacion larga sin solanaceas.",
                "aplicacion": "Implementar drenajes. Rotar minimo 7 anos con cereales, pastos, leguminosas.",
                "precauciones": "Evitar mover suelo contaminado a parcelas limpias."
            }
        },
        "prevencion": [
            "Semilla certificada de zonas libres",
            "Rotacion larga (7+ anos)",
            "Excelente drenaje del suelo",
            "Evitar traslado de suelo contaminado",
            "Desinfectar maquinaria y herramientas",
            "No usar tuberculos infectados como semilla"
        ],
        "confianza_base": 0.68,
        "severidad": "Alta",
        "imagen_referencia": "sarna_fungosa.jpg"
    },
    
    "rizoctonia": {
        "nombre": "Rizoctoniasis (Rhizoctonia solani)",
        "nombre_cientifico": "Rhizoctonia solani AG-3",
        "tipo": "Enfermedad fungica",
        "sintomas": ["costras_negras", "estrangulamiento_tallo", "tuberculos_aereos", "brotes_danados"],
        "descripcion": "Enfermedad causada por Rhizoctonia solani. Produce esclerocios negros (costra negra) en tuberculos y puede estrangular brotes emergentes, reduciendo stands de plantas.",
        "causa": "El hongo sobrevive como esclerocios en tuberculos-semilla y en el suelo. Ataca brotes, tallos y estolones.",
        "condiciones": "Suelos frios y humedos durante emergencia, temperaturas de 15-18 C, siembra profunda, emergencia lenta.",
        "sintomas_detallados": [
            "Esclerocios negros adheridos a la piel del tuberculo (costra negra)",
            "Cancros marrones en brotes bajo el suelo",
            "Estrangulamiento de tallos a nivel del suelo",
            "Formacion de tuberculos aereos en axilas",
            "Tallos blanqueados con micelio en condiciones humedas",
            "Emergencia desuniforme y plantas debiles"
        ],
        "tratamiento": [
            "Tratar semilla con Pencycuron 250 SC: 150 ml/100 kg",
            "Aplicar Flutolanil 50% WP: 1.5 kg/ha al surco",
            "Usar Trichoderma como biocontrol al suelo",
            "Evitar siembra profunda (max 10-12 cm)",
            "Sembrar en suelo calido (mayor a 10 C)",
            "Usar semilla libre de esclerocios"
        ],
        "receta_tratamiento": {
            "preventivo": {
                "nombre": "Tratamiento de semilla",
                "ingredientes": [
                    "Pencycuron 250 SC: 150-200 ml/100 kg semilla",
                    "Agua: 2-3 L/100 kg semilla",
                    "Alternativa: Fludioxonil 100 ml/100 kg"
                ],
                "preparacion": "Diluir fungicida en agua. Colocar en tambor o mezcladora.",
                "aplicacion": "Tratar semilla por aspersion o inmersion. Secar antes de sembrar.",
                "precauciones": "Usar guantes. No consumir semilla tratada."
            },
            "al_surco": {
                "nombre": "Aplicacion al surco de siembra",
                "ingredientes": [
                    "Flutolanil 50% WP: 1.5-2 kg/ha",
                    "O Trichoderma: 3 kg/ha",
                    "Agua: 100-200 L/ha para drench"
                ],
                "preparacion": "Disolver producto en agua. Calibrar equipo.",
                "aplicacion": "Aplicar en banda sobre el surco antes de tapar semilla.",
                "precauciones": "Asegurar buen contacto con semilla y suelo."
            }
        },
        "prevencion": [
            "Usar semilla certificada sin costra negra",
            "Siembra superficial en suelo calido",
            "Rotacion con cereales por 2-3 anos",
            "Evitar exceso de humedad en emergencia",
            "Promover emergencia rapida",
            "Descartar tuberculos muy infectados"
        ],
        "confianza_base": 0.75,
        "severidad": "Media-Alta",
        "imagen_referencia": "rizoctonia.jpg"
    },
    
    "pulgon_afido": {
        "nombre": "Afidos/Pulgones",
        "nombre_cientifico": "Myzus persicae, Macrosiphum euphorbiae",
        "tipo": "Plaga insectil",
        "sintomas": ["hoja_enrollada", "hoja_amarilla", "pegajoso", "melaza", "insectos_visibles", "fumagina"],
        "descripcion": "Insectos chupadores que extraen savia y transmiten virus (PVY, PLRV). Producen melaza que favorece el desarrollo de fumagina. El dano directo es menor que el indirecto por virus.",
        "causa": "Colonias de afidos se establecen en el enves de hojas y brotes tiernos. Se reproducen rapidamente en climas templados.",
        "condiciones": "Temperaturas moderadas (15-25 C), ausencia de enemigos naturales, uso excesivo de insecticidas que eliminan depredadores.",
        "sintomas_detallados": [
            "Colonias de insectos verdes o rosados en enves de hojas",
            "Hojas enrolladas hacia abajo",
            "Brillo pegajoso (melaza) en hojas",
            "Desarrollo de fumagina negra sobre melaza",
            "Amarillamiento y deformacion de brotes",
            "Presencia de hormigas (atraidas por melaza)"
        ],
        "tratamiento": [
            "Aplicar jabon potasico al 2%: 20 ml/L agua",
            "Usar extracto de neem: 3-5 ml/L agua",
            "Aplicar Imidacloprid 350 SC: 300 ml/ha (si hay virus)",
            "Liberar Chrysoperla carnea (crisopas)",
            "Aplicar Pirimicarb 50 WG: 300 g/ha (especifico afidos)",
            "Aceites minerales: 1%"
        ],
        "receta_tratamiento": {
            "biologico": {
                "nombre": "Control con productos naturales",
                "ingredientes": [
                    "Jabon potasico: 20 ml/L agua",
                    "Extracto de neem: 5 ml/L agua",
                    "Agua: segun superficie a tratar"
                ],
                "preparacion": "Mezclar jabon primero, luego neem. Usar agua tibia.",
                "aplicacion": "Aplicar al enves de hojas cubriendo bien colonias. Repetir cada 5-7 dias.",
                "precauciones": "Aplicar en horas frescas. Puede causar fitotoxicidad en exceso."
            },
            "quimico": {
                "nombre": "Control quimico selectivo",
                "ingredientes": [
                    "Pirimicarb 50 WG: 300 g/ha",
                    "O Flonicamid 50 WG: 140 g/ha",
                    "Agua: 200-300 L/ha"
                ],
                "preparacion": "Disolver en agua. Estos productos respetan enemigos naturales.",
                "aplicacion": "Aplicar cuando haya colonias visibles y antes de floracion.",
                "precauciones": "Rotar con otros modos de accion. Respetar periodo de carencia."
            }
        },
        "prevencion": [
            "Conservar enemigos naturales (no aplicar insecticidas de amplio espectro)",
            "Monitorear con trampas amarillas",
            "Eliminar plantas voluntarias y malezas",
            "Barreras de cultivos repelentes",
            "Uso de semilla certificada libre de virus",
            "Certificacion de campos semilleros"
        ],
        "confianza_base": 0.70,
        "severidad": "Media",
        "imagen_referencia": "pulgones.jpg"
    },
    
    "nematodo_quiste": {
        "nombre": "Nematodo del Quiste de Papa",
        "nombre_cientifico": "Globodera rostochiensis, G. pallida",
        "tipo": "Plaga (Nematodo)",
        "sintomas": ["crecimiento_lento", "raices_danadas", "planta_debil", "amarillamiento", "manchones_campo"],
        "descripcion": "Nematodos microscopicos que forman quistes en raices. Plaga cuarentenaria de gran impacto economico. Los quistes pueden sobrevivir mas de 20 anos en el suelo sin hospedero.",
        "causa": "Juveniles infectivos penetran raices y se desarrollan formando quistes (hembras llenas de huevos). Se diseminan por suelo, agua y semilla contaminada.",
        "condiciones": "Monocultivo de papa, suelos infestados, intercambio de semilla sin certificacion, traslado de suelo contaminado.",
        "sintomas_detallados": [
            "Manchones de plantas debiles y amarillas en el campo",
            "Sistema radicular reducido y poco desarrollado",
            "Quistes esfericos blancos, amarillos o marrones en raices (lupa)",
            "Plantas que no responden a fertilizacion",
            "Marchitez prematura en dias calidos",
            "Rendimiento muy reducido en manchones"
        ],
        "tratamiento": [
            "No hay nematicidas altamente efectivos",
            "Sembrar variedades resistentes certificadas",
            "Rotacion minima de 5-7 anos",
            "Cultivos trampa (papa resistente que no permite reproduccion)",
            "Biofumigacion con brassicas",
            "Solarizacion prolongada del suelo"
        ],
        "receta_tratamiento": {
            "manejo_integrado": {
                "nombre": "Reduccion poblacional a largo plazo",
                "ingredientes": [
                    "Variedad resistente certificada (Ro1, Pa2/3)",
                    "Mostaza o rabano como cultivo trampa",
                    "Compost: 10 t/ha"
                ],
                "preparacion": "Planificar rotacion de 5+ anos. Incluir cultivo trampa.",
                "aplicacion": "Sembrar cultivo trampa y destruir antes de floracion. Sembrar variedad resistente.",
                "precauciones": "Una sola siembra de papa susceptible puede repoblar el suelo."
            },
            "biofumigacion": {
                "nombre": "Biofumigacion con brassicas",
                "ingredientes": [
                    "Mostaza de hoja (Brassica juncea): 20-25 kg semilla/ha",
                    "O Rabano aceitero: 25-30 kg/ha",
                    "Riego para incorporacion"
                ],
                "preparacion": "Sembrar brassica. Dejar crecer hasta inicio floracion (8-10 semanas).",
                "aplicacion": "Triturar e incorporar inmediatamente al suelo. Regar y sellar con plastico si es posible.",
                "precauciones": "Realizar 2-3 meses antes de siembra de papa."
            }
        },
        "prevencion": [
            "Usar semilla certificada de zonas libres",
            "Rotacion obligatoria de 5-7 anos",
            "No mover suelo de parcelas infestadas",
            "Lavar maquinaria entre parcelas",
            "Analisis de suelo antes de sembrar papa",
            "Reportar sospechas a autoridades fitosanitarias"
        ],
        "confianza_base": 0.80,
        "severidad": "Muy Alta",
        "imagen_referencia": "nematodo_quiste.jpg"
    },
    
    "pudricion_seca": {
        "nombre": "Pudricion Seca (Fusarium spp.)",
        "nombre_cientifico": "Fusarium solani, F. sambucinum",
        "tipo": "Enfermedad fungica",
        "sintomas": ["pudricion", "tuberculos_danados", "cavidades_tuberculo", "micelio_blanco"],
        "descripcion": "Enfermedad de almacenamiento causada por Fusarium. Produce pudricion seca con cavidades internas y puede afectar plantas en campo causando marchitez.",
        "causa": "Infeccion a traves de heridas durante cosecha y manejo. El hongo es comun en el suelo y se activa en tuberculos danados.",
        "condiciones": "Heridas en tuberculos, alta temperatura de almacenamiento, humedad insuficiente o excesiva en almacen, ventilacion deficiente.",
        "sintomas_detallados": [
            "Piel arrugada y hundida en tuberculos",
            "Pudricion seca y dura al tacto",
            "Cavidades internas con micelio blanco o rosado",
            "Anillos concentricos en la lesion",
            "Momificacion de tuberculos en casos severos",
            "Olor mohoso caracteristico"
        ],
        "tratamiento": [
            "No hay tratamiento para tuberculos infectados",
            "Curar tuberculos post-cosecha (15 C, 85% HR, 2 semanas)",
            "Almacenar a 4-7 C con 90-95% humedad",
            "Tratar semilla con Tiabendazol 500 SC",
            "Mejorar practicas de cosecha para evitar heridas",
            "Ventilacion adecuada en almacen"
        ],
        "receta_tratamiento": {
            "curacion_post_cosecha": {
                "nombre": "Curacion de heridas en tuberculos",
                "ingredientes": [
                    "Ambiente controlado: 15-18 C",
                    "Humedad relativa: 85-90%",
                    "Ventilacion suave",
                    "Oscuridad"
                ],
                "preparacion": "Acondicionar bodega antes de almacenar.",
                "aplicacion": "Mantener tuberculos 10-14 dias para cicatrizacion de heridas antes de bajar temperatura.",
                "precauciones": "No apilar excesivamente. Revisar y descartar tuberculos danados."
            },
            "tratamiento_semilla": {
                "nombre": "Proteccion de semilla",
                "ingredientes": [
                    "Tiabendazol 500 SC: 300 ml/100 kg semilla",
                    "O Fludioxonil 100 FS: 100 ml/100 kg",
                    "Agua: 2-3 L/100 kg"
                ],
                "preparacion": "Diluir fungicida. Mezclar homogeneamente.",
                "aplicacion": "Tratar semilla por aspersion o inmersion. Secar antes de almacenar.",
                "precauciones": "Manipular con guantes. No consumir tuberculos tratados."
            }
        },
        "prevencion": [
            "Cosecha cuidadosa evitando golpes",
            "No cosechar con exceso de humedad",
            "Periodo de curacion post-cosecha",
            "Almacenamiento refrigerado",
            "Desinfeccion de bodegas",
            "Rotacion de cultivos"
        ],
        "confianza_base": 0.72,
        "severidad": "Media-Alta",
        "imagen_referencia": "pudricion_seca.jpg"
    },
    
    "pudricion_blanda": {
        "nombre": "Pudricion Blanda Bacteriana",
        "nombre_cientifico": "Pectobacterium carotovorum, Dickeya spp.",
        "tipo": "Enfermedad bacteriana",
        "sintomas": ["pudricion", "olor_desagradable", "tuberculos_danados", "descomposicion", "exudado_viscoso"],
        "descripcion": "Pudricion acuosa y maloliente de tuberculos causada por bacterias. Es la principal causa de perdidas post-cosecha. Se propaga rapidamente en condiciones de calor y humedad.",
        "causa": "Bacterias que entran por heridas y lenticelas. Producen enzimas que degradan las paredes celulares. Presente en suelo, agua y tuberculos infectados.",
        "condiciones": "Temperaturas altas (mayor a 20 C), heridas en tuberculos, humedad excesiva, asfixia en almacen, cadena de frio rota.",
        "sintomas_detallados": [
            "Pudricion blanda y acuosa de color crema a marron",
            "Olor fetido muy caracteristico",
            "Exudado viscoso y pegajoso",
            "Colapso completo del tuberculo en casos severos",
            "Propagacion rapida a tuberculos vecinos",
            "Puede causar pierna negra en plantas"
        ],
        "tratamiento": [
            "No hay tratamiento para tuberculos infectados",
            "Eliminar inmediatamente tuberculos afectados",
            "Reducir temperatura de almacen a 4 C",
            "Mejorar ventilacion para reducir condensacion",
            "Desinfectar instalaciones con hipoclorito",
            "Evitar el lavado de tuberculos si no se secan bien"
        ],
        "receta_tratamiento": {
            "desinfeccion_almacen": {
                "nombre": "Sanitizacion de instalaciones",
                "ingredientes": [
                    "Hipoclorito de sodio al 2%",
                    "O Amonio cuaternario: segun etiqueta",
                    "Agua limpia para enjuague"
                ],
                "preparacion": "Limpiar primero residuos organicos. Preparar solucion.",
                "aplicacion": "Aplicar en paredes, pisos, contenedores. Dejar secar antes de almacenar tuberculos.",
                "precauciones": "Ventilar bien. No mezclar con otros productos."
            },
            "manejo_emergencia": {
                "nombre": "Control de brote en almacen",
                "ingredientes": [
                    "Ventilacion forzada",
                    "Refrigeracion a 4 C",
                    "Inspeccion diaria"
                ],
                "preparacion": "Identificar focos de infeccion.",
                "aplicacion": "Remover tuberculos afectados y vecinos. Ventilar para secar exudados. Bajar temperatura.",
                "precauciones": "No tocar tuberculos sanos despues de manipular infectados sin desinfectarse."
            }
        },
        "prevencion": [
            "Cosecha en condiciones secas",
            "Evitar heridas durante manejo",
            "Almacenar solo tuberculos sanos y secos",
            "Mantener cadena de frio (4-7 C)",
            "Buena ventilacion en almacen",
            "No lavar tuberculos para almacenar"
        ],
        "confianza_base": 0.75,
        "severidad": "Alta",
        "imagen_referencia": "pudricion_blanda.jpg"
    },
    
    "minador_hoja": {
        "nombre": "Minador de Hojas",
        "nombre_cientifico": "Liriomyza huidobrensis",
        "tipo": "Plaga insectil",
        "sintomas": ["galerias_hojas", "agujeros_hojas", "lineas_blancas", "minas_hojas"],
        "descripcion": "Mosca pequena cuyas larvas minan el interior de las hojas creando galerias serpenteantes. Reduce la capacidad fotosintetica y facilita entrada de patogenos.",
        "causa": "Hembras adultas perforan hojas para alimentarse y ovipositar. Las larvas se desarrollan entre las capas de la hoja.",
        "condiciones": "Temperaturas de 20-30 C, invernaderos, ausencia de enemigos naturales, uso excesivo de insecticidas.",
        "sintomas_detallados": [
            "Galerias o minas serpenteantes de color blanco/gris",
            "Puntos de alimentacion (pequenos agujeros)",
            "Hojas con aspecto plateado",
            "Larvas amarillas dentro de las minas",
            "Pupas marrones en el suelo",
            "Defoliacion en infestaciones severas"
        ],
        "tratamiento": [
            "Aplicar Abamectina 1.8 EC: 300-400 ml/ha",
            "Usar Spinosad 480 SC: 150-200 ml/ha",
            "Liberar parasitoides Diglyphus y Dacnusa",
            "Trampas amarillas para monitoreo y captura",
            "Cyromazina 75 WP: 150-200 g/ha (regulador de crecimiento)",
            "Remover hojas muy afectadas"
        ],
        "receta_tratamiento": {
            "biologico": {
                "nombre": "Control con parasitoides",
                "ingredientes": [
                    "Diglyphus isaea: 0.5-1 individuo/m2",
                    "Dacnusa sibirica: 0.25-0.5 individuo/m2",
                    "Trampas amarillas: 1/40 m2"
                ],
                "preparacion": "Adquirir parasitoides de proveedor confiable.",
                "aplicacion": "Liberar en horas frescas. Repetir segun nivel de infestacion.",
                "precauciones": "No aplicar insecticidas de amplio espectro. Monitorear establecimiento."
            },
            "quimico": {
                "nombre": "Control quimico selectivo",
                "ingredientes": [
                    "Abamectina 1.8 EC: 400 ml/ha",
                    "O Cyromazina 75 WP: 175 g/ha",
                    "Agua: 200-400 L/ha"
                ],
                "preparacion": "Diluir producto. Calibrar equipo para buena cobertura.",
                "aplicacion": "Aplicar al observar primeras minas. Dirigir a hojas inferiores donde inicia infestacion.",
                "precauciones": "Rotar con otros modos de accion. Abamectina tiene periodo de carencia de 7 dias."
            }
        },
        "prevencion": [
            "Uso de mallas en invernaderos",
            "Trampas amarillas para deteccion temprana",
            "Conservar enemigos naturales",
            "Eliminar malezas hospederas",
            "Destruir residuos de cultivo",
            "Rotacion de cultivos"
        ],
        "confianza_base": 0.68,
        "severidad": "Media",
        "imagen_referencia": "minador.jpg"
    },
    
    "virus_enrollamiento": {
        "nombre": "Virus del Enrollamiento de la Hoja (PLRV)",
        "nombre_cientifico": "Potato Leafroll Virus (PLRV)",
        "tipo": "Enfermedad viral",
        "sintomas": ["hoja_enrollada", "hoja_amarilla", "enanismo", "rigidez_hojas"],
        "descripcion": "Virus transmitido por afidos que causa enrollamiento de hojas y reduccion severa de rendimiento. Se acumula en tuberculos y se transmite en semilla infectada.",
        "causa": "Transmision persistente por afidos, principalmente Myzus persicae. El virus se multiplica en el afido. Tambien transmision por semilla infectada.",
        "condiciones": "Presencia de afidos vectores, semilla infectada, campos semilleros sin certificacion, ausencia de control de vectores.",
        "sintomas_detallados": [
            "Enrollamiento hacia arriba de hojas (iniciando en las basales)",
            "Hojas rigidas y crujientes al tacto",
            "Coloracion purpura o rojiza en hojas (en algunas variedades)",
            "Enanismo de plantas infectadas",
            "Clorosis intervenal en infeccion primaria",
            "Tuberculos con necrosis reticular interna"
        ],
        "tratamiento": [
            "No hay cura para plantas infectadas",
            "Control estricto de afidos vectores",
            "Eliminar plantas con sintomas tipicos",
            "Usar semilla certificada libre de virus",
            "Aplicar aceites minerales para reducir transmision",
            "Cosecha temprana de campos para semilla"
        ],
        "receta_tratamiento": {
            "prevencion_vectores": {
                "nombre": "Reduccion de transmision por afidos",
                "ingredientes": [
                    "Aceite mineral agricola: 1-2%",
                    "Imidacloprid 350 SC: 300 ml/ha",
                    "Trampas amarillas: 20/ha para monitoreo"
                ],
                "preparacion": "Establecer monitoreo desde emergencia.",
                "aplicacion": "Aplicar aceites cada 5-7 dias en epocas de vuelo. Insecticida al detectar afidos.",
                "precauciones": "Los aceites interfieren con alimentacion pero no matan afidos."
            },
            "manejo_semilla": {
                "nombre": "Seleccion y manejo de semilla",
                "ingredientes": [
                    "Semilla certificada categoria Elite o Basica",
                    "Pruebas ELISA o PCR para deteccion",
                    "Aislamiento de campos semilleros"
                ],
                "preparacion": "Planificar adquisicion de semilla de fuentes confiables.",
                "aplicacion": "Usar semilla de categorias altas. Eliminar plantas sospechosas en campo semillero.",
                "precauciones": "Renovar semilla cada 3-4 generaciones."
            }
        },
        "prevencion": [
            "Semilla certificada libre de virus",
            "Control de afidos desde emergencia",
            "Eliminar plantas infectadas (roguing)",
            "Barreras de cultivos no hospederos",
            "Cosecha de semilla antes que cultivo comercial",
            "Evitar siembras cercanas a campos comerciales viejos"
        ],
        "confianza_base": 0.78,
        "severidad": "Alta",
        "imagen_referencia": "plrv.jpg"
    },
    
    "sin_diagnostico": {
        "nombre": "Sin diagnostico claro",
        "nombre_cientifico": "No determinado",
        "tipo": "Indeterminado",
        "sintomas": [],
        "descripcion": "No se pudieron identificar sintomas caracteristicos de enfermedades o plagas conocidas. Puede tratarse de estres abiotico, deficiencias nutricionales, o una combinacion de factores.",
        "causa": "Informacion insuficiente o sintomas atipicos que no coinciden con patrones conocidos.",
        "condiciones": "Diversos factores pueden estar involucrados.",
        "sintomas_detallados": [
            "Sintomas no coinciden con patrones tipicos",
            "Posible combinacion de multiples factores",
            "Puede requerir analisis de laboratorio"
        ],
        "tratamiento": [
            "Proporcionar mas detalles sobre los sintomas observados",
            "Describir ubicacion en la planta (hojas, tallos, raices, tuberculos)",
            "Indicar condiciones ambientales (humedad, temperatura, riego)",
            "Tomar fotografias claras de las partes afectadas",
            "Considerar analisis de suelo y foliar",
            "Consultar con un especialista agricola local"
        ],
        "receta_tratamiento": {
            "general": {
                "nombre": "Manejo preventivo general",
                "ingredientes": [
                    "Fertilizante completo NPK balanceado",
                    "Bioestimulante con aminoacidos",
                    "Fungicida preventivo de amplio espectro"
                ],
                "preparacion": "Evaluar estado nutricional y sanitario general.",
                "aplicacion": "Fortalecer planta con nutricion equilibrada mientras se confirma diagnostico.",
                "precauciones": "No sobre-aplicar productos sin diagnostico certero."
            }
        },
        "prevencion": [
            "Mantener registros detallados del cultivo",
            "Monitoreo frecuente de plantas",
            "Analisis periodicos de suelo",
            "Buenas practicas agricolas generales"
        ],
        "confianza_base": 0.0,
        "severidad": "Desconocida",
        "imagen_referencia": "diagnostico_pendiente.jpg"
    }
}

# Mapeo de sintomas a descripciones legibles
SINTOMAS_LEGIBLES = {
    "raices_danadas": "Raices danadas o mordidas",
    "planta_debil": "Planta debil o decaida",
    "manchas_hojas": "Manchas en las hojas",
    "humedad_alta": "Condiciones de humedad alta",
    "crecimiento_lento": "Crecimiento lento o retardado",
    "tuberculos_danados": "Tuberculos con danos visibles",
    "pudricion": "Pudricion en alguna parte de la planta",
    "galerias_hojas": "Galerias o minas en hojas",
    "agujeros_hojas": "Agujeros en las hojas",
    "hoja_amarilla": "Hojas amarillas o cloroticas",
    "hoja_enrollada": "Hojas enrolladas",
    "hoja_palida": "Hojas palidas o descoloridas",
    "insectos_visibles": "Insectos visibles en la planta",
    "manchas_negras": "Manchas negras o muy oscuras",
    "lineas_blancas": "Lineas o marcas blancas",
    "protuberancias": "Protuberancias o bultos anormales",
    "olor_desagradable": "Olor desagradable o fetido",
    "melaza": "Sustancia pegajosa (melaza)",
    "marchita": "Planta marchita",
    "amarillamiento": "Amarillamiento general",
    "hojas_moradas": "Coloracion morada en hojas",
    "enrollamiento_hojas": "Enrollamiento de hojas hacia arriba",
    "tuberculos_aereos": "Formacion de tuberculos aereos",
    "enanismo": "Plantas pequenas o enanas",
    "proliferacion_brotes": "Exceso de brotes laterales",
    "lesiones_acuosas": "Lesiones acuosas o humedas",
    "micelio_blanco": "Micelio blanco visible",
    "manchas_concentricas": "Manchas con anillos concentricos",
    "anillos_concentricos": "Patron de anillos (ojo de buey)",
    "hojas_secas": "Hojas secas o necroticas",
    "manchones_campo": "Manchones de plantas afectadas en el campo",
    "costras_tuberculos": "Costras en la piel de tuberculos",
    "lesiones_superficiales": "Lesiones superficiales en tuberculos",
    "piel_rugosa": "Piel rugosa en tuberculos",
    "pustulas_tuberculos": "Pustulas en tuberculos",
    "deforme": "Deformacion de tuberculos",
    "costroso": "Apariencia costrosa",
    "costras_negras": "Costras negras adheridas (esclerocios)",
    "estrangulamiento_tallo": "Estrangulamiento de tallos o brotes",
    "brotes_danados": "Brotes danados o que no emergen",
    "minas_hojas": "Minas o tuneles dentro de hojas",
    "tuberculos_minados": "Tuberculos con galerias internas",
    "fumagina": "Capa negra de hollín (fumagina)",
    "marchitez_unilateral": "Marchitez de un solo lado de la planta",
    "necrosis_vascular": "Oscurecimiento de vasos internos",
    "cavidades_tuberculo": "Cavidades dentro del tuberculo",
    "exudado_viscoso": "Exudado viscoso o liquido",
    "descomposicion": "Descomposicion del tejido",
    "galerias_tuberculos": "Galerias en tuberculos",
    "rigidez_hojas": "Hojas rigidas o quebradizas"
}

def obtener_sintoma_legible(sintoma):
    """Convierte codigo de sintoma a descripcion legible"""
    return SINTOMAS_LEGIBLES.get(sintoma, sintoma.replace('_', ' ').title())

def obtener_todas_plagas():
    """Retorna lista de todas las plagas (excepto sin_diagnostico)"""
    return {k: v for k, v in plagas.items() if k != 'sin_diagnostico'}

def obtener_plaga(clave):
    """Obtiene informacion de una plaga especifica"""
    return plagas.get(clave)

def buscar_por_sintomas(sintomas_usuario):
    """Busca plagas que coincidan con los sintomas proporcionados"""
    resultados = []
    for clave, plaga in plagas.items():
        if clave == 'sin_diagnostico':
            continue
        sintomas_plaga = set(plaga.get('sintomas', []))
        sintomas_set = set(sintomas_usuario)
        coincidencias = sintomas_plaga.intersection(sintomas_set)
        if coincidencias:
            score = len(coincidencias) / len(sintomas_plaga) if sintomas_plaga else 0
            resultados.append({
                'clave': clave,
                'plaga': plaga,
                'coincidencias': list(coincidencias),
                'score': score
            })
    return sorted(resultados, key=lambda x: x['score'], reverse=True)
