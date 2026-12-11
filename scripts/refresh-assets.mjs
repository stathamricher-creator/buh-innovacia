import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';

const root = new URL('../', import.meta.url);
const assets = new Set([
  'main.css', 'service-page.css', 'theme.js', 'attribution.js',
  'interface.js', 'chooser.js', 'site.js', 'media/logo.webp', 'media/icon.png',
]);

export function stampAssets(html) {
  return html.replace(/((?:src|href)="\.\/)([^"?#]+)(?:\?v=[0-9a-f]{12})?(")/g, (original, prefix, path, end) => {
    if (!assets.has(path)) return original;
    const hash = createHash('sha256').update(readFileSync(new URL(path, root))).digest('hex').slice(0, 12);
    return `${prefix}${path}?v=${hash}${end}`;
  });
}

if (import.meta.main) {
  const page = new URL('index.html', root);
  const current = readFileSync(page, 'utf8');
  const stamped = stampAssets(current);
  if (process.argv.includes('--check')) {
    if (current !== stamped) throw new Error('Refresh the homepage asset versions.');
  } else writeFileSync(page, stamped);
}
