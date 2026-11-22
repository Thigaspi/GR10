from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, messagebox

from gerador_musica.aplicacao.controlador_musical import ControladorMusical
from gerador_musica.aplicacao.erros import ErroGeradorMusica
from gerador_musica.apresentacao.visualizador_partitura import VisualizadorPartitura

TEXTO_EXEMPLO = "[0] C:2 D:2 E:1\n[2] A:3 B:3 C:2\n[4] F:4 G:4 A:2 > >\n[6] C:3 C:3 C:3"
AVISO_SEM_NOTAS = "O texto não gerou nenhuma nota musical válida."


class InterfaceGrafica:
    """Apenas monta a janela e delega todo o trabalho ao controlador."""

    def __init__(self, root: tk.Tk, controlador: ControladorMusical):
        self.root = root
        self.controlador = controlador
        self.root.title("Gerador de Música (Polifonia - 4 Vozes)")
        self.root.protocol("WM_DELETE_WINDOW", self.fechar)

        tk.Label(root, text="Cada linha é uma voz (V0 a V3). Sintaxe: Nota[#|b]:Duração (ex: A#:3, C:1)").pack(pady=5)

        self.text_area = tk.Text(root, height=8, width=80)
        self.text_area.pack(pady=5)
        self.text_area.insert(tk.END, TEXTO_EXEMPLO)

        self._criar_botoes()

        self.visualizador = VisualizadorPartitura(root)
        self.visualizador.frame.pack(pady=10, fill=tk.BOTH, expand=True)

    def _criar_botoes(self) -> None:
        frame = tk.Frame(self.root)
        frame.pack(pady=5)
        botoes = [
            dict(text="Carregar TXT", command=self.carregar_txt),
            dict(text="Salvar TXT", command=self.salvar_txt),
            dict(text="▶ Tocar", bg="lightgreen", command=lambda: self.tocar(reverso=False)),
            dict(text="◀ Tocar Reverso", bg="lightblue", command=lambda: self.tocar(reverso=True)),
            dict(text="■ Parar", bg="salmon", command=self.controlador.parar),
            dict(text="Exportar MIDI", command=self.exportar_midi),
        ]
        for coluna, opcoes in enumerate(botoes):
            tk.Button(frame, **opcoes).grid(row=0, column=coluna, padx=5)

    def _texto_atual(self) -> str:
        return self.text_area.get(1.0, tk.END)

    def carregar_txt(self) -> None:
        caminho = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt")])
        if not caminho:
            return
        try:
            texto = self.controlador.carregar_texto(caminho)
        except ErroGeradorMusica as exc:
            messagebox.showerror("Erro ao carregar", str(exc))
            return
        self.text_area.delete(1.0, tk.END)
        self.text_area.insert(tk.END, texto)

    def salvar_txt(self) -> None:
        caminho = filedialog.asksaveasfilename(defaultextension=".txt")
        if not caminho:
            return
        try:
            self.controlador.salvar_texto(caminho, self._texto_atual())
        except ErroGeradorMusica as exc:
            messagebox.showerror("Erro ao salvar", str(exc))

    def tocar(self, reverso: bool) -> None:
        resultado = self.controlador.analisar(self._texto_atual())
        if resultado.vazio:
            self.controlador.parar()
            messagebox.showinfo("Aviso", AVISO_SEM_NOTAS)
            return
        self.visualizador.atualizar(resultado.eventos)
        try:
            self.controlador.tocar(resultado, reverso)
        except ErroGeradorMusica as exc:
            messagebox.showerror("Erro de áudio", str(exc))

    def exportar_midi(self) -> None:
        resultado = self.controlador.analisar(self._texto_atual())
        if resultado.vazio:
            messagebox.showinfo("Aviso", AVISO_SEM_NOTAS)
            return
        caminho = filedialog.asksaveasfilename(defaultextension=".mid")
        if not caminho:
            return
        try:
            self.controlador.exportar(resultado, caminho)
        except ErroGeradorMusica as exc:
            messagebox.showerror("Erro ao exportar", str(exc))
            return
        messagebox.showinfo("Sucesso", "Arquivo MIDI exportado com sucesso!")

    def fechar(self) -> None:
        self.controlador.encerrar()
        self.root.destroy()
