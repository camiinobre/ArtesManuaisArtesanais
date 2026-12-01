#!/usr/bin/env python3
"""Pede confirmação antes de uma edição mudar os dados de contato e pagamento.

Roda antes de cada Edit, Write ou MultiEdit (ver .claude/settings.json). Compara os
dados protegidos do arquivo antes e depois da edição proposta; se mudarem, devolve
"ask" e o Claude Code pergunta à pessoa. Edição que não toca nesses dados passa direto.

Dados protegidos (regra de CLAUDE.md, "Dados de contato e pagamento"):
  - número do WhatsApp: const WPP / const WHATS, links wa.me/<número> e o número
    escrito na tela, "(85) 9 8219-7478";
  - recebedor do Pix: chave, nome e cidade dentro de const PIX = { ... }.

Limites: só vê edições feitas pelas ferramentas Edit, Write e MultiEdit. Uma mudança
feita por comando de shell (sed, python, redirecionamento) não passa por aqui.
Se o próprio hook falhar, deixa a edição passar, para um erro dele não travar o trabalho.
"""
import json
import os
import re
import sys

PADROES = (
    ("número do WhatsApp (constante)", re.compile(r"""const\s+(?:WPP|WHATS)\s*=\s*["'`]([^"'`]*)["'`]""")),
    ("número do WhatsApp (link wa.me)", re.compile(r"wa\.me/(\d+)")),
    ("número do WhatsApp (escrito na tela)", re.compile(r"\(\d{2}\)\s*9\s*\d{4}-\d{4}")),
)
BLOCO_PIX = re.compile(r"const\s+PIX\s*=\s*\{(.*?)\}\s*;", re.S)
CAMPOS_PIX = (("chave", "chave Pix"), ("nome", "nome do recebedor do Pix"), ("cidade", "cidade do recebedor do Pix"))


def impressao(texto):
    """Lista ordenada de (tipo, valor) dos dados protegidos que o texto contém."""
    achados = []
    for tipo, padrao in PADROES:
        for m in padrao.finditer(texto):
            achados.append((tipo, m.group(1) if m.groups() else m.group(0)))
    for bloco in BLOCO_PIX.finditer(texto):
        for campo, tipo in CAMPOS_PIX:
            m = re.search(r"\b%s\s*:\s*[\"'`]([^\"'`]*)[\"'`]" % campo, bloco.group(1))
            achados.append((tipo, m.group(1) if m else ""))
    return sorted(achados)


def aplicar(texto, antigo, novo, todas):
    if not antigo or antigo not in texto:
        return texto
    return texto.replace(antigo, novo) if todas else texto.replace(antigo, novo, 1)


def depois_da_edicao(tool, dados, antes):
    if tool == "Write":
        return dados.get("content", "")
    if tool == "Edit":
        return aplicar(antes, dados.get("old_string", ""), dados.get("new_string", ""), dados.get("replace_all"))
    if tool == "MultiEdit":
        texto = antes
        for e in dados.get("edits") or []:
            texto = aplicar(texto, e.get("old_string", ""), e.get("new_string", ""), e.get("replace_all"))
        return texto
    return antes


def main():
    evento = json.load(sys.stdin)
    tool = evento.get("tool_name", "")
    dados = evento.get("tool_input") or {}
    caminho = dados.get("file_path") or ""
    if tool not in ("Edit", "Write", "MultiEdit") or not caminho:
        return 0
    try:
        with open(caminho, encoding="utf-8") as f:
            antes = f.read()
    except (OSError, UnicodeDecodeError):
        antes = ""
    antes_i, depois_i = impressao(antes), impressao(depois_da_edicao(tool, dados, antes))
    if antes_i == depois_i:
        return 0
    mudaram = sorted({tipo for tipo, _ in set(antes_i) ^ set(depois_i)})
    motivo = ("Esta edição muda dados de contato ou pagamento (" + "; ".join(mudaram) + ") em "
              + os.path.basename(caminho) + ". CLAUDE.md: esses dados só mudam com pedido explícito, "
              "porque um erro manda o pedido ou o dinheiro para o lugar errado. Confirme que foi pedido.")
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "ask",
        "permissionDecisionReason": motivo,
    }}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as erro:  # o hook nunca trava uma edição por defeito próprio
        print(f"protege-pagamento: ignorado por erro interno ({erro})", file=sys.stderr)
        sys.exit(0)
