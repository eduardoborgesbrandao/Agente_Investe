"""
Agente de Monitoramento e Análise de Carteira
---------------------------------------------
Coleta cotações, indicadores, renda fixa, fundamentos e notícias da carteira,
pede ao Gemini um briefing e envia tudo por e-mail.

Fontes: Yahoo Finance (cotações), Banco Central/SGS (IPCA e Selic),
Tesouro Direto (títulos públicos), Fundamentus (P/L, P/VP, DY, ROE),
Google News RSS (notícias) e Google Gemini (análise).
"""
import sys
from datetime import datetime

from src.analise import AnaliseErro, analisar_carteira
from src.carteira import carregar_carteira, carregar_prompt, tickers
from src.config import log, log_detalhe
from src.contexto import montar_contexto
from src.envio import enviar_email, montar_assunto
from src.fontes.bcb import buscar_indicadores_bcb
from src.fontes.fundamentus import buscar_fundamentus
from src.fontes.mercado import buscar_cotacoes_yf
from src.fontes.tesouro import buscar_tesouro_direto
from src.relatorio import montar_html


def main() -> int:
    log("=" * 60)
    log(f"Agente de Investimentos — {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    log("=" * 60)

    try:
        carteira = carregar_carteira()
    except RuntimeError as e:
        log(f"[config] {e}")
        return 1
    system_prompt = carregar_prompt()
    avisos = []  # problemas de fonte que vão no e-mail e deixam o assunto marcado

    tickers_acoes = tickers(carteira, "acoes_br")
    tickers_fii = tickers(carteira, "fiis")
    tickers_br = tickers_acoes + tickers(carteira, "etfs_br") + tickers_fii
    tickers_intl = tickers(carteira, "acoes_intl", "reits", "etfs_intl")

    log("\n[1/5] Cotações (Yahoo Finance)...")
    cotacoes_br = buscar_cotacoes_yf(tickers_br, ".SA")
    cotacoes_intl = buscar_cotacoes_yf(tickers_intl, "")
    log(f"  BR: {len(cotacoes_br)}/{len(tickers_br)} | Intl: {len(cotacoes_intl)}/{len(tickers_intl)}")
    faltando = (len(tickers_br) - len(cotacoes_br)) + (len(tickers_intl) - len(cotacoes_intl))
    if faltando:
        avisos.append(f"Yahoo Finance: {faltando} ativo(s) sem cotação")

    log("\n[2/5] Indicadores (Banco Central)...")
    indicadores, ipca_atual, erros_bcb = buscar_indicadores_bcb()
    log(f"  {len(indicadores)} indicador(es)")
    avisos += [f"Banco Central — {e}" for e in erros_bcb]

    log("\n[3/5] Renda fixa (Tesouro Direto)...")
    try:
        tesouro = buscar_tesouro_direto(ipca_atual)
        log(f"  {len(tesouro)} título(s)")
    except Exception as e:
        tesouro = []
        log(f"  indisponível ({e.__class__.__name__})")
        avisos.append(f"Tesouro Direto: indisponível ({e.__class__.__name__})")

    log("\n[4/5] Fundamentos (Fundamentus)...")
    fund_dados = {t: buscar_fundamentus(t) for t in tickers_acoes + tickers_fii}
    com_dados = sum(1 for d in fund_dados.values() if d)
    log(f"  {com_dados}/{len(fund_dados)} com dados")
    for t, d in fund_dados.items():
        log_detalhe(f"  {t}: {list(d.keys()) or 'sem dados'}")
    if fund_dados and com_dados == 0:
        avisos.append("Fundamentus: nenhum ativo retornou dados (site fora do ar ou página mudou)")

    log("\n[5/5] Notícias e análise (Google News + Gemini)...")
    contexto = montar_contexto(
        carteira, cotacoes_br, cotacoes_intl, indicadores, ipca_atual, tesouro, fund_dados,
    )
    falhou_analise = False
    try:
        analise = analisar_carteira(contexto, system_prompt)
        log("  análise gerada")
    except AnaliseErro as e:
        falhou_analise = True
        analise = f"A análise da IA não pôde ser gerada hoje. {e}"
        avisos.append(f"Gemini: {e}")
        log(f"  {e}")
    log_detalhe("\n" + "─" * 60 + "\n" + analise + "\n" + "─" * 60)

    for aviso in avisos:
        log(f"[aviso] {aviso}")

    tem_alerta = "🔴" in analise or "ATENÇÃO" in analise.upper()
    html = montar_html(
        analise, cotacoes_br, cotacoes_intl, indicadores, tesouro, fund_dados, ipca_atual, avisos,
    )
    enviado = enviar_email(html, montar_assunto(tem_alerta, bool(avisos)))

    # Execução vermelha no Actions quando o essencial falhou
    if falhou_analise or not enviado or not (cotacoes_br or cotacoes_intl):
        log("\n✗ Pipeline terminou com falha (veja os avisos acima).")
        return 1
    log("\n✓ Pipeline finalizado com sucesso.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
