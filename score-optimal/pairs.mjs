// Recover feasible pairs of offsets from an optimal seed. High bit first.
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const [w,k]=process.argv.slice(2,4).map(Number), n=w+k
assert([[8,9],[3,16],[11,12],[14,15]].some(([a,b])=>a===w&&b===k))
const size=2**(n-1),mask=2*size-1,h=size/2, bound=2+(2*size-2)/n*Math.ceil(n/w)
const T=readFileSync(process.argv[4]||new URL('../seed-'+w+'-'+k+'.bin',import.meta.url))
const hash=D=>createHash('sha256').update(D).digest('hex')
assert.equal(T.length,size)
assert.equal(T[h-1],0)
assert.equal(T[size-2],w-1)
const R=new Uint8Array(size/4)
const rot=(s,x)=>((s<<x)&mask)|(s>>>(n-x))
function has(s){return R[s>>3]&(1<<(s&7))}
let roots=0,charges=0
for(let u=0;u<size;u++){
  const x=T[u]
  if(x>=w)throw Error('offset range')
  for(let s=2*u;s<2*u+2;s++){
    const y=T[s&(size-1)]
    if(x>y+1)throw Error('negative edge')
    charges+=Number(x<=y)
    const r=rot(s,x)
    if(!has(r)){R[r>>3]|=1<<(r&7);roots++}
  }
}
assert.equal(charges,bound)
assert.equal(roots,bound)
const C=new Uint8Array(size)
let raw=0
for(let u=0;u<size;u++){
  const x=T[u]
  let y=x
  if(u!==h-1&&u!==size-2)for(let i=0;i<w;i++){
    if(i===x)continue
    const a=rot(2*u,i)
    if(has(a)&&has(a+(1<<i))){
      if(y!==x)throw Error('third admissible position')
      y=i
    }
  }
  if(x!==y)raw++
  C[u]=x<y?16*x+y:16*y+x
}
// Enforce arc consistency. The seed survives every deletion, so a
// deleted option can only leave a singleton equal to the seed.
let passes=0
for(;;){
  let changes=0
  for(let u=0;u<size;u++){
    const a=C[u]>>>4,b=C[u]&15
    if(a===b)continue
    const i=u>>>1,j=(u<<1)&(size-1)
    if(a+1<Math.max(C[i]>>>4,C[i+h]>>>4)||b>1+Math.min(C[j]&15,C[j+1]&15)){
      C[u]=17*T[u]; changes++
    }
  }
  passes++
  if(!changes)break
  if(passes>2*w)throw Error('unexpected propagation length')
}
const pop=new Uint8Array(1<<14)
for(let i=1;i<pop.length;i++)pop[i]=pop[i>>1]+(i&1)
const hist=Array(n).fill(0)
let links=0, aCost=0,bCost=0,free=0
for(let u=0;u<size;u++){
  const a=C[u]>>>4,b=C[u]&15
  if(T[u]!==a&&T[u]!==b)throw Error('seed lost')
  if(a!==b&&u!==size-1){hist[pop[u&16383]+pop[u>>>14]]++;free++}
  for(let s=2*u;s<2*u+2;s++){
    const t=C[s&(size-1)],c=t>>>4,d=t&15
    if(a>c+1||b>d+1)throw Error('bad envelope')
    aCost+=Number(a<=c);bCost+=Number(b<=d)
    if(b>c+1&&u!==(s&(size-1))){
      if(a!==c+1||b!==d+1)throw Error('inconsistent pair')
      links++
    }
  }
}
assert.equal(aCost,bound);assert.equal(bCost,bound)
let dna=0n
for(let i=0;i<n;i++)dna+=BigInt(hist[i])*(0n**BigInt(i)+1n+2n**BigInt(i)+3n**BigInt(i))
console.log(JSON.stringify({w,k,seed:hash(T),raw,passes,charges,free,dna:String(dna),links,sha256:hash(C)}))
writeFileSync('pairs-'+w+'-'+k+'.bin',C)
