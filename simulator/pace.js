/* Keeps the picture at 60 a second. It looks at how long the graphics chip needs for every picture and changes the number of points a little,
   before pictures come late. Only when that is not enough does it change the detail. */
(function (root) {
'use strict';
const clamp = (x, a, b) => Math.min(b, Math.max(a, x)), LEAST = .64;
class Pace {
  constructor(level = 1, share = .9, fixed = false) { this.want = 11.5; this.block = 0; this.fails = 0; this.set(level, share, fixed); }
  set(level, share, fixed) { this.level = clamp(Math.round(level) || 0, 0, fixed ? 3 : 2); this.least = this.level > 2 ? .8 : LEAST; this.share = clamp(share || .9, LEAST, 1); this.fixed = fixed; this.rest(); }
  rest() { this.load = 0; this.seen = 0; this.gaps = []; this.next = 0; this.easy = this.hard = 0; this.good = 0; }
  /* now and gap in ms; chip: how long the graphics chip took for a picture, or 0 when the browser does not tell. True when something changed */
  tick(now, gap, chip) {
    if (gap > 1200) { this.rest(); return false; }                                             // the tab was away
    if (chip > 0) { this.load = this.seen ? this.load + (chip - this.load) * (chip > this.load ? .35 : .07) : chip; this.seen++; }
    this.gaps.push(gap); if (now < this.next || this.gaps.length < 10) return false;
    const n = this.gaps.length, mean = this.gaps.reduce((a, b) => a + b, 0) / n, late = this.gaps.filter(g => g > 25).length / n, told = this.seen > 5, was = [this.level, this.share]; this.next = now + 160; this.gaps = this.gaps.slice(-20);
    if (this.roof && now - this.roofAt > 45000) this.roof = 0;                                 // try again later: the view may be lighter now
    let k = 1; const slow = mean > 18.4 && late > .09;
    if (told && this.load > this.want * 1.13) k = clamp(Math.sqrt(this.want * .95 / this.load), .82, .98);
    else if (slow && (!told || this.load > 6)) { k = mean > 26 ? .84 : .93; if (told) this.want = Math.max(7.5, this.want - .5); else { this.roof = Math.max(this.least, this.share - .04); this.roofAt = now; } this.gaps = []; }       // the chip has more to do than it tells
    if (k < 1) { this.share *= k; this.load *= .3 + .7 * k * k; this.good = now; this.easy = 0; }
    else if (told ? this.load < this.want * .86 : now - this.good > 2500 && this.share < (this.roof || 1)) { this.share += told ? .012 : .02; if (!told) this.good = now - 1200; }
    this.share = clamp(this.share, this.least, 1);
    if (!this.fixed) {
      const heavy = k < 1 && this.share <= LEAST + .005; this.hard = heavy ? this.hard + 1 : 0;
      if (this.hard >= 3 && this.level > 0) { if (now - (this.up || -1e9) < 60000) this.block = now + 45000 * 2 ** Math.min(4, this.fails++); this.level--; this.share = .86; this.seen = 0; this.hard = this.easy = 0; this.roof = 0; }
      const spare = this.share >= .995 && !slow && (told ? this.load < this.want * .56 : now - this.good > 9000); this.easy = spare ? this.easy + 1 : 0;
      if (this.easy > 25 && this.level < 2 && now > this.block) { this.level++; this.share = .74; this.up = now; this.seen = 0; this.easy = 0; this.good = now; this.roof = 0; }
    }
    return this.level !== was[0] || Math.abs(this.share - was[1]) > 1e-6;
  }
}
root.X1Pace = Pace; if (typeof module !== 'undefined') module.exports = Pace;
})(typeof window !== 'undefined' ? window : globalThis);
