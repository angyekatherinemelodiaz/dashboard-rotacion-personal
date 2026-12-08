"""
Dashboard interactivo - Rotación de personal (IBM HR Analytics)
Tarea 4 - Programación para el análisis de datos (UNAD)
Extensión comunicativa del EDA de la Tarea 3.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st
from scipy import stats

# ----------------------------------------------------------------------
# Configuración general
# ----------------------------------------------------------------------
st.set_page_config(
    page_title="Rotación de personal - IBM HR Analytics",
    page_icon="📊",
    layout="wide",
)
sns.set_theme(style="whitegrid")

# El CSV debe estar en la misma carpeta que app.py y con este nombre EXACTO
# (Streamlit Community Cloud distingue mayúsculas de minúsculas).
DATA_PATH = Path(__file__).parent / "WA_Fn-UseC_-HR-Employee-Attrition.csv"

ORDEN_ESTADO = ["Se quedó", "Se fue"]
COLORES = {"Se quedó": "#4C78A8", "Se fue": "#E45756"}


def fmt(n: float, dec: int = 0) -> str:
    """Formato colombiano: miles con punto y decimales con coma (1.470 / 16,1)."""
    s = f"{n:,.{dec}f}"
    return s.replace(",", "#").replace(".", ",").replace("#", ".")


if not DATA_PATH.exists():
    st.error(
        f"No encuentro el archivo de datos '{DATA_PATH.name}'. Debe estar en la misma carpeta "
        "que app.py y con ese nombre exacto."
    )
    st.stop()


# ----------------------------------------------------------------------
# Carga y preparación de datos (se ejecuta una sola vez gracias al caché)
# ----------------------------------------------------------------------
@st.cache_data
def cargar_datos() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)

    # Etiqueta legible para audiencia no técnica
    df["Estado"] = df["Attrition"].map({"No": "Se quedó", "Yes": "Se fue"})

    # Rangos de edad por cuartiles (igual que en la Tarea 3, con etiquetas legibles)
    _, bordes = pd.qcut(df["Age"], q=4, retbins=True)
    bordes = [int(b) for b in bordes]
    etiquetas = [f"{bordes[0]}-{bordes[1]} años"]
    for i in range(1, 4):
        etiquetas.append(f"{bordes[i] + 1}-{bordes[i + 1]} años")
    df["Rango de edad"] = pd.cut(df["Age"], bins=bordes, labels=etiquetas, include_lowest=True)

    # Grupos de ingreso por cuartiles (para la sección de hallazgos)
    _, b = pd.qcut(df["MonthlyIncome"], q=4, retbins=True)
    b = [int(x) for x in b]
    etiq_ing = [f"{fmt(b[0])}-{fmt(b[1])}"] + [
        f"{fmt(b[i] + 1)}-{fmt(b[i + 1])}" for i in range(1, 4)
    ]
    df["Grupo de ingreso"] = pd.cut(df["MonthlyIncome"], bins=b, labels=etiq_ing, include_lowest=True)
    return df


df = cargar_datos()
ORDEN_EDAD = list(df["Rango de edad"].cat.categories)

# ----------------------------------------------------------------------
# Encabezado
# ----------------------------------------------------------------------
st.title("📊 Rotación de personal: ¿quiénes dejan la empresa? (dataset IBM HR Analytics)")
st.markdown(
    f"Dashboard interactivo basado en **{fmt(len(df))} empleados** del conjunto de datos de ejemplo "
    "*IBM HR Analytics*, publicado en Kaggle. Usa los filtros de la izquierda para explorar los datos."
)

# ----------------------------------------------------------------------
# Sidebar: filtros (2 categóricos con multiselect + 2 numéricos con slider)
# ----------------------------------------------------------------------
with st.sidebar:
    st.header("Filtros")

    estados = st.multiselect("Estado del empleado", ORDEN_ESTADO, default=ORDEN_ESTADO)

    departamentos_all = sorted(df["Department"].unique())
    departamentos = st.multiselect("Departamento", departamentos_all, default=departamentos_all)

    edad_min, edad_max = int(df["Age"].min()), int(df["Age"].max())
    rango_edad = st.slider("Edad (años)", edad_min, edad_max, (edad_min, edad_max))

    ing_min = int(df["MonthlyIncome"].min() // 100 * 100)
    ing_max = int(-(-df["MonthlyIncome"].max() // 100) * 100)
    rango_ingreso = st.slider("Ingreso mensual", ing_min, ing_max, (ing_min, ing_max), step=100)

    st.caption("Las métricas, la tabla y los gráficos se actualizan con estos filtros.")

mascara = (
    df["Estado"].isin(estados)
    & df["Department"].isin(departamentos)
    & df["Age"].between(*rango_edad)
    & df["MonthlyIncome"].between(*rango_ingreso)
)
dff = df[mascara]

if dff.empty:
    st.warning("Con los filtros actuales no hay empleados. Amplía alguno de los filtros.")
    st.stop()

# ----------------------------------------------------------------------
# Sección 1: Exploración de datos
# ----------------------------------------------------------------------
st.header("1. Exploración de datos")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Empleados en la selección", fmt(len(dff)))
c2.metric(
    "Ingreso mensual promedio (media)",
    fmt(dff["MonthlyIncome"].mean()),
    help="Suma de los ingresos dividida entre el número de empleados.",
)
desv = dff["MonthlyIncome"].std()
c3.metric(
    "Dispersión del ingreso (desviación estándar)",
    fmt(desv) if pd.notna(desv) else "N/D",
    help="Qué tan distintos son los ingresos entre sí. Más alto = más desigualdad entre sueldos.",
)
c4.metric(
    "Porcentaje que se fue",
    f"{fmt((dff['Attrition'] == 'Yes').mean() * 100, 1)}%",
    help="Proporción de empleados de la selección que dejó la empresa.",
)

columnas_tabla = [
    "Age", "Estado", "Department", "JobRole", "MonthlyIncome",
    "JobSatisfaction", "OverTime", "YearsAtCompany",
]
st.dataframe(dff[columnas_tabla], hide_index=True)
st.caption(
    f"Mostrando {fmt(len(dff))} de {fmt(len(df))} empleados. "
    "Los ingresos están en las unidades originales del dataset (el archivo no indica la moneda)."
)

# ----------------------------------------------------------------------
# Sección 2: Visualizaciones (gráficos de la Tarea 3, reactivos a los filtros)
# ----------------------------------------------------------------------
st.header("2. Visualizaciones")

tab1, tab2, tab3, tab4 = st.tabs(
    ["¿Cuántos se fueron?", "Ingreso según estado", "Ingreso por edad", "Edad, ingreso y salida"]
)

with tab1:  # Gráfico 1 de la Tarea 3 (barras)
    fig, ax = plt.subplots(figsize=(7, 4))
    sns.countplot(
        data=dff, x="Estado", order=[e for e in ORDEN_ESTADO if e in dff["Estado"].unique()],
        hue="Estado", palette=COLORES, legend=False, ax=ax,
    )
    for barra in ax.patches:
        ax.annotate(
            fmt(int(barra.get_height())),
            (barra.get_x() + barra.get_width() / 2, barra.get_height()),
            ha="center", va="bottom",
        )
    ax.set_title("Número de empleados que se quedaron y que se fueron", fontweight="bold")
    ax.set_xlabel("")
    ax.set_ylabel("Cantidad de empleados")
    st.pyplot(fig)
    plt.close(fig)
    st.caption("Cada barra muestra cuántos empleados de la selección se quedaron y cuántos se fueron.")

with tab2:  # Complementa la prueba estadística: ingreso por estado (boxplot)
    fig, ax = plt.subplots(figsize=(7, 4))
    sns.boxplot(
        data=dff, x="Estado", y="MonthlyIncome",
        order=[e for e in ORDEN_ESTADO if e in dff["Estado"].unique()],
        hue="Estado", palette=COLORES, legend=False, ax=ax,
    )
    ax.set_title("Ingreso mensual de quienes se quedaron y de quienes se fueron", fontweight="bold")
    ax.set_xlabel("")
    ax.set_ylabel("Ingreso mensual")
    st.pyplot(fig)
    plt.close(fig)
    st.caption("La línea central de cada caja es el ingreso típico del grupo.")

with tab3:  # Gráfico 5 de la Tarea 3 (violín)
    fig, ax = plt.subplots(figsize=(8, 4))
    sns.violinplot(
        data=dff, x="Rango de edad", y="MonthlyIncome", order=ORDEN_EDAD,
        hue="Rango de edad", palette="magma", legend=False, ax=ax,
    )
    ax.set_title("Cómo se distribuye el ingreso mensual según la edad", fontweight="bold")
    ax.set_xlabel("Grupo de edad")
    ax.set_ylabel("Ingreso mensual")
    st.pyplot(fig)
    plt.close(fig)
    st.caption("Las zonas más anchas muestran dónde se concentra la mayoría de los sueldos.")

with tab4:  # Gráfico 8 de la Tarea 3 (multidimensional)
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.scatterplot(
        data=dff, x="Age", y="MonthlyIncome", hue="Estado", hue_order=ORDEN_ESTADO,
        palette=COLORES, alpha=0.7, ax=ax,
    )
    ax.set_title("Edad, ingreso mensual y salida de la empresa", fontweight="bold")
    ax.set_xlabel("Edad (años)")
    ax.set_ylabel("Ingreso mensual")
    ax.legend(title="Estado")
    st.pyplot(fig)
    plt.close(fig)
    st.caption(
        "Cada punto es un empleado: en rojo quienes se fueron y en azul quienes se quedaron."
    )

# ----------------------------------------------------------------------
# Sección 3: Validación estadística (t-test de la Tarea 3, Parte 1)
# Se calcula con los empleados de la selección actual (dff). Sin filtros equivale a la Tarea 3.
# ----------------------------------------------------------------------
st.header("3. Validación estadística")

# Resultado de referencia de la Tarea 3 (todos los empleados, sin filtros)
t_all, p_all = stats.ttest_ind(
    df.loc[df["Attrition"] == "Yes", "MonthlyIncome"],
    df.loc[df["Attrition"] == "No", "MonthlyIncome"],
    equal_var=False,
)

ing_fue = dff.loc[dff["Attrition"] == "Yes", "MonthlyIncome"]
ing_quedo = dff.loc[dff["Attrition"] == "No", "MonthlyIncome"]

if len(ing_fue) >= 2 and len(ing_quedo) >= 2:
    t_stat, p_val = stats.ttest_ind(ing_fue, ing_quedo, equal_var=False)
    dif = ing_quedo.mean() - ing_fue.mean()

    v1, v2, v3 = st.columns(3)
    v1.metric("Ingreso promedio de quienes se fueron", fmt(ing_fue.mean()))
    v2.metric("Ingreso promedio de quienes se quedaron", fmt(ing_quedo.mean()))
    v3.metric("Diferencia (se quedaron − se fueron)", fmt(dif))
    st.caption(
        f"Comparación entre {fmt(len(ing_fue))} empleados que se fueron y "
        f"{fmt(len(ing_quedo))} que se quedaron (según los filtros activos)."
    )

    if p_val < 0.05:
        mas, menos = ("quienes se quedaron", "quienes se fueron") if dif > 0 else (
            "quienes se fueron", "quienes se quedaron")
        st.success(
            "**¿Es una diferencia real o casualidad?** Los datos indican que es muy poco probable "
            f"que esta diferencia de ingresos se deba al azar. En esta selección, {mas} ganaban "
            f"en promedio más que {menos}."
        )
    else:
        st.info(
            "**¿Es una diferencia real o casualidad?** Con esta selección no se puede afirmar que "
            "haya una diferencia real de ingresos entre ambos grupos: podría deberse al azar."
        )

    st.caption(
        "Ojo: esto muestra que ambas cosas ocurren juntas, no que el sueldo sea la única razón "
        "por la que alguien decide irse."
    )
    with st.expander("Ver detalle técnico de la prueba"):
        st.write(
            "Prueba t de Student (Welch) sobre la selección actual: "
            f"t = {t_stat:.4f}, p-value = {p_val:.4e}."
        )
        st.write(
            "Resultado de la Tarea 3 (todos los empleados, sin filtros): "
            f"t = {t_all:.4f}, p-value = {p_all:.4e}."
        )
else:
    st.warning(
        "Con los filtros actuales no hay suficientes empleados de ambos grupos (los que se fueron "
        "y los que se quedaron) para hacer la comparación. Incluye ambos en el filtro "
        "'Estado del empleado' y amplía los demás filtros."
    )

# ----------------------------------------------------------------------
# Sección 4: Hallazgos / Acerca del análisis (narrativa para audiencia no técnica)
# Resume TODO el conjunto de datos; no cambia con los filtros.
# BORRADOR: reescribir con palabras propias (política de IA del curso) y alinear con T4-C.
# ----------------------------------------------------------------------
st.header("4. Hallazgos y acerca del análisis")
st.caption("Esta sección resume a todos los empleados; no cambia con los filtros de la izquierda.")


def tasa_salida(columna: str) -> pd.Series:
    """Porcentaje de empleados que se fue en cada grupo."""
    return df.groupby(columna, observed=True)["Attrition"].apply(lambda s: (s == "Yes").mean() * 100)


def grafico_tasa(tasa: pd.Series, titulo: str, xlabel: str):
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.barplot(x=tasa.index.astype(str), y=tasa.values, color="#E45756", ax=ax)
    ax.axhline(tasa_global, color="gray", linestyle="--")
    ax.text(len(tasa) - 0.5, tasa_global + 0.6, f"Promedio general: {fmt(tasa_global, 1)}%",
            ha="right", color="gray")
    for barra in ax.patches:
        ax.annotate(f"{fmt(barra.get_height(), 1)}%",
                    (barra.get_x() + barra.get_width() / 2, barra.get_height()),
                    ha="center", va="bottom")
    ax.set_title(titulo, fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel("De cada 100 empleados, ¿cuántos se fueron?")
    st.pyplot(fig)
    plt.close(fig)


tasa_global = (df["Attrition"] == "Yes").mean() * 100
tasa_ing = tasa_salida("Grupo de ingreso")
tasa_edad = tasa_salida("Rango de edad")
grupo_edad_bajo = tasa_edad.idxmin()
ing_fue_all = df.loc[df["Attrition"] == "Yes", "MonthlyIncome"].mean()
ing_quedo_all = df.loc[df["Attrition"] == "No", "MonthlyIncome"].mean()

st.subheader("¿Qué analicé?")
st.markdown(
    f"Analicé la información de **{fmt(len(df))} empleados** de un conjunto de datos de ejemplo de "
    "recursos humanos: su edad, departamento, cargo, ingreso mensual y si siguieron trabajando "
    "en la empresa o se fueron. El objetivo fue entender qué tienen en común las personas que se van. "
    f"En total, **{fmt(tasa_global, 1)}%** se fue ({fmt((df['Attrition'] == 'Yes').sum())} personas)."
)

st.subheader("¿Qué encontré?")
st.markdown(
    f"- Quienes se fueron ganaban en promedio **{fmt(ing_fue_all)}** al mes; quienes se quedaron, "
    f"**{fmt(ing_quedo_all)}**. Esa diferencia es demasiado grande para ser casualidad.\n"
    f"- En el grupo con los ingresos más bajos ({tasa_ing.index[0]}) se fue el "
    f"**{fmt(tasa_ing.iloc[0], 1)}%**; en los otros tres grupos, entre {fmt(tasa_ing.iloc[1:].min())}% "
    f"y {fmt(tasa_ing.iloc[1:].max())}%.\n"
    f"- Entre los empleados de {tasa_edad.index[0]} se fue el **{fmt(tasa_edad.iloc[0], 1)}%**, frente "
    f"al **{fmt(tasa_edad.min(), 1)}%** del grupo de {grupo_edad_bajo}."
)

g1, g2 = st.columns(2)
with g1:
    grafico_tasa(tasa_ing, "Salidas según el ingreso mensual", "Grupo de ingreso mensual")
    st.caption(
        "Cada barra muestra, de cada 100 empleados de ese grupo de ingreso, cuántos se fueron. "
        "La línea punteada es el promedio general."
    )
with g2:
    grafico_tasa(tasa_edad, "Salidas según la edad", "Grupo de edad")
    st.caption(
        "Cada barra muestra, de cada 100 empleados de ese grupo de edad, cuántos se fueron. "
        "La línea punteada es el promedio general."
    )

st.subheader("¿Qué significa?")
st.markdown(
    "Las salidas se concentran entre quienes ganan menos y entre quienes son más jóvenes. "
    "Esto no quiere decir que el sueldo o la edad sean *la causa* de que alguien se vaya: "
    "los datos solo muestran que estas situaciones ocurren juntas. Es posible, por ejemplo, que "
    "los sueldos más bajos correspondan a cargos de entrada, donde también hay más personas jóvenes, "
    "y que haya otras razones que este conjunto de datos no recoge."
)

st.subheader("¿Qué se recomendaría?")
st.markdown(
    f"1. **Revisar los sueldos más bajos**, empezando por el grupo de {tasa_ing.index[0]}, "
    "que es donde más personas se van.\n"
    f"2. **Acompañar mejor a los empleados jóvenes** ({tasa_edad.index[0]}): planes de crecimiento "
    "claros y seguimiento en sus primeros años.\n"
    "3. **Preguntar antes de decidir.** Entrevistas o encuestas de salida ayudarían a confirmar "
    "las razones reales, porque estos datos no incluyen fechas ni opiniones sobre el clima laboral."
)

st.divider()
st.caption(
    "Angye Katherine Melo Díaz · Programación para el análisis de datos · "
    "Universidad Nacional Abierta y a Distancia (UNAD) · Diciembre de 2026"
)
