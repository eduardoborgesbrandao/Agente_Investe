"""Taxas e preços dos títulos públicos na API do Tesouro Direto."""
import requests

URL = "https://www.tesourodireto.com.br/json/br/com/b3/tesourodireto/service/api/treasurybond/price_and_yield.json"
HEADERS_TD = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "Referer": "https://www.tesourodireto.com.br/titulos/precos-e-taxas.htm",
}
ALVOS = ["Tesouro IPCA+ 2032", "Tesouro IPCA+ 2040", "Tesouro Selic 2032"]


def _parse_titulos(dados: dict, ipca_atual: float = 0.0) -> list:
    titulos = dados.get("response", {}).get("TrsrBdTradgList", [])
    encontrados = []
    for t in titulos:
        nome = t["TrsrBd"].get("nm", "")
        if not any(alvo.lower() in nome.lower() for alvo in ALVOS):
            continue
        spread = float(t["TrsrBd"].get("anulInvstmtRate", 0))
        preco = float(t["TrsrBd"].get("untrInvstmtVal", 0))
        eh_ipca = "IPCA" in nome.upper()
        if eh_ipca and ipca_atual > 0:
            nominal = ((1 + ipca_atual / 100) * (1 + spread / 100) - 1) * 100
        else:
            nominal = spread
        encontrados.append({
            "nome": nome,
            "taxa_spread": spread,
            "preco_compra": preco,
            "nominal_estimado": round(nominal, 2),
            "eh_ipca": eh_ipca,
        })
    return encontrados


def buscar_tesouro_direto(ipca_atual: float = 0.0) -> list:
    """Erros sobem para o chamador registrar (o serviço às vezes bloqueia)."""
    resposta = requests.get(URL, headers=HEADERS_TD, timeout=15)
    resposta.raise_for_status()
    return _parse_titulos(resposta.json(), ipca_atual)
