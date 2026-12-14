// Direct count on overlapping windows, using only built-in Node.js modules.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { createHash } from 'node:crypto'

const read = f => readFileSync(new URL(f, import.meta.url))
const T = read('../binary-optimum/offsets.bin')
assert.equal(createHash('sha256').update(T).digest('hex'),
             '7e25ac28b94ace2800abae84c4077cd80a557cd99882ce0b78846fa6e05d1af4')
const proposed = new Map(JSON.parse(read('../pair-rule-16/rules.json')).map(([u,p]) => [u,p]))
const tests = new Map([
  [9362,[2,5,8,11,14]], [18724,[1,4,7,10,13]], [18725,[1,4,7,10,13]],
  [37448,[0,3,6,9,12]], [37449,[0,3,6,9,12,15]], [37450,[0,3,6,9,12]],
  [37451,[0,3,6,9,12]], [42130,[2,5,8,11,14]], [53833,[3,6,9,12,15]]
])
const words = [null,null,...[2,3].map(b=>new Set(JSON.parse(read('words-'+b+'.json'))))]
const previous = new Uint8Array(T)
for (const [u,p] of proposed) if(!tests.has(u)) previous[u]=p
const weight = Array.from({length:4},(_,b)=>Array.from({length:18},(_,r)=>BigInt(b)**BigInt(r)))
const counts = Array.from({length:4},()=>[0n,0n])
function sample(mask,start,b,letters) {
  if (b<2) return T[mask]
  if(!tests.has(mask)) return previous[mask]
  const code = tests.get(mask).map(i=>letters[start+i]).join('')
  assert.equal(code.length,tests.get(mask).length)
  if(!words[b].has(code.slice(-5)) || (code.length===6 && words[b].has(code.slice(0,5))))
    return T[mask]
  return proposed.get(mask)
}
// Each input appears exactly once under its least letter and 17-bit mask.
for(let v=0; v<131071; v++) {
  const left = v>>1, right = v&65535
  const mask = v.toString(2).padStart(17,'0')
  const r = mask.split('1').length-1
  const coords = [...new Set([...(tests.get(left)??[]), ...(tests.get(right)??[]).map(i=>i+1)])]
  for(const i of coords) assert.equal(mask[i],'1')
  for(let b=0; b<4; b++) {
    if(!b && r) continue
    if(left===65535 || right===65535) {
      // If a window misses the least letter, check every possible answer.
      for(let p=0;p<16;p++) {
        const i=left===65535?p:sample(left,0,b,[])
        const j=right===65535?p:sample(right,1,b,[])
        assert(i<=j)
      }
      counts[b][0]+=weight[b][r]
      counts[b][1]+=weight[b][r]
      continue
    }
    const letters = []
    const multiplicity = weight[b][r-coords.length]
    function fill(h) {
      if(h<coords.length) {
        for(let a=0;a<b;a++) {
          letters[coords[h]]=a
          fill(h+1)
        }
        return
      }
      const p=sample(left,0,b,letters)
      const q=sample(right,1,b,letters)
      assert(p>=0 && p<16 && q>=0 && q<16 && p<=q+1)
      counts[b][0]+=multiplicity
      if(p<=q) counts[b][1]+=multiplicity
    }
    fill(0)
  }
}
for(const q of [2,3,4]) {
  const mass=counts.slice(0,q).reduce((s,[n])=>s+n,0n)
  const moves=counts.slice(0,q).reduce((s,[,n])=>s+n,0n)
  assert.equal(mass,BigInt(q)**17n)
  assert.equal(moves,[0n,0n,15423n,15193016n,2021161667n][q])
  console.log('Alphabet',q,'contexts',String(mass),'moves',String(moves))
}
