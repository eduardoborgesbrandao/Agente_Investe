import pytest

from src.fontes import bcb, fundamentus, tesouro


def test_tesouro_filtra_alvos_e_calcula_nominal():
    dados = {"response": {"TrsrBdTradgList": [
        {"TrsrBd": {"nm": "Tesouro IPCA+ 2032", "anulInvstmtRate": 7.5, "untrInvstmtVal": 3000.0}},
        {"TrsrBd": {"nm": "Tesouro Selic 2032", "anulInvstmtRate": 0.05, "untrInvstmtVal": 16000.0}},
        {"TrsrBd": {"nm": "Tesouro Prefixado 2029", "anulInvstmtRate": 13.0, "untrInvstmtVal": 700.0}},
    ]}}
    titulos = tesouro._parse_titulos(dados, ipca_atual=5.0)
    assert [t["nome"] for t in titulos] == ["Tesouro IPCA+ 2032", "Tesouro Selic 2032"]
    ipca = titulos[0]
    assert ipca["eh_ipca"] is True
    assert ipca["nominal_estimado"] == pytest.approx(12.875, abs=0.01)  # (1,05 × 1,075 − 1) = 12,875%
    assert titulos[1]["nominal_estimado"] == 0.05


def test_fundamentus_le_tabela_e_ignora_vazios():
    html = """
    <table>
      <tr><td><span class="txt">P/L</span></td><td><span>8,50</span></td></tr>
      <tr><td><span class="txt">P/VP</span></td><td><span>0,95</span></td></tr>
      <tr><td><span class="txt">Div. Yield</span></td><td><span>9,4%</span></td></tr>
      <tr><td><span class="txt">ROE</span></td><td><span>-</span></td></tr>
    </table>"""
    assert fundamentus._parse_fundamentus(html) == {"P/L": "8,50", "P/VP": "0,95", "DY": "9,4%"}


def test_bcb_uma_serie_com_erro_nao_derruba_a_outra(monkeypatch):
    def falso(codigo):
        if codigo == 432:
            raise TimeoutError()
        return 4.5

    monkeypatch.setattr(bcb, "_ultimo_valor", falso)
    indicadores, ipca, erros = bcb.buscar_indicadores_bcb()
    assert ipca == 4.5
    assert indicadores == [{"nome": "Inflação (IPCA 12 meses)", "valor": "4.50%"}]
    assert erros == ["Taxa Selic (Meta): TimeoutError"]
