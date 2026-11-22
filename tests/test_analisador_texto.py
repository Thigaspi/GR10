import unittest

from gerador_musica.aplicacao.analisador_texto import AnalisadorTexto
from gerador_musica.dominio.notas import (
    CRAVO, DULCIMER, GUITARRA, STEEL_DRUMS, VIOLINO_FIDDLE, Instrumento,
)


def analisar(texto):
    return AnalisadorTexto().parse(texto)


def tupla(e):
    return (e.pitch.valor, e.inicio.valor, e.duracao.valor, e.volume.valor, e.instrumento.valor)


class TestAnalisadorTexto(unittest.TestCase):
    def test_nota_simples_usa_configuracao_da_voz_0(self):
        (e,) = analisar("C").eventos
        self.assertEqual(tupla(e), (84, 0.0, 1.0, 100, 6))  # oitava 6: 0 + 7*12

    def test_duracao_e_acidentes(self):
        eventos = analisar("A#:3 Gb:4").eventos
        self.assertEqual([e.pitch.valor for e in eventos], [94, 90])  # A#6, Gb6
        self.assertEqual([e.duracao.valor for e in eventos], [1.0, 0.5])

    def test_atraso_inicial(self):
        (e,) = analisar("[4] C").eventos
        self.assertEqual(e.inicio.valor, 4.0)

    def test_cada_linha_e_uma_voz_com_configuracao_propria(self):
        eventos = analisar("C\nC\nC\nC\nC").eventos
        self.assertEqual([e.voz for e in eventos], [0, 1, 2, 3, 0])
        self.assertEqual([e.instrumento.valor for e in eventos], [6, 20, 0, 70, 6])
        self.assertEqual([e.volume.valor for e in eventos], [100, 80, 60, 40, 100])

    def test_linha_vazia_ainda_consome_indice_de_voz(self):
        (e,) = analisar("\nC").eventos
        self.assertEqual(e.voz, 1)

    def test_espaco_dobra_volume_com_limite(self):
        eventos = analisar("C  C").eventos  # dois espaços entre as notas
        self.assertEqual([e.volume.valor for e in eventos], [100, 127])

    def test_comandos_de_instrumento(self):
        for char, esperado in (("!", GUITARRA), (";", DULCIMER), (",", STEEL_DRUMS),
                               ("O", VIOLINO_FIDDLE), ("u", VIOLINO_FIDDLE)):
            with self.subTest(char=char):
                (e,) = analisar(f"{char}C").eventos
                self.assertEqual(e.instrumento, esperado)

    def test_digitos_mudam_instrumento(self):
        (par,) = analisar("2C").eventos
        self.assertEqual(par.instrumento, CRAVO.somar(2))
        (impar,) = analisar("3C").eventos
        self.assertEqual(impar.instrumento, DULCIMER)

    def test_digito_da_duracao_nao_troca_instrumento(self):
        (e,) = analisar("C:3").eventos
        self.assertEqual(e.instrumento, CRAVO)

    def test_oitavas(self):
        self.assertEqual(analisar("VC").eventos[0].pitch.valor, 72)   # 6 -> 5
        self.assertEqual(analisar("?C").eventos[0].pitch.valor, 96)   # 6 -> 7

    def test_oitava_estourada_volta_para_padrao_da_voz(self):
        # voz 0 começa na oitava 6; 3 subidas chegam a 9; a 4ª volta ao padrão (6)
        self.assertEqual(analisar("???C").eventos[0].pitch.valor, 120)  # C9
        self.assertEqual(analisar("????C").eventos[0].pitch.valor, 84)

    def test_bpm(self):
        self.assertEqual(analisar("C").tempo.bpm, 120)
        self.assertEqual(analisar("> >").tempo.bpm, 140)
        self.assertEqual(analisar("<" * 20).tempo.bpm, 10)

    def test_letras_repetem_ultima_nota_e_pausas_silenciam(self):
        eventos = analisar("C x").eventos
        self.assertEqual([(e.pitch.valor, e.inicio.valor) for e in eventos], [(84, 0.0), (84, 1.0)])
        self.assertEqual(len(analisar("C a x").eventos), 1)  # pausa zera a última nota

    def test_nota_fora_da_faixa_midi_vira_silencio(self):
        # oitava 9 + A = 129 (inválido); o tempo da nota é preservado como pausa
        eventos = analisar("???A C").eventos
        self.assertEqual(len(eventos), 1)
        self.assertEqual(eventos[0].inicio.valor, 1.0)

    def test_texto_sem_notas(self):
        self.assertTrue(analisar("").vazio)
        self.assertTrue(analisar("123 !!!").vazio)

    def test_parser_nao_guarda_estado_entre_chamadas(self):
        parser = AnalisadorTexto()
        parser.parse("> > >")
        self.assertEqual(parser.parse("C").tempo.bpm, 120)


if __name__ == "__main__":
    unittest.main()
