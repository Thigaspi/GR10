import time
import unittest
from unittest import mock

try:
    import pygame.midi
    from gerador_musica.infraestrutura import audio_pygame
    from gerador_musica.infraestrutura.audio_pygame import MotorAudioPygame
except ImportError:
    pygame = None

from gerador_musica.aplicacao.analisador_texto import AnalisadorTexto
from gerador_musica.aplicacao.erros import ErroInicializacaoAudio


@unittest.skipIf(pygame is None, "requer pygame")
class TestMotorAudioPygame(unittest.TestCase):
    def criar(self, saida=None, porta=0, erro_output=None):
        patches = [
            mock.patch.object(pygame.midi, "init"),
            mock.patch.object(pygame.midi, "quit"),
            mock.patch.object(pygame.midi, "get_default_output_id", return_value=porta),
            mock.patch.object(pygame.midi, "Output", side_effect=erro_output, return_value=saida),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        return MotorAudioPygame()

    def test_sem_dispositivo_gera_erro_especifico(self):
        with self.assertRaisesRegex(ErroInicializacaoAudio, "Nenhum dispositivo"):
            self.criar(porta=-1)

    def test_falha_do_backend_vira_erro_de_dominio_com_causa(self):
        with self.assertRaises(ErroInicializacaoAudio) as ctx:
            self.criar(erro_output=pygame.midi.MidiException("boom"))
        self.assertIsInstance(ctx.exception.__cause__, pygame.midi.MidiException)

    def test_driver_travado_nao_congela_o_app(self):
        # Regressão: pygame.midi.init() bloqueando para sempre (visto no Windows).
        with mock.patch.object(MotorAudioPygame, "TEMPO_LIMITE_INICIALIZACAO", 0.2), \
                mock.patch.object(pygame.midi, "init", side_effect=lambda: time.sleep(5)):
            inicio = time.monotonic()
            with self.assertRaisesRegex(ErroInicializacaoAudio, "não respondeu"):
                MotorAudioPygame()
            self.assertLess(time.monotonic() - inicio, 2)

    def test_erro_inesperado_nao_e_escondido(self):
        with self.assertRaises(RuntimeError):
            self.criar(erro_output=RuntimeError("bug"))

    def test_toca_notas_em_canais_por_voz_e_desliga(self):
        saida = mock.Mock()
        motor = self.criar(saida)
        resultado = AnalisadorTexto().parse("C\nD")  # duas vozes, começam juntas
        motor.tocar(resultado.eventos, resultado.tempo)
        time.sleep(0.7)  # 1 beat a 120 bpm = 0.5 s
        ons = [c.args for c in saida.note_on.call_args_list]
        self.assertEqual(sorted(ons), sorted([(84, 100, 0), (74, 80, 1)]))
        self.assertEqual(sorted(c.args for c in saida.set_instrument.call_args_list), [(6, 0), (20, 1)])
        offs = {c.args for c in saida.note_off.call_args_list}
        self.assertIn((84, 0, 0), offs)
        self.assertIn((74, 0, 1), offs)

    def test_parar_interrompe_e_silencia_todos_os_canais(self):
        saida = mock.Mock()
        motor = self.criar(saida)
        resultado = AnalisadorTexto().parse("[4] C")  # primeira nota só em 2 s
        import threading
        t = threading.Thread(target=motor.tocar, args=(resultado.eventos, resultado.tempo))
        t.start()
        time.sleep(0.1)
        motor.parar()
        t.join(1)
        self.assertFalse(t.is_alive())
        saida.note_on.assert_not_called()
        self.assertEqual(saida.note_off.call_count, 128 * audio_pygame.NUMERO_VOZES)

    def test_reverso_inverte_a_ordem(self):
        saida = mock.Mock()
        motor = self.criar(saida)
        resultado = AnalisadorTexto().parse("C D")
        motor.tocar(resultado.eventos, resultado.tempo, reverso=True)
        self.assertEqual([c.args[0] for c in saida.note_on.call_args_list], [86, 84])

    def test_fechar_libera_recursos(self):
        saida = mock.Mock()
        motor = self.criar(saida)
        motor.fechar()
        saida.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
