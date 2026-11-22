from __future__ import annotations

import tkinter as tk
from typing import Sequence

from gerador_musica.apresentacao.preparador_partitura import PreparadorDePartitura
from gerador_musica.dominio.eventos import EventoMusical
from gerador_musica.dominio.notas import DO_CENTRAL


class VisualizadorPartitura:
    """Widget Tkinter (canvas + barra de rolagem) que desenha a partitura."""

    def __init__(self, master: tk.Misc, preparador: PreparadorDePartitura | None = None):
        self._preparador = preparador or PreparadorDePartitura()
        self.frame = tk.Frame(master)
        self._canvas = tk.Canvas(self.frame, height=self._preparador.ALTURA, width=self._preparador.LARGURA_MINIMA,
                                 bg="#2b2b2b", relief="sunken", borderwidth=2)
        barra = tk.Scrollbar(self.frame, orient=tk.HORIZONTAL, command=self._canvas.xview)
        self._canvas.configure(xscrollcommand=barra.set)
        self._canvas.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        barra.pack(side=tk.BOTTOM, fill=tk.X)
        self._desenhar_base(self._preparador.LARGURA_MINIMA)

    def atualizar(self, eventos: Sequence[EventoMusical]) -> None:
        if not eventos:
            return
        largura = self._preparador.calcular_largura_total(eventos)
        self._canvas.config(scrollregion=(0, 0, largura, self._preparador.ALTURA))
        self._desenhar_base(largura)
        for nota in self._preparador.preparar(eventos):
            self._canvas.create_rectangle(nota.x_inicio, nota.y - 3, nota.x_fim, nota.y + 3,
                                          fill=nota.cor, outline="black")

    def _desenhar_base(self, largura: int) -> None:
        p = self._preparador
        self._canvas.delete("all")
        for pitch in p.LINHAS_CLAVE_SOL + p.LINHAS_CLAVE_FA:
            y = p.calcular_y(pitch)
            self._canvas.create_line(0, y, largura, y, fill="#555")
        # Dó central tracejado como referência visual
        y_do_central = p.calcular_y(DO_CENTRAL.valor)
        self._canvas.create_line(0, y_do_central, largura, y_do_central, fill="#888", dash=(4, 4))
