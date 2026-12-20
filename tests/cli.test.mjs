import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { test } from 'node:test';
import { PassThrough } from 'node:stream';
import { pick } from '../cli/selection.mjs';
import { mkdtempSync, rmSync, existsSync, readdirSync, readFileSync, mkdirSync, writeFileSync, symlinkSync, cpSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { client, directory, manage, version } from '../cli/manage.mjs';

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

test('the offline catalog finds individual skills by goal without installing', t => {
  const home = fixture(t);
  const hits = run(home, ['skills', 'unslop']);
  assert.match(hits, /· writing —/);
  assert.match(hits, /· plain-code —/);
  assert.match(run(home, ['skills', 'mockup']), /· interface-design —/);
  for (const term of ['ui/ux','accessibilita','ingenify:interface-design','ingenify-interface-design']) {
    assert.match(run(home, ['skills', term]), /1 direct skill\nDesign · interface-design —/);
  }
  assert.match(run(home, ['skills', 'chiarisci', 'prompt']), /· clarify-request —/);
  assert.match(run(home, ['skills', 'no-such-tool']), /0 direct skills/);
  assert.doesNotMatch(run(home, ['skills']), /· independent-review —/);
  assert.ok(!existsSync(join(home,'.ingenify-tools')));
});

test('portable catalog avoids generic names and preserves unrelated skills', t => {
  const home = fixture(t);
  const c = client('portable', home);
  const other = join(c.skills, 'writing');
  mkdirSync(other, { recursive: true });
  writeFileSync(join(other, 'SKILL.md'), 'owned by someone else');
  manage(c, 'install');
  for (const [skill, row] of Object.entries(directory)) {
    const name = ['ingenify', 'ingenify-scale'].includes(skill) ? skill : 'ingenify-' + skill;
    const file = join(c.skills, name, 'SKILL.md');
    assert.equal(existsSync(file), !row.needs, name);
    if (!row.needs) assert.ok(readFileSync(file, 'utf8').includes('name: ' + name + '\n'));
  }
  manage(c, 'uninstall');
  assert.equal(readFileSync(join(other, 'SKILL.md'), 'utf8'), 'owned by someone else');
  assert.deepEqual(readdirSync(c.skills), ['writing']);
  mkdirSync(join(c.skills, 'ingenify-writing'));
  assert.throws(() => manage(c, 'install'), /Existing portable skill/);
  assert.ok(!existsSync(join(c.skills, 'ingenify')));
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

test('multi-client CLI accepts comma lists and repeated flags and rejects ambiguous input', t => {
  const home = fixture(t);
  const bin = join(home, 'bin');
  mkdirSync(bin);
  for (const name of ['codex', 'claude', 'grok', 'cursor-agent', 'agy', 'gemini']) {
    symlinkSync(process.execPath, join(bin, name));
  }
  const check = (args, status = 0) => {
    const r = spawnSync(process.execPath, [cli, ...args, '--dry-run'], {
      cwd: home, env: { ...process.env, PATH: bin, HOME: home, USERPROFILE: home }, encoding: 'utf8', input: ''
    });
    assert.equal(r.status, status, r.stderr);
    return r.stdout + r.stderr;
  };
  assert.match(check(['--only','codex,claude','--only','codex']), /install · codex, claude ·/);
  assert.match(check(['update','--only','claude','--only','codex']), /update · claude, codex ·/);
  assert.match(check(['uninstall','--only','grok,cursor']), /uninstall · grok ·/);
  assert.match(check(['--all']), /install · codex, claude, grok, antigravity, gemini ·/);
  mkdirSync(join(home,'.ingenify-tools','cursor','source'), {recursive:true});
  assert.match(check(['--only','cursor,grok']), /install · cursor ·/);
  for (const pair of ['codex,','codex,wildcard',',claude','codex,portable','']) {
    assert.match(check(['--only', pair], 1), /Clients:|portable separately/);
  }
  assert.match(check(['--all','--only','codex,claude'], 1), /Clients:/);
  assert.match(check([], 1), /terminal is required/);
  assert.ok(!existsSync(join(home, '.ingenify-tools', 'codex')));
});

test('partial failures are reported per client and targeted doctor checks fail closed', t => {
  const home = fixture(t);
  const bin = join(home, 'bin');
  mkdirSync(bin);
  for (const name of ['codex', 'claude']) {
    writeFileSync(join(bin,name), '#!/bin/sh\necho "[]"\n', {mode:0o755});
  }
  const r = spawnSync(process.execPath, [cli, 'doctor', '--only', 'codex,claude'], {
    cwd: home, env: { ...process.env, PATH: bin, HOME: home }, encoding: 'utf8', input: ''
  });
  assert.equal(r.status, 1);
  assert.match(r.stderr, /Unsupported plugin inventory for codex/);
  assert.match(r.stdout, /claude · available/);
  assert.match(r.stderr, /Needs attention: codex, claude/);
  assert.equal(existsSync(join(home,'.ingenify-tools')), false);
});

test('interactive picker toggles clients, selects all, cancels and restores the terminal', async t => {
  const term = process.env.TERM;
  t.after(() => { if (term === undefined) delete process.env.TERM; else process.env.TERM = term; });
  process.env.TERM = 'xterm';
  async function press(keys, clients = ['codex','claude','grok']) {
    const input = Object.assign(new PassThrough(), {
      isTTY:true, isRaw:false, setRawMode(v) { this.isRaw = v; }
    });
    const output = Object.assign(new PassThrough(), { isTTY:true, columns:80, rows:24 });
    const result = pick(clients, input, output);
    input.write(keys);
    const selection = await result;
    assert.equal(input.isRaw, false);
    assert.equal(input.listenerCount('keypress'), 0);
    return selection;
  }
  assert.deepEqual(await press(' \x1b[B \r'), ['codex','claude']);
  assert.deepEqual(await press('a\r'), ['codex','claude','grok']);
  assert.deepEqual(await press('\x1b[A \r'), ['codex','claude','grok']);
  assert.deepEqual(await press('a \r'), ['claude','grok']);
  assert.deepEqual(await press('aa\r \r'), ['codex']);
  assert.deepEqual(await press('a\x1b[A\x1b[A \r'), ['portable']);
  assert.deepEqual(await press(' \r', []), ['portable']);
  assert.deepEqual(await press('a\x03'), []);
  assert.deepEqual(await press(' q'), []);
});
