"""Contratos (Protocols) que a aplicação espera da infraestrutura.

A aplicação e a interface dependem apenas destes contratos, o que permite
trocar o backend (ou usar dublês nos testes) sem tocar no resto do código.
"""
from __future__ import annotations

from typing import Protocol, Sequence

from gerador_musica.dominio.eventos import EventoMusical
from gerador_musica.dominio.notas import Tempo


class MotorAudio(Protocol):
    disponivel: bool
    motivo_indisponivel: str

    def tocar(self, eventos: Sequence[EventoMusical], tempo: Tempo, reverso: bool = False) -> None: ...

    def parar(self) -> None: ...

    def fechar(self) -> None: ...


class ExportadorMidi(Protocol):
    def salvar(self, eventos: Sequence[EventoMusical], tempo: Tempo, caminho: str) -> None: ...


class ArmazenamentoTexto(Protocol):
    def carregar(self, caminho: str) -> str: ...

    def salvar(self, caminho: str, texto: str) -> None: ...


class MotorAudioNulo:
    """Usado quando não há dispositivo MIDI: o app continua funcionando, sem som."""

    disponivel = False

    def __init__(self, motivo: str = "Áudio indisponível."):
        self.motivo_indisponivel = motivo

    def tocar(self, eventos: Sequence[EventoMusical], tempo: Tempo, reverso: bool = False) -> None:
        pass

    def parar(self) -> None:
        pass

    def fechar(self) -> None:
        pass
