from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
RAW_PATH = BASE_DIR / "sales.csv"
CLEAN_PATH = BASE_DIR / "sales_clean.csv"


def clean_sales_data(raw_path: Path = RAW_PATH, clean_path: Path = CLEAN_PATH) -> pd.DataFrame:
    """Lê sales.csv, limpa e padroniza os dados e salva sales_clean.csv."""
    df = pd.read_csv(raw_path)

    df["data"] = pd.to_datetime(df["data"], errors="coerce")
    df["status"] = df["status"].astype(str).str.strip().str.lower()
    df = df.drop_duplicates()

    df["quantidade"] = pd.to_numeric(df["quantidade"], errors="coerce").fillna(0).astype(int)
    df["preco_unitario"] = pd.to_numeric(df["preco_unitario"], errors="coerce").fillna(0.0)
    df["receita"] = (df["quantidade"] * df["preco_unitario"]).round(2)

    df.to_csv(clean_path, index=False, sep=";", decimal=",", date_format="%Y-%m-%d")
    return df


def load_clean_data(clean_path: Path = CLEAN_PATH) -> pd.DataFrame:
    """Carrega sales_clean.csv mantendo separador ';' e decimal ','."""
    if not clean_path.exists():
        return clean_sales_data(clean_path=clean_path)
    return pd.read_csv(clean_path, sep=";", decimal=",", parse_dates=["data"])


if __name__ == "__main__":
    df_clean = clean_sales_data()
    print(f"Dados limpos salvos em {CLEAN_PATH} ({len(df_clean)} linhas).")
