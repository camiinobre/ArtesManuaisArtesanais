// Painel do Editor de Vídeos — Artes Manuais Artesanais
// Servidor local (só 127.0.0.1). Sem dependências: node server.mjs
// Recebe o vídeo, guarda cada projeto em Videos-editados e conversa com o Claude Code
// (skill editor-de-videos) em modo não interativo, retomando a mesma sessão a cada aprovação.

import http from "node:http";
import fs from "node:fs";
import fsp from "node:fs/promises";
import path from "node:path";
import os from "node:os";
import { spawn } from "node:child_process";
import { fileURLToPath } from "node:url";

const AQUI = path.dirname(fileURLToPath(import.meta.url));
const PUBLICO = path.join(AQUI, "public");
const HOME = os.homedir();
const BASE = path.join(HOME, "Videos-editados");
const KIT = "C:\\kit-de-marca";
const SKILLS = path.join(HOME, ".claude", "skills");
const PORTA = Number(process.env.PORTA || 4321);
const CLAUDE = process.env.CLAUDE_BIN || path.join(HOME, ".local", "bin", "claude.exe");

const EXT_VIDEO = new Set([".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi", ".3gp"]);
const MIME = {
  ".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
  ".webp": "image/webp", ".svg": "image/svg+xml", ".ttf": "font/ttf", ".woff2": "font/woff2", ".txt": "text/plain; charset=utf-8",
  ".mp4": "video/mp4", ".m4v": "video/mp4", ".mov": "video/quicktime", ".webm": "video/webm", ".mkv": "video/x-matroska",
};

fs.mkdirSync(BASE, { recursive: true });

// ---------- utilidades ----------
const dentroDe = (pai, filho) => {
  const rel = path.relative(path.resolve(pai), path.resolve(filho));
  return rel && !rel.startsWith("..") && !path.isAbsolute(rel);
};
const json = (res, code, obj) => {
  res.writeHead(code, { "Content-Type": MIME[".json"], "Cache-Control": "no-store" });
  res.end(JSON.stringify(obj));
};
const lerCorpo = (req, limite = 1e6) =>
  new Promise((ok, falha) => {
    let s = "";
    req.on("data", (c) => { s += c; if (s.length > limite) { falha(new Error("corpo grande demais")); req.destroy(); } });
    req.on("end", () => { try { ok(s ? JSON.parse(s) : {}); } catch (e) { falha(e); } });
    req.on("error", falha);
  });
const slug = (s) =>
  s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/\.[^.]+$/, "")
    .replace(/[^a-zA-Z0-9]+/g, "-").replace(/^-+|-+$/g, "").toLowerCase().slice(0, 50) || "video";
const agora = () => new Date().toISOString();

function pastaDoProjeto(id) {
  if (!id || /[\\/]|\.\./.test(id)) return null;
  const p = path.join(BASE, id);
  return dentroDe(BASE, p) && fs.existsSync(path.join(p, "painel.json")) ? p : null;
}
async function lerProjeto(p) {
  return JSON.parse((await fsp.readFile(path.join(p, "painel.json"), "utf8")).replace(/^﻿/, ""));
}
async function salvarProjeto(p, dados) {
  dados.atualizado = agora();
  await fsp.writeFile(path.join(p, "painel.json"), JSON.stringify(dados, null, 1), "utf8");
}

// ---------- eventos ao vivo (SSE) ----------
const ouvintes = new Map(); // id -> Set(res)
function avisar(id, evento) {
  for (const res of ouvintes.get(id) || []) res.write(`data: ${JSON.stringify(evento)}\n\n`);
}

// ---------- conversa com o Claude ----------
const trabalhos = new Map(); // id -> processo

const REGRAS_DO_PAINEL = `
Você está rodando dentro do PAINEL DO EDITOR, uma página local que a Camila usa no navegador.
Ela NÃO vê comandos nem resultados de ferramentas: vê só o texto das suas mensagens. Escreva para ela em português simples.

- Siga SEMPRE a skill editor-de-videos (leia SKILL.md, marca.md e aprendizados.md) e todas as regras dela.
- O vídeo já foi copiado para a pasta atual como original.<ext>. Não copie de novo. Trabalhe só dentro da pasta atual.
- As três perguntas iniciais já foram respondidas no painel (estão no primeiro pedido). Não pergunte de novo.
- Não use AskUserQuestion. Quando precisar da aprovação ou de uma resposta dela, termine a mensagem com UMA destas linhas, sozinha,
  e encerre o turno (não continue o trabalho):
    [[AGUARDANDO:roteiro]]   depois de mostrar o roteiro limpo (ela responde "Pode cortar" ou pede ajustes)
    [[AGUARDANDO:previa]]    depois de mostrar o quadro com a legenda (ela responde "Pode exportar" ou pede ajustes)
    [[AGUARDANDO:limpeza]]   depois de listar os arquivos pesados com tamanho (ela responde o que pode ir para a lixeira)
    [[AGUARDANDO:resposta]]  para qualquer outra pergunta
- Para mostrar uma imagem ou um vídeo no painel, escreva numa linha sozinha: [[MOSTRAR:C:\\caminho\\completo\\arquivo.png]]
  (o arquivo precisa estar dentro de ${BASE}).
- Quando o vídeo final estiver exportado e conferido, escreva numa linha sozinha: [[VIDEO_FINAL:C:\\caminho\\completo\\final.mp4]]
- Lixeira: só com o "pode" dela, e mandando para a Lixeira do Windows (nunca apagar de vez), por exemplo:
  Add-Type -AssemblyName Microsoft.VisualBasic; [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile('<arquivo>','OnlyErrorDialogs','SendToRecycleBin')
- Mensagens curtas: o que foi feito, o que você encontrou e o que precisa dela.
`.trim();

function marcadores(texto) {
  const m = { aguardando: null, mostrar: [], videoFinal: null };
  texto = texto.replace(/\[\[AGUARDANDO:([a-z]+)\]\]/g, (_, a) => { m.aguardando = a; return ""; });
  texto = texto.replace(/\[\[MOSTRAR:([^\]]+)\]\]/g, (_, c) => { m.mostrar.push(c.trim()); return ""; });
  texto = texto.replace(/\[\[VIDEO_FINAL:([^\]]+)\]\]/g, (_, c) => { m.videoFinal = c.trim(); return ""; });
  return { texto: texto.trim(), ...m };
}

function descreverFerramenta(nome, input = {}) {
  if (input.description) return input.description;
  const base = (f) => (f ? path.basename(String(f)) : "");
  switch (nome) {
    case "Read": return `Lendo ${base(input.file_path)}`;
    case "Write": return `Escrevendo ${base(input.file_path)}`;
    case "Edit": return `Ajustando ${base(input.file_path)}`;
    case "Skill": return `Abrindo a skill ${input.skill || ""}`.trim();
    case "Glob": case "Grep": return "Procurando arquivos";
    default: return `Trabalhando (${nome})`;
  }
}

async function registrar(p, dados, msg) {
  dados.conversa.push({ ...msg, ts: agora() });
  await salvarProjeto(p, dados);
  avisar(dados.id, { tipo: "mensagem", mensagem: dados.conversa.at(-1) });
}

async function rodarClaude(p, texto) {
  const dados = await lerProjeto(p);
  if (trabalhos.has(dados.id)) throw new Error("O editor já está trabalhando neste vídeo.");
  if (!fs.existsSync(CLAUDE)) throw new Error(`Não achei o Claude Code em ${CLAUDE}.`);

  const args = [
    "-p", "--output-format", "stream-json", "--verbose",
    "--permission-mode", "acceptEdits",
    "--allowedTools", "Bash,PowerShell,Read,Write,Edit,Glob,Grep,Skill",
    "--add-dir", KIT, "--add-dir", SKILLS, "--add-dir", BASE,
    "--append-system-prompt", REGRAS_DO_PAINEL,
  ];
  if (dados.sessao) args.push("--resume", dados.sessao);

  dados.estado = "trabalhando";
  dados.aguardando = null;
  dados.erro = null;
  await salvarProjeto(p, dados);
  avisar(dados.id, { tipo: "estado", estado: "trabalhando" });

  // Ambiente limpo: se o painel foi ligado de dentro do app do Claude, as variáveis CLAUDE_*/ANTHROPIC_* dele
  // fariam o claude do terminal ignorar o login da Camila.
  const env = Object.fromEntries(Object.entries(process.env).filter(([k]) => !/^(CLAUDE|ANTHROPIC)/i.test(k)));
  const proc = spawn(CLAUDE, args, {
    cwd: p, windowsHide: true,
    env: { ...env, PYTHONIOENCODING: "utf-8", HF_HUB_DISABLE_TELEMETRY: "1" },
  });
  trabalhos.set(dados.id, proc);
  proc.stdin.end(texto, "utf8");

  let resto = "", erroTxt = "";
  const fila = []; // processa uma linha por vez para não embaralhar gravações
  let ocupado = false;
  const processar = async () => {
    if (ocupado) return; ocupado = true;
    while (fila.length) {
      const linha = fila.shift();
      let ev; try { ev = JSON.parse(linha); } catch { continue; }
      const d = await lerProjeto(p);
      if (ev.session_id && d.sessao !== ev.session_id) { d.sessao = ev.session_id; await salvarProjeto(p, d); }
      if (ev.type === "assistant" && ev.message?.content) {
        for (const c of ev.message.content) {
          if (c.type === "text" && c.text.trim()) {
            // mensagens técnicas de login viram o aviso em português, não uma fala do editor
            if (/not logged in|login expired|run \/login|re-authenticate/i.test(c.text)) { d.erro = c.text; await salvarProjeto(p, d); continue; }
            const m = marcadores(c.text);
            if (m.aguardando) d.aguardando = m.aguardando;
            if (m.videoFinal) d.videoFinal = m.videoFinal;
            if (m.mostrar.length) d.ultimaImagem = m.mostrar.at(-1);
            await registrar(p, d, { de: "editor", texto: m.texto, mostrar: m.mostrar, videoFinal: m.videoFinal });
          } else if (c.type === "tool_use") {
            const s = descreverFerramenta(c.name, c.input);
            d.status = s; await salvarProjeto(p, d);
            avisar(d.id, { tipo: "status", status: s });
          }
        }
      } else if (ev.type === "result") {
        if (ev.is_error) d.erro = ev.result || ev.subtype || "erro desconhecido";
        await salvarProjeto(p, d);
      }
    }
    ocupado = false;
  };

  proc.stdout.setEncoding("utf8");
  proc.stdout.on("data", (c) => {
    resto += c;
    const linhas = resto.split(/\r?\n/); resto = linhas.pop();
    fila.push(...linhas.filter(Boolean)); processar();
  });
  proc.stderr.setEncoding("utf8");
  proc.stderr.on("data", (c) => { erroTxt += c; });
  proc.on("close", async (codigo) => {
    if (resto.trim()) fila.push(resto);
    await processar();
    while (ocupado) await new Promise((r) => setTimeout(r, 50));
    trabalhos.delete(dados.id);
    const d = await lerProjeto(p);
    d.status = null;
    if (codigo !== 0 && !d.erro) d.erro = (erroTxt.trim().split("\n").pop() || `o editor parou (código ${codigo})`).slice(0, 400);
    if (d.erro && /not logged in|login|authenticat/i.test(d.erro)) d.erro = "O Claude Code do terminal não está conectado à sua conta (o login expirou). Abra o PowerShell, digite claude, depois /login, entre na sua conta e tente de novo.";
    d.estado = d.erro ? "erro" : d.aguardando ? "aguardando" : "pronto";
    if (!d.aguardando && !d.erro) d.aguardando = "resposta";
    await salvarProjeto(p, d);
    avisar(d.id, { tipo: "estado", estado: d.estado, aguardando: d.aguardando, erro: d.erro, videoFinal: d.videoFinal, ultimaImagem: d.ultimaImagem });
  });
  proc.on("error", async (e) => {
    trabalhos.delete(dados.id);
    const d = await lerProjeto(p);
    d.estado = "erro"; d.erro = `Não consegui abrir o Claude Code: ${e.message}`; await salvarProjeto(p, d);
    avisar(d.id, { tipo: "estado", estado: "erro", erro: d.erro });
  });
}

function primeiroPedido(dados, r) {
  const legenda = r.legendas ? "Sim, com legendas." : "Não, só o corte limpo (sem legendas).";
  return [
    `Edite o vídeo desta pasta seguindo a skill editor-de-videos.`,
    `Arquivo copiado: ${path.join(BASE, dados.id, dados.original)} (o original dela continua intacto onde estava).`,
    ``,
    `Respostas às três perguntas:`,
    `1. Onde será publicado: ${r.plataforma}.`,
    `2. O que a pessoa deve fazer ao final: ${r.objetivo || "(ela não respondeu)"}.`,
    `3. Legendas: ${legenda}`,
    r.observacoes ? `\nObservações dela: ${r.observacoes}` : ``,
    ``,
    `Comece: confira o vídeo (duração, resolução, quadros por segundo), transcreva e mostre o roteiro limpo. Pare e espere a aprovação.`,
  ].join("\n");
}

// ---------- cópia leve para assistir no navegador ----------
// O celular grava em HEVC, que o navegador nem sempre mostra. Faz uma versão H.264 pequena só para a mesa.
const gerandoPrevia = new Set(); // uma geração por projeto (a cada vez que o servidor liga)
function gerarPrevia(p, id, original) {
  if (gerandoPrevia.has(id)) return;
  gerandoPrevia.add(id);
  const saida = path.join(p, "previa-painel.mp4");
  const proc = spawn("ffmpeg", [
    "-nostdin", "-v", "error", "-y", "-i", path.join(p, original),
    "-vf", "scale='if(gt(iw,ih),-2,720)':'if(gt(iw,ih),720,-2)'",
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", saida,
  ], { windowsHide: true });
  proc.on("close", async (codigo) => {
    if (codigo !== 0) return;
    const d = await lerProjeto(p);
    d.previaOriginal = saida;
    await salvarProjeto(p, d);
    avisar(id, { tipo: "previa", previaOriginal: saida });
  });
  proc.on("error", () => {});
}

// ---------- servir arquivos ----------
async function servirArquivo(req, res, arquivo) {
  let st;
  try { st = await fsp.stat(arquivo); } catch { res.writeHead(404); return res.end("não encontrado"); }
  const tipo = MIME[path.extname(arquivo).toLowerCase()] || "application/octet-stream";
  const range = req.headers.range;
  if (range && /^bytes=/.test(range)) {
    const [a, b] = range.replace("bytes=", "").split("-");
    const ini = Number(a) || 0, fim = b ? Math.min(Number(b), st.size - 1) : st.size - 1;
    res.writeHead(206, { "Content-Type": tipo, "Content-Range": `bytes ${ini}-${fim}/${st.size}`, "Accept-Ranges": "bytes", "Content-Length": fim - ini + 1 });
    return fs.createReadStream(arquivo, { start: ini, end: fim }).pipe(res);
  }
  res.writeHead(200, { "Content-Type": tipo, "Content-Length": st.size, "Accept-Ranges": "bytes", "Cache-Control": "no-cache" });
  fs.createReadStream(arquivo).pipe(res);
}

// ---------- rotas ----------
const servidor = http.createServer(async (req, res) => {
  const url = new URL(req.url, `http://${req.headers.host}`);
  const rota = url.pathname;
  try {
    // recusa pedidos vindos de outros sites (só a própria página pode usar a API)
    if (req.method !== "GET" && req.headers.origin && !/^http:\/\/(127\.0\.0\.1|localhost):\d+$/.test(req.headers.origin)) {
      return json(res, 403, { erro: "origem não permitida" });
    }

    if (rota === "/api/projetos" && req.method === "GET") {
      const itens = [];
      for (const nome of await fsp.readdir(BASE)) {
        const p = pastaDoProjeto(nome);
        if (!p) continue;
        const d = await lerProjeto(p);
        itens.push({ id: d.id, nome: d.nome, criado: d.criado, atualizado: d.atualizado, estado: trabalhos.has(d.id) ? "trabalhando" : d.estado, videoFinal: d.videoFinal });
      }
      itens.sort((a, b) => (b.atualizado || "").localeCompare(a.atualizado || ""));
      return json(res, 200, itens);
    }

    if (rota === "/api/enviar" && req.method === "POST") {
      const nome = decodeURIComponent(req.headers["x-nome"] || "video.mp4");
      const ext = path.extname(nome).toLowerCase();
      if (!EXT_VIDEO.has(ext)) return json(res, 400, { erro: `Esse arquivo (${ext || "sem extensão"}) não parece ser um vídeo.` });
      const data = new Date().toISOString().slice(0, 10);
      let id = `${data}-${slug(nome)}`, n = 2;
      while (fs.existsSync(path.join(BASE, id))) id = `${data}-${slug(nome)}-${n++}`;
      const p = path.join(BASE, id);
      await fsp.mkdir(p, { recursive: true });
      const original = `original${ext}`;
      await new Promise((ok, falha) => {
        const w = fs.createWriteStream(path.join(p, original));
        req.pipe(w); w.on("finish", ok); w.on("error", falha); req.on("error", falha);
      });
      const dados = { id, nome, original, criado: agora(), estado: "perguntas", conversa: [], sessao: null, aguardando: null, respostas: null };
      await salvarProjeto(p, dados);
      gerarPrevia(p, id, original);
      return json(res, 200, dados);
    }

    if (rota === "/api/projeto" && req.method === "GET") {
      const p = pastaDoProjeto(url.searchParams.get("id"));
      if (!p) return json(res, 404, { erro: "Projeto não encontrado." });
      const d = await lerProjeto(p);
      if (trabalhos.has(d.id)) d.estado = "trabalhando";
      else if (d.estado === "trabalhando") d.estado = "parado"; // servidor reiniciou no meio
      if (!d.previaOriginal) gerarPrevia(p, d.id, d.original);
      return json(res, 200, { ...d, pasta: p });
    }

    if (rota === "/api/iniciar" && req.method === "POST") {
      const r = await lerCorpo(req);
      const p = pastaDoProjeto(r.id);
      if (!p) return json(res, 404, { erro: "Projeto não encontrado." });
      const d = await lerProjeto(p);
      d.respostas = { plataforma: r.plataforma, objetivo: r.objetivo, legendas: !!r.legendas, observacoes: r.observacoes || "" };
      const pedido = primeiroPedido(d, d.respostas);
      d.conversa.push({ de: "voce", texto: `Publicar no ${r.plataforma}. No final: ${r.objetivo || "—"}. ${r.legendas ? "Com legendas." : "Só o corte limpo."}${r.observacoes ? " " + r.observacoes : ""}`, ts: agora() });
      await salvarProjeto(p, d);
      await rodarClaude(p, pedido);
      return json(res, 200, { ok: true });
    }

    if (rota === "/api/responder" && req.method === "POST") {
      const r = await lerCorpo(req);
      const p = pastaDoProjeto(r.id);
      if (!p) return json(res, 404, { erro: "Projeto não encontrado." });
      const texto = String(r.texto || "").trim();
      if (!texto) return json(res, 400, { erro: "Escreva uma resposta." });
      const d = await lerProjeto(p);
      await registrar(p, d, { de: "voce", texto });
      await rodarClaude(p, texto);
      return json(res, 200, { ok: true });
    }

    if (rota === "/api/parar" && req.method === "POST") {
      const r = await lerCorpo(req);
      const proc = trabalhos.get(r.id);
      if (proc) spawn("taskkill", ["/pid", String(proc.pid), "/T", "/F"], { windowsHide: true });
      return json(res, 200, { ok: !!proc });
    }

    if (rota === "/api/eventos" && req.method === "GET") {
      const id = url.searchParams.get("id");
      if (!pastaDoProjeto(id)) { res.writeHead(404); return res.end(); }
      res.writeHead(200, { "Content-Type": "text/event-stream", "Cache-Control": "no-store", Connection: "keep-alive" });
      res.write(": ok\n\n");
      if (!ouvintes.has(id)) ouvintes.set(id, new Set());
      ouvintes.get(id).add(res);
      const vivo = setInterval(() => res.write(": .\n\n"), 20000);
      req.on("close", () => { clearInterval(vivo); ouvintes.get(id)?.delete(res); });
      return;
    }

    if (rota === "/arquivo" && req.method === "GET") {
      const alvo = path.resolve(url.searchParams.get("p") || "");
      if (!dentroDe(BASE, alvo)) { res.writeHead(403); return res.end("fora da pasta Videos-editados"); }
      return servirArquivo(req, res, alvo);
    }

    if (rota === "/api/abrir-pasta" && req.method === "POST") {
      const r = await lerCorpo(req);
      const p = pastaDoProjeto(r.id);
      if (p) spawn("explorer.exe", [p], { detached: true, windowsHide: false }).unref();
      return json(res, 200, { ok: !!p });
    }

    // arquivos da página
    if (req.method === "GET") {
      const alvo = path.resolve(PUBLICO, "." + (rota === "/" ? "/index.html" : decodeURIComponent(rota)));
      if (alvo !== path.join(PUBLICO, "index.html") && !dentroDe(PUBLICO, alvo)) { res.writeHead(403); return res.end(); }
      return servirArquivo(req, res, alvo);
    }
    res.writeHead(405); res.end();
  } catch (e) {
    json(res, 500, { erro: e.message });
  }
});

servidor.listen(PORTA, "127.0.0.1", () => {
  console.log(`Painel do Editor rodando em http://127.0.0.1:${PORTA}  (feche esta janela para desligar)`);
});
