import main
from src.analise import AnaliseErro

CARTEIRA = {"acoes_br": [{"ticker": "AAAA3", "nome": "Empresa A"}]}


def _preparar(monkeypatch, analise=lambda c, p: "Tudo ESTÁVEL 🟢", enviado=True, cotacoes=None):
    enviados = []
    monkeypatch.setattr(main, "carregar_carteira", lambda: CARTEIRA)
    monkeypatch.setattr(main, "carregar_prompt", lambda: "prompt")
    monkeypatch.setattr(main, "buscar_cotacoes_yf",
                        lambda t, s="": ({"AAAA3": {"preco": 10.0, "variacao_pct": 1.0, "moeda": "BRL"}}
                                         if cotacoes is None else cotacoes) if s == ".SA" else {})
    monkeypatch.setattr(main, "buscar_indicadores_bcb", lambda: ([], 0.0, []))
    monkeypatch.setattr(main, "buscar_tesouro_direto", lambda ipca: [])
    monkeypatch.setattr(main, "buscar_fundamentus", lambda t: {"P/L": "5"})
    monkeypatch.setattr(main, "montar_contexto", lambda *a: "ctx")
    monkeypatch.setattr(main, "analisar_carteira", analise)
    monkeypatch.setattr(main, "enviar_email", lambda html, assunto: enviados.append(assunto) or enviado)
    return enviados


def test_caminho_feliz(monkeypatch, capsys):
    enviados = _preparar(monkeypatch)
    assert main.main() == 0
    assert "fontes com problema" not in enviados[0]
    assert "AAAA3" not in capsys.readouterr().out  # nada da carteira no log público


def test_falha_do_gemini_envia_email_mesmo_assim_e_fica_vermelho(monkeypatch):
    def falha(c, p):
        raise AnaliseErro("cota excedida")

    enviados = _preparar(monkeypatch, analise=falha)
    assert main.main() == 1
    assert "fontes com problema" in enviados[0]


def test_falha_no_email_fica_vermelho(monkeypatch):
    _preparar(monkeypatch, enviado=False)
    assert main.main() == 1


def test_sem_nenhuma_cotacao_fica_vermelho(monkeypatch):
    _preparar(monkeypatch, cotacoes={})
    assert main.main() == 1


def test_carteira_invalida_para_antes_de_buscar(monkeypatch):
    def invalida():
        raise RuntimeError("carteira.json não encontrado")

    monkeypatch.setattr(main, "carregar_carteira", invalida)
    monkeypatch.setattr(main, "buscar_cotacoes_yf", lambda *a: (_ for _ in ()).throw(AssertionError()))
    assert main.main() == 1
