import json

import pytest

from src import carteira, config, contexto, relatorio

CARTEIRA = {"acoes_br": [{"ticker": "AAAA3", "nome": "Empresa A"}],
            "etfs_intl": [{"ticker": "ZZZ", "nome": "ETF Z"}]}


def test_carregar_carteira_valida(tmp_path):
    arq = tmp_path / "c.json"
    arq.write_text(json.dumps(CARTEIRA), encoding="utf-8")
    assert carteira.carregar_carteira(str(arq)) == CARTEIRA
    assert carteira.tickers(CARTEIRA, "acoes_br", "etfs_intl") == ["AAAA3", "ZZZ"]


@pytest.mark.parametrize("conteudo", [None, "", "{nao é json", "{}"])
def test_carregar_carteira_invalida_e_erro(tmp_path, conteudo):
    arq = tmp_path / "c.json"
    if conteudo is not None:
        arq.write_text(conteudo, encoding="utf-8")
    with pytest.raises(RuntimeError):
        carteira.carregar_carteira(str(arq))


def test_prompt_vazio_usa_padrao(tmp_path):
    arq = tmp_path / "p.txt"
    arq.write_text("   ", encoding="utf-8")
    assert carteira.carregar_prompt(str(arq)) == carteira.PROMPT_PADRAO


def test_contexto_inclui_dados_do_dia(monkeypatch):
    monkeypatch.setattr(contexto, "buscar_noticias", lambda q: ["Notícia X"])
    texto = contexto.montar_contexto(
        CARTEIRA,
        {"AAAA3": {"preco": 10.0, "variacao_pct": -1.5}},
        {"ZZZ": {"preco": 500.0, "variacao_pct": 0.3}},
        [{"nome": "Taxa Selic (Meta)", "valor": "13.75% a.a."}],
        5.0, [], {"AAAA3": {"P/VP": "0,9"}},
    )
    assert "AAAA3: R$10.00 (-1.50% no dia)" in texto
    assert "ZZZ: US$500.00 (+0.30% no dia)" in texto
    assert "P/VP=0,9" in texto and "Notícia X" in texto


def test_relatorio_escapa_analise_e_mostra_avisos():
    html = relatorio.montar_html("Texto com <script> e\nnova linha", {}, {}, [], [], {}, 0.0,
                                 avisos=["Tesouro Direto: indisponível"])
    assert "&lt;script&gt;" in html and "<script>" not in html
    assert "nova linha" in html and "<br>" in html
    assert "Fontes com problema hoje" in html and "Tesouro Direto: indisponível" in html


def test_relatorio_sem_avisos_nao_mostra_bloco():
    html = relatorio.montar_html("ok", {}, {}, [], [], {}, 0.0)
    assert "Fontes com problema" not in html


def test_log_detalhe_so_aparece_quando_ligado(monkeypatch, capsys):
    monkeypatch.setattr(config, "LOG_DETALHADO", False)
    config.log_detalhe("AAAA3 segredo")
    assert capsys.readouterr().out == ""
    monkeypatch.setattr(config, "LOG_DETALHADO", True)
    config.log_detalhe("AAAA3 segredo")
    assert "AAAA3" in capsys.readouterr().out
