/** Optional visual and keyboard check. Requires playwright-core, axe-core and Chrome. */
const { strict: assert } = require("node:assert");
const { spawn } = require("node:child_process");
const { once } = require("node:events");
const { createInterface } = require("node:readline");
const { mkdirSync } = require("node:fs");
const path = require("node:path");
const { pathToFileURL } = require("node:url");
const { chromium } = require("playwright-core");
const root = path.resolve(__dirname, "../..");
const output = path.join(root, "build");
mkdirSync(output, { recursive: true });

async function audit(page) {
  assert(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth));
  await page.addScriptTag({path: require.resolve("axe-core/axe.min.js")});
  const violations = await page.evaluate(async () => (await axe.run(document, {
    runOnly: {type:"tag", values:["wcag2a","wcag2aa","wcag21a","wcag21aa"]}
  })).violations.map(v => [v.id,v.nodes.map(n => n.target)]));
  assert.deepEqual(violations, []);
}

async function check(browser) {
  const server = spawn("python3", ["-B", "tests/fixtures/web/serve.py"], {
    cwd: root, stdio: ["ignore", "pipe", "inherit"]
  });
  const closed = once(server, "exit");
  try {
    const lines = createInterface({input: server.stdout});
    const origin = await Promise.race([once(lines, "line").then(([url]) => url),
      closed.then(() => { throw Error("Local server failed to start"); })]);
    assert.match(origin, /^http:\/\/127\.0\.0\.1:\d+$/);
    const pages = [];
    for (const [name, width, height] of [["mobile",390,844],["desktop",1280,900]]) {
      const page = await browser.newPage({viewport: {width,height}, locale:"it-IT"});
      pages.push(page);
      await page.goto(origin);
      await audit(page);
      await page.screenshot({path: path.join(output, "bakery-" + name + ".png"), fullPage:true});
      await page.keyboard.press("Tab");
      assert(await page.getByRole("button").evaluate(button => document.activeElement === button));
    }
    await pages[0].route("**/reservation", route => route.abort(), {times:1});
    await pages[0].keyboard.press("Enter");
    await pages[0].getByRole("button", {name:"Riprova"}).waitFor({timeout:3000});
    const responses = await Promise.all(pages.map(async page => {
      const received = page.waitForResponse(origin+"/reservation", {timeout:5000});
      await page.keyboard.press("Enter");
      const code = (await received).status();
      await page.getByText(code === 201 ? /Prenotazione confermata/ : /appena stato prenotato/).waitFor({timeout:3000});
      return code;
    }));
    assert.deepEqual(responses.sort(), [201,409]);
    const dashboard = await browser.newPage({viewport:{width:390,height:844}});
    await dashboard.goto(pathToFileURL(path.join(output, "demo.html")).href);
    assert(await dashboard.getByText(/staging_verified/).count() > 0);
    assert(await dashboard.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    console.log(JSON.stringify({executed:5, failed:0, reservations:responses, browser:browser.version()}));
  } finally {
    server.kill("SIGINT");
    await closed;
  }
}

(async () => {
  const browser = await chromium.launch({channel:"chrome", headless:true, chromiumSandbox:true});
  try { await check(browser); } finally { await browser.close(); }
})().catch(err => { console.error(err); process.exitCode = 1; });
