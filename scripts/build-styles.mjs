import { readFileSync, writeFileSync } from 'node:fs';
import { transform } from 'lightningcss';

const check = process.argv.includes('--check');
for (const name of ['main.css', 'pages.css', 'service-page.css']) {
  const source = new URL(`../styles/${name}`, import.meta.url);
  const target = new URL(`../${name}`, import.meta.url);
  const { code } = transform({ filename: name, code: readFileSync(source), minify: true });
  if (check) {
    if (!readFileSync(target).equals(code)) throw new Error(`Rebuild ${name} with npm run build:styles`);
  } else {
    writeFileSync(target, code);
  }
}
