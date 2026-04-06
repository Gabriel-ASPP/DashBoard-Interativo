# Dashboard de Desempenho Estudantil

Projeto de análise e visualização interativa de dados educacionais, desenvolvido com Python, Pandas e Streamlit.

Alunos:
Gabriel Augusto Silva Pinho Pereira

Matheus Lima

Instutuição: 
Cesupa

---

## 1. Escolha do dataset

**Dataset:** [Student Performance Factors](https://www.kaggle.com/datasets/lainguyn123/student-performance-factors)  
**Fonte:** Kaggle  
**Dimensões originais:** 6.607 linhas × 20 colunas

### Justificativa

O dataset foi escolhido por reunir três características essenciais para um projeto analítico de qualidade:

- **Riqueza de variáveis:** combina fatores comportamentais (horas de estudo, frequência), socioeconômicos (renda familiar, acesso a recursos) e institucionais (tipo de escola, qualidade do professor), permitindo análises multidimensionais reais.
- **Relevância do tema:** desempenho escolar é um problema com impacto direto em políticas públicas e decisões pedagógicas. O dashboard tem um público-alvo claro: gestores educacionais, coordenadores e pesquisadores que precisam identificar os fatores mais influentes na nota dos alunos.
- **Adequação técnica:** o volume de dados (≈6.600 registros) é grande o suficiente para análises estatísticas robustas, porém pequeno o suficiente para rodar localmente sem infraestrutura especial.

### Objetivo do projeto

Identificar quais fatores têm impacto real na nota final dos alunos e comunicar esses achados de forma visual e interativa, permitindo que o usuário explore os dados por diferentes recortes (tipo de escola, renda familiar, nível de motivação, etc.).

---

## 2. Análise exploratória

A análise exploratória foi conduzida no arquivo `Projeto_Dashboard_Expandido.ipynb` e cobriu:

### Estatísticas descritivas

| Variável | Média | Desvio padrão | Mín | Máx |
|---|---|---|---|---|
| Exam_Score | 67.2 | 3.9 | 55 | 100 |
| Attendance | 80.0 | 14.5 | 40 | 100 |
| Hours_Studied | 19.9 | 5.9 | 1 | 44 |
| Sleep_Hours | 7.0 | 1.4 | 4 | 9 |
| Previous_Scores | 75.0 | 14.6 | 50 | 99 |

> **Nota:** o desvio padrão de Exam_Score (3.9 pontos) indica uma distribuição muito comprimida, o que é característico de datasets sintéticos ou pré-filtrados. Esse comportamento foi documentado e considerado na interpretação dos resultados.

### Tendências identificadas

- **Attendance** é o fator de maior correlação com a nota (r = 0.58)
- **Hours_Studied** é o segundo fator mais relevante (r = 0.45)
- Alunos com frequência ≥ 85% tiram em média **4 pontos a mais** do que alunos com frequência < 85% — o maior gap categórico do dataset
- Sessões de reforço (Tutoring_Sessions) apresentam ganho real até 6 sessões; acima disso, o efeito estagna
- Gênero, tipo de escola e horas de sono não apresentaram efeito estatisticamente relevante nas notas

### Correlações numéricas (Pearson)

```
Attendance           0.58
Hours_Studied        0.45
Previous_Scores      0.17
Tutoring_Sessions    0.15
Physical_Activity    0.03
Sleep_Hours         -0.02
```

---

## 3. Tratamento de dados

### Problemas identificados

| Problema | Quantidade | % do total |
|---|---|---|
| Valores ausentes em colunas críticas | < 5 linhas | < 0.1% |
| Linhas duplicadas | 1 linha | 0.015% |
| Outliers em Hours_Studied (> 50h) | 0 linhas | — |
| Outliers em Exam_Score (fora de 0–100) | 0 linhas | — |

### Tratamentos aplicados

```python
# 1. Remove linhas sem valores nas colunas analíticas principais
df = df.dropna(subset=['Hours_Studied', 'Exam_Score', 'Sleep_Hours', 'Attendance'])

# 2. Preenche variáveis categóricas restantes com 'Desconhecido'
cols_texto = df.select_dtypes(include='object').columns
df[cols_texto] = df[cols_texto].fillna('Desconhecido')

# 3. Remove duplicatas exatas
df = df.drop_duplicates()

# 4. Filtra faixas fisicamente impossíveis
df = df[df['Hours_Studied'].between(0, 50)]   # ninguém estuda mais de 50h/semana
df = df[df['Exam_Score'].between(0, 100)]     # escala de notas definida
df = df[df['Sleep_Hours'].between(0, 24)]     # limite físico diário
```

### Justificativa das decisões

- **Remoção em vez de imputação:** a quantidade de linhas problemáticas foi inferior a 0.1% do total. Imputar valores nessa proporção não alteraria nenhuma estatística relevante e introduziria ruído artificial. A remoção foi a escolha mais honesta.
- **Filtros de outliers:** os limites aplicados (50h de estudo, escala 0–100, 24h de sono) são restrições físicas e não decisões arbitrárias. Nenhum dado válido foi descartado por esses filtros.
- **Dataset final:** 6.606 linhas × 20 colunas (perda de 0.015%).

---

## 4. Planejamento do dashboard

### Público-alvo

Gestores e coordenadores pedagógicos que precisam identificar rapidamente quais fatores afetam o desempenho dos alunos para embasar intervenções. O perfil do usuário assume familiaridade com dados, mas não necessariamente com estatística avançada.

### Princípios de design

- **Filtros globais na sidebar:** o usuário consegue recortar os dados por tipo de escola, renda familiar, motivação e faixa de frequência antes de ver qualquer gráfico — todas as visualizações respondem simultaneamente.
- **Métricas no topo:** os KPIs principais (nota média, frequência, horas estudadas, top performers) ficam sempre visíveis para orientar a leitura dos gráficos abaixo.
- **Progressão da análise:** o dashboard segue uma ordem lógica — distribuição geral → correlações → variável a variável → perfis extremos.
- **Escala ajustada nos gráficos categóricos:** o eixo Y começa em 63 (e não em 0) para destacar as diferenças reais entre grupos, que seriam invisíveis numa escala completa.

### Visualizações planejadas e implementadas

| Visualização | Objetivo |
|---|---|
| Histograma de Exam_Score | Mostrar a distribuição e a concentração das notas |
| Gráfico de barras horizontais (correlação) | Rankear os fatores numéricos por influência |
| Scatterplot interativo | Explorar a relação entre qualquer variável e a nota |
| Grid de barras (categóricas) | Comparar nota média por categoria em 6 variáveis |
| Linha de Tutoring_Sessions | Mostrar o retorno decrescente do reforço |
| Tabela de dados brutos | Permitir inspeção direta dos registros |

---

## 5. Dashboard

### Tecnologias

- **Python 3.9+**
- **Pandas** — carga, limpeza e análise
- **Matplotlib + Seaborn** — visualizações
- **Streamlit** — interface web interativa

### Como executar

```bash
# 1. Instalar dependências
pip install streamlit pandas matplotlib seaborn

# 2. Garantir que o CSV está na mesma pasta que o script
# StudentPerformanceFactors.csv
# dashboard.py

# 3. Rodar
streamlit run dashboard.py
```

### Funcionalidades interativas

- Filtro por tipo de escola (pública / privada)
- Filtro por nível de motivação (Low / Medium / High)
- Filtro por renda familiar (Low / Medium / High)
- Slider de faixa de frequência (0–100%)
- Selectbox para trocar a variável do eixo X no scatterplot
- Todos os gráficos e métricas atualizam em tempo real com os filtros

---

## 6. Estrutura do repositório

```
.
├── StudentPerformanceFactors.csv   # dataset original do Kaggle
├── Projeto_Dashboard_Expandido.ipynb  # análise exploratória completa
├── dashboard.py                    # aplicação Streamlit
└── README.md                       # este arquivo
```

---

## 7. Principais insights

1. **Frequência é o fator dominante.** Com correlação de 0.58, supera horas de estudo, renda familiar e tipo de escola. Alunos presentes consistentemente têm desempenho sistematicamente melhor.

2. **Hábitos presentes valem mais que histórico.** A correlação de notas anteriores com a nota atual é de apenas 0.17 — muito abaixo de frequência e horas de estudo. Um aluno com histórico médio mas bons hábitos tende a superar um "bom aluno" desengajado.

3. **Reforço tem teto.** O ganho de Tutoring_Sessions é real (de 66.5 para 71.7 pontos) até 6 sessões. Acima disso, o efeito estagna — recurso adicional não se converte em nota.

4. **Renda, motivação e tipo de escola explicam pouco.** O gap entre alto e baixo nessas variáveis é inferior a 1 ponto. São fatores relevantes para equidade, mas não para predição de desempenho individual neste dataset.

5. **Sono e gênero são estatisticamente irrelevantes aqui.** A nota média é idêntica entre homens e mulheres (67.23), e diferentes faixas de sono variam menos de 0.3 ponto.

---

## 8. Limitações

- O dataset apresenta distribuição de notas muito comprimida (desvio padrão de 3.9), sugerindo origem sintética ou pré-processada. Interpretações absolutas dos valores devem ser feitas com cautela.
- As correlações identificadas são lineares (Pearson). Relações não-lineares entre variáveis não foram investigadas neste projeto.
- O dataset não possui dimensão temporal — não é possível analisar evolução do desempenho ao longo do tempo.
