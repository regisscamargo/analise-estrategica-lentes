"""Agregações, classificações e geração das figuras com uma base mínima."""
import io
import tempfile
import unittest
import warnings
from contextlib import redirect_stdout
from pathlib import Path

from lentes.analises import atributos, avancada, descritiva, graficos, painel, regras
from lentes.comum.agregacao import agregar, quadrante_bcg, totais


def registro(familia="A", valor=100.0, margem=20.0, qtd=2, data="2024-01-01"):
    return {"Familia": familia, "Tipo": "Visão Simples", "Indice": "1.50", "Material": "Resina",
            "Revestimento": "AR", "Quantidade": qtd, "Preco_Unitario": valor / qtd,
            "Custo_Unitario": (valor - margem) / qtd, "Valor_Total": valor, "Margem": margem,
            "Margem_Pct": margem / valor * 100, "Data_Venda": data}


class TesteAgregacoes(unittest.TestCase):
    def test_totais_e_chave_composta(self):
        base = [registro(), registro(valor=300.0, margem=-20.0)]
        self.assertEqual(totais(base)["margem_pct"], 0)
        self.assertEqual(totais(base)["ticket_medio"], 200)
        self.assertEqual(agregar(base, "Tipo", "Material")["Visão Simples", "Resina"]["qtd"], 4)

    def test_quadrantes(self):
        casos = {(2, 1): "ESTRELA", (2, -1): "VACA_LEITEIRA", (0, 1): "OPORTUNIDADE",
                 (0, -1): "ABACAXI"}
        for (qtd, margem), esperado in casos.items():
            self.assertEqual(quadrante_bcg(qtd, margem, 1, 0), esperado)

    def test_sazonalidade_em_ordem_da_semana(self):
        base = [registro(data="2024-01-07"), registro(data="2024-01-01")]
        self.assertEqual(list(avancada.sazonalidade_semanal(base)), ["Segunda", "Domingo"])

    def test_curva_abc_marca_as_tres_maiores_como_a(self):
        familias = agregar([registro(nome) for nome in "ABCD"], "Familia")
        self.assertEqual([d["classe"] for d in atributos.classificar_abc(familias)],
                         ["A", "A", "A", "C"])

    def test_decisao_por_margem_e_volume(self):
        base = [registro("boa", qtd=10, margem=80.0), registro("ruim", qtd=1, margem=-50.0)]
        familias = agregar(base, "Familia")
        for familia in familias.values():
            familia["part_qtd"] = 50
        grupos = painel.classificar_produtos(familias, 15, 5.5)
        self.assertEqual([nome for nome, _ in grupos["investir"]], ["boa"])
        self.assertEqual([nome for nome, _ in grupos["descontinuar"]], ["ruim"])


class TesteBaseMinima(unittest.TestCase):
    def test_um_unico_registro_nao_quebra(self):
        base = [registro()]
        # Com um só ponto o matplotlib avisa que não consegue ajustar as margens.
        warnings.filterwarnings("ignore", message=".*[Tt]ight.layout", category=UserWarning)
        with tempfile.TemporaryDirectory() as pasta, redirect_stdout(io.StringIO()):
            destino = Path(pasta)
            descritiva.imprimir_relatorio(base)
            avancada.gerar_relatorio(base)
            regras.minerar(base)
            descritiva.gerar_graficos(base, destino / "d")
            atributos.gerar_graficos(base, destino / "a")
            graficos.gerar_graficos(base, destino / "g")
            painel.gerar_painel(base, destino / "p")
            self.assertEqual(len(list(destino.rglob("*.png"))), 35)


if __name__ == "__main__":
    unittest.main()
