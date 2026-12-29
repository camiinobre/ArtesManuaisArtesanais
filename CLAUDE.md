# CLAUDE.md

Orientações para trabalhar neste repositório: o site da marca **Artes Manuais | Personalizados** (canecas, copos, camisetas e peças sob encomenda, Fortaleza). O `README.md` explica o site para quem cadastra produtos; este arquivo diz como mexer no código.

## O projeto

Site estático no GitHub Pages. Não há build, gerenciador de pacotes, banco de dados nem testes automatizados. Cada página é um único `.html` com CSS e JavaScript embutidos.

| Arquivo | O que é |
|---|---|
| `index.html` | Vitrine. Uma lista por categoria no fim do `<script>`: `canecas`, `camisetas`, `quadros`, `bottons`, `imas`, `natal`. Formato `['arquivo','Nome','Tipo',preco,'descricao']`. |
| `loja.html` | Vitrine com sacola e Pix estático. Configuração no começo do `<script>`: `PIX`, `PIX_DESCONTO`, `CATS`, `PRODUTOS`. Formato `P("arquivo","categoria","Tipo","Nome",preco,{...})`. |
| `pedido.html` | Simulador "Monte seu pedido". Configuração no começo do `<script>`: `PRODUTOS`, `ENCOMENDA`. Formato `C("arquivo","Tipo","Nome",preco,{...})`. É a única página com tema escuro além da loja. |
| `calculadora.html` | Calculadora de preços de uso interno. Nenhuma outra página aponta para ela; guarda os dados no `localStorage` do navegador. |
| `js/qrcode.js` | Biblioteca de terceiros (qrcode-generator, MIT). Não editar. |
| `img/` | Fotos dos produtos, `favicon.png` e `og.png`. |
| `skills/editor-de-videos/` | Skill de edição de vídeo (legendas com HyperFrames) e painel local em `painel/` (Node sem dependências, só Windows). Não faz parte do site e nada nas páginas aponta para ele. |

A única dependência externa é o Google Fonts.

Tudo o que está no repositório é publicado pelo GitHub Pages, inclusive `skills/`. Não coloque nada privado ali. Fonte nova entra com o texto da licença OFL ao lado.

Para ver o site localmente:

```bash
python3 -m http.server 8765
```

## Regras do projeto

- **Produto em três lugares.** A lista de produtos está repetida em `index.html`, `loja.html` e `pedido.html`, cada uma com formato próprio. Cadastrar, renomear, mudar preço ou remover um produto exige atualizar as três. Não unifique as listas sem pedido.
- **Duas fotos por produto.** `img/nome.webp` (900 px de largura) e `img/nome-sm.webp` (480 px), em retrato 4:5. O `nome` é o identificador usado nas listas.
- **`MODO` igual nos três arquivos.** `index.html`, `loja.html` e `pedido.html` têm `const MODO = "...";` (`catalogo`, `vitrine` ou `loja`). O valor decide se o site mostra preço, aceita Pix e envia para fora de Fortaleza, e depende da situação fiscal da loja. Nunca troque o modo sem pedido explícito, e nunca deixe os arquivos com valores diferentes. Para saber o modo atual, busque `const MODO` nos três arquivos, sem ler os arquivos inteiros e sem confiar no README.
- **Dados de contato e pagamento.** Número do WhatsApp, chave Pix, nome e cidade do recebedor só mudam com pedido explícito. Um erro aqui manda o dinheiro ou o pedido para o lugar errado. O hook `.claude/hooks/protege-pagamento.py` pede confirmação quando uma edição muda o número do WhatsApp (constante, link `wa.me` ou o número escrito na tela) ou a chave, o nome ou a cidade do Pix. Ele só vê edições feitas pelas ferramentas de edição, não por comando de shell.
- **Preço não se inventa.** Se o preço de um produto não foi informado, pergunte.
- **Textos do site em português do Brasil**, no tom que as páginas já usam. Mensagens de commit também em português.
- **Paleta e legenda do vídeo em dois lugares.** `skills/editor-de-videos/marca.md` repete as cores da marca; ao mudar a paleta do site, atualize os dois. O Whisper da skill usa `~/.venvs/whisper`.

## Modos do site

| Modo | Preços | Pix | Envio para outra cidade |
| --- | --- | --- | --- |
| `catalogo` | ocultos | não | sim, frete a combinar |
| `vitrine` | visíveis | não | não, só retirada ou entrega em Fortaleza |
| `loja` | visíveis | sim | sim |

Ao mexer em preço, Pix ou entrega, confira o resultado nos três modos: cada um esconde partes diferentes da página. A regra de nunca trocar o `MODO` sem pedido explícito está em "Regras do projeto".

## Produto novo

1. Duas fotos em `img/` (regra acima). `.claude/skills/novo-produto/fotos.py` gera as duas a partir da original.
2. Linha nas três listas, no formato de cada página.
3. Variação de cor não é produto novo no simulador nem na loja: entra em `fotoCor` do produto principal (ver `estrela-marrom` e `nordeste-preta`), mas tem linha própria em `index.html`.
4. O preço é o mesmo nas páginas em que aparece.

O skill `/novo-produto` faz esse passo a passo. O hook `.claude/hooks/confere-produtos.py` roda sozinho depois de cada edição do Claude nessas páginas ou em `img/` e acusa produto faltando, foto faltando, preço diferente e `MODO` diferente, inválido ou ausente. Para rodar à mão:

```bash
python3 .claude/hooks/confere-produtos.py
```

## Estilo

- Cada página declara as próprias variáveis CSS, e os nomes não batem: `--papel` é o fundo em `index.html` e `pedido.html` e é o cartão em `calculadora.html`; `--tinta` e `--linha` têm valores diferentes. Mudança de cor precisa ser conferida página por página.
- Cores da marca: índigo `#2A0BA8`, girassol `#FCD71A`, hibisco `#7120BA`, aquarela `#AED4F3`, papel `#FBF5E8`.
- Baloo 2 nos títulos e botões, Nunito no texto, Caveat só no que seria escrito à mão (nome da arte, legenda, assinatura).
- Texto da interface só com a primeira letra maiúscula, sem emoji e sem ponto de exclamação, e preço no formato `R$ 8,00`. A exceção são os quatro emojis da mensagem pronta do WhatsApp da loja, que ficam.
- Contraste: em `pedido.html` e `loja.html`, borda de controle usa `--borda-campo` (não `--linha`) e o foco usa `--foco`. Link sem classe é `--indigo`.

## Como conferir uma mudança

Abra a página alterada no navegador e exercite o que mudou (filtro, sacola, link do WhatsApp, código Pix). Confira também em largura de celular: a maior parte das clientes chega pelo Instagram e pelo WhatsApp. Depois rode o hook de conferência (comando acima).

## 1. Pensar antes de mexer

**Não presuma. Não esconda dúvida. Mostre as alternativas.**

- Declare as premissas. Na dúvida, pergunte.
- Se o pedido admite mais de uma leitura, apresente as leituras em vez de escolher em silêncio.
- Se existe um caminho mais simples, diga. Discorde quando houver motivo.
- Se algo não está claro, pare e diga o que está confuso.

## 2. Simplicidade primeiro

**O mínimo de código que resolve o pedido. Nada especulativo.**

- Nenhuma funcionalidade além do que foi pedido.
- Nenhuma abstração para código usado uma vez só.
- Nenhuma "flexibilidade" ou configuração que ninguém pediu.
- Nenhum tratamento de erro para cenário impossível.
- Nada de framework, etapa de build, dependência nova ou divisão das páginas em vários arquivos sem pedido. O site funciona porque é simples de editar e de publicar.

## 3. Mudanças cirúrgicas

**Mexa só no necessário. Limpe só a sua própria bagunça.**

- Não "melhore" código, comentário ou formatação vizinhos.
- Não refatore o que não está quebrado.
- Siga o estilo de cada arquivo, mesmo que você fizesse diferente. Os arquivos não têm o mesmo estilo entre si (`WPP` em um, `WHATS` em outro): não padronize sem pedido.
- Se notar código morto ou informação desatualizada sem relação com o pedido, avise em vez de apagar.
- Remova o que a sua mudança deixou sem uso; não remova o que já estava sem uso antes.

O teste: cada linha alterada deve se ligar diretamente ao pedido.

## 4. Economia de contexto

- Busque primeiro, depois leia: ache o trecho com busca e abra só ele, não o arquivo inteiro.
- Exploração ampla do projeto e saídas com mais de ~40 linhas (logs, testes) vão para um subagente, que devolve só um resumo curto. A saída do hook de conferência, que é curta, fica na conversa.
- Subagentes só pesquisam e leem. Edição de WhatsApp, Pix e preço fica na conversa principal.
- Mostre só as linhas alteradas. Imprima o arquivo inteiro só se eu pedir.
- Não repita o que já combinamos nem o que eu escrevi, premissas incluídas.
- Brevidade não substitui a seção 1: pedido ambíguo se pergunta antes, em uma ou duas linhas.
- Avisos da seção 3 (código morto, informação desatualizada) vão em uma linha, no fim da resposta.
- Quando a tarefa mudar ou a conversa ficar longa, sugira `/clear` ou `/compact`. Antes de sugerir `/clear`, diga em uma linha o que precisa ir para o CLAUDE.md.
- Respostas curtas: o resultado e o próximo passo. Detalhes só sob pedido.

---

Adaptado de [forrestchang/andrej-karpathy-skills](https://github.com/forrestchang/andrej-karpathy-skills).
