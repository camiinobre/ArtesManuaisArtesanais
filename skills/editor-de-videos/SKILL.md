---
name: editor-de-videos
description: Use quando a pessoa pedir para editar, cortar, legendar ou exportar um vídeo em que ela aparece falando (Reels, TikTok, Shorts, YouTube), ou mencionar "errei" na gravação, legenda palavra a palavra, Whisper, FFmpeg ou HyperFrames. Também quando perguntar sobre animações por cima do vídeo (Remotion).
---

# Editor de vídeos

Fluxo fixo para transformar uma gravação falada em um vídeo cortado e legendado, sem tocar no original.
Ferramentas: FFmpeg (corte e exportação), faster-whisper (transcrição com tempo por palavra),
HyperFrames (legenda animada, renderiza em HTML). Tudo roda no computador da pessoa, sem conta.

A pessoa não programa. Explique cada passo em uma ou duas frases, em português simples. Antes de cada
comando, diga em uma frase o que ele faz. Avise antes de qualquer comando que peça a senha do computador.
Se algo falhar, diga o que aconteceu e o que vai tentar em seguida. Ao fim de cada etapa, diga o que foi
feito e espere o "pode seguir". Se a pessoa disser de saída que não quer aprovar nada no meio, siga até o
fim sem parar, mas registre na resposta final tudo o que ela aprovaria em cada parada: roteiro, dúvidas,
quadro da legenda.

Arquivos desta skill:

| Arquivo | Para quê |
| --- | --- |
| `marca.md` | Cores, fonte e posição da legenda. Preenchido uma vez; os scripts leem daqui. |
| `referencias/instalacao.md` | Conferir e instalar FFmpeg, Node 22+, Whisper, Git, Chrome e as skills do HyperFrames. |
| `referencias/comandos.md` | Os comandos de cada passo, na ordem, já testados. |
| `referencias/aprendizados.md` | O que funcionou e o que deu errado em cada edição. Atualize ao fim de cada vídeo. |
| `scripts/` | transcrever, planejar_corte, cortar, verificar_corte, montar_legenda, checar_pasta. |
| `modelos/gsap.min.js` | Biblioteca de animação copiada para cada projeto de legenda (sem internet). |
| `fontes/` | Baloo 2, Caveat e Nunito normal e itálico (Google Fonts, licença OFL). Só a fonte de `arquivo_fonte` (em `marca.md`) é copiada para `assets/fonts/` de cada projeto. |
| `painel/` | Painel local opcional (Windows): `Abrir painel do editor.cmd` abre o editor em `http://127.0.0.1:4321`. Leia `painel/LEIA-ME.md`. |
| `kit-de-marca/logo.webp` | Logo da marca, usado quando não há `kit-de-marca/` na pasta aberta. Nunca alterar. |

Se `marca.md` ainda tiver os valores entre `< >`, pergunte uma única vez: as duas cores, qual é o fundo
e qual é a letra da legenda, e a fonte. Fonte gratuita: baixe o arquivo para `fontes/`. Fonte paga: peça o
arquivo ou sugira uma gratuita parecida. Fontes que o HyperFrames já traz (Montserrat, Poppins, Inter,
Roboto, Open Sans, Lato, Oswald, Nunito, Outfit e outras listadas em `marca.md`) não precisam de arquivo.

## Antes de editar

1. Faça três perguntas: onde o vídeo será publicado (Instagram, TikTok ou YouTube); o que a pessoa quer
   que o espectador faça ao final; se quer legendas ou só o corte limpo. A segunda resposta serve para
   conferir a chamada final, que é a última frase falada no vídeo. Nunca invente outra chamada. Se a frase
   falada não combina com a resposta, avise.
2. Nunca altere o arquivo original. Rode `python scripts/checar_pasta.py` e copie o vídeo para
   `~/Videos-editados/<nome-do-video>/original.<ext>`. A pasta precisa estar fora de iCloud, OneDrive,
   Dropbox e Google Drive: arquivos grandes falham durante a sincronização.

## O corte

3. Transcreva com `scripts/transcrever.py` rodado pelo Python do ambiente do Whisper (`~/.venvs/whisper`;
   se a pessoa indicar outro caminho ou uma variável como `WHISPER_PY`, use o caminho literal, mesmo que a
   variável chegue vazia ao terminal), sempre em português do Brasil, modelo `large-v3-turbo`
   rodando na CPU (funciona em qualquer Mac ou Windows; `--gpu` só com placa NVIDIA). Se o modelo não
   carregar, o script cai para `small` sozinho e avisa. O primeiro uso baixa cerca de 1,6 GB.
4. Rode `scripts/planejar_corte.py`. Ele aplica a regra do "errei": a pessoa fala "errei" logo depois da
   frase errada e repete a frase; vale sempre a última versão. Frase repetida sem "errei": fica a última
   e a pessoa é avisada (sai na lista de dúvidas).
5. Antes de cortar, escreva o roteiro limpo a partir de `plano.md`: o texto que fica, separado em gancho,
   desenvolvimento e chamada final. Liste o que sai e as dúvidas. Nomes, marcas, comandos e a palavra
   que a pessoa pede para comentar costumam sair errados na transcrição: mostre como entendeu cada um.
   Só corte depois do "pode". Então marque `"aprovado": true` no `plano.json`.
6. `scripts/cortar.py` tira o ar, nunca um pedaço de palavra. Pausas acima de 0,5 s saem; entre frases
   fica um respiro de cerca de 0,2 s; cada trecho termina 0,15 s depois do fim da fala, para não comer o
   "s" ou o "t" final. As pausas vêm do silêncio medido no áudio (FFmpeg silencedetect), não só do tempo
   das palavras. Mantém os quadros por segundo da gravação.
7. Transcreva o vídeo cortado e rode `scripts/verificar_corte.py` contra o plano aprovado. Se alguma
   palavra sumiu, ajuste os trechos no `plano.json` e corte de novo antes de mostrar.

## A legenda

8. A legenda repete o que foi falado, sem reescrever: corrija só a grafia. Números de um a nove por
   extenso. Comando falado ("barra doctor") vira como se digita (`/doctor`). O montador já faz os dois;
   revise `legenda.json` (campo `exibir`) e rode o montador de novo com `--so-html`.
9. `scripts/montar_legenda.py` monta o projeto HyperFrames: o vídeo ao fundo e blocos de até três
   palavras, destacando a palavra que está sendo dita, da primeira à última palavra, abaixo do queixo e
   sem cobrir a boca. Cores e fonte vêm de `marca.md`. Se existir a pasta `kit-de-marca` na pasta onde o
   Claude foi aberto, passe o logo de lá com `--logo`; senão, use `kit-de-marca/logo.webp` desta skill.
   Antes de exportar: `npx hyperframes check --json` (o JSON limpo fica em
   `.hyperframes/artifacts/checks/`, se o terminal misturar o log), depois `npx hyperframes snapshot
   --at <segundo>` e mostre o quadro à pessoa. Ajuste `posicao_legenda_*` em
   `marca.md` se a legenda cobrir a boca.

## A entrega

10. Formato: vertical 1080x1920 para Reels, TikTok e Shorts; horizontal 1920x1080 para YouTube. Mesmos
    quadros por segundo da gravação. Se a gravação tiver resolução menor que o formato, avise. O arquivo
    final chama-se `final-vertical.mp4` ou `final-horizontal.mp4`, na pasta do vídeo. Sem legenda, quem
    gera o final é o próprio `cortar.py` com `--formato`.
11. Imagem escura ou granulada: corrija o que der (FFmpeg `eq`/`hqdn3d`, ver `comandos.md`), diga com
    franqueza como ficou e avise se vale regravar.
12. Ao terminar, informe o caminho completo do arquivo e lembre a pessoa de assistir ao vídeo inteiro antes
    de publicar. Depois da aprovação (ou já na resposta final, no modo sem paradas), liste os arquivos
    pesados que sobraram, com o tamanho de cada um, e pergunte o que pode ir para a lixeira. O original e o
    vídeo final nunca entram nessa lista. Nunca apague nada sem o "pode".

Ao fim de cada edição, anote em `referencias/aprendizados.md` os comandos e ajustes que funcionaram.

## Animações soltas por cima do vídeo (não instalado)

Figurinhas, palavras grandes, telas de passagem entre assuntos: a pessoa decidiu que o caminho é o
Remotion (remotion.dev), um segundo motor de animação que roda no computador, ao lado do HyperFrames.
Responda com essa decisão, não com uma alternativa: o HyperFrames fica só para a legenda, mesmo que ele
também consiga animar. Antes de instalar, avise da licença: gratuito para pessoas e para empresas com
até três funcionários; acima disso, a empresa precisa de uma licença paga. Instale só depois do "pode".
