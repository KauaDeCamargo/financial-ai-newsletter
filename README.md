# Newsletter Financeiro AI

Gera uma newsletter financeira em português (Brasil) usando LangChain e Tavily. O envio é bloqueado por padrão: o rascunho precisa passar por validações locais e receber a opção explícita `--send`.

**Arquivos principais:**
- `agent.py` — cria e executa o agente que gera a newsletter (usa `prompts/newsletter.md`).
- `newsletter.py` — valida seções, placeholders, links e fontes antes do envio.
- `email_tool.py` — envia e-mails HTML/texto via SMTP com TLS e destinatários em BCC.
- `config.py` — carrega e valida as variáveis de ambiente.
- `prompts/newsletter.md` — prompt do sistema com o formato e regras da newsletter.
- `.env.example` — variáveis de ambiente necessárias para integração com APIs.
- `requirements.txt` — dependências do projeto (preencher conforme seu ambiente).

**Descrição rápida:**
O agente consulta fontes (via TavilySearch), gera uma newsletter no formato pronto para envio e, ao final, usa a função `send_email_tool` para enviar o conteúdo por e-mail.

**Requisitos**
- Python 3.10+ (recomendado)
- Conta/Chave da OpenAI (ou outro provedor configurado via LangChain)
- Credenciais de e-mail (SMTP) para envio

**Instalação (exemplo)**

No Windows PowerShell:

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
# ou, se preferir instalar manualmente:
pip install python-dotenv langchain openai
```


**Configuração (.env)**
Crie um arquivo `.env` (não comitar) com as variáveis necessárias. Exemplo mínimo baseado em `.env.example` e no uso do `email_tool.py`:

```
OPENAI_API_KEY=seu_openai_api_key_aqui
TAVILY_API_KEY=sua_tavily_api_key_aqui
EMAIL_ADDRESS=seu_email@gmail.com
EMAIL_PASSWORD=senha_de_app_ou_senha
RECIPIENTS=destinatario1@example.com,destinatario2@example.com
```

Observação: para Gmail é recomendável usar uma senha de app (App Password).

**Uso**
1. Ative o ambiente e instale dependências.
2. Preencha `.env` com as chaves/API e credenciais.
3. Gere e revise o rascunho (não envia e-mail):

```bash
python agent.py --output newsletter.md
```

4. Após revisar o rascunho e as fontes, envie para os destinatários de `RECIPIENTS`:

```bash
python agent.py --send
```

Para substituir a lista configurada pontualmente:

```bash
python agent.py --send --to destinatario@example.com
```

O envio só acontece se as verificações de formato passarem. Essas verificações não substituem uma revisão humana da precisão dos dados financeiros.

**Sobre o prompt**
O arquivo [prompts/newsletter.md](prompts/newsletter.md) define o formato obrigatório da newsletter (seções, estilo, validações e regras de citação). O agente foi configurado para gerar saída já pronta para envio.

**Segurança e boas práticas**
- Nunca comite o `.env` com chaves privadas.
- Verifique limites e custos da API usada (OpenAI/Tavily).
- Teste o envio em ambiente controlado antes de enviar para listas reais.

**Contribuições**
Melhorias sugeridas:
- Popular `requirements.txt` com as versões testadas.
- Adicionar testes unitários e de integração para envio de e-mail.
- Criar uma etapa de fact-check automatizado contra provedores de cotações.

---
Para detalhes do código, veja `agent.py` e `email_tool.py`.
