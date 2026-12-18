"""Envio do contexto ao Gemini."""
import re
import time

from google import genai
from google.genai import types

from src.config import GEMINI_API_KEY, MODELO_GEMINI, log

# Esperas antes de cada nova tentativa quando o Gemini responde 429 ou 5xx
# (modelo sobrecarregado ou limite por minuto). Picos costumam durar pouco.
ESPERAS_RETRY = (15, 45, 90)
ESPERA_MAXIMA = 120
CODIGOS_TEMPORARIOS = {429, 500, 502, 503, 504}

_dormir = time.sleep


class AnaliseErro(Exception):
    pass


def _espera_sugerida(e: Exception):
    """O 429 do Gemini costuma dizer quanto esperar (retryDelay: '37s')."""
    achado = re.search(r"retryDelay['\"]?\s*:\s*['\"](\d+(?:\.\d+)?)s", str(e))
    return float(achado.group(1)) if achado else None


def _gerar_com_retry(client, **kwargs):
    for tentativa, espera in enumerate((*ESPERAS_RETRY, None), start=1):
        try:
            return client.models.generate_content(**kwargs)
        except Exception as e:
            codigo = getattr(e, "code", None)
            cota_diaria = codigo == 429 and "PerDay" in str(e)
            if codigo not in CODIGOS_TEMPORARIOS or cota_diaria or espera is None:
                raise
            espera = min(max(espera, _espera_sugerida(e) or 0), ESPERA_MAXIMA)
            log(f"  Gemini respondeu {codigo}; nova tentativa em {espera:.0f}s ({tentativa}/{len(ESPERAS_RETRY)})")
            _dormir(espera)


def analisar_carteira(contexto: str, system_prompt: str) -> str:
    """Devolve o texto da análise. Falha vira exceção para o main decidir o que fazer."""
    if not GEMINI_API_KEY:
        raise AnaliseErro("GEMINI_API_KEY não configurada no ambiente.")
    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        resp = _gerar_com_retry(
            client,
            model=MODELO_GEMINI,
            contents=contexto,
            config=types.GenerateContentConfig(system_instruction=system_prompt, temperature=0.3),
        )
    except Exception as e:
        raise AnaliseErro(f"Erro na API do Gemini: {e.__class__.__name__}: {str(e)[:200]}")
    texto = (resp.text or "").strip()
    if not texto:
        raise AnaliseErro("O Gemini devolveu uma resposta vazia.")
    return texto.replace("*", "").replace("#", "")
