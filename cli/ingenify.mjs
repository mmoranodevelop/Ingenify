#!/usr/bin/env node
import { realpathSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { homedir } from 'node:os';
import { createInterface } from 'node:readline/promises';
import { parseArgs } from 'node:util';
import { client, describe, manage, version } from './manage.mjs';
import { executable, hosts, python } from './hosts.mjs';

const names = Object.keys(hosts);
const help = [
  'Ingenify ' + version + ' · engineering workflows for your coding assistant',
  'ingenify [install|doctor|update|uninstall] [--only CLIENT | --all] [--yes] [--dry-run]',
  'Clients: ' + names.join(', '),
  'No arguments opens a client picker. Use --only for automation.',
  'The portable target uses ~/.agents/skills. --all selects detected native clients.',
  'Use --yes only after reviewing the bundled plugin. Your host may still ask for trust.'
].join('\n');

async function ask(prompt) {
  if (!process.stdin.isTTY) throw Error('A terminal is required. Review --dry-run, then specify --only CLIENT --yes.');
  const ui = createInterface({ input: process.stdin, output: process.stdout });
  try { return (await ui.question(prompt)).trim(); }
  finally { ui.close(); }
}

async function main() {
  const { values, positionals } = parseArgs({ allowPositionals: true, options: {
    only: { type: 'string' }, all: { type: 'boolean' }, yes: { type: 'boolean', short: 'y' },
    'dry-run': { type: 'boolean' }, help: { type: 'boolean', short: 'h' }, version: { type: 'boolean', short: 'v' }
  } });
  if (values.help) return console.log(help);
  if (values.version) return console.log(version);
  const action = positionals[0] ?? 'install';
  if (!['doctor', 'install', 'update', 'uninstall'].includes(action) || positionals.length > 1 ||
      (values.only !== undefined && (!names.includes(values.only) || values.all))) throw Error(help);
  const home = realpathSync(homedir());
  const detected = names.filter(n => hosts[n].bin && executable(hosts[n].bin));
  const options = [...detected, 'portable'];
  console.log('Ingenify ' + version + ' · Python ' + python());
  let selected;
  if (values.only) selected = [values.only];
  else if (action === 'doctor') selected = names;
  else if (values.all) {
    selected = detected;
    if (selected.includes('cursor') && selected.includes('grok')) {
      // The unified cursor-agent and grok binaries share a plugin registry.
      const grok = client('grok', home);
      const cursor = client('cursor', home);
      const sameBinary = realpathSync(cursor.bin) === realpathSync(grok.bin);
      const unified = sameBinary || spawnSync(cursor.bin, ['--version'],
        { encoding: 'utf8', cwd: home, timeout: 5000 }).stdout?.includes('[unified]');
      if (unified) {
        const keep = cursor.detect()?.owned ? 'cursor' : 'grok';
        selected = selected.filter(n => !['cursor','grok'].includes(n) || n === keep);
        console.log('Shared Grok/Cursor registry. Using ' + keep + ' once.');
      }
    }
    if (!selected.length) throw Error('No native client found. Try --only portable.');
  } else {
    console.log(options.map((n, i) => (i + 1) + '. ' + n).join('\n'));
    const choice = await ask('Select one client by number or name: ');
    const name = options[Number(choice) - 1] ?? choice;
    if (!options.includes(name)) throw Error('Select one of the listed clients');
    selected = [name];
  }
  if (action !== 'doctor') {
    console.log(action + ' · ' + selected.join(', ') + ' · user profile ' + home);
    console.log('Managed files: ~/.ingenify-tools/<client>/source. Portable links: ~/.agents/skills.');
    if (action !== 'uninstall') console.log('Includes workflow instructions, nine roles and local Python tools. Trust only reviewed code.');
    if (values['dry-run']) return;
    if (!values.yes && !/^y(es)?$/i.test(await ask('Proceed? [y/N] '))) return console.log('Cancelled');
  }
  for (const name of selected) {
    try {
      const c = client(name, home);
      const status = action === 'doctor' ? describe(c) : manage(c, action);
      console.log(name + ' · ' + status);
      if (action === 'doctor' && values.only && !status.startsWith('verified ')) process.exitCode = 1;
    } catch (error) {
      console.error(name + ' · ' + error.message);
      process.exitCode = 1;
    }
  }
  if (['install','update'].includes(action) && !process.exitCode) {
    console.log('Restart the client. Try “Use Ingenify to review this diff without editing files.”');
    if (selected.includes('claude')) console.log('Claude Code: /ingenify:ingenify followed by your goal.');
  }
}
main().catch(error => { console.error(error.message); process.exitCode = 1; });
