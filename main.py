import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

load_dotenv()

def configurar_cliente() -> genai.Client:
    """Valida a chave de API no ambiente e inicializa o cliente Gemini."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "sua_chave_api_do_gemini_aqui":
        raise ValueError(
            "Chave GEMINI_API_KEY não configurada. "
            "Verifique o arquivo .env e insira sua chave."
        )
    return genai.Client(api_key=api_key)

def extrair_dados_expedicao(cliente: genai.Client, mensagem: str) -> str:
    """Envia a mensagem ao LLM com parâmetros configurados e extrai dados."""
    if not mensagem or not mensagem.strip():
        raise ValueError("A mensagem de entrada não pode estar vazia.")

    prompt = f"""
    Você é um assistente de triagem logística.
    Analise a mensagem informal abaixo e extraia as seguintes informações em formato de lista clara:
    - Número do Pedido / NF (se não houver, informe "Não identificado")
    - Cliente / Destinatário
    - Transportadora / Veículo
    - Nível de Urgência (Baixa, Média ou Alta — justifique em 5 palavras)
    - Resumo da ação necessária (1 frase curta)

    Mensagem:
    \"\"\"{mensagem}\"\"\"
    """

    configuracao = types.GenerateContentConfig(
        temperature=0.1,
        max_output_tokens=300,
    )

    resposta = cliente.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=configuracao,
    )
    return resposta.text

def main():
    print("=== Extrator Inteligente de Solicitações de Expedição (P0) ===\n")

    try:
        cliente = configurar_cliente()
    except ValueError as erro:
        print(f"[Erro de Configuração]: {erro}")
        sys.exit(1)

    print("Cole a mensagem recebida (ou pressione Enter para usar um exemplo de teste):")
    entrada = input("> ").strip()

    if not entrada:
        entrada = (
            "Bom dia pessoal, o motorista da TransRápido já encostou na doca 2 "
            "pra carregar o pedido 45892 da AgroSul. Precisamos liberar a nota "
            "fiscal urgente antes do almoço senão perde a janela de entrega!"
        )
        print(f"\n[Usando mensagem de exemplo]:\n{entrada}\n")

    print("Processando com LLM...\n")

    try:
        resultado = extrair_dados_expedicao(cliente, entrada)
        print("--- Resultado Estruturado ---")
        print(resultado)
    except ValueError as erro_validacao:
        print(f"[Erro de Entrada]: {erro_validacao}")
    except errors.APIError as erro_api:
        print(f"[Erro na API do Gemini]: Falha na comunicação ({erro_api}).")
    except Exception as erro_geral:
        print(f"[Erro Inesperado]: {erro_geral}")

if __name__ == "__main__":
    main()
