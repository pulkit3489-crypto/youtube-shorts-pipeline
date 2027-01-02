// node tools/make_words.mjs -> src/words.json
// Word timings at ~212 wpm for Episode 1 Trial Reel: "The Dented Golf Ball" (starring Pip)
import fs from 'node:fs';
const SCRIPT = `He smashed twenty dents into a brand-new golf ball.
Everyone laughed. Why ruin a smooth ball?
You see, smooth balls drag a giant pocket of slow air behind them.
Dents trap air close, shrinking the drag.
Ugly ball. Way longer flight.`;
const out = [];
let t = 0.08;
const lines = SCRIPT.split('\n');
lines.forEach((ln, li) => {
  for (const w of ln.split(/\s+/)) {
    const core = w.replace(/[^A-Za-z'-]/g, '');
    const d = 0.115 + core.length * 0.032;
    out.push({ w, s: +t.toFixed(3), e: +(t + d).toFixed(3) });
    t += d + (/[,]$/.test(w) ? 0.065 : 0.014);
  }
  t += li === 1 ? 0.22 : 0.12;
});
fs.writeFileSync(new URL('../src/words.json', import.meta.url), JSON.stringify(out, null, 0));
console.log(out.length, 'words, ends at', out[out.length - 1].e, 's,', Math.round((out.length / out[out.length - 1].e) * 60), 'wpm');
