import unittest

from gerador_musica.aplicacao.analisador_texto import AnalisadorTexto
from gerador_musica.apresentacao.preparador_partitura import PreparadorDePartitura
from gerador_musica.dominio.configuracao_voz import CONFIGURACOES_VOZ


class TestPreparadorDePartitura(unittest.TestCase):
    def setUp(self):
        self.prep = PreparadorDePartitura()

    def test_do_central_fica_no_centro(self):
        self.assertEqual(self.prep.calcular_y(60), self.prep.CENTRO_Y)

    def test_coordenadas_da_nota(self):
        (e,) = AnalisadorTexto().parse("[1] C:2").eventos  # início 1, duração 2 beats
        (nota,) = self.prep.preparar([e])
        self.assertEqual(nota.x_inicio, 20 + 1 * 60)
        self.assertEqual(nota.x_fim, 20 + 3 * 60 - 2)
        self.assertEqual(nota.y, self.prep.calcular_y(84))

    def test_cor_vem_da_voz_e_nao_do_instrumento(self):
        # Antes, trocar de instrumento (!) fazia a nota usar sempre a cor da voz 0.
        eventos = AnalisadorTexto().parse("! C\n! C").eventos
        cores = [n.cor for n in self.prep.preparar(eventos)]
        self.assertEqual(cores, [CONFIGURACOES_VOZ[0].cor, CONFIGURACOES_VOZ[1].cor])

    def test_largura_minima_e_crescimento(self):
        curta = AnalisadorTexto().parse("C").eventos
        longa = AnalisadorTexto().parse("C:1 " * 20).eventos
        self.assertEqual(self.prep.calcular_largura_total(curta), 700)
        self.assertGreater(self.prep.calcular_largura_total(longa), 700)


if __name__ == "__main__":
    unittest.main()
