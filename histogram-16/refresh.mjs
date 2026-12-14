// Direct check of the two-source example. Use integer weights with common
// denominator 8 * 15^16. For a repeat, multiply by 3 or 12. For a specific
// different symbol, multiply by 4 or 1.
import {readFileSync} from "node:fs";
import assert from "node:assert/strict";
const T = readFileSync(new URL("../binary-optimum/offsets.bin", import.meta.url));
const denom = 8n * 15n**16n;
const edits = new Map([23,31,191,343,351,1367,4095,5461].map(u => [u,0]));
edits.set(5463,12);
let words = 0, full = 0n, grouped = 0n;
for (const [u,x] of edits) {
  const bits = u.toString(2).padStart(16,"0");
  const a = T[u];
  assert(!edits.has(2*u % 65536) && !edits.has(2*u % 65536 + 1));
  for (let m = 0; m < 3; m++) {
    // Compare incoming and outgoing moves for each of four outside symbols.
    const correction = [0,0];
    for (let y = 0; y < 4; y++) {
      const l = y < m ? 0 : T[parseInt(Number(y>m) + bits.slice(0,15),2)];
      const r = y < m ? 15 : T[parseInt(bits.slice(1) + Number(y>m),2)];
      assert(l <= 1+x && x <= 1+r);
      const inc = Number(l<=x)-Number(l<=a);
      const out = Number(x<=r)-Number(a<=r);
      for (const j of [0,1]) {
        const equal = j ? 12 : 3, other = j ? 1 : 4;
        correction[j] += (y === m ? equal : other)*inc +
                         (y === m+1 ? equal : other)*out;
      }
    }
    // All final symbols strictly exceed m and have identical comparisons.
    const w0 = BigInt(correction[0]), w1 = BigInt(correction[1]);
    let block = 0n;
    function extend(n,last,weight0,weight1,repeats) {
      if (n === 16) {
        words++;
        const d = w0*weight0+w1*weight1;
        assert(d !== 0n);
        assert.equal(d < 0n, u === 5463 ? repeats >= 7 : repeats <= 6);
        if (d < 0n) full -= d;
        block += d;
        return;
      }
      const low = bits[n] === "0" ? m : m+1;
      const high = bits[n] === "0" ? m : 3;
      for (let y = low; y <= high; y++) {
        const same = y === last;
        extend(n+1,y,weight0*(same ? 3n : 4n),weight1*(same ? 12n : 1n),
               repeats+Number(same));
      }
    }
    extend(1,m,1n,1n,0);
    if (block < 0n) grouped -= block;
  }
}
assert.equal(words,552788);
assert.equal(grouped*243274383544921875n, 9465288232n*denom);
assert.equal(full*81091461181640625n, 89291640296n*denom);
console.log("Direct enumeration",words,"words");
console.log("Savings numerators",grouped.toString(),full.toString(),"denominator",denom.toString());
