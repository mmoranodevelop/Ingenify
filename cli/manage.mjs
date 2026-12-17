import { createHash } from 'node:crypto';
import { cpSync, lstatSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, realpathSync,
  renameSync, rmSync, rmdirSync, symlinkSync, unlinkSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { adapter } from './hosts.mjs';

export const root = fileURLToPath(new URL('../', import.meta.url));
const json = file => JSON.parse(readFileSync(file, 'utf8'));
export const version = json(join(root, 'package.json')).version;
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

function validate(folder, host, expected) {
  const manifest = { claude: '.claude-plugin/plugin.json', antigravity: '.antigravity-plugin/plugin.json',
    cursor: '.cursor-plugin/plugin.json', gemini: 'gemini-extension.json' }[host.bundle] ?? 'plugin.json';
  check(json(join(folder, manifest)).version === expected, 'Plugin version mismatch');
  const core = join(folder, 'skills/ingenify');
  for (const item of ['SKILL.md', '../ingenify-scale/SKILL.md', 'scripts/ingenify.py', 'references/flows.json',
                      'references/procedures/independent-review/procedure.md', 'templates/ci/verify.py']) {
    check(stat(join(core, item))?.isFile(), 'Missing workflow component ' + item);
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
    validate(join(temp, path), c.host, version);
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
  validate(c.folder, c.host, info.version);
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
  for (const [link, target] of c.links) symlinkSync(target, link, process.platform === 'win32' ? 'junction' : 'dir');
}

function detach(c) {
  if (c.name === 'portable') {
    for (const [link, target] of c.links) {
      if (stat(link)?.isSymbolicLink() && realpathSync(link) === target) unlinkSync(link);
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
    if (action !== 'uninstall' && previous.version === version) return 'already verified ' + version;
    check(action !== 'install', 'Use update to replace ' + previous.version);
  }
  if (action === 'uninstall') {
    detach(c);
    rmSync(c.source, { recursive: true });
    return 'uninstalled';
  }
  const next = stage(c);
  const backup = join(c.base, 'previous');
  if (previous) {
    check(!stat(backup), 'Inspect retained backup ' + backup);
    if (c.name !== 'portable') detach(c);
    renameSync(c.source, backup);
  }
  try {
    renameSync(next, c.source);
    if (c.name === 'portable') mkdirSync(c.skills, { recursive: true });
    if (!previous || c.name !== 'portable') register(c);
    verify(c, version);
  } catch (error) {
    // Only undo registrations pointing to this exact installer-owned directory.
    try {
      if (stat(c.source)) {
        if (!previous || c.name !== 'portable') detach(c);
        renameSync(c.source, next);
      }
      if (previous) {
        renameSync(backup, c.source);
        if (c.name !== 'portable') register(c);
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
    check(!['ingenify','ingenify-scale'].some(n => stat(join(c.home, dir, 'skills', n))),
      'Existing portable skills found. Remove them with the original manager before installing a native copy.');
  }
  mkdirSync(c.base, { recursive: true, mode: 0o700 });
  const lock = join(c.base, '.lock');
  mkdirSync(lock);
  try { return change(c, action); }
  finally { rmdirSync(lock); }
}
