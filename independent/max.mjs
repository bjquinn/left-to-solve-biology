// Count the largest family of independent choices consistent with a fixed
// list of permitted offsets for each mask. Node.js built-ins only.
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import {join} from 'node:path'
import assert from 'node:assert/strict'
const folder=process.argv[3]||fileURLToPath(new URL('../score-optimal/',import.meta.url))

const hashes={
  15:'3f80f7a1209a6ab010224905cdc46172104dad8900e86beb327c79a33d38201c',
  3:'00f102c9977afe7efcb054b88ced6fa5fbf98d0234f4ac2a9a59f362676f3303',
  8:'a91c0e5418fa363ebc082c9e7fd64cc9a6471910d23405a05de1990c4f2c18cb',
  11:'9261409c938b3ada723af1b43af2e218edc11b02389d9ac7d9521fbebddaf7b0',
  14:'ee2d9c299ac37e3685dee4932c66e582c9b47c0719376d5ac43732e84aa55e3d'
}
function choices(w,k){
  const raw=readFileSync(w===15 ? new URL('choice-15-16.dat',import.meta.url) : join(folder,'choice-'+w+'-'+k+'.dat'))
  if(w===15){
    assert.equal(raw.subarray(0,4).toString(),'Q153')
    const offsets=[]
    for(let j=4;j<raw.length;){
      assert(raw.readUInt32LE(j)<=65536)
      offsets.push(j+4)
      j+=4+8*raw.readUInt32LE(j)
    }
    assert.equal(offsets.length,30)
    for(let i=0;i<30;i++){
      const count=raw.readUInt32LE(offsets[i]-4)
      for(let p=0;p<2*count;p++)assert(raw.readUInt32LE(offsets[i]+4*p)<(i?raw.readUInt32LE(offsets[i-1]-4):256))
    }
    let a=Uint16Array.of(0)
    while(offsets.length){
      const t=offsets.pop(),b=offsets.length?new Uint16Array(2*a.length):new Uint8Array(2*a.length)
      // Each used entry in this particular encoding fits in 16 bits.
      for(let i=0;i<a.length;i++){
        const p=t+a[i]*8
        b[2*i]=raw[p]|raw[p+1]<<8
        b[2*i+1]=raw[p+4]|raw[p+5]<<8
      }
      a=b
    }
    assert.equal(createHash('sha256').update(a).digest('hex'),hashes[w])
    return a
  }
  const m=w+k-1,sizes=[]
  assert.deepEqual(raw.subarray(0,8),Buffer.from([68,80,65,49,w,k,m,0]))
  for(let i=8;i<raw.length;){
    sizes.push(i+4)
    i+=4+4*raw.readUInt32LE(i)
  }
  assert.equal(sizes.length,m)
  let a=Uint16Array.of(0)
  while(sizes.length){
    let p=sizes.pop(),n=a.length
    const b=sizes.length ? new Uint16Array(n*2) : new Uint8Array(n*2)
    for(let i=0;i<n;i++){
      let j=p+4*a[i]
      b[i]=raw[j]|raw[j+1]<<8
      b[i+n]=raw[j+2]|raw[j+3]<<8
    }
    a=b
  }
  assert.equal(createHash('sha256').update(a).digest('hex'),hashes[w])
  return a
}
const pop=new Uint8Array(1<<15)
for(let i=1;i<pop.length;i++)pop[i]=pop[i>>1]+(i&1)
const ones=x=>pop[x&32767]+pop[x>>>15]
const flex=c=>(c>>4)!==(c&15)


// For the four precomputed tables use high-bit-first indexing.
// For w=15 the constructor uses low-bit-first indexing.
function solve(w,k){
  const C=choices(w,k)
  const M=C.length,h=M/2,m=w+k-1,rev=w===15
  assert.equal(M,2**m)
  assert(m<=30)
  const low=x=>C[x]>>>4
  const high=x=>C[x]&15
  const first=rev?M-2:h-1,last=rev?h-1:M-2
  assert.equal(C[first],0)
  assert.equal(C[last],17*(w-1))
  let nodes=0,arcs=0,ends=0,starts=0,charges=0
  const endHist=Array(m+1).fill(0),allHist=Array(m+1).fill(0)
  const H=Array(w+1).fill(0)
  for(let u=0;u<M;u++){
    const a=low(u),b=high(u)
    if(a>b||b>=w)throw Error('bad offset')
    const v=rev?u>>>1:(u*2)&(M-1),z=rev?v+h:v+1
    if(a>low(v)+1||a>low(z)+1||b>high(v)+1||b>high(z)+1)throw Error('envelope')
    charges+=Number(a<=low(v))+Number(a<=low(z))
    if(a===b||u===M-1)continue
    nodes++
    allHist[ones(u)]++
    // An arrow means choosing high here forces high at the successor.
    const l=v!==u&&b>low(v)+1, r=z!==u&&b>low(z)+1
    if(!l&&!r){ends++;endHist[ones(u)]++}
    else {
      if(!l||!r||z===M-1)throw Error('partial branching '+u)
      if(b!==high(v)+1||b!==high(z)+1||a!==low(v)+1||a!==low(z)+1)throw Error('misaligned')
      arcs+=2
    }
    // Follow the particular arrow that appends the outgoing symbol.
    const prev=rev?(u*2&(M-1))+(u>=h):((u>>>1)+h*(u&1))
    if(prev===u||high(prev)<=a+1){
      starts++
      let y=u,n=1
      for(;;){
        const t=rev?(y>>>1)+h*(y&1):(y*2&(M-1))+(y>=h)
        if(y===t||high(y)<=low(t)+1)break
        if(high(t)+1!==high(y)||!flex(C[t])||t===M-1)throw Error('chain')
        y=t;n++
        if(n>w)throw Error('cycle')
      }
      H[n]++
    }
  }
  assert.equal(starts,ends)
  assert.equal(H.reduce((s,x,i)=>s+x*i,0),nodes)
  assert.equal(charges,2+(2*M-2)/(m+1)*Math.ceil((m+1)/w))
  function mass(hist,q=4){
    return hist.reduce((s,x,j)=>{
      let copies=0n
      for(let i=0;i<q;i++)copies+=BigInt(i)**BigInt(j)
      return s+BigInt(x)*copies
    },0n)
  }
  const answer={w,k,nodes,arcs,ends,allDNA:String(mass(allHist)),freeDNA:String(mass(endHist)),
     charges,chains:H,endsByOnes:endHist}
  console.log(JSON.stringify(answer))
}
for(const [w,k] of [[8,9],[3,16],[11,12],[14,15],[15,16]]){
  if(process.argv[2]==w||((!process.argv[2]||process.argv[2]==='all')))solve(w,k)
}
