"""Prototipo Streamlit. Ejecutar: streamlit run app.py"""
import datetime
import subprocess
import sys
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import diagnostico as dg
import graficos as g
import lote
from reglas import PLAZOS, recomendar_detalle

st.set_page_config(page_title="Asistente para caficultores", page_icon="☕", layout="wide")


BASE = Path(__file__).resolve().parent  # carpeta donde está app.py


def asegurar_modelos():
    """Si faltan los datos o los modelos, los crea (solo ocurre la primera vez)."""
    if (BASE / "modelos.joblib").exists() and (BASE / "datos_fincas.csv").exists():
        return
    with st.spinner("Primera ejecución: generando datos y entrenando los modelos (unos segundos)..."):
        try:
            if not (BASE / "datos_fincas.csv").exists():
                subprocess.run([sys.executable, "generar_datos.py"], cwd=BASE, check=True, capture_output=True)
            subprocess.run([sys.executable, "entrenar.py"], cwd=BASE, check=True, capture_output=True)
        except subprocess.CalledProcessError as e:
            st.error("No se pudieron crear los modelos automáticamente. "
                     "Ejecute en la terminal: python generar_datos.py y luego python entrenar.py")
            st.code((e.stderr or b"").decode(errors="ignore")[-1500:])
            st.stop()


asegurar_modelos()


@st.cache_resource
def cargar():
    return joblib.load(BASE / "modelos.joblib")


@st.cache_data
def cargar_datos():
    return pd.read_csv(BASE / "datos_fincas.csv")


art = cargar()
modelos, FEATURES = art["modelos"], art["features"]
df_ref = cargar_datos()
VARIEDADES = lote.VARIEDADES
ICONOS = {"alta": "🔴", "media": "🟠", "baja": "🟢"}
ICONO_NIVEL = {"alto": "🔴", "medio": "🟠", "bajo": "🟢"}
ICONO_PRIORIDAD = {"ALTA": "🔴", "MEDIA": "🟠", "BAJA": "🟢"}


def mostrar(fig):
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)


def predecir(finca):
    X = pd.DataFrame([finca])[FEATURES]
    return {
        "X": X,
        "roya": modelos["riesgo_roya"].predict(X)[0],
        "broca": modelos["riesgo_broca"].predict(X)[0],
        "prod": max(float(modelos["productividad"].predict(X)[0]), g.PROD_MIN),
    }


@st.cache_data(show_spinner=False)
def diagnosticar(items):
    """items: tupla de pares (campo, valor) para que Streamlit pueda guardar el resultado."""
    return dg.diagnostico_completo(dict(items), modelos, FEATURES, df_ref)


def armar_reporte(finca, r, recs, diag):
    L = ["REPORTE DE DIAGNÓSTICO Y RECOMENDACIONES - FINCA CAFETERA",
         f"Fecha: {datetime.datetime.now():%Y-%m-%d %H:%M}", "", "DATOS DE LA FINCA"]
    L += [f"- {g.NOMBRES.get(k, k)}: {v}" for k, v in finca.items()]
    L += ["", "RESULTADOS",
          f"- Riesgo de roya: {r['roya'].upper()}",
          f"- Riesgo de broca: {r['broca'].upper()}",
          f"- Productividad estimada: {r['prod']:,.0f} kg/ha/año (pergamino seco)",
          "", "DIAGNÓSTICO: POR QUÉ ESTOS RESULTADOS"]
    for clave, nombre in [("roya", "Roya"), ("broca", "Broca")]:
        d = diag[clave]
        L.append(f"{nombre}: {d['resumen'].replace('**', '')}")
        for x in d["factores"][:5]:
            plural = x["clave"] == "altitud_temp"
            signo = ("aumentan" if plural else "aumenta") if x["efecto"] > 0 else ("reducen" if plural else "reduce")
            L.append(f"  - {x['etiqueta']} ({x['valor']}) {signo} el riesgo: {x['texto']}")
    L += ["", "PLAN DE ACCIÓN"]
    for i, rec in enumerate(recs, 1):
        L += [f"{i}. [{rec['prioridad'].upper()}] {rec['titulo']}",
              f"   Qué hacer: {rec['que']}", "   Cómo hacerlo:"]
        L += [f"     - {p}" for p in rec["como"]]
        L += [f"   Cuándo: {rec['cuando']}", f"   Por qué: {rec['por_que']}", ""]
    L.append("Nota: prototipo académico entrenado con datos sintéticos. Validar con un agrónomo.")
    return "\n".join(L)


# ---------------------------------------------------------------------
# Bloques de presentación reutilizados en los dos modos
# ---------------------------------------------------------------------
def render_diagnostico(diag):
    st.subheader("¿Por qué el sistema llegó a este resultado?")
    st.caption("Las barras muestran cuánto empuja cada factor la probabilidad de riesgo alto: "
               "rojo = la aumenta, verde = la reduce. Refleja lo que el modelo aprendió de los datos "
               "de entrenamiento (sintéticos en este prototipo).")
    cols = st.columns(2)
    for col, clave, titulo in [(cols[0], "roya", "Roya"), (cols[1], "broca", "Broca")]:
        d = diag[clave]
        with col:
            st.markdown(f"#### {ICONO_NIVEL[d['nivel']]} {titulo}: {d['nivel'].upper()}")
            st.markdown(d["resumen"])
            fig = g.grafico_factores(d["factores"], f"Factores del riesgo de {titulo.lower()}")
            if fig is not None:
                mostrar(fig)
            for x in d["factores"][:5]:
                flecha = "🔺" if x["efecto"] > 0 else "🔻"
                st.markdown(f"{flecha} **{x['etiqueta']}: {x['valor']}** "
                            f"(referencia del grupo: {x['referencia']}, {x['efecto']:+.0f} pts). {x['texto']}")
    st.subheader("Estado de las condiciones de la finca")
    st.dataframe(pd.DataFrame(diag["hallazgos"]), hide_index=True, use_container_width=True)


def render_plan(recs):
    st.subheader("Qué hacer, cómo hacerlo y cuándo")
    st.caption("Las recomendaciones están ordenadas por prioridad. Son orientativas: confírmelas con un "
               "agrónomo o con el comité de cafeteros de su zona.")
    for i, rec in enumerate(recs):
        titulo = f"{ICONOS[rec['prioridad']]} {rec['titulo']}  ·  {rec['plazo']}"
        with st.expander(titulo, expanded=(rec["prioridad"] == "alta" and i < 3)):
            st.markdown(f"**Qué hacer:** {rec['que']}")
            st.markdown("**Cómo hacerlo:**")
            for paso in rec["como"]:
                st.markdown(f"- {paso}")
            st.markdown(f"**Cuándo:** {rec['cuando']}")
            st.markdown(f"**Por qué:** {rec['por_que']}")
    st.subheader("Calendario de acciones")
    filas = [{"Plazo": r["plazo"], "Prioridad": f"{ICONOS[r['prioridad']]} {r['prioridad'].upper()}",
              "Acción": r["titulo"], "Cuándo": r["cuando"]} for r in recs]
    cal = pd.DataFrame(filas)
    cal["_o"] = cal["Plazo"].map({p: i for i, p in enumerate(PLAZOS)})
    st.dataframe(cal.sort_values("_o", kind="stable").drop(columns="_o"), hide_index=True,
                 use_container_width=True)


# =====================================================================
# MODO 1: UNA FINCA (formulario)
# =====================================================================
def vista_finca():
    if "historial" not in st.session_state:
        st.session_state["historial"] = []

    with st.form("form_finca"):
        c1, c2, c3 = st.columns(3)
        with c1:
            st.subheader("Cultivo")
            variedad = st.selectbox("Variedad", VARIEDADES)
            altitud = st.number_input("Altitud (msnm)", 800, 2400, 1600)
            edad = st.number_input("Edad del cultivo (años)", 1, 30, 5)
            densidad = st.number_input("Densidad (plantas/ha)", 2000, 12000, 5500)
            sombra = st.slider("Sombra (%)", 0, 80, 20)
        with c2:
            st.subheader("Suelo")
            ph = st.number_input("pH", 3.5, 8.0, 5.0, step=0.1)
            mo = st.number_input("Materia orgánica (%)", 0.0, 20.0, 8.0, step=0.5)
            fosforo = st.number_input("Fósforo (ppm)", 0.0, 80.0, 20.0)
            potasio = st.number_input("Potasio (cmol/kg)", 0.0, 1.0, 0.3, step=0.05)
        with c3:
            st.subheader("Clima y manejo")
            lluvia = st.number_input("Lluvia anual (mm)", 800, 4500, 2200)
            temp = st.number_input("Temperatura media (°C)", 12.0, 30.0, 20.0, step=0.5)
            hr = st.number_input("Humedad relativa (%)", 40, 100, 78)
            fert = st.number_input("Fertilización (kg/ha/año)", 0, 1600, 500)
        enviado = st.form_submit_button("Generar recomendaciones", type="primary")

    if enviado:
        finca = {"variedad": variedad, "altitud": altitud, "edad_cultivo": edad, "densidad": densidad,
                 "sombra": sombra, "ph_suelo": ph, "materia_organica": mo, "fosforo": fosforo,
                 "potasio": potasio, "lluvia_anual": lluvia, "temp_media": temp,
                 "humedad_relativa": hr, "fertilizacion_kg_ha": fert}
        st.session_state["finca"] = finca
        r0 = predecir(finca)
        st.session_state["historial"].append({
            "Hora": datetime.datetime.now().strftime("%H:%M:%S"), "Variedad": variedad,
            "Altitud": altitud, "Edad": edad, "Roya": r0["roya"], "Broca": r0["broca"],
            "Productividad (kg/ha)": round(r0["prod"]),
        })

    if "finca" not in st.session_state:
        st.info("Complete el formulario y pulse **Generar recomendaciones** para ver los resultados.")
        return

    finca = st.session_state["finca"]
    r = predecir(finca)
    diag = diagnosticar(tuple(sorted(finca.items())))
    recs = recomendar_detalle(finca, r["roya"], r["broca"], r["prod"])
    tabs = st.tabs(["📋 Resumen", "🩺 Diagnóstico", "🌱 Plan de acción", "📊 Gráficos", "🔮 Simulador", "🕒 Historial"])

    with tabs[0]:
        m1, m2, m3 = st.columns(3)
        m1.metric("Riesgo de roya", r["roya"].upper())
        m2.metric("Riesgo de broca", r["broca"].upper())
        m3.metric("Productividad estimada", f"{r['prod']:,.0f} kg/ha", "pergamino seco", delta_color="off")
        n_alta = sum(1 for x in recs if x["prioridad"] == "alta")
        if n_alta:
            st.warning(f"Se detectaron {n_alta} acción(es) de prioridad alta.")
        else:
            st.success("No hay acciones de prioridad alta.")
        st.subheader("Acciones prioritarias")
        top = [x for x in recs if x["prioridad"] == "alta"][:3] or recs[:3]
        for x in top:
            st.markdown(f"{ICONOS[x['prioridad']]} **{x['titulo']}** — {x['cuando']}")
        st.caption("Vea el detalle en las pestañas **Diagnóstico** (por qué) y **Plan de acción** (cómo y cuándo).")
        st.download_button("⬇️ Descargar reporte completo (.txt)", armar_reporte(finca, r, recs, diag),
                           file_name="reporte_finca.txt", mime="text/plain")

    with tabs[1]:
        render_diagnostico(diag)

    with tabs[2]:
        render_plan(recs)

    with tabs[3]:
        st.subheader("Probabilidad de cada nivel de riesgo")
        mostrar(g.grafico_probabilidades(modelos, r["X"]))
        col_a, col_b = st.columns(2)
        with col_a:
            st.subheader("Estado de la finca")
            mostrar(g.grafico_radar(finca))
        with col_b:
            st.subheader("Comparación con otras fincas")
            fig, pct = g.grafico_distribucion(df_ref, r["prod"])
            mostrar(fig)
            st.caption(f"Su finca supera al {pct:.0f}% de las fincas del conjunto de referencia.")
        st.subheader("Variables más influyentes")
        mostrar(g.grafico_importancia(modelos["productividad"]))

    with tabs[4]:
        st.subheader("¿Y si cambio algo?")
        st.caption("Modifique las variables y vea cómo cambian los riesgos y la productividad estimada.")
        s1, s2, s3, s4 = st.columns(4)
        sim = dict(finca)
        sim["fertilizacion_kg_ha"] = s1.slider("Fertilización (kg/ha)", 0, 1600, int(finca["fertilizacion_kg_ha"]), 50)
        sim["sombra"] = s2.slider("Sombra (%)", 0, 80, int(finca["sombra"]))
        sim["ph_suelo"] = s3.slider("pH", 3.5, 7.5, float(finca["ph_suelo"]), 0.1)
        sim["variedad"] = s4.selectbox("Variedad", VARIEDADES, index=VARIEDADES.index(finca["variedad"]))
        rs = predecir(sim)
        k1, k2, k3 = st.columns(3)
        k1.metric("Roya", rs["roya"].upper(), f"antes: {r['roya'].upper()}", delta_color="off")
        k2.metric("Broca", rs["broca"].upper(), f"antes: {r['broca'].upper()}", delta_color="off")
        k3.metric("Productividad", f"{rs['prod']:,.0f} kg/ha", f"{rs['prod'] - r['prod']:+,.0f} kg/ha")
        st.subheader("Curvas de sensibilidad")
        mostrar(g.grafico_curvas(modelos["productividad"], finca, FEATURES))

    with tabs[5]:
        st.subheader("Consultas de esta sesión")
        hist = pd.DataFrame(st.session_state["historial"])
        st.dataframe(hist, use_container_width=True, hide_index=True)
        if len(hist) > 1:
            st.bar_chart(hist.set_index(hist.index + 1)["Productividad (kg/ha)"])
            st.caption("Productividad estimada en cada consulta (útil para comparar escenarios).")
        st.download_button("⬇️ Descargar historial (.csv)", hist.to_csv(index=False),
                           file_name="historial.csv", mime="text/csv")
        if st.button("Borrar historial"):
            st.session_state["historial"] = []
            st.rerun()


# =====================================================================
# MODO 2: CARGA DE ARCHIVO (varias fincas)
# =====================================================================
def vista_lote():
    st.subheader("Predicción por archivo")
    st.write("Suba un archivo **CSV o Excel** con una fila por finca. "
             "Descargue la plantilla para ver el formato exacto.")

    c1, c2 = st.columns(2)
    c1.download_button("⬇️ Plantilla CSV", lote.plantilla_csv(), "plantilla_fincas.csv", "text/csv")
    c2.download_button("⬇️ Plantilla Excel", lote.plantilla_excel(), "plantilla_fincas.xlsx",
                       "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    with st.expander("Ver columnas requeridas"):
        st.dataframe(lote.descripcion_columnas(), hide_index=True, use_container_width=True)

    archivo = st.file_uploader("Archivo con los datos de las fincas", type=["csv", "xlsx", "xls"])
    if archivo is None:
        st.info("Suba un archivo para generar las predicciones.")
        return

    try:
        datos = lote.leer_archivo(archivo.name, archivo.getvalue())
    except Exception as e:
        st.error(f"No se pudo leer el archivo: {e}")
        return

    faltan = lote.columnas_faltantes(datos)
    if faltan:
        st.error("Faltan estas columnas en el archivo: " + ", ".join(faltan))
        return

    validos, descartados = lote.validar(datos)
    if len(descartados):
        st.warning(f"{len(descartados)} fila(s) no se pudieron evaluar (datos vacíos o inválidos).")
        with st.expander("Ver filas descartadas"):
            st.dataframe(descartados, hide_index=True, use_container_width=True)
    if validos.empty:
        st.error("No hay filas válidas para evaluar.")
        return
    con_adv = validos[validos["advertencia"] != ""]
    if len(con_adv):
        st.info(f"{len(con_adv)} finca(s) tienen valores fuera de los rangos habituales; "
                "se evaluaron, pero revise sus datos.")
        with st.expander("Ver advertencias"):
            st.dataframe(con_adv[["fila", "nombre_finca", "advertencia"]], hide_index=True,
                         use_container_width=True)

    res = lote.predecir_lote(validos, modelos, FEATURES)
    tabla = lote.tabla_resultado(res, FEATURES)

    st.success(f"Se evaluaron {len(res)} finca(s).")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Fincas evaluadas", len(res))
    k2.metric("Roya alta", f"{(res['riesgo_roya'] == 'alto').mean():.0%}")
    k3.metric("Broca alta", f"{(res['riesgo_broca'] == 'alto').mean():.0%}")
    k4.metric("Productividad media", f"{res['productividad_estimada'].mean():,.0f} kg/ha")

    t1, t2, t3 = st.tabs(["📋 Resultados", "📊 Gráficos", "🔎 Detalle por finca"])

    with t1:
        filtro = st.multiselect("Filtrar por prioridad", ["ALTA", "MEDIA", "BAJA"],
                                default=["ALTA", "MEDIA", "BAJA"])
        vista = tabla[tabla["prioridad"].isin(filtro)]
        st.dataframe(vista, hide_index=True, use_container_width=True)
        d1, d2 = st.columns(2)
        d1.download_button("⬇️ Descargar resultados (CSV)", tabla.to_csv(index=False, encoding="utf-8-sig"),
                           "resultados_fincas.csv", "text/csv")
        d2.download_button("⬇️ Descargar resultados (Excel)", lote.resultado_excel(tabla),
                           "resultados_fincas.xlsx",
                           "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

    with t2:
        mostrar(g.grafico_riesgos_lote(res))
        ga, gb = st.columns(2)
        with ga:
            mostrar(g.grafico_prod_lote(res))
        with gb:
            mostrar(g.grafico_prod_variedad(res))

    with t3:
        nombres = res["nombre_finca"].tolist()
        elegida = st.selectbox("Seleccione una finca", nombres)
        fila = res[res["nombre_finca"] == elegida].iloc[0]
        finca = {c: (fila[c] if c == "variedad" else float(fila[c])) for c in FEATURES}
        diag = diagnosticar(tuple(sorted(finca.items())))
        recs = recomendar_detalle(finca, fila["riesgo_roya"], fila["riesgo_broca"], fila["productividad_estimada"])
        a, b, c = st.columns(3)
        a.metric("Riesgo de roya", fila["riesgo_roya"].upper())
        b.metric("Riesgo de broca", fila["riesgo_broca"].upper())
        c.metric("Productividad", f"{fila['productividad_estimada']:,.0f} kg/ha")
        st.markdown(f"**Prioridad de atención:** {ICONO_PRIORIDAD[fila['prioridad']]} {fila['prioridad']}")
        sub1, sub2, sub3 = st.tabs(["🩺 Diagnóstico", "🌱 Plan de acción", "📊 Estado de la finca"])
        with sub1:
            render_diagnostico(diag)
        with sub2:
            render_plan(recs)
        with sub3:
            mostrar(g.grafico_radar(finca))
        st.download_button("⬇️ Descargar reporte de esta finca (.txt)",
                           armar_reporte(finca, {"roya": fila["riesgo_roya"], "broca": fila["riesgo_broca"],
                                                 "prod": fila["productividad_estimada"]}, recs, diag),
                           file_name=f"reporte_{elegida}.txt", mime="text/plain")


# =====================================================================
st.title("☕ Sistema de recomendación de prácticas agrícolas para café")
st.caption("Prototipo académico. Entrenado con datos sintéticos; validar con un agrónomo.")

modo = st.sidebar.radio("Modo de uso", ["👤 Una finca", "📁 Cargar archivo (varias fincas)"])
st.sidebar.caption("Use **Una finca** para ingresar los datos a mano, o **Cargar archivo** "
                   "para evaluar muchas fincas a la vez desde un CSV o Excel.")

if modo.startswith("👤"):
    vista_finca()
else:
    vista_lote()
