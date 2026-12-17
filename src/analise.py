"""Envio do contexto ao Gemini."""
from google import genai
from google.genai import types

from src.config import GEMINI_API_KEY, MODELO_GEMINI


class AnaliseErro(Exception):
    pass


def analisar_carteira(contexto: str, system_prompt: str) -> str:
    """Devolve o texto da análise. Falha vira exceção para o main decidir o que fazer."""
    if not GEMINI_API_KEY:
        raise AnaliseErro("GEMINI_API_KEY não configurada no ambiente.")
    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        resp = client.models.generate_content(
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
