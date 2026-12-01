# Resumo do repositório: Artes Manuais | Personalizados

Data do levantamento: 2026-12-01. Repositório: `camiinobre/ArtesManuaisArtesanais`. Último commit da `main` visto: `dbb604e`; este arquivo acompanha o PR #14.
Legenda: **[V]** verificado no código ou por comando nesta sessão. **[D]** vem do `CLAUDE.md`/`README.md`, não conferido por mim. **[?]** não verificado.

## O que é

- Site estático da marca de canecas, copos, camisetas e peças sob encomenda (Fortaleza), hospedado no GitHub Pages. [D]
- Sem build, gerenciador de pacotes, banco ou testes automatizados. Cada página é um `.html` com CSS e JS embutidos. [D]
- Única dependência externa: Google Fonts. [D]
- Para ver localmente: `python3 -m http.server 8765`. [D]

## Arquivos

| Arquivo | Linhas | Papel |
|---|---|---|
| `index.html` | 450 | Vitrine por categoria. Constante `WPP`. Listas no fim do `<script>`. [V] |
| `loja.html` | 644 | Vitrine com sacola e Pix estático. `WHATS`, `PIX`, `PIX_DESCONTO` (= 0), `CATS`, `PRODUTOS`. [V] |
| `pedido.html` | 419 | Simulador "Monte seu pedido". `WHATS`, `PRODUTOS`, `ENCOMENDA`. [V] |
| `calculadora.html` | 506 | Uso interno, guarda dados no `localStorage`; nenhuma página aponta para ela. [D] |
| `js/qrcode.js` | 2297 | qrcode-generator (MIT). Não editar. [D] |
| `img/` | 190 arquivos | Fotos dos produtos, `favicon.png`, `og.png`. [V] contagem |

Listas em `index.html` (itens por categoria): canecas 29, camisetas 4, quadros 17, bottons 7, ímãs 4, natal 28. [V]

## Estado atual

- `MODO = "vitrine"` nos três arquivos (`index.html:316`, `loja.html:244`, `pedido.html:174`). [V]
- Vitrine = preços visíveis, sem Pix, sem envio para fora de Fortaleza. [D]
- WhatsApp `5585982197478` igual nos três arquivos. [V]
- `python3 .claude/hooks/confere-produtos.py` terminou com exit 0 e sem saída. [V]
- Árvore de trabalho limpa na hora do levantamento. [V]

## Formatos de produto

- `index.html`: `['arquivo','Nome','Tipo',preco,'descricao']`
- `loja.html`: `P("arquivo","categoria","Tipo","Nome",preco,{...})`
- `pedido.html`: `C("arquivo","Tipo","Nome",preco,{...})`

## Regras que importam

1. **Produto em três lugares.** Cadastrar, renomear, mudar preço ou remover exige atualizar `index.html`, `loja.html` e `pedido.html`. Não unificar as listas sem pedido.
2. **Duas fotos por produto:** `img/nome.webp` (900 px) e `img/nome-sm.webp` (480 px), retrato 4:5. `.claude/skills/novo-produto/fotos.py` gera as duas.
3. **Variação de cor** não é produto novo na loja e no simulador (entra em `fotoCor`), mas tem linha própria em `index.html`.
4. **`MODO` igual nos três arquivos.** Nunca trocar sem pedido explícito.
5. **Contato e pagamento** (WhatsApp, chave/nome/cidade do Pix) só mudam com pedido explícito. O hook `protege-pagamento.py` pede confirmação, mas só vê as ferramentas de edição, não o shell.
6. **Preço não se inventa.** Sem preço informado, perguntar.
7. **Texto em português do Brasil**, só primeira letra maiúscula, sem emoji nem exclamação, preço como `R$ 8,00`. Commits em português.
8. **Mudanças cirúrgicas.** Não refatorar nem padronizar (`WPP` x `WHATS` é proposital). Não adicionar build, framework ou dependência.
9. **Estilo:** variáveis CSS por página, com nomes que não batem (`--papel` é fundo em `index`/`pedido`, cartão em `calculadora`). Cores: índigo `#2A0BA8`, girassol `#FCD71A`, hibisco `#7120BA`, aquarela `#AED4F3`, papel `#FBF5E8`. Fontes: Baloo 2, Nunito, Caveat.

## Automação do repositório

- `.claude/hooks/confere-produtos.py`: roda após edição; acusa produto/foto faltando, preço diferente e `MODO` inválido ou divergente. [V] existe e roda
- `.claude/hooks/protege-pagamento.py`: pede confirmação ao mudar WhatsApp ou Pix. [V] existe
- `.claude/skills/novo-produto`: passo a passo de cadastro. [V] existe
- `.agents/skills/composio` e `skills/editor-de-videos`: não fazem parte do site. [V] existem; conteúdo do `editor-de-videos` [?]

## Pontos corrigidos e pendentes

Corrigidos nesta sessão (PR #14):
- `README.md`: agora cita as quatro páginas, as seis categorias de `index.html` e o formato real da linha de produto (preço e descrição opcionais), e manda cadastrar também em `loja.html` e `pedido.html`. [V]
- Comentário do `MODO` em `index.html`, `loja.html` e `pedido.html`: "(modo atual)" estava em `"catalogo"` e passou para `"vitrine"`. Só texto; o valor de `MODO` não mudou. [V]
- WhatsApp: `(85) 9 8219-7478` no README e `5585982197478` no código são o mesmo número (55 + 85 + 9 8219-7478). [V]

Ainda pendentes:
- Os preços foram conferidos entre páginas pelo hook, não contra as etiquetas reais. [?]
- Renderização em navegador e em celular não foi testada. [?]
- Conteúdo de `skills/editor-de-videos` não foi lido. [?]

## Histórico recente (git)

Modo catálogo sem preços, depois modo vitrine (preços visíveis, sem Pix); 13 canecas novas; loja com Pix e sacola; hook de proteção de pagamento; skill `editor-de-videos`.
