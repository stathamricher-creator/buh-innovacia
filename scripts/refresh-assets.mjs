import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';

const root = new URL('../', import.meta.url);
const assets = new Set([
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
  'interface.js', 'chooser.js', 'site.js', 'media/logo.webp', 'media/icon.png', 'media/max-qr.svg', 'media/apple-touch-icon.png',
]);

function assetHash(path) {
  return createHash('sha256').update(readFileSync(new URL(path, root))).digest('hex').slice(0, 12);
}

export function stampAssets(html) {
  const versions = html.replace(/((?:src|srcset|href|data-turn)="\.\/)([^"?#]+)(?:\?v=[0-9a-f]{12})?(")/g, (original, prefix, path, end) => {
    if (!assets.has(path)) return original;
    return `${prefix}${path}?v=${assetHash(path)}${end}`;
  });
  return versions.replace(/(<meta property="og:image" content="https?:\/\/[^"]+\/media\/cover\.jpg)(?:\?v=[0-9a-f]{12})?(")/,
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
