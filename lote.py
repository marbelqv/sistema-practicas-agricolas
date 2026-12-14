"""Lectura, validacion y prediccion de archivos con varias fincas (CSV o Excel)."""
import io
import unicodedata

import numpy as np
import pandas as pd

import graficos as g
from reglas import recomendar

VARIEDADES = ["Caturra", "Typica", "Castillo", "Colombia", "Tabi"]
NUMERICAS = ["altitud", "edad_cultivo", "densidad", "sombra", "ph_suelo", "materia_organica",
             "fosforo", "potasio", "lluvia_anual", "temp_media", "humedad_relativa",
             "fertilizacion_kg_ha"]
COLUMNAS = ["variedad"] + NUMERICAS  # mismo orden que usa entrenar.py

RANGOS = {
    "altitud": (800, 2400), "edad_cultivo": (1, 30), "densidad": (2000, 12000),
    "sombra": (0, 80), "ph_suelo": (3.5, 8.0), "materia_organica": (0, 20),
    "fosforo": (0, 80), "potasio": (0, 1.0), "lluvia_anual": (800, 4500),
    "temp_media": (12, 30), "humedad_relativa": (40, 100), "fertilizacion_kg_ha": (0, 1600),
}
DESCRIPCION = {
    "nombre_finca": "Nombre o codigo de la finca (opcional)",
    "variedad": "Caturra, Typica, Castillo, Colombia o Tabi",
    "altitud": "Metros sobre el nivel del mar (msnm)",
    "edad_cultivo": "Edad del cultivo en anos",
    "densidad": "Plantas por hectarea",
    "sombra": "Porcentaje de sombra (%)",
    "ph_suelo": "pH del suelo",
    "materia_organica": "Materia organica del suelo (%)",
    "fosforo": "Fosforo disponible (ppm)",
    "potasio": "Potasio (cmol/kg)",
    "lluvia_anual": "Lluvia anual (mm)",
    "temp_media": "Temperatura media (C)",
    "humedad_relativa": "Humedad relativa (%)",
    "fertilizacion_kg_ha": "Fertilizacion aplicada (kg/ha/ano)",
}


def _normalizar(texto):
    t = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return t.strip().lower().replace(" ", "_")


def leer_archivo(nombre, contenido: bytes):
    """Lee CSV (cualquier separador, coma o punto decimal) o Excel."""
    if nombre.lower().endswith((".xlsx", ".xls")):
        df = pd.read_excel(io.BytesIO(contenido))
    else:
        texto = None
        for enc in ("utf-8-sig", "latin-1"):
            try:
                texto = contenido.decode(enc)
                break
            except UnicodeDecodeError:
                continue
        df = pd.read_csv(io.StringIO(texto), sep=None, engine="python")
    df.columns = [_normalizar(c) for c in df.columns]
    return df


def columnas_faltantes(df):
    return [c for c in COLUMNAS if c not in df.columns]


def _limpiar(df):
    df = df.copy()
    df["fila"] = df.index + 2  # numero de fila como se ve en Excel (fila 1 = encabezado)
    if "nombre_finca" not in df.columns:
        df["nombre_finca"] = None
    df["nombre_finca"] = df["nombre_finca"].where(df["nombre_finca"].notna(), None)
    df["nombre_finca"] = [n if n not in (None, "") else f"Finca {f - 1}"
                          for n, f in zip(df["nombre_finca"], df["fila"])]
    for c in NUMERICAS:
        if not pd.api.types.is_numeric_dtype(df[c]):
            df[c] = df[c].astype(str).str.strip().str.replace(",", ".", regex=False)
        df[c] = pd.to_numeric(df[c], errors="coerce")
    mapa = {v.lower(): v for v in VARIEDADES}
    df["variedad"] = df["variedad"].astype(str).str.strip().str.lower().map(mapa)
    return df


def validar(df):
    """Devuelve (validos, descartados, n_advertencias)."""
    df = _limpiar(df)
    motivo = pd.Series("", index=df.index)
    for c in COLUMNAS:
        motivo[df[c].isna()] += f"{c} vacio o invalido; "
    descartados = df.loc[motivo != "", ["fila", "nombre_finca"]].copy()
    descartados["motivo"] = motivo[motivo != ""].str.rstrip("; ")
    validos = df[motivo == ""].copy()
    adv = pd.Series("", index=validos.index)
    for c, (lo, hi) in RANGOS.items():
        adv[(validos[c] < lo) | (validos[c] > hi)] += f"{c} fuera del rango {lo}-{hi}; "
    validos["advertencia"] = adv.str.rstrip("; ")
    return validos, descartados


def _prioridad(roya, broca, n_altas):
    if n_altas >= 3 or (roya == "alto" and broca == "alto"):
        return "ALTA"
    if n_altas >= 1 or roya == "alto" or broca == "alto":
        return "MEDIA"
    return "BAJA"


def predecir_lote(validos, modelos, features):
    X = validos[features]
    out = validos.copy()
    out["riesgo_roya"] = modelos["riesgo_roya"].predict(X)
    out["riesgo_broca"] = modelos["riesgo_broca"].predict(X)
    for clave, col in [("riesgo_roya", "prob_roya_alto"), ("riesgo_broca", "prob_broca_alto")]:
        idx = list(modelos[clave].classes_).index("alto")
        out[col] = (modelos[clave].predict_proba(X)[:, idx] * 100).round(0)
    out["productividad_estimada"] = np.maximum(modelos["productividad"].predict(X), g.PROD_MIN).round(0)

    altas, textos, prioridades = [], [], []
    registros = out[features].to_dict("records")
    for f, r, b, p in zip(registros, out["riesgo_roya"], out["riesgo_broca"], out["productividad_estimada"]):
        recs = recomendar(f, r, b, p)
        n = sum(1 for pr, _ in recs if pr == "alta")
        altas.append(n)
        prioridades.append(_prioridad(r, b, n))
        textos.append(" | ".join(f"[{pr.upper()}] {t}" for pr, t in recs))
    out["alertas_altas"] = altas
    out["prioridad"] = prioridades
    out["recomendaciones"] = textos
    return out


COLUMNAS_RESULTADO = ["nombre_finca", "prioridad", "riesgo_roya", "prob_roya_alto", "riesgo_broca",
                      "prob_broca_alto", "productividad_estimada", "alertas_altas", "recomendaciones"]


def tabla_resultado(res, features):
    """Resultados + datos de entrada, para mostrar o descargar."""
    return res[COLUMNAS_RESULTADO + [c for c in features]].reset_index(drop=True)


def plantilla():
    return pd.DataFrame({
        "nombre_finca": ["La Esperanza", "El Mirador", "Buenos Aires", "San Jose", "Villa Rosa"],
        "variedad": ["Caturra", "Castillo", "Colombia", "Typica", "Tabi"],
        "altitud": [1300, 1700, 1550, 1200, 1850],
        "edad_cultivo": [10, 4, 6, 12, 3],
        "densidad": [5500, 7000, 6000, 4000, 8000],
        "sombra": [50, 20, 25, 45, 15],
        "ph_suelo": [4.5, 5.2, 5.0, 4.6, 5.3],
        "materia_organica": [5.0, 9.0, 8.0, 5.5, 10.0],
        "fosforo": [8, 25, 18, 9, 30],
        "potasio": [0.15, 0.35, 0.28, 0.18, 0.40],
        "lluvia_anual": [2600, 2000, 2300, 2700, 1900],
        "temp_media": [21.0, 18.0, 19.5, 22.0, 17.0],
        "humedad_relativa": [88, 74, 78, 86, 72],
        "fertilizacion_kg_ha": [200, 600, 480, 250, 700],
    })


def descripcion_columnas():
    filas = []
    for c, d in DESCRIPCION.items():
        rango = f"{RANGOS[c][0]} a {RANGOS[c][1]}" if c in RANGOS else ("obligatoria" if c == "variedad" else "opcional")
        filas.append({"Columna": c, "Descripcion": d, "Rango valido": rango})
    return pd.DataFrame(filas)


def plantilla_csv():
    return plantilla().to_csv(index=False)


def plantilla_excel():
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        plantilla().to_excel(w, sheet_name="Fincas", index=False)
        descripcion_columnas().to_excel(w, sheet_name="Instrucciones", index=False)
    return buf.getvalue()


def resultado_excel(tabla):
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        tabla.to_excel(w, sheet_name="Resultados", index=False)
    return buf.getvalue()
