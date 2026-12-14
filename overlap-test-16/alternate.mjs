// Second check of the lower bound, using absolute target positions.
// Form all probes first, then try every free subset of each relevant probe.
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";

const get = file => readFileSync(new URL("../"+file, import.meta.url));
const T = get("binary-optimum/offsets.bin");
const P = new Map(JSON.parse(get("pair-rule-16/rules.json")).map(([u,p]) => [u,p]));
assert.equal(T.length, 65536);
assert.equal(P.size, 103);
const S = "00100100100100101", L = "00001001001001001";
const witnesses = [
  [S,4,h => h < 8 || h === 16 ? 9 : 0],
  [S,1,h => h < 8 ? 9 : 0],
  [S,2,h => h < 2 || h >= 12 ? 3 : 12],
  [S,3,h => h < 2 || h === 16 ? 5 : 0],
  [L,2,h => h >= 1 && h <= 6 ? 8 : 5]
];
const weights = Array.from({length:32}, (_,z) =>
  witnesses.reduce((a,[_,k],i) => a + ((z>>i)&1) * 2**k, 0));
assert.equal(weights[31],34);
const states = [];
for (const [i,[circle,degree,choose]] of witnesses.entries()) {
  const offsets = Array.from({length:17}, (_,h) => (choose(h)+16-h)%17);
  const moves = offsets.map((v,h) => 1+offsets[(h+1)%17]-v);
  assert(Math.max(...offsets) < 16 && Math.min(...moves) >= 0);
  assert.equal(moves.filter(x => x > 0).length,2);
  if (circle === S) assert(offsets[14] !== 2 || offsets[16] !== 6);
  else assert.equal(offsets[1],6);
  for (let h=0;h<17;++h)
    states.push([i, (circle+circle).slice(h+1,h+17), offsets[h]]);
}
const pop = new Uint8Array(65536);
let tested = 0, conflicts = 0, subsets = 0;
const max = [0,0,0,0,0,0,0];
for (let mask=0; mask<65536; ++mask) {
  pop[mask] = (mask&1) + pop[mask>>>1];
  const word = mask.toString(2).padStart(16,"0");
  for (const offset of new Set([T[mask], P.get(mask) ?? T[mask]])) {
    assert(offset >= 0 && offset <= 15);
    tested++;
    const bad = new Map();
    for (const [i, target, t] of states) {
      // The higher offset comes first in a forbidden comparison.
      const first = t > offset ? target : word;
      const last = t > offset ? word : target;
      for (let d=0; d<Math.abs(t-offset); ++d) {
        if (!last.startsWith(first.slice(d))) continue;
        const overlap = t > offset ? word.slice(0,16-d).padEnd(16,"0")
                                  : word.slice(d).padStart(16,"0");
        const needed = parseInt(overlap,2);
        bad.set(needed,(bad.get(needed) || 0) | (1<<i));
      }
    }
    if (!bad.size) continue;
    conflicts++;
    // A free slot must be a one. Include also slots not used by any overlap.
    for (let f=mask;; f=(f-1)&mask) {
      let z = 0;
      for (const [need, subset] of bad)
        if ((need & f) === need) z |= subset;
      const r = pop[f];
      const price = weights[z];
      if (price > 2**r) throw Error(JSON.stringify({mask,offset,f,z,r,price}));
      max[Math.min(r,6)] = Math.max(max[Math.min(r,6)],price);
      subsets++;
      if (!f) break;
    }
  }
}
assert.equal(tested,65639);
assert.deepEqual(max, [0,2,4,8,16,32,34]);
console.log("Probe/answer pairs",tested,"with conflicts",conflicts,"free subsets",subsets);
console.log("Maximum weights for sizes 0 to 5 and 6+",max.join(", "));
