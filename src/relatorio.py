"""Renderização do e-mail em HTML (tabelas de ativos, renda fixa e a análise da IA)."""
import html as html_lib
from datetime import datetime


def _cor_variacao(pct: float) -> str:
    return "#16A34A" if pct > 0 else ("#DC2626" if pct < 0 else "#64748B")

def _seta_variacao(pct: float) -> str:
    return "▲" if pct > 0 else ("▼" if pct < 0 else "━")

def _linha_ativo(ticker: str, dados: dict) -> str:
    moeda = "R$" if dados.get("moeda") == "BRL" else "US$"
    pct = dados.get("variacao_pct", 0.0)
    cor = _cor_variacao(pct)
    seta = _seta_variacao(pct)
    sinal = "+" if pct > 0 else ""
    nome = dados.get("nome", ticker)[:30]
    return f"""
      <tr style="border-bottom:1px solid #F1F5F9;">
        <td style="padding:10px 8px;font-weight:700;color:#0F172A;white-space:nowrap;">{ticker}</td>
        <td style="padding:10px 8px;color:#64748B;font-size:13px;">{nome}</td>
        <td style="padding:10px 8px;font-weight:700;white-space:nowrap;">{moeda} {dados.get('preco', 0):.2f}</td>
        <td style="padding:10px 8px;font-weight:600;color:{cor};white-space:nowrap;">
          {seta} {sinal}{pct:.2f}%
        </td>
      </tr>"""

def montar_html(
    analise_ia: str,
    cotacoes_br: dict,
    cotacoes_intl: dict,
    indicadores: list[dict],
    tesouro: list[dict],
    fund_dados: dict,
    ipca_atual: float,
    avisos: list = None,
) -> str:
    """Gera o template HTML responsivo contendo os dados e a análise textual."""
    header_ativos = """
      <tr style="background:#F8FAFC;">
        <th style="padding:8px;text-align:left;color:#64748B;font-size:12px;">Ticker</th>
        <th style="padding:8px;text-align:left;color:#64748B;font-size:12px;">Nome</th>
        <th style="padding:8px;text-align:left;color:#64748B;font-size:12px;">Preço</th>
        <th style="padding:8px;text-align:left;color:#64748B;font-size:12px;">Dia</th>
      </tr>"""
    linhas_br = header_ativos + "".join(_linha_ativo(t, d) for t, d in cotacoes_br.items())
    linhas_intl = header_ativos + "".join(_linha_ativo(t, d) for t, d in cotacoes_intl.items())

    rows_fund = ""
    for ticker, f in fund_dados.items():
        if not f or not (f.get("P/VP") or f.get("DY")):
            continue
        pl = f.get("P/L", "—")
        pvp = f.get("P/VP", "—")
        dy = f.get("DY", "—")
        rows_fund += f"""
          <tr style="border-bottom:1px solid #F1F5F9;">
            <td style="padding:8px;font-weight:700;">{ticker}</td>
            <td style="padding:8px;">{pvp}</td>
            <td style="padding:8px;color:#16A34A;font-weight:600;">{dy}</td>
            <td style="padding:8px;">{pl}</td>
          </tr>"""

    bloco_fund = f"""
      <h2 style="font-size:15px;font-weight:700;color:#1E3A5F;margin:20px 0 10px;">📐 Dados Fundamentalistas</h2>
      <table style="width:100%;border-collapse:collapse;font-size:13px;margin-bottom:4px;">
        <tr style="background:#F8FAFC;">
          <th style="padding:7px;text-align:left;color:#64748B;font-size:12px;">Ticker</th>
          <th style="padding:7px;text-align:left;color:#64748B;font-size:12px;">P/VP</th>
          <th style="padding:7px;text-align:left;color:#64748B;font-size:12px;">DY</th>
          <th style="padding:7px;text-align:left;color:#64748B;font-size:12px;">P/L</th>
        </tr>
        {rows_fund}
      </table>""" if rows_fund else ""

    linhas_ind = "".join(
        f"""<tr style="border-bottom:1px solid #F1F5F9;">
          <td style="padding:10px 8px;font-weight:600;color:#0F172A;">{i.get('nome', '')}</td>
          <td style="padding:10px 8px;color:#16A34A;font-weight:700;text-align:right;">{i.get('valor', '')}</td>
        </tr>"""
        for i in indicadores
    )

    linhas_td = ""
    for t in tesouro:
        spread = t.get("taxa_spread", 0)
        preco = t.get("preco_compra", 0)
        nominal = t.get("nominal_estimado", 0)
        if t.get("eh_ipca"):
            linhas_td += f"""
              <tr style="border-bottom:0px;">
                <td colspan="2" style="padding:10px 8px 2px;font-weight:700;color:#0F172A;">{t.get('nome', '')}</td>
                <td style="padding:10px 8px 2px;font-weight:700;">R$ {preco:.2f}</td>
                <td style="padding:10px 8px 2px;color:#16A34A;font-weight:700;white-space:nowrap;">IPCA + {spread:.2f}% a.a.</td>
              </tr>
              <tr style="border-bottom:1px solid #F1F5F9;">
                <td colspan="4" style="padding:2px 8px 10px;font-size:12px;color:#64748B;">
                  IPCA 12m: {ipca_atual:.2f}% &nbsp;|&nbsp; Retorno nominal estimado: ~{nominal:.2f}% a.a.
                </td>
              </tr>"""
        else:
            linhas_td += f"""
              <tr style="border-bottom:1px solid #F1F5F9;">
                <td colspan="2" style="padding:10px 8px;font-weight:700;color:#0F172A;">{t.get('nome', '')}</td>
                <td style="padding:10px 8px;font-weight:700;">R$ {preco:.2f}</td>
                <td style="padding:10px 8px;color:#16A34A;font-weight:700;white-space:nowrap;">Selic + {spread:.4f}% a.a.</td>
              </tr>"""

    analise_html = html_lib.escape(analise_ia).replace("\n", "<br>")

    bloco_avisos = ""
    if avisos:
        itens = "".join(f"<li>{html_lib.escape(a)}</li>" for a in avisos)
        bloco_avisos = f"""
    <div style="background:#FEF2F2;border-radius:10px;padding:14px 18px;border-left:4px solid #DC2626;margin-bottom:18px;">
      <p style="margin:0 0 6px;font-weight:700;color:#991B1B;font-size:14px;">⚠️ Fontes com problema hoje</p>
      <ul style="margin:0;padding-left:18px;color:#7F1D1D;font-size:13px;">{itens}</ul>
    </div>"""

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<body style="font-family:system-ui,-apple-system,sans-serif;background:#F8FAFC;margin:0;padding:0;">
<div style="max-width:680px;margin:28px auto;background:#fff;border-radius:14px;overflow:hidden;box-shadow:0 2px 16px rgba(0,0,0,.08);">
  <div style="background:#1E3A5F;padding:24px 28px;">
    <p style="margin:0;color:#0EA5E9;font-size:12px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;">
      Carteira · {datetime.now().strftime('%d/%m/%Y %H:%M')}
    </p>
    <h1 style="margin:6px 0 0;color:#fff;font-size:22px;">📊 Briefing Diário</h1>
  </div>
  <div style="padding:24px 28px;">
    {bloco_avisos}
    <h2 style="font-size:15px;font-weight:700;color:#1E3A5F;margin:0 0 10px;">🇧🇷 Ativos Brasileiros</h2>
    <table style="width:100%;border-collapse:collapse;font-size:14px;margin-bottom:4px;">{linhas_br}</table>
    {bloco_fund}
    <h2 style="font-size:15px;font-weight:700;color:#1E3A5F;margin:20px 0 10px;">💵 Internacionais</h2>
    <table style="width:100%;border-collapse:collapse;font-size:14px;margin-bottom:4px;">{linhas_intl}</table>
    <h2 style="font-size:15px;font-weight:700;color:#1E3A5F;margin:20px 0 10px;">🏛️ Renda Fixa e Cenário Macro</h2>
    <table style="width:100%;border-collapse:collapse;font-size:14px;margin-bottom:6px;">{linhas_ind}</table>
    <table style="width:100%;border-collapse:collapse;font-size:13px;margin-bottom:20px;">{linhas_td}</table>
    <div style="background:#F0F9FF;border-radius:10px;padding:20px;border-left:4px solid #0EA5E9;">
      <h2 style="font-size:15px;font-weight:700;color:#1E3A5F;margin:0 0 12px;">🤖 Análise do Assessor</h2>
      <div style="font-size:14px;color:#1E293B;line-height:1.75;">{analise_html}</div>
    </div>
  </div>
</div>
</body>
</html>"""
