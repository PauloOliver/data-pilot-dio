import plotly.express as px
import streamlit as st

from data_prep import load_clean_data
from llm_tools import ask_data_pilot
from metrics import (
    get_clientes_unicos,
    get_receita_media_por_cliente,
    get_receita_por_mes,
    get_receita_total,
    get_taxa_cancelamento,
    get_ticket_medio,
    get_top_cidades,
    get_total_pedidos,
)

st.set_page_config(page_title="Data Pilot", page_icon="📊", layout="wide")

st.markdown(
    """
    <style>
    .stApp {
        background-color: #070B0E;
        color: #E6F7FA;
    }
    [data-testid="stMetric"] {
        background-color: #0D161D;
        border: 1px solid #00B8D4;
        border-radius: 10px;
        padding: 14px 18px;
    }
    [data-testid="stMetricValue"] {
        color: #00E5FF;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def get_data():
    return load_clean_data()


df = get_data()

st.sidebar.title("Data Pilot")
menu = st.sidebar.radio("Menu", ["Painel de Vendas", "Conversa com os Dados"])


def format_brl(value: float) -> str:
    return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


if menu == "Painel de Vendas":
    st.title("Painel de Vendas")

    categorias = ["Todas"] + sorted(df["categoria"].dropna().unique().tolist())
    categoria_selecionada = st.sidebar.selectbox("Filtrar por categoria", categorias)

    receita = get_receita_total(df, categoria_selecionada)
    pedidos = get_total_pedidos(df, categoria_selecionada)
    ticket = get_ticket_medio(df, categoria_selecionada)
    clientes = get_clientes_unicos(df, categoria_selecionada)
    receita_cliente = get_receita_media_por_cliente(df, categoria_selecionada)
    cancelamento = get_taxa_cancelamento(df, categoria_selecionada)

    col1, col2, col3 = st.columns(3)
    col1.metric("Receita Total", format_brl(receita))
    col2.metric("Pedidos Concluídos", f"{pedidos}")
    col3.metric("Ticket Médio", format_brl(ticket))

    col4, col5, col6 = st.columns(3)
    col4.metric("Clientes Únicos", f"{clientes}")
    col5.metric("Receita Média / Cliente", format_brl(receita_cliente))
    col6.metric("Taxa de Cancelamento", f"{cancelamento:.2f}%")

    st.divider()

    monthly = get_receita_por_mes(df, categoria_selecionada)
    fig_mes = px.bar(
        monthly,
        x="ano_mes",
        y="receita",
        title="Receita Mensal (Pedidos Concluídos)",
        labels={"ano_mes": "Mês", "receita": "Receita (R$)"},
        template="plotly_dark",
        color_discrete_sequence=["#00E5FF"],
    )
    fig_mes.update_layout(paper_bgcolor="#070B0E", plot_bgcolor="#0D161D")
    st.plotly_chart(fig_mes, use_container_width=True)

    top_cidades = get_top_cidades(df, categoria_selecionada, limite=5)
    fig_cidades = px.bar(
        top_cidades,
        x="cidade",
        y="receita",
        title="Top 5 Cidades que Mais Vendem",
        labels={"cidade": "Cidade", "receita": "Receita (R$)"},
        template="plotly_dark",
        color_discrete_sequence=["#00B8D4"],
    )
    fig_cidades.update_layout(paper_bgcolor="#070B0E", plot_bgcolor="#0D161D")
    st.plotly_chart(fig_cidades, use_container_width=True)

else:
    st.title("Conversa com os Dados")
    st.caption("Pergunte em português sobre receita, pedidos, ticket médio, clientes, cancelamentos ou cidades.")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("Ex: Qual foi a receita total de Eletrônicos?"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Consultando métricas..."):
                answer = ask_data_pilot(prompt, df)
                st.markdown(answer)

        st.session_state.messages.append({"role": "assistant", "content": answer})
