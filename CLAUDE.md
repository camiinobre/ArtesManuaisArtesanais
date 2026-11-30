# CLAUDE.md

Orientações para trabalhar neste repositório: o site da marca **Artes Manuais | Personalizados** (canecas, copos, camisetas e peças sob encomenda, Fortaleza). O `README.md` explica o site para quem cadastra produtos; este arquivo diz como mexer no código.

## O projeto

Site estático no GitHub Pages. Não há build, gerenciador de pacotes, banco de dados nem testes automatizados. Cada página é um único `.html` com CSS e JavaScript embutidos.

| Arquivo | O que é |
|---|---|
| `index.html` | Vitrine. Listas `canecas` e `camisetas` no fim do `<script>`. |
| `loja.html` | Vitrine com sacola e Pix estático. Configuração no começo do `<script>`: `PIX`, `PIX_DESCONTO`, `CATS`, `PRODUTOS`. |
| `pedido.html` | Simulador "Monte seu pedido". Configuração no começo do `<script>`: `PRODUTOS`, `ENCOMENDA`. |
| `calculadora.html` | Calculadora de preços de uso interno. Nenhuma outra página aponta para ela; guarda os dados no `localStorage` do navegador. |
| `js/qrcode.js` | Biblioteca de terceiros (qrcode-generator, MIT). Não editar. |
| `img/` | Fotos dos produtos, `favicon.png` e `og.png`. |

A única dependência externa é o Google Fonts.

## Regras do projeto

- **Produto em três lugares.** A lista de produtos está repetida em `index.html`, `loja.html` e `pedido.html`, cada uma com formato próprio. Cadastrar, renomear, mudar preço ou remover um produto exige atualizar as três. Não unifique as listas sem pedido.
- **Duas fotos por produto.** `img/nome.webp` (900 px de largura) e `img/nome-sm.webp` (480 px), em retrato 4:5. O `nome` é o identificador usado nas listas.
- **`MODO` igual nos três arquivos.** `index.html`, `loja.html` e `pedido.html` têm `const MODO = "...";` (`catalogo`, `vitrine` ou `loja`). O valor decide se o site mostra preço, aceita Pix e envia para fora de Fortaleza, e depende da situação fiscal da loja. Nunca troque o modo sem pedido explícito, e nunca deixe os arquivos com valores diferentes. Para saber o modo atual, leia o código, não o README.
- **Dados de contato e pagamento.** Número do WhatsApp, chave Pix, nome e cidade do recebedor só mudam com pedido explícito. Um erro aqui manda o dinheiro ou o pedido para o lugar errado.
- **Preço não se inventa.** Se o preço de um produto não foi informado, pergunte.
- **Textos do site em português do Brasil**, no tom que as páginas já usam. Mensagens de commit também em português.

## Como conferir uma mudança

Abra a página alterada no navegador e exercite o que mudou (filtro, sacola, link do WhatsApp, código Pix). Confira também em largura de celular: a maior parte das clientes chega pelo Instagram e pelo WhatsApp.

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

---

Adaptado de [forrestchang/andrej-karpathy-skills](https://github.com/forrestchang/andrej-karpathy-skills).
