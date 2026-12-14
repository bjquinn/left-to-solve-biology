// Exact independent count from pairs of overlapping windows, with BigInt weights.
// No necklace deductions or graph search are used.
import { readFileSync } from 'node:fs'
import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'

const file = name => readFileSync(new URL(name, import.meta.url))
const T = file('../binary-optimum/offsets.bin')
assert.equal(T.length, 65536)
assert.equal(createHash('sha256').update(T).digest('hex'),
  '7e25ac28b94ace2800abae84c4077cd80a557cd99882ce0b78846fa6e05d1af4')
const edits = new Map()
for (const [u, p, i, j] of JSON.parse(file('rules.json'))) {
  assert([u,p,i,j].every(Number.isInteger))
  assert(u > 0 && u < 65535 && !edits.has(u))
  assert([p,i,j].every(k => 0 <= k && k < 16))
  assert(p !== T[u] && i !== j)
  for (const k of [i,j]) assert(u & (1 << (15-k)))
  edits.set(u, [p,i,j])
}
assert.equal(edits.size, 103)
const bits = x => x.toString(2).replaceAll('0','').length
const counts = Array.from({length:4}, () => [0n,0n,0n])
const power = Array.from({length:4}, (_,b) => Array.from({length:18}, (_,r) => BigInt(b)**BigInt(r)))
// The all-one mask cannot occur. The all-zero mask includes the constants.
for (let x=0; x<131071; x++) {
  const left=x>>1, right=x&65535, r=bits(x)
  const a=edits.get(left), c=edits.get(right)
  const old=T[left]<=T[right]
  assert(T[left]<=T[right]+1)
  if (left===65535 || right===65535) {
    // One window misses the unique least letter. Try every answer for it.
    assert(!a && !c)
    for (let offset=0;offset<16;offset++) {
      const i=left===65535?offset:T[left], j=right===65535?offset:T[right]
      assert(i<=j)
    }
  }
  const indices = [...new Set([...(a?a.slice(1):[]),...(c?c.slice(1).map(i=>i+1):[])])]
  const k=indices.length
  assert(k<=4 && k<=r)
  // A 1 at a queried coordinate means membership in the second group.
  for (let word=0;word<(1<<k);word++) {
    const high = i => (word >> indices.indexOf(i)) & 1
    const i = a && !high(a[1]) && high(a[2]) ? a[0] : T[left]
    const j = c && !high(c[1]+1) && high(c[2]+1) ? c[0] : T[right]
    assert(i<=j+1)
    for(let b=0;b<4;b++) {
      const lo=Math.floor(b/2), hi=b-lo
      const m=bits(word)
      const weight=power[b][r-k]*power[lo][k-m]*power[hi][m]
      counts[b][0]+=weight
      if(old) counts[b][1]+=weight
      if(i<=j) counts[b][2]+=weight
    }
  }
}
for (const q of [2,3,4]) {
  const [mass,old,now]=counts.slice(0,q).reduce(
    (s,t)=>s.map((v,j)=>v+t[j]), [0n,0n,0n])
  assert.equal(mass,BigInt(q)**17n)
  assert.equal(old,[0n,0n,15423n,15193028n,2021161878n][q])
  assert.equal(now,[0n,0n,15423n,15193020n,2021161762n][q])
  console.log('Alphabet',q,'contexts',String(mass),'before',String(old),
              'after',String(now),'saved',String(old-now))
}
