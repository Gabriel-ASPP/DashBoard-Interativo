import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st

# config 
st.set_page_config(page_title="Student Performance", layout="wide")
sns.set_theme(style="whitegrid", palette="muted")

# dados 
@st.cache_data
def load():
    df = pd.read_csv("/Users/gabsasp/Desktop/Giroto/StudentPerformanceFactors.csv")
    df = df.dropna(subset=["Hours_Studied", "Exam_Score", "Sleep_Hours", "Attendance"])
    df = df.drop_duplicates()
    df = df[df["Hours_Studied"].between(0, 50)]
    df = df[df["Exam_Score"].between(0, 100)]
    df = df[df["Sleep_Hours"].between(0, 24)]
    return df

df = load()

# sidebar: filtros 
st.sidebar.header("Filtros")

escola = st.sidebar.multiselect(
    "Tipo de escola",
    options=df["School_Type"].unique(),
    default=df["School_Type"].unique(),
)

motivacao = st.sidebar.multiselect(
    "Motivação",
    options=df["Motivation_Level"].unique(),
    default=df["Motivation_Level"].unique(),
)

renda = st.sidebar.multiselect(
    "Renda familiar",
    options=df["Family_Income"].unique(),
    default=df["Family_Income"].unique(),
)

freq_min, freq_max = st.sidebar.slider(
    "Frequência (%)", 0, 100, (0, 100)
)

# aplica filtros
mask = (
    df["School_Type"].isin(escola) &
    df["Motivation_Level"].isin(motivacao) &
    df["Family_Income"].isin(renda) &
    df["Attendance"].between(freq_min, freq_max)
)
dff = df[mask]

# título 
st.title("Dashboard — Desempenho Estudantil")
st.caption(f"{len(dff):,} alunos após filtros  •  {len(df):,} no total")

# métricas 
c1, c2, c3, c4 = st.columns(4)
c1.metric("Nota média",      f"{dff['Exam_Score'].mean():.1f}")
c2.metric("Frequência média", f"{dff['Attendance'].mean():.1f}%")
c3.metric("Horas de estudo", f"{dff['Hours_Studied'].mean():.1f}h")
c4.metric("Top performers (≥80)", len(dff[dff["Exam_Score"] >= 80]))

st.divider()

# linha 1: distribuição + correlações 
col1, col2 = st.columns(2)

with col1:
    st.subheader("Distribuição da nota")
    fig, ax = plt.subplots(figsize=(5, 3))
    ax.hist(dff["Exam_Score"], bins=25, color="steelblue", edgecolor="white")
    ax.axvline(dff["Exam_Score"].mean(), color="tomato", linestyle="--",
               label=f'Média: {dff["Exam_Score"].mean():.1f}')
    ax.set_xlabel("Nota")
    ax.set_ylabel("Frequência")
    ax.legend(fontsize=8)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

with col2:
    st.subheader("Correlação com Exam_Score")
    corr = (
        dff.select_dtypes(include="number")
        .corr()["Exam_Score"]
        .drop("Exam_Score")
        .sort_values()
    )
    fig, ax = plt.subplots(figsize=(5, 3))
    cores = ["tomato" if v < 0 else "steelblue" for v in corr]
    ax.barh(corr.index, corr.values, color=cores)
    ax.axvline(0, color="black", linewidth=0.7)
    ax.set_xlabel("Pearson r")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

st.divider()

# linha 2: scatterplot interativo 
st.subheader("Relação com a nota")

eixo_x = st.selectbox(
    "Variável no eixo X",
    ["Attendance", "Hours_Studied", "Previous_Scores", "Sleep_Hours", "Tutoring_Sessions"],
)

fig, ax = plt.subplots(figsize=(8, 3.5))
ax.scatter(dff[eixo_x], dff["Exam_Score"], alpha=0.15, s=8, color="steelblue")
ax.set_xlabel(eixo_x)
ax.set_ylabel("Exam_Score")
plt.tight_layout()
st.pyplot(fig)
plt.close()

st.divider()

# linha 3: categóricas
st.subheader("Nota média por variável categórica")

cats = [
    "Parental_Involvement", "Access_to_Resources",
    "Motivation_Level", "Family_Income",
    "Peer_Influence", "School_Type",
]

fig, axes = plt.subplots(2, 3, figsize=(11, 6))
for ax, col in zip(axes.flatten(), cats):
    media = dff.groupby(col)["Exam_Score"].mean().sort_values(ascending=False)
    ax.bar(media.index, media.values, color="steelblue", edgecolor="white")
    ax.set_title(col.replace("_", " "), fontsize=9)
    ax.set_ylim(63, 71)
    ax.tick_params(axis="x", labelsize=7, rotation=10)
    for p in ax.patches:
        ax.text(p.get_x() + p.get_width() / 2, p.get_height() + 0.05,
                f"{p.get_height():.1f}", ha="center", fontsize=7)

plt.tight_layout()
st.pyplot(fig)
plt.close()

st.divider()

# linha 4: sessões de reforço 
st.subheader("Sessões de reforço vs nota")

media_t = dff.groupby("Tutoring_Sessions")["Exam_Score"].mean()
fig, ax = plt.subplots(figsize=(6, 3))
ax.plot(media_t.index, media_t.values, marker="o", color="steelblue", linewidth=2)
ax.axvline(6, color="tomato", linestyle="--", alpha=0.7, label="Teto de ganho")
ax.set_xlabel("Tutoring_Sessions")
ax.set_ylabel("Nota média")
ax.legend(fontsize=8)
plt.tight_layout()
st.pyplot(fig)
plt.close()

st.divider()

# tabela final 
with st.expander("Ver dados brutos"):
    st.dataframe(dff, use_container_width=True)
