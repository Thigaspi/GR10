from __future__ import annotations

import threading
import time
from typing import Sequence

import pygame.midi

from gerador_musica.aplicacao.erros import ErroInicializacaoAudio
from gerador_musica.dominio.configuracao_voz import NUMERO_VOZES
from gerador_musica.dominio.eventos import EventoMusical, duracao_total
from gerador_musica.dominio.notas import Tempo

_ERROS_PYGAME = (pygame.error, pygame.midi.MidiException)


class MotorAudioPygame:
    """Toca eventos pela saída MIDI padrão. Cada voz usa o seu próprio canal MIDI."""

    disponivel = True
    motivo_indisponivel = ""

    TEMPO_LIMITE_INICIALIZACAO = 5.0  # segundos

    def __init__(self):
        self._parar = threading.Event()
        self._trava = threading.Lock()
        self._saida = None

        pygame.init()
        self._saida = self._abrir_saida_com_limite()

    def _abrir_saida_com_limite(self):
        """Abre a saída MIDI sem deixar um driver travado congelar o aplicativo.

        O PortMidi pode bloquear indefinidamente (visto no Windows com certos
        drivers/dispositivos virtuais). Por isso a abertura roda em outra thread,
        com tempo limite; se estourar, o app segue sem áudio.
        """
        resultado: dict = {}

        def trabalho():
            try:
                resultado["saida"] = self._abrir_saida()
            except BaseException as exc:  # repassado à thread principal
                resultado["erro"] = exc

        thread = threading.Thread(target=trabalho, daemon=True)
        thread.start()
        thread.join(self.TEMPO_LIMITE_INICIALIZACAO)
        if thread.is_alive():
            raise ErroInicializacaoAudio(
                f"O sistema MIDI não respondeu em {self.TEMPO_LIMITE_INICIALIZACAO:.0f} s "
                "(algum driver ou dispositivo MIDI pode estar travado)."
            )
        if "erro" in resultado:
            raise resultado["erro"]
        return resultado["saida"]

    @staticmethod
    def _abrir_saida():
        try:
            pygame.midi.init()
            porta = pygame.midi.get_default_output_id()
            if porta == -1:
                raise ErroInicializacaoAudio("Nenhum dispositivo de saída MIDI foi encontrado.")
            return pygame.midi.Output(porta)
        except _ERROS_PYGAME as exc:
            pygame.midi.quit()
            raise ErroInicializacaoAudio(f"Não foi possível inicializar o dispositivo MIDI: {exc}") from exc
        except ErroInicializacaoAudio:
            pygame.midi.quit()
            raise

    def tocar(self, eventos: Sequence[EventoMusical], tempo: Tempo, reverso: bool = False) -> None:
        if self._saida is None or not eventos:
            return
        self._parar.clear()

        eventos_ordenados = sorted(self._preparar(eventos, reverso), key=lambda e: e.inicio)
        instrumento_por_canal: dict[int, int] = {}
        inicio_real = time.monotonic()

        for evento in eventos_ordenados:
            alvo = inicio_real + evento.inicio.em_segundos(tempo)
            if self._parar.wait(timeout=max(0.0, alvo - time.monotonic())):
                return

            canal = evento.voz % NUMERO_VOZES
            with self._trava:
                if self._saida is None:
                    return
                if instrumento_por_canal.get(canal) != evento.instrumento.valor:
                    self._saida.set_instrument(evento.instrumento.valor, canal)
                    instrumento_por_canal[canal] = evento.instrumento.valor
                self._saida.note_on(evento.pitch.valor, evento.volume.valor, canal)

            desligar = threading.Timer(
                evento.duracao.em_segundos(tempo), self._desligar_nota, args=(evento.pitch.valor, canal)
            )
            desligar.daemon = True
            desligar.start()

    @staticmethod
    def _preparar(eventos: Sequence[EventoMusical], reverso: bool) -> list[EventoMusical]:
        if not reverso:
            return list(eventos)
        total = duracao_total(eventos)
        return [e.refletido(total) for e in eventos]

    def _desligar_nota(self, pitch: int, canal: int) -> None:
        with self._trava:
            if self._saida is not None:
                self._saida.note_off(pitch, 0, canal)

    def parar(self) -> None:
        self._parar.set()
        with self._trava:
            if self._saida is None:
                return
            for canal in range(NUMERO_VOZES):
                for pitch in range(128):
                    self._saida.note_off(pitch, 0, canal)

    def fechar(self) -> None:
        self.parar()
        with self._trava:
            if self._saida is not None:
                self._saida.close()
                self._saida = None
        pygame.midi.quit()
