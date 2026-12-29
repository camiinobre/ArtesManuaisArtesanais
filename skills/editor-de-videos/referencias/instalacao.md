# Instalação (etapas 1 e 2)

Primeiro descubra o sistema: `uname -s` responde `Darwin` no Mac; no Windows o terminal é o PowerShell
(`$PSVersionTable` responde). Use só os comandos do sistema certo. Avise antes de qualquer comando que peça
a senha do computador (no Mac, o Homebrew e o instalador do Chrome pedem; no Windows, o winget pode abrir
uma janela de confirmação). Se uma instalação abrir uma janela do sistema pedindo para instalar outras
ferramentas (ex.: "Command Line Tools" no Mac), pare e avise antes de continuar.

## O que conferir

| Programa | Conferir | Mac (Homebrew) | Windows (winget, PowerShell) |
| --- | --- | --- | --- |
| FFmpeg | `ffmpeg -version` | `brew install ffmpeg` | `winget install Gyan.FFmpeg` |
| Node.js 22+ | `node -v` | `brew install node@22` e `brew link --overwrite node@22` | `winget install OpenJS.NodeJS.LTS` |
| Python 3.10+ | `python3 --version` | `brew install python@3.12` | `winget install Python.Python.3.12` |
| Git | `git --version` | `brew install git` | `winget install Git.Git` |
| Google Chrome | Mac: `ls /Applications/Google\ Chrome.app`; Win: `Get-Command chrome` ou `Test-Path "$env:ProgramFiles\Google\Chrome\Application\chrome.exe"` | `brew install --cask google-chrome` | `winget install Google.Chrome` |

Mac sem Homebrew: `brew -v` falha. Instalar pede a senha: avise antes. Comando oficial em https://brew.sh.
Windows: feche e reabra o PowerShell depois de instalar, para o PATH atualizar.

## Whisper (sem custo por uso, em ambiente Python isolado)

```bash
# Mac / Linux
python3 -m venv ~/.venvs/whisper
~/.venvs/whisper/bin/pip install --upgrade pip faster-whisper
~/.venvs/whisper/bin/python -c "import faster_whisper; print('ok')"
```
```powershell
# Windows
python -m venv $HOME\.venvs\whisper
& $HOME\.venvs\whisper\Scripts\pip install --upgrade pip faster-whisper
& $HOME\.venvs\whisper\Scripts\python -c "import faster_whisper; print('ok')"
```

Use sempre esse Python para rodar `scripts/transcrever.py`. O modelo `large-v3-turbo` (cerca de 1,6 GB)
baixa no primeiro uso. Se o computador tiver menos de 8 GB de memória livre ou a transcrição travar, use
`--modelo small`. Sem placa de vídeo, 30 s de fala levam de 1 a 3 minutos no turbo; o small é bem mais rápido
e erra mais em nomes e comandos.

## HyperFrames (etapa 2)

```bash
npx hyperframes telemetry disable
npx hyperframes telemetry status        # deve dizer "disabled"; se não, exporte HYPERFRAMES_NO_TELEMETRY=1
npx hyperframes skills update           # instala o conjunto principal de skills
```

Se acusar falha ao acessar o GitHub, confira a internet e tente de novo, no máximo duas vezes.
Depois confira `~/.claude/skills` (Mac) ou `%USERPROFILE%\.claude\skills` (Windows). Se as skills não
estiverem lá, copie de `.agents/skills` (na pasta do usuário ou na pasta do projeto) para lá.

Não crie conta na HeyGen nem instale o aplicativo de computador do HyperFrames; nada aqui precisa de conta.
Se algum comando sugerir "sign in", "cloud render" ou o app, ignore.

Conjunto principal instalado por `skills update` (versão 0.9.x):

| Skill | Para que serve |
| --- | --- |
| `/hyperframes` | A principal: regras de como montar o HTML do vídeo, legendas e sobreposições. Leia primeiro. |
| `/hyperframes-cli` | Os comandos: `check`, `snapshot` (quadro), `preview`, `render`, e como ler os erros. |
| `/hyperframes-registry` | Catálogo de blocos prontos (transições, títulos, estilos de legenda). |
| `/media-use` | Obter ou tratar mídia: música, imagens, cor da imagem, remover fundo. Parte usa HeyGen (não usar). |
| `/reverse-any-video` | Recriar um vídeo existente como projeto editável. Precisa do plano pago: não usar. |
| `/style-sampling` | Episódios em estilos prontos. Precisa do plano pago: não usar. |

Também pede `npx hyperframes browser ensure` se o Chrome não for encontrado pelo HyperFrames.
