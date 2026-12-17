"""Indicadores fundamentalistas extraídos da página do Fundamentus."""
import requests
from bs4 import BeautifulSoup

from src.config import HEADERS_BROWSER, log_detalhe

MAPEAMENTO = [
    ("P/L", "P/L"),
    ("P/L\xa0", "P/L"),
    ("P/VP", "P/VP"),
    ("Div. Yield", "DY"),
    ("DY", "DY"),
    ("ROE", "ROE"),
]


def _sanitizar(val):
    if val is None:
        return None
    val = val.strip()
    return None if val in ("N/A", "", "-", "0,00%", "0%") else val


def _parse_fundamentus(html: str) -> dict:
    soup = BeautifulSoup(html, "html.parser")
    dados_brutos = {}
    for td in soup.find_all("td"):
        span = td.find("span", class_="txt")
        if not span:
            continue
        prox = td.find_next_sibling("td")
        if prox:
            val_span = prox.find("span")
            if val_span:
                dados_brutos[span.get_text(strip=True)] = val_span.get_text(strip=True)

    resultado = {}
    for chave_orig, chave_saida in MAPEAMENTO:
        v = _sanitizar(dados_brutos.get(chave_orig))
        if v and chave_saida not in resultado:
            resultado[chave_saida] = v
    return resultado


def buscar_fundamentus(ticker: str) -> dict:
    try:
        url = f"https://www.fundamentus.com.br/detalhes.php?papel={ticker}"
        resposta = requests.get(url, headers=HEADERS_BROWSER, timeout=15)
        return _parse_fundamentus(resposta.text)
    except Exception as e:
        log_detalhe(f"[fundamentus:{ticker}] Erro: {e}")
        return {}
