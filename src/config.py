"""Configurações lidas do ambiente (.env localmente, Secrets no GitHub Actions)."""
import os

from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
MODELO_GEMINI = os.getenv("GEMINI_MODEL") or "gemini-2.5-flash"
SMTP_EMAIL = os.getenv("SMTP_EMAIL", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
DEST_EMAIL = os.getenv("DEST_EMAIL") or SMTP_EMAIL
CARTEIRA_FILE = os.getenv("CARTEIRA_PATH", "carteira.json")
PROMPT_FILE = os.getenv("PROMPT_PATH", "prompt.txt")

# Os registros do Actions de um repositório público são visíveis para qualquer pessoa.
# Por isso, por padrão, o log mostra só contagens e status, nunca tickers nem a análise.
# Para ver tudo ao rodar localmente: LOG_DETALHADO=1 python main.py
LOG_DETALHADO = os.getenv("LOG_DETALHADO", "") == "1"

HEADERS_BROWSER = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
}


def log(msg: str):
    """Mensagem segura para log público (sem dados da carteira)."""
    print(msg)


def log_detalhe(msg: str):
    """Mensagem que pode conter dados da carteira: só aparece com LOG_DETALHADO=1."""
    if LOG_DETALHADO:
        print(msg)
