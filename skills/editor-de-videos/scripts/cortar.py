"""Corta o vídeo seguindo o plano aprovado, sem tocar no original.

Uso:
  python cortar.py PLANO.json SAIDA.mp4 [--formato original|vertical|horizontal]

* Mantém os quadros por segundo da gravação (não força -r).
* Corte preciso ao quadro: re-codifica com libx264 CRF 18 e áudio AAC 192k.
* --formato vertical = 1080x1920, horizontal = 1920x1080 (escala para cobrir e corta o centro).
  Deixe "original" para gerar o vídeo que vai para a composição de legenda (a composição faz o formato).
* Avisa se a resolução da gravação for menor que o formato pedido.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

FORMATOS = {"vertical": (1080, 1920), "horizontal": (1920, 1080)}


def sondar(video):
    cmd = ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
           "stream=width,height,r_frame_rate,avg_frame_rate", "-of", "json", video]
    info = json.loads(subprocess.run(cmd, capture_output=True, text=True, check=True).stdout)["streams"][0]
    n, d = info["avg_frame_rate"].split("/")
    fps = float(n) / float(d) if float(d) else 0
    return info["width"], info["height"], fps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plano")
    ap.add_argument("saida")
    ap.add_argument("--formato", default="original", choices=["original", *FORMATOS])
    ap.add_argument("--forcar", action="store_true", help="corta mesmo com aprovado=false no plano")
    args = ap.parse_args()

    plano = json.loads(Path(args.plano).read_text(encoding="utf-8"))
    if not plano.get("aprovado") and not args.forcar:
        sys.exit("O plano ainda não está marcado como aprovado (\"aprovado\": true). Peça o 'pode' antes de cortar.")
    video = plano["video"]
    segs = plano["segmentos"]
    if not segs:
        sys.exit("Plano sem trechos.")
    largura, altura, fps = sondar(video)
    print(f"Gravação: {largura}x{altura} a {fps:.3f} fps")

    partes = []
    filtros = []
    for n, s in enumerate(segs):
        filtros.append(f"[0:v]trim=start={s['inicio']}:end={s['fim']},setpts=PTS-STARTPTS[v{n}]")
        filtros.append(f"[0:a]atrim=start={s['inicio']}:end={s['fim']},asetpts=PTS-STARTPTS[a{n}]")
        partes.append(f"[v{n}][a{n}]")
    filtros.append("".join(partes) + f"concat=n={len(segs)}:v=1:a=1[vc][ac]")

    saida_v = "[vc]"
    if args.formato != "original":
        W, H = FORMATOS[args.formato]
        if largura < W or altura < H:
            print(f"AVISO: a gravação ({largura}x{altura}) é menor que o formato {W}x{H}; a imagem será ampliada.")
        filtros.append(f"[vc]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[vf]")
        saida_v = "[vf]"

    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", video,
           "-filter_complex", ";".join(filtros), "-map", saida_v, "-map", "[ac]",
           "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", args.saida]
    subprocess.run(cmd, check=True)
    dur = sum(s["fim"] - s["inicio"] for s in segs)
    print(f"Pronto: {Path(args.saida).resolve()} (~{dur:.1f} s, {len(segs)} trechos)")


if __name__ == "__main__":
    main()
