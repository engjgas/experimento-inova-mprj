import unittest

from src.pipeline import QuerySpec, minimize_pii, parse_amount, rule_score


SPEC = QuerySpec(
    text="contrato emergencial de transporte escolar sem comprovação",
    desired_types=("contrato", "dispensa", "relatorio"),
    minimum_amount=500_000,
)


class PipelineTest(unittest.TestCase):
    def test_minimize_pii_masks_cpf_and_email(self) -> None:
        masked = minimize_pii("CPF 123.456.789-00 e contato pessoa@exemplo.org")
        self.assertNotIn("123.456.789-00", masked)
        self.assertNotIn("pessoa@exemplo.org", masked)

    def test_parse_brazilian_amount(self) -> None:
        self.assertEqual(parse_amount("Valor de R$ 750.000,00"), 750_000.0)

    def test_rules_distinguish_strong_signal(self) -> None:
        relevant = "Contrato emergencial de transporte escolar por R$ 750.000,00. Ausência de comprovantes."
        irrelevant = "Contrato de limpeza por R$ 120.000,00, com execução comprovada."
        self.assertGreater(rule_score(relevant, "contrato", SPEC), rule_score(irrelevant, "contrato", SPEC))


if __name__ == "__main__":
    unittest.main()
