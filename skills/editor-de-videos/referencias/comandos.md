# Comandos de cada passo (testados com HyperFrames 0.9.41, FFmpeg 6.1, Node 22, Python 3.13)

Substitua `SKILL` pela pasta desta skill (`~/.claude/skills/editor-de-videos`) e `PY` pelo Python do
ambiente do Whisper (`~/.venvs/whisper/bin/python` no Mac; `$HOME\.venvs\whisper\Scripts\python` no Windows).
Trabalhe dentro de `~/Videos-editados/<nome>/`. Se a pessoa disser onde está o Python do Whisper (por exemplo
na variável `WHISPER_PY`), use esse caminho. Exporte `HYPERFRAMES_NO_TELEMETRY=1` antes dos comandos `npx hyperframes`.

```bash
# 0. pasta de trabalho fora da nuvem + cópia do original (nunca editar o original)
python3 SKILL/scripts/checar_pasta.py              # confere ~/Videos-editados; outra pasta: passe o caminho (ex.: .)
mkdir -p ~/Videos-editados/<nome> && cp /caminho/do/video.mp4 ~/Videos-editados/<nome>/original.mp4
cd ~/Videos-editados/<nome>
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,avg_frame_rate -of csv=p=0 original.mp4

# 1. transcrição com tempo por palavra (pt-BR, large-v3-turbo em CPU/int8; cai para small se não carregar;
#    --gpu só com placa NVIDIA)
PY SKILL/scripts/transcrever.py original.mp4 transcricao.json

# 2. proposta de corte ("errei", repetições, silêncio medido no áudio)
python3 SKILL/scripts/planejar_corte.py transcricao.json original.mp4 plano.json
#    -> leia plano.md, escreva o roteiro limpo (gancho / desenvolvimento / chamada final), mostre dúvidas,
#       espere o "pode" e então marque "aprovado": true em plano.json

# 3. corte. Com legenda: formato original (a composição faz o enquadramento).
python3 SKILL/scripts/cortar.py plano.json cortado.mp4
#    Sem legenda: o corte já é o final, no formato de entrega:
#    python3 SKILL/scripts/cortar.py plano.json final-horizontal.mp4 --formato horizontal

# 4. conferência: transcreve o cortado e compara com o plano aprovado (sai com erro se faltou palavra)
PY SKILL/scripts/transcrever.py cortado.mp4 transcricao_cortado.json
python3 SKILL/scripts/verificar_corte.py transcricao_cortado.json plano.json

# 5. legenda: gera legenda/ (index.html + compositions/legenda.html + assets/)
python3 SKILL/scripts/montar_legenda.py transcricao_cortado.json cortado.mp4 legenda --formato vertical
#    -> revise legenda/legenda.json (campo "exibir": grafia, números por extenso, /comandos), depois:
python3 SKILL/scripts/montar_legenda.py transcricao_cortado.json cortado.mp4 legenda --formato vertical --so-html
#    com logo: acrescente --logo /caminho/kit-de-marca/logo.png

# 6. conferir e mostrar um quadro (PNG em legenda/.hyperframes/artifacts/snapshots/<id>/)
cd legenda
npx hyperframes check --json      # "ok": true; avisos timeline_track_too_dense e line_unread são esperados
#    (o JSON limpo também fica em .hyperframes/artifacts/checks/<id>.json, se o terminal misturar o log)
npx hyperframes snapshot --at 2.0,8.0 --json
#    -> mostre o PNG à pessoa; se cobrir a boca, mude posicao_legenda_* em marca.md e refaça o passo 5 (--so-html)

# 7. exportar
npx hyperframes render --quality delivery -o ../final-vertical.mp4
ffprobe -v error -show_entries format=duration -show_entries stream=codec_type,width,height,avg_frame_rate -of csv=p=0 ../final-vertical.mp4
```

Horizontal para YouTube: `--formato horizontal` nos passos 3 (se sem legenda) e 5.

## Imagem escura ou granulada (passo 11)

Aplique no `cortado.mp4` antes da legenda e compare um quadro antes/depois com a pessoa:

```bash
# clarear e dar contraste (valores leves; suba aos poucos)
ffmpeg -i cortado.mp4 -vf "eq=brightness=0.06:contrast=1.12:gamma=1.15" -c:v libx264 -crf 18 -c:a copy cortado-claro.mp4
# tirar ruído (granulado); 2:1:3:3 é suave, 4:3:6:6 já borra detalhes
ffmpeg -i cortado.mp4 -vf "hqdn3d=2:1:3:3" -c:v libx264 -crf 18 -c:a copy cortado-limpo.mp4
```

Diga com franqueza: ruído forte com pouca luz não se recupera; se ficar pastoso, vale regravar com mais luz.

## Limpeza (passo 12)

```bash
du -sh ~/Videos-editados/<nome>/* ~/Videos-editados/<nome>/legenda/.hyperframes 2>/dev/null | sort -h
```
Candidatos à lixeira: `cortado.mp4`, `legenda/assets/cortado.mp4`, `legenda/.hyperframes/` (cache e quadros).
Nunca listar `original.*` nem o vídeo final. Nunca apagar sem o "pode".
