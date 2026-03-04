import streamlit as st
import pandas as pd

# --------------------------------------------------
# Configuração da página
# --------------------------------------------------
st.set_page_config(
    page_title="Superstore Dashboard", # O título que mostra na tab do browser
    layout="wide" # A opção "centered" coloca a página numa coluna central
)



st.title("📊 Realidade Analítica de SuperStore")
st.markdown("Dashboard de vendas")

# --------------------------------------------------
# Carregamento dos dados
# --------------------------------------------------
# Esta linha é extremamente importante. 
# Ao ler o ficheiro a primeira vez, a app guarda os dados em memória (cache)
# Assim, sempre que houver interações com o dashboard (ex: mudar um filtro), não é necessário ler o ficheiro csv novamente
@st.cache_data 
def load_data():
    file_name = "Superstore.csv"
    df = pd.read_csv(file_name, parse_dates=["Order Date"])
    return df

df = load_data()

# --------------------------------------------------
# Definir um Sidebar com filtros
# --------------------------------------------------
st.sidebar.header("Filtros")

# Filtro de Região
sorted_regions = sorted(df["Region"].unique())
regions = st.sidebar.multiselect(
    "Região",
    options=sorted_regions,
    default=sorted_regions
)

# Filtro de Categoria
sorted_categories = sorted(df["Category"].unique())
categories = st.sidebar.multiselect(
    "Categoria",
    options=sorted_categories,
    default=sorted_categories
)

# Filtro de Shipment
sorted_ship = sorted(df["Ship Mode"].unique())
ships = st.sidebar.multiselect(
    "Tipo de Shipment",
    options = sorted_ship,
    default = sorted_ship
)

# Filtro de Ano
years = sorted(df["Order Date"].dt.year.unique())
min_year = (int(min(years)))
max_year = (int(max(years)))
            
year_range = st.sidebar.slider(
    "Ano",
    min_value=min_year,
    max_value=max_year,
    value=(min_year, max_year)
)

# Aplicar filtros
filtered_df = df[
    (df["Region"].isin(regions)) &
    (df["Category"].isin(categories)) &
    (df["Ship Mode"].isin(ships)) &
    (df["Order Date"].dt.year.between(year_range[0], year_range[1]))
]

# --------------------------------------------------
# Parte superior com KPIs
# --------------------------------------------------
total_sales = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
num_orders = filtered_df["Order ID"].nunique()


# Vamos dividir a área em 3 colunas para mostrar os KPIs lado a lado
col1, col2, col3 = st.columns(3)
col1.metric("💰 Vendas Totais", f"${total_sales:,.0f}")
col2.metric("📈 Lucro Total", f"${total_profit:,.0f}")
col3.metric("🧾 Nº de Encomendas", num_orders)

st.divider()

# ------------------------------------------------------------------
# Gráfico 1 - Vendas ao longo do tempo (cada categoria é uma série)
# ------------------------------------------------------------------
st.subheader("📅 Vendas ao longo do tempo por categoria")

# Agrupar a soma de Sales em cada mês por Category
sales_over_time = (
    filtered_df
    .groupby(
        [pd.Grouper(key="Order Date", freq="ME"), "Category"]
    )["Sales"]
    .sum()
    .reset_index()
)

# Criar uma pivot table
sales_pivot = sales_over_time.pivot(
    index="Order Date",
    columns="Category",
    values="Sales"
)

st.line_chart(sales_pivot)

# --------------------------------------------------
# Gráfico 2 - Vendas por Região
# --------------------------------------------------
st.subheader("🌍 Vendas por Região")

# Agrupar a soma de Sales por Region
sales_by_region = (
    filtered_df
    .groupby("Region")["Sales"]
    .sum()
)

st.bar_chart(sales_by_region)

st.divider()

# --------------------------------------------------
# Gráfico 3 - Vendas por Categoria
# --------------------------------------------------
st.subheader("🧩 Vendas por Categoria")

#Agrupar a soma de Sales por Categoria
sales_by_categoria = (
    filtered_df
    .groupby("Category")["Sales"]
    .sum()
)

st.bar_chart(sales_by_categoria)

st.divider()

# --------------------------------------------------
# Table - Top produtos
# --------------------------------------------------
st.subheader("🏆 Top 10 produtos por vendas")

# Agrupar a soma de Sales por Product Name, ordenar e mostrar os top 10
top_products = (
    filtered_df
    .groupby("Product Name")["Sales"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)

st.dataframe(top_products)

st.divider()

# --------------------------------------------------
#  Realidade 2018
# --------------------------------------------------

df["Year"] = df["Order Date"].dt.year
ano_atual = 2018
ano_anterior = ano_atual -1 

df_atual = df[df["Year"] == ano_atual]
df_anterior = df[df["Year"] == ano_anterior]

#métricas
sales_atual = df_atual["Sales"].sum()
profit_atual = df_atual["Profit"].sum()
order_atual = df_atual["Order ID"].nunique()

sales_anterior = df_anterior["Sales"].sum()
profit_anterior = df_anterior["Profit"].sum()
order_anterior = df_anterior["Order ID"].nunique()

#variação

delta_sales = sales_atual - sales_anterior
delta_profit = profit_atual - profit_anterior
delta_orders = order_atual - order_anterior

#Streamlit

st.subheader(f"Performance de {ano_atual} vs {ano_anterior}")

col1, col2, col3 = st.columns(3)

col1.metric(
    label="💰 Vendas Totais", 
    value=f"${sales_atual:,.0f}", 
    delta=f"${delta_sales:,.0f}"
)

col2.metric(
    label="📈 Lucro Total", 
    value=f"${profit_atual:,.0f}", 
    delta=f"${delta_profit:,.0f}"
)

col3.metric(
    label="🧾 Nº de Encomendas", 
    value=order_atual, 
    delta=delta_orders
)

st.divider()

# --------------------------------------------------
#  # Grafico 4
# --------------------------------------------------

st.subheader(f"Performance por Categoria {ano_atual} vs {ano_anterior}")

df["Month"] = df["Order Date"].dt.month
df_comp = df[df["Year"].isin([2017, 2018])].copy()

categorias = ["Furniture", "Office Supplies", "Technology"]

for cat in categorias:
    st.subheader(f"Categoria: {cat}")

    df_cat = df_comp[df_comp["Category"] == cat]

    chart_data = (
        df_cat.groupby(["Month", "Year"])["Sales"]
        .sum()
        .unstack()
        .fillna(0)
    )

    chart_data.columns = [str(col) for col in chart_data.columns]
    
    st.line_chart(
        chart_data,
        color=["#FF4B4B", "#0068C9"])
    
    st.divider()


# --------------------------------------------------
#  # Grafico 5
# --------------------------------------------------

st.subheader(f"Vendas por Região {ano_atual} vs {ano_anterior}")

df_anos = df[df["Year"].isin([2017, 2018])]

tabela = df_anos.pivot_table(
    index="Region", 
    columns="Year", 
    values="Sales", 
    aggfunc="sum", 
    fill_value=0
)

tabela.columns = [str(ano) for ano in tabela.columns]

if "2017" in tabela.columns and "2018" in tabela.columns:
    tabela = tabela[["2017", "2018"]]


st.bar_chart(tabela, color=["#FF4B4B", "#0068C9"])

# --------------------------------------------------
#  # Grafico 6
# --------------------------------------------------

st.subheader(f"Vendas por Categoria {ano_atual} vs {ano_anterior}")

df_anos = df[df["Year"].isin([2017, 2018])]

tabela = df_anos.pivot_table(
    index="Category", 
    columns="Year", 
    values="Sales", 
    aggfunc="sum", 
    fill_value=0
)

tabela.columns = [str(ano) for ano in tabela.columns]

if "2017" in tabela.columns and "2018" in tabela.columns:
    tabela = tabela[["2017", "2018"]]


st.bar_chart(tabela, color=["#FF4B4B", "#0068C9"])

# --------------------------------------------------
# Rodapé
# --------------------------------------------------
st.caption("Dados: Sample Superstore")
