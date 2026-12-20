#!/usr/bin/env node
import { existsSync, realpathSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { homedir } from 'node:os';
import { parseArgs } from 'node:util';
import { client, describe, directory, manage, version } from './manage.mjs';
import { executable, hosts, python } from './hosts.mjs';
import { ask, pick, targets } from './selection.mjs';

const names = Object.keys(hosts);
const help = [
  'Ingenify ' + version + ' · engineering workflows for your coding assistant',
  'ingenify [install|doctor|update|uninstall] [--only CLIENT,... | --all] [--yes] [--dry-run]',
  'ingenify skills [search terms]   Search the bundled catalog without installing anything.',
  'Clients: ' + names.join(', '),
  'No arguments opens a multi-select menu. Space toggles a client, A selects all, Enter reviews.',
  'Use --only codex,claude or repeat --only. Use --all for every detected native client.',
  'Installs apply to this user across projects. Choose --only portable separately for ~/.agents/skills.',
  'Use --yes only after reviewing the bundled plugin. Your host may still ask for trust.'
].join('\n');

function groupSharedRegistry(selected, home) {
  if (!selected.includes('cursor') || !selected.includes('grok')) return selected;
  const cursor = client('cursor', home);
  const grok = client('grok', home);
  if (!cursor.bin || !grok.bin) return selected;
  const shared = realpathSync(cursor.bin) === realpathSync(grok.bin) ||
    spawnSync(cursor.bin, ['--version'], { encoding: 'utf8', cwd: home, timeout: 5000 }).stdout?.includes('[unified]');
  if (!shared) return selected;
  // Reuse the original manager. Its receipt and registration are verified by manage/describe.
  const owner = existsSync(cursor.source) ? 'cursor' : 'grok';
  console.log('Shared Grok/Cursor registry. Using ' + owner + ' once.');
  return selected.filter(n => !['cursor','grok'].includes(n) || n === owner);
}

function showSkills(words) {
  const normalize = value => value.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '');
  const tokens = normalize(words.join(' ')).split(/[\s/:]+/).filter(Boolean);
  const hits = Object.entries(directory).filter(([name, row]) =>
    !row.needs && tokens.every(term => normalize('ingenify ' + name + ' ingenify-' + name + ' ' +
      row.group + ' ' + row.search + ' ' + row.example).includes(term)));
  console.log('Ingenify · ' + hits.length + (hits.length === 1 ? ' direct skill' : ' direct skills'));
  for (const [name, row] of hits) console.log(row.group + ' · ' + name + ' — ' + row.example);
  if (!hits.length) console.log('Try ingenify skills without a filter.');
  console.log('Portable shortcuts use ingenify- before the name. The main entries stay ingenify and ingenify-scale.');
}

async function main() {
  const { values, positionals } = parseArgs({ allowPositionals: true, options: {
    only: { type: 'string', multiple: true }, all: { type: 'boolean' }, yes: { type: 'boolean', short: 'y' },
    'dry-run': { type: 'boolean' }, help: { type: 'boolean', short: 'h' }, version: { type: 'boolean', short: 'v' }
  } });
  if (values.help) return console.log(help);
  if (values.version) return console.log(version);
  const action = positionals[0] ?? 'install';
  if (action === 'skills' && !Object.keys(values).length) return showSkills(positionals.slice(1));
  if (!['doctor', 'install', 'update', 'uninstall'].includes(action) || positionals.length > 1 ||
      (values.only && values.all)) throw Error(help);

  const home = realpathSync(homedir());
  const detected = names.filter(n => hosts[n].bin && executable(hosts[n].bin));
  console.log('Ingenify ' + version + ' · Python ' + python());
  const inventory = action === 'doctor' && !values.only && !values.all;
  let selected;
  if (values.only) selected = targets(values.only, names);
  else if (values.all) {
    if (!detected.length) throw Error('No native client found. Try --only portable.');
    selected = detected;
  } else if (inventory) selected = names;
  else selected = await pick(detected);
  if (!selected.length) return console.log('Cancelled');
  if (!inventory) selected = groupSharedRegistry(selected, home);

  if (action !== 'doctor') {
    const missing = selected.filter(n => hosts[n].bin && !detected.includes(n));
    if (missing.length) throw Error('Client CLI not found: ' + missing.join(', ') + '. Run ingenify doctor.');
    console.log(action + ' · ' + selected.join(', ') + ' · user profile ' + home);
    console.log('Managed files: ~/.ingenify-tools/<client>/source. Portable links: ~/.agents/skills.');
    if (action !== 'uninstall') console.log('Includes workflow instructions, nine roles and local Python tools. Trust only reviewed code.');
    if (values['dry-run']) return;
    if (!values.yes && !/^y(es)?$/i.test(await ask('Proceed? [y/N] '))) return console.log('Cancelled');
  }
  const failed = [];
  for (const name of selected) {
    try {
      const c = client(name, home);
      const status = action === 'doctor' ? describe(c) : manage(c, action);
      console.log(name + ' · ' + status);
      if (action === 'doctor' && !inventory && !status.startsWith('verified ')) failed.push(name);
    } catch (error) {
      console.error(name + ' · ' + error.message);
      failed.push(name);
    }
  }
  if (failed.length) {
    process.exitCode = 1;
    if (selected.length > 1) console.error('Needs attention: ' + failed.join(', '));
  }
  if (['install','update'].includes(action) && failed.length < selected.length) {
    console.log('Restart the installed clients. Search for Ingenify or run npx ingenify skills mockup. Try “Show me the Ingenify skills for code review.”');
    if (selected.includes('claude') && !failed.includes('claude')) console.log('Claude Code: /ingenify:ingenify followed by your goal.');
  }
}
main().catch(error => { console.error(error.message); process.exitCode = 1; });
