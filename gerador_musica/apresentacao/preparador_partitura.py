from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from gerador_musica.dominio.configuracao_voz import configuracao_da_voz
from gerador_musica.dominio.eventos import EventoMusical, duracao_total
from gerador_musica.dominio.notas import DO_CENTRAL


@dataclass(frozen=True)
class NotaParaRenderizacao:
    x_inicio: float
    x_fim: float
    y: float
    cor: str


class PreparadorDePartitura:
    """Traduz eventos musicais em coordenadas e cores; o canvas só precisa desenhar."""

    PIXELS_POR_BEAT = 60
    MARGEM_ESQUERDA = 20
    MARGEM_DIREITA = 100
    ESPACO_ENTRE_NOTAS = 2  # evita que notas coladas pareçam uma só
    LARGURA_MINIMA = 700
    ALTURA = 350
    CENTRO_Y = 175
    DISTANCIA_SEMITOM = 4
    LINHAS_CLAVE_SOL = (64, 67, 71, 74, 77)  # E4 a F5
    LINHAS_CLAVE_FA = (43, 47, 50, 53, 57)   # G2 a A3

    def calcular_y(self, pitch_midi: int) -> float:
        return self.CENTRO_Y - (pitch_midi - DO_CENTRAL.valor) * self.DISTANCIA_SEMITOM

    def calcular_largura_total(self, eventos: Sequence[EventoMusical]) -> int:
        largura = int(duracao_total(eventos).valor * self.PIXELS_POR_BEAT) + self.MARGEM_DIREITA
        return max(self.LARGURA_MINIMA, largura)

    def preparar(self, eventos: Sequence[EventoMusical]) -> list[NotaParaRenderizacao]:
        return [self._preparar_nota(e) for e in eventos]

    def _preparar_nota(self, evento: EventoMusical) -> NotaParaRenderizacao:
        return NotaParaRenderizacao(
            x_inicio=self.MARGEM_ESQUERDA + evento.inicio.valor * self.PIXELS_POR_BEAT,
            x_fim=self.MARGEM_ESQUERDA + evento.fim.valor * self.PIXELS_POR_BEAT - self.ESPACO_ENTRE_NOTAS,
            y=self.calcular_y(evento.pitch.valor),
            cor=configuracao_da_voz(evento.voz).cor,
        )
