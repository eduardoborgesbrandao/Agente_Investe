"""Taxas e preços dos títulos públicos no site do Tesouro Direto.

O endpoint antigo (.../treasurybond/price_and_yield.json) passou a ser bloqueado
pela proteção anti-robô do site (HTTP 403). Este é o JSON que a página
"Rentabilidade / Investir" do próprio Tesouro Direto usa.
"""
import re

import requests

URL = "https://www.tesourodireto.com.br/o/rentabilidade/investir"
HEADERS_TD = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
# Comparação por trecho do nome: "Tesouro Selic" pega o título Selic em oferta, qualquer vencimento.
ALVOS = ["Tesouro IPCA+ 2032", "Tesouro IPCA+ 2040", "Tesouro Selic"]


def _taxa(texto: str) -> float:
    """'IPCA + 7,52%' -> 7.52 | 'SELIC + 0,1078%' -> 0.1078 | 'SELIC' -> 0.0"""
    m = re.search(r"(\d+(?:,\d+)?)\s*%", texto or "")
    return float(m.group(1).replace(",", ".")) if m else 0.0


def _parse_titulos(dados: dict, ipca_atual: float = 0.0) -> list:
    titulos = dados.get("TesouroLegado")
    if not isinstance(titulos, list):
        raise ValueError("formato do Tesouro Direto mudou (lista TesouroLegado ausente)")
    encontrados = []
    for t in titulos:
        nome = t.get("treasuryBondName", "")
        if not any(alvo.lower() in nome.lower() for alvo in ALVOS):
            continue
        spread = _taxa(t.get("investmentProfitabilityIndexerName", ""))
        eh_ipca = "IPCA" in nome.upper()
        if eh_ipca and ipca_atual > 0:
            nominal = ((1 + ipca_atual / 100) * (1 + spread / 100) - 1) * 100
        else:
            nominal = spread
        encontrados.append({
            "nome": nome,
            "taxa_spread": spread,
            "preco_compra": float(t.get("unitaryInvestmentValue") or 0),
            "nominal_estimado": round(nominal, 2),
            "eh_ipca": eh_ipca,
        })
    return encontrados


def buscar_tesouro_direto(ipca_atual: float = 0.0) -> list:
    """Erros sobem para o chamador registrar no aviso do e-mail."""
    resposta = requests.get(URL, headers=HEADERS_TD, timeout=15)
    resposta.raise_for_status()
    return _parse_titulos(resposta.json(), ipca_atual)
