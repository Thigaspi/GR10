import unittest

from gerador_musica.dominio.eventos import EventoMusical, duracao_total
from gerador_musica.dominio.notas import (
    PIANO, Beat, Instrumento, Oitava, Pitch, Tempo, Volume,
)


class TestObjetosDeValor(unittest.TestCase):
    def test_validam_faixa(self):
        for criar in (lambda: Pitch(128), lambda: Pitch(-1), lambda: Volume(128),
                      lambda: Instrumento(128), lambda: Oitava(10), lambda: Beat(-0.1), lambda: Tempo(9)):
            with self.assertRaises(ValueError):
                criar()

    def test_pitch_de_nota(self):
        self.assertEqual(Pitch.tentar_de_nota(0, Oitava(4)), Pitch(60))       # C4 = dó central
        self.assertEqual(Pitch.tentar_de_nota(9, Oitava(4), acidente=1), Pitch(70))  # A#4
        self.assertIsNone(Pitch.tentar_de_nota(11, Oitava(9)))                 # fora da faixa MIDI

    def test_volume_dobra_com_limite(self):
        self.assertEqual(Volume(40).dobrar(), Volume(80))
        self.assertEqual(Volume(100).dobrar(), Volume(127))

    def test_oitava_volta_ao_padrao_ao_estourar(self):
        self.assertEqual(Oitava(9).subir(padrao=Oitava(4)), Oitava(4))
        self.assertEqual(Oitava(3).subir(padrao=Oitava(4)), Oitava(4))  # 3 -> 4
        self.assertEqual(Oitava(0).descer(), Oitava(0))

    def test_tempo(self):
        self.assertEqual(Tempo().bpm, 120)
        self.assertEqual(Tempo(120).aumentar().bpm, 130)
        self.assertEqual(Tempo(15).reduzir().bpm, 10)
        self.assertAlmostEqual(Tempo(120).segundos_por_beat, 0.5)
        self.assertAlmostEqual(Beat(2).em_segundos(Tempo(60)), 2.0)

    def test_instrumento_da_a_volta(self):
        self.assertEqual(Instrumento(126).somar(4), Instrumento(2))


class TestEventoMusical(unittest.TestCase):
    def test_fim_e_reflexo(self):
        e = EventoMusical(Pitch(60), Beat(1), Beat(2), Volume(80), PIANO)
        self.assertEqual(e.fim, Beat(3))
        self.assertEqual(e.refletido(Beat(5)).inicio, Beat(2))
        self.assertEqual(duracao_total([e]), Beat(3))
        self.assertEqual(duracao_total([]), Beat(0))


if __name__ == "__main__":
    unittest.main()
