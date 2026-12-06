# Marca · Artes Manuais Artesanais

Estilo de legenda aprovado pela dona da marca em 2026-11-30: fundo Índigo, letra Creme, palavra falada em Girassol,
fonte Nunito Bold. A paleta e as fontes abaixo vêm do site da marca (index.html do repositório ArtesManuaisArtesanais).
Os scripts leem as linhas `chave: valor` abaixo. Para trocar a fonte da legenda, mude `fonte` e `arquivo_fonte`.

cor_fundo: #2A0BA8
cor_letra: #FBF5E8
cor_destaque: #FCD71A
fonte: Nunito
arquivo_fonte: fontes/Nunito-Variavel.ttf
posicao_legenda_vertical: 84
posicao_legenda_horizontal: 88

`posicao_legenda_vertical: 84` é o centro da faixa aprovada (no 1080×1920, y de 1556 a 1663), no terço inferior,
sem cobrir as mãos em nenhum quadro. O valor de `posicao_legenda_horizontal` não foi aprovado: é o padrão da skill.

## Paleta completa do site

| Nome no site | Cor | Uso |
| --- | --- | --- |
| indigo | #2A0BA8 | principal: títulos, texto, rodapé; fundo da legenda |
| girassol | #FCD71A | destaque: fundo e palavra falada na legenda |
| hibisco | #7120BA | acento: subtítulos, frases em Caveat |
| aquarela | #AED4F3 | apoio frio: detalhes, molduras |
| papel | #FBF5E8 | molduras de foto, fundos calmos; letra da legenda |
| tinta | #1D0A6E | índigo escuro; alternativa de fundo mais sóbria |

Vermelho e afins não fazem parte da marca (só em campanha sazonal, com moderação).

## Preferências de legenda aprovadas (2026-11-30)

- Bloco com cantos arredondados, do tamanho do texto, nunca faixa de lado a lado: `font-size: 78px`,
  `padding: 14px 34px 20px`, `border-radius: 22px`, `line-height: 1.15`. Se a leitura no celular ficar fraca, subir o peso para 800 e avisar.
- Movimento suave: entrada em 0,4 s (`opacity 0→1`, sobe 12 px, `ease: "sine.out"`), sem salto de escala;
  saída em 0,35 s (`opacity → 0`, `ease: "sine.inOut"`), terminando no fim do grupo.
- Em vídeo com rosto vale também "abaixo do queixo, sem cobrir a boca".
- O terço inferior fica fora da área livre dos aplicativos (nome, descrição e botões podem cobrir): marcar
  `data-layout-allow-safe-zone` e avisar a pessoa.

## Fontes do site

- Legenda: Nunito Bold (700), variável (200–1000). Já vem no HyperFrames e resolve pelo nome; o arquivo
  em `fontes/` só é usado quando existir.
- Títulos ou cartelas, se pedidos: Baloo 2 ExtraBold (800), cor Índigo. Arquivo em `fontes/Baloo2-Variavel.ttf`.
- "Feito à mão": Caveat Bold (700), cor Hibisco. Arquivo em `fontes/Caveat-Variavel.ttf`, para telas de
  passagem ou títulos, não na legenda palavra a palavra: manuscrita de 3 palavras lida em 1 s cansa.
- No máximo 2 fontes por bloco. Todas são Google Fonts, licença OFL. Os arquivos são variáveis (todos os pesos).

## Logo

- `kit-de-marca/logo.webp` (591x591, fundo transparente), copiado do site. Regra da marca: usar sempre a imagem
  original; nunca redesenhar, recriar com IA, recolorir, esticar ou cortar; só redimensionar proporcionalmente e posicionar.
- Prioridade: se existir `kit-de-marca/` na pasta onde o Claude foi aberto, use o logo de lá; senão, este.
- Posição aprovada (2026-11-30): canto inferior direito, 110 px de largura (no 1080×1920: `left: 920px; top: 1730px;
  width: 110px`), com `data-layout-allow-safe-zone`. Nunca sobre as mãos ou o rosto. Mostrar no quadro de prévia antes de exportar.
