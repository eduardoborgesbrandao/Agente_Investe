"""Indicadores macroeconômicos da API SGS do Banco Central."""
import requests

URL_SERIE = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{}/dados/ultimos/1?formato=json"
SERIES = [
    # (código SGS, nome exibido, formato)
    (13522, "Inflação (IPCA 12 meses)", "{:.2f}%"),
    (432, "Taxa Selic (Meta)", "{:.2f}% a.a."),
]


def _ultimo_valor(serie: int) -> float:
    resposta = requests.get(URL_SERIE.format(serie), timeout=10)
    resposta.raise_for_status()
    return float(resposta.json()[0]["valor"])


def buscar_indicadores_bcb() -> tuple:
    """Devolve (indicadores, ipca_12m, erros). Uma série com erro não derruba a outra."""
    indicadores, erros, ipca = [], [], 0.0
    for codigo, nome, formato in SERIES:
        try:
            valor = _ultimo_valor(codigo)
        except Exception as e:
            erros.append(f"{nome}: {e.__class__.__name__}")
            continue
        if codigo == 13522:
            ipca = valor
        indicadores.append({"nome": nome, "valor": formato.format(valor)})
    return indicadores, ipca, erros
