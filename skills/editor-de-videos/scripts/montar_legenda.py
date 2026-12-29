"""Monta o projeto HyperFrames da legenda: vídeo cortado ao fundo + blocos de até 3 palavras,
destacando a palavra que está sendo dita.

Uso:
  python montar_legenda.py TRANSCRICAO_CORTADO.json VIDEO_CORTADO.mp4 PASTA_PROJETO --formato vertical|horizontal
         [--marca CAMINHO/marca.md] [--logo kit-de-marca/logo.webp] [--so-html]

Primeira rodada: gera PASTA_PROJETO/legenda.json (texto exibido por palavra, editável), copia o vídeo
para assets/, copia a fonte para assets/fonts/ e escreve index.html.
Depois de revisar legenda.json (grafia, números por extenso, comandos como /doctor), rode com --so-html
para regravar só o index.html a partir do legenda.json revisado.

Em seguida (fora deste script):
  npx hyperframes check --json          # na pasta do projeto
  npx hyperframes snapshot --at 2.0     # quadro para mostrar à pessoa (PNG em .hyperframes/artifacts/snapshots/)
  npx hyperframes render --quality delivery -o legendado.mp4
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from marca import ler_marca  # noqa: E402

MAX_PALAVRAS = 3
PAUSA_QUEBRA = 0.5
SEGURAR_FIM = 0.15
NUMEROS = {"1": "um", "2": "dois", "3": "três", "4": "quatro", "5": "cinco", "6": "seis",
           "7": "sete", "8": "oito", "9": "nove"}
FORMATOS = {"vertical": (1080, 1920), "horizontal": (1920, 1080)}


def sondar(video):
    cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-select_streams", "v:0",
           "-show_entries", "stream=avg_frame_rate", "-of", "json", video]
    info = json.loads(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout)
    n, d = info["streams"][0]["avg_frame_rate"].split("/")
    return float(info["format"]["duration"]), round(float(n) / float(d), 3)


def texto_exibido(palavra):
    limpo = palavra.strip()
    nucleo = re.sub(r"[^\w]", "", limpo)
    if nucleo in NUMEROS:
        return limpo.replace(nucleo, NUMEROS[nucleo])
    return limpo


def preparar_palavras(palavras):
    """Aplica 'barra X' -> '/X' e números de um a nove por extenso. Devolve lista editável."""
    saida = []
    i = 0
    while i < len(palavras):
        p = palavras[i]
        if re.sub(r"[^\w]", "", p["palavra"].lower()) == "barra" and i + 1 < len(palavras):
            prox = palavras[i + 1]
            # o comando sai como se digita (/doctor), sem a pontuação da frase; o fim de frase fica marcado
            saida.append({"inicio": p["inicio"], "fim": prox["fim"],
                          "falado": f"{p['palavra']} {prox['palavra']}",
                          "exibir": "/" + re.sub(r"[^\w\-]", "", prox["palavra"].lower()),
                          "fim_frase": bool(re.search(r"[.!?]$", prox["palavra"]))})
            i += 2
            continue
        saida.append({"inicio": p["inicio"], "fim": p["fim"], "falado": p["palavra"],
                      "exibir": texto_exibido(p["palavra"])})
        i += 1
    return saida


def agrupar(palavras):
    blocos, atual = [], []
    for p in palavras:
        if atual:
            pausa = p["inicio"] - atual[-1]["fim"]
            fim_frase = atual[-1].get("fim_frase") or re.search(r"[.!?]$", atual[-1]["exibir"]) is not None
            if len(atual) >= MAX_PALAVRAS or pausa > PAUSA_QUEBRA or fim_frase:
                blocos.append(atual)
                atual = []
        atual.append(p)
    if atual:
        blocos.append(atual)
    return blocos


def html_projeto(blocos, video_nome, duracao, fps, formato, marca, logo_nome):
    """Devolve (index_html, scene_html). O GSAP é carregado de assets/gsap.min.js (copiado da skill), sem internet."""
    W, H = FORMATOS[formato]
    pos = float(marca["posicao_legenda_vertical" if formato == "vertical" else "posicao_legenda_horizontal"])
    tam_fonte = 78 if formato == "vertical" else 56
    destaque = marca["cor_destaque"] or marca["cor_letra"]
    fonte = marca["fonte"]
    font_face = ""
    if marca["arquivo_fonte"]:
        font_face = (f"@font-face {{ font-family: '{fonte}'; src: url('assets/fonts/{Path(marca['arquivo_fonte']).name}'); "
                     f"font-weight: 100 900; font-display: block; }}")

    partes = []
    sets = []
    for b, bloco in enumerate(blocos):
        ini = max(0.1, bloco[0]["inicio"] - 0.05)
        proximo = blocos[b + 1][0]["inicio"] - 0.05 if b + 1 < len(blocos) else duracao
        fim = min(proximo, bloco[-1]["fim"] + SEGURAR_FIM, duracao)
        dur = max(0.1, fim - ini)
        spans = []
        entrada, saida = min(0.4, dur / 2), min(0.35, dur / 2)
        sets.append(f'    tl.fromTo("#leg-bloco{b} .caixa", {{ opacity: 0, y: 12 }}, '
                    f'{{ opacity: 1, y: 0, duration: {entrada:.3f}, ease: "sine.out" }}, {ini:.3f});')
        sets.append(f'    tl.to("#leg-bloco{b} .caixa", {{ opacity: 0, duration: {saida:.3f}, ease: "sine.inOut" }}, '
                    f'{fim - saida:.3f});')
        for k, p in enumerate(bloco):
            wid = f"leg-b{b}w{k}"
            spans.append(f'<span class="palavra" id="{wid}">{p["exibir"]}</span>')
            w_ini = max(ini, p["inicio"])
            w_fim = bloco[k + 1]["inicio"] if k + 1 < len(bloco) else fim
            sets.append(f'    tl.set("#{wid}", {{ color: "{destaque}", scale: 1.06 }}, {w_ini:.3f});')
            if k + 1 < len(bloco):
                sets.append(f'    tl.set("#{wid}", {{ color: "{marca["cor_letra"]}", scale: 1 }}, {w_fim:.3f});')
        partes.append(f'    <div class="clip bloco" id="leg-bloco{b}" data-start="{ini:.3f}" data-duration="{dur:.3f}" '
                      f'data-track-index="0" data-layout-allow-safe-zone><span class="caixa">{" ".join(spans)}</span></div>')

    logo_html = ""
    if logo_nome:
        logo_html = (f'      <img class="clip" id="logo" src="assets/{logo_nome}" data-start="0" '
                     f'data-duration="{duracao:.3f}" data-track-index="2" data-layout-allow-safe-zone '
                     f'style="position:absolute; left:{W - 110 - 50}px; top:{H - 110 - 80}px; width:110px; height:auto; opacity:0.92;" alt="">\n')

    index_html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>Legenda</title>
<style>
  html, body {{ margin: 0; padding: 0; background: #000; }}
  #root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
  #fundo {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
</style>
</head>
<body>
  <div id="root" data-composition-id="main" data-start="0" data-duration="{duracao:.3f}"
       data-width="{W}" data-height="{H}" data-fps="{fps}">
      <video id="fundo" class="clip" src="assets/{video_nome}" data-start="0" data-duration="{duracao:.3f}"
             data-track-index="0" data-has-audio="true" playsinline></video>
{logo_html}      <div id="legenda" data-composition-id="legenda" data-composition-src="compositions/legenda.html"
           data-start="0" data-duration="{duracao:.3f}" data-track-index="1" data-track-kind="captions"
           data-width="{W}" data-height="{H}"></div>
  </div>
  <script src="assets/gsap.min.js"></script>
  <script>
    window.__timelines = window.__timelines || {{}};
    window.__timelines["main"] = gsap.timeline({{ paused: true }});
  </script>
</body>
</html>
"""
    scene_html = f"""<template>
  <style>
    {font_face}
    #root {{ position: absolute; inset: 0; overflow: visible; }}
    .bloco {{ position: absolute; left: 0; width: 100%; top: {pos}%; transform: translateY(-50%);
             text-align: center; overflow: visible; }}
    .caixa {{ display: inline-block; max-width: {int(W * 0.84)}px; padding: 14px 34px 20px; border-radius: 22px;
             background: {marca["cor_fundo"]}; color: {marca["cor_letra"]};
             font-family: '{fonte}', sans-serif; font-weight: 700; font-size: {tam_fonte}px; line-height: 1.15;
             text-align: center; letter-spacing: 0.01em; }}
    .palavra {{ display: inline-block; margin: 0 0.08em; will-change: transform, color; }}
  </style>
  <div id="root" data-composition-id="legenda" data-width="{W}" data-height="{H}">
{chr(10).join(partes)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(sets)}
    window.__timelines["legenda"] = tl;
  </script>
</template>
"""
    return index_html, scene_html


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("transcricao")
    ap.add_argument("video")
    ap.add_argument("projeto")
    ap.add_argument("--formato", required=True, choices=list(FORMATOS))
    ap.add_argument("--marca", default=None)
    ap.add_argument("--logo", default=None)
    ap.add_argument("--so-html", action="store_true")
    args = ap.parse_args()

    marca = ler_marca(args.marca)
    projeto = Path(args.projeto)
    assets = projeto / "assets"
    (assets / "fonts").mkdir(parents=True, exist_ok=True)
    video_nome = Path(args.video).name
    duracao, fps = sondar(args.video)

    legenda_json = projeto / "legenda.json"
    if args.so_html and legenda_json.exists():
        palavras = json.loads(legenda_json.read_text(encoding="utf-8"))["palavras"]
    else:
        dados = json.loads(Path(args.transcricao).read_text(encoding="utf-8"))
        palavras = preparar_palavras(dados["palavras"])
        legenda_json.write_text(json.dumps({"instrucao": "Edite só o campo 'exibir'. Corrija grafia, escreva números "
                                            "de um a nove por extenso e comandos como se digita (/doctor). Depois rode "
                                            "montar_legenda.py com --so-html.", "palavras": palavras},
                                           ensure_ascii=False, indent=1), encoding="utf-8")
        destino = assets / video_nome
        if not destino.exists():
            shutil.copy2(args.video, destino)
    gsap_local = Path(__file__).resolve().parent.parent / "modelos" / "gsap.min.js"
    if gsap_local.exists():
        shutil.copy2(gsap_local, assets / "gsap.min.js")
    else:
        print("AVISO: modelos/gsap.min.js não encontrado na skill; o HyperFrames vai acusar missing_gsap_script.")
    if marca["arquivo_fonte"]:
        f = Path(marca["arquivo_fonte"])
        if f.exists():
            shutil.copy2(f, assets / "fonts" / f.name)
        else:
            print(f"AVISO: arquivo da fonte não encontrado: {f}. Usando a fonte pelo nome.")
            marca["arquivo_fonte"] = ""
    logo_nome = None
    if args.logo and Path(args.logo).exists():
        logo_nome = Path(args.logo).name
        shutil.copy2(args.logo, assets / logo_nome)

    blocos = agrupar(palavras)
    index_html, scene_html = html_projeto(blocos, video_nome, duracao, fps, args.formato, marca, logo_nome)
    (projeto / "compositions").mkdir(exist_ok=True)
    (projeto / "index.html").write_text(index_html, encoding="utf-8")
    (projeto / "compositions" / "legenda.html").write_text(scene_html, encoding="utf-8")
    print(f"Projeto em {projeto.resolve()}: {len(blocos)} blocos, {len(palavras)} palavras, "
          f"{duracao:.2f} s a {fps} fps, formato {args.formato}. Fonte: {marca['fonte']}.")
    if not args.so_html:
        print(f"Revise {legenda_json} e rode de novo com --so-html antes de conferir o quadro.")


if __name__ == "__main__":
    main()
