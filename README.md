# Data Pilot 📊

Painel de vendas interativo em Python com **Streamlit** e **Plotly**, integrado a um chat em linguagem natural via **OpenRouter** com *Tool Calling*. O Python calcula todas as métricas; a IA apenas escolhe a ferramenta adequada e explica o resultado em português, sem inventar números.

## 📦 De onde vêm os dados

Os dados vêm da planilha `sales.csv` (base de vendas de uma loja fornecida no desafio da DIO), contendo registros de pedidos com data, produto, categoria, cliente, cidade, canal de venda, quantidade, preço unitário e status.

## 📁 Estrutura do Projeto

- `sales.csv`: Base de dados bruta de vendas.
- `data_prep.py`: Limpeza e padronização com `pandas` (conversão de datas, padronização de `status`, remoção de duplicados e cálculo da coluna `receita`), salvando `sales_clean.csv` com `;` como separador e `,` como decimal.
- `metrics.py`: Funções de negócio sobre pedidos concluídos (receita total, pedidos, ticket médio, clientes únicos, receita média por cliente, taxa de cancelamento, receita mensal e top cidades).
- `llm_tools.py`: Integração com o OpenRouter (`openrouter/free`) e definição das ferramentas (*tools*) que o modelo pode chamar.
- `app.py`: Aplicação Streamlit com dois menus (**Painel de Vendas** e **Conversa com os Dados**).
- `.env.example`: Modelo de configuração de variáveis de ambiente.

## 🚀 Como Instalar e Rodar

1. **Crie e ative um ambiente virtual (opcional, recomendado):**
   ```bash
   python -m venv .venv
   # Windows (PowerShell):
   .venv\Scripts\Activate.ps1
   ```

2. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure o `.env`:**
   Copie o arquivo `.env.example` para `.env` e adicione sua chave da API do OpenRouter:
   ```bash
   copy .env.example .env
   ```
   Edite o `.env`:
   ```env
   OPENROUTER_API_KEY=sua_chave_real_aqui
   OPENROUTER_MODEL=openrouter/free
   ```

4. **Gere a base limpa (opcional, o app também gera automaticamente):**
   ```bash
   python data_prep.py
   ```

5. **Execute o painel:**
   ```bash
   streamlit run app.py
   ```

## 🛠️ Ferramentas Disponíveis para a IA

O modelo pode chamar automaticamente as seguintes funções definidas em `metrics.py`:
- `get_receita_total`: Receita total dos pedidos concluídos (com filtro opcional por categoria).
- `get_total_pedidos`: Quantidade de pedidos concluídos.
- `get_ticket_medio`: Ticket médio por pedido concluído.
- `get_clientes_unicos`: Quantidade de clientes únicos.
- `get_receita_media_por_cliente`: Receita média por cliente único.
- `get_taxa_cancelamento`: Percentual de pedidos cancelados.
- `get_receita_por_mes`: Série mensal de receita.
- `get_top_cidades`: Ranking das cidades que mais vendem.

## ✨ Melhorias Implementadas

Além das métricas e gráficos base, foram adicionados:
- **Nova métrica:** Receita média por cliente único (`get_receita_media_por_cliente`), disponível tanto no painel quanto no chat.
- **Novo gráfico:** Top 5 cidades que mais vendem no painel (Plotly) e ferramenta `get_top_cidades` no chat.
