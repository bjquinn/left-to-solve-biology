// Additional independent alternatives at (14,15) for the prime length 29.
// Input has the first letter at the high bit. Run verify29.mjs first.
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const T=readFileSync(process.argv[2]||'selected29.bin')
const M=1<<28
assert.equal(T.length,M)
assert.equal(createHash('sha256').update(T).digest('hex'),'6fe774d5d83e587734fceae42b587c8945fdc59a0fded8b35fc193153e202dda')
const A=new Uint8Array(M)
const hist=Array(29).fill(0)
const pop=new Uint8Array(1<<14)
for(let i=1;i<pop.length;i++)pop[i]=pop[i>>1]+(i&1)
const charge=(l,x,r)=>Number(l!==1+x)+Number(x!==1+r)
let free=0
for(let u=1;u<M-2;u++){
  if(u===M/2-1)continue
  const i=u>>1,j=i+M/2,k=(2*u)&(M-1)
  if(A[i]||A[j]||A[k]||A[k+1])continue
  const a=T[i],b=T[j],c=T[k],d=T[k+1],x=T[u]
  const lo=Math.max(0,a-1,b-1),hi=Math.min(13,c+1,d+1)
  for(let y=lo;y<=hi;y++){
    if(y===x||charge(a,x,c)!==charge(a,y,c)||charge(b,x,d)!==charge(b,y,d))continue
    A[u]=y+1
    hist[pop[u&16383]+pop[u>>14]]++
    free++
    break
  }
}
let dna=0n,n=0
for(let u=0;u<M;u++)if(A[u]){
  n++
  assert(u!==0 && u!==M-2 && u!==M-1 && u!==M/2-1)
  const y=A[u]-1
  assert(y>=0&&y<14&&y!==T[u])
  for(let bit=0;bit<=1;bit++){
    const v=(bit<<27)+(u>>1),z=((2*u)&(M-1))+bit
    assert(!A[v]&&!A[z])
    assert(T[v]<=y+1 && y<=T[z]+1)
    assert.equal(Number(T[v]===T[u]+1)+Number(T[u]===T[z]+1),
                 Number(T[v]===y+1)+Number(y===T[z]+1))
  }
}
assert.equal(n,free)
for(let r=0;r<=28;r++)dna+=BigInt(hist[r])*(1n+2n**BigInt(r)+3n**BigInt(r)+(r===0?1n:0n))
console.log(JSON.stringify({free,dna:String(dna),hist,alternativeSHA256:createHash('sha256').update(A).digest('hex')}))
if(process.argv[3]) (await import('node:fs')).writeFileSync(process.argv[3],A)

// Exact counts for a five-letter run anywhere in the sampled 15-mer.
// Use after flex29.mjs, with T the original table, A an alternative plus one or zero.
function runCounts(T,A){
  const K=15
  // F[b,d,i,t] counts the legal assignments to a run of t one-bits
  // starting at relative position i in the union of samples at 0 and d.
  const F=new Float64Array(4*14*29*29),pow=new Float64Array(4*29)
  for(let b=0;b<=3;b++){
    for(let k=0;k<=28;k++)pow[29*b+k]=b**k
    for(let d=0;d<=13;d++)for(let i=0;i<K+d;i++){
      const start=((14*b+d)*29+i)*29
      F[start]=1
      // suffix run lengths 1,2,3,4,5 or more
      let p=b,q=0,r=0,s=0,h=0
      for(let t=1;t<=K+d-i;t++){
        const z=i+t-1
        if(z<=14||z>=d+4)h=0
        const total=F[start+t]=p+q+r+s+h
        h+=s;s=r;r=q;q=p;p=(b-1)*total
      }
    }
  }
  const wt=new Float64Array(29)
  for(let k=0;k<=28;k++)wt[k]=Number(k===0)+1+2**k+3**k
  const P=new Uint8Array(65536)
  for(let i=1;i<=65535;i++)P[i]=P[i>>1]+(i&1)
  // v is a low-bit-first union, d the distance between sample starts.
  function legal(v,d,out){
    const n=15+d
    let l1=1,l2=1,l3=1
    for(let i=0;i<n;){
      const x=v&1
      let t=31-Math.clz32((x?~v:v)&-(x?~v:v))
      if(t<0||t>n-i)t=n-i
      if(!x){
        if(t>=5&&(i<=10||i+t>=d+5))return 0
      }else{
        const s=(d*29+i)*29+t
        l1*=F[14*29*29+s];l2*=F[28*29*29+s];l3*=F[42*29*29+s]
      }
      i+=t;v>>>=t
    }
    return l1+l2*pow[58+out]+l3*pow[87+out]
  }
  const one=new Float64Array(32768*14)
  for(let v=0;v<32768;v++)for(let i=0;i<=13;i++)one[14*v+i]=legal(v,0,i)
  let bad=0,improved=0,freeBad=0,used=0
  for(let u=0;u<M-1;u++){
    const r=P[u&65535]+P[u>>>16]
    const x=T[u],v=(u>>>(13-x))&32767
    const fail=wt[r]-one[14*v+r-P[v]]
    bad+=fail
    if(!A[u]||!fail)continue
    freeBad+=fail
    const y=A[u]-1,a=(u>>>(13-y))&32767
    const alt=one[14*a+r-P[a]]
    if(!alt)continue
    const d=Math.abs(y-x)
    const joint=(u>>>(13-Math.max(x,y)))&((1<<(15+d))-1)
    const both=legal(joint,d,r-P[joint&65535]-P[joint>>>16])
    const gain=alt-both
    if(gain<0||gain>fail||!Number.isSafeInteger(gain))throw Error('gain '+u)
    improved+=gain
    used+=Number(gain>0)
  }
  assert(Number.isSafeInteger(bad)&&Number.isSafeInteger(improved))
  console.log(JSON.stringify({total:String(4n**28n),bad,freeBad,used,improved,revised:bad-improved,percent:100*improved/bad}))
}
runCounts(T,A)
