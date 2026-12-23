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

## Testes Realizados (Sucesso e Falha)

### 1. Cenário de Sucesso (Entrada Válida)
- **Entrada:** *"Bom dia pessoal, o motorista da TransRápido já encostou na doca 2 pra carregar o pedido 45892 da AgroSul. Precisamos liberar a nota fiscal urgente antes do almoço senão perde a janela de entrega!"*
- **Resultado Obtido:**
  - **Número do Pedido / NF:** 45892
  - **Cliente / Destinatário:** AgroSul
  - **Transportadora / Veículo:** TransRápido (doca 2)
  - **Nível de Urgência:** Alta — Risco de perder janela.
  - **Resumo da ação necessária:** Emitir e liberar a nota fiscal urgentemente antes do almoço.

### 2. Cenários de Falha Testados
- **Chave de API ausente ou padrão (`.env` não configurado):** A função `configurar_cliente()` intercepta o problema antes da chamada de rede e exibe `[Erro de Configuração]: Chave GEMINI_API_KEY não configurada...`, encerrando o programa com segurança (`sys.exit(1)`).
- **Modelo indisponível / Erro de API (`404 NOT_FOUND`):** Durante os testes iniciais com `gemini-2.5-flash`, a aplicação capturou a exceção `errors.APIError` sem quebrar o programa, exibindo `[Erro na API do Gemini]: Falha na comunicação...`, o que orientou a atualização para o modelo `gemini-3.5-flash-lite`.
- **Entrada vazia:** A função `extrair_dados_expedicao()` valida strings vazias ou compostas apenas por espaços, levantando `ValueError` tratado na interface.

## Principais Decisões Técnicas
- **Escolha do Problema:** Baseado em uma dor real da rotina de expedição industrial, onde mensagens curtas e não padronizadas exigem triagem rápida para evitar atrasos em docas e janelas de entrega.
- **SDK Oficial (`google-genai`):** Optou-se pelo SDK oficial do Google em vez de frameworks pesados (como LangChain) para manter o código enxuto, transparente e fácil de auditar no nível P0.
- **Modelo `gemini-3.5-flash-lite`:** Escolhido por oferecer baixa latência, suporte gratuito via Google AI Studio e alta precisão em tarefas de extração estruturada de texto.
- **Segurança e Isolamento:** Uso de `.venv` para reprodutibilidade de pacotes e `python-dotenv` aliado ao `.gitignore` para impedir o vazamento da chave de API no repositório público.

## Declaração de Uso de Ferramentas de IA
Durante o desenvolvimento deste projeto, utilizei um assistente de IA (Gemini) como apoio para:
- Estruturar o plano de entrega e revisar os requisitos do edital;
- Gerar a estrutura inicial do código Python e refinar o tratamento de exceções da SDK `google-genai`;
- Revisar a documentação técnica (`README.md`) e o fluxo de versionamento com Git/GitHub.

Todo o código foi executado, testado localmente (incluindo depuração de erro 404 da API e validação de credenciais) e validado por mim antes do envio.
