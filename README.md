# P0 — Primeiro Fluxo com LLM: Extrator de Solicitações de Expedição
**Vídeo de Demonstração:** [Assistir vídeo de demonstração (Google Drive)](https://drive.google.com/file/d/1rB2E0hZ_en7m9YL6R2ZusO4vj31dOnz6/view?usp=sharing)

Projeto desenvolvido para a trilha **Sistemas Agentes (SOFTEX / Trends IA)**.

## Definição do Problema

Uma pessoa que realiza **triagem e faturamento na expedição logística** precisa transformar **mensagens informais e não padronizadas recebidas por e-mail ou WhatsApp** em **uma ficha estruturada contendo pedido/NF, cliente, transportadora, nível de urgência e resumo da ação**, porque atualmente enfrenta **risco de atrasos no embarque e erros de digitação ao interpretar textos corridos sob pressão operacional**.

## Decisões de Projeto e Escopo

1. **Público com a necessidade:** Analistas e operadores de expedição/faturamento que recebem solicitações urgentes fora de padrão e precisam agir rapidamente sem erro de digitação.
2. **Entrada da aplicação:** Texto curto e não estruturado em linguagem natural informado via terminal (`input`).
3. **Saída da aplicação:** Lista textual padronizada contendo Número do Pedido/NF, Cliente/Destinatário, Transportadora/Veículo, Nível de Urgência (com justificativa curta) e Resumo da Ação Necessária.
4. **Por que um LLM é adequado:** Mensagens humanas variam na forma de escrita, abreviações e ordem das informações; um LLM interpreta o contexto sem depender de regras rígidas de expressão regular (Regex).
5. **Interface de acesso ao LLM:** Uso programático via SDK oficial do Google (`google-genai`) comunicando-se com a API REST do Google Gemini (`gemini-3.5-flash-lite`), escolhido como provedor gratuito via Google AI Studio com chave protegida em `.env`.
6. **Parametrização externa (sem alterar o código):** Todos os parâmetros de geração (`GEMINI_MODEL`, `GEMINI_TEMPERATURE`, `GEMINI_MAX_OUTPUT_TOKENS` e `GEMINI_TIMEOUT_MS`) são carregados externamente via variáveis de ambiente, permitindo ajustar comportamento e limite de tokens sem modificar o núcleo da aplicação.
7. **Registros (Logs) seguros:** Uso do módulo nativo `logging` registrando apenas eventos operacionais, tamanho da entrada em caracteres, tempo de resposta e códigos de erro — sem armazenar chaves, tokens, credenciais ou o conteúdo textual das mensagens.

## Arquitetura e Separação de Responsabilidades

O código em `main.py` foi modularizado em seis responsabilidades distintas:

1. `carregar_configuracao()`: Lê o `.env`, valida credenciais e parâmetros numéricos externos e inicializa o cliente HTTP com timeout configurável.
2. `capturar_entrada()`: Lê a mensagem via terminal e impede entradas vazias ou compostas apenas por espaços.
3. `preparar_solicitacao()`: Constrói o prompt estruturado e aplica `temperature` e `max_output_tokens` vindos da configuração.
4. `chamar_modelo()`: Executa a requisição ao Gemini, mede a latência e traduz falhas técnicas (`401/403`, `404/503`, `429`, rede e `timeout`) em mensagens compreensíveis.
5. `tratar_resposta()`: Verifica se a resposta não veio vazia e se respeita os campos esperados da triagem.
6. `apresentar_resultado()`: Exibe a saída validada de forma limpa no terminal.

## Limitações e Falhas Conhecidas

* **Dependência de cota gratuita e disponibilidade externa:** Como a aplicação utiliza a camada gratuita da API do Google Gemini, picos de uso podem resultar em erro `429` (limite de requisições) ou `503` (indisponibilidade temporária), tratados com encerramento controlado.
* **Indisponibilidade de versões de modelo:** Durante o desenvolvimento inicial, o modelo `gemini-2.5-flash` retornou erro `404 NOT_FOUND` no ambiente de teste, exigindo a migração para `gemini-3.5-flash-lite` e a externalização do nome do modelo no `.env`.
* **Mensagens sem identificadores mínimos:** Caso a mensagem recebida omita totalmente os dados operacionais (ex.: *"libera aquele caminhão lá"*), o modelo preencherá os campos ausentes como `"Não identificado"` para evitar alucinação.

## Ambiente e Versões Utilizadas

* **Linguagem:** Python `3.12+` (testado em Python 3.12)
* **Bibliotecas principais (`requirements.txt`):**
  * `google-genai >= 1.0.0` (SDK oficial para integração com a API Gemini)
  * `python-dotenv >= 1.0.0` (carregamento de variáveis de ambiente via `.env`)
  * `unittest` (biblioteca padrão do Python utilizada nos testes automatizados locais)

## Estrutura do Projeto

* `main.py`: Código principal da aplicação Python com fluxo modularizado e logs seguros.
* `test_extrator.py`: Suíte de testes unitários locais executados sem chamada real à API.
* `requirements.txt`: Dependências do projeto.
* `.env.example`: Modelo de configuração da chave de API e parâmetros do modelo.
* `.gitignore`: Protege `.env`, ambientes virtuais e arquivos temporários contra versionamento.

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

4. **Configure a chave de API e os parâmetros:**
   * Gere uma chave gratuita no [Google AI Studio](https://aistudio.google.com/ "Google AI Studio").
   * Copie `.env.example` para `.env` e preencha sua chave:
     ```env
     GEMINI_API_KEY=sua_chave_aqui
     GEMINI_MODEL=gemini-3.5-flash-lite
     GEMINI_TEMPERATURE=0.1
     GEMINI_MAX_OUTPUT_TOKENS=300
     GEMINI_TIMEOUT_MS=15000
     ```

5. **Execute os testes unitários locais (sem gastar cota de API):**
   ```bash
   python -m unittest discover -v
   ```

6. **Execute a aplicação:**
   ```bash
   python main.py
   ```

## Exemplos de Entrada e Saída

**Entrada (via terminal):**
> Pessoal, favor priorizar o pedido 45892 do cliente AgroSul, o caminhão da TransRápido já encostou na doca e precisa sair antes do almoço!

**Saída esperada:**
```text
--- Resultado da Triagem ---
- Número do Pedido/NF: 45892
- Cliente/Destinatário: AgroSul
- Transportadora/Veículo: TransRápido (caminhão na doca)
- Nível de Urgência: Alta (veículo aguardando na doca com janela limite antes do almoço)
- Resumo da Ação Necessária: Priorizar separação e faturamento do pedido 45892 para embarque imediato na TransRápido.
----------------------------
```

## Estratégia de Testes (Reais vs. Simulados)

* **Testes Reais (executados contra a API do Google Gemini):**
  * *Sucesso 1 (mensagem completa):* Solicitação com pedido `45892`, cliente `AgroSul`, transportadora `TransRápido` e urgência de janela de almoço.
  * *Sucesso 2 (dados parciais):* Mensagem sem número de NF informada, validando o preenchimento padrão `"Não identificado"`.
  * *Falha 1 (credencial ausente):* Execução sem `GEMINI_API_KEY` configurada no `.env`, validando bloqueio preventivo.
  * *Falha 2 (credencial inválida):* Execução com chave fictícia (`AIzaSyInvalidKey123`), validando a captura de erro de autenticação (`400/401/403`).
  * *Falha 3 (modelo indisponível):* Configuração de modelo inválido (`gemini-2.5-flash` / `modelo-inexistente`), validando a captura de `APIError` (`404`).
* **Testes Simulados (executados localmente via `test_extrator.py` sem chamada à API):**
  * Bloqueio de entrada vazia ou apenas com espaços (`capturar_entrada`).
  * Aplicação correta de parâmetros externos (`temperature` e `max_output_tokens`) em `preparar_solicitacao`.
  * Validação de resposta simulada válida e rejeição de resposta vazia ou fora de formato (`tratar_resposta`).
  * Simulação de erro de `TimeoutError` na chamada ao modelo (`chamar_modelo`), garantindo encerramento controlado sem *stack trace*.

## Validação em Ambiente Limpo

A entrega final foi validada em um ambiente virtual isolado e recém-criado (`.venv_limpo`), seguindo exclusivamente os passos descritos na seção **Como Executar** deste documento:
1. Criação de ambiente virtual limpo e instalação via `pip install -r requirements.txt`.
2. Execução da suíte `python -m unittest discover -v` (todos os testes locais aprovados).
3. Execução real de `python main.py` com credencial válida e com credencial inválida.
* **Ajuste identificado na validação:** Corrigido o comando `git clone` na documentação para apontar diretamente para a URL completa do repositório (`GABRIEL23BONIFACIO/softex-sistemas-agentes-p0.git`).

## Declaração de Uso de Ferramentas de IA

Durante o desenvolvimento, utilizei o assistente de IA Gemini para apoiar o planejamento dos marcos do P0, a refatoração modular do código Python com a SDK `google-genai`, a criação dos testes unitários e a revisão da documentação no `README.md`. Todas as execuções, testes reais e simulados e validações de versionamento foram realizados localmente por mim.
