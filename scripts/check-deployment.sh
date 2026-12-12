#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "$0")/.."
umask 077
scratch=$(mktemp -d)
project="buh-smoke-$(openssl rand -hex 5)"
compose=(env -u SITE_DOMAIN -u PUBLIC_ORIGIN -u OPERATOR_ADDRESS -u PRIVACY_EMAIL
  -u RETENTION_DAYS -u ADMIN_PASSWORD -u MAX_CHAT_URL
  docker compose --project-name "$project" --env-file "$scratch/test.env"
  -f compose.yaml -f "$scratch/test.yaml")
cleanup() {
  local status=$?
  if (( status != 0 )); then
    "${compose[@]}" ps -a >&2 || true
    "${compose[@]}" logs --tail 8 proxy site >&2 || true
  fi
  "${compose[@]}" down --volumes --remove-orphans >&2 || true
  rm -rf -- "$scratch"
}
trap cleanup EXIT

cat > "$scratch/test.env" <<ENV
SITE_DOMAIN=smoke.buh.test
PUBLIC_ORIGIN=https://smoke.buh.test
OPERATOR_ADDRESS=Smoke test
PRIVACY_EMAIL=launch-check@example.test
RETENTION_DAYS=90
LEADS_ENABLED=false
ADMIN_PASSWORD=$(openssl rand -hex 32)
ENV
# Use the production proxy rules with a temporary local certificate instead of public ACME.
awk '1; /^\{\$SITE_DOMAIN\} \{/ { print "\ttls internal" }' Caddyfile > "$scratch/Caddyfile"
chmod 0644 "$scratch/Caddyfile"
cat > "$scratch/test.yaml" <<YAML
services:
  site:
    tmpfs:
      - /backups:mode=0700,uid=1000,gid=1000,noexec,nosuid,nodev
  proxy:
    ports: !override []
    volumes:
      - $scratch/Caddyfile:/etc/caddy/Caddyfile:ro
    networks:
      default:
        aliases: [smoke.buh.test]
networks:
  default:
    internal: true
YAML

LEADS_ENABLED=false "${compose[@]}" up -d --wait --wait-timeout 60 --build
for i in {1..15}; do
  if "${compose[@]}" cp proxy:/data/caddy/pki/authorities/local/root.crt "$scratch/root.crt" 2>/dev/null; then
    break
  fi
  sleep 1
done
chmod 0644 "$scratch/root.crt"
id=$(node -p 'crypto.randomUUID()')

check_http() {
  "${compose[@]}" run --rm --no-deps -T --volume "$scratch/root.crt:/tmp/smoke-root.crt:ro" \
    -e NODE_EXTRA_CA_CERTS=/tmp/smoke-root.crt -e SMOKE_PHASE="$1" -e SMOKE_ID="$id" \
    site node --input-type=module - <<'NODE'
import assert from 'node:assert/strict';
const origin = process.env.PUBLIC_ORIGIN;
const id = process.env.SMOKE_ID;
const route = (path, options) => fetch(origin + path, { signal: AbortSignal.timeout(10000), ...options });
const health = await route('/health');
assert.equal(health.status, 200);
assert.deepEqual(await health.json(), { ok: true });
const home = await route('/');
assert.equal(home.status, 200);
assert.match(home.headers.get('content-security-policy'), /frame-ancestors 'none'/);
assert.equal(home.headers.get('strict-transport-security'), 'max-age=31536000');
const html = await home.text();
const consentVersion = html.match(/data-consent-version="([^"]+)"/)[1];
const lead = { id, name: 'Smoke test', phone: '+79995551234', service: 'acc', consent: true, consentVersion };
const send = () => route('/api/leads', {
  method: 'POST', headers: { origin, 'content-type': 'application/json' }, body: JSON.stringify(lead),
});
const auth = `Basic ${Buffer.from('admin:' + process.env.ADMIN_PASSWORD).toString('base64')}`;
const admin = () => route('/admin', { headers: { authorization: auth } });
if (process.env.SMOKE_PHASE === 'closed') {
  assert.match(html, /<form hidden id="leadForm"/);
  assert.equal((await send()).status, 404);
  assert.equal((await route('/admin')).status, 401);
  assert.doesNotMatch(await (await admin()).text(), new RegExp(id));
} else if (process.env.SMOKE_PHASE === 'open') {
  assert.match(html, /<form hidden data-enabled id="leadForm"/);
  const oversized = await route('/api/leads', {
    method: 'POST', headers: { origin, 'content-type': 'application/json' }, body: ' '.repeat(8193),
  });
  assert.equal(oversized.status, 413);
  const accepted = await send();
  assert.equal(accepted.status, 201);
  assert.deepEqual(await accepted.json(), { id });
  assert.equal((await send()).status, 200);
  const staffPage = await route('/admin', { headers: { authorization: auth, 'accept-encoding': 'gzip' } });
  assert.equal(staffPage.headers.get('cache-control'), 'no-store');
  assert.equal(staffPage.headers.get('content-encoding'), null);
  assert.match(await staffPage.text(), new RegExp(id));
} else {
  assert.match(html, /<form hidden id="leadForm"/);
  assert.match(await (await admin()).text(), new RegExp(id));
}
console.log(`HTTPS and lead intake status verified: ${process.env.SMOKE_PHASE}`);
NODE
}

check_http closed
LEADS_ENABLED=true "${compose[@]}" up -d --wait --wait-timeout 60 site
check_http open

# Open the snapshot separately while the service is running.
"${compose[@]}" exec -T site node -e 'if (process.getuid() === 0) process.exit(1)'
"${compose[@]}" exec -T site sh -c 'test ! -w /app/server.mjs'
"${compose[@]}" exec -T site node scripts/backup-leads.mjs /backups/smoke.sqlite
"${compose[@]}" exec -T site node --input-type=module -e '
  import { DatabaseSync } from "node:sqlite";
  const copy = new DatabaseSync("/backups/smoke.sqlite", { readOnly: true });
  try {
    if (copy.prepare("SELECT count(*) AS count FROM leads WHERE id = ?").get(process.argv[1]).count !== 1) process.exitCode = 1;
  } finally { copy.close(); }
' "$id"
LEADS_ENABLED=false "${compose[@]}" up -d --wait --wait-timeout 60 --force-recreate site
check_http restarted
printf '%s\n' 'HTTPS, security headers, lead intake, admin access, backup and data after restart verified.'
