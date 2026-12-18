import pytest
from google.genai import errors

from src import analise


class _ClienteFalso:
    def __init__(self, respostas):
        self.respostas = list(respostas)
        self.chamadas = 0
        self.models = self

    def generate_content(self, **kwargs):
        self.chamadas += 1
        r = self.respostas.pop(0)
        if isinstance(r, Exception):
            raise r
        return type("Resp", (), {"text": r})()


def _erro(codigo, mensagem="falha", details=None):
    corpo = {"code": codigo, "message": mensagem}
    if details:
        corpo["details"] = details
    return errors.APIError(codigo, {"error": corpo})


@pytest.fixture
def preparar(monkeypatch):
    esperas = []
    monkeypatch.setattr(analise, "_dormir", esperas.append)
    monkeypatch.setattr(analise, "GEMINI_API_KEY", "chave")

    def usar(respostas):
        cliente = _ClienteFalso(respostas)
        monkeypatch.setattr(analise.genai, "Client", lambda api_key: cliente)
        return cliente

    return usar, esperas


def test_tenta_de_novo_quando_modelo_esta_sobrecarregado(preparar):
    usar, esperas = preparar
    cliente = usar([_erro(503), _erro(503), "Tudo **ESTÁVEL**"])
    assert analise.analisar_carteira("ctx", "prompt") == "Tudo ESTÁVEL"
    assert cliente.chamadas == 3 and esperas == [15, 45]


def test_respeita_retry_delay(preparar):
    usar, esperas = preparar
    usar([_erro(429, details=[{"retryDelay": "60s"}]), "ok"])
    analise.analisar_carteira("ctx", "prompt")
    assert esperas == [60]


def test_desiste_depois_das_tentativas(preparar):
    usar, esperas = preparar
    cliente = usar([_erro(503)] * 4)
    with pytest.raises(analise.AnaliseErro, match="503"):
        analise.analisar_carteira("ctx", "prompt")
    assert cliente.chamadas == 4


@pytest.mark.parametrize("erro", [_erro(400), _erro(429, "GenerateRequestsPerDayPerProjectPerModel")])
def test_nao_repete_erro_permanente_nem_cota_diaria(preparar, erro):
    usar, esperas = preparar
    cliente = usar([erro])
    with pytest.raises(analise.AnaliseErro):
        analise.analisar_carteira("ctx", "prompt")
    assert cliente.chamadas == 1 and esperas == []
