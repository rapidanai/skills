// Recorder used by every take: a real browser, a visible cursor, zoom marks and narration-timed beats.
const fs = require('fs'), path = require('path');
const ROOT = path.resolve(process.env.DEMO_DIR || process.cwd());
if (!fs.existsSync(path.join(ROOT, 'demo.json'))) { console.error(`No demo.json in ${ROOT}. Run from the demo folder or set DEMO_DIR.`); process.exit(2); }
const CFG = JSON.parse(fs.readFileSync(path.join(ROOT, 'demo.json')));
let playwright;
try { playwright = require(require.resolve('playwright', { paths: [ROOT] })); }
catch { console.error(`Playwright is missing. In ${ROOT}: npm install playwright && npx playwright install chromium`); process.exit(2); }
const VW = 1280, VH = 720;                       // CSS pixels; frames are captured at 2x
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
const launch = () => playwright.chromium.launch({ executablePath: browserPath(), headless: true, args: ['--hide-scrollbars'] });
const CARDS = fs.existsSync(path.join(ROOT, 'cards/cards.html')) ? path.join(ROOT, 'cards/cards.html') : path.join(__dirname, '../assets/cards.html');
const cardInit = `window.CFG=${JSON.stringify(CFG)}`;

const CURSOR = `(()=>{ if(window.__cur||window.top!==window)return; const mk=()=>{ if(document.getElementById('__cur'))return;
 const d=document.createElement('div');d.id='__cur';d.style.cssText='position:fixed;left:0;top:0;width:26px;height:26px;z-index:2147483647;pointer-events:none;will-change:transform;filter:drop-shadow(0 1px 2px rgba(0,0,0,.35))';
 d.innerHTML='<svg width="26" height="26" viewBox="0 0 24 24"><path d="M4 2l15 11.2-6.6 1L9 20.6z" fill="${(CFG.brand || {}).ink || '#1d2b33'}" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>';
 document.documentElement.append(d);let p;try{p=JSON.parse(sessionStorage.__cur)}catch{};p=p||{x:900,y:560};window.__cur={...p};d.style.transform='translate('+p.x+'px,'+p.y+'px)';
 window.__move=(x,y,ms)=>new Promise(r=>{const s={...window.__cur},t0=performance.now();const f=t=>{let k=Math.min(1,(t-t0)/ms);const e=k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2;const cx=s.x+(x-s.x)*e,cy=s.y+(y-s.y)*e;window.__cur={x:cx,y:cy};document.getElementById('__cur').style.transform='translate('+cx+'px,'+cy+'px)';if(k<1)requestAnimationFrame(f);else{sessionStorage.__cur=JSON.stringify({x,y});r()}};requestAnimationFrame(f)});
 window.__ring=()=>{const c=window.__cur,o=document.createElement('div');o.style.cssText='position:fixed;pointer-events:none;z-index:2147483646;border-radius:50%;border:3px solid ${(CFG.brand || {}).focus || '#1370c1'};width:36px;height:36px;left:'+(c.x-15)+'px;top:'+(c.y-15)+'px';document.documentElement.append(o);o.animate([{transform:'scale(.3)',opacity:.9},{transform:'scale(1.25)',opacity:0}],{duration:450,easing:'ease-out'}).onfinish=()=>o.remove()};
 window.__scroll=(y,ms)=>new Promise(r=>{const s=scrollY,t0=performance.now();y=Math.max(0,Math.min(y,document.documentElement.scrollHeight-innerHeight));if(Math.abs(y-s)<2)return r();const f=t=>{const k=Math.min(1,(t-t0)/ms);const e=k<.5?2*k*k:1-Math.pow(-2*k+2,2)/2;scrollTo({top:s+(y-s)*e,behavior:'instant'});k<1?requestAnimationFrame(f):r()};requestAnimationFrame(f)});
 }; if(document.documentElement)mk(); document.addEventListener('DOMContentLoaded',mk);})()`;

class Rec {
  // opt: {dry, still, cursor:{x,y}, card, base}. Frames go to a temporary folder until finish(true).
  constructor(name, opt = {}) {
    this.name = name; this.opt = opt; this.dry = !!opt.dry; this.quiet = this.dry || !!opt.still;
    this.base = opt.base || process.env.DEMO_BASE || CFG.base;
    this.dir = path.join(ROOT, 'takes', `.new-${name}`); this.frames = []; this.events = [];
    this.durs = this.quiet ? {} : readJson(path.join(ROOT, 'voice/durations.json'), {});
  }
  sleep(ms) { return new Promise(r => setTimeout(r, ms / (this.quiet ? FAST : 1))); }
  ms(ms) { return this.quiet ? 60 : ms; }
  async start(url = '/') {
    this.browser = await launch();
    this.ctx = await this.browser.newContext({ viewport: { width: VW, height: VH }, deviceScaleFactor: 2, acceptDownloads: true });
    if (this.opt.cursor) await this.ctx.addInitScript(`try{if(!sessionStorage.__cur)sessionStorage.__cur='${JSON.stringify(this.opt.cursor)}'}catch{}`);
    await this.ctx.addInitScript(this.opt.card ? cardInit : CURSOR);
    this.p = await this.ctx.newPage(); this.p.setDefaultTimeout(this.dry ? 4000 : 8000);
    await this.p.goto(this.opt.card ? 'file://' + CARDS : this.base + url);
    await this.p.waitForLoadState('networkidle').catch(() => {}); await this.sleep(500);
    fs.rmSync(this.dir, { recursive: true, force: true });
    if (!this.dry) fs.mkdirSync(this.dir, { recursive: true });
    if (!this.quiet) {
      this.cdp = await this.ctx.newCDPSession(this.p);
      this.cdp.on('Page.screencastFrame', f => {
        const fn = String(this.frames.length).padStart(6, '0') + '.jpg';
        this.frames.push({ t: f.metadata.timestamp, f: fn });
        fs.writeFileSync(path.join(this.dir, fn), Buffer.from(f.data, 'base64'));
        this.cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {});
      });
      await this.cdp.send('Page.startScreencast', { format: 'jpeg', quality: 93, maxWidth: VW * 2, maxHeight: VH * 2, everyNthFrame: 1 });
      await this.sleep(300);
    }
    this.t0 = Date.now() / 1000; return this;
  }
  now() { return Date.now() / 1000 - this.t0; }
  mark(type, d = {}) { this.events.push({ t: this.now(), type, ...d }); }
  async wait(s) { await this.sleep(s * 1000); }
  loc(x) { return typeof x === 'string' ? this.p.locator(x).first() : x; }
  async box(x) { const l = this.loc(x); await l.waitFor({ state: 'visible' }); return l.boundingBox(); }
  async top(ms = 700) { await this.p.evaluate(ms => window.__scroll(0, ms), this.ms(ms)); }
  async scrollBy(dy, ms = 1200) { await this.p.evaluate(([dy, ms]) => window.__scroll(scrollY + dy, ms), [dy, this.ms(ms)]); }
  async scrollTo(x, { at = .35, ms = 900 } = {}) { const b = await this.box(x); await this.scrollBy(b.y - VH * at, ms); await this.sleep(120); }
  async see(x) { const b = await this.box(x); if (b.y < 90 || b.y + Math.min(b.height, 200) > VH - 40) await this.scrollTo(x); }
  async point(x, { ms = 700, fx = .5, fy = .5 } = {}) {
    await this.see(x); const b = await this.box(x), X = b.x + b.width * fx, Y = b.y + b.height * fy;
    await this.p.evaluate(([x, y, ms]) => window.__move(x, y, ms), [X, Y, this.ms(ms)]); await this.p.mouse.move(X, Y); return [X, Y];
  }
  async click(x, o = {}) { const [X, Y] = await this.point(x, o); await this.sleep(120); await this.p.evaluate(() => window.__ring()); await this.p.mouse.click(X, Y); await this.sleep(o.after ?? 350); }
  async type(x, text, { cps = 28, click = true } = {}) {
    if (click) await this.click(x, { fx: .3, after: 120 });
    if (this.quiet) return this.p.keyboard.insertText(text);
    for (const ch of text) { await this.p.keyboard.insertText(ch); await this.sleep(1000 / cps * (.6 + Math.random() * .8)); }
    await this.sleep(200);
  }
  async zoom(x, { pad = 40, max = 1.33 } = {}) {   // zoom(null) returns to the full frame
    if (!x) return this.mark('zoom', { z: 1, cx: VW / 2, cy: VH / 2 });
    const b = await this.box(x), z = Math.max(1, Math.min(max, VW / (b.width + 2 * pad), VH / (b.height + 2 * pad)));
    this.mark('zoom', { z, cx: b.x + b.width / 2, cy: b.y + Math.min(b.height, VH) / 2 });
  }
  async beat(id, fn, { gap = .35 } = {}) {         // run fn, then hold until narration line `id` has finished
    const s = this.now(); this.mark('beat', { id }); await fn();
    const need = (this.durs[id] || 0) + gap - (this.now() - s);
    if (need > 0 && !this.quiet) await this.sleep(need * 1000);
    this.mark('beatEnd', { id, over: -need });
  }
  async show(scene, i) { await this.p.evaluate(([s, i]) => i === undefined ? window.show(s) : window.card(i), [scene, i]); }
  async finish(ok, meta = {}) {
    const end = this.now(), shotDir = path.join(ROOT, 'takes/.rehearsal');
    if (this.p && (this.dry || !ok)) { fs.mkdirSync(shotDir, { recursive: true }); await this.p.screenshot({ path: path.join(shotDir, `${this.name}${ok ? '' : '-error'}.png`) }).catch(() => {}); }
    if (!this.dry && ok) {
      if (this.cdp) { await this.sleep(200); await this.cdp.send('Page.stopScreencast').catch(() => {}); }
      await this.p.screenshot({ path: path.join(this.dir, 'end.png') });
      fs.writeFileSync(path.join(this.dir, 'take.json'), JSON.stringify({ t0: this.t0, end, frames: this.frames, events: this.events, ...meta }));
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
