"""Lê o arquivo marca.md da skill e devolve um dicionário com cores, fonte e posição.

Formato esperado em marca.md (linhas `chave: valor`, o resto é ignorado):
  cor_fundo: #1B3A5C
  cor_letra: #FFFFFF
  cor_destaque: #F2C14E      (opcional; se faltar, usa a cor da letra em negrito maior)
  fonte: Montserrat
  arquivo_fonte: fontes/Montserrat-Bold.ttf   (relativo à pasta da skill)
  posicao_legenda_vertical: 74      (porcentagem da altura, centro do bloco; 74 = abaixo do queixo num enquadramento comum)
  posicao_legenda_horizontal: 84
"""
import re
from pathlib import Path

PASTA_SKILL = Path(__file__).resolve().parent.parent
PADRAO = {
    "cor_fundo": "#000000",
    "cor_letra": "#FFFFFF",
    "cor_destaque": "",
    "fonte": "Arial",
    "arquivo_fonte": "",
    "posicao_legenda_vertical": "74",
    "posicao_legenda_horizontal": "84",
}


def ler_marca(caminho=None):
    caminho = Path(caminho) if caminho else PASTA_SKILL / "marca.md"
    dados = dict(PADRAO)
    if caminho.exists():
        for linha in caminho.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^\s*([a-z_]+)\s*:\s*(.+?)\s*$", linha)
            if m and m.group(1) in dados:
                valor = m.group(2).strip().strip('"').strip("'")
                if valor and not valor.startswith("<"):
                    dados[m.group(1)] = valor
    if dados["arquivo_fonte"] and not Path(dados["arquivo_fonte"]).is_absolute():
        dados["arquivo_fonte"] = str(PASTA_SKILL / dados["arquivo_fonte"])
    dados["pasta_skill"] = str(PASTA_SKILL)
    return dados


if __name__ == "__main__":
    import json
    print(json.dumps(ler_marca(), indent=2, ensure_ascii=False))
