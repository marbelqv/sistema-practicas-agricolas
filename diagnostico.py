"""Diagnóstico: explica POR QUÉ el sistema estima un nivel de riesgo.

Método: para cada factor se reemplaza su valor por valores típicos del conjunto de
referencia y se mide cuánto cambia la probabilidad de riesgo ALTO. Si al "neutralizar"
el factor la probabilidad baja, ese factor estaba empujando el riesgo hacia arriba.
Es una explicación de lo que aprendió el modelo, no una prueba agronómica."""
import numpy as np
import pandas as pd

import graficos as g
from reglas import SUSCEPTIBLES

UNIDADES = {"altitud": " m", "edad_cultivo": " años", "densidad": " plantas/ha", "sombra": " %",
            "ph_suelo": "", "materia_organica": " %", "fosforo": " ppm", "potasio": " cmol/kg",
            "lluvia_anual": " mm", "temp_media": " °C", "humedad_relativa": " %",
            "fertilizacion_kg_ha": " kg/ha"}
ETIQUETAS = {**g.NOMBRES, "altitud_temp": "Altitud y temperatura"}

# Altitud y temperatura se evalúan juntas porque la temperatura depende de la altitud.
GRUPOS = [("variedad", ["variedad"]), ("altitud_temp", ["altitud", "temp_media"]),
          ("edad_cultivo", ["edad_cultivo"]), ("densidad", ["densidad"]), ("sombra", ["sombra"]),
          ("ph_suelo", ["ph_suelo"]), ("materia_organica", ["materia_organica"]),
          ("fosforo", ["fosforo"]), ("potasio", ["potasio"]), ("lluvia_anual", ["lluvia_anual"]),
          ("humedad_relativa", ["humedad_relativa"]), ("fertilizacion_kg_ha", ["fertilizacion_kg_ha"])]

# (texto si empuja el riesgo hacia arriba, texto si lo reduce)
EXPLICACIONES = {
    "roya": {
        "humedad_relativa": ("La humedad alta mantiene las hojas mojadas y favorece al hongo.",
                             "La humedad moderada hace menos favorable el ambiente para el hongo."),
        "lluvia_anual": ("Lluvias abundantes mantienen húmedo el follaje y ayudan a que el hongo se disperse.",
                         "Una lluvia menor reduce las condiciones favorables para el hongo."),
        "altitud_temp": ("El clima más cálido de la zona favorece el desarrollo de la roya.",
                         "El clima más fresco de la zona hace menos favorable el desarrollo de la roya."),
        "sombra": ("Mucha sombra aumenta la humedad dentro del cultivo.",
                   "Un nivel de sombra moderado evita el exceso de humedad en el cultivo."),
        "fertilizacion_kg_ha": ("Una fertilización baja debilita las plantas y las hace más vulnerables.",
                                "Una buena nutrición ayuda a las plantas a resistir mejor."),
    },
    "broca": {
        "altitud_temp": ("En zonas más bajas y cálidas la broca se reproduce más rápido.",
                         "En zonas más altas y frescas la broca se desarrolla más lento."),
    },
}


def _valor(cols, f):
    if cols == ["variedad"]:
        return f["variedad"]
    if cols == ["altitud", "temp_media"]:
        return f"{f['altitud']:.0f} m y {f['temp_media']:.1f} °C"
    c = cols[0]
    v = f[c]
    return f"{v:g}{UNIDADES[c]}"


def _referencia(cols, df):
    if cols == ["variedad"]:
        return f"{df['variedad'].mode()[0]} (la más frecuente)"
    if cols == ["altitud", "temp_media"]:
        return f"{df['altitud'].median():.0f} m y {df['temp_media'].median():.1f} °C"
    c = cols[0]
    return f"{df[c].median():g}{UNIDADES[c]}"


def _texto(riesgo, clave, f, sube):
    especifico = EXPLICACIONES.get(riesgo, {}).get(clave)
    if clave == "variedad" and riesgo == "roya":
        return (f"{f['variedad']} es una variedad susceptible a la roya." if f["variedad"] in SUSCEPTIBLES
                else f"{f['variedad']} tiene resistencia a la roya, lo que reduce el riesgo.")
    if especifico:
        return especifico[0] if sube else especifico[1]
    return ("El modelo asocia este valor con mayor riesgo en los datos con los que se entrenó."
            if sube else "El modelo asocia este valor con menor riesgo en los datos con los que se entrenó.")


def _contribuciones(modelo, finca, features, df_ref, n=40, semilla=0):
    """Cambio (en puntos %) de la probabilidad de riesgo alto atribuible a cada factor."""
    rng = np.random.default_rng(semilla)
    idx_alto = list(modelo.classes_).index("alto")
    base = pd.DataFrame([finca])[features]
    p0 = modelo.predict_proba(base)[0, idx_alto] * 100
    muestra = df_ref.iloc[rng.integers(0, len(df_ref), n)]
    bloques = []
    for _, cols in GRUPOS:
        b = pd.concat([base] * n, ignore_index=True)
        for c in cols:
            b[c] = muestra[c].values
        bloques.append(b)
    p = modelo.predict_proba(pd.concat(bloques, ignore_index=True))[:, idx_alto]
    p = p.reshape(len(GRUPOS), n).mean(axis=1) * 100
    return p0, {clave: p0 - pc for (clave, _), pc in zip(GRUPOS, p)}


def _factores(riesgo, contrib, f, df_ref, minimo=3.0, maximo=8):
    cols_de = dict(GRUPOS)
    filas = []
    for clave, efecto in contrib.items():
        if abs(efecto) < minimo:
            continue
        cols = cols_de[clave]
        filas.append({"clave": clave, "etiqueta": ETIQUETAS[clave], "valor": _valor(cols, f),
                      "referencia": _referencia(cols, df_ref), "efecto": float(efecto),
                      "texto": _texto(riesgo, clave, f, efecto > 0)})
    return sorted(filas, key=lambda x: -abs(x["efecto"]))[:maximo]


def _resumen(nombre, nivel, p_alto, factores):
    suben = [x["etiqueta"].lower() for x in factores if x["efecto"] > 0][:3]
    bajan = [x["etiqueta"].lower() for x in factores if x["efecto"] < 0][:3]
    base = f"El sistema estima riesgo **{nivel.upper()}** de {nombre} (probabilidad de riesgo alto: {p_alto:.0f} %). "
    if nivel == "bajo":
        return base + ("Lo que más ayuda a mantenerlo bajo: " + ", ".join(bajan) + "." if bajan
                       else "No hay factores que lo empujen hacia arriba.")
    return base + ("Lo que más lo explica: " + ", ".join(suben) + "." if suben
                   else "Ningún factor individual destaca; es el efecto combinado de varias condiciones.")


def hallazgos(f):
    """Estado de las condiciones de la finca frente a valores deseables."""
    pts = list(g.puntajes(f).values())  # mismo orden que las filas siguientes
    filas = [
        ("pH del suelo", f"{f['ph_suelo']:g}", "5,0 a 5,5"),
        ("Materia orgánica", f"{f['materia_organica']:g} %", "8 % o más"),
        ("Fósforo", f"{f['fosforo']:g} ppm", "20 ppm o más"),
        ("Potasio", f"{f['potasio']:g} cmol/kg", "0,30 cmol/kg o más"),
        ("Fertilización", f"{f['fertilizacion_kg_ha']:g} kg/ha/año", "500 kg/ha/año o más"),
        ("Sombra", f"{f['sombra']:g} %", "10 % a 35 %"),
        ("Densidad", f"{f['densidad']:g} plantas/ha", "5.000 plantas/ha o más"),
        ("Edad del cultivo", f"{f['edad_cultivo']:g} años", "hasta 5 años (después baja el vigor)"),
    ]
    out = []
    for (nombre, valor, ideal), s in zip(filas, pts):
        estado = "🟢 Adecuado" if s >= 80 else ("🟠 Atención" if s >= 50 else "🔴 Crítico")
        out.append({"Condición": nombre, "Valor actual": valor, "Valor deseable": ideal, "Estado": estado})
    return out


def diagnostico_completo(finca, modelos, features, df_ref):
    X = pd.DataFrame([finca])[features]
    out = {}
    for riesgo, nombre in [("roya", "roya"), ("broca", "broca")]:
        m = modelos["riesgo_" + riesgo]
        nivel = m.predict(X)[0]
        p0, contrib = _contribuciones(m, finca, features, df_ref)
        factores = _factores(riesgo, contrib, finca, df_ref)
        out[riesgo] = {"nivel": nivel, "prob_alto": p0, "factores": factores,
                       "resumen": _resumen(nombre, nivel, p0, factores)}
    out["hallazgos"] = hallazgos(finca)
    return out
