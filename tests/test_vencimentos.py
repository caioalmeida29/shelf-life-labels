"""Painel de vencimentos e baixa reversível."""

import unittest
from datetime import date

from etiquetas.model import Etiqueta
from etiquetas.vencimentos import classificar, dar_baixa, desfazer_baixa, faixa, resumo_perdas

D = date.fromisoformat
HOJE = D("2026-03-10")


def etq(eid, venc, loja="Unidade Centro", manip="2026-03-01", baixa=""):
    return Etiqueta(eid, "1", loja, "Refrigerado", D(manip), D(venc), baixa_motivo=baixa)


class TestPainel(unittest.TestCase):
    def test_faixas(self):
        self.assertEqual(faixa(D("2026-03-09"), HOJE), "vencido")
        self.assertEqual(faixa(D("2026-03-10"), HOJE), "hoje")
        self.assertEqual(faixa(D("2026-03-13"), HOJE), "proximos")  # borda do horizonte entra
        self.assertEqual(faixa(D("2026-03-14"), HOJE), "ok")

    def test_baixa_sai_do_painel_e_loja_filtra(self):
        lista = [etq("A", "2026-03-09"), etq("B", "2026-03-09", baixa="usado"),
                 etq("C", "2026-03-09", loja="Unidade Jardins")]
        vencidos = classificar(lista, HOJE, loja="Unidade Centro")["vencido"]
        self.assertEqual([e.id for e in vencidos], ["A"])

    def test_quem_vence_primeiro_no_topo(self):
        lista = [etq("A", "2026-03-12"), etq("B", "2026-03-11"), etq("C", "2026-03-12", manip="2026-02-28")]
        self.assertEqual([e.id for e in classificar(lista, HOJE)["proximos"]], ["B", "C", "A"])


class TestBaixa(unittest.TestCase):
    def test_baixa_e_desfazer_voltam_ao_estado_original(self):
        original = etq("A", "2026-03-10")
        baixada = dar_baixa(original, "perda", HOJE)
        self.assertFalse(baixada.ativa)
        self.assertEqual(desfazer_baixa(baixada), original)

    def test_baixa_dupla_e_motivo_invalido_bloqueiam(self):
        baixada = dar_baixa(etq("A", "2026-03-10"), "usado", HOJE)
        with self.assertRaises(ValueError):
            dar_baixa(baixada, "perda", HOJE)
        with self.assertRaises(ValueError):
            dar_baixa(etq("B", "2026-03-10"), "jogado fora", HOJE)
        with self.assertRaises(ValueError):
            desfazer_baixa(etq("C", "2026-03-10"))

    def test_resumo_de_perdas(self):
        lista = [etq("A", "2026-03-10", baixa="usado"), etq("B", "2026-03-10", baixa="perda"),
                 etq("C", "2026-03-10", baixa="perda", loja="Unidade Jardins"), etq("D", "2026-03-10")]
        self.assertEqual(resumo_perdas(lista), {"usado": 1, "perda": 2})
        self.assertEqual(resumo_perdas(lista, loja="Unidade Centro"), {"usado": 1, "perda": 1})


if __name__ == "__main__":
    unittest.main()
