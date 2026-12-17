import pytest

from src.fontes import bcb, fundamentus, tesouro


def test_tesouro_filtra_alvos_e_calcula_nominal():
    dados = {"TesouroLegado": [
        {"treasuryBondName": "Tesouro Selic 2031", "investmentProfitabilityIndexerName": "SELIC + 0,1078%",
         "unitaryInvestmentValue": 20450.53},
        {"treasuryBondName": "Tesouro IPCA+ 2032", "investmentProfitabilityIndexerName": "IPCA + 7,50%",
         "unitaryInvestmentValue": 3188.7},
        {"treasuryBondName": "Tesouro IPCA+ com Juros Semestrais 2037",
         "investmentProfitabilityIndexerName": "IPCA + 7,32%", "unitaryInvestmentValue": 4393.25},
        {"treasuryBondName": "Tesouro Prefixado 2029", "investmentProfitabilityIndexerName": "13,70%",
         "unitaryInvestmentValue": 771.95},
    ]}
    titulos = tesouro._parse_titulos(dados, ipca_atual=5.0)
    assert [t["nome"] for t in titulos] == ["Tesouro Selic 2031", "Tesouro IPCA+ 2032"]
    selic, ipca = titulos
    assert selic["taxa_spread"] == 0.1078 and selic["eh_ipca"] is False
    assert ipca["preco_compra"] == 3188.7
    assert ipca["nominal_estimado"] == pytest.approx(12.875, abs=0.01)  # (1,05 × 1,075 − 1) = 12,875%


def test_tesouro_formato_novo_e_erro():
    with pytest.raises(ValueError):
        tesouro._parse_titulos({"response": {}})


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
