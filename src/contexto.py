"""Monta o texto com todos os dados do dia que vai para o Gemini."""
from src.fontes.noticias import buscar_noticias


def montar_contexto(
    carteira: dict,
    cotacoes_br: dict,
    cotacoes_intl: dict,
    indicadores: list[dict],
    ipca_atual: float,
    tesouro: list[dict],
    fund_dados: dict,
) -> str:
    """Constrói o payload textual com todos os dados agregados para o prompt do modelo."""
    ctx = "CARTEIRA DO INVESTIDOR — DADOS DO DIA:\n\n"

    ctx += "=== AÇÕES BRASILEIRAS ===\n"
    for a in carteira.get("acoes_br", []):
        t = a["ticker"]
        d = cotacoes_br.get(t, {})
        pct = d.get("variacao_pct", 0)
        sinal = "+" if pct >= 0 else ""
        ctx += f"• {t}: R${d.get('preco', 0):.2f} ({sinal}{pct:.2f}% no dia)\n"
        f = fund_dados.get(t, {})
        if f:
            partes = [f"{k}={v}" for k, v in f.items() if v]
            if partes:
                ctx += f"  Fundamentos: {' | '.join(partes)}\n"
        noticias = buscar_noticias(f"{t} {a.get('nome', '')}")
        ctx += "  Notícias (3d): " + (" | ".join(noticias) if noticias else "Sem notícias relevantes") + "\n"

    ctx += "\n=== ETFs BR ===\n"
    for a in carteira.get("etfs_br", []):
        t = a["ticker"]
        d = cotacoes_br.get(t, {})
        pct = d.get("variacao_pct", 0)
        sinal = "+" if pct >= 0 else ""
        ctx += f"• {t}: R${d.get('preco', 0):.2f} ({sinal}{pct:.2f}% no dia)\n"
        noticias = buscar_noticias(t)
        ctx += "  Notícias (3d): " + (" | ".join(noticias) if noticias else "Sem notícias relevantes") + "\n"

    ctx += "\n=== FIIs ===\n"
    for a in carteira.get("fiis", []):
        t = a["ticker"]
        d = cotacoes_br.get(t, {})
        pct = d.get("variacao_pct", 0)
        sinal = "+" if pct >= 0 else ""
        ctx += f"• {t}: R${d.get('preco', 0):.2f} ({sinal}{pct:.2f}% no dia)\n"
        f = fund_dados.get(t, {})
        if f:
            partes = [f"{k}={v}" for k, v in f.items() if v]
            if partes:
                ctx += f"  Fundamentos: {' | '.join(partes)}\n"
        noticias = buscar_noticias(f"{t} {a.get('nome', '')} gestora fundo imobiliario")
        ctx += "  Notícias (3d): " + (" | ".join(noticias) if noticias else "Sem notícias relevantes") + "\n"

    ctx += "\n=== INTERNACIONAIS (Ações, REITs e ETFs) ===\n"
    todos_intl = carteira.get("acoes_intl", []) + carteira.get("reits", []) + carteira.get("etfs_intl", [])
    for a in todos_intl:
        t = a["ticker"]
        d = cotacoes_intl.get(t, {})
        pct = d.get("variacao_pct", 0)
        sinal = "+" if pct >= 0 else ""
        ctx += f"• {t}: US${d.get('preco', 0):.2f} ({sinal}{pct:.2f}% no dia)\n"
        noticias = buscar_noticias(f"{t} {a.get('nome', '')}")
        ctx += "  Notícias (3d): " + (" | ".join(noticias) if noticias else "Sem notícias relevantes") + "\n"

    ctx += "\n=== CENÁRIO MACROECONÔMICO ===\n"
    for ind in indicadores:
        ctx += f"• {ind['nome']}: {ind['valor']}\n"

    ctx += "\n=== TESOURO DIRETO ===\n"
    for t in tesouro:
        spread = t.get("taxa_spread", 0)
        nominal = t.get("nominal_estimado", 0)
        preco = t.get("preco_compra", 0)
        if t.get("eh_ipca"):
            ctx += (
                f"• {t['nome']}: R${preco:.2f} | "
                f"Taxa real: IPCA + {spread:.2f}% a.a. | "
                f"IPCA 12m: {ipca_atual:.2f}% | "
                f"Retorno nominal est.: ~{nominal:.2f}% a.a.\n"
            )
        else:
            ctx += f"• {t['nome']}: R${preco:.2f} | Selic + {spread:.4f}% a.a.\n"

    ctx += "\nGere o briefing completo agora."
    return ctx
