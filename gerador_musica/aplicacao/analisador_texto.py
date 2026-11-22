"""Interpretação do texto: cada linha é uma voz e cada caractere é um comando."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Callable

from gerador_musica.dominio.configuracao_voz import (
    NUMERO_VOZES, ConfiguracaoVoz, configuracao_da_voz,
)
from gerador_musica.dominio.eventos import EventoMusical
from gerador_musica.dominio.notas import (
    DULCIMER, GUITARRA, STEEL_DRUMS, VIOLINO_FIDDLE,
    Beat, Instrumento, Oitava, Pitch, Tempo, Volume,
)

NOTAS_BASE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
ACIDENTES = {"#": 1, "b": -1}
DURACOES = {
    "1": Beat(4.0), "2": Beat(2.0), "3": Beat(1.0), "4": Beat(0.5),
    "5": Beat(0.25), "6": Beat(0.125), "7": Beat(0.0625),
}
DURACAO_PADRAO = Beat(1.0)
PAUSAS = frozenset("abcdefg")
PADRAO_ATRASO = re.compile(r"^\[(\d+)\]\s*")


@dataclass
class EstadoGlobal:
    """Estado compartilhado por todas as vozes (hoje, apenas o andamento)."""

    tempo: Tempo = field(default_factory=Tempo)

    def aumentar_bpm(self) -> None:
        self.tempo = self.tempo.aumentar()

    def reduzir_bpm(self) -> None:
        self.tempo = self.tempo.reduzir()


@dataclass
class ContextoVoz:
    """Estado mutável de uma voz enquanto sua linha é interpretada."""

    voz: int
    configuracao: ConfiguracaoVoz
    oitava: Oitava
    volume: Volume
    instrumento: Instrumento
    posicao: Beat = Beat(0.0)
    ultima_nota: Pitch | None = None

    @classmethod
    def para_voz(cls, voz: int) -> ContextoVoz:
        config = configuracao_da_voz(voz)
        return cls(voz=voz, configuracao=config, oitava=config.oitava,
                   volume=config.volume, instrumento=config.instrumento)

    def dobrar_volume(self) -> None:
        self.volume = self.volume.dobrar()

    def trocar_instrumento(self, instrumento: Instrumento) -> None:
        self.instrumento = instrumento

    def subir_oitava(self) -> None:
        self.oitava = self.oitava.subir(self.configuracao.oitava)

    def descer_oitava(self) -> None:
        self.oitava = self.oitava.descer()

    def avancar(self, duracao: Beat) -> None:
        self.posicao = self.posicao + duracao

    def criar_evento(self, pitch: Pitch, duracao: Beat) -> EventoMusical:
        return EventoMusical(pitch, self.posicao, duracao, self.volume, self.instrumento, self.voz)


Comando = Callable[[ContextoVoz, EstadoGlobal], None]


def _trocar_para(instrumento: Instrumento) -> Comando:
    return lambda voz, _estado: voz.trocar_instrumento(instrumento)


# Comandos de um caractere só. Para criar um novo, basta registrá-lo aqui.
COMANDOS: dict[str, Comando] = {
    " ": lambda voz, _estado: voz.dobrar_volume(),
    "!": _trocar_para(GUITARRA),
    ";": _trocar_para(DULCIMER),
    ",": _trocar_para(STEEL_DRUMS),
    "?": lambda voz, _estado: voz.subir_oitava(),
    "V": lambda voz, _estado: voz.descer_oitava(),
    ">": lambda _voz, estado: estado.aumentar_bpm(),
    "<": lambda _voz, estado: estado.reduzir_bpm(),
    **{vogal: _trocar_para(VIOLINO_FIDDLE) for vogal in "OoIiUu"},
}


class InterpretadorLinha:
    """Interpreta uma única linha (uma voz), produzindo seus eventos musicais."""

    def __init__(self, linha: str, voz: ContextoVoz, estado: EstadoGlobal):
        self._linha = linha
        self._voz = voz
        self._estado = estado
        self._indice = 0
        self._eventos: list[EventoMusical] = []

    def interpretar(self) -> list[EventoMusical]:
        while self._indice < len(self._linha):
            self._processar(self._linha[self._indice])
            self._indice += 1
        return self._eventos

    def _processar(self, char: str) -> None:
        if char in NOTAS_BASE:
            self._interpretar_nota(char)
        elif char in COMANDOS:
            COMANDOS[char](self._voz, self._estado)
        elif char.isdecimal():
            self._interpretar_digito(char)
        elif char in PAUSAS:
            self._interpretar_pausa()
        elif char.isalpha():
            self._repetir_ultima_nota()

    def _espiar(self, deslocamento: int) -> str:
        posicao = self._indice + deslocamento
        return self._linha[posicao] if 0 <= posicao < len(self._linha) else ""

    def _ler_acidente(self) -> int:
        seguinte = self._espiar(1)
        if seguinte in ACIDENTES:
            self._indice += 1
            return ACIDENTES[seguinte]
        return 0

    def _ler_duracao(self) -> Beat:
        if self._espiar(1) == ":" and self._espiar(2) in DURACOES:
            duracao = DURACOES[self._espiar(2)]
            self._indice += 2
            return duracao
        return DURACAO_PADRAO

    def _interpretar_nota(self, char: str) -> None:
        voz = self._voz
        acidente = self._ler_acidente()
        duracao = self._ler_duracao()
        pitch = Pitch.tentar_de_nota(NOTAS_BASE[char], voz.oitava, acidente)
        if pitch is None:  # fora da faixa MIDI: vira silêncio em vez de quebrar a reprodução
            voz.ultima_nota = None
        else:
            self._registrar(pitch, duracao)
        voz.avancar(duracao)

    def _registrar(self, pitch: Pitch, duracao: Beat) -> None:
        self._eventos.append(self._voz.criar_evento(pitch, duracao))
        self._voz.ultima_nota = pitch

    def _interpretar_digito(self, char: str) -> None:
        if self._espiar(-1) == ":":  # dígito que pertence à duração de uma nota
            return
        digito = int(char)
        if digito % 2 == 0:
            self._voz.trocar_instrumento(self._voz.instrumento.somar(digito))
        else:
            self._voz.trocar_instrumento(DULCIMER)

    def _interpretar_pausa(self) -> None:
        self._voz.ultima_nota = None
        self._voz.avancar(DURACAO_PADRAO)

    def _repetir_ultima_nota(self) -> None:
        if self._voz.ultima_nota is not None:
            self._registrar(self._voz.ultima_nota, DURACAO_PADRAO)
        self._voz.avancar(DURACAO_PADRAO)


@dataclass(frozen=True)
class ResultadoAnalise:
    eventos: tuple[EventoMusical, ...]
    tempo: Tempo

    @property
    def vazio(self) -> bool:
        return not self.eventos


class AnalisadorTexto:
    """Converte o texto digitado em eventos musicais e andamento."""

    def parse(self, texto: str) -> ResultadoAnalise:
        estado = EstadoGlobal()
        eventos: list[EventoMusical] = []
        for indice, linha in enumerate(texto.split("\n")):
            if not linha.strip():
                continue
            voz = ContextoVoz.para_voz(indice % NUMERO_VOZES)
            linha = self._aplicar_atraso(linha, voz)
            eventos.extend(InterpretadorLinha(linha, voz, estado).interpretar())
        return ResultadoAnalise(tuple(eventos), estado.tempo)

    @staticmethod
    def _aplicar_atraso(linha: str, voz: ContextoVoz) -> str:
        """Consome o prefixo `[n]` (atraso em beats) e devolve o restante da linha."""
        correspondencia = PADRAO_ATRASO.match(linha)
        if not correspondencia:
            return linha
        voz.avancar(Beat(float(correspondencia.group(1))))
        return linha[correspondencia.end():]
