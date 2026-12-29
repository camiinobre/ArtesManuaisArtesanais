# Artes Manuais Artesanais

Site vitrine da marca **Artes Manuais | Personalizados**: canecas, copos, camisetas e peças sob encomenda feitas à mão em Fortaleza.

O site é estático (`index.html`, `loja.html`, `pedido.html` e a pasta `img/`), sem banco de dados, hospedado grátis no GitHub Pages. A `calculadora.html` é de uso interno.

## Como adicionar um produto

1. Coloque duas versões da foto em `img/`: `nome.webp` (900 px de largura) e `nome-sm.webp` (480 px), em retrato 4:5.
2. No final do `index.html`, acrescente uma linha na lista da categoria (`canecas`, `camisetas`, `quadros`, `bottons`, `imas` ou `natal`):
   ```js
   ['arquivo','Frase ou nome da arte','Tipo',preco,'descricao'],
   ```
   `preco` e `descricao` são opcionais.
3. Cadastre o mesmo produto, com o mesmo preço, em `loja.html` e `pedido.html` (ver as seções abaixo).
4. Salve e envie. O link "Pedir esta no WhatsApp" é gerado sozinho.

## Contatos usados no site

- WhatsApp: (85) 9 8219-7478
- Instagram: @artesmanuaisartesanais
- Shopee: https://br.shp.ee/ntZ4soXP

## Página "Monte seu pedido"

`pedido.html` é o simulador de orçamento: o cliente escolhe as peças, vê o total e envia o pedido pronto no WhatsApp. Preços, estoque dos copos e a lista de peças ficam no começo do `<script>` (constantes `PRODUTOS` e `ENCOMENDA`). Ao cadastrar um produto novo no site, acrescente-o também ali.

## Página "Loja" (vitrine + sacola + Pix)

`loja.html` é a vitrine com sacola: a cliente filtra por categoria, escolhe cor/tamanho, monta a sacola, paga com **Pix copia e cola / QR Code** e envia o pedido organizado no WhatsApp (com código `AM-XXXX`).

- Configuração no começo do `<script>`: `PIX` (chave CNPJ, nome, cidade), `PIX_DESCONTO` (0 = sem desconto), `PRODUTOS` e `CATS`.
- O Pix é **estático**: o código já vem com o valor das peças, mas **não há confirmação automática**. Confira o recebimento no extrato antes de produzir.
- Frete e itens "a combinar" ficam fora do valor do Pix e são acertados no WhatsApp.
- O QR Code usa `js/qrcode.js` (biblioteca qrcode-generator, licença MIT), incluída no repositório.
- A lista de produtos hoje está repetida em `index.html`, `pedido.html` e `loja.html`: ao cadastrar um produto, atualize as três.

## Modo do site (catálogo, vitrine ou loja)

No começo do `<script>` de `index.html`, `loja.html` e `pedido.html` há uma linha `const MODO = "vitrine";`. Troque a palavra nos **três** arquivos:

| Modo | Preços | Pix | Envio para outra cidade | Quando usar |
|---|---|---|---|---|
| `catalogo` | ocultos | não | sim (frete a combinar) | enquanto a loja não pode vender com nota |
| `vitrine` | visíveis | não | não, só retirada ou entrega em Fortaleza | se a contabilidade confirmar que venda local sem nota é permitida (modo atual) |
| `loja` | visíveis | sim | sim | com o certificado A1 ativo e emitindo NF-e |
