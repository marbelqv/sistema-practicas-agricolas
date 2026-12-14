"""Entrena modelos de riesgo (roya, broca) y de productividad."""
import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor, RandomForestClassifier
from sklearn.metrics import classification_report, mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

df = pd.read_csv("datos_fincas.csv")
CAT = ["variedad"]
NUM = ["altitud", "edad_cultivo", "densidad", "sombra", "ph_suelo",
       "materia_organica", "fosforo", "potasio", "lluvia_anual",
       "temp_media", "humedad_relativa", "fertilizacion_kg_ha"]
FEATURES = CAT + NUM

def pipeline(modelo):
    pre = ColumnTransformer([("cat", OneHotEncoder(handle_unknown="ignore"), CAT)],
                            remainder="passthrough")
    return Pipeline([("pre", pre), ("modelo", modelo)])

modelos = {}
for objetivo in ["riesgo_roya", "riesgo_broca"]:
    X_tr, X_te, y_tr, y_te = train_test_split(
        df[FEATURES], df[objetivo], test_size=0.2, random_state=42, stratify=df[objetivo])
    m = pipeline(RandomForestClassifier(n_estimators=200, random_state=42,
                                        class_weight="balanced"))
    m.fit(X_tr, y_tr)
    print(f"\n=== {objetivo} ===")
    print(classification_report(y_te, m.predict(X_te)))
    modelos[objetivo] = m

X_tr, X_te, y_tr, y_te = train_test_split(
    df[FEATURES], df["productividad"], test_size=0.2, random_state=42)
reg = pipeline(GradientBoostingRegressor(n_estimators=300, max_depth=3,
                                         learning_rate=0.05, random_state=42))
reg.fit(X_tr, y_tr)
pred = reg.predict(X_te)
print(f"\n=== productividad ===\nMAE: {mean_absolute_error(y_te, pred):.0f} kg/ha | R2: {r2_score(y_te, pred):.2f}")
modelos["productividad"] = reg

joblib.dump({"modelos": modelos, "features": FEATURES}, "modelos.joblib")
print("\nModelos guardados en modelos.joblib")
