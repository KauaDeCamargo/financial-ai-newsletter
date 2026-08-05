import os
import smtplib
from email.message import EmailMessage

from dotenv import load_dotenv
from langchain.tools import tool

load_dotenv()

EMAIL_ADDRESS=os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD=os.getenv("EMAIL_PASSWORD")
RECIPIENTS=os.getenv("RECIPIENTS", "")

@tool
def send_email_tool(subject, body):
    """Send an email of financial newsletter.

    Args:
        subject (str): Email's subject
        body (str): Email's body

    Returns:
        str: Email sent
    """

    try:
        message = EmailMessage()
        message['Subject'] = subject
        message['From'] = EMAIL_ADDRESS
        message['To'] = RECIPIENTS

        message.set_content(body, charset='utf-8')

        with smtplib.SMTP('smtp.gmail.com', 587) as smtp:
            smtp.starttls()
            smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            smtp.send_message(message)

        return 'Email enviado com sucesso!'

    except Exception as e:
        return f'Erro: {str(e)}'