"""Cotações e variação diária via Yahoo Finance."""
import yfinance as yf

from src.config import log_detalhe


def buscar_cotacoes_yf(tickers: list, sufixo: str = "") -> dict:
    """Busca preço de fechamento e variação percentual dos ativos via Yahoo Finance."""
    resultado = {}
    for t in tickers:
        simbolo = f"{t}{sufixo}"
        try:
            ticker_obj = yf.Ticker(simbolo)
            hist = ticker_obj.history(period="5d").dropna()
            if hist.empty:
                log_detalhe(f"[yfinance:{t}] sem histórico")
                continue

            preco_atual = float(hist["Close"].iloc[-1])
            preco_anterior = float(hist["Close"].iloc[-2]) if len(hist) >= 2 else preco_atual
            variacao_pct = ((preco_atual - preco_anterior) / preco_anterior) * 100 if preco_anterior else 0.0

            resultado[t] = {
                "nome": ticker_obj.info.get("longName", t),
                "preco": round(preco_atual, 2),
                "preco_ant": round(preco_anterior, 2),
                "variacao_pct": round(variacao_pct, 2),
                "variacao_abs": round(preco_atual - preco_anterior, 2),
                "moeda": "BRL" if sufixo == ".SA" else "USD",
            }
        except Exception as e:
            log_detalhe(f"[yfinance:{t}] Erro: {e}")
    return resultado
