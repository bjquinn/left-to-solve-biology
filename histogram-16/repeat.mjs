// Verify the weighted score change by tracking the last concrete symbol.
// At depth n, cell (letter, i) counts prefixes ending in letter with i repeats.
// All counts fit in exact Number integers since there are only 4^17 words.
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";

const T = readFileSync(new URL("../binary-optimum/offsets.bin", import.meta.url));
assert.equal(T.length, 65536);
const edits = [new Map(), new Map()];
for (let id = 1; id < 65535; ++id) {
  const mask = id.toString(2).padStart(16, "0");
  if (mask.indexOf("0") === mask.lastIndexOf("0")) continue;
  const old = T[id];
  const l = [0, 1].map(x => T[parseInt(x + mask.slice(0, 15), 2)]);
  const r = [0, 1].map(x => T[parseInt(mask.slice(1) + x, 2)]);
  for (let a = 0; a < 16; a++) {
    if (a === old || l.some(x => x > a+1) || r.some(x => x+1 < a)) continue;
    const incoming = l.map(x => Number(x <= a) - Number(x <= old));
    const outgoing = r.map(x => Number(a <= x) - Number(old <= x));
    for (const b of [1, 2, 3]) {
      const total = incoming[0]+outgoing[0] + b*(incoming[1]+outgoing[1]);
      assert(total >= 0);
      if (total) continue;
      assert.equal(incoming[0]+outgoing[0], 0);
      assert.equal(incoming[1]+outgoing[1], 0);
      const sign = incoming[mask[0]] + outgoing[mask[15]];
      if (sign) edits[Number(sign < 0)].set(id, a);
    }
  }
}
assert.deepEqual([...edits[0]], [23,31,191,343,351,1367,4095,5461].map(i => [i,0]));
assert.deepEqual([...edits[1]], [[5463,12]]);
const tables = [T, ...edits.map(e => {
  const row = Buffer.from(T);
  for (const [k, v] of e) row[k] = v;
  return row;
})];
const zero = () => Array(17).fill(0);
const sums = tables.map(zero);
const counts = zero();
const layer = Array.from({length: 18}, () => Array.from({length:4}, zero));

function visit(min, n, id) {
  const curr = layer[n];
  if (n === 17) {
    if (id === 131071) return; // The proposed minimum must occur.
    const a = id >> 1, b = id & 65535;
    const paid = tables.map(t => {
      if (a === 65535 || b === 65535) return 1; // A unique minimum enters or leaves.
      assert(t[a] <= t[b]+1);
      return Number(t[a] <= t[b]);
    });
    for (let i = 0; i < n; ++i) {
      let value = 0;
      for (let x = min; x < 4; x++) value += curr[x][i];
      counts[i] += value;
      for (let j = 0; j < 3; ++j) sums[j][i] += value*paid[j];
    }
    return;
  }
  for (let bit = 0; bit <= Number(min < 3); ++bit) {
    const next = layer[n+1];
    for (let y = min; y < 4; ++y) {
      next[y].fill(0);
      if (Number(y > min) !== bit) continue;
      if (!n) next[y][0] = 1;
      for (let x = min; x < 4; ++x) {
        const repeat = Number(x === y);
        for (let i = 0; i < n; i++) next[y][i+repeat] += curr[x][i];
      }
    }
    visit(min, n+1, id*2+bit);
  }
}
for (let m = 0; m < 4; ++m) visit(m, 0, 0);
const sum = a => a.reduce((x,y) => x+y, 0);
assert.equal(sum(counts), 4**17);
let exact = 4*3**16;
for (let i = 0; i <= 16; ++i) {
  assert.equal(counts[i], exact);
  exact = exact*(16-i)/(3*(i+1));
}
const expected = [
  [0,0,2316,3830,28672,50808,42480,818,-37762,-44878,-29258,-12478,-3666,-762,-108,-12,0],
  [0,0,-2980,-64,2250,794,0,0,0,0,0,0,0,0,0,0,0],
];
for (const s of sums) assert.equal(sum(s), 2021161878);
for (const [j, target] of expected.entries()) {
  const delta = sums[0].map((n,i) => n-sums[j+1][i]);
  assert.deepEqual(delta, target);
  console.log("Verified by repeat count", delta.join(" "));
}
console.log("Total shifts verified", sum(counts));
