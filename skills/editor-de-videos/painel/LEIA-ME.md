# Painel do Editor de Vídeos

Página local (só neste computador) para usar o editor de vídeos sem abrir o Claude.

## Como abrir

Dois cliques em **Painel do Editor** na Área de Trabalho. Uma janela preta abre (deixe aberta) e o navegador mostra o painel em http://127.0.0.1:4321. Para desligar, feche a janela preta.

## Como usar

1. Arraste o vídeo bruto para a área amarela (o painel faz uma cópia em `%USERPROFILE%\Videos-editados\<data>-<nome>\`; o original não muda).
2. Responda às três perguntas e clique em **Começar a edição**.
3. Leia o roteiro limpo. **Pode cortar** ou escreva um ajuste.
4. Veja o quadro com a legenda. **Pode exportar** ou escreva um ajuste.
5. Assista ao vídeo pronto na mesa (ele também fica na pasta do vídeo). Depois diga o que pode ir para a lixeira.

Os vídeos recentes ficam listados na página inicial: dá para voltar a qualquer um e continuar de onde parou.

## Primeiro uso: login do Claude no terminal

O painel usa o Claude Code do terminal (com a sua assinatura). Se aparecer "o login expirou":

1. Abra o PowerShell.
2. Digite `claude` e Enter.
3. Digite `/login` e Enter, e entre na sua conta no navegador.
4. Feche o PowerShell e clique em **Continuar de onde parou** no painel.

## Por dentro

- `server.mjs`: servidor local (Node, sem dependências). Só aceita conexões do próprio computador e só mostra arquivos de `Videos-editados`.
- `public/index.html`: a página.
- Cada vídeo tem um `painel.json` na pasta dele com as respostas, a conversa e a sessão do Claude.
- O Claude roda com a skill `editor-de-videos`, com permissão para comandos e edição de arquivos sem pedir a cada passo (`--permission-mode acceptEdits` e ferramentas liberadas). As aprovações que importam (cortar, exportar, lixeira) são os botões do painel.
