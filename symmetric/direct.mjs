// Independent exhaustive rank count. Visit all 17^6 assignments directly.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const reverse = s => [...s].reverse().map(c => ({A:"T",T:"A",C:"G",G:"C"}[c])).join("");
const bases = [..."ATCG"];
const pairs = bases.flatMap(a => bases.map(b => a+b));
const triples = pairs.flatMap(p => bases.map(b => p+b));
const ranks = new Int8Array(16);
const free = pairs.filter(x => x < reverse(x)).map(x => [pairs.indexOf(x),pairs.indexOf(reverse(x))]);
assert.equal(free.length,6);
const left = [], right = [];
for (const t of triples) if (t < reverse(t)) {
  left.push(pairs.indexOf(t.slice(0,2)));
  right.push(pairs.indexOf(t.slice(1)));
}
assert.equal(left.length,32);
const best = Array(9).fill(64);
let leaves = 0;
function visit(i,maximum) {
  if (i===6) {
    ++leaves;
    let hits = 0;
    for (let j=0;j<32;++j) if (ranks[left[j]]+2 > ranks[right[j]]) hits += 2;
    if (hits<best[maximum]) best[maximum] = hits;
    return;
  }
  const [a,b] = free[i];
  for (let x=-8;x<=8;++x) {
    ranks[a]=x;
    ranks[b]=-x;
    visit(i+1,Math.max(maximum,Math.abs(x)));
  }
}
visit(0,0);
assert.equal(leaves,17**6);
console.log("direct assignments",leaves);
const records = readFileSync(new URL("width.txt",import.meta.url),"utf8").trim().split(/\r?\n/).slice(1);
assert.equal(records.length,9);
for (let i=0;i<records.length;++i) {
  const [w,k,hex] = records[i].split(" ");
  assert.equal(+w,i+1);
  if (i) best[i]=Math.min(best[i],best[i-1]);
  assert.equal(+k,best[i]);
  const mask=BigInt("0x"+hex);
  const chosen=new Set(triples.filter((t,j) => (mask>>BigInt(j))&1n));
  assert.equal(chosen.size,+k);
  for (const t of chosen) assert(chosen.has(reverse(t)));
  // Count all paths of length w avoiding this particular mask, including repeats.
  let paths=new Map(pairs.map(t=>[t,1]));
  for(let j=0;j<+w;++j) {
    const next=new Map(pairs.map(t=>[t,0]));
    for(const t of triples) if(!chosen.has(t)) {
      const a=t.slice(0,2), b=t.slice(1);
      next.set(b,next.get(b)+paths.get(a));
    }
    paths=next;
  }
  for(const n of paths.values()) assert.equal(n,0);
}
console.log("minimum counts",...best);
console.log("all nine masks symmetric and all nine coverage guarantees verified");
