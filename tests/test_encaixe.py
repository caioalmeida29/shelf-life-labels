"""Regra de "cabe na etiqueta": nome encolhe antes de tirar extras, núcleo nunca sai."""

import unittest

from etiquetas.encaixe import AJUSTADO, FONTES_NOME, NAO_CABE, OK, ORDEM_SACRIFICIO, ajustar, quebrar

NOME_LONGO = "Molho de tomate artesanal com manjericão e alho assado"


class TestEncaixe(unittest.TestCase):
    def test_nome_curto_cabe_inteiro(self):
        r = ajustar("Arroz cozido", (), "60x60")
        self.assertEqual(r.status, OK)
        self.assertEqual(r.fonte_nome, FONTES_NOME[0])
        self.assertEqual(r.extras_removidos, ())

    def test_nome_longo_encolhe_ate_o_piso(self):
        r = ajustar(NOME_LONGO, (), "60x60")
        self.assertEqual(r.status, AJUSTADO)
        self.assertLess(r.fonte_nome, FONTES_NOME[0])
        self.assertGreaterEqual(r.fonte_nome, FONTES_NOME[-1])

    def test_nome_encolhe_antes_de_tirar_extras(self):
        # Se dá para resolver só encolhendo o nome, nenhum extra pode sair.
        self.assertEqual(ajustar(NOME_LONGO, (), "60x60").extras_removidos, ())

    def test_extras_saem_na_ordem_combinada(self):
        # Muitos alérgenos (que nunca saem) apertam a etiqueta baixa: a categoria sai primeiro.
        alergenos = ("Leite", "Ovo", "Trigo", "Soja", "Amendoim", "Castanha-de-caju", "Nozes", "Aveia", "Cevada")
        r = ajustar("Massa fresca recheada de espinafre e ricota", alergenos, "60x50")
        self.assertEqual(r.status, AJUSTADO)
        self.assertTrue(r.extras_removidos)
        self.assertEqual(r.extras_removidos, ORDEM_SACRIFICIO[:len(r.extras_removidos)])

    def test_mesmo_nome_cabe_na_grande_e_nao_na_pequena(self):
        nome = "Carne moída refogada com cebola pimentão e cheiro-verde da horta"
        self.assertNotEqual(ajustar(nome, (), "60x60").status, NAO_CABE)
        pequena = ajustar(nome, (), "60x50")
        self.assertEqual(pequena.status, NAO_CABE)
        self.assertIn("não cabe", pequena.aviso)

    def test_nao_cabe_explica_quantas_linhas_faltam(self):
        nome = "Carne moída refogada com cebola pimentão e cheiro-verde da horta"
        pequena = ajustar(nome, (), "60x50")
        # a prévia mostra o nome na menor fonte: o que cabe e o que sobra
        self.assertEqual(pequena.fonte_nome, FONTES_NOME[-1])
        self.assertEqual(len(pequena.linhas_nome), 3)
        self.assertIn("precisa de 3 linhas", pequena.aviso)
        self.assertIn("comporta 2", pequena.aviso)

    def test_palavra_maior_que_a_linha_nao_e_cortada(self):
        self.assertIsNone(quebrar("A" * 40, 56.0, 3.2))
        self.assertEqual(ajustar("X" * 40, (), "60x60").status, NAO_CABE)

    def test_nome_vazio_e_tamanho_desconhecido_sao_erros(self):
        with self.assertRaises(ValueError):
            ajustar("   ", (), "60x60")
        with self.assertRaises(ValueError):
            ajustar("Arroz", (), "100x150")


if __name__ == "__main__":
    unittest.main()
