# Relatório de Execução — Projeto P0 (Sistemas Agentes)

* **Repositório:** [GABRIEL23BONIFACIO/softex-sistemas-agentes-p0](https://github.com)
* * **Vídeo de Demonstração:** [Assistir vídeo de demonstração (Google Drive)](https://drive.google.com/file/d/1rB2E0hZ_en7m9YL6R2ZusO4vj31dOnz6/view?usp=sharing)


---

## 1. Evolução por Nível

* **Nível Básico (`p0-basico`):** Construção do fluxo funcional mínimo em Python via terminal (`input`), integração com a API do Google Gemini utilizando a SDK oficial (`google-genai`), proteção da chave `GEMINI_API_KEY` em `.env` e declaração de dependências em `requirements.txt`.
* **Nível Intermediário (`p0-intermediario`):** Refatoração completa do `main.py` separando o fluxo em 6 funções com responsabilidades únicas (`carregar_configuracao`, `capturar_entrada`, `preparar_solicitacao`, `chamar_modelo`, `tratar_resposta` e `apresentar_resultado`), bloqueio de entradas vazias e tratamento granular de falhas de credencial, modelo indisponível, cota, rede e timeout.
* **Nível Avançado (`p0-avancado`):** Externalização dos parâmetros de geração (`GEMINI_MODEL`, `GEMINI_TEMPERATURE`, `GEMINI_MAX_OUTPUT_TOKENS`, `GEMINI_TIMEOUT_MS`) para o `.env`, adição de logs operacionais seguros (`logging`) sem dados sensíveis, criação da suíte de testes unitários locais (`test_extrator.py`) e validação completa em ambiente virtual limpo.

---

## 2. Decisões Principais

1. **Uso de LLM em vez de Expressões Regulares (Regex):**
   * **Alternativa considerada:** Criação de regras fixas com Regex para extrair número de pedido, cliente e transportadora.
   * **Justificativa:** Mensagens operacionais recebidas via WhatsApp e e-mail não possuem padrão fixo, contêm abreviações e variam na ordem das informações. O LLM interpreta o contexto sem quebrar diante de variações textuais.
2. **Escolha do modelo `gemini-3.5-flash-lite` com `temperature=0.1`:**
   * **Alternativa considerada:** Uso do `gemini-2.5-flash` com temperatura padrão (`1.0`).
   * **Justificativa:** O `gemini-3.5-flash-lite` apresentou disponibilidade imediata na camada gratuita do Google AI Studio com baixa latência, enquanto a temperatura `0.1` reduz a criatividade para manter a extração fiel aos dados originais.
3. **Externalização de parâmetros no `.env` e testes locais com `unittest`:**
   * **Alternativa considerada:** Manter parâmetros fixos no código e testar apenas com chamadas reais à API.
   * **Justificativa:** Permitir ajustar tokens, modelo e timeout sem editar o código-fonte aumenta a segurança operacional, e o uso de mocks no `unittest` valida a lógica local sem consumir cota gratuita da API.

---

## 3. Testes e Resultados

| Teste | Entrada ou Situação | Resultado Esperado | Resultado Obtido |
| :--- | :--- | :--- | :--- |
| **Sucesso 1 (Real - Completo)** | Mensagem com pedido `45892`, cliente `AgroSul`, transportadora `TransRápido` e urgência de almoço. | Extração estruturada nos 5 tópicos com urgência classificada como Alta. | **Aprovado.** Todos os campos extraídos corretamente em ~1,2s. |
| **Sucesso 2 (Real - Parcial)** | Mensagem solicitando embarque sem informar número de NF ou transportadora. | Preencher os campos ausentes com `"Não identificado"` sem inventar dados. | **Aprovado.** Campos ausentes marcados como `"Não identificado"`. |
| **Falha 1 (Real - Entrada Vazia)** | Pressionar `Enter` ou enviar apenas espaços em branco no terminal. | Bloquear envio à API e exibir aviso claro de validação. | **Aprovado.** Encerrado com `[Aviso de Validação]` antes de chamar o LLM. |
| **Falha 2 (Real - Credencial Ausente)** | Executar aplicação sem `.env` ou com `GEMINI_API_KEY=sua_chave_aqui`. | Interromper execução na inicialização sem expor segredos. | **Aprovado.** Bloqueado preventivamente em `carregar_configuracao()`. |
| **Falha 3 (Real - Credencial Inválida)** | Executar com chave fictícia (`AIzaSyInvalidKey123`). | Capturar erro de autenticação e exibir orientação amigável. | **Aprovado.** Exibida mensagem de credencial inválida sem stack trace. |
| **Falha 4 (Simulado - Timeout/Rede)** | Simulação de `TimeoutError` e resposta vazia via `test_extrator.py`. | Capturar exceção/resposta inválida e encerrar de forma controlada. | **Aprovado.** 5 testes unitários executados com sucesso (`OK`). |

---

## 4. Falhas e Limitações

* **O que aconteceu:** Durante os primeiros testes reais de integração, a chamada ao modelo `gemini-2.5-flash` falhou com erro `404 NOT_FOUND` (modelo indisponível para a chave/região utilizada).
* **Como foi identificado:** A falha foi capturada pela exceção `google.genai.errors.APIError` durante a execução no terminal.
* **Como foi tratado:** O modelo padrão foi atualizado para `gemini-3.5-flash-lite` e o nome do modelo foi transformado na variável de ambiente `GEMINI_MODEL`, permitindo troca imediata caso outro modelo sofra descontinuação.
* **Limitação que permanece:** A aplicação depende de conexão ativa com a internet e está sujeita aos limites de requisições por minuto (cota gratuita) do Google AI Studio; em caso de sobrecarga (`429`), o programa informa o usuário para aguardar antes de reenviar.

---

## 5. Uso de IA no Desenvolvimento

* **Ferramenta utilizada:** Google Gemini.
* **Tarefa delegada:** Apoio na estruturação incremental do projeto (Básico, Intermediário e Avançado), refatoração modular das 6 funções, criação da suíte de testes unitários com `unittest` e revisão da documentação (`README.md` e `RELATORIO_EXECUCAO.md`).
* **Resultado aproveitado:** Estrutura de tratamento de exceções da SDK `google-genai`, configuração de logs sem dados sensíveis e organização dos arquivos de documentação.
* **Correções e alterações realizadas:** Ajuste do modelo sugerido inicialmente (`gemini-2.5-flash` -> `gemini-3.5-flash-lite`) após validação real de erro `404`, adaptação do prompt para o domínio de expedição logística e correção do comando `git clone` no guia de execução.
* **Forma de verificação:** Execução local de todos os cenários reais no terminal, execução da suíte `python -m unittest discover -v` e validação completa em um ambiente virtual isolado (`.venv_limpo`).

---

## 6. Reflexão Final

* **Principal aprendizado:** Compreender que construir uma aplicação confiável com LLMs vai muito além do prompt — exige isolamento de credenciais, validação rigorosa da entrada e da saída, tratamento de falhas de rede/API e documentação reprodutível.
* **Competência mais desenvolvida:** Organização modular de código em Python aliada ao fluxo profissional de versionamento com Git (branches, commits semânticos, pull requests e tags de entrega).
* **Aspecto a ser aprimorado:** Evoluir a saída textual para um formato estruturado validado por esquema (como JSON Schema com Pydantic) e integrar a leitura automática de arquivos ou filas de mensagens para uso contínuo na operação.
