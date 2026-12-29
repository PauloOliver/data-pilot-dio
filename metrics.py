from typing import Optional
import pandas as pd


def _filter_by_category(df: pd.DataFrame, categoria: Optional[str] = None) -> pd.DataFrame:
    if categoria and categoria != "Todas":
        return df[df["categoria"] == categoria]
    return df


def _completed_orders(df: pd.DataFrame, categoria: Optional[str] = None) -> pd.DataFrame:
    filtered = _filter_by_category(df, categoria)
    return filtered[filtered["status"] == "concluido"]


def get_receita_total(df: pd.DataFrame, categoria: Optional[str] = None) -> float:
    """Retorna a receita total dos pedidos concluídos."""
    completed = _completed_orders(df, categoria)
    return round(float(completed["receita"].sum()), 2)


def get_total_pedidos(df: pd.DataFrame, categoria: Optional[str] = None) -> int:
    """Retorna a quantidade de pedidos concluídos."""
    completed = _completed_orders(df, categoria)
    return int(completed["pedido_id"].nunique())


def get_ticket_medio(df: pd.DataFrame, categoria: Optional[str] = None) -> float:
    """Retorna o ticket médio (receita / pedidos concluídos)."""
    pedidos = get_total_pedidos(df, categoria)
    if pedidos == 0:
        return 0.0
    return round(get_receita_total(df, categoria) / pedidos, 2)


def get_clientes_unicos(df: pd.DataFrame, categoria: Optional[str] = None) -> int:
    """Retorna a quantidade de clientes únicos com pedidos concluídos."""
    completed = _completed_orders(df, categoria)
    return int(completed["cliente_id"].nunique())


def get_receita_media_por_cliente(df: pd.DataFrame, categoria: Optional[str] = None) -> float:
    """Retorna a receita média por cliente único (pedidos concluídos)."""
    clientes = get_clientes_unicos(df, categoria)
    if clientes == 0:
        return 0.0
    return round(get_receita_total(df, categoria) / clientes, 2)


def get_taxa_cancelamento(df: pd.DataFrame, categoria: Optional[str] = None) -> float:
    """Retorna a taxa de cancelamento em porcentagem (0 a 100)."""
    filtered = _filter_by_category(df, categoria)
    total = len(filtered)
    if total == 0:
        return 0.0
    cancelados = int((filtered["status"] == "cancelado").sum())
    return round((cancelados / total) * 100, 2)


def get_receita_por_mes(df: pd.DataFrame, categoria: Optional[str] = None) -> pd.DataFrame:
    """Retorna um DataFrame com ano_mes e receita dos pedidos concluídos."""
    completed = _completed_orders(df, categoria).copy()
    completed["ano_mes"] = completed["data"].dt.to_period("M").astype(str)
    monthly = (
        completed.groupby("ano_mes", as_index=False)["receita"]
        .sum()
        .sort_values("ano_mes")
    )
    monthly["receita"] = monthly["receita"].round(2)
    return monthly


def get_top_cidades(df: pd.DataFrame, categoria: Optional[str] = None, limite: int = 5) -> pd.DataFrame:
    """Retorna as cidades que mais vendem (receita de pedidos concluídos)."""
    completed = _completed_orders(df, categoria)
    top = (
        completed.groupby("cidade", as_index=False)["receita"]
        .sum()
        .sort_values("receita", ascending=False)
        .head(limite)
    )
    top["receita"] = top["receita"].round(2)
    return top


def get_vendas_por_categoria(df: pd.DataFrame) -> pd.DataFrame:
    """Retorna a quantidade de pedidos concluídos e receita por categoria."""
    completed = _completed_orders(df)
    cat = (
        completed.groupby("categoria", as_index=False)
        .agg(pedidos=("pedido_id", "nunique"), receita=("receita", "sum"))
        .sort_values("pedidos", ascending=False)
    )
    cat["receita"] = cat["receita"].round(2)
    return cat
