"""A prévia do app (app/motor.js) e o motor Python usam a mesma régua de encaixe."""

import os
import re
import unittest

from etiquetas import encaixe

MOTOR_JS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app", "motor.js")


class TestParidade(unittest.TestCase):
    def setUp(self):
        with open(MOTOR_JS, encoding="utf-8") as f:
            self.js = f.read()

    def numero(self, nome):
        m = re.search(rf"{nome} = ([0-9.]+)", self.js)
        self.assertIsNotNone(m, f"{nome} não encontrado em motor.js")
        return float(m.group(1))

    def test_constantes_iguais(self):
        for nome in ("LARGURA_CHAR", "ALTURA_LINHA", "FONTE_TEXTO", "ALTURA_CABECALHO", "ALTURA_VENC", "LINHAS_NUCLEO"):
            self.assertEqual(self.numero(nome), float(getattr(encaixe, nome)), nome)

    def test_fontes_e_ordem_de_sacrificio_iguais(self):
        fontes = re.search(r"FONTES_NOME = \[([^\]]+)\]", self.js).group(1)
        self.assertEqual(tuple(float(x) for x in fontes.split(",")), encaixe.FONTES_NOME)
        ordem = re.search(r"ORDEM_SACRIFICIO = \[([^\]]+)\]", self.js).group(1)
        self.assertEqual(tuple(re.findall(r'"(\w+)"', ordem)), encaixe.ORDEM_SACRIFICIO)


if __name__ == "__main__":
    unittest.main()
