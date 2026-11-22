# Gerador de Música a partir de Texto (GR10)

Cada linha do texto é uma voz (até 4); cada caractere é um comando musical
(notas `C D E F G A B`, acidentes `#`/`b`, duração `:1`–`:7`, atraso `[n]`, oitava `?`/`V`,
BPM `>`/`<`, instrumentos `! ; , O I U` e dígitos, volume com espaço).

## Executar

```bash
pip install -r requirements.txt
python Trabdesensoft202602.py      # ou: python -m gerador_musica.main
```

Sem dispositivo MIDI o app abre normalmente, avisa e mantém partitura e exportação de `.mid`.

## Testes

```bash
python -m unittest discover -s tests -t .
```

(`test_exportador_midi` requer `mido`; `test_audio_pygame` requer `pygame`. Sem eles, são ignorados.)

## Estrutura

```
gerador_musica/
├── dominio/          # regras puras: Pitch, Volume, Oitava, Beat, Tempo, Instrumento,
│                     #   EventoMusical e configuração das vozes (fonte única)
├── aplicacao/        # AnalisadorTexto (parser), ControladorMusical, portas (Protocols), erros
├── infraestrutura/   # Pygame (áudio), midiutil (exportação), arquivos TXT
├── apresentacao/     # Tkinter: interface, visualizador e preparador de partitura
└── main.py           # único ponto que monta (injeta) as dependências concretas
```

`dominio` e `aplicacao` não importam Tkinter, Pygame nem midiutil, então são testáveis isoladamente.

Caso tenham algum problema de acesso ou algo parecido mande mensagem que responderei o quanto antes e peço desculpas pelo inconveniente.
