// Recorder used by every take: a real browser, a visible cursor, zoom marks and narration-timed beats.
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(process.env.DEMO_DIR || process.cwd());
if (!fs.existsSync(path.join(ROOT, 'demo.json'))) { console.error(`No demo.json in ${ROOT}. Run from the demo folder or set DEMO_DIR.`); process.exit(2); }
const CFG = JSON.parse(fs.readFileSync(path.join(ROOT, 'demo.json')));
let playwright;
try { playwright = require(require.resolve('playwright', { paths: [ROOT] })); }
catch { console.error(`Playwright is missing. In ${ROOT}: npm install playwright && npx playwright install chromium`); process.exit(2); }
const VW = 1280, VH = 720, SCALE = 2;            // CSS pixels, and captured pixels for each one
const SLOW = 3;                                  // takes play this much slower while recording, so large frames still reach 60 a second
const FAST = 8;                                  // rehearsal speed-up
const readJson = (p, fallback) => { try { return JSON.parse(fs.readFileSync(p)); } catch { return fallback; } };
function browserPath() {                         // DEMO_BROWSER, else the expected build, else another installed build
  if (process.env.DEMO_BROWSER) return process.env.DEMO_BROWSER;
  const want = playwright.chromium.executablePath(); if (fs.existsSync(want)) return want;
  const parts = want.split(path.sep), i = parts.findIndex(x => /^chromium-\d+$/.test(x)), cache = parts.slice(0, i).join(path.sep);
  const builds = i > 0 && fs.existsSync(cache) ? fs.readdirSync(cache).filter(x => /^chromium-\d+$/.test(x)).sort((a, b) => b.slice(9) - a.slice(9)) : [];
  for (const b of builds) { const f = path.join(cache, b, ...parts.slice(i + 1)); if (fs.existsSync(f)) return f; }
  console.error(`No browser found. In ${ROOT}: npx playwright install chromium, or set DEMO_BROWSER to a Chromium or Chrome program.`); process.exit(2);
}
// Screencast frames ignore the page's emulated scale; only the browser's own scale makes them larger.
const launch = (scale = 1) => playwright.chromium.launch({ executablePath: browserPath(), headless: true, args: ['--hide-scrollbars', `--force-device-scale-factor=${scale}`] });
const CARDS = fs.existsSync(path.join(ROOT, 'cards/cards.html')) ? path.join(ROOT, 'cards/cards.html') : path.join(__dirname, '../assets/cards.html');
const cardInit = `window.CFG=${JSON.stringify(CFG)}`;
const jpegWidth = b => { for (let i = 2; i < b.length;) { if (b[i + 1] >= 0xC0 && b[i + 1] <= 0xC3) return b.readUInt16BE(i + 7); i += 2 + b.readUInt16BE(i + 2); } };

// Slowing the page's animations also slows the time given to requestAnimationFrame, so moves read performance.now().
const CURSOR = `(()=>{ if(window.__cur||window.top!==window)return; const mk=()=>{ if(document.getElementById('__cur'))return;
 const d=document.createElement('div');d.id='__cur';d.style.cssText='position:fixed;left:0;top:0;width:26px;height:26px;z-index:2147483647;pointer-events:none;will-change:transform;filter:drop-shadow(0 1px 2px rgba(0,0,0,.35))';
 d.innerHTML='<svg width="26" height="26" viewBox="0 0 24 24"><path d="M4 2l15 11.2-6.6 1L9 20.6z" fill="${(CFG.brand || {}).ink || '#1d2b33'}" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>';
 document.documentElement.append(d);let p;try{p=JSON.parse(sessionStorage.__cur)}catch{};p=p||{x:900,y:560};window.__cur={...p};d.style.transform='translate('+p.x+'px,'+p.y+'px)';
 window.__move=(x,y,ms)=>new Promise(r=>{ms*=window.__slow||1;const s={...window.__cur},t0=performance.now();const f=()=>{const t=performance.now();let k=Math.min(1,(t-t0)/ms);const e=k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2;const cx=s.x+(x-s.x)*e,cy=s.y+(y-s.y)*e;window.__cur={x:cx,y:cy};document.getElementById('__cur').style.transform='translate('+cx+'px,'+cy+'px)';if(k<1)requestAnimationFrame(f);else{sessionStorage.__cur=JSON.stringify({x,y});r()}};requestAnimationFrame(f)});
 window.__ring=()=>{const c=window.__cur,o=document.createElement('div');o.style.cssText='position:fixed;pointer-events:none;z-index:2147483646;border-radius:50%;border:3px solid ${(CFG.brand || {}).focus || '#1370c1'};width:36px;height:36px;left:'+(c.x-15)+'px;top:'+(c.y-15)+'px';document.documentElement.append(o);o.animate([{transform:'scale(.3)',opacity:.9},{transform:'scale(1.25)',opacity:0}],{duration:450,easing:'ease-out'}).onfinish=()=>o.remove()};
 window.__scroll=(y,ms)=>new Promise(r=>{ms*=window.__slow||1;const s=scrollY,t0=performance.now();y=Math.max(0,Math.min(y,document.documentElement.scrollHeight-innerHeight));if(Math.abs(y-s)<2)return r();const f=()=>{const t=performance.now();const k=Math.min(1,(t-t0)/ms);const e=k<.5?2*k*k:1-Math.pow(-2*k+2,2)/2;scrollTo({top:s+(y-s)*e,behavior:'instant'});k<1?requestAnimationFrame(f):r()};requestAnimationFrame(f)});
 }; if(document.documentElement)mk(); document.addEventListener('DOMContentLoaded',mk);})()`;

class Rec {
  // opt: {dry, still, cursor:{x,y}, card, base}. Frames go to a temporary folder until finish(true).
  constructor(name, opt = {}) {
    this.name = name; this.opt = opt; this.dry = !!opt.dry; this.quiet = this.dry || !!opt.still;
    this.base = opt.base || process.env.DEMO_BASE || CFG.base;
    this.dir = path.join(ROOT, 'takes', `.new-${name}`); this.frames = []; this.events = [];
    this.slow = this.quiet ? 1 : SLOW; this.voiceEnd = 0;
    this.durs = this.quiet ? {} : readJson(path.join(ROOT, 'voice/durations.json'), {});
  }
  sleep(ms) { return new Promise(r => setTimeout(r, this.quiet ? ms / FAST : ms * this.slow)); }
  ms(ms) { return this.quiet ? 60 : ms; }
  async start(url = '/') {
    this.browser = await launch(SCALE);
    this.ctx = await this.browser.newContext({ viewport: { width: VW, height: VH }, deviceScaleFactor: SCALE, acceptDownloads: true });
    if (this.opt.cursor) await this.ctx.addInitScript(`try{if(!sessionStorage.__cur)sessionStorage.__cur='${JSON.stringify(this.opt.cursor)}'}catch{}`);
    await this.ctx.addInitScript(`window.__slow=${this.slow}`);
    await this.ctx.addInitScript(this.opt.card ? cardInit : CURSOR);
    if (this.opt.init) await this.ctx.addInitScript(this.opt.init);   // a scene's own page script
    this.p = await this.ctx.newPage(); this.p.setDefaultTimeout(this.dry ? 4000 : 8000);
    await this.p.goto(this.opt.card ? 'file://' + CARDS : this.base + url);
    await this.p.waitForLoadState('networkidle').catch(() => {}); await this.sleep(500);
    fs.rmSync(this.dir, { recursive: true, force: true });
    if (!this.dry) fs.mkdirSync(this.dir, { recursive: true });
    if (!this.quiet) {
      this.cdp = await this.ctx.newCDPSession(this.p);
      await this.cdp.send('Animation.enable'); await this.cdp.send('Animation.setPlaybackRate', { playbackRate: 1 / this.slow });
      this.cdp.on('Page.screencastFrame', f => {
        const fn = String(this.frames.length).padStart(6, '0') + '.jpg';
        this.frames.push({ t: f.metadata.timestamp, f: fn });
        const jpg = Buffer.from(f.data, 'base64'); this.width = this.width || jpegWidth(jpg); fs.writeFileSync(path.join(this.dir, fn), jpg);
        this.cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {});
      });
      await this.cdp.send('Page.startScreencast', { format: 'jpeg', quality: 93, maxWidth: VW * SCALE, maxHeight: VH * SCALE, everyNthFrame: 1 });
      await this.sleep(300);
    }
    this.t0 = Date.now() / 1000; return this;
  }
  now() { return (Date.now() / 1000 - this.t0) / this.slow; }      // seconds in the finished video
  mark(type, d = {}) { this.events.push({ t: this.now(), type, ...d }); }
  async settle(early = 0) {                        // hold until the last narration line has finished
    const left = this.voiceEnd - early - this.now(); if (left > 0 && !this.quiet && !this.inBeat) await this.sleep(left * 1000);
  }
  async wait(s) { await this.settle(); await this.sleep(s * 1000); }
  loc(x) { return typeof x === 'string' ? this.p.locator(x).first() : x; }
  async box(x) { const l = this.loc(x); await l.waitFor({ state: 'visible' }); return l.boundingBox(); }
  async top(ms = 700) { await this.settle(); await this.p.evaluate(ms => window.__scroll(0, ms), this.ms(ms)); }
  async scrollBy(dy, ms = 1200) { await this.settle(); await this.p.evaluate(([dy, ms]) => window.__scroll(scrollY + dy, ms), [dy, this.ms(ms)]); }
  async scrollTo(x, { at = .35, ms = 900 } = {}) { const b = await this.box(x); await this.scrollBy(b.y - VH * at, ms); await this.sleep(120); }
  async see(x) { const b = await this.box(x); if (b.y < 90 || b.y + Math.min(b.height, 200) > VH - 40) await this.scrollTo(x); }
  async point(x, { ms = 700, fx = .5, fy = .5 } = {}) {
    await this.settle(); await this.see(x); const b = await this.box(x), X = b.x + b.width * fx, Y = b.y + b.height * fy;
    await this.p.evaluate(([x, y, ms]) => window.__move(x, y, ms), [X, Y, this.ms(ms)]); await this.p.mouse.move(X, Y); return [X, Y];
  }
  async click(x, o = {}) { const [X, Y] = await this.point(x, o); await this.sleep(120); await this.p.evaluate(() => window.__ring()); await this.p.mouse.click(X, Y); await this.sleep(o.after ?? 350); }
  async type(x, text, { cps = 28, click = true } = {}) {
    if (click) await this.click(x, { fx: .3, after: 120 });
    if (this.quiet) return this.p.keyboard.insertText(text);
    for (const ch of text) { await this.p.keyboard.insertText(ch); await this.sleep(1000 / cps * (.6 + Math.random() * .8)); }
    await this.sleep(200);
  }
  async openSelect(x, { hold = 1.6 } = {}) {       // the browser draws select menus outside the page, so show the real options in it
    const [X] = await this.point(x); await this.sleep(120); await this.p.evaluate(() => window.__ring());
    await this.loc(x).evaluate(s => {
      const b = s.getBoundingClientRect(), c = getComputedStyle(s), m = document.createElement('div'); m.id = '__menu';
      m.style.cssText = `position:fixed;left:${b.left}px;width:${b.width}px;z-index:2147483640;background:#fff;color:#1d2b33;border:1px solid #9aa8b0;border-radius:10px;box-shadow:0 12px 34px rgba(0,0,0,.25);padding:5px;font:${c.font};`;
      for (const o of s.options) { const d = document.createElement('div'); d.textContent = o.label; d.style.cssText = `padding:6px 10px;border-radius:6px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;${o.selected ? 'background:#dcecf8;' : ''}`; m.append(d); }
      document.body.append(m); const h = m.offsetHeight; m.style.top = Math.max(8, b.bottom + 4 + h > innerHeight - 8 ? Math.max(8, Math.min(b.top - h - 4, innerHeight - h - 8)) : b.bottom + 4) + 'px';
    });
    await this.sleep(hold * 1000); return X;
  }
  async closeSelect() { await this.p.evaluate(() => document.getElementById('__menu')?.remove()); }
  async zoom(x, { pad = 40, max = 1.33 } = {}) {   // zoom(null) returns to the full frame
    if (!x) return this.mark('zoom', { z: 1, cx: VW / 2, cy: VH / 2 });
    const b = await this.box(x), z = Math.max(1, Math.min(max, VW / (b.width + 2 * pad), VH / (b.height + 2 * pad)));
    this.mark('zoom', { z, cx: b.x + b.width / 2, cy: b.y + Math.min(b.height, VH) / 2 });
  }
  // Speak line `id` while fn runs. `lead` moves the camera first, in the pause before the line, so the view is still when speech starts.
  async beat(id, fn, { gap = .35, lead } = {}) {
    if (lead) { await this.settle(gap + .4); this.inBeat = true; await lead(); this.inBeat = false; }
    await this.settle();
    const s = this.now(); this.mark('beat', { id }); this.inBeat = true; await fn(); this.inBeat = false;
    this.voiceEnd = s + (this.durs[id] || 0) + gap; this.mark('beatEnd', { id, over: this.now() - this.voiceEnd });
  }
  async show(scene, i) { await this.settle(); await this.p.evaluate(([s, i]) => i === undefined ? window.show(s) : window.card(i), [scene, i]); }
  async finish(ok, meta = {}) {
    if (ok) await this.settle();
    const end = this.now(), shotDir = path.join(ROOT, 'takes/.rehearsal');
    if (this.p && (this.dry || !ok)) { fs.mkdirSync(shotDir, { recursive: true }); await this.p.screenshot({ path: path.join(shotDir, `${this.name}${ok ? '' : '-error'}.png`) }).catch(() => {}); }
    if (!this.dry && ok) {
      if (this.cdp) { await this.sleep(200); await this.cdp.send('Page.stopScreencast').catch(() => {}); }
      await this.p.screenshot({ path: path.join(this.dir, 'end.png') });
      const frames = this.frames.map(f => ({ ...f, t: this.t0 + (f.t - this.t0) / this.slow }));
      fs.writeFileSync(path.join(this.dir, 'take.json'), JSON.stringify({ t0: this.t0, end, frames, events: this.events, ...meta }));
      if (this.cdp && this.width !== VW * SCALE) console.log(`  WARNING ${this.name} was captured ${this.width} pixels wide, not ${VW * SCALE}; it will look soft`);
      const live = path.join(ROOT, 'takes', this.name), old = path.join(ROOT, 'takes/.previous', this.name);
      if (fs.existsSync(live)) { fs.rmSync(old, { recursive: true, force: true }); fs.mkdirSync(path.dirname(old), { recursive: true }); fs.renameSync(live, old); }
      fs.renameSync(this.dir, live);
    }
    if (this.browser) await this.browser.close();
    if (!this.dry && !ok) fs.rmSync(this.dir, { recursive: true, force: true });
    if (!this.quiet) for (const e of this.events) if (e.type === 'beatEnd' && e.over > .4) console.log(`  beat ${e.id} runs ${e.over.toFixed(1)}s past its narration`);
  }
}
module.exports = { Rec, ROOT, CFG, CARDS, cardInit, launch, readJson, fs, path };
