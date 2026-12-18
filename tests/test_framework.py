"""Funções puras e números de referência da rodada S0 do framework."""
import unittest

import numpy as np

from lentes.framework import ahp, apriori, cenarios, dematel, wsm
from lentes.framework.resultado import calcular


class FuncoesPurasTest(unittest.TestCase):
    def test_media_geometrica(self):
        self.assertAlmostEqual(ahp.media_geometrica([1, 4]), 2.0)
        with self.assertRaises(ValueError):
            ahp.media_geometrica([1, 0])

    def test_matriz_consistente_tem_cr_zero(self):
        m = ahp.analisar(("a", "b", "c"), np.array([[1, 2, 4], [.5, 1, 2], [.25, .5, 1]]))
        np.testing.assert_allclose(m.pesos, [4 / 7, 2 / 7, 1 / 7])
        self.assertAlmostEqual(m.cr, 0.0)

    def test_hierarquia_recusa_matriz_inconsistente(self):
        julgamentos = {
            chave: {f"{a}_{b}": 1 for i, a in enumerate(nomes) for b in nomes[i + 1:]}
            for chave, nomes in ahp.GRUPOS.values()
        }
        ahp.montar_hierarquia(julgamentos)
        julgamentos["resiliencia"] = {"fornecedor_personalizacao": 9, "fornecedor_exigencia": 1 / 9,
                                      "personalizacao_exigencia": 9}
        with self.assertRaisesRegex(ValueError, "resiliencia"):
            ahp.montar_hierarquia(julgamentos)

    def test_apriori(self):
        transacoes = [{"a", "b", "c"}, {"a", "b", "c"}, {"a"}, {"b"}]
        frequentes = apriori.encontrar_frequentes(transacoes, 0.5, tamanho_maximo=3)
        self.assertEqual([sorted(i) for i in frequentes], [
            ["a"], ["b"], ["c"], ["a", "b"], ["a", "c"], ["b", "c"], ["a", "b", "c"]])
        regras = apriori.gerar_regras(transacoes, frequentes, 1.0)
        self.assertIn({"antecedente": ["c"], "consequente": ["a"], "suporte": .5,
                       "confianca": 1.0, "lift": 1 / .75}, regras)
        self.assertEqual([r["lift"] for r in regras],
                         sorted((r["lift"] for r in regras), reverse=True))

    def test_escalas(self):
        self.assertEqual([dematel.mapear_lift(v) for v in (.9, 1.0, 1.2, 1.5, 2.0)],
                         [0, 1, 2, 3, 4])
        np.testing.assert_allclose(wsm.escala_1_9(np.array([0., 5., 10.])), [1, 5, 9])
        np.testing.assert_allclose(wsm.escala_1_9(np.array([3., 3.])), [1, 1])

    def test_dematel_sem_relacoes(self):
        rede = dematel.dematel(np.zeros((3, 3)))
        np.testing.assert_allclose(rede.rc, np.zeros(3))

    def test_spearman(self):
        self.assertAlmostEqual(cenarios.spearman([1, 2, 3], [3, 2, 1]), -1.0)


class ReferenciaS0Test(unittest.TestCase):
    """Números publicados na dissertação; mudança aqui é mudança de resultado."""

    @classmethod
    def setUpClass(cls):
        cls.a = calcular()

    def test_unidades_de_analise(self):
        self.assertEqual((len(self.a.registros), len(self.a.portfolio.produtos),
                          len(self.a.familias), len(self.a.regras)), (200, 193, 83, 21))

    def test_consistencia_ahp(self):
        self.assertAlmostEqual(self.a.ahp.matrizes["dimensoes"].cr, 0.0978, places=4)
        self.assertAlmostEqual(self.a.ahp.matrizes["valor"].cr, 0.0559, places=4)
        self.assertAlmostEqual(sum(self.a.ahp.pesos_globais.values()), 1.0)

    def test_ranking(self):
        self.assertEqual(sorted(self.a.abc_wsm.posicoes_wsm.values()), list(range(1, 84)))
        self.assertEqual(self.a.s0.wsm.notas.shape, (83, 9))

    def test_cenarios(self):
        self.assertEqual(list(self.a.comparacoes), list(cenarios.UNICOS))
        self.assertEqual(len(self.a.rodadas_s1), 18)


if __name__ == "__main__":
    unittest.main()
