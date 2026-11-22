from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Iterable

from gerador_musica.dominio.notas import Beat, Instrumento, Pitch, Volume


@dataclass(frozen=True)
class EventoMusical:
    """Uma nota a ser tocada. `voz` indica de qual linha do texto ela veio."""

    pitch: Pitch
    inicio: Beat
    duracao: Beat
    volume: Volume
    instrumento: Instrumento
    voz: int = 0

    @property
    def fim(self) -> Beat:
        return self.inicio + self.duracao

    def refletido(self, duracao_total: Beat) -> EventoMusical:
        """Posição equivalente quando a música é tocada de trás para frente."""
        return replace(self, inicio=duracao_total - self.fim)


def duracao_total(eventos: Iterable[EventoMusical]) -> Beat:
    return max((e.fim for e in eventos), default=Beat(0.0))
