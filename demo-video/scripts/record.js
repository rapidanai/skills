// record.js <take...>|--all [--dry] | --list
// Records takes from scenes.js. --dry replays them fast, writes nothing over a take, and reports what changed on screen.
const { Rec, ROOT, CFG, fs, path } = require('./lib');
const { execSync } = require('child_process');
const SCENES = require(path.join(ROOT, 'scenes.js'));
const args = process.argv.slice(2), dry = args.includes('--dry');
const names = args.includes('--all') ? Object.keys(SCENES).filter(n => SCENES[n].run) : args.filter(a => !a.startsWith('--'));
if (args.includes('--list') || !names.length) { for (const [n, s] of Object.entries(SCENES)) console.log(n.padEnd(14), s.run ? 'take     ' : 'timelapse', s.url || (s.card ? '(card)' : '/'), s.state ? `state=${s.state}` : ''); process.exit(0); }
const revision = () => { try { return execSync('git rev-parse --short HEAD', { cwd: path.resolve(ROOT, CFG.repo || '.'), stdio: ['ignore', 'pipe', 'ignore'] }).toString().trim(); } catch { return null; } };
async function changed(a, b) {   // share of pixels that differ, compared inside a browser so no image library is needed
  const { launch } = require('./lib'); const br = await launch(), p = await br.newPage();
  const uri = f => 'data:image/png;base64,' + fs.readFileSync(f).toString('base64');
  const v = await p.evaluate(async ([a, b]) => {
    const d = await Promise.all([a, b].map(async s => { const i = new Image(); i.src = s; await i.decode(); const c = new OffscreenCanvas(640, 360).getContext('2d'); c.drawImage(i, 0, 0, 640, 360); return c.getImageData(0, 0, 640, 360).data; }));
    let n = 0; for (let k = 0; k < d[0].length; k += 4) if (Math.max(Math.abs(d[0][k] - d[1][k]), Math.abs(d[0][k + 1] - d[1][k + 1]), Math.abs(d[0][k + 2] - d[1][k + 2])) > 24) n++;
    return n / (640 * 360);
  }, [uri(a), uri(b)]); await br.close(); return v;
}
(async () => {
  for (const n of names) {
    const s = SCENES[n];
    if (!s || !s.run) { console.log(`${n}: ${s ? 'is a time-lapse; use timelapse.js' : 'not in scenes.js'}`); process.exitCode = 1; continue; }
    if (s.state) {
      if (!CFG.reset) { console.log(`${n}: needs state '${s.state}' but demo.json has no reset command`); process.exitCode = 1; continue; }
      try { execSync(CFG.reset.replaceAll('{state}', s.state), { cwd: ROOT, stdio: 'pipe' }); }
      catch (e) { console.log(`${n}: reset failed: ${(e.stderr || e.message).toString().slice(-300)}`); process.exitCode = 1; continue; }
    }
    const r = new Rec(n, { ...s, dry }); let ok = false;
    try { await r.start(s.url); await s.run(r); ok = true; }
    catch (e) { console.log(`${n}: FAILED ${e.message.split('\n').slice(0, 3).join(' | ').slice(0, 400)}`); process.exitCode = 1; }
    await r.finish(ok, { revision: revision() });
    if (!ok) { console.log(`  screenshot: takes/.rehearsal/${n}-error.png`); continue; }
    if (!dry) { console.log(`${n}: recorded ${r.now().toFixed(1)}s, ${r.frames.length} frames`); continue; }
    const was = path.join(ROOT, 'takes', n, 'end.png'), is = path.join(ROOT, 'takes/.rehearsal', `${n}.png`);
    console.log(`${n}: works; ${fs.existsSync(was) ? `last screen ${(100 * await changed(was, is)).toFixed(1)}% different from the recorded take` : 'not recorded yet'}`);
  }
})();
