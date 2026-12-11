"""Catálogo inconsistente é recusado na leitura, e os dados de exemplo são válidos."""

import os
import tempfile
import unittest

from etiquetas.loader import DadoInvalido, carregar_catalogo, carregar_etiquetas

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
CABECALHO_ITENS = "id,nome,categoria,unidade,alergenos\n1,Caldo,Bases,Pote,\n"


def escrever(pasta, nome, texto):
    caminho = os.path.join(pasta, nome)
    with open(caminho, "w", encoding="utf-8", newline="") as f:
        f.write(texto)
    return caminho


class TestDados(unittest.TestCase):
    def test_dados_de_exemplo_carregam(self):
        cat = carregar_catalogo(os.path.join(DATA, "itens.csv"), os.path.join(DATA, "modos.csv"))
        etqs = carregar_etiquetas(os.path.join(DATA, "etiquetas.csv"), cat)
        self.assertGreater(len(cat), 10)
        self.assertGreater(len(etqs), 10)

    def test_descongelado_sem_congelado_e_recusado(self):
        with tempfile.TemporaryDirectory() as tmp:
            itens = escrever(tmp, "i.csv", CABECALHO_ITENS)
            modos = escrever(tmp, "m.csv", "item_id,modo,dias,temperatura\n1,Refrigerado,3,\n1,Descongelado,2,\n")
            with self.assertRaises(DadoInvalido):
                carregar_catalogo(itens, modos)

    def test_dias_negativos_sao_recusados(self):
        with tempfile.TemporaryDirectory() as tmp:
            itens = escrever(tmp, "i.csv", CABECALHO_ITENS)
            modos = escrever(tmp, "m.csv", "item_id,modo,dias,temperatura\n1,Refrigerado,-1,\n")
            with self.assertRaises(DadoInvalido):
                carregar_catalogo(itens, modos)


if __name__ == "__main__":
    unittest.main()
