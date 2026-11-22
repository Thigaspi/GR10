import threading
import unittest

from gerador_musica.aplicacao.analisador_texto import AnalisadorTexto
from gerador_musica.aplicacao.controlador_musical import ControladorMusical
from gerador_musica.aplicacao.erros import ErroAudioIndisponivel, ErroArquivo
from gerador_musica.aplicacao.portas import MotorAudioNulo


class AudioFalso:
    disponivel = True
    motivo_indisponivel = ""

    def __init__(self):
        self.chamadas = []
        self.tocou = threading.Event()

    def tocar(self, eventos, tempo, reverso=False):
        self.chamadas.append(("tocar", len(eventos), tempo.bpm, reverso))
        self.tocou.set()

    def parar(self):
        self.chamadas.append(("parar",))

    def fechar(self):
        self.chamadas.append(("fechar",))


class ExportadorFalso:
    def __init__(self):
        self.salvos = []

    def salvar(self, eventos, tempo, caminho):
        self.salvos.append((len(eventos), tempo.bpm, caminho))


class ArmazenamentoFalso:
    def carregar(self, caminho):
        if caminho == "ruim":
            raise ErroArquivo("falhou")
        return "C D E"

    def salvar(self, caminho, texto):
        self.ultimo = (caminho, texto)


def criar(audio):
    exportador, armazenamento = ExportadorFalso(), ArmazenamentoFalso()
    return ControladorMusical(AnalisadorTexto(), audio, exportador, armazenamento), exportador, armazenamento


class TestControladorMusical(unittest.TestCase):
    def test_funciona_sem_pygame_nem_midiutil_graças_a_injecao(self):
        audio = AudioFalso()
        controlador, exportador, _ = criar(audio)
        resultado = controlador.analisar("C D E")
        controlador.tocar(resultado, reverso=True)
        self.assertTrue(audio.tocou.wait(2))
        self.assertEqual(audio.chamadas, [("parar",), ("tocar", 3, 120, True)])
        controlador.exportar(resultado, "x.mid")
        self.assertEqual(exportador.salvos, [(3, 120, "x.mid")])

    def test_audio_indisponivel_gera_erro_explicito(self):
        controlador, _, _ = criar(MotorAudioNulo("sem dispositivo"))
        with self.assertRaisesRegex(ErroAudioIndisponivel, "sem dispositivo"):
            controlador.tocar(controlador.analisar("C"))

    def test_arquivos_e_encerramento(self):
        audio = AudioFalso()
        controlador, _, armazenamento = criar(audio)
        self.assertEqual(controlador.carregar_texto("ok"), "C D E")
        with self.assertRaises(ErroArquivo):
            controlador.carregar_texto("ruim")
        controlador.salvar_texto("a.txt", "C")
        self.assertEqual(armazenamento.ultimo, ("a.txt", "C"))
        controlador.encerrar()
        self.assertEqual(audio.chamadas[-1], ("fechar",))


if __name__ == "__main__":
    unittest.main()
