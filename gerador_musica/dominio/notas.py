"""Objetos de valor do domínio musical (Pitch, Volume, Oitava, Beat, Tempo, Instrumento).

Cada tipo valida a própria faixa de valores e concentra as operações que antes
estavam espalhadas pelo parser, pelo motor de áudio e pela interface.
"""
from __future__ import annotations

from dataclasses import dataclass

MIDI_MIN = 0
MIDI_MAX = 127


@dataclass(frozen=True, order=True)
class Pitch:
    """Altura de uma nota MIDI (0-127)."""

    valor: int

    def __post_init__(self):
        if not MIDI_MIN <= self.valor <= MIDI_MAX:
            raise ValueError(f"Pitch deve estar entre {MIDI_MIN} e {MIDI_MAX}, recebido: {self.valor}")

    @classmethod
    def tentar_de_nota(cls, semitom_base: int, oitava: Oitava, acidente: int = 0) -> Pitch | None:
        """Converte nota + oitava + acidente em Pitch; devolve None se sair da faixa MIDI."""
        valor = (oitava.valor + 1) * 12 + semitom_base + acidente
        return cls(valor) if MIDI_MIN <= valor <= MIDI_MAX else None


DO_CENTRAL = Pitch(60)


@dataclass(frozen=True)
class Volume:
    """Intensidade (velocity) MIDI (0-127)."""

    valor: int

    def __post_init__(self):
        if not MIDI_MIN <= self.valor <= MIDI_MAX:
            raise ValueError(f"Volume deve estar entre {MIDI_MIN} e {MIDI_MAX}, recebido: {self.valor}")

    def dobrar(self) -> Volume:
        return Volume(min(MIDI_MAX, self.valor * 2))


@dataclass(frozen=True)
class Oitava:
    """Oitava usada pelo parser (0-9)."""

    MINIMA = 0
    MAXIMA = 9

    valor: int

    def __post_init__(self):
        if not self.MINIMA <= self.valor <= self.MAXIMA:
            raise ValueError(f"Oitava deve estar entre {self.MINIMA} e {self.MAXIMA}, recebido: {self.valor}")

    def subir(self, padrao: Oitava) -> Oitava:
        """Sobe uma oitava; ao ultrapassar o limite, volta para a oitava padrão da voz."""
        proxima = self.valor + 1
        return padrao if proxima > self.MAXIMA else Oitava(proxima)

    def descer(self) -> Oitava:
        return Oitava(max(self.MINIMA, self.valor - 1))


@dataclass(frozen=True, order=True)
class Beat:
    """Posição ou duração medida em tempos (beats). Nunca negativa."""

    valor: float = 0.0

    def __post_init__(self):
        if self.valor < 0:
            raise ValueError(f"Beat não pode ser negativo, recebido: {self.valor}")

    def __add__(self, outro: Beat) -> Beat:
        return Beat(self.valor + outro.valor)

    def __sub__(self, outro: Beat) -> Beat:
        return Beat(self.valor - outro.valor)

    def em_segundos(self, tempo: Tempo) -> float:
        return self.valor * tempo.segundos_por_beat


@dataclass(frozen=True)
class Tempo:
    """Andamento em batidas por minuto."""

    PADRAO = 120
    MINIMO = 10
    PASSO = 10

    bpm: int = PADRAO

    def __post_init__(self):
        if self.bpm < self.MINIMO:
            raise ValueError(f"BPM deve ser pelo menos {self.MINIMO}, recebido: {self.bpm}")

    @property
    def segundos_por_beat(self) -> float:
        return 60.0 / self.bpm

    def aumentar(self) -> Tempo:
        return Tempo(self.bpm + self.PASSO)

    def reduzir(self) -> Tempo:
        return Tempo(max(self.MINIMO, self.bpm - self.PASSO))


@dataclass(frozen=True)
class Instrumento:
    """Programa MIDI (General MIDI, 0-127)."""

    valor: int

    def __post_init__(self):
        if not MIDI_MIN <= self.valor <= MIDI_MAX:
            raise ValueError(f"Instrumento deve estar entre {MIDI_MIN} e {MIDI_MAX}, recebido: {self.valor}")

    def somar(self, deslocamento: int) -> Instrumento:
        """Avança na tabela de instrumentos, dando a volta em 128."""
        return Instrumento((self.valor + deslocamento) % (MIDI_MAX + 1))


# Nomes conforme a tabela General MIDI (programas numerados a partir de 0).
PIANO = Instrumento(0)
CRAVO = Instrumento(6)
DULCIMER = Instrumento(15)
ORGAO_DE_PALHETA = Instrumento(20)
GUITARRA = Instrumento(24)
CORNE_INGLES = Instrumento(70)
VIOLINO_FIDDLE = Instrumento(110)
STEEL_DRUMS = Instrumento(114)
