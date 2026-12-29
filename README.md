# data-pilot-dio
O Data Pilot é um projeto de análise de vendas desenvolvido em Python para o curso da DIO.



# Data Pilot

O Data Pilot é um projeto de análise de vendas desenvolvido em Python para o curso da DIO. A ideia foi criar um painel interativo usando Streamlit e Plotly, que permite visualizar informações sobre as vendas e também fazer perguntas sobre os dados em português, utilizando IA através do OpenRouter.

<img width="1320" height="617" alt="image" src="https://github.com/user-attachments/assets/e9b3e429-e693-45bf-aedd-be60c08c2cb4" />

<img width="1319" height="614" alt="image" src="https://github.com/user-attachments/assets/3aa300e5-95c4-42bd-b0fe-5b324c79d6e1" />

## Sobre o projeto

O projeto utiliza uma base de vendas (`sales.csv`) disponibilizada no GitHub (`https://github.com/namaca/data-pilot/tree/main/data`) por um compatriota de curso, contendo informações sobre pedidos, produtos, clientes, datas, cidades, preços e status.

Para trabalhar com esses dados, criei uma etapa de tratamento utilizando Pandas no arquivo `data_prep.py`, onde são feitas a conversão de datas, padronização dos status, remoção de duplicados e criação da coluna de receita. Ao final, os dados tratados são salvos em `sales_clean.csv`.

A aplicação possui duas partes principais:

- **Painel de Vendas:** apresenta métricas como receita total, pedidos concluídos, ticket médio, clientes únicos, receita média por cliente e taxa de cancelamento, além de gráficos mensais e por cidade com filtros por categoria.
- **Conversa com os Dados:** permite fazer perguntas em português sobre as vendas, utilizando a IA para identificar quais funções do projeto podem ajudar a responder cada pergunta.

## Como executar

Instale as dependências do projeto:

```bash
pip install -r requirements.txt
```

Copie o arquivo `.env.example` para `.env` e adicione sua chave da API do OpenRouter:

```env
OPENROUTER_API_KEY=sua_chave_aqui
OPENROUTER_MODEL=openrouter/free
```

Depois, execute a aplicação:

```bash
streamlit run app.py
```

## Melhorias

Além das funcionalidades propostas, adicionei o cálculo de receita média por cliente único e um ranking das cinco cidades com maior volume de vendas. Essas informações também podem ser consultadas pelo chat.

Os cálculos são feitos pelo Python, enquanto a IA utiliza os resultados para montar as respostas, evitando que ela invente valores sobre os dados.
