"""Funciones que construyen los graficos de la app (matplotlib)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

VERDE, NARANJA, ROJO, CAFE, GRIS = "#2e7d32", "#ef6c00", "#c62828", "#6d4c41", "#9e9e9e"
COLOR_RIESGO = {"bajo": VERDE, "medio": NARANJA, "alto": ROJO}
ORDEN = ["bajo", "medio", "alto"]
PROD_MIN = 200  # piso de productividad (igual que en los datos de entrenamiento)

NOMBRES = {
    "altitud": "Altitud", "edad_cultivo": "Edad del cultivo", "densidad": "Densidad",
    "sombra": "Sombra", "ph_suelo": "pH del suelo", "materia_organica": "Materia orgánica",
    "fosforo": "Fósforo", "potasio": "Potasio", "lluvia_anual": "Lluvia anual",
    "temp_media": "Temperatura", "humedad_relativa": "Humedad relativa",
    "fertilizacion_kg_ha": "Fertilización", "variedad": "Variedad",
}


def grafico_probabilidades(modelos, X):
    """Probabilidad de cada nivel de riesgo (roya y broca)."""
    fig, axes = plt.subplots(1, 2, figsize=(9, 3), sharex=True)
    for ax, (clave, titulo) in zip(axes, [("riesgo_roya", "Roya"), ("riesgo_broca", "Broca")]):
        m = modelos[clave]
        probs = dict(zip(m.classes_, m.predict_proba(X)[0]))
        valores = [probs[c] * 100 for c in ORDEN]
        barras = ax.barh(ORDEN, valores, color=[COLOR_RIESGO[c] for c in ORDEN])
        for b, v in zip(barras, valores):
            ax.text(v + 1, b.get_y() + b.get_height() / 2, f"{v:.0f}%", va="center", fontsize=9)
        ax.set_xlim(0, 110)
        ax.set_title(f"Riesgo de {titulo}")
        ax.set_xlabel("Probabilidad (%)")
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    return fig


def puntajes(f):
    """Califica de 0 a 100 que tan cerca esta cada variable del rango deseable."""
    def rango(x, lo, hi, tol):
        d = max(lo - x, x - hi, 0)
        return max(0, 100 - 100 * d / tol)
    return {
        "pH": rango(f["ph_suelo"], 5.0, 5.5, 1.0),
        "Materia\norgánica": min(100, f["materia_organica"] / 8 * 100),
        "Fósforo": min(100, f["fosforo"] / 20 * 100),
        "Potasio": min(100, f["potasio"] / 0.3 * 100),
        "Fertilización": min(100, f["fertilizacion_kg_ha"] / 500 * 100),
        "Sombra": rango(f["sombra"], 10, 35, 25),
        "Densidad": min(100, f["densidad"] / 5000 * 100),
        "Vigor\n(edad)": 100 if f["edad_cultivo"] <= 5 else max(0, 100 - (f["edad_cultivo"] - 5) * 10),
    }


def grafico_radar(f):
    """Radar: finca vs referencia deseable (100)."""
    p = puntajes(f)
    etiquetas, vals = list(p.keys()), list(p.values())
    ang = np.linspace(0, 2 * np.pi, len(vals), endpoint=False).tolist()
    vals_c, ang_c = vals + vals[:1], ang + ang[:1]
    fig, ax = plt.subplots(figsize=(4.8, 4.8), subplot_kw=dict(polar=True))
    ax.plot(ang_c, [100] * len(ang_c), color=GRIS, linestyle="--", linewidth=1, label="Referencia")
    ax.plot(ang_c, vals_c, color=CAFE, linewidth=2, label="Su finca")
    ax.fill(ang_c, vals_c, color=CAFE, alpha=0.25)
    ax.set_xticks(ang)
    ax.set_xticklabels(etiquetas, fontsize=8)
    ax.set_ylim(0, 100)
    ax.set_yticks([25, 50, 75, 100])
    ax.set_yticklabels(["25", "50", "75", "100"], fontsize=7, color=GRIS)
    ax.set_title("Condiciones de la finca (100 = ideal)", fontsize=10, pad=15)
    ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1), fontsize=8)
    fig.tight_layout()
    return fig


def grafico_distribucion(df, prod_estimada):
    """Donde queda la finca frente a las demas del dataset."""
    pct = (df["productividad"] < prod_estimada).mean() * 100
    fig, ax = plt.subplots(figsize=(6, 3.4))
    ax.hist(df["productividad"], bins=30, color="#d7ccc8", edgecolor="white")
    ax.axvline(prod_estimada, color=ROJO, linewidth=2)
    ax.axvline(df["productividad"].mean(), color=GRIS, linestyle="--", linewidth=1.5)
    ymax = ax.get_ylim()[1]
    ax.text(prod_estimada, ymax * 0.95, f" Su finca\n (percentil {pct:.0f})", color=ROJO, fontsize=8, va="top")
    ax.text(df["productividad"].mean(), ymax * 0.55, " Promedio", color="#616161", fontsize=8)
    ax.set_xlabel("Productividad (kg pergamino seco/ha/año)")
    ax.set_ylabel("Número de fincas")
    ax.set_title("Productividad frente a otras fincas")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    return fig, pct


def grafico_importancia(modelo_prod):
    """Variables que mas influyen en la productividad segun el modelo."""
    pre, rf = modelo_prod.named_steps["pre"], modelo_prod.named_steps["modelo"]
    nombres = [n.split("__", 1)[1] for n in pre.get_feature_names_out()]
    nombres = ["variedad" if n.startswith("variedad_") else n for n in nombres]
    imp = pd.Series(rf.feature_importances_, index=nombres).groupby(level=0).sum().sort_values()
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.barh([NOMBRES.get(n, n) for n in imp.index], imp.values * 100, color=CAFE)
    ax.set_xlabel("Importancia (%)")
    ax.set_title("Qué influye más en la productividad")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    return fig


def curva(modelo_prod, finca, columna, valores):
    """Productividad estimada al variar una sola variable (lo demas fijo)."""
    base = pd.DataFrame([finca] * len(valores))
    base[columna] = valores
    return np.maximum(modelo_prod.predict(base), PROD_MIN)


def grafico_curvas(modelo_prod, finca, features):
    """Curvas de sensibilidad: fertilizacion, edad y pH."""
    config = [
        ("fertilizacion_kg_ha", np.arange(0, 1401, 50), "Fertilización (kg/ha/año)"),
        ("edad_cultivo", np.arange(1, 15), "Edad del cultivo (años)"),
        ("ph_suelo", np.round(np.arange(4.0, 6.81, 0.1), 1), "pH del suelo"),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.2), sharey=True)
    for ax, (col, vals, etiqueta) in zip(axes, config):
        y = curva(modelo_prod, {k: finca[k] for k in features}, col, vals)
        ax.plot(vals, y, color=CAFE, linewidth=2)
        ax.scatter([finca[col]], [max(modelo_prod.predict(pd.DataFrame([finca])[features])[0], PROD_MIN)],
                   color=ROJO, zorder=5, label="Su finca")
        ax.set_xlabel(etiqueta)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Productividad estimada (kg/ha)")
    axes[0].legend(fontsize=8)
    fig.suptitle("Cómo cambiaría la productividad si modifica una variable", fontsize=10)
    fig.tight_layout()
    return fig


# ---------------- Graficos para carga masiva ----------------
COLOR_PRIORIDAD = {"BAJA": VERDE, "MEDIA": NARANJA, "ALTA": ROJO}


def grafico_riesgos_lote(res):
    """Cuantas fincas hay en cada nivel de riesgo y de prioridad."""
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.2))
    paneles = [("riesgo_roya", "Riesgo de roya", ORDEN, COLOR_RIESGO),
               ("riesgo_broca", "Riesgo de broca", ORDEN, COLOR_RIESGO),
               ("prioridad", "Prioridad de atención", ["BAJA", "MEDIA", "ALTA"], COLOR_PRIORIDAD)]
    total = max(len(res), 1)
    for ax, (col, titulo, orden, colores) in zip(axes, paneles):
        conteo = res[col].value_counts().reindex(orden, fill_value=0)
        barras = ax.bar(orden, conteo.values, color=[colores[o] for o in orden])
        for b, v in zip(barras, conteo.values):
            ax.text(b.get_x() + b.get_width() / 2, v, f"{v}\n({v / total:.0%})",
                    ha="center", va="bottom", fontsize=8)
        ax.set_ylim(0, conteo.max() * 1.35 + 1)
        ax.set_title(titulo)
        ax.set_ylabel("Fincas")
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    return fig


def grafico_prod_lote(res):
    fig, ax = plt.subplots(figsize=(6, 3.4))
    ax.hist(res["productividad_estimada"], bins=min(20, max(len(res), 3)), color="#d7ccc8", edgecolor="white")
    media = res["productividad_estimada"].mean()
    ax.axvline(media, color=ROJO, linewidth=2)
    ax.text(media, ax.get_ylim()[1] * 0.95, f" Promedio: {media:,.0f}", color=ROJO, fontsize=8, va="top")
    ax.set_xlabel("Productividad estimada (kg/ha/año)")
    ax.set_ylabel("Fincas")
    ax.set_title("Productividad estimada del grupo")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    return fig


def grafico_prod_variedad(res):
    datos = res.groupby("variedad")["productividad_estimada"].agg(["mean", "count"]).sort_values("mean")
    fig, ax = plt.subplots(figsize=(6, 3.4))
    barras = ax.barh(datos.index, datos["mean"], color=CAFE)
    for b, (m, n) in zip(barras, zip(datos["mean"], datos["count"])):
        ax.text(m, b.get_y() + b.get_height() / 2, f" {m:,.0f} (n={n})", va="center", fontsize=8)
    ax.set_xlim(0, datos["mean"].max() * 1.3)
    ax.set_xlabel("Productividad promedio (kg/ha/año)")
    ax.set_title("Productividad por variedad")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    return fig



# ---------------- Gráfico del diagnóstico ----------------
def grafico_factores(factores, titulo, maximo=6):
    """Factores que empujan el riesgo hacia arriba (rojo) o lo reducen (verde)."""
    if not factores:
        return None
    top = sorted(factores, key=lambda x: -abs(x["efecto"]))[:maximo][::-1]
    fig, ax = plt.subplots(figsize=(5.4, 0.55 * len(top) + 1.4))
    vals = [x["efecto"] for x in top]
    ax.barh([x["etiqueta"] for x in top], vals, color=[ROJO if v > 0 else VERDE for v in vals])
    for i, v in enumerate(vals):
        ax.text(v + (0.6 if v >= 0 else -0.6), i, f"{v:+.0f}", va="center",
                ha="left" if v >= 0 else "right", fontsize=8)
    lim = max(abs(v) for v in vals) * 1.35 + 1
    ax.set_xlim(-lim, lim)
    ax.axvline(0, color="#616161", linewidth=1)
    ax.set_xlabel("Efecto en la probabilidad de riesgo alto (puntos %)", fontsize=8)
    ax.set_title(titulo, fontsize=10)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    return fig
