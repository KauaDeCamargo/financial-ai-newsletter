"""Newsletter validation and safe rendering helpers."""

from __future__ import annotations

import html
import re
from dataclasses import dataclass
from urllib.parse import urlparse


REQUIRED_SECTIONS = (
    "🚀 DESTAQUES DO DIA",
    "📈 MERCADO DE AÇÕES (IBOVESPA)",
    "🏠 MERCADO IMOBILIÁRIO",
    "💰 CÂMBIO E ECONOMIA",
    "🎯 OPORTUNIDADES DA SEMANA",
    "📊 DADOS IMPORTANTES",
)
PLACEHOLDER_PATTERN = re.compile(r"\[[A-ZÁÀÃÂÇÉÊÍÓÔÕÚÜ][A-ZÁÀÃÂÇÉÊÍÓÔÕÚÜ _-]*\]")
SOURCE_PATTERN = re.compile(r"Fonte:\s*([^\n<]+?)(?:\s*-\s*<https?://|\s*$)", re.IGNORECASE)
URL_PATTERN = re.compile(r'https?://[^\s<>"\']+', re.IGNORECASE)


@dataclass(frozen=True)
class ValidationResult:
    errors: tuple[str, ...]
    warnings: tuple[str, ...]

    @property
    def is_valid(self) -> bool:
        return not self.errors


def validate_newsletter(content: str, min_sources: int = 10) -> ValidationResult:
    """Perform deterministic checks before a newsletter can be dispatched.

    These checks do not claim that market facts are true; they ensure the model
    produced a complete, auditable draft for a human or a later fact-checker.
    """
    errors: list[str] = []
    warnings: list[str] = []
    normalized = content.strip()

    if not normalized:
        return ValidationResult(("A newsletter está vazia.",), ())
    if not normalized.startswith("📧 NEWSLETTER FINANCEIRO | Edição"):
        errors.append("O cabeçalho obrigatório da newsletter está ausente.")
    for section in REQUIRED_SECTIONS:
        if section not in normalized:
            errors.append(f"Seção obrigatória ausente: {section}")
    placeholders = PLACEHOLDER_PATTERN.findall(normalized)
    if placeholders:
        errors.append(f"Há placeholders não preenchidos: {', '.join(sorted(set(placeholders)))}")

    urls = URL_PATTERN.findall(normalized)
    invalid_urls = [url for url in urls if not urlparse(url).netloc]
    if invalid_urls:
        errors.append("Há links inválidos na newsletter.")
    if len(urls) < 10:
        errors.append("A newsletter precisa conter pelo menos 10 links de fontes.")

    sources = {source.strip().lower() for source in SOURCE_PATTERN.findall(normalized)}
    if len(sources) < min_sources:
        errors.append(f"São necessárias ao menos {min_sources} fontes distintas; encontradas: {len(sources)}.")

    for metric in ("Ibovespa:", "Dólar:"):
        if metric not in normalized:
            errors.append(f"Métrica obrigatória ausente: {metric}")
    if "ref.:" not in normalized and "referência:" not in normalized:
        warnings.append("Não foi encontrada uma referência de horário para as métricas.")
    if "Dado não disponível" in normalized:
        warnings.append("Há dados indisponíveis; revise o rascunho antes do envio.")
    return ValidationResult(tuple(errors), tuple(warnings))


def text_to_html(content: str) -> str:
    """Render plain-text content safely as readable HTML e-mail."""
    escaped = html.escape(content)
    return """<!doctype html>
<html lang=\"pt-BR\"><body style=\"font-family:Arial,sans-serif;line-height:1.5;white-space:pre-wrap;color:#1f2937\">%s</body></html>""" % escaped
