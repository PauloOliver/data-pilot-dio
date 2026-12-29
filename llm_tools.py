import json
import os
import re
from typing import Any, Dict, List
import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI

from metrics import (
    get_clientes_unicos,
    get_receita_media_por_cliente,
    get_receita_por_mes,
    get_receita_total,
    get_taxa_cancelamento,
    get_ticket_medio,
    get_top_cidades,
    get_total_pedidos,
    get_vendas_por_categoria,
)

load_dotenv()

SYSTEM_PROMPT = (
    "Você é o Data Pilot, um assistente de análise de vendas em português. "
    "Sempre use as ferramentas disponíveis para obter os números reais antes de responder. "
    "Nunca invente valores. Explique os resultados de forma clara e objetiva."
)

TOOLS: List[Dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "get_receita_total",
            "description": "Calcula a receita total (em reais) dos pedidos concluídos, opcionalmente filtrada por categoria.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categoria": {
                        "type": "string",
                        "description": "Nome da categoria para filtrar (ex: Eletrônicos, Acessórios, Utilidades, Casa Inteligente). Omita para todas.",
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_total_pedidos",
            "description": "Retorna a quantidade total de pedidos concluídos, opcionalmente filtrada por categoria.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categoria": {
                        "type": "string",
                        "description": "Nome da categoria para filtrar. Omita para todas.",
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_ticket_medio",
            "description": "Calcula o ticket médio (receita média por pedido concluído), opcionalmente filtrado por categoria.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categoria": {
                        "type": "string",
                        "description": "Nome da categoria para filtrar. Omita para todas.",
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_clientes_unicos",
            "description": "Retorna a quantidade de clientes únicos que fizeram pedidos concluídos.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categoria": {
                        "type": "string",
                        "description": "Nome da categoria para filtrar. Omita para todas.",
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_receita_media_por_cliente",
            "description": "Calcula a receita média por cliente único nos pedidos concluídos.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categoria": {
                        "type": "string",
                        "description": "Nome da categoria para filtrar. Omita para todas.",
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_taxa_cancelamento",
            "description": "Calcula a taxa de cancelamento em porcentagem (%) sobre o total de pedidos.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categoria": {
                        "type": "string",
                        "description": "Nome da categoria para filtrar. Omita para todas.",
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_receita_por_mes",
            "description": "Retorna a receita mensal (ano_mes e receita) dos pedidos concluídos.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categoria": {
                        "type": "string",
                        "description": "Nome da categoria para filtrar. Omita para todas.",
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_top_cidades",
            "description": "Retorna as cidades que mais vendem em receita de pedidos concluídos.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categoria": {
                        "type": "string",
                        "description": "Nome da categoria para filtrar. Omita para todas.",
                    },
                    "limite": {
                        "type": "integer",
                        "description": "Quantidade de cidades no ranking (padrão 5).",
                    },
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_vendas_por_categoria",
            "description": "Retorna a quantidade de pedidos concluídos e a receita total agrupadas por categoria, ordenadas da maior para a menor.",
            "parameters": {
                "type": "object",
                "properties": {},
            },
        },
    },
]


def _execute_tool(name: str, args: Dict[str, Any], df: pd.DataFrame) -> str:
    categoria = args.get("categoria")
    if name == "get_receita_total":
        return json.dumps({"receita_total": get_receita_total(df, categoria)}, ensure_ascii=False)
    if name == "get_total_pedidos":
        return json.dumps({"total_pedidos": get_total_pedidos(df, categoria)}, ensure_ascii=False)
    if name == "get_ticket_medio":
        return json.dumps({"ticket_medio": get_ticket_medio(df, categoria)}, ensure_ascii=False)
    if name == "get_clientes_unicos":
        return json.dumps({"clientes_unicos": get_clientes_unicos(df, categoria)}, ensure_ascii=False)
    if name == "get_receita_media_por_cliente":
        return json.dumps(
            {"receita_media_por_cliente": get_receita_media_por_cliente(df, categoria)},
            ensure_ascii=False,
        )
    if name == "get_taxa_cancelamento":
        return json.dumps(
            {"taxa_cancelamento_percentual": get_taxa_cancelamento(df, categoria)},
            ensure_ascii=False,
        )
    if name == "get_receita_por_mes":
        monthly = get_receita_por_mes(df, categoria)
        return monthly.to_json(orient="records", force_ascii=False)
    if name == "get_top_cidades":
        limite = int(args.get("limite", 5))
        top = get_top_cidades(df, categoria, limite=limite)
        return top.to_json(orient="records", force_ascii=False)
    if name == "get_vendas_por_categoria":
        return get_vendas_por_categoria(df).to_json(orient="records", force_ascii=False)
    return json.dumps({"erro": f"Ferramenta '{name}' não encontrada."}, ensure_ascii=False)


def ask_data_pilot(question: str, df: pd.DataFrame) -> str:
    """Envia a pergunta ao OpenRouter com ferramentas e retorna a resposta final."""
    api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
    model = os.getenv("OPENROUTER_MODEL", "openrouter/free").strip() or "openrouter/free"

    if not api_key or api_key == "sua_chave_aqui":
        return (
            "Configure sua `OPENROUTER_API_KEY` no arquivo `.env` para usar o chat. "
            "Você pode copiar o `.env.example` para `.env` e preencher a chave."
        )

    client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=api_key)
    messages: List[Dict[str, Any]] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]

    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
        )
        message = response.choices[0].message

        if message.tool_calls:
            messages.append(message.model_dump())
            for tool_call in message.tool_calls:
                fn_name = tool_call.function.name
                fn_args = json.loads(tool_call.function.arguments or "{}")
                result = _execute_tool(fn_name, fn_args, df)
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": result,
                    }
                )

            final_response = client.chat.completions.create(
                model=model,
                messages=messages,
            )
            return final_response.choices[0].message.content or "Sem resposta do modelo."

        content = message.content or ""
        text_calls = re.findall(r"<tool_call>\s*([a-zA-Z0-9_]+)\s*</tool_call>", content)
        if text_calls:
            tool_results = {fn: json.loads(_execute_tool(fn, {}, df)) for fn in dict.fromkeys(text_calls)}
            messages.append({"role": "assistant", "content": content})
            messages.append(
                {
                    "role": "user",
                    "content": (
                        "Aqui estão os resultados das ferramentas solicitadas: "
                        f"{json.dumps(tool_results, ensure_ascii=False)}. "
                        "Agora responda à pergunta original em português usando apenas esses números."
                    ),
                }
            )
            final_response = client.chat.completions.create(model=model, messages=messages)
            return final_response.choices[0].message.content or "Sem resposta do modelo."

        return content or "Sem resposta do modelo."
    except Exception as exc:
        return (
            f"Não foi possível obter resposta do OpenRouter ({exc}). "
            "Modelos gratuitos podem sofrer limite de uso temporário; tente novamente em instantes."
        )
