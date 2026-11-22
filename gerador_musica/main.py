"""Ponto de entrada: único lugar que conhece as implementações concretas (composição)."""
import tkinter as tk
from tkinter import messagebox

from gerador_musica.aplicacao.analisador_texto import AnalisadorTexto
from gerador_musica.aplicacao.controlador_musical import ControladorMusical
from gerador_musica.aplicacao.erros import ErroInicializacaoAudio
from gerador_musica.aplicacao.portas import MotorAudio, MotorAudioNulo
from gerador_musica.apresentacao.interface_tkinter import InterfaceGrafica
from gerador_musica.infraestrutura.arquivos_texto import ArquivosTexto
from gerador_musica.infraestrutura.audio_pygame import MotorAudioPygame
from gerador_musica.infraestrutura.exportador_midi import ExportadorMIDI


def criar_audio() -> MotorAudio:
    try:
        return MotorAudioPygame()
    except ErroInicializacaoAudio as exc:
        messagebox.showwarning(
            "Áudio indisponível",
            f"{exc}\n\nA reprodução ficará desativada; a exportação de MIDI continua funcionando.",
        )
        return MotorAudioNulo(str(exc))


def main() -> None:
    root = tk.Tk()
    controlador = ControladorMusical(
        analisador=AnalisadorTexto(),
        audio=criar_audio(),
        exportador=ExportadorMIDI(),
        armazenamento=ArquivosTexto(),
    )
    InterfaceGrafica(root, controlador)
    root.mainloop()


if __name__ == "__main__":
    main()
