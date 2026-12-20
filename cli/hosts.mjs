// Client-specific inventories and documented user-level plugin operations.
import { accessSync, constants, lstatSync, readdirSync, realpathSync } from 'node:fs';
import { delimiter, join, isAbsolute, resolve } from 'node:path';
import { spawnSync } from 'node:child_process';

export const catalog = 'ingenify-tools';
export const id = 'ingenify@' + catalog;
export const hosts = {
  codex: { bin: 'codex', bundle: 'openai', catalog: '.agents/plugins/marketplace.json' },
  claude: { bin: 'claude', bundle: 'claude', catalog: '.claude-plugin/marketplace.json' },
  grok: { bin: 'grok', bundle: 'grok' },
  cursor: { bin: 'cursor-agent', bundle: 'cursor' },
  antigravity: { bin: 'agy', bundle: 'antigravity' },
  gemini: { bin: 'gemini', bundle: 'gemini' },
  portable: { bundle: 'openai' }
};

export function executable(name) {
  const dirs = (process.env.PATH || '').split(delimiter).filter(d => isAbsolute(d) && resolve(d) !== process.cwd());
  if (name === 'agy' && process.platform === 'darwin') dirs.push('/Applications/Gemini.app/Contents/Helpers');
  for (const dir of dirs) {
    const file = join(dir, process.platform === 'win32' ? name + '.exe' : name);
    try {
      accessSync(file, constants.X_OK);
      if (!lstatSync(file).isDirectory()) return file;
    } catch { /* try next directory */ }
  }
}

export function python() {
  for (const bin of ['python3', 'python']) {
    const file = executable(bin);
    if (!file) continue;
    const r = spawnSync(file, ['-I', '-B', '-c', 'import sys; print(sys.version.split()[0]); sys.exit(sys.version_info < (3,12))'],
      { encoding: 'utf8', timeout: 5000, stdio: ['ignore', 'pipe', 'ignore'] });
    if (r.status === 0) return r.stdout.trim();
  }
  return 'missing 3.12+ (required for local verification)';
}

export function adapter(name, home, source) {
  const host = hosts[name];
  const folder = join(source, 'plugins', host.bundle);
  const skills = join(home, '.agents', 'skills');
  // During an upgrade the active link set comes from the installed bundle, not the new CLI.
  const links = () => {
    const dir = join(folder, 'skills');
    const names = lstatSync(dir, { throwIfNoEntry: false }) ? readdirSync(dir) : ['ingenify', 'ingenify-scale'];
    return names.map(s => [join(skills, s), join(dir, s)]);
  };
  const bin = host.bin && executable(host.bin);
  const command = (args, query = false) => {
    if (!bin) throw Error(host.bin + ' is not on PATH');
    const r = spawnSync(bin, args, { cwd: home, encoding: 'utf8', timeout: query ? 30000 : 180000,
      stdio: query ? ['ignore', 'pipe', 'pipe'] : 'inherit', env: { ...process.env, NO_COLOR: '1' } });
    if (r.status !== 0) throw Error(host.bin + ' ' + args.slice(0, 2).join(' ') + ' failed. Check client access and version.');
    // Gemini 0.74 writes its extension inventory to stderr even on success.
    return query && name === 'gemini' ? r.stdout + '\n' + r.stderr : r.stdout;
  };
  const query = (...args) => JSON.parse(command(['plugin', ...args, '--json'], true));
  const plugin = (...args) => command(['plugin', ...args]);
  const detect = () => {
    if (name === 'portable') {
      const current = links();
      const present = current.filter(([link]) => lstatSync(link, { throwIfNoEntry: false }));
      if (!present.length) return;
      const owned = present.length === current.length && present.every(([link, target]) =>
        lstatSync(link).isSymbolicLink() && realpathSync(link) === realpathSync(target));
      return { owned, enabled: owned };
    }
    if (name === 'gemini') {
      const output = command(['extensions', 'list'], true).replace(/\x1b\[[\d;]*m/g, '');
      const entry = output.split(/^(?=[✓✗✕×✔✖]\s)/mu).find(line => /^[^\w]*ingenify\s+\(/i.test(line));
      if (!entry && /\bingenify\s+\(/i.test(output)) throw Error('Unrecognized Gemini inventory');
      if (!entry) return;
      return { version: entry.match(/ingenify\s+\(([^)]+)\)/i)?.[1], enabled: entry.includes('Enabled (User): true'),
        owned: entry.includes('Source: ' + folder + ' (Type: local)') };
    }
    const items = query('list');
    const list = name === 'codex' ? items.installed : items;
    if (!Array.isArray(list)) throw Error('Unsupported plugin inventory for ' + name);
    const item = list.find(x => x.name === 'ingenify' || x.id?.split('@')[0] === 'ingenify');
    if (!item) return;
    let owned;
    if (name === 'codex') owned = item.pluginId === id && item.source?.path === folder;
    else if (name === 'claude') owned = item.id === id && item.scope === 'user' && item.readFromFolder === folder;
    else if (name === 'antigravity') owned = item.agents?.length === 9 && item.skills?.includes('ingenify-scale');
    else owned = item.source === folder;
    return { version: item.version, owned, enabled: item.enabled ?? (item.status === 'installed'), path: item.path };
  };
  const marketplace = () => {
    if (!host.catalog) return;
    const data = query('marketplace', 'list');
    const item = (data.marketplaces ?? data).find(m => m.name === catalog);
    if (!item) return;
    if ((item.root ?? item.path) !== source) throw Error('Existing ingenify-tools catalog from another source. Keep using its manager.');
    return item;
  };
  function register() {
    if (name === 'claude') return plugin('install', 'ingenify', '--marketplace', source);
    if (name === 'codex') {
      if (!marketplace()) plugin('marketplace', 'add', source);
      return plugin('add', id);
    }
    if (name === 'gemini') return command(['extensions', 'install', folder, '--consent']);
    if (name === 'antigravity') return plugin('install', folder);
    return plugin('install', folder, '--trust');
  }
  function unregister() {
    if (name === 'gemini') return command(['extensions', 'uninstall', 'ingenify']);
    if (name === 'codex') plugin('remove', id);
    else plugin('uninstall', host.catalog ? id : 'ingenify');
  }
  return { name, host, bin, source, folder, skills, links, detect, marketplace, register, unregister,
    removeCatalog() { if (marketplace()) plugin('marketplace', 'remove', catalog); } };
}
