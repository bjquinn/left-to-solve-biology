// A separate replay of the embedded witness using Node.js built-ins.
// Reads run.py as text, expands the entire table, and traverses binary circles.
import { readFileSync } from 'node:fs'
import { inflateSync } from 'node:zlib'
import { createHash } from 'node:crypto'
import assert from 'node:assert/strict'

const text = readFileSync(new URL('../evidence-15-16/run.py',import.meta.url),'utf8')
const counts = JSON.parse(text.match(/^COUNTS = (\[.*\])$/m)[1])
const bytes = inflateSync(Buffer.from(text.match(/DATA = b"""([A-Za-z0-9+\/=\n]+)"""/)[1],'base64'))
assert.equal(counts.length,25)
assert.equal(counts[24],1)
const start = [0]
let end = 64 * counts[0]
for (let j=1; j<=24; j++) {
  start.push(end)
  end += 2 * counts[j] * (counts[j-1] <= 65536 ? 2 : 4)
}
assert.equal(end,bytes.length)
const M = 2**30, mask = M-1, F = Buffer.alloc(M)
function fill(h,id,p) {
  if (id >= counts[h]) throw Error('block out of bounds')
  if (h===0) {
    F.set(bytes.subarray(id*64,id*64+64),p)
    return
  }
  const width = counts[h-1] <= 65536 ? 2 : 4
  for (let side=0;side<2;side++) {
    let k=0
    for (let b=width-1;b>=0;b--) k=k*256+bytes[start[h]+id+counts[h]*(b+width*side)]
    fill(h-1,k,p+side*2**(h+5))
  }
}
fill(24,0,0)
console.log('Reversed table SHA-256',createHash('sha256').update(F).digest('hex'))
for (let i=0;i<M;i++) if (F[i]>14) throw Error('offset out of range')
assert.equal(F[M-2],0)
assert.equal(F[(M>>>1)-1],14)
const countsByWeight = Array(32).fill(0), failures = []
let circles=0, extra=0n, exceptions=0n
function multiplicity(r) {
  let m=0n
  if (r<31) for (let b=0n;b<=3n;b++) m+=b**BigInt(r)
  return m
}

// Independent count of the same-letter histogram by runs in each charged mask.
const pop = new Uint8Array(65536)
for(let i=1;i<pop.length;i++) pop[i]=pop[i>>>1]+(i&1)
const ones=x=>pop[x&65535]+pop[x>>>16]
const bins = new Uint32Array(32**3)
function classify(x) {
  const r=ones(x)
  if(r===31) return
  const pairs=ones(x&(x>>>1))
  const zeros=ones((~x)&(~(x>>>1))&mask)
  bins[(r<<10)+(pairs<<5)+zeros]++
}
classify(0)

function inspect(word,w) {
  let e=word, cost=0
  for (let i=0;i<31;i++) {
    // The earliest letter is at the least significant bit.
    const advance = 1 + F[e>>>1] - F[e&mask]
    if (advance<0) throw Error('backward move at '+e)
    if (advance>0) { cost++; classify(e) }
    e = 2*(e&mask) + (e>>>30)
  }
  circles++
  countsByWeight[w]+=cost
  if (cost<3) throw Error('impossible cost')
  if (cost>3) {
    const m = multiplicity(w)
    extra += m*BigInt(cost-3)
    exceptions += m
    failures.push(word.toString(2).padStart(31,'0').split('').reverse().join('')+' '+w+' '+cost+' '+m)
  }
}
// Enumerate the least rotations of the nonconstant, hence primitive, 31-bit words.
const bits = new Uint8Array(32)
function visit(t,p,e,w) {
  if (t>31) {
    if (p===31) inspect(e,w)
    return
  }
  const a=bits[t-p]
  bits[t]=a
  visit(t+1,p,e*2+a,w+a)
  if (!a) {
    bits[t]=1
    visit(t+1,t,e*2+1,w+1)
  }
}
visit(1,1,0,0)
assert.equal(circles*31,2**31-2)
countsByWeight[0]=countsByWeight[31]=1
const dna = countsByWeight.reduce((s,x,i)=>s+BigInt(x)*multiplicity(i),0n)
assert.equal(dna,4n+3n*((4n**31n-4n)/31n)+extra)
assert.equal(dna,BigInt(text.match(/^EXPECTED = ([0-9]+)$/m)[1]))
console.log('Nonconstant binary circles',circles)
console.log('Binary exceptions',failures.length,'DNA exceptions',exceptions.toString())
console.log('Binary moves',countsByWeight.reduce((x,y)=>x+y),'DNA moves',dna.toString(),'excess',extra.toString())
assert.equal(failures.length,0)
const hist=Array(31).fill(0n)
for (let i=0;i<bins.length;i++) if (bins[i]) {
  const r=i>>>10, pairs=(i>>>5)&31, zeros=i&31
  // For b larger letters, the polynomial for a mask is
  // b^(r-pairs) z^zeros (z+b-1)^pairs. Skip impossible b=0 assignments.
  for(let b=0n;b<=3n;b++){
    if (!b && r) continue
    let choose=1n
    for(let j=0;j<=pairs;j++){
      hist[zeros+j]+=BigInt(bins[i])*b**BigInt(r-pairs)*choose*(b-1n)**BigInt(pairs-j)
      choose=choose*BigInt(pairs-j)/BigInt(j+1)
    }
  }
}
assert.equal(hist.reduce((s,v)=>s+v,0n),dna)
console.log('By equal adjacent pairs, 0 through 30')
console.log(hist.map(String).join(' '))
