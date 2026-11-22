"""Orquestra parser, áudio, exportação e arquivos, sem conhecer a interface gráfica."""
from __future__ import annotations

import threading

from gerador_musica.aplicacao.analisador_texto import AnalisadorTexto, ResultadoAnalise
from gerador_musica.aplicacao.erros import ErroAudioIndisponivel
from gerador_musica.aplicacao.portas import ArmazenamentoTexto, ExportadorMidi, MotorAudio


class ControladorMusical:
    def __init__(
        self,
        analisador: AnalisadorTexto,
        audio: MotorAudio,
        exportador: ExportadorMidi,
        armazenamento: ArmazenamentoTexto,
    ):
        self._analisador = analisador
        self._audio = audio
        self._exportador = exportador
        self._armazenamento = armazenamento

    def analisar(self, texto: str) -> ResultadoAnalise:
        return self._analisador.parse(texto)

    def tocar(self, resultado: ResultadoAnalise, reverso: bool = False) -> None:
        """Interrompe qualquer reprodução e toca o resultado em outra thread."""
        if not self._audio.disponivel:
            raise ErroAudioIndisponivel(self._audio.motivo_indisponivel)
        self._audio.parar()
        threading.Thread(
            target=self._audio.tocar,
            args=(resultado.eventos, resultado.tempo, reverso),
            daemon=True,
        ).start()

    def parar(self) -> None:
        self._audio.parar()

    def exportar(self, resultado: ResultadoAnalise, caminho: str) -> None:
        self._exportador.salvar(resultado.eventos, resultado.tempo, caminho)

    def carregar_texto(self, caminho: str) -> str:
        return self._armazenamento.carregar(caminho)

    def salvar_texto(self, caminho: str, texto: str) -> None:
        self._armazenamento.salvar(caminho, texto)

    def encerrar(self) -> None:
        self._audio.fechar()
