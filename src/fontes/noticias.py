"""Notícias recentes por ativo via RSS do Google News."""
import re
from datetime import datetime, timedelta
from urllib.parse import quote_plus

import feedparser

from src.config import log_detalhe


def buscar_noticias(query: str, max_n: int = 3, dias: int = 3) -> list:
    """Consulta o feed RSS do Google News filtrando eventos dos últimos dias."""
    url = f"https://news.google.com/rss/search?q={quote_plus(query)}&hl=pt-BR&gl=BR&ceid=BR:pt-419"
    corte = datetime.now() - timedelta(days=dias)
    noticias = []
    try:
        for entry in feedparser.parse(url).entries[:10]:
            try:
                if datetime(*entry.published_parsed[:6]) < corte:
                    continue
            except Exception:
                pass
            noticias.append(re.sub(r"<[^>]+>", "", entry.title).strip())
            if len(noticias) >= max_n:
                break
    except Exception as e:
        log_detalhe(f"[news:{query}] Erro: {e}")
    return noticias
