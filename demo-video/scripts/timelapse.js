// timelapse.js <take> --spend-approved : start a long or paid run from the page and capture its progress as stills.
// The scene supplies start(r) to begin the run and poll(r) returning {label, done}.
const { Rec, ROOT, fs, path } = require('./lib');
const SCENES = require(path.join(ROOT, 'scenes.js')), [name, ...flags] = process.argv.slice(2), s = SCENES[name];
if (!s || !s.start || !s.poll) { console.error('Give a scene that defines start and poll.'); process.exit(2); }
if (s.paid !== false && !flags.includes('--spend-approved')) { console.error('This scene starts a run that may cost money. Get a spending limit from the user, then pass --spend-approved. Set paid:false on a free scene.'); process.exit(2); }
(async () => {
  const r = new Rec(name, { ...s, still: true }); let ok = false, n = 0, last = '';
  try {
    await r.start(s.url); await s.start(r); const t0 = Date.now(), limit = (s.maxMinutes || 25) * 60e3;
    while (Date.now() - t0 < limit) {
      await new Promise(f => setTimeout(f, s.everyMs || 1200));
      await r.p.screenshot({ path: path.join(r.dir, String(n++).padStart(5, '0') + '.jpg'), type: 'jpeg', quality: 92 }).catch(() => {});
      const x = await s.poll(r).catch(() => null); if (!x) continue;
      if (x.label !== last) { console.log(`${Math.round((Date.now() - t0) / 1000)}s ${x.label}`); last = x.label; }
      if (x.done && n > 5) { ok = true; break; }
    }
    if (!ok) console.log('Stopped waiting before the run finished.');
  } catch (e) { console.log('FAILED', e.message.slice(0, 400)); }
  await r.finish(ok); console.log(`${name}: ${ok ? `${n} stills` : 'not saved'}`); process.exitCode = ok ? 0 : 1;
})();
