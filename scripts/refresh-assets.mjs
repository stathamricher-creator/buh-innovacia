import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';

const root = new URL('../', import.meta.url);
const assets = new Set([
  'media/oi31-finance-cashflow-640-final.webp',
  'media/oi31-finance-cashflow-640-motion.webp',
  'media/oi31-finance-cashflow-840-final.webp',
  'media/oi31-finance-cashflow-840-motion.webp',
  'media/oi31-finance-documents-1280-final.webp',
  'media/oi31-finance-documents-1280-motion.webp',
  'media/oi31-finance-documents-640-final.webp',
  'media/oi31-finance-documents-640-motion.webp',
  'media/oi31-finance-finale-640-final.webp',
  'media/oi31-finance-finale-640-motion.webp',
  'media/oi31-finance-finale-880-final.webp',
  'media/oi31-finance-finale-880-motion.webp',
  'media/oi3-finance-documents-384.webp',
  'media/oi3-finance-documents-640.webp',
  'media/oi3-finance-documents-960.webp',
  'media/oi3-finance-cashflow-320.webp',
  'media/oi3-finance-cashflow-480.webp',
  'media/oi3-finance-cashflow-640.webp',
  'media/oi3-finance-finale-320.webp',
  'media/oi3-finance-finale-480.webp',
  'media/oi3-finance-finale-640.webp',
  'media/oi3-finance-lens.webp',
  'media/oi3-finance-documents.webp',
  'media/oi3-finance-cashflow.webp',
  'media/oi3-finance-finale.webp',
  'media/oi3-finance-route.webp',
  'media/oi31-acc-auto-light.webp',
  'media/oi31-acc-auto-dark.webp',
  'media/oi31-hr-auto-light.webp',
  'media/oi31-hr-auto-dark.webp',
  'media/oi31-restore-auto-light.webp',
  'media/oi31-restore-auto-dark.webp',
  'media/oi31-reg-auto-light.webp',
  'media/oi31-reg-auto-dark.webp',
  'media/oi31-acc-390-light.mp4',
  'media/oi31-acc-390-dark.mp4',
  'media/oi31-acc-1440-light.mp4',
  'media/oi31-acc-1440-dark.mp4',
  'media/oi31-acc-poster.webp',
  'media/oi31-hr-390-light.mp4',
  'media/oi31-hr-390-dark.mp4',
  'media/oi31-hr-1440-light.mp4',
  'media/oi31-hr-1440-dark.mp4',
  'media/oi31-hr-poster.webp',
  'media/oi31-restore-390-light.mp4',
  'media/oi31-restore-390-dark.mp4',
  'media/oi31-restore-1440-light.mp4',
  'media/oi31-restore-1440-dark.mp4',
  'media/oi31-restore-poster.webp',
  'media/oi31-reg-390-light.mp4',
  'media/oi31-reg-390-dark.mp4',
  'media/oi31-reg-1440-light.mp4',
  'media/oi31-reg-1440-dark.mp4',
  'media/oi31-reg-poster.webp',
  'media/oi3-acc-384.webp',
  'media/oi3-acc-896.webp',
  'media/oi3-hr-384.webp',
  'media/oi3-hr-896.webp',
  'media/oi3-management-384-q92.webp',
  'media/oi3-management-384-poster.webp',
  'media/oi3-management-640-q92.webp',
  'media/oi3-management-896-q86.webp',
  'media/oi3-management-896-poster.webp',
  'media/oi3-management-384.webp',
  'media/oi3-management-896.webp',
  'media/oi3-restore-384.webp',
  'media/oi3-restore-896.webp',
  'media/oi3-reg-384.webp',
  'media/oi3-reg-896.webp',
  'media/oi3-hero-v8-640.webp',
  'media/oi3-hero-v8-640-poster.webp',
  'media/oi3-hero-v8-896.webp',
  'media/oi3-hero-v8-896-poster.webp',
  'media/oi3-hero-v8-1024.webp',
  'media/oi3-hero-v8-1024-poster.webp',
  'media/oi3-hero-640.webp',
  'media/oi3-hero-1200.webp',

  'media/retina-acc.webp',
  'media/retina-hr.webp',
  'media/retina-management.webp',
  'media/retina-restore.webp',
  'media/retina-reg.webp',
  'media/prism-acc.webp',
  'media/prism-hero.webp',
  'media/prism-hr.webp',
  'media/prism-management.webp',
  'media/prism-motion.webp',
  'media/prism-reg.webp',
  'media/prism-restore.webp',
  'media/prism-seal.webp',
  'media/prism-tabs.webp',
  'media/studio-board.webp',
  'media/studio-dates.webp',
  'media/studio-turn.webp',
  'media/bars-small.webp',
  'media/trend-small.webp',
  'media/ruble-small.webp',
  'media/check-small.webp',
  'media/loupe-small.webp',
  'media/acc-small.webp',
  'media/hr-small.webp',
  'media/management-small.webp',
  'media/restore-small.webp',
  'media/reg-small.webp',
  'media/frames.webp', 'media/frames-dark.webp', 'media/report.webp', 'media/report.mp4', 'media/report.webm',
  'media/report-dark.mp4', 'media/report-dark.webm',
  'media/bars.webp',
  'media/trend.webp',
  'media/ruble.webp',
  'media/check.webp',
  'media/emblem.webp',
  'media/loupe.webp',
  'media/crystal.webp', 'media/orbit.webp', 'media/badge.webp', 'media/turn.webp',
  'media/ledger.webp',
  'media/ledger-sm.webp',
  'media/folder.webp',
  'media/seal.webp',
  'media/seal-sm.webp',
  'media/pen.webp',
  'media/pen-sm.webp',
  'media/reg.webp',
  'media/acc.webp',
  'media/hr.webp',
  'media/management.webp',
  'media/restore.webp',
  'main.css', 'pages.css', 'service-page.css', 'theme.js', 'attribution.js',
  'scroll-trigger.js', 'gsap.js', 'folio.js', 'interface.js', 'chooser.js', 'site.js', 'media/logo.webp', 'media/icon.png', 'media/max-qr.svg', 'media/apple-touch-icon.png',
]);

function assetHash(path) {
  return createHash('sha256').update(readFileSync(new URL(path, root))).digest('hex').slice(0, 12);
}

// GitHub Pages serves static files without the Node application's response headers.
function staticSecurity(html) {
  const clean = html.replace(/<meta name="referrer" content="no-referrer"><meta http-equiv="Content-Security-Policy" content="[^"]*">/, '');
  const hashes = tag => [...clean.matchAll(new RegExp('<' + tag + '\\b[^>]*>([\\s\\S]*?)</' + tag + '>', 'gi'))]
    .filter(([,body]) => body)
    .map(([,body]) => "'sha256-" + createHash('sha256').update(body.replace(/\r\n?/g, '\n')).digest('base64') + "'");
  const rules = [
    "default-src 'none'", "base-uri 'none'", "object-src 'none'", "frame-src 'none'",
    "form-action 'none'", "connect-src 'none'", "img-src 'self' data:", "font-src 'self'",
    ...(clean.includes('<video ') ? ["media-src 'self'"] : []),
    "worker-src 'none'", "script-src-attr 'none'", "style-src-attr 'none'",
    ["script-src 'self'", ...hashes('script')].join(' '),
    ["style-src 'self'", ...hashes('style')].join(' '),
  ];
  const meta = '<meta name="referrer" content="no-referrer"><meta http-equiv="Content-Security-Policy" content="' + rules.join('; ') + '">';
  return clean.replace('<meta charset="utf-8">', match => match + meta)
    .replace(/<(?:script\b[^>]*\bsrc|link rel="stylesheet" href)="\.\/([\w.-]+)(?:\?[^"]*)?"[^>]*>/g, (tag, file) => {
      if (!assets.has(file)) throw new Error('Unlisted asset ' + file);
      const digest = createHash('sha384').update(readFileSync(new URL(file, root))).digest('base64');
      return tag.replace(/ crossorigin="anonymous"/g, '').replace(/ integrity="[^"]*"/g, '').slice(0, -1) + ' crossorigin="anonymous" integrity="sha384-' + digest + '">';
    });
}

export function stampAssets(html) {
  const versions = html.replace(/((?:src|srcset|href|data-(?:mobile-)?(?:dark-)?(?:webm|mp4|frames|plates|seal|spin|motion384|motion640|motion896|motion1024|motion-full|poster640|poster-full|motion-poster|auto-light|auto-dark))="\.\/)([^"?#]+)(?:\?v=[0-9a-f]{12})?(")/g, (original, prefix, path, end) => {
    if (!assets.has(path)) return original;
    return `${prefix}${path}?v=${assetHash(path)}${end}`;
  });
  const responsive = versions.replace(/srcset="([^"]+)"/g, (tag, list) => {
    const stamped = list.replace(/\.\/(media\/oi3-(?:finance|hero-v8)-[\w-]+\.webp)(?:\?v=[0-9a-f]{12})?(?=\s+\d+w)/g, (original, path) => {
      if (!assets.has(path)) throw new Error('Unlisted responsive asset ' + path);
      return './' + path + '?v=' + assetHash(path);
    });
    return 'srcset="' + stamped + '"';
  });
  return staticSecurity(responsive).replace(/(<meta property="og:image" content="https?:\/\/[^"]+\/media\/cover\.jpg)(?:\?v=[0-9a-f]{12})?(")/,
    (_, prefix, end) => `${prefix}?v=${assetHash('media/cover.jpg')}${end}`);
}

if (import.meta.main) {
  for (const name of ['index.html', 'privacy.html', 'consent.html']) {
    const page = new URL(name, root);
    const current = readFileSync(page, 'utf8');
    const stamped = stampAssets(current);
    if (process.argv.includes('--check')) {
      if (current !== stamped) throw new Error(`Refresh asset versions in ${name}.`);
    } else writeFileSync(page, stamped);
  }
}
