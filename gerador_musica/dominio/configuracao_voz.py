from __future__ import annotations

from dataclasses import dataclass

from gerador_musica.dominio.notas import (
    CORNE_INGLES, CRAVO, ORGAO_DE_PALHETA, PIANO, Instrumento, Oitava, Volume,
)


@dataclass(frozen=True)
class ConfiguracaoVoz:
    oitava: Oitava
    volume: Volume
    instrumento: Instrumento
    cor: str


# Fonte única de verdade: o parser usa oitava/volume/instrumento e a
# visualização usa a cor. Cada linha do texto é uma voz.
CONFIGURACOES_VOZ = (
    ConfiguracaoVoz(Oitava(6), Volume(100), CRAVO, "#4da6ff"),
    ConfiguracaoVoz(Oitava(5), Volume(80), ORGAO_DE_PALHETA, "#5cd65c"),
    ConfiguracaoVoz(Oitava(4), Volume(60), PIANO, "#ff6666"),
    ConfiguracaoVoz(Oitava(3), Volume(40), CORNE_INGLES, "#d279d2"),
)
NUMERO_VOZES = len(CONFIGURACOES_VOZ)


def configuracao_da_voz(indice: int) -> ConfiguracaoVoz:
    return CONFIGURACOES_VOZ[indice % NUMERO_VOZES]
