import { emitKeypressEvents, clearScreenDown, cursorTo, moveCursor } from 'node:readline';
import { createInterface } from 'node:readline/promises';

const labels = {
  codex: 'Codex', claude: 'Claude Code', grok: 'Grok', cursor: 'Cursor',
  antigravity: 'Antigravity', gemini: 'Gemini CLI', portable: 'Portable (shared skills only)'
};

export function targets(values, names) {
  const selected = [...new Set(values.flatMap(value => value.split(',').map(s => s.trim().toLowerCase())))];
  if (!selected.length || selected.some(n => !names.includes(n))) {
    throw Error('Clients: ' + names.join(', ') + '. Example: --only codex,claude');
  }
  if (selected.length > 1 && selected.includes('portable')) {
    throw Error('Select portable separately to avoid duplicate skills in native clients.');
  }
  return selected;
}

export async function ask(prompt) {
  if (!process.stdin.isTTY) throw Error('A terminal is required. Review --dry-run, then specify --only CLIENT --yes.');
  const ui = createInterface({ input: process.stdin, output: process.stdout });
  try { return (await ui.question(prompt)).trim(); }
  finally { ui.close(); }
}

async function textPicker(native) {
  const options = [...native, 'portable'];
  console.log(options.map((n, i) => (i + 1) + '. ' + n).join('\n'));
  const answer = await ask('Clients by number or name (e.g. 1,2), all for native clients, or q to cancel: ');
  if (!answer || /^q$/i.test(answer)) return [];
  if (/^all$/i.test(answer) && native.length) return native;
  return targets(answer.split(/[\s,]+/).map(s => options[Number(s) - 1] ?? s), options);
}

// A portable copy is an alternative to native registration, never part of Select all.
export async function pick(native, input = process.stdin, output = process.stdout) {
  if (!input.isTTY || !output.isTTY || process.env.TERM === 'dumb' ||
      output.columns < 48 || output.rows < native.length + 6) return textPicker(native);

  const items = native.length ? ['all', ...native, 'portable'] : ['portable'];
  let cursor = native.length ? 1 : 0;
  let selected = new Set();
  const all = () => native.length > 0 && native.every(n => selected.has(n));
  function toggle(item) {
    if (item === 'all') selected = new Set(all() ? [] : native);
    else if (selected.has(item)) selected.delete(item);
    else if (item === 'portable') selected = new Set(['portable']);
    else {
      selected.delete('portable');
      selected.add(item);
    }
  }

  let rows = 0;
  function draw(hint = '') {
    const lines = [
      'Select clients for this user',
      '↑ ↓ Move   Space Toggle   Enter Review',
      (native.length ? 'A All native   ' : '') + 'Esc Cancel',
      ...items.map((item, index) => {
        const label = item === 'all' ? 'All detected clients' : labels[item];
        const mark = item === 'all' ? (all() ? 'x' : native.some(n => selected.has(n)) ? '-' : ' ')
          : selected.has(item) ? 'x' : ' ';
        return (cursor === index ? '> ' : '  ') + '[' + mark + '] ' + label;
      }),
      hint || (selected.has('portable') ? 'Portable replaces native selections.' : selected.size + ' selected')
    ];
    if (rows) {
      cursorTo(output, 0);
      moveCursor(output, 0, 1 - rows);
      clearScreenDown(output);
    }
    output.write(lines.join('\n'));
    rows = lines.length;
  }

  const raw = input.isRaw;
  emitKeypressEvents(input);
  try {
    input.setRawMode(true);
    input.resume();
    return await new Promise(resolve => {
      function finish(result) {
        input.off('keypress', keypress);
        input.off('end', cancel);
        resolve(result);
      }
      function cancel() { finish([]); }
      function keypress(char, key) {
        if (key.name === 'escape' || key.name === 'q' || (key.ctrl && ['c','d'].includes(key.name))) return cancel();
        if (key.name === 'up') cursor = (cursor + items.length - 1) % items.length;
        else if (key.name === 'down') cursor = (cursor + 1) % items.length;
        else if (key.name === 'space') toggle(items[cursor]);
        else if (key.name === 'a' && native.length) toggle('all');
        else if (key.name === 'return' || key.name === 'enter') {
          if (!selected.size) return draw('Select a client with Space first.');
          return finish(items.filter(n => selected.has(n)));
        } else return;
        draw();
      }
      input.once('end', cancel);
      input.on('keypress', keypress);
      draw();
    });
  } finally {
    input.setRawMode(raw);
    input.pause();
    output.write('\n');
  }
}
