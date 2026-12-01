# Aprendizados

Anote aqui, ao fim de cada edição, o que funcionou, o que falhou e o ajuste que resolveu. Data, vídeo, nota.

## 2026-11-13 · teste em ambiente Linux (sem o computador da pessoa)

- Pipeline completo testado com vídeo sintético: planejar_corte (regra do "errei" achou a frase repetida
  por semelhança), cortar (manteve 30 fps, 4,6 s), verificar_corte (100%), montar_legenda, HyperFrames
  `check` ok, `snapshot` e `render` (1080x1920, 30 fps, com áudio). Render de 4,6 s levou 10 s.
- HyperFrames NÃO carrega o GSAP sozinho: sem `<script src>` o lint acusa `missing_gsap_script`. Carregar
  de CDN falhou sem internet no Chrome. Solução: `modelos/gsap.min.js` copiado para `assets/` do projeto.
- O lint pede sub-composição: a legenda fica em `compositions/legenda.html` dentro de `<template>`, host com
  `data-track-kind="captions"`; o vídeo fica na raiz com `data-has-audio="true"` (sem isso o som some ou o
  lint falha).
- Avisos esperados e inofensivos: `timeline_track_too_dense` (muitos blocos num track) e `line_unread`
  (bloco de 3 palavras na tela por menos de 1 s: é o ritmo da fala, legenda palavra a palavra é assim).
- Palavra destacada com `scale` maior que 1.06 come o espaço entre palavras; `margin: 0 0.08em` resolve.
- `data-fps` na raiz mantém os fps da gravação no render.
- Whisper (faster-whisper) não foi testado aqui: sem áudio de fala. Primeiro uso real: anotar tempo de
  transcrição, modelo que carregou e palavras que saíram erradas (nomes, comandos).
- `npx hyperframes telemetry disable` existe; versões antigas (0.7.78) não gravavam a escolha. Conferir com
  `telemetry status`; se falhar, `HYPERFRAMES_NO_TELEMETRY=1` no ambiente.

## 2026-11-30 · marca aplicada

- Cores e fontes vieram do site da marca (repositório ArtesManuaisArtesanais, `index.html`): hibisco #7120BA
  (fundo), branco (letra), girassol #FCD71A (destaque). Fonte da legenda: Baloo 2; Caveat foi testada e lê pior
  em blocos de 3 palavras (manuscrita). Os dois quadros foram renderizados e aprovados no HyperFrames `check`.
- Fontes variáveis (Baloo2[wght].ttf, Caveat[wght].ttf) funcionam no `@font-face` com `font-weight: 100 900`.
- Logo `kit-de-marca/logo.webp` (591x591, RGBA) entra como `<img class="clip">` na raiz, 13% da largura, canto
  superior direito, abaixo da faixa de 168 px que o app cobre. WebP é aceito pelo HyperFrames.

## 2026-12-01 · fluxo completo com fala real (voz sintética em pt-BR, 27,9 s)

- faster-whisper 1.2.1 + modelo `large-v3-turbo` (1,6 GB baixados do Hugging Face): 27,9 s de fala
  transcritos em 12 s numa CPU de 4 núcleos, sem placa de vídeo. "Claude" saiu como "cloud" e "doctor" com
  confiança 0,74: confirma que nomes e comandos precisam de conferência antes do corte.
- PyAV 19 quebra o faster-whisper (`open() got an unexpected keyword argument 'metadata_errors'`).
  Resolvido em `transcrever.py`: o áudio é decodificado pelo FFmpeg (16 kHz, mono, float32) e passado como
  array; não depende mais do PyAV. Não é preciso fixar versão do `av`.
- Regra do "errei" funcionou: a frase "Oi, hoje eu mostro três comandos. Errei." saiu e ficou a repetição.
  A repetição sem "errei" ("Ele confere a instalação" dita duas vezes) ficou com a última e entrou nas dúvidas.
- Pausa de 0,6 s depois de "Oi," virou corte: pelo critério de 0,5 s está certo, mas fica abrupto. Se a
  pessoa reclamar de corte "picotado", suba `PAUSA_MAXIMA` em `planejar_corte.py` para 0,7.
- Conferência do corte: 100% de semelhança com o plano. Render final 1080x1920, 30 fps, com áudio, 15,1 s
  em 47 s (qualidade delivery).

## 2026-12-01 · corte limpo para YouTube (sem legenda), ambiente Linux sem GPU

- `transcrever.py` falhou com o padrão `device=auto`: numa máquina sem placa de vídeo ele pede `float16`
  e o CTranslate2 recusa ("does not support efficient float16"), inclusive na queda para `small`.
  Solução: `--cpu` (usa int8). A causa é que o script decide o `compute_type` pela string "cpu", e
  "auto" não é "cpu". Ajuste pendente: usar `compute_type="auto"` ou detectar o dispositivo antes.
- `checar_pasta.py` sem argumento confere `~/Videos-editados`, não a pasta atual. Quando a pessoa pede
  "use a pasta atual", passe a pasta como argumento: `python3 checar_pasta.py .`.
- large-v3-turbo em CPU (4 núcleos, int8): 27,9 s de fala em 27 s. Mesmas saídas erradas de antes:
  "cloud" por "Claude", "barra doctor" por /doctor; "saúde" saiu certa.
- Sem legenda: `cortar.py plano.json cortado.mp4 --formato horizontal` já entrega o final (1920x1080,
  30 fps). Gravação 1280x720 foi ampliada; o script avisou sozinho.
- Verificação do corte: 100%. Corte de 15,1 s em ~13 s.

## 2026-12-01 · Reels com legenda e "errei" (voz sintética, 27,9 s, gravação 1280x720)

- `transcrever.py` sem `--cpu` falhou: com `device=auto` ele pede `float16`, e numa máquina sem placa de vídeo o
  faster-whisper recusa ("do not support efficient float16"); a queda para `small` falha pelo mesmo motivo. Com
  `--cpu` (int8) o `large-v3-turbo` carregou e transcreveu 27,9 s em 29 s. Ajuste pendente no script: tentar
  `compute_type="auto"` ou cair para CPU/int8 quando o float16 falhar, em vez de cair para o `small`.
- "cloud" (0,67) = Claude e "barra doctor" (0,74) = /doctor, como da vez anterior. Corrigido em `legenda.json`.
- Gravação horizontal 1280x720 virou 1080x1920: a composição amplia e corta as laterais; avisar a pessoa.
- `npx hyperframes check --json` imprime o progresso junto com o JSON; o relatório limpo fica em
  `.hyperframes/artifacts/checks/<id>.json` (`ok: true`, só `timeline_track_too_dense`). `snapshot --at 2.0,8.0`
  gera também um terceiro quadro no fim. Render de 15,1 s levou 49 s (qualidade delivery).
- Pasta de trabalho fora de `~/Videos-editados` funcionou: `checar_pasta.py` aceita o caminho como argumento.

## 2026-12-01 · rodada de testes com agentes novos (3 casos, com e sem a skill)

- Com a skill: 89% das verificações; sem: 64%. O que a skill garante e o modelo sozinho não faz: legenda
  nas cores e fonte da marca, 1920x1080 no YouTube (sem skill ficou 720p), lembrete de assistir inteiro,
  lista de arquivos pesados antes de apagar.
- Corrigido: `transcrever.py` agora usa CPU/int8 por padrão (`device=auto` pedia float16 e falhava sem
  placa de vídeo). `--gpu` é opcional.
- Corrigido: a regra do Remotion ficou explícita como decisão da pessoa; o agente tendia a oferecer o
  HyperFrames para figurinhas e telas de passagem.
- Corrigido: nome do arquivo final sem legenda (`final-horizontal.mp4` direto do `cortar.py`) e o modo
  "sem paradas" quando a pessoa dispensa aprovações.

## 2026-12-01 · YouTube corte limpo, modo "sem paradas", pasta atual + WHISPER_PY (iteração 2)

- Fluxo inteiro sem intervenção: checar_pasta `.` → transcrever (14 s para 27,9 s de fala, CPU/int8 por
  padrão, sem `--cpu`) → planejar_corte → roteiro.md → `aprovado: true` → `cortar.py plano.json
  final-horizontal.mp4 --formato horizontal` → transcrever o final → verificar_corte 100%. Total ~1 min.
- `verificar_corte.py --help` quebra (lê `--help` como arquivo); os outros scripts têm argparse. Pequeno.
- `cortar.py` imprime a barra de progresso do FFmpeg no stderr: usar `| tail` para não poluir a resposta.
- Mesma transcrição de sempre: "barra doctor" e "cloud"; "saúde" certa. Sem legenda, não afeta o vídeo.
- Imagem clara (YAVG ~126): sem correção. Conferido com `signalstats` + um PNG em 5 s.

## 2026-12-01 · Reels com legenda e "errei", modo sem paradas (iteração 2, pasta de trabalho fora de ~/Videos-editados)

- `transcrever.py` já com CPU/int8 por padrão: `large-v3-turbo` carregou direto, 27,9 s transcritos em 14,5 s
  (sem `--cpu`). Mesmos erros de sempre: "cloud" (0,67) = Claude, "barra doctor" (0,74) = /doctor; "saúde" certa.
- `planejar_corte.py`: regra do "errei" e repetição sem "errei" acertaram as duas; 5 trechos, 15,1 s. Corte 100% na
  conferência. `montar_legenda.py` converteu "barra doctor" em `/doctor` sozinho; só "cloud." precisou de edição
  manual em `legenda.json` ("Claude."). `check` ok (só `timeline_track_too_dense`), render 15,1 s em 48 s.
- Modo "sem aprovar nada no meio": o `aprovado: true` foi marcado pelo agente logo depois de escrever o roteiro, e a
  resposta final listou roteiro, dúvidas e quadro da legenda (o que a pessoa aprovaria em cada parada).
- `WHISPER_PY` como variável de ambiente nem sempre chega ao shell do agente; use o caminho que a pessoa informou
  diretamente. `checar_pasta.py <pasta>` com a pasta de trabalho como argumento funcionou.
- Rodada 2 (depois das correções): 17 de 17 verificações com a skill nos três casos de teste. Ajustes finais:
  `verificar_corte.py` com `--help`, `cortar.py` sem barra de progresso, comando na legenda sem a pontuação
  da frase (o bloco ainda quebra no fim da frase), nota do JSON limpo do `check` no SKILL.md.
