import { readFileSync, writeFileSync } from 'node:fs';
import { transform } from 'lightningcss';

const tokens = readFileSync(new URL('../styles/tokens.css', import.meta.url));
const check = process.argv.includes('--check');
for (const name of ['main.css', 'pages.css', 'service-page.css']) {
  const source = new URL(`../styles/${name}`, import.meta.url);
  const target = new URL(`../${name}`, import.meta.url);
  // Service pages already load main.css.
  const input = name === 'service-page.css' ? readFileSync(source) : Buffer.concat([tokens, readFileSync(source)]);
  const { code } = transform({ filename: name, code: input, minify: true });
  if (check) {
    if (!readFileSync(target).equals(code)) throw new Error(`Rebuild ${name} with npm run build:styles`);
  } else {
    writeFileSync(target, code);
  }
}
