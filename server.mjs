import http from 'node:http';
import { createHash, timingSafeEqual } from 'node:crypto';
import { readFileSync, mkdirSync } from 'node:fs';
import { isIP } from 'node:net';
import { resolve, dirname } from 'node:path';
import { DatabaseSync } from 'node:sqlite';
import { renderLegal, renderAdmin, escapeHtml } from './views.mjs';
import { serviceCatalog } from './service-catalog.mjs';

const services = Object.freeze({
  reg: 'Регистрация ООО и ИП',
  acc: 'Бухгалтерское обслуживание',
  hr: 'Кадровое обслуживание',
  management: 'Управленческий учёт',
  restore: 'Восстановление бухучёта',
  other: 'Другая задача',
});
const port = Number(process.env.PORT ?? 3000);
const publicUrl = new URL(process.env.PUBLIC_ORIGIN ?? `http://localhost:${port}`);
const origin = publicUrl.origin;
const production = process.env.NODE_ENV === 'production';
const setting = process.env.LEADS_ENABLED?.trim();
const leadsEnabled = setting === undefined ? !production : setting === 'true';
const address = process.env.OPERATOR_ADDRESS?.trim() ?? '';
const email = process.env.PRIVACY_EMAIL?.trim() ?? '';
const password = process.env.ADMIN_PASSWORD ?? '';
const retentionDays = Number(process.env.RETENTION_DAYS ?? 90);
const version = `2026-12-11.1-r${retentionDays}`;
const sources = new Set(['yandex', 'vk', 'max', 'direct', 'other']);
const directMax = process.env.MAX_CHAT_URL?.trim() ?? '';
if (setting !== undefined && !['true', 'false'].includes(setting)) {
  throw new Error('LEADS_ENABLED must be true or false');
}
if (!['http:', 'https:'].includes(publicUrl.protocol) || publicUrl.href !== origin + '/') {
  throw new Error('PUBLIC_ORIGIN must be an HTTP(S) origin without a path, credentials, query or fragment');
}
if (!Number.isInteger(retentionDays) || retentionDays < 1 || retentionDays > 3650) {
  throw new Error('RETENTION_DAYS must be between 1 and 3650');
}
if (directMax && !/^https:\/\/max\.ru\/[a-zA-Z0-9_/-]+$/.test(directMax)) {
  throw new Error('MAX_CHAT_URL must be an HTTPS max.ru chat link');
}
if (production && (publicUrl.protocol !== 'https:' || !address || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email))) {
  throw new Error('Production requires HTTPS PUBLIC_ORIGIN, OPERATOR_ADDRESS and PRIVACY_EMAIL');
}
if (production && process.env.SITE_DOMAIN && process.env.SITE_DOMAIN.toLowerCase() !== publicUrl.host) {
  throw new Error('SITE_DOMAIN and PUBLIC_ORIGIN must use the same host');
}
if (production && (leadsEnabled || password) && password.length < 24) {
  throw new Error('Production with lead intake or staff access requires an ADMIN_PASSWORD of at least 24 characters');
}

process.umask(0o077);
const dbPath = resolve(process.env.LEADS_DB ?? 'data/leads.sqlite');
mkdirSync(dirname(dbPath), { recursive: true, mode: 0o700 });
const db = new DatabaseSync(dbPath);
db.exec(`
  PRAGMA busy_timeout = 5000;
  PRAGMA journal_mode = WAL;
  PRAGMA secure_delete = ON;
  CREATE TABLE IF NOT EXISTS leads (
    id TEXT PRIMARY KEY,
    received_at INTEGER NOT NULL,
    name TEXT NOT NULL,
    phone TEXT NOT NULL,
    service TEXT NOT NULL,
    message TEXT NOT NULL,
    consent_version TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'new' CHECK (status IN ('new', 'processed'))
  ) STRICT;
  CREATE INDEX IF NOT EXISTS leads_received ON leads(received_at);
  CREATE TABLE IF NOT EXISTS activity (
    day TEXT NOT NULL,
    source TEXT NOT NULL,
    event TEXT NOT NULL,
    count INTEGER NOT NULL,
    PRIMARY KEY (day, source, event)
  ) STRICT;
`);
const insert = db.prepare(`
  INSERT INTO leads (id, received_at, name, phone, service, message, consent_version)
  VALUES (?, ?, ?, ?, ?, ?, ?) ON CONFLICT(id) DO NOTHING
`);
const find = db.prepare('SELECT * FROM leads WHERE id = ?');
const leadFilter = "WHERE (? = '' OR status = ?) AND (? = '' OR service = ?)";
const list = db.prepare(`SELECT * FROM leads ${leadFilter} ORDER BY received_at DESC, id LIMIT 50 OFFSET ?`);
const total = db.prepare(`SELECT count(*) AS count FROM leads ${leadFilter}`);
const newLeadCount = db.prepare("SELECT count(*) AS count FROM leads WHERE status = 'new'");
const checkDatabase = db.prepare('SELECT id FROM leads LIMIT 1');
const updateStatus = db.prepare('UPDATE leads SET status = ? WHERE id = ?');
const remove = db.prepare('DELETE FROM leads WHERE id = ?');
const recordActivity = db.prepare(`
  INSERT INTO activity VALUES (?, ?, ?, 1)
  ON CONFLICT(day, source, event) DO UPDATE SET count = count + 1
`);
const activitySummary = db.prepare(`
  SELECT source, event, sum(count) AS count FROM activity WHERE day >= ?
  GROUP BY source, event ORDER BY source, event
`);
const purgeActivity = db.prepare('DELETE FROM activity WHERE day < ?');
const dayAgo = days => new Date(Date.now() - days * 86400000).toISOString().slice(0, 10);
const sourceOf = input => sources.has(input) ? input : 'other';
const purge = db.prepare('DELETE FROM leads WHERE received_at <= ?');
function purgeExpired() {
  purgeActivity.run(dayAgo(89));
  const cutoff = Date.now() - retentionDays * 86400000;
  if (purge.run(cutoff).changes) db.exec('PRAGMA wal_checkpoint(TRUNCATE)');
}
purgeExpired();
setInterval(() => {
  try {
    purgeExpired();
  } catch {
    console.error('Lead retention task failed');
  }
}, 3600000).unref();

const read = name => readFileSync(new URL(name, import.meta.url), 'utf8');
// The server supplies its own CSP after rendering, including same-origin form submission.
const publicDocument = name => read(name)
  .replace('<meta name="referrer" content="no-referrer">', '')
  .replace(/<meta http-equiv="Content-Security-Policy" content="[^"]*">/, '')
  .replaceAll('https://stathamricher-creator.github.io/buh-innovacia/', () => origin + '/');
const sitemap = publicDocument('./sitemap.xml');
const servicePages = new Map(serviceCatalog.map(({slug}) => ['/' + slug, publicDocument('./' + slug)]));
const site = publicDocument('./index.html')
  .replaceAll('__CONSENT_VERSION__', version)
  .replace('<form hidden id="leadForm"', () => leadsEnabled
    ? '<form hidden data-enabled id="leadForm"'
    : '<form hidden id="leadForm"')
  .replace('<!-- MAX_CHAT_LINK -->', () => directMax
    ? `<a class="btn btn-secondary" href="${escapeHtml(directMax)}">Написать в MAX</a>`
    : '')
  .replace('<!-- MAX_CONTACT_LINK -->', () => directMax
    ? `<a class="btn btn-secondary" href="${escapeHtml(directMax)}">Написать в MAX</a>`
    : '');
const staticTypes = new Map([
  ['/media/frames.webp', 'image/webp'], ['/media/frames-dark.webp', 'image/webp'],
  ['/media/report.webp', 'image/webp'],
  ['/media/report.mp4', 'video/mp4'], ['/media/report.webm', 'video/webm'],
  ['/media/report-dark.mp4', 'video/mp4'], ['/media/report-dark.webm', 'video/webm'],
  ['/scroll-trigger.js', 'text/javascript; charset=utf-8'],
  ['/gsap.js', 'text/javascript; charset=utf-8'],
  ['/folio.js', 'text/javascript; charset=utf-8'],
  ['/interface.js', 'text/javascript; charset=utf-8'],
  ['/theme.js', 'text/javascript; charset=utf-8'],
  ['/attribution.js', 'text/javascript; charset=utf-8'],
  ['/chooser.js', 'text/javascript; charset=utf-8'],
  ['/site.js', 'text/javascript; charset=utf-8'],
  ['/main.css', 'text/css; charset=utf-8'],
  ['/pages.css', 'text/css; charset=utf-8'],
  ['/service-page.css', 'text/css; charset=utf-8'],
  ['/media/oi31-finance-cashflow-640-final.webp', 'image/webp'],
  ['/media/oi31-finance-cashflow-640-motion.webp', 'image/webp'],
  ['/media/oi31-finance-cashflow-840-final.webp', 'image/webp'],
  ['/media/oi31-finance-cashflow-840-motion.webp', 'image/webp'],
  ['/media/oi31-finance-documents-1280-final.webp', 'image/webp'],
  ['/media/oi31-finance-documents-1280-motion.webp', 'image/webp'],
  ['/media/oi31-finance-documents-640-final.webp', 'image/webp'],
  ['/media/oi31-finance-documents-640-motion.webp', 'image/webp'],
  ['/media/oi31-finance-finale-640-final.webp', 'image/webp'],
  ['/media/oi31-finance-finale-640-motion.webp', 'image/webp'],
  ['/media/oi31-finance-finale-880-final.webp', 'image/webp'],
  ['/media/oi31-finance-finale-880-motion.webp', 'image/webp'],
  ['/media/oi3-finance-documents-384.webp', 'image/webp'],
  ['/media/oi3-finance-documents-640.webp', 'image/webp'],
  ['/media/oi3-finance-documents-960.webp', 'image/webp'],
  ['/media/oi3-finance-cashflow-320.webp', 'image/webp'],
  ['/media/oi3-finance-cashflow-480.webp', 'image/webp'],
  ['/media/oi3-finance-cashflow-640.webp', 'image/webp'],
  ['/media/oi3-finance-finale-320.webp', 'image/webp'],
  ['/media/oi3-finance-finale-480.webp', 'image/webp'],
  ['/media/oi3-finance-finale-640.webp', 'image/webp'],
  ['/media/oi3-finance-lens.webp', 'image/webp'],
  ['/media/oi3-finance-documents.webp', 'image/webp'],
  ['/media/oi3-finance-cashflow.webp', 'image/webp'],
  ['/media/oi3-finance-finale.webp', 'image/webp'],
  ['/media/oi3-finance-route.webp', 'image/webp'],
  ['/media/oi31-acc-auto-light.webp', 'image/webp'],
  ['/media/oi31-acc-auto-dark.webp', 'image/webp'],
  ['/media/oi31-hr-auto-light.webp', 'image/webp'],
  ['/media/oi31-hr-auto-dark.webp', 'image/webp'],
  ['/media/oi31-restore-auto-light.webp', 'image/webp'],
  ['/media/oi31-restore-auto-dark.webp', 'image/webp'],
  ['/media/oi31-reg-auto-light.webp', 'image/webp'],
  ['/media/oi31-reg-auto-dark.webp', 'image/webp'],
  ['/media/oi31-acc-390-light.mp4', 'video/mp4'],
  ['/media/oi31-acc-390-dark.mp4', 'video/mp4'],
  ['/media/oi31-acc-1440-light.mp4', 'video/mp4'],
  ['/media/oi31-acc-1440-dark.mp4', 'video/mp4'],
  ['/media/oi31-acc-poster.webp', 'image/webp'],
  ['/media/oi31-hr-390-light.mp4', 'video/mp4'],
  ['/media/oi31-hr-390-dark.mp4', 'video/mp4'],
  ['/media/oi31-hr-1440-light.mp4', 'video/mp4'],
  ['/media/oi31-hr-1440-dark.mp4', 'video/mp4'],
  ['/media/oi31-hr-poster.webp', 'image/webp'],
  ['/media/oi31-restore-390-light.mp4', 'video/mp4'],
  ['/media/oi31-restore-390-dark.mp4', 'video/mp4'],
  ['/media/oi31-restore-1440-light.mp4', 'video/mp4'],
  ['/media/oi31-restore-1440-dark.mp4', 'video/mp4'],
  ['/media/oi31-restore-poster.webp', 'image/webp'],
  ['/media/oi31-reg-390-light.mp4', 'video/mp4'],
  ['/media/oi31-reg-390-dark.mp4', 'video/mp4'],
  ['/media/oi31-reg-1440-light.mp4', 'video/mp4'],
  ['/media/oi31-reg-1440-dark.mp4', 'video/mp4'],
  ['/media/oi31-reg-poster.webp', 'image/webp'],
  ['/media/oi3-acc-384.webp', 'image/webp'],
  ['/media/oi3-acc-896.webp', 'image/webp'],
  ['/media/oi3-hr-384.webp', 'image/webp'],
  ['/media/oi3-hr-896.webp', 'image/webp'],
  ['/media/oi3-management-384-q92.webp', 'image/webp'],
  ['/media/oi3-management-384-poster.webp', 'image/webp'],
  ['/media/oi3-management-640-q92.webp', 'image/webp'],
  ['/media/oi3-management-896-q86.webp', 'image/webp'],
  ['/media/oi3-management-896-poster.webp', 'image/webp'],
  ['/media/oi3-management-384.webp', 'image/webp'],
  ['/media/oi3-management-896.webp', 'image/webp'],
  ['/media/oi3-restore-384.webp', 'image/webp'],
  ['/media/oi3-restore-896.webp', 'image/webp'],
  ['/media/oi3-reg-384.webp', 'image/webp'],
  ['/media/oi3-reg-896.webp', 'image/webp'],
  ['/media/oi3-hero-v8-640.webp', 'image/webp'],
  ['/media/oi3-hero-v8-640-poster.webp', 'image/webp'],
  ['/media/oi3-hero-v8-896.webp', 'image/webp'],
  ['/media/oi3-hero-v8-896-poster.webp', 'image/webp'],
  ['/media/oi3-hero-v8-1024.webp', 'image/webp'],
  ['/media/oi3-hero-v8-1024-poster.webp', 'image/webp'],
  ['/media/oi3-hero-640.webp', 'image/webp'],
  ['/media/oi3-hero-1200.webp', 'image/webp'],
  ['/media/retina-acc.webp', 'image/webp'],
  ['/media/retina-hr.webp', 'image/webp'],
  ['/media/retina-management.webp', 'image/webp'],
  ['/media/retina-restore.webp', 'image/webp'],
  ['/media/retina-reg.webp', 'image/webp'],
  ['/media/prism-acc.webp', 'image/webp'],
  ['/media/prism-hero.webp', 'image/webp'],
  ['/media/prism-hr.webp', 'image/webp'],
  ['/media/prism-management.webp', 'image/webp'],
  ['/media/prism-motion.webp', 'image/webp'],
  ['/media/prism-reg.webp', 'image/webp'],
  ['/media/prism-restore.webp', 'image/webp'],
  ['/media/prism-seal.webp', 'image/webp'],
  ['/media/prism-tabs.webp', 'image/webp'],
  ['/media/studio-board.webp', 'image/webp'],
  ['/media/studio-dates.webp', 'image/webp'],
  ['/media/studio-turn.webp', 'image/webp'],
  ['/media/bars-small.webp', 'image/webp'],
  ['/media/trend-small.webp', 'image/webp'],
  ['/media/ruble-small.webp', 'image/webp'],
  ['/media/check-small.webp', 'image/webp'],
  ['/media/loupe-small.webp', 'image/webp'],
  ['/media/acc-small.webp', 'image/webp'],
  ['/media/hr-small.webp', 'image/webp'],
  ['/media/management-small.webp', 'image/webp'],
  ['/media/restore-small.webp', 'image/webp'],
  ['/media/reg-small.webp', 'image/webp'],
  ['/media/bars.webp', 'image/webp'],
  ['/media/trend.webp', 'image/webp'],
  ['/media/ruble.webp', 'image/webp'],
  ['/media/check.webp', 'image/webp'],
  ['/media/emblem.webp', 'image/webp'],
  ['/media/loupe.webp', 'image/webp'],
  ['/media/crystal.webp', 'image/webp'],
  ['/media/orbit.webp', 'image/webp'],
  ['/media/badge.webp', 'image/webp'],
  ['/media/turn.webp', 'image/webp'],
  ['/media/ledger.webp', 'image/webp'],
  ['/media/ledger-sm.webp', 'image/webp'],
  ['/media/folder.webp', 'image/webp'],
  ['/media/seal.webp', 'image/webp'],
  ['/media/seal-sm.webp', 'image/webp'],
  ['/media/pen.webp', 'image/webp'],
  ['/media/pen-sm.webp', 'image/webp'],
  ['/media/reg.webp', 'image/webp'],
  ['/media/acc.webp', 'image/webp'],
  ['/media/hr.webp', 'image/webp'],
  ['/media/management.webp', 'image/webp'],
  ['/media/restore.webp', 'image/webp'],
  ['/media/ledger-italic.woff2', 'font/woff2'],
  ['/media/ledger-OFL.txt', 'text/plain; charset=utf-8'],
  ['/media/logo.webp', 'image/webp'],
  ['/media/apple-touch-icon.png', 'image/png'],
  ['/media/max-qr.svg', 'image/svg+xml'],
  ['/media/icon.png', 'image/png'],
  ['/media/cover.jpg', 'image/jpeg'],
  ['/media/golos-text-cyrillic-wght-normal.woff2', 'font/woff2'],
  ['/media/golos-text-latin-wght-normal.woff2', 'font/woff2'],
  ['/media/golos-OFL.txt', 'text/plain; charset=utf-8'],
]);
const staticAssets = new Map([...staticTypes].map(([path, type]) => {
  const content = readFileSync(new URL('.' + path, import.meta.url));
  const tag = `W/"${createHash('sha256').update(content).digest('hex')}"`;
  return [path, { content, type, tag }];
}));
const legalConfig = { address, email, retentionDays, version, production, leadsEnabled };
const securityHeaders = {
  'X-Content-Type-Options': 'nosniff',
  'X-Frame-Options': 'DENY',
  'Referrer-Policy': 'same-origin',
  'Cross-Origin-Opener-Policy': 'same-origin',
  'Cross-Origin-Resource-Policy': 'same-origin',
  'X-DNS-Prefetch-Control': 'off',
  'Permissions-Policy': 'camera=(), microphone=(), geolocation=()',
  ...(production ? { 'Strict-Transport-Security': 'max-age=31536000' } : {}),
};

function pagePolicy(content) {
  // Preserve the theme bootstrap and structured data without authorizing arbitrary inline scripts.
  const hashes = [...content.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/gi)]
    .map(([, code]) => code && `'sha256-${createHash('sha256').update(code.replace(/\r\n?/g, '\n')).digest('base64')}'`)
    .filter(Boolean);
  const styles = [...content.matchAll(/<style\b[^>]*>([\s\S]*?)<\/style>/gi)]
    .map(([, code]) => "'sha256-" + createHash('sha256').update(code.replace(/\r\n?/g, '\n')).digest('base64') + "'");
  return [
    "default-src 'none'", "worker-src 'none'", "script-src-attr 'none'", "style-src-attr 'none'", "base-uri 'none'", "object-src 'none'", "frame-src 'none'", "frame-ancestors 'none'",
    ...(content.includes('<video ') ? ["media-src 'self'"] : []),
    "form-action 'self'", "connect-src 'self'", "img-src 'self' data:", "font-src 'self'", ["style-src 'self'", ...styles].join(' '),
    ["script-src 'self'", ...hashes].join(' '),
  ].join('; ');
}

function send(res, status, content, type = 'text/html; charset=utf-8', headers = {}) {
  res.writeHead(status, {
    'Content-Type': type,
    ...securityHeaders,
    ...(type.startsWith('text/html') ? { 'Content-Security-Policy': pagePolicy(content) } : {}),
    'Cache-Control': 'no-store',
    ...headers,
  });
  res.end(content);
}
function json(res, status, data, headers) {
  send(res, status, JSON.stringify(data), 'application/json; charset=utf-8', headers);
}

class RequestError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}
const bodyLimit = 8192;
const utf8 = new TextDecoder('utf-8', { fatal: true });
async function readJson(req) {
  if (Number(req.headers['content-length']) > bodyLimit) {
    throw new RequestError(413, 'Слишком большой запрос.');
  }
  let size = 0;
  const chunks = [];
  // Finish reading small invalid requests so the client can receive the error response.
  for await (const chunk of req.iterator({ destroyOnReturn: false })) {
    size += chunk.length;
    if (size > bodyLimit) throw new RequestError(413, 'Слишком большой запрос.');
    chunks.push(chunk);
  }
  try {
    const value = JSON.parse(utf8.decode(Buffer.concat(chunks)));
    if (!value || Array.isArray(value) || typeof value !== 'object') throw new Error();
    return value;
  } catch {
    throw new RequestError(400, 'Не удалось прочитать данные заявки.');
  }
}
const idPattern = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
function validate(input) {
  const clean = key => typeof input[key] === 'string' ? input[key].trim() : '';
  const id = clean('id');
  const name = clean('name');
  const phone = clean('phone');
  const digits = phone.replace(/\D/g, '');
  const service = clean('service');
  const message = clean('message');
  if (!idPattern.test(id)) throw new RequestError(400, 'Обновите страницу и повторите отправку.');
  if (!name || name.length > 100) throw new RequestError(422, 'Введите имя длиной до 100 символов.');
  if (phone.length > 30 || !/^\+?[\d\s().-]+$/.test(phone) || digits.length < 10 || digits.length > 15) {
    throw new RequestError(422, 'Введите телефон из 10–15 цифр.');
  }
  if (!Object.hasOwn(services, service) || message.length > 1000) {
    throw new RequestError(422, 'Проверьте услугу и описание задачи.');
  }
  if (input.consent !== true || input.consentVersion !== version) {
    throw new RequestError(422, 'Подтвердите согласие актуальной версии. При необходимости обновите страницу.');
  }
  return { id, name, phone, service, message };
}
function requireOrigin(req) {
  if (req.headers.origin !== origin) throw new RequestError(403, 'Запрос разрешён только с сайта компании.');
}
const limits = { lead: new Map(), activity: new Map(), admin: new Map() };
function limit(req, scope, count) {
  const now = Date.now();
  // Caddy overwrites this single address. Only the proxy can reach the Node listener in Compose.
  const proxyIp = req.headers['x-real-ip'];
  const ip = production && typeof proxyIp === 'string' && isIP(proxyIp) ? proxyIp : req.socket.remoteAddress;
  const entries = limits[scope];
  if (entries.size >= 4096) {
    for (const [key, value] of entries) if (value.until <= now) entries.delete(key);
    if (entries.size >= 4096 && !entries.has(ip)) throw new RequestError(429, 'Повторите попытку позже.');
  }
  let entry = entries.get(ip);
  if (!entry || entry.until <= now) {
    entry = { count: 0, until: now + 600000 };
    entries.set(ip, entry);
  }
  if (++entry.count > count) throw new RequestError(429, 'Слишком много попыток. Попробуйте через несколько минут.');
}
const hash = value => createHash('sha256').update(value).digest();
const staffSecret = hash(`admin:${password}`);
const staffHeaders = { 'Referrer-Policy': 'no-referrer', 'X-Robots-Tag': 'noindex, nofollow' };
function isAdmin(req) {
  const header = req.headers.authorization ?? '';
  return Boolean(password) && header.startsWith('Basic ')
    && timingSafeEqual(hash(Buffer.from(header.slice(6), 'base64')), staffSecret);
}

const server = http.createServer({ requestTimeout: 15000, headersTimeout: 10000, connectionsCheckingInterval: 1000 }, async (req, res) => {
  try {
    const url = new URL(req.url, origin);
    const path = url.pathname;
    if (req.method === 'GET' || req.method === 'HEAD') {
      const asset = staticAssets.get(path);
      if (asset) {
        const headers = { 'Cache-Control': 'public, max-age=3600', ETag: asset.tag };
        const matching = req.headers['if-none-match']?.split(',').some(value => {
          const tag = value.trim().replace(/^W\//, '');
          return tag === '*' || tag === asset.tag.slice(2);
        });
        if (matching) return send(res, 304, undefined, asset.type, headers);
        // Safari probes the first two bytes before requesting a video stream.
        if (asset.type.startsWith('video/')) {
          headers['Accept-Ranges'] = 'bytes';
          const range = req.method === 'GET' && !req.headers['if-range'] &&
            req.headers.range?.match(/^bytes=(\d*)-(\d*)$/i);
          if (range && (range[1] || range[2])) {
            const size = asset.content.length;
            const start = range[1] ? Number(range[1]) : Math.max(0, size - Number(range[2]));
            const end = range[1] && range[2] ? Math.min(Number(range[2]), size - 1) : size - 1;
            if (start > end) {
              headers['Content-Range'] = 'bytes */' + size;
              return send(res, 416, undefined, asset.type, headers);
            }
            headers['Content-Range'] = `bytes ${start}-${end}/${size}`;
            headers['Content-Length'] = end - start + 1;
            return send(res, 206, asset.content.subarray(start, end + 1), asset.type, headers);
          }
        }
        headers['Content-Length'] = asset.content.length;
        return send(res, 200, req.method === 'HEAD' ? undefined : asset.content, asset.type, headers);
      }
    }
    if (req.method === 'GET' || req.method === 'HEAD') {
      if (path === '/' || path === '/index.html') return send(res, 200, site);
      if (path === '/sitemap.xml') return send(res, 200, sitemap, 'application/xml; charset=utf-8');
      if (servicePages.has(path)) return send(res, 200, servicePages.get(path));
      if (['/privacy', '/privacy.html', '/consent', '/consent.html'].includes(path)) {
        return send(res, 200, renderLegal(path.replace(/\.html$/, ''), legalConfig));
      }
      if (path === '/robots.txt') return send(res, 200, `User-agent: *\nSitemap: ${origin}/sitemap.xml\n`, 'text/plain; charset=utf-8');
      if (path === '/health') {
        checkDatabase.get();
        return json(res, 200, { ok: true });
      }
    }
    if (path === '/api/leads' && req.method === 'POST') {
      if (!leadsEnabled) throw new RequestError(404, 'Форма недоступна. Напишите нам в MAX.');
      requireOrigin(req);
      limit(req, 'lead', 15);
      if (req.headers['content-type']?.split(';')[0] !== 'application/json') {
        throw new RequestError(415, 'Ожидается заявка в формате JSON.');
      }
      const input = await readJson(req);
      const lead = validate(input);
      db.exec('BEGIN IMMEDIATE');
      let saved;
      try {
        saved = insert.run(lead.id, Date.now(), lead.name, lead.phone, lead.service, lead.message, version);
        if (saved.changes) recordActivity.run(dayAgo(0), sourceOf(input.source), 'lead');
        db.exec('COMMIT');
      } catch (error) {
        db.exec('ROLLBACK');
        throw error;
      }
      if (!saved.changes) {
        const previous = find.get(lead.id);
        if (!previous || ['name', 'phone', 'service', 'message'].some(key => previous[key] !== lead[key])) {
          throw new RequestError(409, 'Данные повторной заявки изменились. Обновите страницу.');
        }
      }
      return json(res, saved.changes ? 201 : 200, { id: lead.id });
    }
    if (path === '/api/activity' && req.method === 'POST') {
      if (!leadsEnabled) throw new RequestError(404, 'Счётчик недоступен.');
      requireOrigin(req);
      limit(req, 'activity', 30);
      if (req.headers['content-type']?.split(';')[0] !== 'application/json') {
        throw new RequestError(415, 'Ожидается JSON.');
      }
      const { source } = await readJson(req);
      recordActivity.run(dayAgo(0), sourceOf(source), 'max');
      return send(res, 204, '');
    }
    if (path === '/admin' || path === '/admin/lead') {
      if (!password) return send(res, 404, 'Страница не найдена.', 'text/plain; charset=utf-8', staffHeaders);
      if (!isAdmin(req)) {
        limit(req, 'admin', 10);
        return send(res, 401, 'Требуется вход.', 'text/plain; charset=utf-8', {
          'WWW-Authenticate': 'Basic realm="Staff", charset="UTF-8"',
          ...staffHeaders,
        });
      }
      if (path === '/admin' && req.method === 'GET') {
        const statusParam = url.searchParams.get('status');
        const serviceParam = url.searchParams.get('service');
        const status = ['new', 'processed'].includes(statusParam) ? statusParam : '';
        const service = Object.hasOwn(services, serviceParam) ? serviceParam : '';
        const filter = [status, status, service, service];
        const count = total.get(...filter).count;
        const pages = Math.max(1, Math.ceil(count / 50));
        const page = Math.min(pages, Math.max(1, parseInt(url.searchParams.get('page'), 10) || 1));
        return send(res, 200, renderAdmin({
          leads: list.all(...filter, (page - 1) * 50), services, page, pages, count,
          activity: activitySummary.all(dayAgo(29)),
          filter: { status, service },
          newCount: newLeadCount.get().count,
        }), undefined, staffHeaders);
      }
      if (path === '/admin/lead' && req.method === 'POST') {
        requireOrigin(req);
        if (req.headers['content-type']?.split(';')[0] !== 'application/json') {
          throw new RequestError(415, 'Ожидается JSON.');
        }
        const { id, action } = await readJson(req);
        if (typeof id !== 'string' || !idPattern.test(id) || !['process', 'reopen', 'delete'].includes(action)) {
          throw new RequestError(400, 'Неверное действие.');
        }
        if (action === 'delete') {
          remove.run(id);
          db.exec('PRAGMA wal_checkpoint(TRUNCATE)');
        } else {
          updateStatus.run(action === 'process' ? 'processed' : 'new', id);
        }
        return json(res, 200, { ok: true }, staffHeaders);
      }
    }
    return send(res, 404, 'Страница не найдена.', 'text/plain; charset=utf-8');
  } catch (error) {
    if (error instanceof RequestError) {
      return json(res, error.status, { error: error.message }, error.status === 413 ? { Connection: 'close' } : undefined);
    }
    console.error('Request failed', error.code ?? error.name);
    return json(res, 500, { error: 'Сервис временно недоступен. Попробуйте позже.' });
  }
});
export { server };
if (import.meta.main) {
  server.listen(port, process.env.HOST ?? '127.0.0.1');
  const stop = () => server.close(() => db.close());
  process.once('SIGINT', stop);
  process.once('SIGTERM', stop);
}
