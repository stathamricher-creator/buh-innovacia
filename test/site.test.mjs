import assert from 'node:assert/strict';
import { createHash, randomUUID } from 'node:crypto';
import { mkdtempSync, readFileSync, rmSync, existsSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { Readable } from 'node:stream';
import { DatabaseSync } from 'node:sqlite';
import { Script, runInNewContext } from 'node:vm';
import { after, test } from 'node:test';
import { serviceCatalog } from '../service-catalog.mjs';
import { stampAssets } from '../scripts/refresh-assets.mjs';

const root = new URL('../', import.meta.url);
const fixture = mkdtempSync(join(tmpdir(), 'buh-tests-'));
const dbPath = join(fixture, 'leads.sqlite');
const origin = 'http://localhost:3000';
const password = 'local-test-admin-password';
Object.assign(process.env, {
  NODE_ENV: 'test',
  LEADS_DB: dbPath,
  OPERATOR_ADDRESS: 'г. Краснодар',
  PRIVACY_EMAIL: 'buhinnovatio@bk.ru',
  ADMIN_PASSWORD: password,
  LEADS_ENABLED: 'true',
  PUBLIC_ORIGIN: origin,
  RETENTION_DAYS: '90',
  MAX_CHAT_URL: '',
});
const { server } = await import('../server.mjs');
const handle = server.listeners('request')[0];
const db = new DatabaseSync(dbPath);
const auth = 'Basic ' + Buffer.from('admin:' + password).toString('base64');
const consentVersion = '2026-12-11.1-r90';
const read = path => readFileSync(new URL(path, root), 'utf8');
const html = read('index.html');
after(() => {
  db.close();
  rmSync(fixture, { recursive: true, force: true });
});

async function request(path, options = {}) {
  const {
    method = 'GET', body, rawBody, authorization,
    requestOrigin = origin, contentType = 'application/json',
    headers = {}, ip = '127.0.0.1', handler = handle,
  } = options;
  const req = Readable.from(rawBody ? [rawBody] : body === undefined ? [] : [Buffer.from(JSON.stringify(body))]);
  Object.assign(req, {
    url: path, method, socket: { remoteAddress: ip },
    headers: { authorization, origin: requestOrigin, 'content-type': contentType, ...headers },
  });
  const result = {};
  await handler(req, {
    writeHead(status, responseHeaders) { Object.assign(result, { status, headers: responseHeaders }); },
    end(data) { result.data = data; },
  });
  return result;
}
const post = (body, options) => request('/api/leads', { method: 'POST', body, ...options });
const sample = overrides => ({
  id: randomUUID(), name: 'Тест', phone: '+7 (999) 555-12-34',
  service: 'restore', message: '<img src=x>', consent: true, consentVersion,
  source: 'yandex', ...overrides,
});

test('static HTML has working fragments and repository-relative resources', () => {
  const ids = [...html.matchAll(/\sid="([^"]+)"/g)].map(([, id]) => id);
  assert.equal(new Set(ids).size, ids.length);
  for (const [, anchor] of html.matchAll(/href="#([^"]+)"/g)) assert.ok(ids.includes(anchor), anchor);
  for (const [, key, value] of html.matchAll(/(href|src|srcset)="(\.\/[^"]+)"/g)) {
    const paths = key === 'srcset' ? value.split(',').map(s=>s.trim().split(/\s+/)[0]) : [value];
    for (const path of paths) assert.ok(existsSync(new URL(path, root)), path);
  }
  for (const [, code] of html.matchAll(/<script>([\s\S]*?)<\/script>/g)) new Script(code);
  for (const source of ['interface.js', 'theme.js', 'chooser.js', 'attribution.js', 'site.js']) new Script(read(source));
  assert.equal(stampAssets(html), html);
  assert.match(html, /<form hidden id="leadForm"/);
  assert.match(html, /<noscript><p>Для обращения в MAX найдите нас по номеру/);
  assert.match(html, /<a class="skip-main" href="#top">/);
  assert.match(html, /id="consultCopyStatus"[^>]+role="status"/);
  for (const [, path] of html.matchAll(/data-copy-service="\.\/([^"]+)"/g)) assert.ok(existsSync(new URL(path, root)), path);
  assert.doesNotMatch(html, /data:image\/webp|id="ambientGL"|Вымышленный пример/);
  assert.match(html, /У нашего специалиста 20 лет опыта в бухгалтерии/);
});

test('interactive report keeps source documents, arithmetic and artwork budget in sync', () => {
  const fullHero = html.match(/<figure class="hero-scene(?: [^"]*)?"[\s\S]*?<\/figure>/)[0];
  const hero = fullHero.match(/<template id="oiLegacyHero">([\s\S]*?)<\/template>/)[1];
  assert.match(fullHero, /data-oi-native-hero="true"/);
  assert.match(fullHero, /class="oi-hero-art oi-hero-poster"/);
  assert.equal((fullHero.match(/data-motion(?:640|896|1024)=/g)||[]).length,3);
  const report = html.match(/<figure class="report pane"[\s\S]*?<\/figure>/)[0];
  for (const sheet of ['bank', 'act', 'slip', 'memo']) assert.ok(report.includes('class="loose ' + sheet + '"'));
  assert.match(report, /id="sortPapers"[^>]+aria-controls="sceneResult"/);
  assert.match(report, /class="sample">Пример/);
  const amounts = [...report.split('class="summary-print"')[1].matchAll(/>([+−][\d ]+) ₽</g)]
    .map(match => Number(match[1].replace('−', '-').replaceAll(' ', '')));
  assert.deepEqual(amounts, [48000, -12500, 35500]);
  assert.equal(amounts[0] + amounts[1], amounts[2]);
  assert.match(read('styles/main.css'), /prefers-reduced-motion:reduce/);
  assert.doesNotMatch(hero, /data:image/);
  assert.match(hero, /<video [^>]+loop muted playsinline preload="none"/);
  assert.doesNotMatch(hero, /\ssrc="[^"]+\.(mp4|webm)/);
  assert.match(html, /media-src 'self'/);
  assert.match(hero, /<img [^>]*src="\.\/media\/report\.webp\?v=[0-9a-f]{12}"/);
  const bytes = file => readFileSync(new URL(file, root)).length;
  const initial = bytes('media/report.webp') + Buffer.byteLength(hero);
  for (const w of [640,896,1024]) {
    const poster=bytes('media/oi3-hero-v8-'+w+'-poster.webp');
    const motion=bytes('media/oi3-hero-v8-'+w+'.webp');
    assert.ok(poster+Buffer.byteLength(fullHero)<85000,'native poster initial budget');
    assert.ok(motion+poster+Buffer.byteLength(fullHero)<1500000,'native motion and poster transport');
  }
  assert.ok(initial < 85000, initial + ' bytes of initial artwork');
  const variants = [...hero.matchAll(/data-((?:dark-)?(?:webm|mp4))="\.\/(media\/[^"?]+)\?v=[0-9a-f]{12}"/g)];
  assert.equal(variants.length, 4);
  for (const [, attribute, file] of variants) {
    const [format] = attribute.split('-').slice(-1);
    assert.equal(file, 'media/report' + (attribute.startsWith('dark-') ? '-dark' : '') + '.' + format);
    assert.ok(bytes(file) > 0 && initial + bytes(file) < 1500000);
  }
});

test('preparation lists stay local and each task has one list', () => {
  const block = html.match(/<div class="checklists pane">[\s\S]*?<\/section>/)[0];
  const lists = [...block.matchAll(/<details name="plan"[^>]*>([\s\S]*?)<\/details>/g)];
  assert.equal(lists.length, serviceCatalog.length);
  assert.doesNotMatch(block, /<form|type="file"|action=/);
  for (const [, list] of lists) {
    assert.equal((list.match(/<label><input type="checkbox">/g) ?? []).length, 3);
  }
  assert.match(html, /href="#example"/);
  assert.match(html, /href="#prepare"/);
});

test('server HTML enables consultations and advertises the same-origin preview image', async () => {
  const page = await request('/');
  assert.equal(page.status, 200);
  assert.match(page.data, /<form hidden data-enabled id="leadForm"/);
  assert.ok(page.data.indexOf('src="./site.js') < page.data.indexOf('src="./interface.js'));
  assert.match(page.data, new RegExp(consentVersion.replaceAll('.', '\\.')));
  assert.match(page.data, /content="http:\/\/localhost:3000\/media\/cover.jpg\?v=[0-9a-f]{12}"/);
  const schema = JSON.parse(page.data.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/)[1]);
  assert.equal(schema.url, origin + '/');
  assert.equal(schema.hasOfferCatalog.itemListElement.length, 5);
  for (const offer of schema.hasOfferCatalog.itemListElement) {
    const link = new URL(offer.itemOffered.url);
    assert.equal(link.origin, origin);
    if (link.hash) assert.ok(html.includes('id="' + link.hash.slice(1) + '"'), link.hash);
    else assert.ok(serviceCatalog.some(service => link.pathname === '/' + service.slug), link.pathname);
  }
  assert.doesNotMatch(page.data, /__CONSENT_VERSION__|id="pagesContact"/);
  const privacy = await request('/privacy.html');
  assert.match(privacy.data, /buhinnovatio@bk\.ru/);
  assert.equal((await request('/consent.html')).status, 200);
  const robots = await request('/robots.txt');
  assert.match(robots.data, /^User-agent: \*\nSitemap: http:\/\/localhost:3000\/sitemap\.xml\n$/);
});

test('security policy permits only the authored scripts and prevents framing and external destinations', async () => {
  for (const [path, options] of [['/', {}], ['/privacy.html', {}], ['/consent.html', {}], ['/admin', { authorization: auth }],
    ...serviceCatalog.map(({ slug }) => ['/' + slug, {}])]) {
    const page = await request(path, options);
    assert.equal(page.status, 200, path);
    const policy = page.headers['Content-Security-Policy'];
    const script = policy.split('; ').find(directive => directive.startsWith('script-src '));
    const allowed = [...page.data.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/gi)]
      .filter(([, code]) => code).map(([, code]) => `'sha256-${createHash('sha256').update(code.replace(/\r\n?/g, '\n')).digest('base64')}'`);
    assert.equal(script, ["script-src 'self'", ...allowed].join(' '), path);
    assert.match(policy, /frame-ancestors 'none'/, path);
    assert.match(policy, /form-action 'self'/, path);
    assert.match(policy, /connect-src 'self'/, path);
    assert.equal(page.headers['Permissions-Policy'], 'camera=(), microphone=(), geolocation=()');
    assert.equal(page.headers['Strict-Transport-Security'], undefined);
    assert.equal(page.headers['Cache-Control'], 'no-store');
  }
});

test('production defaults to MAX-only with HTTPS and refuses intake without staff credentials', async () => {
  const previous = { ...process.env };
  const secure = 'https://example.test';
  try {
    Object.assign(process.env, {
      NODE_ENV: 'production', SITE_DOMAIN: 'example.test', PUBLIC_ORIGIN: secure,
      ADMIN_PASSWORD: '', LEADS_DB: join(fixture, 'prelaunch.sqlite'),
    });
    delete process.env.LEADS_ENABLED;
    const { server: prelaunch } = await import('../server.mjs?prelaunch');
    const options = { handler: prelaunch.listeners('request')[0], requestOrigin: secure };
    const page = await request('/', options);
    assert.equal(page.status, 200);
    assert.match(page.data, /<form hidden id="leadForm"/);
    assert.doesNotMatch(page.data, /data-enabled id="leadForm"/);
    assert.equal(page.headers['Strict-Transport-Security'], 'max-age=31536000');
    assert.equal((await post(sample(), options)).status, 404);
    assert.equal((await request('/api/activity', { ...options, method: 'POST', body: { source: 'direct' } })).status, 404);
    assert.equal((await request('/admin', options)).status, 404);
    assert.equal((await request('/health', options)).status, 200);
    assert.match((await request('/privacy', options)).data, /консультации доступны через MAX/);
    const untouched = new DatabaseSync(process.env.LEADS_DB, { readOnly: true });
    try {
      assert.equal(untouched.prepare('SELECT count(*) AS count FROM leads').get().count, 0);
      assert.equal(untouched.prepare('SELECT count(*) AS count FROM activity').get().count, 0);
    } finally { untouched.close(); }
    process.env.LEADS_ENABLED = 'true';
    await assert.rejects(import('../server.mjs?missing-staff-password'), /ADMIN_PASSWORD/);
    process.env.ADMIN_PASSWORD = password;
    process.env.PUBLIC_ORIGIN = secure + '/site';
    await assert.rejects(import('../server.mjs?origin-with-path'), /PUBLIC_ORIGIN/);
    process.env.PUBLIC_ORIGIN = 'https://other.example.test';
    await assert.rejects(import('../server.mjs?mismatched-domain'), /same host/);
  } finally {
    delete process.env.SITE_DOMAIN;
    Object.assign(process.env, previous);
  }
});

test('public assets support cache validators and HEAD without exposing server files', async () => {
  for (const [path, type] of [
    ['/main.css', 'text/css'], ['/pages.css', 'text/css'], ['/service-page.css', 'text/css'],
    ['/interface.js', 'text/javascript'], ['/theme.js', 'text/javascript'], ['/attribution.js', 'text/javascript'], ['/chooser.js', 'text/javascript'], ['/site.js', 'text/javascript'],
    ['/media/retina-acc.webp', 'image/webp'],
    ['/media/retina-hr.webp', 'image/webp'],
    ['/media/retina-management.webp', 'image/webp'],
    ['/media/retina-restore.webp', 'image/webp'],
    ['/media/retina-reg.webp', 'image/webp'],
    ['/media/report.webp', 'image/webp'],
    ['/media/report.mp4', 'video/mp4'], ['/media/report.webm', 'video/webm'],
    ['/media/report-dark.mp4', 'video/mp4'], ['/media/report-dark.webm', 'video/webm'],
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
    ['/media/logo.webp', 'image/webp'], ['/media/icon.png', 'image/png'], ['/media/cover.jpg', 'image/jpeg'],
    ['/media/golos-text-cyrillic-wght-normal.woff2','font/woff2'], ['/media/golos-text-latin-wght-normal.woff2','font/woff2'],
    ['/media/ledger-italic.woff2', 'font/woff2'], ['/media/ledger-OFL.txt', 'text/plain'],
    ['/media/golos-OFL.txt','text/plain'],
  ]) {
    const asset = await request(path);
    assert.equal(asset.status, 200, path);
    assert.ok(asset.headers['Content-Type'].startsWith(type), path);
    assert.ok(asset.headers['Cache-Control'].startsWith('public'), path);
    assert.equal(asset.headers['Content-Length'], asset.data.length, path);
    const sha = createHash('sha256').update(asset.data).digest('hex');
    assert.equal(asset.headers.ETag, `W/"${sha}"`, path);
    const head = await request(path, { method: 'HEAD' });
    assert.equal(head.status, 200, path);
    assert.equal(head.data, undefined, path);
    const cached = await request(path, { headers: { 'if-none-match': `"old", "${sha}"` } });
    assert.equal(cached.status, 304, path);
    assert.equal(cached.data, undefined, path);
  }
  for (const path of ['/server.mjs', '/.env', '/data/leads.sqlite', '/test/site.test.mjs']) {
    assert.equal((await request(path)).status, 404);
  }
});

test('local report videos support Safari range probes and seeking', async () => {
  const page = await request('/');
  assert.match(page.headers['Content-Security-Policy'], /media-src 'self'/);
  for (const path of ['/media/report.mp4', '/media/report-dark.webm']) {
    const all = await request(path);
    const length = all.data.length;
    for (const [range, start, end] of [['0-1',0,1], ['-7',length-7,length-1], ['512-',512,length-1]]) {
      const probe = await request(path, { headers:{range:'bytes='+range} });
      assert.equal(probe.status, 206);
      assert.equal(probe.headers['Content-Range'], `bytes ${start}-${end}/${length}`);
      assert.deepEqual(probe.data, all.data.subarray(start, end+1));
    }
    const invalid = await request(path, { headers:{range:'bytes='+length+'-'} });
    assert.equal(invalid.status, 416);
  }
});

test('consultations validate input, consent and origin and keep one record on retry', async () => {
  const lead = sample();
  assert.equal((await post({ ...lead, name: '   ' })).status, 422);
  assert.equal((await post({ ...lead, phone: '123' })).status, 422);
  assert.equal((await post({ ...lead, consent: false })).status, 422);
  assert.equal((await post({ ...lead, consentVersion: 'old' })).status, 422);
  assert.equal((await post({ ...lead, service: 'unknown' })).status, 422);
  assert.equal((await post(lead, { requestOrigin: 'https://other.invalid' })).status, 403);
  const first = await post(lead);
  assert.equal(first.status, 201);
  assert.equal(JSON.parse(first.data).id, lead.id);
  assert.equal((await post(lead)).status, 200);
  assert.equal((await post({ ...lead, name: 'Новое' })).status, 409);
  assert.equal(db.prepare('SELECT count(*) AS count FROM leads WHERE id = ?').get(lead.id).count, 1);
});

test('submission size and UTF-8 limits reject bodies before storing personal data', async () => {
  const lead = sample();
  const declared = await post(lead, { headers: { 'content-length': '8193' }, ip: '192.0.2.1' });
  assert.equal(declared.status, 413);
  assert.equal(declared.headers.Connection, 'close');
  const streamed = await post(lead, { rawBody: Buffer.alloc(8193, 32), ip: '192.0.2.1' });
  assert.equal(streamed.status, 413);
  const damaged = Buffer.from(JSON.stringify({ ...lead, message: '?' }));
  damaged[damaged.indexOf('?')] = 0xff;
  const invalid = await post(lead, { rawBody: damaged, ip: '192.0.2.1' });
  assert.equal(invalid.status, 400);
  assert.equal(db.prepare('SELECT count(*) AS count FROM leads WHERE id = ?').get(lead.id).count, 0);
});

test('staff authentication is rate limited and private responses prohibit caching and referrers', async () => {
  const ip = '192.0.2.2';
  for (let attempt = 0; attempt < 10; attempt++) assert.equal((await request('/admin', { ip })).status, 401);
  assert.equal((await request('/admin', { ip })).status, 429);
  const staffPage = await request('/admin', { authorization: auth, ip });
  assert.equal(staffPage.status, 200);
  assert.equal(staffPage.headers['Cache-Control'], 'no-store');
  assert.equal(staffPage.headers['Referrer-Policy'], 'no-referrer');
  assert.equal(staffPage.headers['X-Robots-Tag'], 'noindex, nofollow');
});

test('staff can filter, complete and delete a lead after authentication', async () => {
  const hr = sample({ service: 'hr', name: 'Кадры' });
  const finance = sample({ service: 'management', name: 'Финансы' });
  for (const lead of [hr, finance]) assert.equal((await post(lead)).status, 201);
  assert.equal((await request('/admin')).status, 401);
  const admin = path => request(path, { authorization: auth });
  const act = (id, action, options) => request('/admin/lead', {
    authorization: auth, method: 'POST', body: { id, action }, ...options,
  });
  let page = await admin('/admin?status=new&service=hr');
  assert.match(page.data, /Кадры|Кадровое обслуживание/);
  assert.match(page.data, /Найдено по фильтрам: 1/);
  assert.match(page.data, /&lt;img src=x&gt;/);
  assert.doesNotMatch(page.data, /<img src=x>|<strong>Финансы<\/strong>/);
  assert.equal((await act(hr.id, 'process', { requestOrigin: 'https://other.invalid' })).status, 403);
  assert.equal((await act(hr.id, 'process')).status, 200);
  page = await admin('/admin?status=processed&service=hr');
  assert.match(page.data, /Кадры/);
  assert.match(page.data, /href="tel:\+79995551234"/);
  assert.equal(page.headers['X-Robots-Tag'], 'noindex, nofollow');
  assert.equal((await act(hr.id, 'reopen')).status, 200);
  assert.equal(db.prepare('SELECT status FROM leads WHERE id = ?').get(hr.id).status, 'new');
  assert.equal((await act(hr.id, 'delete')).status, 200);
  assert.equal(db.prepare('SELECT id FROM leads WHERE id = ?').get(hr.id), undefined);
  const invalid = await admin('/admin?status=<script>&service=<script>');
  assert.doesNotMatch(invalid.data, /value="<script>"/);
});

test('valid consultation codes keep working from all six chooser outcomes', async () => {
  for (const service of ['restore', 'acc', 'hr', 'management', 'reg', 'other']) {
    const lead = sample({ service });
    const res = await post(lead, { ip: '127.0.0.2' });
    assert.equal(res.status, 201, service);
    assert.equal(db.prepare('SELECT service FROM leads WHERE id = ?').get(lead.id).service, service);
  }
});

test('chooser covers all branches and transfers the edited MAX message only on request', () => {
  function element() {
    return {
      hidden: true, dataset: {}, listeners: new Map(), value: '', children: [],
      addEventListener(event, callback) { this.listeners.set(event, callback); },
      setAttribute() {}, focus() {}, getBoundingClientRect() { return { top: 150 }; },
      querySelector(selector) {
        if (selector === '.options') return box;
        assert.equal(selector, 'input:checked');
        return this.children.map(label => label.children[0]).find(input => input.checked);
      },
      append(...children) { this.children.push(...children); },
      replaceChildren(...children) { this.children = children; },
    };
  }
  const elements = new Map();
  const box = element();
  function get(id) {
    if (!elements.has(id)) elements.set(id, element());
    return elements.get(id);
  }
  const doc = { getElementById: get, createElement: element, querySelectorAll: () => [] };
  get('leadForm').elements = { service: element() };
  runInNewContext(read('chooser.js'), { document: doc, innerHeight: 900, location: { hash: '' } });
  assert.equal(get('quiz').hidden, false);
  const links = Object.fromEntries(serviceCatalog.map(s => [s.key, './' + s.slug]));
  links.other = '#faq';
  const options = () => box.children.map(label => label.children[0]);
  const answer = value => {
    const radios = options();
    assert.ok(radios.some(radio => radio.value === value));
    for (const radio of radios) radio.checked = radio.value === value;
    get('questions').listeners.get('submit')({preventDefault() {}});
  };
  const goals = ['acc', 'hr', 'management', 'restore', 'reg', 'other'];
  const branches = {acc:4, hr:4, management:3, restore:3, reg:3, other:6};
  const messages = new Set();
  for (const [form, introduction] of [['ooo','Обращаюсь от ООО.'], ['ip','Я ИП.'], ['start','Планирую открыть бизнес.']]) {
    for (const [task, count] of Object.entries(branches)) {
      if (form === 'start' && task === 'restore') continue;
      for (let i = 0; i < count; i++) {
        assert.equal(get('stepCount').textContent, 'Вопрос 1 из 3');
        answer(form);
        assert.equal(get('stepCount').textContent, 'Вопрос 2 из 3');
        if (form === 'start') assert.ok(!options().some(radio => radio.value === 'restore'));
        answer(task);
        assert.equal(get('stepCount').textContent, 'Вопрос 3 из 3');
        assert.equal(options().length, count);
        const topic = box.children[i].children[1];
        answer(String(i));
        const service = task === 'other' ? goals[i] : task;
        assert.equal(get('chooserResult').hidden, false);
        assert.equal(get('recommendationConsult').dataset.service, service);
        assert.equal(get('recommendationLink').href, links[service]);
        const msg = get('message');
        assert.ok(msg.value.includes(introduction) && msg.value.includes(topic));
        assert.doesNotMatch(msg.value, /…|undefined/);
        messages.add(msg.value);
        msg.value = 'Мой черновик';
        get('editAnswers').listeners.get('click')();
        answer(String(i));
        assert.equal(msg.value, 'Мой черновик');
        const open = get('consultDialog').listeners.get('consultation:open');
        open({ detail: { service, fromQuiz:true } });
        assert.equal(get('consultMessage').open, true);
        assert.equal(get('consultDraft').value, msg.value);
        open({ detail: { service } });
        assert.match(get('consultDraft').value, /^Здравствуйте!/);
        get('consultDraft').value = 'Исправлено';
        open({ detail: { service } });
        assert.equal(get('consultDraft').value, 'Исправлено');
        get('restart').listeners.get('click')();
        assert.equal(msg.value, '');
      }
    }
  }
  assert.equal(messages.size, 66);
});

test('each service has a distinct labelled example with a plain text explanation', () => {
  const diagrams = new Set();
  for (const service of serviceCatalog) {
    const figure = read(service.slug).match(/<figure class="scheme">[\s\S]*?<\/figure>/)[0];
    assert.match(figure, /class="sample">Пример/);
    const description = figure.match(/role="img" aria-label="([^"]+)"/)[1];
    assert.ok(figure.includes('<p>' + description + '</p>'));
    assert.ok(html.includes(figure));
    diagrams.add(figure);
  }
  assert.equal(diagrams.size, 5);
});

test('all five workflow panels describe steps and a result and link to their service', () => {
  const block = html.match(/<!-- WORKFLOWS START -->[\s\S]*?<!-- WORKFLOWS END -->/)[0];
  assert.match(block, /id="workflowControl"[^>]+hidden/);
  assert.match(block, /id="workflowControl"[^>]+role="group"[^>]+aria-labelledby="workGuideTitle"/);
  assert.equal((block.match(/<article /g) ?? []).length, serviceCatalog.length);
  for (const { key, slug, workflow } of serviceCatalog) {
    assert.ok(block.includes(`data-pick-workflow="${key}"`));
    const begin = block.indexOf(`data-workflow="${key}"`);
    assert.ok(begin >= 0);
    const panel = block.slice(begin, block.indexOf('</article>', begin));
    assert.ok(panel.includes(`data-anchor="${workflow.anchor}"`));
    const steps = panel.match(/<ol class="work-guide-steps">[\s\S]*?<\/ol>/)[0];
    assert.equal((steps.match(/<li>/g) ?? []).length, 3);
    assert.ok(panel.includes(workflow.result));
    assert.ok(panel.includes(`href="./${slug}"`));
  }
  assert.doesNotMatch(html, /chartLine|Схема работы · иллюстрация/);
});

test('all five service pages expose consistent contacts, canonical URLs and same-origin assets', async () => {
  for (const service of serviceCatalog) {
    const rendered = await request('/' + service.slug);
    assert.equal(rendered.status, 200);
    assert.ok(rendered.data.includes('<h1 id="serviceTitle">' + service.name + '</h1>'));
    assert.ok(rendered.data.includes('href="' + origin + '/' + service.slug + '"'));
    assert.ok(rendered.data.includes('href="./?consult=' + service.key + '#max"'));
    assert.match(rendered.data, /\+7 967 300-44-22/);
    const local = read(service.slug);
    assert.equal(stampAssets(local), local);
    for (const [, path] of local.matchAll(/(?:href|src|srcset)="\.\/([^"#]+)"/g)) {
      assert.ok(existsSync(new URL(path, root)), path);
    }
    const ids = [...local.matchAll(/\sid="([^"]+)"/g)].map(([,id])=>id);
    for (const [, anchor] of local.matchAll(/href="#([^"]+)"/g)) assert.ok(ids.includes(anchor), anchor);
    assert.ok(html.includes('.html') && html.includes(service.slug));
  }
});

test('known advertising sources reach same-origin contact links without copying other ad data', () => {
  const location = new URL('https://example.test/restore.html?utm_source=YaNdEx&client=private');
  const callbacks = [];
  const links = [
    { href: 'https://example.test/?consult=restore#max', addEventListener(_, cb) { callbacks.push(cb); } },
    { href: 'https://external.test/#max', addEventListener(_, cb) { callbacks.push(cb); } },
  ];
  runInNewContext(read('attribution.js'), {
    location, URLSearchParams, URL, document: {querySelectorAll: () => links},
  });
  callbacks.forEach(callback => callback());
  assert.equal(links[0].href,'https://example.test/?consult=restore&utm_source=yandex#max');
  assert.equal(links[1].href,'https://external.test/#max');
});

test('SQLite backup restores the saved test lead and never replaces an existing copy', async () => {
  const { backupLeads } = await import('../scripts/backup-leads.mjs');
  const lead = sample();
  assert.equal((await post(lead, { ip: '127.0.0.3' })).status, 201);
  const target = join(fixture, 'verified-backup.sqlite');
  assert.equal(await backupLeads(dbPath, target), target);
  const copy = new DatabaseSync(target, { readOnly: true });
  try {
    assert.equal(copy.prepare('SELECT id FROM leads WHERE id = ?').get(lead.id).id, lead.id);
  } finally {
    copy.close();
  }
  await assert.rejects(backupLeads(dbPath, target), { code: 'EEXIST' });
  await assert.rejects(backupLeads(dbPath, new URL('../public.sqlite', import.meta.url).pathname), /outside the site directory/);
});

test('sitemap lists public service pages on the deployed origin only', async () => {
  const map = await request('/sitemap.xml');
  assert.equal(map.status, 200);
  assert.match(map.headers['Content-Type'], /^application\/xml/);
  const links = [...map.data.matchAll(/<loc>(.*?)<\/loc>/g)].map(([,url])=>url);
  assert.deepEqual(links, [origin + '/', ...serviceCatalog.map(service=>origin+'/'+service.slug)]);
  assert.doesNotMatch(map.data, /\/admin|\/api\/|\/privacy|\/consent/);
});
