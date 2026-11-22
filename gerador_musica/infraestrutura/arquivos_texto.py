from gerador_musica.aplicacao.erros import ErroArquivo


class ArquivosTexto:
    """Leitura e gravação de arquivos .txt em UTF-8."""

    def carregar(self, caminho: str) -> str:
        try:
            with open(caminho, "r", encoding="utf-8") as arquivo:
                return arquivo.read()
        except (OSError, UnicodeDecodeError) as exc:
            raise ErroArquivo(f"Não foi possível ler '{caminho}': {exc}") from exc

    def salvar(self, caminho: str, texto: str) -> None:
        try:
            with open(caminho, "w", encoding="utf-8") as arquivo:
                arquivo.write(texto)
        except OSError as exc:
            raise ErroArquivo(f"Não foi possível gravar '{caminho}': {exc.strerror or exc}") from exc
