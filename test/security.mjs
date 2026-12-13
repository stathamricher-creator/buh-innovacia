// Offline release controls. Use the built pages and an isolated, empty production-mode database.
import { createHash } from 'node:crypto';
import { readFileSync, readdirSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { once } from 'node:events';

const root = new URL('../', import.meta.url);
const read = file => readFileSync(new URL(file, root), 'utf8');
const pages = readdirSync(root).filter(name => name.endsWith('.html')).sort();
const rows = [];
function check(label, ok) {
  rows.push([label,Boolean(ok)]);
  if (!ok) process.exitCode = 1;
}
const digest = (text, algo) => createHash(algo).update(text).digest('base64');
const tags = (text, re) => [...text.matchAll(re)].map(m=>m[1]);
const html = pages.map(read).join('\n');
const code = readdirSync(root).filter(n=>n.endsWith('.js')).map(read).join('\n');
const policy = text => text.match(/http-equiv="Content-Security-Policy" content="([^"]+)"/)?.[1] ?? '';
const directives = text => new Set(policy(text).split('; '));
const all = fn => pages.every(name=>fn(directives(read(name))));
for (const name of pages) {
  const page = read(name);
  const csp = directives(page);
  const inline = tag => tags(page,new RegExp('<'+tag+'\\b[^>]*>([\\s\\S]*?)</'+tag+'>','gi'))
    .filter(Boolean).map(body=>"'sha256-"+digest(body.replace(/\r\n?/g,'\n'),'sha256')+"'");
  const resources = page.match(/<(?:script\b[^>]*\bsrc=|link rel="stylesheet")[^>]*>/gi) ?? [];
  check(name+' · политика загружается до ресурсов',page.includes('<meta charset="utf-8"><meta name="referrer" content="no-referrer"><meta http-equiv="Content-Security-Policy"') &&
    page.indexOf('Content-Security-Policy') < page.search(/<(?:script|style|link)\b/i) && csp.has("default-src 'none'"));
  check(name+' · скрипты своего источника и точные хеши встроенных блоков',csp.has(["script-src 'self'",...inline('script')].join(' ')));
  check(name+' · стили своего источника и точные хеши CSS',csp.has(["style-src 'self'",...inline('style')].join(' ')));
  check(name+' · контроль целостности подключённых JS и CSS',resources.length===(name==='index.html'?9:['privacy.html','consent.html'].includes(name)?1:6) && resources.every(tag=>{
    const f=tag.match(/(?:src|href)="\.\/([\w-]+\.(?:js|css))\?v=[a-f0-9]{12}"/)?.[1];
    return f && tag.includes('integrity="sha384-'+digest(read(f),'sha384')+'"') && tag.includes('crossorigin="anonymous"');
  }));
  check(name+' · запрет отправки форм и фоновых запросов на Pages',csp.has("form-action 'none'")&&csp.has("connect-src 'none'"));
}
for (const [label,rule] of [
  ['Фиксированный базовый URL',"base-uri 'none'"],['Встроенные объекты отключены',"object-src 'none'"],
  ['Вложенные фреймы отключены',"frame-src 'none'"],['Воркеры отключены',"worker-src 'none'"],
  ['Обработчики в атрибутах отключены',"script-src-attr 'none'"],['Стили в атрибутах отключены',"style-src-attr 'none'"],
  ['Только локальные шрифты',"font-src 'self'"],['Только локальные и встроенные изображения',"img-src 'self' data:"],
]) check(label,all(set=>set.has(rule)));
check('Ссылки на внешние сайты ведут только в MAX',tags(html,/<a\b[^>]*href="(https?:[^"]+)"/gi).every(url=>new URL(url).origin==='https://max.ru'));
check('Нет загрузок по открытому HTTP',!/(?:href|src|action)="http:|url\(["']?http:/i.test(html+read('main.css')+read('pages.css')+read('service-page.css')));
const site=read('site.js'), attr=read('attribution.js');
check('На Pages отключён сбор заявок',html.includes('<form hidden id="leadForm"')&&!html.includes('data-enabled'));
check('Согласие обязательно и не отмечено заранее',/<input type="checkbox" name="consent" required>/.test(html));
check('Указана версия согласия',site.includes('consentVersion: form.dataset.consentVersion'));
check('Приём заявок требует защищённого контекста',site.includes("hasAttribute('data-enabled') && window.isSecureContext"));
check('У заявок есть уникальный идентификатор',site.includes('requestId = crypto.randomUUID()'));
check('Ограничено ожидание ответа сервера',site.includes('AbortSignal.timeout(15000)'));
check('Нет записи черновика и контактов в хранилища браузера',!/(?:localStorage|sessionStorage|indexedDB|document\.cookie)/.test(site+read('chooser.js')+read('interface.js')));
check('Метки рекламы ограничены списком',attr.includes("['yandex', 'vk', 'max'].includes(source)"));
check('Метки не переносятся во внешние ссылки',attr.includes('url.origin !== location.origin'));
check('Нет динамического исполнения строк в JS',!/(?:\beval\s*\(|new Function\s*\()/.test(code));
const tmp=mkdtempSync(join(tmpdir(),'buh-release-'));
Object.assign(process.env,{NODE_ENV:'production',SITE_DOMAIN:'example.test',PUBLIC_ORIGIN:'https://example.test',
  ADMIN_PASSWORD:'',LEADS_ENABLED:'false',LEADS_DB:join(tmp,'test.sqlite'),MAX_CHAT_URL:'',
  OPERATOR_ADDRESS:'Тестовый стенд',PRIVACY_EMAIL:'test@example.test'});
const {server}=await import('../server.mjs');
server.listen(0,'127.0.0.1');
await once(server,'listening');
try {
  const res=await fetch('http://127.0.0.1:'+server.address().port+'/');
  const body=await res.text();
  const header=name=>res.headers.get(name);
  const csp=header('content-security-policy')??'';
  check('Сервер отдаёт собственную CSP без дублирования статической',res.ok && csp.includes("default-src 'none'")&&!policy(body));
  check('Сервер запрещает встраивание через CSP',csp.includes("frame-ancestors 'none'"));
  check('Защита от встраивания для старых браузеров',header('x-frame-options')==='DENY');
  check('Запрещено угадывание типа файла',header('x-content-type-options')==='nosniff');
  check('HTTPS закреплён на год в production',header('strict-transport-security')==='max-age=31536000');
  check('Адрес страницы не передаётся сторонним сайтам',header('referrer-policy')==='same-origin');
  check('Изоляция открывающего окна',header('cross-origin-opener-policy')==='same-origin');
  check('Ресурсы сервера доступны своему источнику',header('cross-origin-resource-policy')==='same-origin');
  check('Отключены камера, микрофон и геолокация',header('permissions-policy')==='camera=(), microphone=(), geolocation=()');
  check('Запрет кеширования серверного HTML',header('cache-control')==='no-store');
} finally {
  server.close();
  await once(server,'close');
  rmSync(tmp,{recursive:true,force:true});
}
function controls(file,list) {
  const text=read(file);
  for (const [label,pattern] of list) check(file+' · '+label,pattern.test(text));
}
controls('server.mjs',[
 ['Закрытые права по умолчанию',/process\.umask\(0o077\)/],
 ['Приватный каталог базы',/mode: 0o700/],
 ['Срок хранения ограничен',/retentionDays < 1 \|\| retentionDays > 3650/],
 ['Очистка старых заявок',/DELETE FROM leads WHERE received_at <= \?/],
 ['Очистка статистики',/purgeActivity\.run\(dayAgo\(89\)\)/],
 ['Проверка источника записи',/req\.headers\.origin !== origin/],
]);
controls('scripts/backup-leads.mjs',[
 ['Копирование в отдельный каталог',/relative\(siteRoot, target\)/],
 ['Проверка целостности SQLite',/PRAGMA quick_check/],
 ['Права резервной копии',/chmodSync\(snapshot, 0o600\)/],
 ['Публикация копии без перезаписи',/linkSync\(snapshot, target\)/],
]);
check('Приложение не публикует порт напрямую',!/^ +ports:/m.test(read('compose.yaml').split('  proxy:')[0]));
controls('compose.yaml',[
 ['Файловая система приложения только для чтения',/read_only: true/],
 ['Убраны дополнительные привилегии',/cap_drop: \[ALL\]/],
 ['Запрет повышения привилегий',/no-new-privileges:true/],
 ['Приём данных отключён по умолчанию',/LEADS_ENABLED:-false/],
]);
controls('Dockerfile',[['Запуск от пользователя node',/^USER node$/m]]);
controls('Caddyfile',[
 ['Лимит тела запроса',/max_size 8192/],['Срок чтения заголовков',/read_header 10s/],
 ['Срок чтения тела',/read_body 15s/],['Адрес передаёт прокси',/header_up X-Real-IP \{remote_host\}/],
]);
controls('.github/workflows/verify.yml',[
 ['Права чтения исходников',/permissions:\s+contents: read/],
 ['Git не сохраняет токен',/persist-credentials: false/],
 ['Зависимости устанавливаются без скриптов',/npm ci --ignore-scripts/],
 ['Проверка развёртывания включена',/bash scripts\/check-deployment.sh/],
]);
check('Используемые Actions закреплены хешами',tags(read('.github/workflows/verify.yml'),/uses: (\S+)/g).every(value=>/@[0-9a-f]{40}$/.test(value)));
const excluded=read('_config.yml').split('\n').map(line=>line.trim());
for(const path of ['server.mjs','views.mjs','backups/','data/','test/'])check('Исключено из Pages · '+path,excluded.includes('- '+path));
if(rows.length!==100) throw Error('Review coverage after page changes: '+rows.length);
console.log('# Контроль защиты сайта\n');
console.log('Проверено '+rows.length+'. Пройдено '+rows.filter(row=>row[1]).length+'.\n');
console.log('1–50 — статические страницы и ресурсы. 51–60 — настройки клиентского кода. 61–70 — ответы локального Node в режиме production с временной БД. 71–100 — признаки настроек в исходниках и конфигурации. Это не проверка фактических настроек внешнего хостинга или гарантия отсутствия уязвимостей.\n');
rows.forEach(([label,ok],i)=>console.log((i+1)+'. '+(ok?'✓':'✗')+' '+label));
