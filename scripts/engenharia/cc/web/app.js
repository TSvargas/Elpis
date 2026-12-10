/* ═══════════════════════════════════════════════════════════════════
   ELPIS CC · página local de observação do harness da Elpis

   ES module, sem framework e sem build. A página só lê: não aceita, não
   devolve, não retoma e não roda nada.

   Regras de código:
   - todo dado vira DOM por createTextNode/textContent; nunca innerHTML,
     porque títulos, motivos e problemas são texto livre;
   - tamanho dinâmico entra por style.setProperty('--x', …), sem estilo inline;
   - null é "não registrado"; fonte ausente é "fonte ausente"; nenhum dado
     fictício fora de ?exemplo=1;
   - a atualização preserva painel aberto, rolagem, filtros e foco.

   Contrato dos dados: elpis-cc-v1 (ref/contrato.md).
   ═══════════════════════════════════════════════════════════════════ */

const CHAVE_TEMA = 'elpis-cc:tema';
const NS_SVG = 'http://www.w3.org/2000/svg';
const EXEMPLO = new URLSearchParams(location.search).get('exemplo') === '1';
const html = document.documentElement;

const VISTAS = [
  { id: 'agora', rotulo: 'Agora' },
  { id: 'workflows', rotulo: 'Workflows' },
  { id: 'handoffs', rotulo: 'Handoffs' },
  { id: 'arcs', rotulo: 'Arcs e pieces' },
  { id: 'saude', rotulo: 'Saúde' },
  { id: 'fontes', rotulo: 'Fontes' },
];

/* ───────────────────────── estado ───────────────────────── */

const E = {
  dados: null,        // último estado elpis-cc-v1 lido
  erro: null,         // { msg } da última busca com falha
  desvio: 0,          // exemplo: o relógio parte de gerado_em
  buscando: false,
  timer: null,
  graca: 0,           // ao voltar à aba, não acusa dados parados por alguns segundos
  assinatura: null,
  pendente: false,    // render adiado porque há texto selecionado
};

const UI = {
  vista: 'agora',
  filtroHandoffs: 'todos',
  filtroPieces: 'todos',
  sevSaude: { P0: true, P1: true, P2: false },
  abertos: new Map(),       // seções recolhíveis: chave → boolean
  painel: null,             // { tipo, id | wf+passo, pai }
  painelRetorno: null,      // data-foco do item que abriu o painel
  painelAssin: null,
  destaqueWf: null,
  rolarPara: false,
  centrada: new Map(),
  avisoChave: '',
  tema: { ds: 'orison', acento: 'orange', modo: 'system' },
  temaSalvo: false,
  fila: Promise.resolve(),
  erroTema: null,
};

let IX = { handoffs: new Map(), pieces: new Map() };

/* ───────────────────────── DOM ───────────────────────── */

const $ = (sel, raiz = document) => raiz.querySelector(sel);

function h(tag, props, ...filhos) {
  const el = document.createElement(tag);
  if (props) {
    for (const [k, v] of Object.entries(props)) {
      if (v == null || v === false) continue;
      if (k === 'class') el.className = v;
      else if (k === 'vars') for (const [n, val] of Object.entries(v)) el.style.setProperty(n, val);
      else if (k.startsWith('on') && typeof v === 'function') el.addEventListener(k.slice(2), v);
      else if (v === true) el.setAttribute(k, '');
      else el.setAttribute(k, String(v));
    }
  }
  anexar(el, filhos);
  return el;
}

// Como anexar(), mas troca os filhos: o replaceChildren nativo escreveria "null".
function substituir(pai, ...filhos) {
  pai.replaceChildren();
  anexar(pai, filhos);
}

function anexar(pai, filhos) {
  for (const f of filhos.flat(Infinity)) {
    if (f == null || f === false) continue;
    pai.append(f instanceof Node ? f : document.createTextNode(String(f)));
  }
}

const lista = (x) => (Array.isArray(x) ? x : []);

/* ───────────────────────── ícones ─────────────────────────
   Desenho Lucide (ISC), grade 24. Traço, ponta e junção vêm do DS ativo
   (--cc-icone-*); cor herda do texto. */

const P = (d) => ['path', { d }];
const C = (cx, cy, r, extra) => ['circle', { cx, cy, r, ...extra }];
const ICONES = {
  'check': [P('M20 6 9 17l-5-5')],
  'check-circle': [C(12, 12, 10), P('m9 12 2 2 4-4')],
  'x': [P('M18 6 6 18'), P('m6 6 12 12')],
  'x-circle': [C(12, 12, 10), P('m15 9-6 6'), P('m9 9 6 6')],
  'clock': [C(12, 12, 10), P('M12 6v6l4 2')],
  'hourglass': [P('M5 22h14'), P('M5 2h14'), P('M17 22v-4.172a2 2 0 0 0-.586-1.414L12 12l-4.414 4.414A2 2 0 0 0 7 17.828V22'), P('M7 2v4.172a2 2 0 0 0 .586 1.414L12 12l4.414-4.414A2 2 0 0 0 17 6.172V2')],
  'alert': [P('m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3'), P('M12 9v4'), P('M12 17h.01')],
  'dashed': [C(12, 12, 10, { 'stroke-dasharray': '3 3.2' })],
  'loader': [P('M21 12a9 9 0 1 1-6.219-8.56')],
  'minus-circle': [C(12, 12, 10), P('M8 12h8')],
  'minus': [P('M5 12h14')],
  'user': [P('M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2'), C(12, 7, 4)],
  'shield': [P('M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z')],
  'copy': [['rect', { x: 8, y: 8, width: 14, height: 14, rx: 2 }], P('M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2')],
  'external': [P('M15 3h6v6'), P('M10 14 21 3'), P('M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6')],
  'file': [P('M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z'), P('M14 2v4a2 2 0 0 0 2 2h4'), P('M10 9H8'), P('M16 13H8'), P('M16 17H8')],
  'chevron-right': [P('m9 18 6-6-6-6')],
  'arrow-up': [P('m5 12 7-7 7 7'), P('M12 19V5')],
  'arrow-down': [P('M12 5v14'), P('m19 12-7 7-7-7')],
  'arrow-left': [P('m12 19-7-7 7-7'), P('M19 12H5')],
  'undo': [P('M9 14 4 9l5-5'), P('M20 20v-7a4 4 0 0 0-4-4H4')],
  'info': [C(12, 12, 10), P('M12 16v-4'), P('M12 8h.01')],
};

function ico(nome, classe) {
  const svg = document.createElementNS(NS_SVG, 'svg');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('fill', 'none');
  svg.setAttribute('stroke', 'currentColor');
  svg.setAttribute('aria-hidden', 'true');
  svg.setAttribute('focusable', 'false');
  svg.setAttribute('class', classe ? `ico ${classe}` : 'ico');
  for (const [tag, attrs] of ICONES[nome] ?? ICONES.info) {
    const f = document.createElementNS(NS_SVG, tag);
    for (const [k, v] of Object.entries(attrs)) f.setAttribute(k, String(v));
    svg.append(f);
  }
  return svg;
}

/* ───────────────────────── formatos (pt-BR) ───────────────────────── */

const FMT_NUM = new Intl.NumberFormat('pt-BR');
const pad = (n) => String(n).padStart(2, '0');

function paraData(v) {
  if (v == null || v === '') return null;
  const d = v instanceof Date ? v : new Date(v);
  return Number.isNaN(d.getTime()) ? null : d;
}

/* DD-MM-AAAA HH:MM */
function fmtData(v) {
  const d = paraData(v);
  return d ? `${pad(d.getDate())}-${pad(d.getMonth() + 1)}-${d.getFullYear()} ${pad(d.getHours())}:${pad(d.getMinutes())}` : null;
}

/* "2026-12-12" → "12-12-2026" */
function fmtDia(v) {
  const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(v ?? ''));
  return m ? `${m[3]}-${m[2]}-${m[1]}` : (v == null || v === '' ? null : String(v));
}

/* "1 h 23 min", "12 min 5 s", "45 s", "2 d 3 h" */
function fmtDur(seg) {
  if (seg == null || !Number.isFinite(seg)) return null;
  const t = Math.max(0, Math.round(seg));
  const d = Math.floor(t / 86400);
  const hh = Math.floor((t % 86400) / 3600);
  const m = Math.floor((t % 3600) / 60);
  const s = t % 60;
  if (d) return `${d} d ${hh} h`;
  if (hh) return `${hh} h ${m} min`;
  if (m) return s ? `${m} min ${s} s` : `${m} min`;
  return `${s} s`;
}

function fmtPct(n) {
  return `${FMT_NUM.format(Math.round(n * 10) / 10)} %`;
}

const agora = () => Date.now() + E.desvio;

/* "há 3 s", "há 5 min", "há 2 h", "há 3 d" */
function haQuanto(v) {
  const d = paraData(v);
  if (!d) return null;
  const s = Math.max(0, (agora() - d.getTime()) / 1000);
  if (s < 60) return `há ${Math.floor(s)} s`;
  if (s < 3600) return `há ${Math.floor(s / 60)} min`;
  if (s < 86400) return `há ${Math.floor(s / 3600)} h`;
  return `há ${Math.floor(s / 86400)} d`;
}

function textoReset(iso) {
  const d = paraData(iso);
  if (!d) return 'reinício não registrado';
  const falta = (d.getTime() - agora()) / 1000;
  if (falta <= 0) return 'janela já reiniciada: a leitura é anterior ao reinício';
  return `reinicia em ${fmtDur(falta)} (${fmtData(d)})`;
}

/* ───────────────────────── valores ausentes ───────────────────────── */

const naoReg = () => h('span', { class: 'nao-reg' }, 'não registrado');

function quando(v) {
  const s = fmtData(v);
  return s ? h('span', { class: 'num', title: String(v) }, s) : naoReg();
}

/* "há N" que anda sozinho a cada segundo */
function relVivo(iso, extra) {
  const d = paraData(iso);
  if (!d) return naoReg();
  return h('span', { class: 'num', 'data-vivo': 'rel', 'data-iso': d.toISOString(), ...extra }, haQuanto(d));
}

/* duração: de inicio até fim, ou até agora enquanto vivo */
function duracaoViva(inicio, fim, vivo) {
  const a = paraData(inicio);
  if (!a) return naoReg();
  if (vivo) {
    return h('span', { class: 'num', 'data-vivo': 'dur', 'data-t0': String(a.getTime()) }, fmtDur((agora() - a.getTime()) / 1000));
  }
  const b = paraData(fim);
  if (!b) return naoReg();
  return h('span', { class: 'num' }, fmtDur((b.getTime() - a.getTime()) / 1000));
}

const razao = (a, b) => (a == null || b == null ? naoReg() : h('span', { class: 'num' }, `${a} de ${b}`));

/* ───────────────────────── caminhos e cópia ───────────────────────── */

/* caminhos sob as raízes que o servidor libera em /api/arquivo */
const LEGIVEL = /\/(despacho|orison-wf|orison-arc|orison-saude|founder)\//;

const arquivoLink = (c) => `/api/arquivo?caminho=${encodeURIComponent(c)}`;

function encurtar(c, max = 56) {
  const s = String(c).replace(/^\/home\/[^/]+\//, '~/');
  if (s.length <= max) return s;
  const partes = s.split('/');
  const prefixo = s.startsWith('~/') ? '~/…/' : '…/';
  let n = 3;
  let cauda = partes.slice(-n).join('/');
  while (n > 1 && prefixo.length + cauda.length > max) {
    n -= 1;
    cauda = partes.slice(-n).join('/');
  }
  return prefixo + cauda;
}

function copiarLegado(texto) {
  const ta = h('textarea', { class: 'sr-only', readonly: true, 'aria-hidden': 'true' });
  ta.value = texto;
  document.body.append(ta);
  ta.select();
  let ok = false;
  try { ok = document.execCommand('copy'); } catch { ok = false; }
  ta.remove();
  if (!ok) throw new Error('copiar');
}

function copiarTexto(texto) {
  if (navigator.clipboard?.writeText) {
    return navigator.clipboard.writeText(texto).catch(() => copiarLegado(texto));
  }
  try { copiarLegado(texto); return Promise.resolve(); } catch (e) { return Promise.reject(e); }
}

function btnCopiar(valor, rotulo = 'Copiar') {
  const b = h('button', { type: 'button', class: 'btn-icone', 'aria-label': rotulo, title: rotulo }, ico('copy'));
  b.addEventListener('click', async () => {
    try {
      await copiarTexto(valor);
      b.classList.add('copiado');
      b.replaceChildren(ico('check'));
      b.title = 'Copiado';
      b.setAttribute('aria-label', 'Copiado');
    } catch {
      b.title = 'Não foi possível copiar';
    }
    setTimeout(() => {
      if (!b.isConnected) return;
      b.classList.remove('copiado');
      b.replaceChildren(ico('copy'));
      b.title = rotulo;
      b.setAttribute('aria-label', rotulo);
    }, 1600);
  });
  return b;
}

/* caminho em mono, com link para /api/arquivo (nova aba) e botão de copiar */
function caminho(c, opc = {}) {
  if (c == null || c === '') return naoReg();
  const { link = false, copiar = true } = opc;
  const texto = encurtar(c);
  const alvo = link
    ? h('a', { class: 'link-arquivo mono', href: arquivoLink(c), target: '_blank', rel: 'noopener noreferrer', title: String(c) },
      h('span', null, texto), ico('external'), h('span', { class: 'sr-only' }, ' (abre em nova aba)'))
    : h('span', { class: 'mono', title: String(c) }, texto);
  return h('span', { class: 'caminho' }, alvo, copiar ? btnCopiar(String(c), 'Copiar caminho') : null);
}

function idCopiavel(valor, corte) {
  if (valor == null || valor === '') return naoReg();
  const s = String(valor);
  const texto = corte && s.length > corte ? `${s.slice(0, corte)}…` : s;
  return h('span', { class: 'caminho' }, h('span', { class: 'mono', title: s }, texto), btnCopiar(s, 'Copiar'));
}

/* texto livre: caminhos absolutos viram mono; os liberados viram link */
function textoComLinks(s) {
  if (s == null || s === '') return naoReg();
  const texto = String(s);
  const re = /(?<![\w.~@+\-/])\/[\w.~@+-]+(?:\/[\w.~@+-]+)+/g;
  const nos = [];
  let ult = 0;
  let m;
  while ((m = re.exec(texto))) {
    const limpo = m[0].replace(/\.+$/, '');
    nos.push(texto.slice(ult, m.index));
    nos.push(LEGIVEL.test(limpo) ? caminho(limpo, { link: true }) : h('span', { class: 'mono quebra' }, limpo));
    ult = m.index + limpo.length;
    re.lastIndex = ult;
  }
  nos.push(texto.slice(ult));
  return nos;
}

/* ───────────────────────── vocabulário dos estados ─────────────────────────
   Estado em andamento é neutro; só o resultado ganha cor. Todo estado leva
   ícone e rótulo. */

const WF_ESTADO = {
  'rodando': { rotulo: 'Rodando', tom: 'neutro', icone: 'loader' },
  'aguardando-revisao': { rotulo: 'Aguardando revisão', tom: 'neutro', icone: 'hourglass' },
  'aguardando-founder': { rotulo: 'Aguardando founder', tom: 'neutro', icone: 'user' },
  'falhou': { rotulo: 'Falhou', tom: 'perigo', icone: 'x-circle' },
  'concluido': { rotulo: 'Concluído', tom: 'ok', icone: 'check-circle' },
  'limite': { rotulo: 'Limite atingido', tom: 'alerta', icone: 'alert' },
};

const PASSO_ESTADO = {
  'pendente': { rotulo: 'Pendente', tom: 'neutro', icone: 'dashed' },
  'executando': { rotulo: 'Executando', tom: 'neutro', icone: 'loader' },
  'aguardando-revisao': { rotulo: 'Aguardando revisão', tom: 'neutro', icone: 'hourglass' },
  'aguardando-founder': { rotulo: 'Aguardando founder', tom: 'neutro', icone: 'user' },
  'cumprido': { rotulo: 'Cumprido', tom: 'ok', icone: 'check-circle' },
  'falhou': { rotulo: 'Falhou', tom: 'perigo', icone: 'x-circle' },
  'pulado': { rotulo: 'Pulado', tom: 'neutro', icone: 'minus-circle' },
  'dispensado': { rotulo: 'Dispensado', tom: 'neutro', icone: 'minus-circle' },
};

/* handoff concluído é processo terminado, não entrega aceita: fica neutro;
   a aceitação aparece na coluna de revisão */
const HANDOFF_ESTADO = {
  'rodando': { rotulo: 'Rodando', tom: 'neutro', icone: 'loader' },
  'concluido': { rotulo: 'Concluído', tom: 'neutro', icone: 'check' },
  'falhou': { rotulo: 'Falhou', tom: 'perigo', icone: 'x-circle' },
  'limite': { rotulo: 'Limite de tempo', tom: 'alerta', icone: 'alert' },
  'interrompido': { rotulo: 'Interrompido', tom: 'alerta', icone: 'alert' },
};

const REVISAO = {
  'pending': { rotulo: 'Revisão pendente', tom: 'neutro', icone: 'clock' },
  'accepted': { rotulo: 'Aceito', tom: 'ok', icone: 'check-circle' },
  'returned': { rotulo: 'Devolvido', tom: 'alerta', icone: 'undo' },
};

const GATE_STATUS = {
  'pending': { rotulo: 'Gate pendente', tom: 'neutro', icone: 'clock' },
  'passed': { rotulo: 'Gate passou', tom: 'ok', icone: 'check-circle' },
  'failed': { rotulo: 'Gate reprovou', tom: 'perigo', icone: 'x-circle' },
  'blocked': { rotulo: 'Gate bloqueado', tom: 'alerta', icone: 'alert' },
};

const PIECE_STATUS = {
  'proposto': { rotulo: 'Proposto', tom: 'neutro', icone: 'dashed' },
  'aplicado': { rotulo: 'Aplicado', tom: 'ok', icone: 'check-circle' },
  'rejeitado': { rotulo: 'Rejeitado', tom: 'neutro', icone: 'x-circle' },
  'founder': { rotulo: 'Aguarda founder', tom: 'neutro', icone: 'user' },
};

const FONTE_ESTADO = {
  'ok': { rotulo: 'Ok', tom: 'ok', icone: 'check-circle' },
  'ausente': { rotulo: 'Fonte ausente', tom: 'alerta', icone: 'alert' },
  'erro': { rotulo: 'Erro', tom: 'perigo', icone: 'x-circle' },
};

const SEVERIDADE = {
  P0: { tom: 'perigo', icone: 'x-circle' },
  P1: { tom: 'alerta', icone: 'alert' },
  P2: { tom: 'neutro', icone: 'info' },
};

const ATENCAO_TIPO = {
  'cartao': { rotulo: 'Cartão sem resposta', tom: 'neutro', icone: 'file' },
  'wf-founder': { rotulo: 'Rodada aguarda decisão', tom: 'neutro', icone: 'user' },
  'piece-founder': { rotulo: 'Piece aguarda decisão', tom: 'neutro', icone: 'user' },
  'wf-revisao': { rotulo: 'Revisão de passo', tom: 'neutro', icone: 'hourglass' },
  'coleta': { rotulo: 'Aguardando coleta', tom: 'neutro', icone: 'clock' },
  'revisao': { rotulo: 'Revisão pendente', tom: 'neutro', icone: 'clock' },
  'registrar': { rotulo: 'Registrar decisão', tom: 'neutro', icone: 'check' },
  'retro': { rotulo: 'Retro pendente', tom: 'neutro', icone: 'clock' },
  'falha': { rotulo: 'Falha', tom: 'perigo', icone: 'x-circle' },
  'fonte': { rotulo: 'Fonte com erro', tom: 'alerta', icone: 'alert' },
};

const GRUPOS = [
  { id: 'founder', rotulo: 'Founder', desc: 'decisões que só você toma', icone: 'user' },
  { id: 'chief', rotulo: 'Chief', desc: 'coletar, revisar e registrar', icone: 'shield' },
  { id: 'sistema', rotulo: 'Sistema', desc: 'falhas e fontes com erro', icone: 'alert' },
];

const EXECUTOR = { human: 'Humano', mecanismo: 'Mecanismo', worker: 'Worker', chief: 'Chief' };
const MOTOR = { claude: 'Claude', codex: 'Codex', agy: 'Agy' };
const rotuloMotor = (m) => MOTOR[m] ?? m ?? 'motor não registrado';

const ATIVOS = ['rodando', 'aguardando-revisao', 'aguardando-founder'];

const FONTE_ALIMENTA = {
  occ: 'Handoffs, arcs, pieces, cotas e fila do Chief',
  wf: 'Workflows e rodada ativa',
  saude: 'Saúde',
  cartoes: 'Cartões e fila do founder',
  tema: 'Tema padrão da página',
  catalogo: 'Design systems e versões',
};

function desconhecido(valor) {
  return { rotulo: valor == null ? 'não registrado' : String(valor), tom: 'neutro', icone: 'info' };
}

function tag(d, extra) {
  const tom = d.tom && d.tom !== 'neutro' ? ` tag-${d.tom}` : '';
  return h('span', { class: `tag${tom}${extra ? ` ${extra}` : ''}` }, d.icone ? ico(d.icone) : null, h('span', null, d.rotulo));
}

const tagEstado = (mapa, valor) => (valor == null ? naoReg() : tag(mapa[valor] ?? desconhecido(valor)));
const tagRevisao = (v) => (v == null ? naoReg() : tag(REVISAO[v] ?? desconhecido(v)));
const tagGate = (v) => {
  const s = v && typeof v === 'object' ? v.status : v; // arcs trazem o status; handoffs, o objeto
  return s == null || s === 'unrecorded' ? naoReg() : tag(GATE_STATUS[s] ?? desconhecido(s));
};
const tagSev = (sev, n) => {
  const d = SEVERIDADE[sev] ?? { tom: 'neutro', icone: 'info' };
  return n === 0 ? tag({ rotulo: sev, tom: 'ok', icone: 'check-circle' }) : tag({ rotulo: sev, ...d });
};

/* ───────────────────────── blocos de apoio ───────────────────────── */

function vazio(titulo, texto, icone = 'info') {
  return h('div', { class: 'vazio' },
    ico(icone),
    h('div', null, h('span', { class: 'vazio-titulo' }, titulo), texto ? h('span', null, texto) : null));
}

const fonte = (id) => lista(E.dados?.fontes).find((f) => f.id === id) ?? null;

/* vazio que sabe se a causa é fonte ausente ou com erro */
function vazioFonte(fonteId, titulo, texto) {
  const f = fonte(fonteId);
  if (f && f.estado === 'ausente') {
    return vazio('fonte ausente', [`A fonte «${fonteId}» não foi encontrada`, f.caminho ? [': ', h('span', { class: 'mono quebra' }, f.caminho)] : null, '.'], 'alert');
  }
  if (f && f.estado === 'erro') {
    return vazio('fonte com erro', [`A fonte «${fonteId}» falhou`, f.detalhe ? `: ${f.detalhe}` : '', '.'], 'x-circle');
  }
  return vazio(titulo, texto);
}

function semDados() {
  return h('section', { class: 'bloco' },
    E.erro
      ? vazio('Sem dados ainda', `Não foi possível ler ${EXEMPLO ? 'exemplo.json' : '/api/estado'} (${E.erro.msg}). A página tenta de novo no próximo intervalo.`, 'alert')
      : vazio('Aguardando dados', 'A página ainda não recebeu o estado do coletor.', 'clock'));
}

function dlDef(...pares) {
  const dl = h('dl', { class: 'def' });
  for (const par of pares) {
    if (!par) continue;
    const [k, v] = par;
    if (v === undefined) continue;
    dl.append(h('dt', null, k), h('dd', null, v === null || v === '' ? naoReg() : v));
  }
  return dl;
}

function barra(pct, rotulo, texto) {
  const p = Math.max(0, Math.min(100, pct));
  return h('div', {
    class: 'barra', role: 'meter', 'aria-label': rotulo, 'aria-valuemin': '0', 'aria-valuemax': '100',
    'aria-valuenow': String(Math.round(p)), 'aria-valuetext': texto, vars: { '--p': `${p}%` },
  }, h('span', { class: 'barra-fill' }));
}

const avisoLimite = () => h('span', { class: 'medidor-aviso' }, ico('alert'), 'Acima de 80 % do limite');

const chaveWf = (w) => `${w.id}#${w.execucao ?? ''}`;

function kpi(nome, valor, extra) {
  return h('div', { class: 'kpi-item' },
    h('span', { class: 'rotulo kpi-nome' }, nome),
    h('span', { class: 'kpi-valor' }, valor == null ? naoReg() : valor),
    extra ?? null);
}

function chipsFiltro(rotuloGrupo, opcoes, ativo, escolher, ctx) {
  return h('div', { class: 'chips', role: 'group', 'aria-label': rotuloGrupo },
    opcoes.map((o) => {
      const b = h('button', { type: 'button', class: 'chip', 'aria-pressed': String(o.id === ativo), 'data-foco': `chip:${ctx}:${o.id}` },
        o.rotulo, h('span', { class: 'contagem' }, String(o.n)));
      b.addEventListener('click', () => escolher(o.id));
      return b;
    }));
}

function linkVista(id, texto) { return h('a', { href: `#${id}` }, texto); }

function linkIdHandoff(id, ctx) {
  if (id == null || id === '') return naoReg();
  if (!IX.handoffs.has(id)) return idCopiavel(id);
  const b = h('button', { type: 'button', class: 'link-id', 'data-foco': `handoff:${ctx}:${id}` }, id);
  b.addEventListener('click', () => abrirPainel({ tipo: 'handoff', id }, b));
  return b;
}

function linkIdPiece(id, ctx) {
  if (!IX.pieces.has(id)) return idCopiavel(id);
  const b = h('button', { type: 'button', class: 'link-id', 'data-foco': `piece:${ctx}:${id}` }, id);
  b.addEventListener('click', () => abrirPainel({ tipo: 'piece', id }, b));
  return b;
}

const modeloEsforco = (x) => `${x.modelo ?? 'modelo não registrado'} · ${x.esforco ?? 'esforço não registrado'}`;

/* ───────────────────────── regras de seleção ───────────────────────── */

function ordenarRodadas(d) {
  return [...lista(d.workflows)].sort((a, b) => {
    const pa = ATIVOS.indexOf(a.estado);
    const pb = ATIVOS.indexOf(b.estado);
    const ra = pa === -1 ? 99 : pa;
    const rb = pb === -1 ? 99 : pb;
    if (ra !== rb) return ra - rb;
    return (Date.parse(b.atualizado ?? b.inicio) || 0) - (Date.parse(a.atualizado ?? a.inicio) || 0);
  });
}

function passoAtual(w) {
  const ps = lista(w.passos);
  return ps.find((p) => p.id === w.atual)
    ?? ps.find((p) => ATIVOS.includes(p.estado) || p.estado === 'executando')
    ?? ps.find((p) => p.estado === 'pendente')
    ?? [...ps].reverse().find((p) => p.estado === 'cumprido')
    ?? ps[ps.length - 1]
    ?? null;
}

const achaWf = (chave) => lista(E.dados?.workflows).find((w) => chaveWf(w) === chave) ?? null;

function achaWfPorRef(id) {
  return lista(E.dados?.workflows).find((w) => w.id === id || w.execucao === id || chaveWf(w) === id) ?? null;
}

function achaCartao(id) {
  if (!id) return null;
  const base = String(id).split('/').pop();
  return lista(E.dados?.cartoes).find((c) => c.arquivo === id || String(c.arquivo ?? '').split('/').pop() === base) ?? null;
}

function estaAberto(chave, padrao) { return UI.abertos.has(chave) ? UI.abertos.get(chave) : padrao; }

/* tempo da rodada vivo: base = segundos na hora da coleta */
function t0Wf(w) {
  const gerado = Date.parse(E.dados?.gerado_em);
  return (Number.isFinite(gerado) ? gerado : agora()) - w.segundos * 1000;
}

function tempoWf(w) {
  if (w.segundos == null) return naoReg();
  if (w.estado === 'rodando') {
    const t0 = t0Wf(w);
    return h('span', { class: 'num', 'data-vivo': 'dur', 'data-t0': String(t0) }, fmtDur((agora() - t0) / 1000));
  }
  return h('span', { class: 'num' }, fmtDur(w.segundos));
}

function duracaoHandoff(x) {
  const vivo = x.estado === 'rodando';
  if (!x.inicio) return naoReg();
  if (!vivo && !x.fim) return naoReg();
  const base = duracaoViva(x.inicio, x.fim, vivo);
  if (vivo && x.limite_s) return h('span', null, base, h('span', { class: 'apagado' }, ' de ', fmtDur(x.limite_s)));
  return base;
}

/* ───────────────────────── medidores ───────────────────────── */

function medidorTempo(w) {
  const rotulo = 'Tempo da rodada';
  if (w.segundos == null) {
    return h('div', { class: 'medidor' }, h('div', { class: 'medidor-topo' }, h('span', { class: 'medidor-rotulo' }, rotulo), naoReg()));
  }
  const vivo = w.estado === 'rodando';
  const max = w.max_minutos != null ? w.max_minutos * 60 : null;
  const t0 = t0Wf(w);
  const seg = vivo ? (agora() - t0) / 1000 : w.segundos;
  const texto = max ? `${fmtDur(seg)} de ${fmtDur(max)}` : `${fmtDur(seg)} (limite não registrado)`;
  const pct = max ? (seg / max) * 100 : null;
  const el = h('div', { class: 'medidor' },
    h('div', { class: 'medidor-topo' }, h('span', { class: 'medidor-rotulo' }, rotulo), h('span', { class: 'medidor-valor num' }, texto)),
    pct != null ? barra(pct, rotulo, texto) : null,
    pct != null && pct >= 80 ? avisoLimite() : null);
  if (vivo && max) {
    el.dataset.vivo = 'medidor-tempo';
    el.dataset.t0 = String(t0);
    el.dataset.max = String(max);
  }
  return el;
}

function medidorHandoffs(w) {
  const rotulo = 'Handoffs usados';
  if (w.handoffs == null || w.max_handoffs == null) {
    return h('div', { class: 'medidor' }, h('div', { class: 'medidor-topo' }, h('span', { class: 'medidor-rotulo' }, rotulo), naoReg()));
  }
  const texto = `${w.handoffs} de ${w.max_handoffs}`;
  const pct = w.max_handoffs ? (w.handoffs / w.max_handoffs) * 100 : 0;
  return h('div', { class: 'medidor' },
    h('div', { class: 'medidor-topo' }, h('span', { class: 'medidor-rotulo' }, rotulo), h('span', { class: 'medidor-valor num' }, texto)),
    barra(pct, rotulo, texto),
    pct >= 80 ? avisoLimite() : null);
}

/* ───────────────────────── trilho dos passos ───────────────────────── */

function etapas(w, ctx) {
  const chave = chaveWf(w);
  const ol = h('ol', { class: 'etapas', 'aria-label': `Passos da rodada ${w.id}`, 'data-rolagem': `${ctx}:${chave}` });
  for (const p of lista(w.passos)) {
    const d = PASSO_ESTADO[p.estado] ?? desconhecido(p.estado);
    const exec = p.executor ? `${EXECUTOR[p.executor] ?? p.executor}${p.perfil ? ` · ${p.perfil}` : ''}` : 'executor não registrado';
    const btn = h('button', {
      type: 'button', class: 'etapa-btn', 'aria-current': p.id === w.atual ? 'step' : null,
      'data-foco': `etapa:${ctx}:${chave}:${p.id}`,
    },
    h('span', { class: 'etapa-marca' }, ico(d.icone)),
    h('span', { class: 'etapa-id' }, p.id),
    h('span', { class: 'etapa-exec' }, exec),
    h('span', { class: 'etapa-estado' }, d.rotulo),
    p.tentativas > 1 ? h('span', { class: 'etapa-extra num' }, `${p.tentativas} tentativas`) : null);
    btn.addEventListener('click', () => abrirPainel({ tipo: 'passo', wf: chave, passo: p.id }, btn));
    ol.append(h('li', { class: 'etapa', 'data-estado': p.estado }, btn));
  }
  return ol;
}

/* ───────────────────────── vista: Agora ───────────────────────── */

function renderAgora() {
  const d = E.dados;
  return [blocoAtencao(d), blocoRodada(d), h('div', { class: 'grade-2' }, blocoCotas(d), blocoSaudeResumo(d))];
}

const ROTULO_REF = {
  handoff: 'Ver handoff', piece: 'Ver piece', cartao: 'Ver cartão', wf: 'Ver rodada', arc: 'Ver arc', fonte: 'Ver fonte',
};

function acaoDaRef(ref, chave) {
  if (!ref || !ROTULO_REF[ref.tipo]) return null;
  const b = h('button', { type: 'button', class: 'btn btn-pequeno', 'data-foco': `ref:${chave}` }, ROTULO_REF[ref.tipo], ico('chevron-right'));
  b.addEventListener('click', () => abrirRef(ref, b));
  return b;
}

function abrirRef(ref, abridor) {
  switch (ref.tipo) {
    case 'handoff': abrirPainel({ tipo: 'handoff', id: ref.id }, abridor); break;
    case 'piece': abrirPainel({ tipo: 'piece', id: ref.id }, abridor); break;
    case 'cartao': abrirPainel({ tipo: 'cartao', id: ref.id }, abridor); break;
    case 'wf': UI.destaqueWf = ref.id; UI.rolarPara = true; irParaVista('workflows'); break;
    case 'arc': UI.abertos.set(`arc:${ref.id}`, true); UI.rolarPara = true; irParaVista('arcs'); break;
    case 'fonte': irParaVista('fontes'); break;
    default: break;
  }
}

function blocoAtencao(d) {
  const itens = lista(d.atencao);
  const bloco = h('section', { class: 'bloco', 'aria-labelledby': 't-atencao' },
    h('header', { class: 'bloco-topo' },
      h('h3', { id: 't-atencao' }, 'Quem precisa agir agora'),
      h('p', { class: 'bloco-meta num' }, itens.length ? `${itens.length} ${itens.length === 1 ? 'item' : 'itens'}` : 'nenhum item')));
  if (!itens.length) {
    bloco.append(vazio('Nada pede ação agora.', 'Founder, Chief e sistema estão sem pendência na última leitura.', 'check-circle'));
    return bloco;
  }
  const conhecidos = new Set(GRUPOS.map((g) => g.id));
  const grupos = itens.some((i) => !conhecidos.has(i.quem))
    ? [...GRUPOS, { id: 'outros', rotulo: 'Outros', desc: '', icone: 'info' }]
    : GRUPOS;
  for (const g of grupos) {
    const doGrupo = itens.filter((i) => (g.id === 'outros' ? !conhecidos.has(i.quem) : i.quem === g.id));
    bloco.append(h('div', { class: 'grupo' },
      h('h4', { class: 'grupo-titulo' }, ico(g.icone), g.rotulo, h('span', { class: 'contagem' }, String(doGrupo.length)),
        g.desc ? h('span', { class: 'grupo-desc' }, g.desc) : null),
      doGrupo.length
        ? h('ul', { class: 'fila' }, doGrupo.map((i, n) => itemAtencao(i, `${g.id}:${n}`)))
        : h('p', { class: 'vazio-linha' }, 'Nada pendente.')));
  }
  return bloco;
}

function itemAtencao(i, chave) {
  const t = ATENCAO_TIPO[i.tipo] ?? { rotulo: i.tipo ?? 'item', tom: 'neutro', icone: 'info' };
  const meta = h('p', { class: 'fila-meta' },
    i.desde ? h('span', null, 'desde ', quando(i.desde), ' · ', relVivo(i.desde)) : h('span', null, 'desde: ', naoReg()),
    i.evidencia ? h('span', null, 'evidência: ', caminho(i.evidencia, { link: true })) : null);
  return h('li', { class: 'fila-item' },
    h('div', null, tag(t)),
    h('div', null, h('p', { class: 'fila-titulo' }, i.titulo ?? naoReg()), meta),
    h('div', { class: 'fila-acoes' }, acaoDaRef(i.ref, chave)));
}

function blocoRodada(d) {
  const ordem = ordenarRodadas(d);
  const w = ordem[0] ?? null;
  const ativa = !!w && ATIVOS.includes(w.estado);
  const outras = ordem.filter((x) => x !== w && ATIVOS.includes(x.estado)).length;
  const bloco = h('section', { class: 'bloco', 'aria-labelledby': 't-rodada' },
    h('header', { class: 'bloco-topo' },
      h('h3', { id: 't-rodada' }, ativa ? 'Rodada ativa' : 'Última rodada'),
      w ? h('p', { class: 'bloco-meta' }, outras ? `+${outras} ${outras === 1 ? 'outra ativa' : 'outras ativas'} · ` : '', linkVista('workflows', `Todas as rodadas (${ordem.length})`)) : null));
  if (!w) {
    bloco.append(vazioFonte('wf', 'Nenhuma rodada registrada', 'Não há execução de wf para este projeto na última leitura.'));
    return bloco;
  }
  // anexar() pula null; o append nativo escreveria "null" quando não há motivo.
  anexar(bloco, [
    h('div', { class: 'tags' },
      h('span', { class: 'mono id-forte quebra' }, w.id),
      tagEstado(WF_ESTADO, w.estado),
      h('span', { class: 'meta' }, 'execução ', idCopiavel(w.execucao))),
    h('p', { class: 'meta sub-linha' }, 'Início ', quando(w.inicio), ' · ', w.fim ? ['fim ', quando(w.fim)] : ['atualizado ', relVivo(w.atualizado)], ' · ', caminho(w.arquivo)),
    w.motivo ? alertaMotivo(w) : null,
    etapas(w, 'agora')]);
  const p = passoAtual(w);
  bloco.append(h('div', { class: 'grade-2' }, blocoPasso(w, p), blocoEvidencia(p)));
  return bloco;
}

function alertaMotivo(w) {
  const perigo = w.estado === 'falhou';
  return h('div', { class: `alerta${perigo ? ' alerta-perigo' : ''}` }, ico('alert'),
    h('div', null, h('span', { class: 'alerta-titulo' }, perigo ? 'Motivo da falha' : 'Motivo'), h('span', { class: 'quebra' }, textoComLinks(w.motivo))));
}

function executorTexto(p) {
  if (!p.executor) return naoReg();
  return `${EXECUTOR[p.executor] ?? p.executor}${p.perfil ? ` · perfil ${p.perfil}` : ''}`;
}

function tentativaTexto(p) {
  if (!p.tentativas) return 'ainda não iniciado';
  const v = p.voltas ?? 0;
  return `Tentativa ${p.tentativas} · ${v} ${v === 1 ? 'volta' : 'voltas'}`;
}

function blocoPasso(w, p) {
  const s = h('section', { class: 'sub-bloco', 'aria-labelledby': 't-passo' }, h('h4', { class: 'sub-titulo', id: 't-passo' }, 'Passo atual'));
  if (!p) {
    s.append(vazio('Rodada sem passos', 'O estado do wf não traz passos declarados.'));
    return s;
  }
  const vivo = p.estado === 'executando';
  s.append(
    h('div', { class: 'tags' },
      h('span', { class: 'mono id-forte quebra' }, p.id),
      tagEstado(PASSO_ESTADO, p.estado),
      p.fase ? h('span', { class: 'tag tag-valor' }, `fase: ${p.fase}`) : null),
    dlDef(
      ['Executor', executorTexto(p)],
      ['Tentativa', tentativaTexto(p)],
      ['Tempo no passo', p.inicio ? duracaoViva(p.inicio, p.fim, vivo || (!p.fim && ATIVOS.includes(p.estado))) : null],
    ),
    h('div', { class: 'medidores' }, medidorTempo(w), medidorHandoffs(w)));
  const abrir = h('button', { type: 'button', class: 'btn btn-pequeno', 'data-foco': `passo-abrir:${chaveWf(w)}:${p.id}` }, 'Detalhe e tentativas', ico('chevron-right'));
  abrir.addEventListener('click', () => abrirPainel({ tipo: 'passo', wf: chaveWf(w), passo: p.id }, abrir));
  s.append(h('div', null, abrir));
  return s;
}

function gateResumo(g) {
  if (!g) return null;
  return h('div', { class: 'lista-mono' },
    h('div', { class: 'tags' }, tagGate(g.status), g.nome ? h('span', { class: 'mono quebra' }, g.nome) : null),
    g.esperado ? h('p', { class: 'meta' }, 'esperado: ', h('span', { class: 'mono quebra' }, g.esperado)) : null,
    g.evidencia ? h('p', { class: 'meta' }, 'evidência: ', caminho(g.evidencia, { link: true })) : null);
}

function blocoEvidencia(p) {
  const s = h('section', { class: 'sub-bloco', 'aria-labelledby': 't-evid' }, h('h4', { class: 'sub-titulo', id: 't-evid' }, 'Evidência do passo atual'));
  if (!p) {
    s.append(vazio('Sem passo para mostrar', 'Não há passo atual para sustentar com evidência.'));
    return s;
  }
  const ho = p.handoff ? IX.handoffs.get(p.handoff) : null;
  const linhas = [['Gate declarado', p.gate ?? null]];
  if (ho) {
    linhas.push(
      ['Handoff', linkIdHandoff(ho.id, 'evid')],
      ['Gate do handoff', gateResumo(ho.gate)],
      ['Revisão', tagRevisao(ho.revisao)],
      ['Relatório', ho.relatorio ? caminho(ho.relatorio, { link: true }) : null],
    );
  } else if (p.handoff) {
    linhas.push(['Handoff', h('span', null, idCopiavel(p.handoff), h('span', { class: 'meta' }, ' · fora dos despachos coletados'))]);
  } else {
    linhas.push(['Handoff', h('span', { class: 'apagado' }, `este passo não usa handoff (${EXECUTOR[p.executor] ?? 'executor não registrado'})`)]);
  }
  if (p.cartao) linhas.push(['Cartão', caminho(p.cartao, { link: true })], ['Resposta', p.resposta ?? null]);
  s.append(dlDef(...linhas));
  return s;
}

function blocoCotas(d) {
  const cotas = lista(d.cotas);
  const bloco = h('section', { class: 'bloco', 'aria-labelledby': 't-cotas' },
    h('header', { class: 'bloco-topo' }, h('h3', { id: 't-cotas' }, 'Cotas dos motores'), h('p', { class: 'bloco-meta' }, 'janelas de 5 h e de 7 d')));
  if (!cotas.length) {
    bloco.append(vazioFonte('occ', 'Sem cotas registradas', 'Nenhum motor reportou cota na última leitura.'));
    return bloco;
  }
  bloco.append(h('div', { class: 'cotas' }, cotas.map(cota)));
  return bloco;
}

function cota(c) {
  const velha = c.lido_em && (agora() - Date.parse(c.lido_em)) > 3600e3;
  return h('article', { class: 'cota', 'aria-label': `Cota ${rotuloMotor(c.motor)}` },
    h('div', { class: 'cota-topo' },
      h('span', { class: 'cota-nome' }, rotuloMotor(c.motor)),
      h('span', { class: velha ? 'meta aviso-texto' : 'meta' },
        c.lido_em ? [velha ? [ico('alert'), ' desatualizada · '] : null, 'lida ', relVivo(c.lido_em)] : ['leitura ', naoReg()])),
    janela('5 h', c.pct_5h, c.reset_5h),
    janela('7 d', c.pct_7d, c.reset_7d));
}

function janela(nome, pct, reset) {
  const el = h('div', { class: 'janela' }, h('span', { class: 'janela-nome num' }, nome));
  if (pct == null) {
    el.append(naoReg());
  } else {
    const texto = fmtPct(pct);
    el.append(barra(pct, `Uso da janela de ${nome}`, texto), h('span', { class: 'janela-pct num' }, texto));
    if (pct >= 80) el.append(h('span', { class: 'medidor-aviso janela-aviso' }, ico('alert'), 'Acima de 80 % da janela'));
  }
  el.append(h('span', { class: 'janela-reset num', 'data-vivo': 'reset', 'data-iso': reset ?? '' }, textoReset(reset)));
  return el;
}

/* saúde */

const temMedicao = (s) => !!s && s.estado === 'ok' && !!s.resumo;

function medicaoAnterior(s) {
  const atual = Date.parse(s.gerado_em);
  const antes = lista(s.historico)
    .filter((x) => x.gerado_em && Date.parse(x.gerado_em) < atual - 1000)
    .sort((a, b) => Date.parse(a.gerado_em) - Date.parse(b.gerado_em));
  return antes.length ? antes[antes.length - 1] : null;
}

function semMedicao(s) {
  const f = fonte('saude');
  if ((s && s.estado === 'erro') || (f && f.estado === 'erro')) {
    return vazio('Erro ao ler a saúde', ['O relatório existe, mas não pôde ser lido', f?.detalhe ? `: ${f.detalhe}` : '', '.'], 'x-circle');
  }
  return vazio('Ainda não houve medição de saúde',
    ['Rode ', h('code', null, '/wf:manter-saude'), ' para gerar o primeiro relatório.', f?.caminho ? [' Fonte: ', h('span', { class: 'mono quebra' }, f.caminho), '.'] : null],
    'info');
}

function deltaTexto(delta) {
  if (delta == null) return h('span', { class: 'kpi-delta' }, 'sem medição anterior');
  if (delta === 0) return h('span', { class: 'kpi-delta' }, ico('minus'), 'igual à anterior');
  const sobe = delta > 0;
  return h('span', { class: 'kpi-delta' }, ico(sobe ? 'arrow-up' : 'arrow-down'), `${sobe ? 'subiu' : 'caiu'} ${Math.abs(delta)} desde a anterior`);
}

function kpisSaude(s, prev) {
  const caixa = h('div', { class: 'kpis' });
  for (const sev of ['P0', 'P1', 'P2']) {
    const n = s.resumo?.[sev] ?? null;
    const delta = prev && n != null && prev[sev] != null ? n - prev[sev] : null;
    caixa.append(kpi(sev, n == null ? null : FMT_NUM.format(n), h('div', null, h('div', { class: 'tags' }, tagSev(sev, n)), deltaTexto(delta))));
  }
  return caixa;
}

function blocoSaudeResumo(d) {
  const s = d.saude;
  const bloco = h('section', { class: 'bloco', 'aria-labelledby': 't-saude-resumo' },
    h('header', { class: 'bloco-topo' }, h('h3', { id: 't-saude-resumo' }, 'Saúde'), h('p', { class: 'bloco-meta' }, linkVista('saude', 'Abrir saúde'))));
  if (!temMedicao(s)) {
    bloco.append(semMedicao(s));
    return bloco;
  }
  bloco.append(kpisSaude(s, medicaoAnterior(s)), h('p', { class: 'meta sub-linha' }, 'Medida ', quando(s.gerado_em), ' · ', relVivo(s.gerado_em)));
  return bloco;
}

/* ───────────────────────── vista: Workflows ───────────────────────── */

function renderWorkflows() {
  const d = E.dados;
  const ordem = ordenarRodadas(d);
  const nos = [];
  if (!ordem.length) {
    nos.push(h('section', { class: 'bloco' }, vazioFonte('wf', 'Nenhuma rodada registrada', 'Não há execução de wf para este projeto na última leitura.')));
  } else {
    ordem.forEach((w, i) => nos.push(blocoWf(w, i)));
  }
  nos.push(blocoCartoes(d));
  return nos;
}

function blocoWf(w, i) {
  const destacado = UI.destaqueWf != null && (w.id === UI.destaqueWf || w.execucao === UI.destaqueWf || chaveWf(w) === UI.destaqueWf);
  const p = passoAtual(w);
  const meta = h('p', { class: 'meta sub-linha' },
    'Início ', quando(w.inicio), ' · ', w.fim ? ['fim ', quando(w.fim)] : ['atualizado ', relVivo(w.atualizado)],
    ' · tempo ', tempoWf(w), ' de ', w.max_minutos != null ? fmtDur(w.max_minutos * 60) : naoReg(),
    ' · handoffs ', razao(w.handoffs, w.max_handoffs));
  return h('section', {
    class: `bloco${destacado ? ' destacado' : ''}`, 'aria-labelledby': `t-wf-${i}`, 'data-wf': chaveWf(w), 'data-destaque': destacado ? 'sim' : null,
  },
  h('header', { class: 'bloco-topo' },
    h('h3', { id: `t-wf-${i}`, class: 'mono id-forte quebra' }, w.id),
    h('div', { class: 'tags' }, tagEstado(WF_ESTADO, w.estado), h('span', { class: 'meta' }, 'execução ', idCopiavel(w.execucao)))),
  meta,
  h('p', { class: 'meta sub-linha' }, 'Arquivo ', caminho(w.arquivo), p ? [' · passo atual ', h('span', { class: 'mono' }, p.id)] : null),
  w.motivo ? alertaMotivo(w) : null,
  etapas(w, 'wf'));
}

function blocoCartoes(d) {
  const cartoes = lista(d.cartoes);
  const bloco = h('section', { class: 'bloco', 'aria-labelledby': 't-cartoes' },
    h('header', { class: 'bloco-topo' }, h('h3', { id: 't-cartoes' }, 'Cartões do founder'), h('p', { class: 'bloco-meta num' }, `${cartoes.length} ${cartoes.length === 1 ? 'cartão' : 'cartões'}`)));
  if (!cartoes.length) {
    bloco.append(vazioFonte('cartoes', 'Nenhum cartão', 'A pasta founder/ não tem cartões na última leitura.'));
    return bloco;
  }
  const corpo = h('tbody');
  for (const c of cartoes) {
    const aberto = UI.painel?.tipo === 'cartao' && UI.painel.id === c.arquivo;
    const b = h('button', { type: 'button', class: 'link-id', 'data-foco': `cartao:tab:${c.arquivo}` }, c.titulo ?? String(c.arquivo ?? '').split('/').pop());
    b.addEventListener('click', () => abrirPainel({ tipo: 'cartao', id: c.arquivo }, b));
    corpo.append(h('tr', { 'aria-current': aberto ? 'true' : null },
      h('td', { class: 'quebra-livre' }, b),
      h('td', null, c.prazo ? h('span', { class: 'num' }, fmtDia(c.prazo)) : naoReg()),
      h('td', null, c.resposta ? h('span', { class: 'mono' }, c.resposta) : tag({ rotulo: 'Sem resposta', tom: 'neutro', icone: 'clock' })),
      h('td', null, c.wf ? h('span', { class: 'mono' }, `${c.wf.id} › ${c.wf.passo}`) : h('span', { class: 'apagado' }, 'sem rodada')),
      h('td', null, quando(c.criado))));
  }
  bloco.append(h('div', { class: 'tabela-rolagem' }, h('table', { class: 'tabela' },
    h('caption', { class: 'sr-only' }, 'Cartões do founder'),
    h('thead', null, h('tr', null, ['Cartão', 'Prazo', 'Resposta', 'Passo', 'Criado'].map((t) => h('th', { scope: 'col' }, t)))),
    corpo)));
  return bloco;
}

/* ───────────────────────── vista: Handoffs ───────────────────────── */

const FILTROS_HANDOFF = [
  { id: 'todos', rotulo: 'Todos', fn: () => true },
  { id: 'rodando', rotulo: 'Rodando', fn: (x) => x.estado === 'rodando' },
  { id: 'coleta', rotulo: 'Aguardando coleta', fn: (x) => x.aguardando_coleta === true },
  { id: 'revisao', rotulo: 'Revisão pendente', fn: (x) => x.revisao === 'pending' },
  { id: 'falhas', rotulo: 'Falhas', fn: (x) => ['falhou', 'limite', 'interrompido'].includes(x.estado) || x.gate?.status === 'failed' },
];

function renderHandoffs() {
  const hs = lista(E.dados.handoffs);
  if (!hs.length) return [h('section', { class: 'bloco' }, vazioFonte('occ', 'Nenhum handoff', 'Não há despachos na última leitura.'))];
  const opcoes = FILTROS_HANDOFF.map((f) => ({ id: f.id, rotulo: f.rotulo, n: hs.filter(f.fn).length }));
  const ativo = opcoes.some((o) => o.id === UI.filtroHandoffs) ? UI.filtroHandoffs : 'todos';
  const filtrados = hs.filter(FILTROS_HANDOFF.find((f) => f.id === ativo).fn);
  const corpo = h('tbody');
  for (const x of filtrados) {
    const aberto = UI.painel?.tipo === 'handoff' && UI.painel.id === x.id;
    const b = h('button', { type: 'button', class: 'link-id', 'data-foco': `handoff:tab:${x.id}` }, x.id);
    b.addEventListener('click', () => abrirPainel({ tipo: 'handoff', id: x.id }, b));
    corpo.append(h('tr', { 'aria-current': aberto ? 'true' : null },
      h('td', null, b, h('span', { class: 'sub quebra' }, x.titulo ?? 'título não registrado')),
      h('td', null, rotuloMotor(x.motor), h('span', { class: 'sub' }, modeloEsforco(x))),
      h('td', null, h('div', { class: 'tags' }, tagEstado(HANDOFF_ESTADO, x.estado),
        x.aguardando_coleta ? tag({ rotulo: 'Aguardando coleta', tom: 'neutro', icone: 'clock' }) : null)),
      h('td', null, tagRevisao(x.revisao)),
      h('td', null, tagGate(x.gate?.status), x.gate?.nome ? h('span', { class: 'sub mono' }, x.gate.nome) : null),
      h('td', null, quando(x.inicio), h('span', { class: 'sub' }, 'duração ', duracaoHandoff(x)))));
  }
  return [
    h('section', { class: 'bloco', 'aria-labelledby': 't-handoffs-lista' },
      h('header', { class: 'bloco-topo' },
        h('h3', { id: 't-handoffs-lista' }, 'Despachos'),
        h('p', { class: 'bloco-meta num' }, `${filtrados.length} de ${hs.length} · mais recentes primeiro`)),
      chipsFiltro('Filtrar handoffs', opcoes, ativo, (id) => { UI.filtroHandoffs = id; renderizar(true); }, 'handoffs'),
      h('hr', { class: 'divisor' }),
      filtrados.length
        ? h('div', { class: 'tabela-rolagem', 'data-rolagem': 'tab-handoffs' }, h('table', { class: 'tabela' },
          h('caption', { class: 'sr-only' }, 'Handoffs, mais recentes primeiro'),
          h('thead', null, h('tr', null, ['Handoff', 'Motor', 'Estado', 'Revisão', 'Gate', 'Início'].map((t) => h('th', { scope: 'col' }, t)))),
          corpo))
        : vazio('Nenhum handoff neste filtro', 'Escolha outro filtro para ver os demais despachos.')),
  ];
}

/* ───────────────────────── vista: Arcs e pieces ───────────────────────── */

const FILTROS_PIECE = ['todos', 'proposto', 'aplicado', 'rejeitado', 'founder'];

function renderArcs() {
  const d = E.dados;
  const arcs = d.arcs ?? {};
  const abertos = lista(arcs.abertos);
  const recentes = lista(arcs.recentes);
  const resumo = arcs.resumo ?? {};
  const nos = [];

  /* resumo */
  const status = Object.entries(resumo.pieces_status ?? {});
  nos.push(h('section', { class: 'bloco', 'aria-labelledby': 't-arcs-resumo' },
    h('header', { class: 'bloco-topo' }, h('h3', { id: 't-arcs-resumo' }, 'Resumo dos arcs'), h('p', { class: 'bloco-meta' }, 'um arc é uma sessão do Chief, do prompt ao relato')),
    h('div', { class: 'kpis' },
      kpi('Arcs abertos', String(abertos.length)),
      kpi('Mediana de duração', resumo.mediana_duracao_s != null ? h('span', { class: 'num' }, fmtDur(resumo.mediana_duracao_s)) : null,
        resumo.amostra != null ? h('span', { class: 'kpi-delta' }, `amostra de ${resumo.amostra} arcs`) : null),
      kpi('Retros pendentes', resumo.retros_pendentes != null ? String(resumo.retros_pendentes) : null)),
    status.length
      ? h('p', { class: 'meta sub-linha' }, 'Pieces por status: ', h('span', { class: 'tags' }, status.map(([k, n]) => tag(PIECE_STATUS[k] ?? desconhecido(k), 'tag-valor'), null).map((t, i) => [t, h('span', { class: 'num' }, ` ${status[i][1]}`)])))
      : null));

  /* arcs */
  const todos = [...abertos, ...recentes];
  const bloco = h('section', { class: 'bloco', 'aria-labelledby': 't-arcs-lista' },
    h('header', { class: 'bloco-topo' }, h('h3', { id: 't-arcs-lista' }, 'Arcs'), h('p', { class: 'bloco-meta num' }, `${abertos.length} ${abertos.length === 1 ? 'aberto' : 'abertos'} · ${recentes.length} ${recentes.length === 1 ? 'recente' : 'recentes'}`)));
  if (!todos.length) {
    bloco.append(vazioFonte('occ', 'Nenhum arc', 'Não há arcs registrados na última leitura.'));
  } else {
    const corpo = h('tbody');
    for (const a of todos) linhasArc(a, corpo);
    bloco.append(h('div', { class: 'tabela-rolagem' }, h('table', { class: 'tabela' },
      h('caption', { class: 'sr-only' }, 'Arcs abertos e recentes'),
      h('thead', null, h('tr', null,
        ['Arc', 'Estado', 'Início', 'Duração', 'Handoffs', 'Interv.', 'Devol.', 'Tokens', 'Retro'].map((t, i) => h('th', { scope: 'col', class: i >= 4 && i <= 7 ? 'd' : null }, t)))),
      corpo)));
  }
  nos.push(bloco);

  nos.push(blocoPieces(d));
  return nos;
}

function linhasArc(a, corpo) {
  const chave = `arc:${a.id}`;
  const aberto = estaAberto(chave, a.aberto === true);
  const hs = lista(a.handoffs);
  const ps = lista(a.pieces);
  const b = h('button', { type: 'button', class: 'btn-expandir', 'aria-expanded': String(aberto), 'aria-controls': `det-${a.id}`, 'data-foco': `arc:${a.id}` },
    ico('chevron-right'), h('span', { class: 'mono' }, a.id));
  b.addEventListener('click', () => { UI.abertos.set(chave, !aberto); renderizar(true); });
  corpo.append(h('tr', null,
    h('td', null, b),
    h('td', null, a.aberto ? tag({ rotulo: 'Aberto', tom: 'neutro', icone: 'loader' }) : tag({ rotulo: 'Fechado', tom: 'neutro', icone: 'check' })),
    h('td', null, quando(a.inicio)),
    h('td', null, a.aberto && a.inicio ? duracaoViva(a.inicio, null, true) : (a.duracao_s != null ? h('span', { class: 'num' }, fmtDur(a.duracao_s)) : naoReg())),
    h('td', { class: 'd' }, h('span', { class: 'num' }, String(hs.length))),
    h('td', { class: 'd' }, a.intervencoes != null ? h('span', { class: 'num' }, String(a.intervencoes)) : naoReg()),
    h('td', { class: 'd' }, a.devolucoes != null ? h('span', { class: 'num' }, String(a.devolucoes)) : naoReg()),
    h('td', { class: 'd' }, a.tokens_total != null ? h('span', { class: 'num' }, FMT_NUM.format(a.tokens_total)) : naoReg()),
    h('td', null, a.retro_pendente ? tag({ rotulo: 'Retro pendente', tom: 'neutro', icone: 'clock' }) : h('span', { class: 'apagado' }, 'sem pendência'))));
  if (!aberto) return;
  const mini = h('tbody');
  for (const x of hs) {
    const ho = IX.handoffs.get(x.id);
    mini.append(h('tr', null,
      h('td', null, linkIdHandoff(x.id, `arc-${a.id}`)),
      h('td', null, `${rotuloMotor(x.motor)} · ${x.modelo ?? 'modelo não registrado'}`),
      h('td', null, tagEstado(HANDOFF_ESTADO, x.status)),
      h('td', null, ho ? duracaoHandoff(ho) : (x.duracao_s != null ? h('span', { class: 'num' }, fmtDur(x.duracao_s)) : naoReg())),
      h('td', null, tagRevisao(x.revisao)),
      h('td', null, tagGate(x.gate))));
  }
  corpo.append(h('tr', { class: 'linha-detalhe', id: `det-${a.id}` },
    h('td', { colspan: '9', class: 'tabela-detalhe' },
      hs.length
        ? h('table', { class: 'tabela' },
          h('caption', { class: 'sr-only' }, `Handoffs do arc ${a.id}`),
          h('thead', null, h('tr', null, ['Handoff', 'Motor', 'Estado', 'Duração', 'Revisão', 'Gate'].map((t) => h('th', { scope: 'col' }, t)))),
          mini)
        : h('p', { class: 'vazio-linha' }, 'Este arc não registrou handoffs.'),
      h('p', { class: 'meta sub-linha' }, 'Pieces: ', ps.length ? h('span', { class: 'tags' }, ps.map((id) => linkIdPiece(id, `arc-${a.id}`))) : h('span', { class: 'apagado' }, 'nenhuma'),
        ' · Fim ', a.fim ? quando(a.fim) : (a.aberto ? h('span', { class: 'apagado' }, 'arc ainda aberto') : naoReg())))));
}

function blocoPieces(d) {
  const ps = lista(d.pieces);
  const bloco = h('section', { class: 'bloco', 'aria-labelledby': 't-pieces' },
    h('header', { class: 'bloco-topo' }, h('h3', { id: 't-pieces' }, 'Pieces'), h('p', { class: 'bloco-meta num' }, `${ps.length} ${ps.length === 1 ? 'piece' : 'pieces'} · mais recentes primeiro`)));
  if (!ps.length) {
    bloco.append(vazioFonte('occ', 'Nenhum piece', 'Não há pieces registrados na última leitura.'));
    return bloco;
  }
  const opcoes = FILTROS_PIECE.map((id) => ({
    id,
    rotulo: id === 'todos' ? 'Todos' : (PIECE_STATUS[id]?.rotulo ?? id),
    n: id === 'todos' ? ps.length : ps.filter((x) => x.status === id).length,
  })).filter((o) => o.id === 'todos' || o.n > 0);
  const ativo = opcoes.some((o) => o.id === UI.filtroPieces) ? UI.filtroPieces : 'todos';
  const filtrados = ps.filter((x) => ativo === 'todos' || x.status === ativo);
  const corpo = h('tbody');
  for (const x of filtrados) {
    const aberto = UI.painel?.tipo === 'piece' && UI.painel.id === x.id;
    const b = h('button', { type: 'button', class: 'link-id', 'data-foco': `piece:tab:${x.id}` }, x.id);
    b.addEventListener('click', () => abrirPainel({ tipo: 'piece', id: x.id }, b));
    corpo.append(h('tr', { 'aria-current': aberto ? 'true' : null },
      h('td', null, b, h('span', { class: 'sub mono' }, x.arc ?? 'arc não registrado')),
      h('td', null, x.tipo ?? naoReg()),
      h('td', { class: 'quebra-livre' }, x.alvo ? h('span', { class: 'mono quebra', title: x.alvo }, encurtar(x.alvo, 48)) : naoReg()),
      h('td', { class: 'quebra-livre' }, x.problema ? h('span', { class: 'cortado' }, x.problema) : naoReg()),
      h('td', null, x.metrica ?? naoReg()),
      h('td', null, tagEstado(PIECE_STATUS, x.status)),
      h('td', null, quando(x.criado))));
  }
  bloco.append(
    chipsFiltro('Filtrar pieces por status', opcoes, ativo, (id) => { UI.filtroPieces = id; renderizar(true); }, 'pieces'),
    h('hr', { class: 'divisor' }),
    h('div', { class: 'tabela-rolagem', 'data-rolagem': 'tab-pieces' }, h('table', { class: 'tabela' },
      h('caption', { class: 'sr-only' }, 'Pieces, mais recentes primeiro'),
      h('thead', null, h('tr', null, ['Piece', 'Tipo', 'Alvo', 'Problema', 'Métrica', 'Status', 'Criado'].map((t) => h('th', { scope: 'col' }, t)))),
      corpo)));
  return bloco;
}

/* ───────────────────────── vista: Saúde ───────────────────────── */

function renderSaude() {
  const s = E.dados.saude;
  if (!temMedicao(s)) return [h('section', { class: 'bloco' }, semMedicao(s))];
  const prev = medicaoAnterior(s);
  const puladas = lista(s.dimensoes_puladas);
  return [
    h('section', { class: 'bloco', 'aria-labelledby': 't-saude-ultima' },
      h('header', { class: 'bloco-topo' },
        h('h3', { id: 't-saude-ultima' }, 'Última medição'),
        h('p', { class: 'bloco-meta' }, 'medida ', quando(s.gerado_em), ' · ', relVivo(s.gerado_em))),
      kpisSaude(s, prev),
      h('hr', { class: 'divisor' }),
      dlDef(
        ['Relatório', s.relatorio ? caminho(s.relatorio, { link: true }) : null],
        ['Política (SHA-256)', s.politica_sha256 ? idCopiavel(s.politica_sha256, 16) : null],
        ['Dia da medição', s.hoje ? h('span', { class: 'num' }, fmtDia(s.hoje)) : null],
        ['Dimensões medidas', lista(s.dimensoes).length ? h('span', { class: 'tags' }, lista(s.dimensoes).map((x) => h('span', { class: 'tag tag-valor' }, x))) : null],
        ['Dimensões puladas', puladas.length
          ? h('div', { class: 'lista-mono' }, puladas.map((x) => (typeof x === 'string'
            ? h('span', { class: 'mono quebra' }, x)
            : h('span', null, h('span', { class: 'mono' }, x.dimensao ?? x.id ?? x.nome ?? 'dimensão não registrada'), x.motivo ? ` — ${x.motivo}` : ''))))
          : h('span', { class: 'apagado' }, 'nenhuma: todas as dimensões foram medidas')],
      )),
    blocoAchados(s),
    blocoHistorico(s),
  ];
}

function blocoAchados(s) {
  const achados = lista(s.achados);
  const bloco = h('section', { class: 'bloco', 'aria-labelledby': 't-achados' },
    h('header', { class: 'bloco-topo' }, h('h3', { id: 't-achados' }, 'Achados por código e arquivo'),
      h('p', { class: 'bloco-meta' }, 'todos os P0 e P1; P2 até 200')));
  const opcoes = ['P0', 'P1', 'P2'].map((sev) => ({
    id: sev, rotulo: sev, n: s.resumo?.[sev] ?? achados.filter((a) => a.severidade === sev).length,
  }));
  const chips = h('div', { class: 'chips', role: 'group', 'aria-label': 'Severidades visíveis' },
    opcoes.map((o) => {
      const b = h('button', { type: 'button', class: 'chip', 'aria-pressed': String(!!UI.sevSaude[o.id]), 'data-foco': `chip:saude:${o.id}` },
        o.rotulo, h('span', { class: 'contagem' }, String(o.n)));
      b.addEventListener('click', () => { UI.sevSaude[o.id] = !UI.sevSaude[o.id]; renderizar(true); });
      return b;
    }));
  bloco.append(chips, h('hr', { class: 'divisor' }));

  const sel = achados.filter((a) => UI.sevSaude[a.severidade]);
  if (!sel.length) {
    bloco.append(vazio(achados.length ? 'Nenhuma severidade selecionada' : 'Nenhum achado', achados.length ? 'Ative P0, P1 ou P2 para ver os achados.' : 'A última medição não registrou achados.', achados.length ? 'info' : 'check-circle'));
    return bloco;
  }
  const grupos = new Map();
  for (const a of sel) {
    const k = `${a.severidade}|${a.codigo}`;
    if (!grupos.has(k)) grupos.set(k, { sev: a.severidade, codigo: a.codigo, dimensao: a.dimensao, itens: [] });
    grupos.get(k).itens.push(a);
  }
  const ordem = [...grupos.values()].sort((a, b) => (a.sev ?? '').localeCompare(b.sev ?? '') || b.itens.length - a.itens.length || String(a.codigo).localeCompare(String(b.codigo)));
  for (const g of ordem) {
    const chave = `saude:${g.sev}|${g.codigo}`;
    const aberto = estaAberto(chave, g.sev === 'P0');
    const topo = h('button', { type: 'button', class: 'achados-topo', 'aria-expanded': String(aberto), 'data-foco': `achados:${g.sev}|${g.codigo}` },
      ico('chevron-right', 'ico-seta'), tagSev(g.sev), h('span', { class: 'mono quebra' }, g.codigo ?? 'código não registrado'),
      g.dimensao ? h('span', { class: 'meta' }, g.dimensao) : null,
      h('span', { class: 'n' }, `${g.itens.length} ${g.itens.length === 1 ? 'achado' : 'achados'}`));
    topo.addEventListener('click', () => { UI.abertos.set(chave, !aberto); renderizar(true); });
    const grupo = h('div', { class: 'achados-grupo' }, topo);
    if (aberto) {
      grupo.append(h('div', { class: 'achados-corpo' }, h('div', { class: 'tabela-rolagem' }, h('table', { class: 'tabela' },
        h('caption', { class: 'sr-only' }, `Achados ${g.codigo}`),
        h('thead', null, h('tr', null, ['Arquivo', 'Linha', 'Detalhe'].map((t, i) => h('th', { scope: 'col', class: i === 1 ? 'd' : null }, t)))),
        h('tbody', null, g.itens.map((a) => h('tr', null,
          h('td', null, a.arquivo ? h('span', { class: 'caminho' }, h('span', { class: 'mono quebra', title: a.arquivo }, a.arquivo), btnCopiar(a.arquivo, 'Copiar caminho')) : naoReg()),
          h('td', { class: 'd' }, a.linha != null ? h('span', { class: 'num' }, String(a.linha)) : h('span', { class: 'apagado' }, '—')),
          h('td', { class: 'quebra-livre' }, a.detalhe ?? naoReg()))))))));
    }
    bloco.append(grupo);
  }
  for (const o of opcoes) {
    const listados = achados.filter((a) => a.severidade === o.id).length;
    if (UI.sevSaude[o.id] && s.resumo?.[o.id] != null && listados < s.resumo[o.id]) {
      bloco.append(h('p', { class: 'meta sub-linha' }, `${o.id}: ${s.resumo[o.id] - listados} achados não listados pelo coletor (limite de 200).`));
    }
  }
  return bloco;
}

function blocoHistorico(s) {
  const hist = lista(s.historico).filter((x) => x.gerado_em).sort((a, b) => Date.parse(a.gerado_em) - Date.parse(b.gerado_em));
  const bloco = h('section', { class: 'bloco', 'aria-labelledby': 't-hist' },
    h('header', { class: 'bloco-topo' }, h('h3', { id: 't-hist' }, 'Histórico de medições'), h('p', { class: 'bloco-meta num' }, `${hist.length} ${hist.length === 1 ? 'medição' : 'medições'}`)));
  if (!hist.length) {
    bloco.append(vazio('Sem histórico', 'O histórico de medições ainda não tem entradas.'));
    return bloco;
  }
  const celula = (atual, ant) => {
    if (atual == null) return h('td', { class: 'd' }, naoReg());
    const delta = ant && ant != null ? atual - ant : null;
    return h('td', { class: 'd' }, h('span', { class: 'num' }, FMT_NUM.format(atual)),
      h('span', { class: 'sub' }, delta == null ? 'primeira medição' : (delta === 0 ? 'igual' : `${delta > 0 ? 'subiu' : 'caiu'} ${Math.abs(delta)}`)));
  };
  const linhas = hist.map((x, i) => {
    const ant = i > 0 ? hist[i - 1] : null;
    return h('tr', null,
      h('td', null, quando(x.gerado_em), i === hist.length - 1 ? h('span', { class: 'sub' }, 'mais recente') : null),
      celula(x.P0, ant?.P0), celula(x.P1, ant?.P1), celula(x.P2, ant?.P2));
  }).reverse();
  bloco.append(h('div', { class: 'tabela-rolagem' }, h('table', { class: 'tabela' },
    h('caption', { class: 'sr-only' }, 'Histórico de medições de saúde, mais recente primeiro'),
    h('thead', null, h('tr', null, [['Medição', null], ['P0', 'd'], ['P1', 'd'], ['P2', 'd']].map(([t, c]) => h('th', { scope: 'col', class: c }, t)))),
    h('tbody', null, linhas))));
  return bloco;
}

/* ───────────────────────── vista: Fontes ───────────────────────── */

function renderFontes() {
  const d = E.dados;
  const fs = lista(d.fontes);
  const p = d.projeto ?? {};
  const g = p.git;
  const nos = [];

  nos.push(h('section', { class: 'bloco', 'aria-labelledby': 't-projeto' },
    h('header', { class: 'bloco-topo' }, h('h3', { id: 't-projeto' }, 'Projeto observado')),
    dlDef(
      ['Nome', p.nome ?? null],
      ['Raiz', p.raiz ? caminho(p.raiz) : null],
      ['Escopo', p.escopo ?? null],
      ['Git', g ? gitTexto(g) : null],
      ['Coletor', d.versao_coletor ? h('span', { class: 'mono' }, d.versao_coletor) : null],
      ['Intervalo de leitura', d.intervalo_s != null ? h('span', { class: 'num' }, `${d.intervalo_s} s`) : null],
      ['Estado gerado em', quando(d.gerado_em)],
    )));

  const ok = fs.filter((f) => f.estado === 'ok').length;
  const bloco = h('section', { class: 'bloco', 'aria-labelledby': 't-fontes-lista' },
    h('header', { class: 'bloco-topo' }, h('h3', { id: 't-fontes-lista' }, 'Cobertura da coleta'),
      h('p', { class: 'bloco-meta num' }, fs.length ? `${ok} de ${fs.length} fontes lidas sem problema` : 'nenhuma fonte registrada')));
  if (!fs.length) {
    bloco.append(vazio('Sem fontes registradas', 'O coletor não informou o estado das fontes.'));
  } else {
    const corpo = h('tbody', null, fs.map((f) => h('tr', null,
      h('td', null, h('span', { class: 'mono id-forte' }, f.id), h('span', { class: 'sub' }, FONTE_ALIMENTA[f.id] ?? 'fonte sem descrição')),
      h('td', null, tagEstado(FONTE_ESTADO, f.estado)),
      h('td', { class: 'quebra-livre' }, f.caminho ? caminho(f.caminho) : naoReg()),
      h('td', { class: 'quebra-livre' }, f.detalhe ?? h('span', { class: 'apagado' }, 'sem detalhe')),
      h('td', null, f.lido_em ? relVivo(f.lido_em, { 'data-fonte-lido': f.id }) : naoReg()))));
    bloco.append(h('div', { class: 'tabela-rolagem' }, h('table', { class: 'tabela' },
      h('caption', { class: 'sr-only' }, 'Fontes de dados da coleta'),
      h('thead', null, h('tr', null, ['Fonte', 'Estado', 'Caminho', 'Detalhe', 'Lida'].map((t) => h('th', { scope: 'col' }, t)))),
      corpo)));
  }
  nos.push(bloco);
  return nos;
}

function gitTexto(g) {
  const partes = [g.branch ?? 'branch não registrada'];
  if (g.sujos != null) partes.push(`${g.sujos} ${g.sujos === 1 ? 'arquivo alterado' : 'arquivos alterados'}`);
  if (g.a_frente) partes.push(`${g.a_frente} à frente`);
  if (g.atras) partes.push(`${g.atras} atrás`);
  return partes.join(' · ');
}

/* ───────────────────────── painel lateral ───────────────────────── */

const secao = (titulo, ...filhos) => h('section', { class: 'painel-secao' }, h('h3', null, titulo), ...filhos);

function naoEncontrado(tipo, id) {
  return {
    tipo, titulo: String(id ?? ''), mono: true,
    corpo: [vazio('Não encontrado nos dados atuais', 'O item saiu da última leitura do coletor. Feche o painel ou volte à lista.')],
  };
}

function usadoPor(id) {
  const achados = [];
  for (const w of lista(E.dados?.workflows)) {
    for (const p of lista(w.passos)) {
      for (const t of lista(p.historico)) {
        if (t.handoff === id) achados.push({ w, p, t });
      }
    }
  }
  if (!achados.length) return null;
  return h('div', { class: 'lista-mono' }, achados.map(({ w, p, t }) => {
    const b = h('button', { type: 'button', class: 'link-id', 'data-foco': `usado:${w.id}:${p.id}:${t.tentativa ?? ''}` }, `${w.id} › ${p.id}${t.tentativa != null ? ` (tentativa ${t.tentativa})` : ''}`);
    b.addEventListener('click', () => abrirPainel({ tipo: 'passo', wf: chaveWf(w), passo: p.id }, b, { pai: UI.painel }));
    return b;
  }));
}

function painelHandoff(id) {
  const x = IX.handoffs.get(id);
  if (!x) return naoEncontrado('Handoff', id);
  const arcLink = x.arc
    ? (() => {
      const b = h('button', { type: 'button', class: 'link-id', 'data-foco': `ref-arc:${x.arc}` }, x.arc);
      b.addEventListener('click', () => abrirRef({ tipo: 'arc', id: x.arc }, b));
      return b;
    })()
    : null;
  return {
    tipo: 'Handoff', titulo: x.id, mono: true,
    corpo: [
      h('div', { class: 'tags' }, tagEstado(HANDOFF_ESTADO, x.estado), x.aguardando_coleta ? tag({ rotulo: 'Aguardando coleta', tom: 'neutro', icone: 'clock' }) : null, tagRevisao(x.revisao)),
      h('p', { class: 'texto-livre' }, x.titulo ?? naoReg()),
      secao('Execução', dlDef(
        ['Motor', rotuloMotor(x.motor)], ['Modelo', x.modelo ?? null], ['Esforço', x.esforco ?? null],
        ['Papel', x.papel ?? null], ['Rótulo', x.rotulo ?? null], ['Rota', x.rota ?? null],
      )),
      secao('Tempo', dlDef(
        ['Início', quando(x.inicio)], ['Fim', x.fim ? quando(x.fim) : null],
        ['Duração', duracaoHandoff(x)], ['Limite', x.limite_s != null ? h('span', { class: 'num' }, fmtDur(x.limite_s)) : null],
      )),
      secao('Evidência', dlDef(
        ['Gate', gateResumo(x.gate)], ['Revisão', tagRevisao(x.revisao)],
        ['Relatório', x.relatorio ? caminho(x.relatorio, { link: true }) : null],
        ['Aguardando coleta', x.aguardando_coleta == null ? null : (x.aguardando_coleta ? 'sim' : 'não')],
      )),
      secao('Origem', dlDef(
        ['Arc', arcLink], ['Pasta', x.dir ? caminho(x.dir) : null], ['Usado por', usadoPor(x.id)],
      )),
    ],
  };
}

function painelPasso(chaveW, passoId) {
  const w = achaWf(chaveW);
  const p = w ? lista(w.passos).find((q) => q.id === passoId) : null;
  if (!w || !p) return naoEncontrado('Passo', `${chaveW} › ${passoId}`);
  const ho = p.handoff ? IX.handoffs.get(p.handoff) : null;
  const hist = lista(p.historico);
  return {
    tipo: `Passo · ${w.id}`, titulo: p.id, mono: true,
    corpo: [
      h('div', { class: 'tags' }, tagEstado(PASSO_ESTADO, p.estado), p.fase ? h('span', { class: 'tag tag-valor' }, `fase: ${p.fase}`) : null),
      secao('Execução', dlDef(
        ['Executor', executorTexto(p)],
        ['Requer', lista(p.requer).length ? h('span', { class: 'tags' }, lista(p.requer).map((r) => h('span', { class: 'tag tag-valor' }, r))) : h('span', { class: 'apagado' }, 'nada além do padrão')],
        ['Tentativas', p.tentativas != null ? h('span', { class: 'num' }, `${p.tentativas} · ${p.voltas ?? 0} ${(p.voltas ?? 0) === 1 ? 'volta' : 'voltas'}`) : null],
        ['Início', quando(p.inicio)], ['Fim', p.fim ? quando(p.fim) : null],
        ['Duração', p.inicio ? duracaoViva(p.inicio, p.fim, !p.fim && p.estado === 'executando') : null],
      )),
      secao('Critério', dlDef(
        ['Gate', p.gate ?? null], ['Se falhar', p.on_fail ? h('span', { class: 'mono quebra' }, p.on_fail) : null],
      )),
      secao('Evidência', dlDef(
        ['Handoff', p.handoff ? linkIdHandoff(p.handoff, 'painel-passo') : null],
        ['Revisão', ho ? tagRevisao(ho.revisao) : null],
        ['Gate do handoff', ho ? gateResumo(ho.gate) : null],
        ['Cartão', p.cartao ? caminho(p.cartao, { link: true }) : null],
        ['Resposta', p.resposta ?? null],
      )),
      lista(p.escopo).length
        ? secao('Escopo de escrita', h('div', { class: 'lista-mono' }, lista(p.escopo).map((e) => h('span', { class: 'caminho' }, h('span', { class: 'mono quebra' }, e), btnCopiar(e, 'Copiar caminho')))))
        : null,
      secao(`Histórico de tentativas (${hist.length})`, hist.length
        ? h('ol', { class: 'tentativas' }, hist.map((t, i) => h('li', { class: 'tentativa', 'data-estado': t.estado ?? 'sem-estado' },
          h('div', { class: 'tentativa-topo' },
            h('strong', { class: 'num' }, `Tentativa ${t.tentativa ?? i + 1}`),
            t.estado ? tagEstado(PASSO_ESTADO, t.estado) : h('span', { class: 'tag' }, h('span', null, 'em andamento'))),
          h('p', { class: 'meta' }, quando(t.inicio), ' → ', t.fim ? quando(t.fim) : h('span', { class: 'apagado' }, 'em aberto'),
            t.inicio && t.fim ? [' · ', duracaoViva(t.inicio, t.fim, false)] : null),
          t.handoff ? h('p', { class: 'meta' }, 'handoff ', linkIdHandoff(t.handoff, `tent-${i}`)) : null,
          h('div', { class: 'motivo' }, 'motivo: ', t.motivo ? textoComLinks(t.motivo) : naoReg()))))
        : h('p', { class: 'vazio-linha' }, 'Este passo ainda não tem tentativas.')),
    ],
  };
}

function painelPiece(id) {
  const x = IX.pieces.get(id);
  if (!x) return naoEncontrado('Piece', id);
  const arcBtn = x.arc
    ? (() => {
      const b = h('button', { type: 'button', class: 'link-id', 'data-foco': `ref-arc:${x.arc}` }, x.arc);
      b.addEventListener('click', () => abrirRef({ tipo: 'arc', id: x.arc }, b));
      return b;
    })()
    : null;
  return {
    tipo: 'Piece', titulo: x.id, mono: true,
    corpo: [
      h('div', { class: 'tags' }, tagEstado(PIECE_STATUS, x.status), x.tipo ? h('span', { class: 'tag tag-valor' }, x.tipo) : null, x.metrica ? h('span', { class: 'tag tag-valor' }, `métrica: ${x.metrica}`) : null),
      secao('Problema', h('p', { class: 'texto-livre' }, x.problema ?? naoReg())),
      secao('Mudança', h('p', { class: 'texto-livre' }, x.mudanca ?? naoReg())),
      secao('Registro', dlDef(
        ['Alvo', x.alvo ? caminho(x.alvo) : null],
        ['Evidência', x.evidencia ? h('span', { class: 'quebra' }, textoComLinks(x.evidencia)) : null],
        ['Arc', arcBtn],
        ['Criado', quando(x.criado)],
        ['Decidido', x.decidido ? quando(x.decidido) : null],
      )),
    ],
  };
}

function painelCartao(id) {
  const c = achaCartao(id);
  if (!c) return naoEncontrado('Cartão', String(id ?? '').split('/').pop());
  const passoBtn = c.wf
    ? (() => {
      const w = achaWfPorRef(c.wf.id);
      if (!w) return h('span', { class: 'mono' }, `${c.wf.id} › ${c.wf.passo}`);
      const b = h('button', { type: 'button', class: 'link-id', 'data-foco': `cartao-passo:${c.arquivo}` }, `${c.wf.id} › ${c.wf.passo}`);
      b.addEventListener('click', () => abrirPainel({ tipo: 'passo', wf: chaveWf(w), passo: c.wf.passo }, b, { pai: UI.painel }));
      return b;
    })()
    : null;
  return {
    tipo: 'Cartão do founder', titulo: c.titulo ?? String(c.arquivo ?? '').split('/').pop(), mono: false,
    corpo: [
      h('div', { class: 'tags' }, c.resposta ? tag({ rotulo: 'Respondido', tom: 'ok', icone: 'check-circle' }) : tag({ rotulo: 'Sem resposta', tom: 'neutro', icone: 'clock' })),
      dlDef(
        ['Prazo', c.prazo ? h('span', { class: 'num' }, fmtDia(c.prazo)) : null],
        ['Resposta', c.resposta ? h('span', { class: 'mono' }, c.resposta) : null],
        ['Passo', passoBtn],
        ['Criado', quando(c.criado)],
        ['Arquivo', caminho(c.arquivo, { link: true })],
      ),
      h('p', { class: 'meta' }, 'A decisão se registra no terminal; esta página só lê o cartão.'),
    ],
  };
}

function montarPainel(p) {
  switch (p.tipo) {
    case 'handoff': return painelHandoff(p.id);
    case 'passo': return painelPasso(p.wf, p.passo);
    case 'piece': return painelPiece(p.id);
    case 'cartao': return painelCartao(p.id);
    default: return naoEncontrado('Item', p.id);
  }
}

function abrirPainel(alvo, abridor, opc = {}) {
  const chave = opc.pai ? UI.painelRetorno : (abridor?.closest?.('[data-foco]')?.getAttribute('data-foco') ?? null);
  UI.painel = { ...alvo, pai: opc.pai ?? null };
  UI.painelRetorno = chave;
  UI.painelAssin = null;
  renderizar(true);
  $('#painel-titulo')?.focus({ preventScroll: true });
}

function fecharPainel() {
  if (!UI.painel) return;
  const chave = UI.painelRetorno;
  UI.painel = null;
  UI.painelRetorno = null;
  UI.painelAssin = null;
  renderizar(true);
  const alvo = chave ? document.querySelector(`[data-foco="${CSS.escape(chave)}"]`) : null;
  (alvo ?? $(`#t-${UI.vista}`))?.focus({ preventScroll: true });
}

function voltarPainel() {
  if (!UI.painel?.pai) return;
  UI.painel = UI.painel.pai;
  UI.painelAssin = null;
  renderizar(true);
  $('#painel-titulo')?.focus({ preventScroll: true });
}

function rotuloPai(p) {
  if (!p) return '';
  return p.tipo === 'passo' ? `passo ${p.passo}` : (p.tipo === 'handoff' ? `handoff ${p.id}` : (p.tipo === 'piece' ? `piece ${p.id}` : 'cartão'));
}

function renderPainel() {
  const el = $('#painel');
  const app = $('#app');
  const p = UI.painel;
  app.classList.toggle('com-painel', !!p);
  if (!p) {
    el.hidden = true;
    el.replaceChildren();
    return;
  }
  const c = montarPainel(p);
  const assin = JSON.stringify([p.tipo, p.id, p.wf, p.passo, !!p.pai, E.assinatura]);
  if (!el.hidden && UI.painelAssin === assin) return;
  UI.painelAssin = assin;
  el.hidden = false;
  el.setAttribute('aria-labelledby', 'painel-titulo');
  el.replaceChildren(
    h('div', { class: 'painel-topo' },
      p.pai ? h('button', { type: 'button', class: 'btn-icone', 'aria-label': `Voltar a ${rotuloPai(p.pai)}`, title: `Voltar a ${rotuloPai(p.pai)}`, 'data-foco': 'painel-voltar', onclick: voltarPainel }, ico('arrow-left')) : null,
      h('div', { class: 'painel-id' },
        h('span', { class: 'rotulo painel-tipo' }, c.tipo),
        h('h2', { class: `painel-titulo${c.mono ? ' mono' : ''}`, id: 'painel-titulo', tabindex: '-1', 'data-foco': 'painel-titulo' }, c.titulo)),
      h('button', { type: 'button', class: 'btn-icone', 'aria-label': 'Fechar painel (Esc)', title: 'Fechar painel (Esc)', 'data-foco': 'painel-fechar', onclick: fecharPainel }, ico('x'))),
    h('div', { class: 'painel-corpo' }, c.corpo));
}

/* ───────────────────────── cabeçalho, lateral e rodapé ───────────────────────── */

function renderCabecalho() {
  const d = E.dados;
  const el = $('#topo-projeto');
  if (!d?.projeto) {
    el.replaceChildren();
    return;
  }
  const p = d.projeto;
  el.replaceChildren(
    h('span', null, 'Projeto ', h('strong', null, p.nome ?? 'não registrado')),
    h('span', { class: 'meta' }, p.escopo === 'global' ? 'escopo global' : 'escopo do projeto'),
    p.git ? h('span', { class: 'meta' }, gitTexto(p.git)) : h('span', { class: 'meta' }, 'git ', naoReg()));
}

function contagens(d) {
  const s = d.saude;
  const sev = temMedicao(s) ? (s.resumo.P0 ?? 0) + (s.resumo.P1 ?? 0) : 0;
  return {
    agora: lista(d.atencao).length,
    workflows: lista(d.workflows).length,
    handoffs: lista(d.handoffs).length,
    arcs: lista(d.arcs?.abertos).length,
    saude: sev,
    fontes: lista(d.fontes).filter((f) => f.estado !== 'ok').length,
  };
}

function montarLateral() {
  const ul = $('#lateral ul');
  for (const v of VISTAS) {
    ul.append(h('li', null, h('a', { href: `#${v.id}`, 'data-vista': v.id }, h('span', null, v.rotulo), h('span', { class: 'contagem', 'data-contagem': v.id, hidden: true }))));
  }
}

function atualizarLateral() {
  const c = E.dados ? contagens(E.dados) : {};
  for (const a of document.querySelectorAll('#lateral a')) {
    const v = a.dataset.vista;
    if (v === UI.vista) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
    const n = c[v];
    const el = a.querySelector('.contagem');
    el.hidden = !n;
    el.textContent = n ? String(n) : '';
  }
}

function renderRodape() {
  const d = E.dados;
  const t = UI.tema;
  const ds = lista(d?.design_systems).find((x) => x.id === html.dataset.ds);
  const nomeDs = ds?.nome ?? (html.dataset.ds === 'cursor' ? 'DS cursor (Orison)' : 'Orison Design System');
  const versao = ds?.versao ?? null;
  const acento = html.dataset.ds === 'cursor' ? (ROT_ACENTO[html.dataset.accent] ?? html.dataset.accent) : null;
  const modo = html.dataset.theme === 'dark' ? 'escuro' : 'claro';
  substituir($('#rodape'),
    h('span', null, h('strong', null, 'Design system '), nomeDs, ' ', versao ? h('span', { class: 'num' }, versao) : h('span', { class: 'nao-reg' }, 'versão não registrada')),
    h('span', null, h('strong', null, 'Acento '), acento ?? 'não se aplica ao Orison'),
    h('span', null, h('strong', null, 'Tema '), `${modo} (modo ${(ROT_MODO[t.modo] ?? t.modo).toLowerCase()})`),
    d?.versao_coletor ? h('span', null, h('strong', null, 'Coletor '), h('span', { class: 'num' }, d.versao_coletor)) : null,
    UI.erroTema ? h('span', { class: 'aviso-texto' }, ico('alert'), ` ${UI.erroTema}`) : null);
}

const SUBTITULOS = {
  agora: (d) => `leitura de ${fmtData(d.gerado_em) ?? 'data não registrada'}`,
  workflows: (d) => `${lista(d.workflows).length} ${lista(d.workflows).length === 1 ? 'rodada' : 'rodadas'} · ${lista(d.cartoes).length} ${lista(d.cartoes).length === 1 ? 'cartão' : 'cartões'}`,
  handoffs: (d) => `${lista(d.handoffs).length} ${lista(d.handoffs).length === 1 ? 'despacho' : 'despachos'}`,
  arcs: (d) => `${lista(d.arcs?.abertos).length} abertos · ${lista(d.pieces).length} pieces`,
  saude: (d) => (temMedicao(d.saude) ? `medida em ${fmtData(d.saude.gerado_em)}` : 'sem medição'),
  fontes: (d) => `${lista(d.fontes).length} fontes`,
};

/* ───────────────────────── render, com preservação ───────────────────────── */

const RENDERIZADORES = {
  agora: renderAgora, workflows: renderWorkflows, handoffs: renderHandoffs, arcs: renderArcs, saude: renderSaude, fontes: renderFontes,
};

function renderVistaAtual() {
  const id = UI.vista;
  const nos = E.dados ? RENDERIZADORES[id]() : [semDados()];
  substituir($(`#corpo-${id}`), nos);
  $(`#sub-${id}`).textContent = E.dados ? (SUBTITULOS[id]?.(E.dados) ?? '') : '';
}

function temSelecao() {
  const sel = document.getSelection();
  if (!sel || sel.isCollapsed || !sel.rangeCount) return false;
  const no = sel.anchorNode;
  const pai = no?.nodeType === 1 ? no : no?.parentElement;
  return !!pai?.closest?.('.principal, .painel');
}

function centralizar(ol, alvo) {
  const li = alvo.closest('.etapa') ?? alvo;
  const r = li.getBoundingClientRect();
  const c = ol.getBoundingClientRect();
  ol.scrollLeft += (r.left - c.left) - (c.width - r.width) / 2;
}

function preservando(fn) {
  const ativo = document.activeElement;
  const chave = ativo && ativo !== document.body ? (ativo.closest?.('[data-foco]')?.getAttribute('data-foco') ?? null) : null;
  const y = window.scrollY;
  const pc = $('.painel-corpo');
  const py = pc ? pc.scrollTop : 0;
  const rolagens = new Map();
  document.querySelectorAll('[data-rolagem]').forEach((el) => rolagens.set(el.dataset.rolagem, el.scrollLeft));

  fn();

  for (const el of document.querySelectorAll('[data-rolagem]')) {
    const k = el.dataset.rolagem;
    const atual = el.querySelector('[aria-current="step"]');
    if (atual && UI.centrada.get(k) !== atual.dataset.foco && el.offsetParent !== null) {
      centralizar(el, atual);
      UI.centrada.set(k, atual.dataset.foco);
    } else if (rolagens.has(k)) {
      el.scrollLeft = rolagens.get(k);
    }
  }
  if (window.scrollY !== y) window.scrollTo({ top: y, behavior: 'instant' });
  const pc2 = $('.painel-corpo');
  if (pc2 && py) pc2.scrollTop = py;
  if (chave && ativo && !ativo.isConnected) {
    document.querySelector(`[data-foco="${CSS.escape(chave)}"]`)?.focus({ preventScroll: true });
  }
}

function renderizar(forcar = false) {
  if (!forcar && temSelecao()) {
    E.pendente = true; // texto selecionado: adia a reconstrução para não perdê-lo
    return;
  }
  E.pendente = false;
  preservando(() => {
    renderCabecalho();
    atualizarLateral();
    renderVistaAtual();
    renderPainel();
    renderRodape();
  });
  if (UI.rolarPara) {
    UI.rolarPara = false;
    const alvo = document.querySelector('[data-destaque="sim"]') ?? document.querySelector('[aria-expanded="true"][data-foco^="arc:"]');
    alvo?.scrollIntoView({ block: 'start', behavior: 'instant' });
  }
  atualizarAvisos();
  atualizarFrescor();
}

/* ───────────────────────── navegação entre vistas ───────────────────────── */

function vistaDoHash() {
  const v = location.hash.replace(/^#/, '').split('/')[0];
  return VISTAS.some((x) => x.id === v) ? v : 'agora';
}

function irParaVista(id) {
  if (location.hash === `#${id}`) mostrarVista(true);
  else location.hash = id;
}

function mostrarVista(foco) {
  UI.vista = vistaDoHash();
  UI.centrada.clear();
  for (const v of VISTAS) $(`#vista-${v.id}`).hidden = v.id !== UI.vista;
  document.title = `${VISTAS.find((v) => v.id === UI.vista).rotulo} · Elpis CC`;
  window.scrollTo({ top: 0, behavior: 'instant' });
  renderizar(true);
  if (foco) $(`#t-${UI.vista}`)?.focus({ preventScroll: true });
}

/* ───────────────────────── aviso de dados parados ───────────────────────── */

function estadoParado() {
  if (E.erro) return { chave: `erro:${E.erro.msg}:${E.dados?.gerado_em ?? ''}`, tipo: 'erro' };
  if (EXEMPLO || !E.dados) return null;
  if (Date.now() < E.graca) return null;
  const limite = 3 * (E.dados.intervalo_s ?? 5) * 1000;
  const gerado = Date.parse(E.dados.gerado_em);
  if (Number.isFinite(gerado) && agora() - gerado > limite) return { chave: `idade:${E.dados.gerado_em}`, tipo: 'idade' };
  return null;
}

function atualizarAvisos() {
  const p = estadoParado();
  const chave = p ? p.chave : '';
  if (chave === UI.avisoChave) return;
  UI.avisoChave = chave;
  const raiz = $('#avisos');
  if (!p) {
    raiz.replaceChildren();
    return;
  }
  const ultima = E.dados ? fmtData(E.dados.gerado_em) : null;
  const intervalo = E.dados?.intervalo_s ?? 5;
  const corpo = p.tipo === 'erro'
    ? `Não foi possível ler ${EXEMPLO ? 'exemplo.json' : '/api/estado'} (${E.erro.msg}). ${ultima ? `A tela mostra a leitura de ${ultima}.` : 'Ainda não há leitura anterior.'}`
    : `A última leitura foi gerada em ${ultima}, há mais de três intervalos (${3 * intervalo} s). O coletor ou o servidor pode ter parado.`;
  raiz.replaceChildren(h('div', { class: 'alerta' }, ico('alert'),
    h('div', null, h('span', { class: 'alerta-titulo' }, p.tipo === 'erro' ? 'Dados parados: falha ao buscar o estado' : 'Dados parados: leitura antiga demais'), corpo)));
}

function atualizarFrescor() {
  const el = $('#topo-frescor');
  const parado = estadoParado();
  let texto;
  if (!E.dados) texto = E.erro ? 'sem dados: falha ao buscar o estado' : 'aguardando dados';
  else if (EXEMPLO) texto = `exemplo estático · gerado em ${fmtData(E.dados.gerado_em)}`;
  else texto = `atualizado ${haQuanto(E.dados.gerado_em)}`;
  if (parado) texto += ' · dados parados';
  el.dataset.parado = parado || (!E.dados && E.erro) ? 'true' : 'false';
  el.replaceChildren(ico(el.dataset.parado === 'true' ? 'alert' : 'clock'), h('span', { class: 'num' }, texto));
}

/* ───────────────────────── relógio de 1 s ───────────────────────── */

function tick() {
  if (document.hidden) return;
  atualizarFrescor();
  atualizarAvisos();
  for (const el of document.querySelectorAll('[data-vivo]')) {
    const tipo = el.dataset.vivo;
    if (tipo === 'rel') {
      el.textContent = haQuanto(el.dataset.iso) ?? '';
    } else if (tipo === 'dur') {
      el.textContent = fmtDur((agora() - Number(el.dataset.t0)) / 1000) ?? '';
    } else if (tipo === 'reset') {
      el.textContent = textoReset(el.dataset.iso);
    } else if (tipo === 'medidor-tempo') {
      const seg = (agora() - Number(el.dataset.t0)) / 1000;
      const max = Number(el.dataset.max);
      const texto = `${fmtDur(seg)} de ${fmtDur(max)}`;
      const pct = Math.max(0, Math.min(100, (seg / max) * 100));
      const valor = el.querySelector('.medidor-valor');
      const b = el.querySelector('.barra');
      if (valor) valor.textContent = texto;
      if (b) {
        b.style.setProperty('--p', `${pct}%`);
        b.setAttribute('aria-valuenow', String(Math.round(pct)));
        b.setAttribute('aria-valuetext', texto);
      }
      if (pct >= 80 && !el.querySelector('.medidor-aviso')) el.append(avisoLimite());
    }
  }
}

/* ───────────────────────── temas ───────────────────────── */

const ROT_DS = { orison: 'Orison', cursor: 'Cursor' };
const ROT_ACENTO = { orange: 'Laranja', blue: 'Azul', green: 'Verde' };
const ROT_MODO = { light: 'Claro', dark: 'Escuro', system: 'Sistema' };
const DS_LINKS = [
  ['ds-fonts', 'styles/fonts.css'],
  ['ds-tokens', 'tokens/tokens.css'],
  ['ds-motion', 'tokens/motion-tokens.css'],
  ['ds-base', 'styles/base.css'],
];
const temChave = (o, k) => Object.prototype.hasOwnProperty.call(o, k);

function lerTemaSalvo() {
  try {
    const bruto = localStorage.getItem(CHAVE_TEMA);
    if (!bruto) return null;
    const o = JSON.parse(bruto);
    if (!o || typeof o !== 'object') return null;
    return {
      ds: temChave(ROT_DS, o.ds) ? o.ds : 'orison',
      acento: temChave(ROT_ACENTO, o.acento) ? o.acento : 'orange',
      modo: temChave(ROT_MODO, o.modo) ? o.modo : 'system',
    };
  } catch { return null; }
}

function guardarTema(t) {
  try { localStorage.setItem(CHAVE_TEMA, JSON.stringify({ ds: t.ds, acento: t.acento, modo: t.modo })); } catch { /* sem armazenamento: vale só na sessão */ }
}

const escuroDoSistema = () => !!window.matchMedia?.('(prefers-color-scheme: dark)').matches;
const modoResolvido = (modo) => (modo === 'system' ? (escuroDoSistema() ? 'dark' : 'light') : modo);

/* troca os quatro <link> do DS sem lampejo: os novos entram antes dos antigos
   (que seguem valendo) e a troca de data-ds acontece quando todos carregaram */
function trocarDS(ds) {
  return new Promise((resolve) => {
    const novos = DS_LINKS.map(([, rel]) => {
      const l = document.createElement('link');
      l.rel = 'stylesheet';
      l.href = `/ds/${ds}/${rel}`;
      return l;
    });
    const antigos = DS_LINKS.map(([id]) => document.getElementById(id));
    let pendentes = novos.length;
    let encerrado = false;
    const limite = setTimeout(() => concluir(false), 8000);
    function concluir(ok) {
      if (encerrado) return;
      encerrado = true;
      clearTimeout(limite);
      if (ok) {
        novos.forEach((l, i) => { antigos[i]?.remove(); l.id = DS_LINKS[i][0]; });
      } else {
        novos.forEach((l) => l.remove());
      }
      resolve(ok);
    }
    novos.forEach((l, i) => {
      l.addEventListener('load', () => { pendentes -= 1; if (pendentes === 0) concluir(true); });
      l.addEventListener('error', () => concluir(false));
      if (antigos[i]) antigos[i].before(l); else document.head.append(l);
    });
  });
}

const cacheMarca = new Map();

async function carregarMarca(ds) {
  const alvo = $('#marca-simbolo');
  try {
    if (!cacheMarca.has(ds)) {
      const url = ds === 'cursor' ? '/ds/cursor/assets/mark.svg' : '/ds/orison/assets/symbol.svg';
      const id = ds === 'cursor' ? 'orison-symbol-small' : 'symbol-small';
      const r = await fetch(url);
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      const doc = new DOMParser().parseFromString(await r.text(), 'image/svg+xml');
      const sym = doc.querySelector(`#${id}`) ?? doc.querySelector('symbol');
      if (!sym) throw new Error('símbolo ausente');
      const svg = document.createElementNS(NS_SVG, 'svg');
      svg.setAttribute('viewBox', sym.getAttribute('viewBox') ?? '0 0 120 120');
      svg.setAttribute('aria-hidden', 'true');
      svg.setAttribute('focusable', 'false');
      svg.setAttribute('class', 'marca-simbolo-svg');
      svg.setAttribute('width', '28');
      svg.setAttribute('height', '28');
      for (const f of sym.children) svg.append(document.importNode(f, true));
      cacheMarca.set(ds, svg);
    }
    if (html.dataset.ds === ds) alvo.replaceChildren(cacheMarca.get(ds).cloneNode(true));
  } catch {
    alvo.replaceChildren(); // sem o símbolo, fica o nome
  }
}

async function aplicarTema(t) {
  if (t.ds !== html.dataset.ds) {
    const ok = await trocarDS(t.ds);
    if (!ok) {
      UI.erroTema = `Não foi possível carregar o design system ${ROT_DS[t.ds]}; o anterior continua ativo.`;
      UI.tema = { ...UI.tema, ds: html.dataset.ds };
      guardarTema(UI.tema);
      sincronizarControles();
      renderRodape();
      return;
    }
    UI.erroTema = null;
  }
  html.dataset.ds = t.ds;
  html.dataset.theme = modoResolvido(t.modo);
  if (t.ds === 'cursor') html.dataset.accent = t.acento; else html.removeAttribute('data-accent');
  carregarMarca(t.ds);
  sincronizarControles();
  renderRodape();
}

function pedirTema(t) {
  UI.tema = t;
  sincronizarControles();
  UI.fila = UI.fila.then(() => aplicarTema(t)).catch(() => {});
  return UI.fila;
}

function escolher(grupo, valor) {
  const t = { ...UI.tema };
  if (grupo === 'ds') t.ds = valor;
  else if (grupo === 'acento') t.acento = valor;
  else t.modo = valor;
  UI.temaSalvo = true;
  guardarTema(t);
  pedirTema(t);
}

function teclasRadio(e) {
  const teclas = ['ArrowRight', 'ArrowDown', 'ArrowLeft', 'ArrowUp', 'Home', 'End'];
  if (!teclas.includes(e.key)) return;
  const g = e.currentTarget;
  if (g.getAttribute('aria-disabled') === 'true') return;
  const bs = [...g.querySelectorAll('[role="radio"]')].filter((b) => !b.disabled);
  if (!bs.length) return;
  let i = bs.findIndex((b) => b.getAttribute('aria-checked') === 'true');
  if (i < 0) i = 0;
  if (e.key === 'ArrowRight' || e.key === 'ArrowDown') i = (i + 1) % bs.length;
  else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') i = (i - 1 + bs.length) % bs.length;
  else if (e.key === 'Home') i = 0;
  else i = bs.length - 1;
  e.preventDefault();
  bs[i].focus();
  bs[i].click();
}

function montarControlesTema() {
  const grupo = (id, rotulo, opcoes, comPonto) => {
    const g = h('div', { class: 'segmentado', role: 'radiogroup', 'aria-label': rotulo, 'data-grupo': id });
    for (const [valor, texto] of opcoes) {
      const b = h('button', { type: 'button', class: 'segmento', role: 'radio', 'aria-checked': 'false', 'data-valor': valor },
        comPonto ? h('span', { class: 'ponto-acento', 'data-accent': valor, 'aria-hidden': 'true' }) : null, texto);
      b.addEventListener('click', () => escolher(id, valor));
      g.append(b);
    }
    g.addEventListener('keydown', teclasRadio);
    return g;
  };
  $('#topo-temas').append(
    grupo('ds', 'Design system', Object.entries(ROT_DS), false),
    grupo('acento', 'Acento (só no Cursor)', Object.entries(ROT_ACENTO), true),
    grupo('modo', 'Modo', Object.entries(ROT_MODO), false));
  sincronizarControles();
}

function sincronizarControles() {
  const t = UI.tema;
  const marcar = (id, valor, desativado) => {
    const g = $(`[data-grupo="${id}"]`);
    if (!g) return;
    g.setAttribute('aria-disabled', desativado ? 'true' : 'false');
    if (id === 'acento') g.title = desativado ? 'Acento disponível só com o Cursor' : '';
    for (const b of g.querySelectorAll('[role="radio"]')) {
      const on = b.dataset.valor === valor;
      b.setAttribute('aria-checked', String(on));
      b.disabled = !!desativado;
      b.tabIndex = on ? 0 : -1;
    }
  };
  marcar('ds', t.ds, false);
  marcar('acento', t.acento, t.ds !== 'cursor');
  marcar('modo', t.modo, false);
}

/* sem escolha salva, vale o tema padrão do estado, com modo Sistema */
function seguirTemaPadrao(d) {
  if (UI.temaSalvo || !d.tema_padrao) return;
  const tp = d.tema_padrao;
  const alvo = {
    ds: temChave(ROT_DS, tp.ds) ? tp.ds : 'orison',
    acento: temChave(ROT_ACENTO, tp.acento) ? tp.acento : 'orange',
    modo: 'system',
  };
  const a = UI.tema;
  if (alvo.ds !== a.ds || alvo.acento !== a.acento || alvo.modo !== a.modo) pedirTema(alvo);
}

/* ───────────────────────── busca e ciclo de atualização ───────────────────────── */

function assinar(d) {
  return JSON.stringify(d, function (k, v) {
    if (this === d && k === 'gerado_em') return undefined;
    if (k === 'lido_em' && this && 'caminho' in this && 'estado' in this) return undefined; // fonte: lida a cada ciclo
    if (k === 'segundos' && this.estado === 'rodando') return undefined; // anda no relógio de 1 s
    if (k === 'duracao_s' && (this.aberto === true || this.status === 'rodando')) return undefined;
    return v;
  });
}

function receber(d) {
  const primeira = E.dados == null;
  if (EXEMPLO && primeira) {
    const g = Date.parse(d.gerado_em);
    E.desvio = Number.isFinite(g) ? g - Date.now() : 0;
  }
  E.erro = null;
  const assin = assinar(d);
  const mudou = assin !== E.assinatura;
  E.dados = d;
  E.assinatura = assin;
  IX = {
    handoffs: new Map(lista(d.handoffs).map((x) => [x.id, x])),
    pieces: new Map(lista(d.pieces).map((x) => [x.id, x])),
  };
  seguirTemaPadrao(d);
  if (mudou || primeira || E.pendente) {
    renderizar();
  } else {
    // dados iguais: só os carimbos de leitura das fontes andam
    for (const el of document.querySelectorAll('[data-fonte-lido]')) {
      const f = fonte(el.dataset.fonteLido);
      const dt = paraData(f?.lido_em);
      if (dt) el.dataset.iso = dt.toISOString();
    }
  }
}

async function buscar() {
  if (E.buscando) return;
  E.buscando = true;
  const ctl = new AbortController();
  const limite = setTimeout(() => ctl.abort(), 10000);
  try {
    const r = await fetch(EXEMPLO ? 'exemplo.json' : '/api/estado', { cache: 'no-store', signal: ctl.signal, headers: { Accept: 'application/json' } });
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    const d = await r.json();
    if (!d || d.formato !== 'elpis-cc-v1') throw new Error('formato inesperado: esperado elpis-cc-v1');
    receber(d);
  } catch (e) {
    E.erro = { msg: e?.name === 'AbortError' ? 'tempo esgotado' : String(e?.message ?? e) };
    if (E.dados) renderizar(); else renderizar(true);
  } finally {
    clearTimeout(limite);
    E.buscando = false;
    agendar();
  }
}

function agendar() {
  clearTimeout(E.timer);
  if (EXEMPLO || document.hidden) return;
  const s = Math.max(1, Number(E.dados?.intervalo_s) || 5);
  E.timer = setTimeout(buscar, s * 1000);
}

/* ───────────────────────── eventos e partida ───────────────────────── */

function ligarEventos() {
  window.addEventListener('hashchange', () => mostrarVista(true));

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && UI.painel && !e.defaultPrevented) {
      e.preventDefault();
      fecharPainel();
    }
  });

  document.addEventListener('visibilitychange', () => {
    if (document.hidden) {
      clearTimeout(E.timer);
    } else {
      E.graca = Date.now() + 4000;
      buscar();
    }
  });

  document.addEventListener('selectionchange', () => {
    if (E.pendente && !temSelecao()) renderizar();
  });

  window.matchMedia?.('(prefers-color-scheme: dark)').addEventListener('change', () => {
    if (UI.tema.modo === 'system') pedirTema({ ...UI.tema });
  });

  window.addEventListener('storage', (e) => {
    if (e.key !== CHAVE_TEMA) return;
    const t = lerTemaSalvo();
    if (t) { UI.temaSalvo = true; pedirTema(t); }
  });
}

async function iniciar() {
  $('#faixa-exemplo').hidden = !EXEMPLO;
  for (const v of VISTAS) $(`#t-${v.id}`).setAttribute('tabindex', '-1');
  $('#principal').setAttribute('tabindex', '-1');

  const salvo = lerTemaSalvo();
  UI.temaSalvo = !!salvo;
  UI.tema = salvo ?? { ds: 'orison', acento: 'orange', modo: 'system' };

  montarControlesTema();
  montarLateral();
  ligarEventos();
  UI.vista = vistaDoHash();
  mostrarVista(false);

  const tema = pedirTema(UI.tema);
  const primeira = buscar();
  await Promise.race([Promise.allSettled([tema, primeira]), new Promise((r) => setTimeout(r, 1500))]);
  html.setAttribute('data-pronto', '');
  setInterval(tick, 1000);
}

iniciar();
