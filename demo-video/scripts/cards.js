// cards.js : draw the chapter labels, corner notes, title and closing cards from demo.json into cards/.
const { ROOT, CFG, CARDS, cardInit, launch, fs, path } = require('./lib');
(async () => {
  const out = path.join(ROOT, 'cards'); fs.mkdirSync(out, { recursive: true });
  const b = await launch(), p = await b.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1.5 });
  await p.addInitScript(cardInit); await p.goto('file://' + CARDS); await p.evaluate(() => document.fonts.ready);
  const overlay = f => p.screenshot({ path: path.join(out, f), omitBackground: true });
  for (const [i, c] of CFG.chapters.entries()) { await p.evaluate(([n, t]) => show('chip', { n, t }), [String(i + 1), c.label || c.title]); await overlay(`chip${i + 1}.png`); }
  for (const [k, t] of Object.entries(CFG.notes || {})) { await p.evaluate(t => show('note', { t }), t); await overlay(`note-${k}.png`); }
  await p.evaluate(() => show('title')); await p.waitForTimeout(2300); await p.screenshot({ path: path.join(out, 'title.png') });
  if ((CFG.planned || []).length) { await p.evaluate(n => { show('next'); card(n); }, CFG.planned.length - 1); await p.waitForTimeout(900); await p.screenshot({ path: path.join(out, 'next.png') }); }
  await b.close(); console.log(`cards/: ${CFG.chapters.length} chapter labels, ${Object.keys(CFG.notes || {}).length} notes, title${(CFG.planned || []).length ? ', planned features' : ''}`);
})();
