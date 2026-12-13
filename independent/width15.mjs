// Recover the (15,16) choices directly from the published certificate.
// The first input symbol is the least significant bit.
import { readFileSync, writeFileSync } from 'node:fs'
import { inflateSync } from 'node:zlib'
import { createHash } from 'node:crypto'
import assert from 'node:assert/strict'

const text = readFileSync(process.argv[2] || new URL('../evidence-15-16/run.py',import.meta.url),'utf8')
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

assert.equal(createHash('sha256').update(F).digest('hex'),'23c9d3339effc9e5f46a777e4bd160b246a81856ee35d36e4dc811d912e03f99')
const R=new Uint8Array(M/4), big=2*M-1
const rot=(u,j)=>u>>>j | (u<<(31-j))&big
function has(v){return R[v>>>3] & (1<<(v&7))}
let targets=0,cost=0
for(let u=0;u<M;u++){
  const x=F[u]
  for(let e=u;e<=big;e+=M){
    const y=F[e>>>1]
    if(x>y+1)throw Error('not forward')
    cost+=+(x<=y)
    const v=rot(e,x)
    if(!has(v)){R[v>>>3]|=1<<(v&7);targets++}
  }
}
assert.equal(cost,207821000)
assert.equal(targets,cost)
console.log('binary moves and marked rotations',cost)
const C=new Uint8Array(M)
let raw=0
for(let u=0;u<M;u++){
  let x=F[u],y=x
  if(u!==M-2&&u!==M/2-1)for(let j=0;j<15;j++){
    if(j===x)continue
    const a=rot(u,j)
    if(has(a)&&has(a|(1<<(30-j)))){
      if(y!==x)throw Error('third offset')
      y=j
    }
  }
  if(x!==y)raw++
  C[u]=x<y?16*x+y:16*y+x
}
console.log('two choices before pruning',raw)
for(;;){
  let del=0
  for(let u=0;u<M;u++){
    const a=C[u]>>>4,b=C[u]&15
    if(a===b)continue
    const i=u>>>1,j=(u<<1)&mask
    if(a+1<Math.max(C[j]>>>4,C[j+1]>>>4)||b>1+Math.min(C[i]&15,C[i+M/2]&15)){
      C[u]=17*F[u];del++
    }
  }
  console.log('pruned',del)
  if(!del)break
}
console.log('choices in low-bit-first order',createHash('sha256').update(C).digest('hex'))
if(process.argv[3])writeFileSync(process.argv[3],C)
