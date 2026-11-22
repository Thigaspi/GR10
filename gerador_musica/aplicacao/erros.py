class ErroGeradorMusica(Exception):
    """Base de todos os erros esperados da aplicação (a interface pode tratá-los de uma vez)."""


class ErroInicializacaoAudio(ErroGeradorMusica):
    """Não foi possível inicializar o dispositivo de saída MIDI."""


class ErroAudioIndisponivel(ErroGeradorMusica):
    """A reprodução foi pedida, mas não há dispositivo de áudio em uso."""


class ErroArquivo(ErroGeradorMusica):
    """Falha ao ler ou gravar um arquivo de texto."""


class ErroExportacao(ErroGeradorMusica):
    """Falha ao exportar o arquivo MIDI."""
