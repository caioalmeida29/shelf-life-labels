"""Cálculo do vencimento: bordas de calendário e a regra do descongelado."""

import unittest
from datetime import date

from etiquetas.model import Item, Modo
from etiquetas.validade import ValidadeInvalida, calcular

FRANGO = Item("1", "Frango desfiado", "Proteínas", "Pote", (), (
    Modo("Refrigerado", 3), Modo("Congelado", 30), Modo("Descongelado", 2),
))
ARROZ = Item("2", "Arroz cozido", "Guarnições", "Cuba", (), (Modo("Refrigerado", 3),))
D = date.fromisoformat


class TestCalendario(unittest.TestCase):
    def test_soma_simples(self):
        self.assertEqual(calcular(ARROZ, "Refrigerado", D("2026-03-10")).vencimento, D("2026-03-13"))

    def test_virada_de_mes(self):
        self.assertEqual(calcular(ARROZ, "Refrigerado", D("2026-01-30")).vencimento, D("2026-02-02"))

    def test_virada_de_ano(self):
        self.assertEqual(calcular(ARROZ, "Refrigerado", D("2026-12-30")).vencimento, D("2027-01-02"))

    def test_fevereiro_bissexto(self):
        # 2028 é bissexto: 27/02 + 3 cai em 01/03, passando pelo dia 29.
        self.assertEqual(calcular(ARROZ, "Refrigerado", D("2028-02-27")).vencimento, D("2028-03-01"))
        self.assertEqual(calcular(ARROZ, "Refrigerado", D("2027-02-27")).vencimento, D("2027-03-02"))


class TestPedidoInvalido(unittest.TestCase):
    def test_modo_nao_cadastrado_bloqueia(self):
        with self.assertRaises(ValidadeInvalida):
            calcular(ARROZ, "Congelado", D("2026-03-10"))

    def test_manipulacao_no_futuro_bloqueia(self):
        with self.assertRaises(ValidadeInvalida):
            calcular(ARROZ, "Refrigerado", D("2026-03-11"), hoje=D("2026-03-10"))

    def test_etiqueta_que_nasceria_vencida_bloqueia(self):
        # Manipulado em 01/03, vence 04/03: imprimir isso em 10/03 seria etiqueta mentirosa.
        with self.assertRaises(ValidadeInvalida):
            calcular(ARROZ, "Refrigerado", D("2026-03-01"), hoje=D("2026-03-10"))

    def test_vence_hoje_ainda_imprime(self):
        calc = calcular(ARROZ, "Refrigerado", D("2026-03-07"), hoje=D("2026-03-10"))
        self.assertEqual(calc.vencimento, D("2026-03-10"))


class TestDescongelado(unittest.TestCase):
    def test_conta_a_partir_do_descongelamento(self):
        calc = calcular(FRANGO, "Descongelado", D("2026-03-01"), hoje=D("2026-03-10"),
                        descongelamento=D("2026-03-10"))
        self.assertEqual(calc.vencimento, D("2026-03-12"))
        self.assertFalse(calc.limitado_pelo_congelado)

    def test_nunca_passa_do_vencimento_congelado(self):
        # Congelado em 08/02 vence 10/03. Descongelado em 09/03 daria 11/03: o teto vence.
        calc = calcular(FRANGO, "Descongelado", D("2026-02-08"), hoje=D("2026-03-09"),
                        descongelamento=D("2026-03-09"))
        self.assertEqual(calc.vencimento, D("2026-03-10"))
        self.assertTrue(calc.limitado_pelo_congelado)
        self.assertEqual(calc.dias, 1)

    def test_vencido_no_freezer_nao_descongela(self):
        with self.assertRaises(ValidadeInvalida):
            calcular(FRANGO, "Descongelado", D("2026-01-01"), descongelamento=D("2026-02-15"))

    def test_descongelamento_antes_da_manipulacao_bloqueia(self):
        with self.assertRaises(ValidadeInvalida):
            calcular(FRANGO, "Descongelado", D("2026-03-05"), descongelamento=D("2026-03-04"))

    def test_descongelado_exige_data(self):
        with self.assertRaises(ValidadeInvalida):
            calcular(FRANGO, "Descongelado", D("2026-03-05"))

    def test_data_de_descongelamento_em_outro_modo_bloqueia(self):
        with self.assertRaises(ValidadeInvalida):
            calcular(FRANGO, "Refrigerado", D("2026-03-05"), descongelamento=D("2026-03-06"))


if __name__ == "__main__":
    unittest.main()
