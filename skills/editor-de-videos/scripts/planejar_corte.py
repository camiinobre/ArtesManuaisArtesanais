"""Propõe o plano de corte a partir da transcrição com tempo por palavra.

Uso:
  python planejar_corte.py TRANSCRICAO.json VIDEO.mp4 PLANO.json

Regras aplicadas:
  * "errei" logo depois de uma frase errada: a frase anterior e o "errei" saem; vale a repetição.
  * Frase repetida sem "errei": fica a última; a primeira entra como PROPOSTA de remoção e vai para as dúvidas.
  * Pausas: medidas no áudio com o FFmpeg (silencedetect, -35 dB, mínimo 0,5 s), não só pelo tempo das palavras.
  * Cada trecho começa 0,05 s antes da primeira palavra e termina 0,15 s depois da última (folga para o "s"/"t" final).
    Entre trechos consecutivos sobra um respiro de cerca de 0,2 s no vídeo final.

Saída: PLANO.json (lido por cortar.py) e PLANO.md (para a pessoa aprovar).
O plano é uma PROPOSTA: o agente revisa, ajusta a lista "manter" se preciso e só corta depois do "pode".
"""
import argparse
import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

FOLGA_ANTES = 0.05
FOLGA_DEPOIS = 0.15
PAUSA_MAXIMA = 0.5          # pausas maiores que isso saem
RUIDO_DB = -35
TOLERANCIA = 0.3            # quanto o silêncio medido pode diferir do tempo da palavra para ser casado


def normalizar(p):
    return re.sub(r"[^\wáéíóúâêôãõçà]", "", p.lower())


def medir_silencios(video):
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-i", video, "-af",
           f"silencedetect=noise={RUIDO_DB}dB:d={PAUSA_MAXIMA}", "-f", "null", "-"]
    saida = subprocess.run(cmd, capture_output=True, text=True).stderr
    inicios = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", saida)]
    fins = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", saida)]
    silencios = []
    for i, ini in enumerate(inicios):
        fim = fins[i] if i < len(fins) else None
        silencios.append({"inicio": ini, "fim": fim})
    return silencios


def achar_frase_errada(norm, i, janela=25):
    """Para um 'errei' em i, devolve (s, ratio): a frase errada é norm[s:i]."""
    melhor = (None, 0.0)
    for s in range(max(0, i - janela), i):
        tam = i - s
        depois = norm[i + 1:i + 1 + tam]
        if len(depois) < max(1, tam // 2):
            continue
        ratio = difflib.SequenceMatcher(None, norm[s:i], depois).ratio()
        # pequena preferência por frases mais longas quando a semelhança empata
        pontos = ratio + 0.002 * tam
        if pontos > melhor[1]:
            melhor = (s, pontos)
    return melhor


def achar_repeticoes(norm, removidos, minimo=4, alcance=40):
    """Frases de >= `minimo` palavras que reaparecem logo depois, sem 'errei'."""
    achados = []
    n = len(norm)
    i = 0
    while i < n - minimo:
        if i in removidos:
            i += 1
            continue
        bloco = norm[i:i + minimo]
        for j in range(i + minimo, min(n - minimo + 1, i + alcance)):
            if norm[j:j + minimo] == bloco and j not in removidos:
                # estende enquanto continuar igual
                k = minimo
                while i + k < j and j + k < n and norm[i + k] == norm[j + k]:
                    k += 1
                achados.append((i, i + k - 1, j))
                i = i + k
                break
        else:
            i += 1
    return achados


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("transcricao")
    ap.add_argument("video")
    ap.add_argument("plano")
    args = ap.parse_args()

    dados = json.loads(Path(args.transcricao).read_text(encoding="utf-8"))
    palavras = dados["palavras"]
    norm = [normalizar(p["palavra"]) for p in palavras]
    removidos = {}
    duvidas = []

    # 1) "errei"
    for i, w in enumerate(norm):
        if w == "errei":
            s, pontos = achar_frase_errada(norm, i)
            if s is None or pontos < 0.45:
                # sem repetição parecida: volta até a pausa anterior maior que 0,5 s
                s = i
                while s > 0 and palavras[s]["inicio"] - palavras[s - 1]["fim"] < PAUSA_MAXIMA:
                    s -= 1
                duvidas.append(f"'errei' em {palavras[i]['inicio']}s: não achei a frase repetida depois; "
                               f"removi até a pausa anterior ({palavras[s]['inicio']}s). Conferir.")
            for k in range(s, i + 1):
                removidos[k] = "errei"

    # 2) repetição sem "errei"
    for ini, fim, j in achar_repeticoes(norm, removidos):
        trecho = " ".join(p["palavra"] for p in palavras[ini:fim + 1])
        for k in range(ini, fim + 1):
            removidos[k] = "repeticao"
        duvidas.append(f"Frase repetida sem 'errei' em {palavras[ini]['inicio']}s: \"{trecho}\". "
                       f"Fiquei com a última versão ({palavras[j]['inicio']}s). Avisar a pessoa.")

    # 3) palavras duvidosas da transcrição
    for p in palavras:
        if p.get("prob", 1) < 0.5 and p["i"] not in removidos:
            duvidas.append(f"Transcrição incerta em {p['inicio']}s: \"{p['palavra']}\" (confiança {p['prob']}).")

    # 4) silêncios medidos no áudio
    silencios = medir_silencios(args.video)

    def silencio_perto(t, campo):
        for s in silencios:
            v = s[campo]
            if v is not None and abs(v - t) <= TOLERANCIA:
                return v
        return None

    def pausa_entre(a, b):
        """Duração da pausa entre a palavra a e a palavra b, preferindo a medida no áudio."""
        for s in silencios:
            if s["fim"] is None:
                continue
            if s["inicio"] >= a["fim"] - TOLERANCIA and s["fim"] <= b["inicio"] + TOLERANCIA:
                return s["fim"] - s["inicio"]
        return b["inicio"] - a["fim"]

    # 5) trechos: sequências mantidas, quebradas nas pausas longas
    mantidos = [p for p in palavras if p["i"] not in removidos]
    trechos = []
    atual = []
    for p in mantidos:
        if atual:
            anterior = atual[-1]
            quebra = (p["i"] != anterior["i"] + 1) or pausa_entre(anterior, p) > PAUSA_MAXIMA
            if quebra:
                trechos.append(atual)
                atual = []
        atual.append(p)
    if atual:
        trechos.append(atual)

    segmentos = []
    for t in trechos:
        ini_fala = silencio_perto(t[0]["inicio"], "fim") or t[0]["inicio"]
        fim_fala = silencio_perto(t[-1]["fim"], "inicio") or t[-1]["fim"]
        fim_fala = max(fim_fala, t[-1]["fim"] - 0.05)
        segmentos.append({
            "inicio": round(max(0.0, ini_fala - FOLGA_ANTES), 3),
            "fim": round(fim_fala + FOLGA_DEPOIS, 3),
            "palavras": [t[0]["i"], t[-1]["i"]],
            "texto": " ".join(p["palavra"] for p in t),
        })
    # segmentos não podem se sobrepor
    for a, b in zip(segmentos, segmentos[1:]):
        if b["inicio"] < a["fim"]:
            meio = round((a["fim"] + b["inicio"]) / 2, 3)
            a["fim"], b["inicio"] = meio, meio

    removidos_lista = []
    for i in sorted(removidos):
        if removidos_lista and removidos_lista[-1]["ate"] == i - 1 and removidos_lista[-1]["motivo"] == removidos[i]:
            removidos_lista[-1]["ate"] = i
            removidos_lista[-1]["texto"] += " " + palavras[i]["palavra"]
        else:
            removidos_lista.append({"de": i, "ate": i, "motivo": removidos[i], "texto": palavras[i]["palavra"],
                                    "tempo": palavras[i]["inicio"]})

    duracao_final = sum(s["fim"] - s["inicio"] for s in segmentos)
    plano = {
        "video": str(Path(args.video).resolve()),
        "transcricao": str(Path(args.transcricao).resolve()),
        "segmentos": segmentos,
        "removidos": removidos_lista,
        "duvidas": duvidas,
        "silencios": silencios,
        "duracao_estimada": round(duracao_final, 2),
        "aprovado": False,
    }
    Path(args.plano).write_text(json.dumps(plano, ensure_ascii=False, indent=1), encoding="utf-8")

    md = ["# Proposta de corte", "",
          f"Duração estimada depois do corte: {duracao_final:.1f} s", "",
          "## O que fica (na ordem)", ""]
    for n, s in enumerate(segmentos, 1):
        md.append(f"{n}. [{s['inicio']:.2f}–{s['fim']:.2f}] {s['texto']}")
    md += ["", "## O que sai", ""]
    for r in removidos_lista:
        md.append(f"- ({r['motivo']}, {r['tempo']}s) {r['texto']}")
    if not removidos_lista:
        md.append("- nada além das pausas")
    md += ["", "## Dúvidas", ""]
    md += [f"- {d}" for d in duvidas] or ["- nenhuma"]
    md += ["", "_O roteiro limpo (gancho, desenvolvimento, chamada final) e os nomes/comandos como foram entendidos "
           "são escritos pelo agente a partir desta proposta, antes do 'pode'._"]
    Path(args.plano).with_suffix(".md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Plano em {args.plano} e {Path(args.plano).with_suffix('.md')}. "
          f"{len(segmentos)} trechos, {len(removidos_lista)} remoções, {len(duvidas)} dúvidas.")


if __name__ == "__main__":
    main()
