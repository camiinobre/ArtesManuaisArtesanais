"""Transcreve um vídeo em português do Brasil com o tempo de cada palavra (faster-whisper).

Uso:
  python transcrever.py VIDEO.mp4 SAIDA.json [--modelo large-v3-turbo|small] [--gpu]

Gera SAIDA.json com {"texto": ..., "palavras": [{"i": 0, "palavra": "Oi", "inicio": 0.52, "fim": 0.71}, ...]}
e SAIDA.txt com o texto corrido, para leitura.

Primeiro uso baixa o modelo (large-v3-turbo tem cerca de 1,6 GB). Se faltar memória ou o
modelo não carregar, cai para o "small" e avisa.
"""
import argparse
import json
import sys
from pathlib import Path

CANDIDATOS = {
    "large-v3-turbo": ["large-v3-turbo", "turbo", "deepdml/faster-whisper-large-v3-turbo-ct2"],
    "small": ["small"],
}


def carregar(nome, usar_gpu):
    """CPU com int8 por padrão: funciona em qualquer Mac ou Windows. GPU (NVIDIA + CUDA) só com --gpu;
    se a GPU falhar, cai para CPU sozinho."""
    from faster_whisper import WhisperModel
    erros = []
    tentativas = ([("cuda", "float16")] if usar_gpu else []) + [("cpu", "int8")]
    for candidato in CANDIDATOS.get(nome, [nome]):
        for dispositivo, tipo in tentativas:
            try:
                return WhisperModel(candidato, device=dispositivo, compute_type=tipo), f"{candidato} ({dispositivo}/{tipo})"
            except Exception as e:  # noqa: BLE001
                erros.append(f"{candidato} em {dispositivo}: {e}")
    raise RuntimeError("Nenhum modelo carregou:\n" + "\n".join(erros))


def decodificar(video):
    """Decodifica o áudio com o FFmpeg (16 kHz, mono, float32), sem depender do PyAV.
    Versões novas do PyAV quebram o faster-whisper ("metadata_errors"); o FFmpeg já está instalado."""
    import subprocess
    import numpy as np
    cmd = ["ffmpeg", "-v", "error", "-i", video, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"]
    bruto = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(bruto, dtype=np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("saida")
    ap.add_argument("--modelo", default="large-v3-turbo")
    ap.add_argument("--gpu", action="store_true", help="tenta placa NVIDIA (CUDA) antes da CPU")
    ap.add_argument("--cpu", action="store_true", help="aceito por compatibilidade; CPU já é o padrão")
    args = ap.parse_args()

    try:
        modelo, usado = carregar(args.modelo, args.gpu)
    except Exception as e:  # noqa: BLE001
        if args.modelo != "small":
            print(f"AVISO: {args.modelo} não carregou ({e}). Usando o modelo small.", file=sys.stderr)
            modelo, usado = carregar("small", args.gpu)
        else:
            raise

    audio = decodificar(args.video)
    segmentos, info = modelo.transcribe(
        audio,
        language="pt",
        word_timestamps=True,
        vad_filter=False,          # VAD desligado: queremos medir o silêncio com o FFmpeg, não esconder
        beam_size=5,
        condition_on_previous_text=False,
    )
    palavras = []
    for seg in segmentos:
        for w in seg.words or []:
            palavras.append({
                "i": len(palavras),
                "palavra": w.word.strip(),
                "inicio": round(w.start, 3),
                "fim": round(w.end, 3),
                "prob": round(w.probability, 2),
            })
    texto = " ".join(p["palavra"] for p in palavras)
    saida = Path(args.saida)
    saida.write_text(json.dumps({
        "video": str(Path(args.video).resolve()),
        "modelo": usado,
        "idioma": "pt",
        "texto": texto,
        "palavras": palavras,
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    saida.with_suffix(".txt").write_text(texto + "\n", encoding="utf-8")
    print(f"Modelo usado: {usado}. {len(palavras)} palavras. Texto em {saida.with_suffix('.txt')}")
    duvidosas = [p for p in palavras if p["prob"] < 0.5]
    if duvidosas:
        print("Palavras com baixa confiança (conferir):", ", ".join(f"{p['palavra']}@{p['inicio']}" for p in duvidosas))


if __name__ == "__main__":
    main()
