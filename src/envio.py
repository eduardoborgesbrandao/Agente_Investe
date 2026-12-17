"""Envio do relatório por e-mail (SMTP do Gmail)."""
import smtplib
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from src.config import DEST_EMAIL, SMTP_EMAIL, SMTP_PASSWORD, log


def montar_assunto(tem_alerta: bool, tem_aviso_fonte: bool = False) -> str:
    prefixo = "⚠️ ALERTA " if tem_alerta else ""
    sufixo = " (fontes com problema)" if tem_aviso_fonte else ""
    return f"{prefixo}📊 Briefing Carteira — {datetime.now().strftime('%d/%m/%Y')}{sufixo}"


def enviar_email(html: str, assunto: str) -> bool:
    """Devolve True se enviou (ou se não há credenciais, modo local), False se falhou."""
    if not SMTP_EMAIL or not SMTP_PASSWORD:
        log("[email] Credenciais não configuradas — pulando envio.")
        return True
    msg = MIMEMultipart("alternative")
    msg["Subject"] = assunto
    msg["From"] = SMTP_EMAIL
    msg["To"] = DEST_EMAIL
    msg.attach(MIMEText(html, "html"))
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as s:
            s.login(SMTP_EMAIL, SMTP_PASSWORD)
            s.sendmail(SMTP_EMAIL, DEST_EMAIL, msg.as_string())
        log("[email] Relatório enviado com sucesso.")
        return True
    except Exception as e:
        log(f"[email] Falha no disparo: {e.__class__.__name__}")
        return False
