import { createHash } from 'node:crypto';
import { cpSync, lstatSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, realpathSync,
  renameSync, rmSync, rmdirSync, symlinkSync, unlinkSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { adapter } from './hosts.mjs';

export const root = fileURLToPath(new URL('../', import.meta.url));
const json = file => JSON.parse(readFileSync(file, 'utf8'));
export const version = json(join(root, 'package.json')).version;
export const directory = json(join(root, 'plugins/openai/skills/ingenify/references/catalog.json'));
const portableName = name => ['ingenify', 'ingenify-scale'].includes(name) ? name : 'ingenify-' + name;
const direct = index => Object.keys(index).filter(name => !index[name].needs);
const receipt = '.installed.json';
const stat = p => lstatSync(p, { throwIfNoEntry: false });
const check = (ok, message) => { if (!ok) throw Error(message); };

function digest(dir) {
  const hash = createHash('sha256');
  function visit(base) {
    for (const file of readdirSync(join(dir, base)).sort()) {
      const rel = join(base, file);
      if (rel === receipt) continue;
      const path = join(dir, rel);
      const entry = lstatSync(path);
      check(entry.isFile() || entry.isDirectory(), 'Unexpected link or device in ' + path);
      hash.update(rel + '\0');
      if (entry.isDirectory()) visit(rel);
      else hash.update(createHash('sha256').update(readFileSync(path)).digest());
    }
  }
  visit('');
  return hash.digest('hex');
}

function validate(folder, host, expected, portable, legacy = false) {
  const manifest = { claude: '.claude-plugin/plugin.json', antigravity: '.antigravity-plugin/plugin.json',
    cursor: '.cursor-plugin/plugin.json', gemini: 'gemini-extension.json' }[host.bundle] ?? 'plugin.json';
  check(json(join(folder, manifest)).version === expected, 'Plugin version mismatch');
  const core = join(folder, 'skills/ingenify');
  for (const item of ['SKILL.md', '../ingenify-scale/SKILL.md', 'scripts/ingenify.py', 'references/flows.json',
                      'references/procedures/independent-review/procedure.md', 'templates/ci/verify.py']) {
    check(stat(join(core, item))?.isFile(), 'Missing workflow component ' + item);
  }
  const index = join(core, 'references/catalog.json');
  if (!legacy || stat(index)) {
    const names = direct(json(index)).map(n => portable ? portableName(n) : n);
    const skills = join(folder, 'skills');
    check(names.length === readdirSync(skills).length, 'Incomplete skill catalog');
    for (const n of names) {
      check(/^[a-z][a-z0-9-]*$/.test(n) && stat(join(skills, n, 'SKILL.md'))?.isFile(),
        'Missing skill ' + n);
    }
  }
  const roles = ['openai', 'gemini'].includes(host.bundle) ? join(core, 'references/roles') : join(folder, 'agents');
  check(readdirSync(roles).filter(role => role.endsWith('.md')).length === 9, 'Incomplete agent roles');
}

export function client(name, home) {
  const base = join(home, '.ingenify-tools', name);
  for (const dir of [dirname(base), base, join(base, 'source')]) {
    check(!stat(dir) || stat(dir).isDirectory(), 'Unsafe installation directory ' + dir);
  }
  return { ...adapter(name, home, join(base, 'source')), base, home };
}

function stage(c) {
  const temp = mkdtempSync(join(c.base, 'prepare-'));
  try {
    const path = join('plugins', c.host.bundle);
    cpSync(join(root, path), join(temp, path), { recursive: true, errorOnExist: true, force: false });
    if (c.host.catalog) cpSync(join(root, c.host.catalog), join(temp, c.host.catalog));
    if (c.name === 'portable') {
      for (const n of direct(directory)) {
        const name = portableName(n);
        check(/^[a-z][a-z0-9-]*$/.test(n), 'Invalid skill name');
        const dir = join(temp, path, 'skills');
        if (n !== name) renameSync(join(dir, n), join(dir, name));
        const doc = join(dir, name, 'SKILL.md');
        const body = readFileSync(doc, 'utf8').replace('name: ' + n + '\n', 'name: ' + name + '\n')
          .replace('the installed plugin root', 'the parent of this shared skills directory');
        writeFileSync(doc, body);
      }
    }
    validate(join(temp, path), c.host, version, c.name === 'portable');
    writeFileSync(join(temp, receipt), JSON.stringify({ version, client: c.name, hash: digest(temp) }), { flag: 'wx' });
    return temp;
  } catch (e) {
    rmSync(temp, { recursive: true, force: true });
    throw e;
  }
}

function managed(c) {
  if (!stat(c.source)) return;
  const stamp = join(c.source, receipt);
  check(stat(stamp)?.isFile(), 'Missing installer receipt. Inspect ' + c.source);
  const info = json(stamp);
  check(info.client === c.name && digest(c.source) === info.hash, 'Local changes detected. Inspect ' + c.source);
  validate(c.folder, c.host, info.version, c.name === 'portable', true);
  return info;
}

function verify(c, expected) {
  const item = c.detect();
  check(item?.owned && item.enabled && (c.name === 'portable' || item.version === expected),
    'Client did not confirm the requested version and source');
  if (c.name === 'antigravity') check(digest(item.path) === digest(c.folder), 'Antigravity copy differs from the bundle');
}

export function describe(c) {
  if (c.host.bin && !c.bin) return 'client not found';
  const info = managed(c);
  const item = c.detect();
  if (!info) return item ? 'present outside this installer' : 'available';
  verify(c, info.version);
  return 'verified ' + info.version + ' · ' + (c.name === 'portable' ? c.skills : c.folder);
}

function register(c) {
  if (c.name !== 'portable') return c.register();
  for (const [link, target] of c.links()) symlinkSync(target, link, process.platform === 'win32' ? 'junction' : 'dir');
}

function detach(c) {
  if (c.name === 'portable') {
    for (const [link, target] of c.links()) {
      if (stat(link)?.isSymbolicLink() && realpathSync(link) === realpathSync(target)) unlinkSync(link);
    }
    return;
  }
  const item = c.detect();
  if (item) {
    check(item.owned, 'Client source changed. Resolve manually.');
    c.unregister();
    check(!c.detect(), 'Client still lists the plugin');
  }
  c.removeCatalog();
}

function change(c, action) {
  const previous = managed(c);
  const active = c.detect();
  if (c.name === 'portable') {
    for (const folder of [dirname(c.skills), c.skills]) check(!stat(folder) || stat(folder).isDirectory(), 'Unsafe ' + folder);
  }
  if (!previous) {
    check(!active, 'Existing installation. Use its original manager to update or remove it.');
    check(!c.marketplace(), 'Unmanaged catalog. Review the existing installation.');
    if (action === 'uninstall') return 'already absent';
    check(action === 'install', 'Install first');
  } else {
    verify(c, previous.version);
    c.marketplace();
    if (action !== 'uninstall' && previous.version === version &&
        stat(join(c.folder, 'skills/ingenify/references/catalog.json'))) return 'already verified ' + version;
    check(action !== 'install', 'Use update to replace ' + previous.version);
  }
  if (action === 'uninstall') {
    detach(c);
    rmSync(c.source, { recursive: true });
    return 'uninstalled';
  }
  if (c.name === 'portable') {
    const owned = new Set(previous ? c.links().map(([path]) => path) : []);
    for (const name of direct(directory).map(portableName)) {
      const path = join(c.skills, name);
      check(owned.has(path) || !stat(path), 'Existing portable skill. Inspect ' + path);
    }
  }
  const next = stage(c);
  const backup = join(c.base, 'previous');
  if (previous) {
    check(!stat(backup), 'Inspect retained backup ' + backup);
    detach(c);
    try { renameSync(c.source, backup); }
    catch (error) {
      register(c);
      throw error;
    }
  }
  try {
    renameSync(next, c.source);
    if (c.name === 'portable') mkdirSync(c.skills, { recursive: true });
    register(c);
    verify(c, version);
  } catch (error) {
    // Only undo registrations pointing to this exact installer-owned directory.
    try {
      if (stat(c.source)) {
        detach(c);
        renameSync(c.source, next);
      }
      if (previous) {
        renameSync(backup, c.source);
        register(c);
        verify(c, previous.version);
      }
      rmSync(next, { recursive: true, force: true });
    } catch (rollback) {
      throw Error(error.message + '. Recovery incomplete. Inspect ' + c.base + ' (' + rollback.message + ')');
    }
    throw error;
  }
  if (previous) rmSync(backup, { recursive: true });
  return 'verified ' + version;
}

export function manage(c, action) {
  check(['install', 'update', 'uninstall'].includes(action), 'Unknown action');
  check(!c.host.bin || c.bin, c.host.bin + ' is not on PATH');
  if (action === 'install' && c.name !== 'portable') {
    const dir = c.name === 'claude' ? '.claude' : '.agents';
    check(!direct(directory).map(portableName).some(n => stat(join(c.home, dir, 'skills', n))),
      'Existing portable skills found. Remove them with the original manager before installing a native copy.');
  }
  mkdirSync(c.base, { recursive: true, mode: 0o700 });
  const lock = join(c.base, '.lock');
  mkdirSync(lock);
  try { return change(c, action); }
  finally { rmdirSync(lock); }
}
