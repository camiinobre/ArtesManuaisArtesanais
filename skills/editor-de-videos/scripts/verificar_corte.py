"""Compara a transcrição do vídeo cortado com o texto aprovado e lista palavras que sumiram.

Uso:
  python verificar_corte.py TRANSCRICAO_CORTADO.json ROTEIRO_APROVADO.txt
  (ROTEIRO pode ser .txt com o texto limpo ou o PLANO.json aprovado: usa o texto dos segmentos)

Sai com código 1 se faltou alguma palavra, para o agente corrigir antes de mostrar.
"""
import difflib
import json
import re
import sys
from pathlib import Path


def normalizar(t):
    t = t.lower()
    t = re.sub(r"[^\wáéíóúâêôãõçà\s/]", " ", t)
    return t.split()


def main():
    import argparse
    ap = argparse.ArgumentParser(description="Compara a transcrição do vídeo cortado com o roteiro aprovado.")
    ap.add_argument("transcricao_cortado", help="JSON gerado por transcrever.py a partir do vídeo cortado")
    ap.add_argument("referencia", help="PLANO.json aprovado ou .txt com o texto limpo")
    args = ap.parse_args()
    cortado = json.loads(Path(args.transcricao_cortado).read_text(encoding="utf-8"))
    ref = Path(args.referencia)
    if ref.suffix == ".json":
        plano = json.loads(ref.read_text(encoding="utf-8"))
        esperado = " ".join(s["texto"] for s in plano["segmentos"])
    else:
        esperado = ref.read_text(encoding="utf-8")
    a = normalizar(esperado)
    b = normalizar(cortado["texto"])
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    faltando, extras = [], []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op in ("delete", "replace"):
            faltando.append(" ".join(a[i1:i2]) + (f"  → ouvido: \"{' '.join(b[j1:j2])}\"" if op == "replace" else ""))
        if op == "insert":
            extras.append(" ".join(b[j1:j2]))
    print(f"Semelhança: {sm.ratio():.0%}")
    if faltando:
        print("Pode ter sumido ou saído diferente:")
        for f in faltando:
            print("  -", f)
    if extras:
        print("Apareceu a mais:", "; ".join(extras))
    if not faltando and not extras:
        print("Tudo bate com o roteiro aprovado.")
    sys.exit(1 if faltando else 0)


if __name__ == "__main__":
    main()
