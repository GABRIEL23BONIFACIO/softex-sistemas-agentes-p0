# P0 — Primeiro Fluxo com LLM: Extrator de Solicitações de Expedição

Projeto desenvolvido para a trilha **Sistemas Agentes (SOFTEX / Trends IA)**.

## Decisões de Projeto e Escopo

1. **Problema resolvido:** Triagem e extração estruturada de informações operacionais a partir de mensagens informais de e-mail ou WhatsApp na rotina de expedição logística.
2. **Público com a necessidade:** Analistas e operadores de expedição/faturamento que recebem solicitações urgentes fora de padrão e precisam agir rapidamente sem erro de digitação.
3. **Entrada da aplicação:** Texto curto e não estruturado em linguagem natural informado via terminal (`input`) ou exemplo padrão embutido.
4. **Saída da aplicação:** Lista textual padronizada contendo Número do Pedido/NF, Cliente/Destinatário, Transportadora/Veículo, Nível de Urgência (com justificativa curta) e Resumo da Ação Necessária.
5. **Por que um LLM é adequado:** Mensagens humanas variam na forma de escrita, abreviações e ordem das informações; um LLM interpreta o contexto sem depender de regras rígidas de expressão regular (Regex).
6. **Interface de acesso ao LLM:** Uso programático via SDK oficial do Google (`google-genai`) comunicando-se com a API REST do Google Gemini (`gemini-3.5-flash-lite`), escolhido como provedor gratuito via Google AI Studio com chave protegida em `.env`.
7. **Parâmetros configurados:**
   - `model="gemini-3.5-flash-lite"`: baixa latência e alta precisão para extração de texto.
   - `temperature=0.1`: reduz aleatoriedade para garantir respostas consistentes e fiéis ao texto original.
   - `max_output_tokens=300`: limita o tamanho da resposta ao necessário para manter objetividade e controle de consumo.
8. **Organização do código:** Modularização em `main.py` com três responsabilidades claras: `configurar_cliente()` (credenciais), `extrair_dados_expedicao()` (prompt e chamada ao LLM) e `main()` (fluxo de entrada, saída e tratamento de erros).
9. **Erros com tratamento específico:**
   - `ValueError` na configuração: ausência ou valor padrão da variável `GEMINI_API_KEY` (encerra via `sys.exit(1)`).
   - `ValueError` na entrada: texto vazio ou apenas espaços em branco.
   - `google.genai.errors.APIError`: falhas de rede, cota, autenticação ou modelo indisponível na API.
   - `Exception`: captura segura de falhas imprevistas sem exibir stack traces brutos ao usuário.
10. **Casos utilizados nos testes:**
    - *Sucesso 1 (mensagem completa):* Solicitação com pedido `45892`, cliente `AgroSul`, transportadora `TransRápido` e urgência de janela de almoço.
    - *Sucesso 2 (dados parciais):* Mensagem sem número de NF informada, validando o preenchimento padrão `"Não identificado"`.
    - *Falha 1 (credencial ausente):* Execução sem `.env` configurado, validando bloqueio preventivo.
    - *Falha 2 (modelo inválido/indisponível):* Teste realizado inicialmente com `gemini-2.5-flash` (erro `404 NOT_FOUND`), validando a captura de `APIError` e motivando a migração para `gemini-3.5-flash-lite`.

## Estrutura do Projeto
- `main.py`: Código principal da aplicação Python.
- `requirements.txt`: Dependências (`google-genai` e `python-dotenv`).
- `.env.example`: Modelo de configuração da chave de API.
- `.gitignore`: Protege `.env` e `.venv` contra versionamento indevido.

## Como Executar (Reproduzibilidade)

1. **Clone o repositório:**
   ```bash
   git clone https://github.com
   cd softex-sistemas-agentes-p0
   ```

2. **Crie e ative o ambiente virtual:**
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # Linux/Mac:
   source .venv/bin/activate
   ```

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure a chave de API:**
   - Gere uma chave gratuita no [Google AI Studio](https://aistudio.google.com/ "Google AI Studio").
   - Copie `.env.example` para `.env` e preencha sua chave:
     ```env
     GEMINI_API_KEY=sua_chave_aqui
     ```

5. **Execute a aplicação:**
   ```bash
   python main.py
   ```

## Declaração de Uso de Ferramentas de IA
Durante o desenvolvimento, utilizei o assistente de IA Gemini para apoiar o planejamento dos marcos do P0, a estruturação do código Python com a SDK `google-genai` e a revisão da documentação no `README.md`. Todas as execuções, testes de sucesso e falha e validações de versionamento foram realizados localmente por mim.
