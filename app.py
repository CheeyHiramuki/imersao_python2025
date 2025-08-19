import streamlit as st
import pandas as pd
import plotly.express as px

# --- Configuração da Página ---
st.set_page_config(
    page_title="Dashboard de Salários na Área de Dados",
    page_icon="📊",
    layout="wide"
)

# --- Carregamento dos dados ---
df = pd.read_csv(
    "https://raw.githubusercontent.com/vqrca/dashboard_salarios_dados/refs/heads/main/dados-imersao-final.csv"
)

# --- Métricas ---
st.subheader("Métricas Gerais (Salário Anual em USD)")

if not df.empty:
    salario_medio = df["usd"].mean()
    salario_maximo = df["usd"].max()
    total_registros = df.shape[0]
    cargo_mais_frequente = df["cargo"].mode()[0]
else:
    salario_medio, salario_maximo, total_registros, cargo_mais_frequente = 0, 0, 0, "N/A"

col1, col2, col3, col4 = st.columns(4)
col1.metric("Salário Médio (USD)", f"${salario_medio:,.2f}")
col2.metric("Salário Máximo (USD)", f"${salario_maximo:,.2f}")
col3.metric("Total de Registros", f"{total_registros:}")      
col4.metric("Cargo Mais Frequente", cargo_mais_frequente)

# --- Barra Lateral (Filtros) ---
st.sidebar.header("🔍 Filtros")

anos_disponiveis = sorted(df['ano'].unique())
anos_selecionados = st.sidebar.multiselect("Ano", anos_disponiveis, default=anos_disponiveis)

senioridades_disponiveis = sorted(df['senioridade'].unique())
senioridades_selecionadas = st.sidebar.multiselect("Senioridade", senioridades_disponiveis, default=senioridades_disponiveis)

contratos_disponiveis = sorted(df['contrato'].unique())
contratos_selecionados = st.sidebar.multiselect("Tipo de Contrato", contratos_disponiveis, default=contratos_disponiveis)

tamanhos_disponiveis = sorted(df['tamanho_empresa'].unique())
tamanhos_selecionados = st.sidebar.multiselect("Tamanho da Empresa", tamanhos_disponiveis, default=tamanhos_disponiveis)

# --- Filtragem do DataFrame ---
df_filtrado = df[
    (df['ano'].isin(anos_selecionados)) &
    (df['senioridade'].isin(senioridades_selecionadas)) &
    (df['contrato'].isin(contratos_selecionados)) &
    (df['tamanho_empresa'].isin(tamanhos_selecionados))
]

# --- Gráficos ---

# Top 10 cargos por maior e menor salário
col_graf1, col_graf2 = st.columns(2)

with col_graf1:
    if not df_filtrado.empty:
        top_cargos = df_filtrado.groupby('cargo')['usd'].mean().nlargest(10).sort_values(ascending=True).reset_index()
        grafico_cargos = px.bar(
            top_cargos,
            x='usd',
            y='cargo',
            orientation='h',
            title="Top 10 Cargos por Maior Salário Médio",
            labels={'usd': 'Média Salarial Anual (USD)', 'cargo': ''},
            color_discrete_sequence=["#009fb7"] #Azul
        )
        grafico_cargos.update_layout(title_x=0.1, yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(grafico_cargos, use_container_width=True)
    else:
        st.warning("Nenhum dado para exibir no gráfico de cargos.")

with col_graf2:
    if not df_filtrado.empty:
        bottom_cargos = df_filtrado.groupby('cargo')['usd'].mean().nsmallest(10).sort_values(ascending=True).reset_index()
        grafico_bottom = px.bar(
            bottom_cargos,
            x='usd',
            y='cargo',
            orientation='h',
            title="Top 10 Cargos por Menor Salário Médio",
            labels={'usd': 'Média Salarial Anual (USD)', 'cargo': ''},
            color_discrete_sequence=["#fed766"] #Amarelo
        )
        grafico_bottom.update_layout(title_x=0.1, yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(grafico_bottom, use_container_width=True)
    else:
        st.warning("Nenhum dado para exibir no gráfico de cargos de menor salário.")

# Rosca e Histograma
col_graf3, col_graf4 = st.columns([1, 1])

with col_graf3:
    if not df_filtrado.empty:
        remoto_contagem = df_filtrado['remoto'].value_counts().reset_index()
        remoto_contagem.columns = ['categoria', 'quantidade']
        total = remoto_contagem['quantidade'].sum()
        remoto_contagem['porcentagem'] = remoto_contagem['quantidade'] / total * 100
        formatted_total = f'{total:,}'.replace(',', '.')
        grafico_remoto = px.pie(
            remoto_contagem,
            names='categoria',
            values='quantidade',
            hole=0.5,
            title='Distribuição da Categoria do Tipo de Trabalho',
            color_discrete_sequence=["#317245", "#009fb7", "#fed766"]
        )
        grafico_remoto.update_traces(
            textinfo='percent+label',
            hovertemplate="<b>%{label}</b><br>Quantidade: %{value}<br>Porcentagem: %{percent}"
        )
        grafico_remoto.add_annotation(
            dict(
                text=f"<b>Total:</b><br>{formatted_total}",
                x=0.5, y=0.5, showarrow=False,
                font_size=16
            )
        )
        st.plotly_chart(grafico_remoto, use_container_width=True)
    else:
        st.warning("Nenhum dado para exibir no gráfico dos tipos de trabalho.")

with col_graf4:
    if not df_filtrado.empty:
        grafico_hist = px.histogram(
            df_filtrado,
            x='usd',
            nbins=30,
            title="Distribuição de salários anuais",
            labels={'usd': 'Faixa salarial (USD)', 'count': ''},
            color_discrete_sequence=["#317245"] #Verde
        )
        grafico_hist.update_layout(title_x=0.1)
        total_registros_hist = df_filtrado.shape[0]
        grafico_hist.add_annotation(
            dict(
                text=f"Total registros: {total_registros_hist}",
                x=0.95, y=1.05,
                xref="paper", yref="paper",
                showarrow=False,
                font=dict(size=12, color="black")
            )
        )
        st.plotly_chart(grafico_hist, use_container_width=True)
    else:
        st.warning("Nenhum dado para exibir no gráfico de distribuição.")

# Mapa de salários por país
st.subheader("🌍 Salário Médio de Cientista de Dados por País")
if not df_filtrado.empty:
    df_ds = df_filtrado[df_filtrado['cargo'] == 'Data Scientist']
    media_ds_pais = df_ds.groupby('residencia_iso3')['usd'].mean().reset_index()
    grafico_paises = px.choropleth(
        media_ds_pais,
        locations='residencia_iso3',
        color='usd',
        color_continuous_scale=["#fed766", "#009fb7", "#317245"],
        labels={'usd': 'Salário Médio (USD)', 'residencia_iso3': 'País'}
    )
    grafico_paises.update_layout(
        title_text='Salário Médio de Cientista de Dados por País',
        title_x=0.05,
        width=1000,
        height=550,
        margin=dict(l=20, r=20, t=50, b=20)
    )
    st.plotly_chart(grafico_paises, use_container_width=True)
else:
    st.warning("Nenhum dado para exibir no gráfico de países.")

# Tabela de dados detalhados
st.subheader("Dados Detalhados")
st.dataframe(df_filtrado)
