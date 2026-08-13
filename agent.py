"""Generate, validate and optionally deliver the financial newsletter."""

from __future__ import annotations

import argparse
import logging
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_tavily import TavilySearch

from config import load_settings
from email_tool import send_email
from newsletter import validate_newsletter

LOG = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parent
TIMEZONE = ZoneInfo("America/Fortaleza")


def build_agent():
    prompt = (ROOT / "prompts" / "newsletter.md").read_text(encoding="utf-8")
    return create_agent(
        model=init_chat_model("openai:gpt-4.1-mini"),
        tools=[TavilySearch()],
        system_prompt=prompt,
    )


def generate_newsletter() -> str:
    """Ask the research agent for a draft. This function never sends e-mail."""
    result = build_agent().invoke(
        {"messages": [{"role": "user", "content": "Pesquise e gere a edição de hoje."}]}
    )
    return str(result["messages"][-1].content).strip()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Gera newsletter financeira com validação local.")
    parser.add_argument("--send", action="store_true", help="Envia somente após a validação passar.")
    parser.add_argument("--to", help="Destinatários separados por vírgula. Sobrescreve RECIPIENTS.")
    parser.add_argument("--output", type=Path, help="Arquivo opcional para salvar o rascunho.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    load_settings()
    newsletter = generate_newsletter()
    if args.output:
        args.output.write_text(newsletter + "\n", encoding="utf-8")
        LOG.info("Rascunho salvo em %s", args.output)

    validation = validate_newsletter(newsletter)
    print(newsletter)
    for warning in validation.warnings:
        LOG.warning(warning)
    if not validation.is_valid:
        for error in validation.errors:
            LOG.error(error)
        LOG.error("Envio bloqueado: o rascunho não passou na validação.")
        return 2
    if not args.send:
        LOG.info("Rascunho validado. Use --send para efetuar o envio.")
        return 0

    settings = load_settings(require_ai_keys=False)
    recipients = tuple(item.strip() for item in args.to.split(",")) if args.to else settings.recipients
    subject = f"Newsletter Financeiro AI - {datetime.now(TIMEZONE):%d/%m/%Y}"
    try:
        send_email(subject, newsletter, recipients)
    except (OSError, ValueError, RuntimeError) as error:
        LOG.exception("Falha no envio: %s", error)
        return 1
    LOG.info("Newsletter enviada para %d destinatário(s).", len(recipients))
    return 0


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    raise SystemExit(main())
