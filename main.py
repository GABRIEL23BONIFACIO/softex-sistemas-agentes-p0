import logging
import os
import sys
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import APIError

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("extrator_expedicao")

MODELO_PADRAO = "gemini-3.5-flash-lite"


def carregar_configuracao() -> tuple[genai.Client, dict]:
    """1. Carregamento da configuração e validação das credenciais."""
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if not api_key or api_key in ("sua_chave_aqui", "sua_chave_api_do_gemini_aqui"):
        raise ValueError(
            "Credencial ausente ou não configurada. "
            "Defina uma GEMINI_API_KEY válida no arquivo .env."
        )

    try:
        parametros = {
            "model": os.getenv("GEMINI_MODEL", MODELO_PADRAO).strip() or MODELO_PADRAO,
            "temperature": float(os.getenv("GEMINI_TEMPERATURE", "0.1")),
            "max_output_tokens": int(os.getenv("GEMINI_MAX_OUTPUT_TOKENS", "300")),
            "timeout_ms": int(os.getenv("GEMINI_TIMEOUT_MS", "15000")),
        }
    except ValueError as e:
        raise ValueError(
            "Parâmetros numéricos inválidos no arquivo .env "
            "(verifique TEMPERATURE, MAX_OUTPUT_TOKENS ou TIMEOUT_MS)."
        ) from e

    if not (0.0 <= parametros["temperature"] <= 2.0):
        raise ValueError("GEMINI_TEMPERATURE deve estar entre 0.0 e 2.0.")

    if parametros["max_output_tokens"] <= 0:
        raise ValueError("GEMINI_MAX_OUTPUT_TOKENS deve ser maior que zero.")

    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(timeout=parametros["timeout_ms"]),
    )
    logger.info(
        "Configuração carregada | modelo=%s | temperature=%.2f | max_tokens=%d",
        parametros["model"],
        parametros["temperature"],
        parametros["max_output_tokens"],
    )
    return client, parametros


def capturar_entrada(texto_forcado: str | None = None) -> str:
    """2. Captura da entrada via terminal e bloqueio de textos vazios."""
    if texto_forcado is None:
        print("\n=== Extrator de Solicitações de Expedição ===")
        print("Cole a mensagem informal (e-mail/WhatsApp) e pressione Enter:")
        texto = input("> ").strip()
    else:
        texto = texto_forcado.strip()

    if not texto:
        raise ValueError(
            "Entrada vazia detectada. Informe um texto com dados da solicitação para processar."
        )

    logger.info("Entrada validada com sucesso (tamanho=%d caracteres).", len(texto))
    return texto


def preparar_solicitacao(
    texto_usuario: str, parametros: dict
) -> tuple[str, types.GenerateContentConfig]:
    """3. Preparação da solicitação (prompt estruturado e parâmetros)."""
    prompt = (
        "Você é um assistente de triagem logística. Extraia as informações da mensagem abaixo "
        "e responda EXATAMENTE no formato de tópicos abaixo. Se algum dado não constar no texto, "
        "preencha com 'Não identificado'.\n\n"
        "Formato obrigatório:\n"
        "- Número do Pedido/NF:\n"
        "- Cliente/Destinatário:\n"
        "- Transportadora/Veículo:\n"
        "- Nível de Urgência:\n"
        "- Resumo da Ação Necessária:\n\n"
        f"Mensagem recebida:\n{texto_usuario}"
    )

    config = types.GenerateContentConfig(
        temperature=parametros["temperature"],
        max_output_tokens=parametros["max_output_tokens"],
    )
    return prompt, config


def chamar_modelo(
    client: genai.Client,
    modelo: str,
    prompt: str,
    config: types.GenerateContentConfig,
):
    """4. Chamada ao modelo com medição de latência e tratamento de erros."""
    inicio = time.perf_counter()
    logger.info("Enviando solicitação ao modelo '%s'...", modelo)

    try:
        resposta = client.models.generate_content(
            model=modelo,
            contents=prompt,
            config=config,
        )
        duracao = time.perf_counter() - inicio
        logger.info("Resposta recebida com sucesso em %.2fs.", duracao)
        return resposta

    except APIError as e:
        codigo = getattr(e, "code", None)
        mensagem_api = str(e).lower()
        logger.error("Falha de API retornada pelo provedor (código=%s).", codigo)

        if codigo in (400, 401, 403) and (
            "api key" in mensagem_api or "permission" in mensagem_api or codigo in (401, 403)
        ):
            raise RuntimeError(
                "Credencial inválida ou sem permissão de acesso. "
                "Verifique se a chave GEMINI_API_KEY no arquivo .env está correta e ativa."
            ) from e

        if codigo in (404, 503) or "unavailable" in mensagem_api or "not found" in mensagem_api:
            raise RuntimeError(
                f"O modelo '{modelo}' está indisponível no momento ou não foi encontrado."
            ) from e

        if codigo == 429 or "quota" in mensagem_api or "resource_exhausted" in mensagem_api:
            raise RuntimeError(
                "Limite de requisições (cota) da API atingido. Aguarde antes de tentar novamente."
            ) from e

        raise RuntimeError(
            f"Falha na comunicação com o serviço do LLM (código {codigo})."
        ) from e

    except TimeoutError as e:
        logger.error("Timeout na comunicação com o modelo.")
        raise RuntimeError(
            "Tempo limite (timeout) excedido ao aguardar resposta do servidor."
        ) from e

    except ConnectionError as e:
        logger.error("Erro de rede ao tentar conectar ao serviço.")
        raise RuntimeError(
            "Falha de conexão com a internet. Não foi possível alcançar o serviço do LLM."
        ) from e

    except Exception as e:
        logger.error("Exceção não esperada durante chamada ao LLM (%s).", type(e).__name__)
        if "timeout" in str(e).lower() or "timed out" in str(e).lower():
            raise RuntimeError(
                "Tempo limite (timeout) excedido ao aguardar resposta do servidor."
            ) from e
        raise RuntimeError(
            "Erro inesperado de comunicação durante a chamada ao modelo."
        ) from e


def tratar_resposta(response) -> str:
    """5. Tratamento e validação estrutural da resposta."""
    if response is None or not getattr(response, "text", None):
        raise ValueError(
            "O modelo retornou uma resposta vazia. Nenhuma informação pôde ser extraída."
        )

    texto_limpo = response.text.strip()
    if not texto_limpo:
        raise ValueError("A resposta recebida contém apenas espaços em branco.")

    campos_esperados = ["Pedido", "Cliente", "Transportadora", "Urgência", "Ação"]
    if not any(campo.lower() in texto_limpo.lower() for campo in campos_esperados):
        raise ValueError(
            "O modelo retornou uma resposta em formato inesperado, fora do padrão de triagem."
        )

    logger.info("Resposta validada com sucesso.")
    return texto_limpo


def apresentar_resultado(resultado_formatado: str) -> None:
    """6. Apresentação final do resultado no terminal."""
    print("\n--- Resultado da Triagem ---")
    print(resultado_formatado)
    print("----------------------------\n")


def main() -> None:
    try:
        client, parametros = carregar_configuracao()
        entrada = capturar_entrada()
        prompt, config = preparar_solicitacao(entrada, parametros)

        resposta_bruta = chamar_modelo(client, parametros["model"], prompt, config)
        resultado_validado = tratar_resposta(resposta_bruta)
        apresentar_resultado(resultado_validado)

    except ValueError as e:
        logger.warning("Execução interrompida por validação: %s", e)
        print(f"\n[Aviso de Validação] {e}\n")
        sys.exit(1)
    except RuntimeError as e:
        logger.warning("Execução interrompida por falha de serviço: %s", e)
        print(f"\n[Erro de Serviço] {e}\n")
        sys.exit(1)
    except KeyboardInterrupt:
        logger.info("Execução cancelada pelo usuário.")
        print("\n\nOperação cancelada pelo usuário.\n")
        sys.exit(0)
    except Exception as e:
        logger.critical("Erro interno não tratado (%s).", type(e).__name__)
        print("\n[Erro Inesperado] Ocorreu uma falha interna não prevista. Encerrando com segurança.\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
