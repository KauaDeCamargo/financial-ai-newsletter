import os
import smtplib
import ssl
from email.message import EmailMessage
from email.utils import getaddresses

from dotenv import load_dotenv

load_dotenv()

EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
RECIPIENTS = os.getenv("RECIPIENTS", "")


def _validate_recipients(recipients: tuple[str, ...]) -> tuple[str, ...]:
    parsed = getaddresses(recipients)
    invalid = [address for _, address in parsed if "@" not in address or address.count("@") != 1]
    if not parsed or invalid:
        raise ValueError("Informe ao menos um destinatário com e-mail válido.")
    return tuple(address for _, address in parsed)


def send_email(subject: str, body: str, recipients: tuple[str, ...]) -> None:
    """Send a validated newsletter through Gmail SMTP with TLS."""
    if not EMAIL_ADDRESS or not EMAIL_PASSWORD:
        raise RuntimeError("EMAIL_ADDRESS e EMAIL_PASSWORD são obrigatórios para enviar e-mail.")
    addresses = _validate_recipients(recipients)
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = EMAIL_ADDRESS
    # BCC keeps a mailing list private while SMTP still receives every recipient.
    message["To"] = EMAIL_ADDRESS
    message["Bcc"] = ", ".join(addresses)
    message["Reply-To"] = EMAIL_ADDRESS
    message.set_content(body, charset="utf-8")
    from newsletter import text_to_html

    message.add_alternative(text_to_html(body), subtype="html", charset="utf-8")

    context = ssl.create_default_context()
    with smtplib.SMTP("smtp.gmail.com", 587, timeout=30) as smtp:
        smtp.ehlo()
        smtp.starttls(context=context)
        smtp.ehlo()
        smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        smtp.send_message(message, from_addr=EMAIL_ADDRESS, to_addrs=addresses)


def send_email_tool(subject: str, body: str, recipients: str | None = None) -> str:
    """Compatibility wrapper. Prefer :func:`send_email` in application code.

    Args:
        subject (str): Email's subject
        recipients: Comma-separated recipients. Defaults to RECIPIENTS.

    Returns:
        A status message suitable for a legacy tool caller.
    """

    try:
        configured_recipients = tuple(
            item.strip() for item in (recipients or RECIPIENTS).split(",") if item.strip()
        )
        send_email(subject, body, configured_recipients)
        return 'Email enviado com sucesso!'
    except (OSError, smtplib.SMTPException, ValueError, RuntimeError):
        return "Erro ao enviar e-mail. Confira os logs e a configuração SMTP."
