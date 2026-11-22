import os
import tempfile
import unittest

from gerador_musica.aplicacao.analisador_texto import AnalisadorTexto
from gerador_musica.aplicacao.erros import ErroExportacao

try:
    import mido
    from gerador_musica.infraestrutura.exportador_midi import ExportadorMIDI
except ImportError:  # midiutil/mido ausentes
    mido = None


@unittest.skipIf(mido is None, "requer midiutil e mido")
class TestExportadorMIDI(unittest.TestCase):
    def exportar_e_ler(self, texto):
        resultado = AnalisadorTexto().parse(texto)
        with tempfile.TemporaryDirectory() as pasta:
            caminho = os.path.join(pasta, "saida.mid")
            ExportadorMIDI().salvar(resultado.eventos, resultado.tempo, caminho)
            arquivo = mido.MidiFile(caminho)
        mensagens = [m for faixa in arquivo.tracks for m in faixa]
        return arquivo, mensagens

    def test_grava_notas_e_tempo(self):
        _, msgs = self.exportar_e_ler("C D E > >")
        self.assertEqual(sum(m.type == "note_on" for m in msgs), 3)
        tempo = next(m for m in msgs if m.type == "set_tempo")
        self.assertEqual(tempo.tempo, mido.bpm2tempo(140))

    def test_cada_voz_usa_seu_canal_e_instrumento(self):
        _, msgs = self.exportar_e_ler("C\nC\nC\nC")
        programas = {m.channel: m.program for m in msgs if m.type == "program_change"}
        self.assertEqual(programas, {0: 6, 1: 20, 2: 0, 3: 70})

    def test_troca_de_instrumento_vale_so_a_partir_do_ponto_da_troca(self):
        # Regressão: antes, todos os program changes iam para o tempo 0 e o último vencia.
        _, msgs = self.exportar_e_ler("C ! C")
        tempo, programas = 0, []
        for m in msgs:
            tempo += m.time
            if m.type == "program_change":
                programas.append((tempo, m.program))
        self.assertEqual(programas[0][1], 6)
        self.assertEqual(programas[-1][1], 24)
        self.assertGreater(programas[-1][0], 0)

    def test_erro_de_gravacao_vira_erro_de_dominio(self):
        resultado = AnalisadorTexto().parse("C")
        with self.assertRaises(ErroExportacao):
            ExportadorMIDI().salvar(resultado.eventos, resultado.tempo, "/pasta/que/nao/existe/x.mid")


if __name__ == "__main__":
    unittest.main()
