"""Reglas agronómicas. Cada recomendación explica QUÉ hacer, CÓMO hacerlo y CUÁNDO.
Los umbrales y pasos son ORIENTATIVOS: validarlos con las guías de Cenicafé y con
un agrónomo o extensionista antes de aplicarlos en campo."""

SUSCEPTIBLES = {"Caturra", "Typica"}  # variedades susceptibles a la roya

PLAZOS = ["Ahora (1 a 2 semanas)", "Este mes", "Próxima temporada de lluvias",
          "Planificar (6 a 12 meses)", "Seguimiento continuo"]
ORDEN_PRIORIDAD = {"alta": 0, "media": 1, "baja": 2}


def _rec(prioridad, titulo, que, como, cuando, plazo, por_que):
    return {"prioridad": prioridad, "titulo": titulo, "que": que, "como": como,
            "cuando": cuando, "plazo": plazo, "por_que": por_que}


def recomendar_detalle(f: dict, riesgo_roya: str, riesgo_broca: str, prod: float = None) -> list[dict]:
    r = []

    # ------------------------- Suelo -------------------------
    if f["ph_suelo"] < 4.8:
        r.append(_rec(
            "alta", "Corregir la acidez del suelo (encalado)",
            f"El pH de {f['ph_suelo']} es muy ácido para el café (lo deseable está entre 5,0 y 5,5). "
            "Hay que aplicar cal agrícola o dolomita para subirlo.",
            ["Tome una muestra de suelo y llévela a un laboratorio: la dosis de cal la define el análisis, no se calcula a ojo.",
             "Aplique la cal al voleo en el área bajo la copa de los árboles, sobre suelo con algo de humedad.",
             "No aplique la cal el mismo día que el fertilizante; pregunte a su técnico cuánto tiempo dejar entre una y otro."],
            "Tome la muestra de suelo este mes y aplique la cal al inicio de la próxima temporada de lluvias, antes de fertilizar.",
            "Este mes",
            "Con un pH muy bajo las raíces absorben peor los nutrientes y parte del fertilizante se desperdicia."))
    elif f["ph_suelo"] > 5.8:
        r.append(_rec(
            "media", "No encalar y revisar la fertilización",
            f"El pH de {f['ph_suelo']} es alto para el café; no conviene subirlo más.",
            ["Evite aplicar cal o dolomita por ahora.",
             "Pida al laboratorio que revise micronutrientes como hierro, zinc y manganeso, que se vuelven menos disponibles con pH alto.",
             "Consulte con su técnico si conviene cambiar las fuentes de fertilizante."],
            "Antes de la próxima fertilización.", "Este mes",
            "Con pH alto algunos nutrientes quedan 'bloqueados' y la planta no puede aprovecharlos."))

    if f["materia_organica"] < 6:
        r.append(_rec(
            "media", "Aumentar la materia orgánica del suelo",
            f"La materia orgánica ({f['materia_organica']} %) está baja; el suelo retiene menos agua y nutrientes.",
            ["Aplique pulpa de café ya compostada (no fresca) u otro abono orgánico alrededor de cada planta.",
             "Mantenga coberturas de plantas nobles entre los surcos en lugar de dejar el suelo desnudo.",
             "Pique los residuos de poda y déjelos sobre el suelo en vez de quemarlos."],
            "Prepare el compost desde ahora (toma varios meses) y aplíquelo al inicio de la temporada de lluvias.",
            "Próxima temporada de lluvias",
            "Un suelo con más materia orgánica aprovecha mejor el fertilizante y resiste mejor la sequía."))

    if f["potasio"] < 0.2:
        r.append(_rec(
            "media", "Reforzar el potasio",
            f"El potasio ({f['potasio']} cmol/kg) está bajo; el café lo necesita para llenar bien el grano.",
            ["Incluya una fuente de potasio (por ejemplo, cloruro de potasio) en el plan de fertilización, en la dosis que indique el análisis de suelo.",
             "Aplíquelo fraccionado, no todo de una vez."],
            "En las aplicaciones de fertilizante del año, al inicio de las lluvias.",
            "Próxima temporada de lluvias",
            "Falta de potasio reduce el tamaño y el peso del grano."))

    if f["fosforo"] < 10:
        r.append(_rec(
            "media", "Reforzar el fósforo",
            f"El fósforo ({f['fosforo']} ppm) está bajo; es clave para el desarrollo de raíces y la floración.",
            ["Incluya una fuente de fósforo (por ejemplo, fosfato diamónico) en el plan de fertilización, según el análisis de suelo.",
             "Aplíquelo cerca de las raíces, bajo la copa de la planta."],
            "Con la primera fertilización de la próxima temporada de lluvias.",
            "Próxima temporada de lluvias",
            "El fósforo se mueve poco en el suelo, por eso conviene aplicarlo donde están las raíces."))

    # ------------------------- Fertilización -------------------------
    if f["fertilizacion_kg_ha"] < 300:
        r.append(_rec(
            "alta", "Mejorar la fertilización",
            f"Se aplican {f['fertilizacion_kg_ha']:.0f} kg/ha al año, una cantidad baja para sostener la producción.",
            ["Haga un análisis de suelo para definir qué nutrientes faltan y cuánto aplicar.",
             "Divida la dosis anual en dos aplicaciones, una en cada temporada de lluvias.",
             "Aplique el fertilizante en corona o media luna bajo la copa, sobre suelo húmedo y sin tocar el tallo.",
             "Anote fechas y cantidades para poder comparar con la cosecha."],
            "Al inicio de cada temporada de lluvias, cuando el suelo ya está húmedo.",
            "Próxima temporada de lluvias",
            "Una planta mal alimentada produce menos y es más vulnerable a plagas y enfermedades."))

    # ------------------------- Roya -------------------------
    if riesgo_roya == "alto":
        r.append(_rec(
            "alta", "Vigilar y controlar la roya",
            "Revisar los cafetales con frecuencia y actuar a tiempo si la roya avanza.",
            ["Cada mes, en época de lluvias, revise una muestra de plantas del lote y anote qué porcentaje de hojas tiene manchas de roya.",
             "Compare con el umbral técnico de Cenicafé para su variedad (en variedades susceptibles suele estar cerca del 5 % de hojas afectadas) y confírmelo con su extensionista.",
             "Si lo supera, aplique el fungicida que le recomiende el técnico, siguiendo la dosis de la etiqueta.",
             "Mantenga una buena nutrición: una planta bien alimentada resiste mejor."],
            "Empiece esta semana y siga vigilando durante toda la época de lluvias, antes de que la enfermedad se extienda.",
            "Ahora (1 a 2 semanas)",
            "Las condiciones de su finca favorecen la enfermedad; detectarla pronto evita pérdidas de hoja y de producción."))
        if f["variedad"] in SUSCEPTIBLES:
            r.append(_rec(
                "alta", "Planificar la renovación con una variedad resistente",
                f"{f['variedad']} es susceptible a la roya; a mediano plazo conviene cambiarla por una variedad resistente.",
                ["Renueve por partes (por ejemplo, un 20 % del cultivo cada año) para no quedarse sin cosecha.",
                 "Elija variedades resistentes como Castillo, Cenicafé 1 o Tabi, según su altitud y la recomendación del comité de cafeteros.",
                 "Renueve por siembra con colinos certificados: la zoca mantiene la misma variedad susceptible."],
                "Planifíquelo este año: siembre al inicio de las lluvias, después de la cosecha principal.",
                "Planificar (6 a 12 meses)",
                "Cambiar de variedad es la forma más duradera de reducir el riesgo de roya."))
    elif riesgo_roya == "medio":
        r.append(_rec(
            "media", "Prevenir la roya",
            "El riesgo es medio: conviene prevenir antes de que suba.",
            ["Mantenga la fertilización al día.",
             "Regule la sombra y las arvenses para que no haya exceso de humedad en el cultivo.",
             "En época lluviosa, revise las hojas cada mes."],
            "Durante las lluvias.", "Seguimiento continuo",
            "La prevención cuesta menos que el control cuando la enfermedad ya avanzó."))

    # ------------------------- Broca -------------------------
    if riesgo_broca == "alto":
        r.append(_rec(
            "alta", "Controlar la broca (estrategia Re-Re)",
            "Evitar que la broca se multiplique en los frutos que quedan en el cultivo.",
            ["Recolección: coseche a tiempo los frutos maduros y sobremaduros; no deje frutos en el suelo ni en el árbol.",
             "Repase: al terminar cada cosecha, recoja los granos que quedaron en las plantas y en el suelo.",
             "Mida la infestación: tome una muestra de frutos y calcule el porcentaje con broca; el umbral de referencia es 2 %.",
             "Si lo supera, consulte con su técnico el control biológico (por ejemplo, el hongo Beauveria bassiana)."],
            "Durante toda la cosecha, con pases frecuentes; el repase apenas termine. Mida la infestación antes y después de la cosecha principal.",
            "Ahora (1 a 2 semanas)",
            "Los frutos que se quedan en el campo mantienen la plaga viva de una cosecha a la siguiente."))
    elif riesgo_broca == "medio":
        r.append(_rec(
            "media", "Cosecha completa y repase para prevenir la broca",
            "El riesgo es medio: una buena recolección mantiene la plaga bajo control.",
            ["Coseche todos los frutos maduros en cada pase.",
             "Haga el repase al terminar la cosecha.",
             "Tome una muestra de frutos de vez en cuando para ver el porcentaje de broca."],
            "En cada cosecha.", "Seguimiento continuo",
            "Un buen repase evita que la plaga crezca en la siguiente cosecha."))

    # ------------------------- Renovación y manejo -------------------------
    if f["edad_cultivo"] >= 7:
        pasos = ["Mire la producción de los últimos años: si viene bajando, es señal de que toca renovar.",
                 "Con el zoqueo (corte cerca de la base) la planta rebrota; deje los 2 o 3 mejores brotes.",
                 "Renueve por lotes, no todo el cultivo a la vez, para mantener la producción.",
                 "Acompañe con fertilización y control de arvenses para que los brotes arranquen fuertes."]
        if f["variedad"] in SUSCEPTIBLES:
            pasos.append("Como su variedad es susceptible a la roya, considere renovar por siembra con una variedad resistente en lugar de zoca.")
        r.append(_rec(
            "alta" if f["edad_cultivo"] >= 9 else "media", "Evaluar la renovación del cultivo",
            f"El cultivo tiene {f['edad_cultivo']} años; con la edad la producción baja de forma natural.",
            pasos,
            "Después de la cosecha principal. Planifique con 6 a 12 meses de anticipación.",
            "Planificar (6 a 12 meses)",
            "Renovar a tiempo recupera la productividad y mejora la sanidad del cultivo."))

    if f["sombra"] > 45:
        r.append(_rec(
            "media", "Regular la sombra",
            f"La sombra ({f['sombra']} %) es alta y puede estar quitando luz al cultivo.",
            ["Pode o ralee las ramas de los árboles de sombra de forma gradual, no todo de una vez.",
             "Apunte a un nivel moderado (aproximadamente entre 20 % y 35 %, ajustado a su altitud y clima).",
             "Revise a los 2 o 3 meses cómo quedó la entrada de luz."],
            "En la época seca o después de la cosecha, de forma gradual.", "Este mes",
            "El exceso de sombra aumenta la humedad dentro del cultivo y favorece enfermedades."))

    if f["densidad"] < 4500:
        r.append(_rec(
            "baja", "Aumentar la densidad en la próxima renovación",
            f"La densidad ({f['densidad']} plantas/ha) es baja; el terreno podría producir más.",
            ["Al renovar o sembrar, use distancias que den unas 5.000 a 10.000 plantas por hectárea, según la variedad (consulte la recomendación de Cenicafé para la suya).",
             "No siembre plantas adicionales en el cultivo actual: hágalo solo al renovar."],
            "En la próxima renovación o siembra.", "Planificar (6 a 12 meses)",
            "Más plantas bien manejadas por hectárea permiten una mayor producción."))

    if not r:
        r.append(_rec(
            "baja", "Mantener las buenas prácticas",
            "No se detectan alertas importantes con los datos ingresados.",
            ["Siga con la fertilización y los controles actuales.",
             "Revise el cultivo cada mes, sobre todo en época de lluvias.",
             "Repita este diagnóstico cuando cambien las condiciones o después de la cosecha."],
            "De forma continua.", "Seguimiento continuo",
            "Mantener el monitoreo permite detectar problemas a tiempo."))

    return sorted(r, key=lambda x: (ORDEN_PRIORIDAD[x["prioridad"]], PLAZOS.index(x["plazo"])))


def recomendar(f: dict, riesgo_roya: str, riesgo_broca: str, prod: float = None) -> list[tuple[str, str]]:
    """Versión corta (prioridad, texto) usada en el modo de carga de archivos."""
    return [(x["prioridad"], f"{x['titulo']}: {x['que']}") for x in recomendar_detalle(f, riesgo_roya, riesgo_broca, prod)]
