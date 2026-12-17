"""Leitura da carteira e do prompt (arquivos locais ou criados a partir dos Secrets).

Formato esperado de carteira.json (veja carteira.example.json):
{
  "acoes_br":   [{"ticker": "PETR4", "nome": "Petrobras"}],
  "etfs_br":    [{"ticker": "BOVA11", "nome": "iShares Ibovespa"}],
  "fiis":       [{"ticker": "KNRI11", "nome": "Kinea Renda Imobiliária"}],
  "acoes_intl": [{"ticker": "AAPL", "nome": "Apple Inc."}],
  "reits":      [{"ticker": "AMT", "nome": "American Tower"}],
  "etfs_intl":  [{"ticker": "VOO", "nome": "Vanguard S&P 500"}]
}
"""
import json

from src.config import CARTEIRA_FILE, PROMPT_FILE, log

PROMPT_PADRAO = "Você é um assistente financeiro pessoal. Analise os ativos e forneça um relatório objetivo."
CATEGORIAS = ["acoes_br", "etfs_br", "fiis", "acoes_intl", "reits", "etfs_intl"]


def carregar_prompt(caminho: str = PROMPT_FILE) -> str:
    """Carrega as diretrizes do sistema para a IA a partir de arquivo externo."""
    try:
        with open(caminho, "r", encoding="utf-8") as f:
            texto = f.read().strip()
    except FileNotFoundError:
        texto = ""
    if not texto:
        log(f"[config] {caminho} ausente ou vazio. Usando prompt padrão.")
        return PROMPT_PADRAO
    return texto


def carregar_carteira(caminho: str = CARTEIRA_FILE) -> dict:
    """Lê a composição da carteira. Arquivo ausente, vazio ou inválido é erro."""
    try:
        with open(caminho, "r", encoding="utf-8") as f:
            carteira = json.load(f)
    except FileNotFoundError:
        raise RuntimeError(f"{caminho} não encontrado. Configure o secret CARTEIRA_JSON.")
    except json.JSONDecodeError as e:
        raise RuntimeError(f"{caminho} não é um JSON válido ({e.msg}, linha {e.lineno}).")
    if not any(carteira.get(c) for c in CATEGORIAS):
        raise RuntimeError(f"{caminho} não tem nenhum ativo nas categorias {CATEGORIAS}.")
    return carteira


def tickers(carteira: dict, *categorias: str) -> list:
    return [a["ticker"] for c in categorias for a in carteira.get(c, [])]
