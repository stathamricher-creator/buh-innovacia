import { backup, DatabaseSync } from 'node:sqlite';
import { chmodSync, linkSync, mkdtempSync, realpathSync, rmSync } from 'node:fs';
import { basename, dirname, isAbsolute, join, relative, resolve, sep } from 'node:path';

export async function backupLeads(source, requestedTarget) {
  if (!isAbsolute(requestedTarget) || !requestedTarget.endsWith('.sqlite')) {
    throw new Error('Specify an absolute .sqlite destination outside the site directory.');
  }
  const folder = realpathSync(dirname(requestedTarget));
  const target = join(folder, basename(requestedTarget));
  const siteRoot = resolve(import.meta.dirname, '..');
  const fromSite = relative(siteRoot, target);
  if (!fromSite || (!fromSite.startsWith('..' + sep) && !isAbsolute(fromSite))) {
    throw new Error('The destination must be outside the site directory.');
  }

  const temporary = mkdtempSync(join(folder, '.buh-backup-'));
  const snapshot = join(temporary, 'snapshot.sqlite');
  try {
    const current = new DatabaseSync(resolve(source), { readOnly: true });
    try {
      await backup(current, snapshot);
    } finally {
      current.close();
    }

    const checked = new DatabaseSync(snapshot, { readOnly: true });
    try {
      const row = checked.prepare('PRAGMA quick_check').get();
      if (row.quick_check !== 'ok') throw new Error('SQLite integrity check failed.');
      checked.prepare('SELECT id FROM leads LIMIT 1').get();
    } finally {
      checked.close();
    }

    chmodSync(snapshot, 0o600);
    // Keep an existing backup intact. Linking makes the verified copy visible in one step.
    linkSync(snapshot, target);
    return target;
  } finally {
    rmSync(temporary, { recursive: true, force: true });
  }
}

if (import.meta.main) {
  const target = process.argv[2] ?? '';
  try {
    const result = await backupLeads(process.env.LEADS_DB ?? 'data/leads.sqlite', target);
    console.log(`Создана проверенная резервная копия: ${result}`);
  } catch (error) {
    console.error('Резервная копия не создана:', error.message);
    process.exitCode = 1;
  }
}
