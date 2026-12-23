# P0 — Primeiro Fluxo com LLM: Extrator de Solicitações de Expedição

Projeto desenvolvido para a trilha **Sistemas Agentes (SOFTEX / Trends IA)**.

## Problema Resolvido
Extrair dados estruturados (número do pedido, cliente, transportadora, nível de urgência e ação necessária) a partir de mensagens informais de e-mail ou WhatsApp recebidas na rotina de expedição logística.

## Estrutura do Projeto
- `main.py`: Aplicação principal em Python com validação de entrada, prompt estruturado e tratamento de exceções da API.
- `requirements.txt`: Dependências do projeto (`google-genai` e `python-dotenv`).
- `.env.example`: Modelo de configuração das variáveis de ambiente.
- `.gitignore`: Proteção para evitar o versionamento de credenciais (`.env`) e ambiente virtual (`.venv`).

## Como Executar (Reproduzibilidade)

1. **Clone o repositório:**
   ```bash
   git clone https://github.com
   cd softex-sistemas-agentes-p0
   ```

2. **Crie e ative o ambiente virtual:**
   ```bash
   python -m venv .venv
   # No Windows:
   .venv\Scripts\activate
   # No Linux/Mac:
   source .venv/bin/activate
   ```

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure a chave de API:**
   - Crie uma chave gratuita no [Google AI Studio](https://aistudio.google.com/).
   - Copie o arquivo `.env.example` para `.env` e adicione sua chave:
     ```env
     GEMINI_API_KEY=sua_chave_aqui
     ```

5. **Execute a aplicação:**
   ```bash
   python main.py
   ```
   *(Digite a mensagem desejada ou pressione **Enter** para rodar com o exemplo embutido).*

## Exemplo de Execução

**Entrada:**
> "Bom dia pessoal, o motorista da TransRápido já encostou na doca 2 pra carregar o pedido 45892 da AgroSul. Precisamos liberar a nota fiscal urgente antes do almoço senão perde a janela de entrega!"

**Saída Gerada:**
- **Número do Pedido / NF:** 45892
- **Cliente / Destinatário:** AgroSul
- **Transportadora / Veículo:** TransRápido (doca 2)
- **Nível de Urgência:** Alta — Risco de perder janela.
- **Resumo da ação necessária:** Emitir e liberar a nota fiscal urgentemente antes do almoço.
# softex-sistemas-agentes-p0