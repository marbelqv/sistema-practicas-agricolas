"""Genera un dataset SINTETICO de fincas cafeteras para prototipar el sistema.
IMPORTANTE: reemplazar por datos reales (Cenicafe, FNC, SICA, analisis de suelos)
cuando esten disponibles. Documentar esta limitacion en la propuesta."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
N = 2000

VARIEDADES = ["Caturra", "Typica", "Castillo", "Colombia", "Tabi"]
SUSCEPTIBLES = {"Caturra", "Typica"}  # susceptibles a roya

df = pd.DataFrame({
    "altitud": rng.integers(1000, 2200, N),
    "variedad": rng.choice(VARIEDADES, N, p=[0.2, 0.1, 0.4, 0.2, 0.1]),
    "edad_cultivo": rng.integers(1, 15, N),
    "densidad": rng.integers(3000, 10000, N),
    "sombra": rng.integers(0, 60, N),
    "ph_suelo": rng.normal(5.0, 0.6, N).clip(3.8, 7.0).round(2),
    "materia_organica": rng.normal(8, 3, N).clip(1, 18).round(1),
    "fosforo": rng.normal(20, 10, N).clip(2, 60).round(1),
    "potasio": rng.normal(0.3, 0.15, N).clip(0.05, 0.9).round(2),
    "lluvia_anual": rng.normal(2200, 500, N).clip(1000, 3800).round(0),
    "temp_media": None,
    "humedad_relativa": rng.normal(78, 6, N).clip(55, 95).round(0),
    "fertilizacion_kg_ha": rng.normal(600, 250, N).clip(0, 1400).round(0),
})
# La temperatura baja ~0.6 C por cada 100 m de altitud
df["temp_media"] = (28 - 0.0060 * (df["altitud"] - 0)).round(1)
df["temp_media"] = (df["temp_media"] + rng.normal(0, 0.8, N)).round(1)

# --- Riesgo de roya (reglas + ruido) ---
s = (
    (df["variedad"].isin(SUSCEPTIBLES)) * 2.0
    + (df["humedad_relativa"] - 75) / 8
    + (df["lluvia_anual"] - 2200) / 900
    + (df["temp_media"] - 20) / 4
    + (df["sombra"] > 40) * 0.8
    + (df["fertilizacion_kg_ha"] < 300) * 0.8
    + rng.normal(0, 0.7, N)
)
df["riesgo_roya"] = pd.cut(s, [-99, 0.8, 2.2, 99], labels=["bajo", "medio", "alto"])

# --- Riesgo de broca ---
b = (
    (df["altitud"] < 1400) * 1.5
    + (df["temp_media"] - 20) / 3
    + (df["sombra"] > 35) * 0.7
    + (df["edad_cultivo"] > 9) * 0.5
    + rng.normal(0, 0.7, N)
)
df["riesgo_broca"] = pd.cut(b, [-99, 0.5, 1.8, 99], labels=["bajo", "medio", "alto"])

# --- Productividad (kg pergamino seco / ha / ano) ---
prod = (
    1500
    + 0.45 * df["fertilizacion_kg_ha"].clip(upper=900)
    + 0.12 * (df["densidad"] - 5000)
    - 90 * (df["edad_cultivo"] - 5).clip(lower=0) ** 1.2
    - 420 * (df["ph_suelo"] - 5.2).abs()
    + 35 * df["materia_organica"]
    - 350 * (df["riesgo_roya"] == "alto")
    - 250 * (df["riesgo_broca"] == "alto")
    + rng.normal(0, 150, N)
)
df["productividad"] = prod.clip(lower=200).round(0)

df.to_csv("datos_fincas.csv", index=False)
print(f"Dataset generado: {df.shape}")
print(df["riesgo_roya"].value_counts())
