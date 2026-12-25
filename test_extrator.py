import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock

from main import (
    capturar_entrada,
    chamar_modelo,
    preparar_solicitacao,
    tratar_resposta,
)


class TestExtratorLocal(unittest.TestCase):
    def test_entrada_vazia_deve_falhar(self):
        with self.assertRaises(ValueError):
            capturar_entrada("   ")

    def test_preparar_solicitacao_aplica_parametros(self):
        parametros = {
            "model": "gemini-3.5-flash-lite",
            "temperature": 0.2,
            "max_output_tokens": 250,
            "timeout_ms": 10000,
        }
        prompt, config = preparar_solicitacao("Pedido 123 urgente", parametros)
        self.assertIn("Pedido 123 urgente", prompt)
        self.assertEqual(config.temperature, 0.2)
        self.assertEqual(config.max_output_tokens, 250)

    def test_tratar_resposta_valida_simulada(self):
        resposta_mock = SimpleNamespace(
            text=(
                "- Número do Pedido/NF: 123\n"
                "- Cliente/Destinatário: Cliente Teste\n"
                "- Transportadora/Veículo: TransLog\n"
                "- Nível de Urgência: Alta\n"
                "- Resumo da Ação Necessária: Expedir hoje"
            )
        )
        resultado = tratar_resposta(resposta_mock)
        self.assertIn("123", resultado)

    def test_tratar_resposta_vazia_ou_inesperada_deve_falhar(self):
        with self.assertRaises(ValueError):
            tratar_resposta(SimpleNamespace(text=""))

        with self.assertRaises(ValueError):
            tratar_resposta(SimpleNamespace(text="Texto aleatório fora do padrão"))

    def test_chamar_modelo_trata_timeout_simulado(self):
        cliente_mock = MagicMock()
        cliente_mock.models.generate_content.side_effect = TimeoutError("Simulated timeout")
        _, config = preparar_solicitacao(
            "Teste", {"temperature": 0.1, "max_output_tokens": 100}
        )

        with self.assertRaises(RuntimeError) as contexto:
            chamar_modelo(cliente_mock, "gemini-3.5-flash-lite", "Teste", config)

        self.assertIn("timeout", str(contexto.exception).lower())


if __name__ == "__main__":
    unittest.main()
