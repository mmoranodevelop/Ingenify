import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { test } from 'node:test';
import { mkdtempSync, rmSync, existsSync, readFileSync, mkdirSync, writeFileSync, symlinkSync, cpSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { client, manage, version } from '../cli/manage.mjs';

const cli = fileURLToPath(new URL('../cli/ingenify.mjs', import.meta.url));
function fixture(t) {
  const home = mkdtempSync(join(tmpdir(), 'ingenify-client-'));
  t.after(() => rmSync(home, { recursive: true, force: true }));
  return home;
}
function run(home, args, script = cli) {
  const result = spawnSync(process.execPath, [script, ...args], { cwd: home, encoding: 'utf8',
    env: { ...process.env, HOME: home, USERPROFILE: home }, input: '' });
  assert.equal(result.status, 0, result.stderr + result.stdout);
  return result.stdout;
}

test('no changes before a choice, reject untrusted options', t => {
  const home = fixture(t);
  const c = client('portable', home);
  assert.match(run(home, ['install','--only','portable','--dry-run']), /Managed files/);
  assert.throws(() => run(home, ['install','--only','portable']), /terminal is required/);
  assert.throws(() => run(home, ['--only','../home','--yes']), /Clients/);
  assert.throws(() => run(home, ['--all','--only','portable']), /Clients/);
  assert.equal(existsSync(c.base), false);
});

test('portable installation outlives npx, preserves user data and validates upgrades', t => {
  const home = fixture(t);
  const opts = ['--only','portable','--yes'];
  const c = client('portable', home);
  run(home, ['install', ...opts]);
  assert.match(run(home, ['install', ...opts]), /already verified/);
  assert.match(run(home, ['doctor','--only','portable']), /verified/);
  const core = join(c.skills, 'ingenify');
  assert.ok(existsSync(join(core, 'references/roles/reviewer.md')));
  assert.ok(existsSync(join(core, 'scripts/ingenify.py')));
  writeFileSync(join(core, 'local.txt'), 'private');
  assert.throws(() => run(home, ['uninstall', ...opts]), /Local changes/);
  rmSync(join(core, 'local.txt'));
  mkdirSync(join(home,'.ingenify'));
  writeFileSync(join(home,'.ingenify/run.json'), 'private');
  run(home, ['uninstall', ...opts]);
  assert.equal(existsSync(core), false);
  assert.equal(readFileSync(join(home,'.ingenify/run.json'), 'utf8'), 'private');
});

test('a different bundled version can update without stale npx references', t => {
  const home = fixture(t);
  const old = join(home, 'old');
  for (const name of ['cli', 'package.json', 'plugins/openai']) cpSync(resolve(name), join(old, name), { recursive: true });
  for (const file of ['package.json','plugins/openai/plugin.json']) {
    const path = join(old, file);
    writeFileSync(path, readFileSync(path, 'utf8').replace(version, '0.9.9'));
  }
  const opts = ['--only','portable','--yes'];
  run(home, ['install', ...opts], join(old,'cli/ingenify.mjs'));
  rmSync(old, { recursive: true });
  assert.match(run(home, ['doctor','--only','portable']), /0\.9\.9/);
  assert.match(run(home, ['update', ...opts]), new RegExp(version));
  run(home, ['uninstall', ...opts]);
});

test('unmanaged and linked destinations stay untouched', t => {
  const home = fixture(t);
  const c = client('portable', home);
  mkdirSync(join(c.skills, 'ingenify'), { recursive: true });
  for (const action of ['install','update','uninstall']) assert.throws(() => manage(c, action), /Existing installation/);
  const other = fixture(t);
  symlinkSync(home, join(other, '.ingenify-tools'), 'dir');
  assert.throws(() => client('codex', other), /Unsafe/);
});

test('a failed native registration does not report success or remove another source', t => {
  const home = fixture(t);
  const c = client('codex', home);
  let removed = false;
  Object.assign(c, { bin: 'mock', marketplace: () => undefined, detect: () => undefined,
    register: () => { throw Error('mock rejection'); }, unregister: () => { removed = true; }, removeCatalog() {} });
  assert.throws(() => manage(c, 'install'), /mock rejection/);
  assert.equal(removed, false);
  assert.equal(existsSync(c.source), false);
});
