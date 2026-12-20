/** Browser side of the installed runtime test. It never sees the expected boxes. */
const assert = require('node:assert/strict');
const { chromium } = require('playwright-core');
const { pathToFileURL } = require('node:url');
const { resolve } = require('node:path');
const { createHash } = require('node:crypto');

async function observe(browser, width, height, output) {
  const page = await browser.newPage({ viewport: {width, height}, locale:'it-IT', deviceScaleFactor:1,
    reducedMotion:'no-preference' });
  try {
    await page.goto(pathToFileURL(resolve('booking.html')).href);
    await page.evaluate(() => document.fonts.ready);
    // Theme changes must apply the foreground and fill in the same frame.
    const palette = await page.evaluate(dark => {
      const buttons = [...document.querySelectorAll('#book, [aria-pressed=true]')];
      const read = () => buttons.map(button => {
        const style = getComputedStyle(button);
        return [style.color, style.backgroundColor];
      });
      const first = read();
      const switchTo = theme => {
        document.documentElement.dataset.theme = theme;
        const start = read();
        const effects = buttons.flatMap(button => button.getAnimations());
        for (const effect of effects) {
          effect.pause();
          effect.currentTime = effect.effect.getComputedTiming().endTime / 2;
        }
        const middle = read();
        for (const effect of effects) effect.finish();
        return {start, middle, end:read()};
      };
      const night = switchTo('dark');
      const day = switchTo('light');
      if (dark) switchTo('dark');
      return {first, night, day};
    }, width === 768);
    assert.notDeepEqual(palette.first, palette.night.end);
    assert.deepEqual(palette.first, palette.day.end);
    for (const theme of [palette.night, palette.day]) {
      assert.deepEqual(theme.start, theme.end);
      assert.deepEqual(theme.middle, theme.end);
    }
    await page.addScriptTag({path: require.resolve('axe-core/axe.min.js')});
    const failures = await page.evaluate(async () => (await axe.run(document, {
      runOnly: {type:'tag', values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}
    })).violations.map(v => [v.id,v.nodes.map(n => n.target)]));
    assert.deepEqual(failures, []);
    const verifyAlias = await page.evaluate(() => {
      const root = document.documentElement;
      const button = document.querySelector('#book');
      button.style.transition = 'none';
      const original = getComputedStyle(button).backgroundColor;
      root.style.setProperty('--sea', '#112233');
      const test = getComputedStyle(button).backgroundColor;
      root.style.removeProperty('--sea');
      const restored = getComputedStyle(button).backgroundColor === original;
      button.style.removeProperty('transition');
      return test === 'rgb(17, 34, 51)' && restored;
    });
    assert.ok(verifyAlias);
    await page.evaluate(() => document.documentElement.style.fontSize = '200%');
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
    await page.evaluate(() => document.documentElement.style.removeProperty('font-size'));
    const png = await page.screenshot({path: output});
    const frame = await page.evaluate(() => {
      const boxes = {};
      for (const sel of ['header', '#book']) {
        const {x,y,width,height} = document.querySelector(sel).getBoundingClientRect();
        boxes[sel] = [x,y,width,height];
      }
      return {viewport:[innerWidth,innerHeight], boxes, overflow_px:document.documentElement.scrollWidth-innerWidth};
    });
    const transition = () => page.locator('#book').evaluate(el => getComputedStyle(el).transitionDuration);
    assert.notEqual(await transition(), '0s');
    await page.emulateMedia({reducedMotion:'reduce'});
    assert.equal(await transition(), '0s');
    frame.reduced_motion_checked = true;
    const active = () => page.evaluate(() => document.activeElement.textContent);
    for (let i=0; i<4; i++) await page.keyboard.press('Tab');
    assert.equal(await active(), 'Prenota alle 10:00');
    // Observe the pending state even if the request finishes between driver calls.
    await page.evaluate(() => {
      const output = document.querySelector('output');
      const observer = new MutationObserver(() => {
        if (output.textContent === 'Verifica in corso…') {
          window.pendingLocked = [...document.querySelectorAll('button')].every(b => b.disabled);
          observer.disconnect();
        }
      });
      observer.observe(output, {childList:true});
    });
    await page.keyboard.press('Enter');
    await page.getByText(/Orario esaurito/).waitFor();
    assert.equal(await page.evaluate(() => window.pendingLocked), true);
    assert.equal(await active(), '11:00');
    await page.keyboard.press('Space');
    await page.keyboard.press('Tab');
    assert.equal(await page.locator('#visitor').inputValue(), 'Ada');
    await page.keyboard.press('Tab');
    await page.keyboard.press('Enter');
    await page.getByText(/Visita confermata/).waitFor();
    assert.match(await active(), /11:00/);
    frame.keyboard_checked = true;
    for (const n of [0,1,500]) {
      await page.evaluate(n => schedule(n), n);
      assert.equal(await page.locator('tbody tr').count(), n || 1);
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
    }
    await page.evaluate(() => document.documentElement.style.fontSize = '200%');
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
    return {frame, digest:createHash('sha256').update(png).digest('hex')};
  } finally { await page.close(); }
}

(async () => {
  const browser = await chromium.launch({channel:'chrome', headless:true, chromiumSandbox:true});
  const result = {executed:0, failed:0, cases:{}, artifacts:{}, visual_frames:{}};
  try {
    for (const [width, height] of [[390,844],[768,1024],[1440,900]]) {
      const name = 'view-' + width;
      const {frame, digest} = await observe(browser, width, height, '.ingenify/qa/' + name + '.png');
      result.cases[name] = 'passed';
      result.executed++;
      result.artifacts[name] = digest;
      result.visual_frames[name] = frame;
    }
    console.log(JSON.stringify(result));
  } finally { await browser.close(); }
})().catch(err => {console.error(err); process.exitCode = 1;});
