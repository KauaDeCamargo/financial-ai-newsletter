from newsletter import text_to_html, validate_newsletter


def valid_newsletter() -> str:
    links = "\n".join(
        f"• Notícia {number} - Fonte: Fonte {number} - <https://example{number}.com/noticia>"
        for number in range(1, 11)
    )
    return f"""📧 NEWSLETTER FINANCEIRO | Edição 11/08/2026
🚀 DESTAQUES DO DIA
📈 MERCADO DE AÇÕES (IBOVESPA)
🏠 MERCADO IMOBILIÁRIO
💰 CÂMBIO E ECONOMIA
🎯 OPORTUNIDADES DA SEMANA
📊 DADOS IMPORTANTES
• Ibovespa: 100.000 pontos (+1,00%) — ref.: 17:00 BRT — Fonte: Fonte 1
• Dólar: R$ 5,00 (-1,00%) — ref.: 17:00 BRT — Fonte: Fonte 2
{links}"""


def test_valid_newsletter_passes():
    assert validate_newsletter(valid_newsletter()).is_valid


def test_placeholder_blocks_dispatch():
    result = validate_newsletter(valid_newsletter().replace("11/08/2026", "[DATA]"))
    assert not result.is_valid
    assert "placeholders" in result.errors[0].lower()


def test_html_escapes_content():
    assert "&lt;script&gt;" in text_to_html("<script>alert(1)</script>")
