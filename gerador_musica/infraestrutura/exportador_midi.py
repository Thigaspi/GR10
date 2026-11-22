from __future__ import annotations

from typing import Sequence

from midiutil import MIDIFile

from gerador_musica.aplicacao.erros import ErroExportacao
from gerador_musica.dominio.configuracao_voz import NUMERO_VOZES
from gerador_musica.dominio.eventos import EventoMusical
from gerador_musica.dominio.notas import Tempo


class ExportadorMIDI:
    """Grava os eventos em um arquivo .mid, com um canal MIDI por voz."""

    def salvar(self, eventos: Sequence[EventoMusical], tempo: Tempo, caminho: str) -> None:
        midi = self._montar(eventos, tempo)
        try:
            with open(caminho, "wb") as arquivo:
                midi.writeFile(arquivo)
        except OSError as exc:
            raise ErroExportacao(f"Não foi possível gravar o arquivo MIDI '{caminho}': {exc.strerror or exc}") from exc

    @staticmethod
    def _montar(eventos: Sequence[EventoMusical], tempo: Tempo) -> MIDIFile:
        midi = MIDIFile(1)
        midi.addTempo(0, 0, tempo.bpm)
        instrumento_por_canal: dict[int, int] = {}
        for evento in sorted(eventos, key=lambda e: e.inicio):
            canal = evento.voz % NUMERO_VOZES
            if instrumento_por_canal.get(canal) != evento.instrumento.valor:
                # O program change precisa estar no instante da nota, senão o último
                # instrumento da música valeria para todas as notas.
                midi.addProgramChange(0, canal, evento.inicio.valor, evento.instrumento.valor)
                instrumento_por_canal[canal] = evento.instrumento.valor
            midi.addNote(0, canal, evento.pitch.valor, evento.inicio.valor,
                         evento.duracao.valor, evento.volume.valor)
        return midi
