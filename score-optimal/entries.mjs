// Exact inclusion-exclusion calculation for a run of five identical letters.
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const [w,k]=process.argv.slice(2,4).map(Number), m=w+k-1,M=2**m
const C=readFileSync('pairs-'+w+'-'+k+'.bin')
const T=readFileSync(process.argv[4]||new URL('../seed-'+w+'-'+k+'.bin',import.meta.url))
assert.equal(C.length,M);assert.equal(T.length,M)
const pop=new Uint8Array(16384)
for(let x=1;x<pop.length;x++)pop[x]=pop[x>>1]+(x&1)
const all=Array.from({length:m+1},(_,r)=>[0**r,1,2**r,3**r])
const none=[0,0,0,0]
const memo=new Map()
const terms=new Float64Array(29)
function union(e,r){
  if(e===0)return none
  // Translation does not affect equality counts.
  e>>>=31-Math.clz32(e&-e)
  const key=32*e+r
  const cached=memo.get(key)
  if(cached!==undefined)return cached
  const result=[0,0,0,0]
  for(let b=1;b<=3;b++){
    let prev=0,subtotal=0
    for(let rem=e;rem;rem&=rem-1){
      const j=31-Math.clz32(rem&-rem)
      let term=b**(r-4)
      for(let f=prev;f;f&=f-1){
        const i=31-Math.clz32(f&-f)
        term-=terms[i]/(b**Math.min(4,j-i))
      }
      if(!Number.isSafeInteger(term))throw Error('rank error')
      terms[j]=term
      subtotal+=term
      prev|=1<<j
    }
    result[b]=subtotal
    if(!(subtotal>=0&&subtotal<=all[r][b]))throw Error("count")
  }

  memo.set(key,result)
  return result
}
const bits=(1<<(k-4))-1
const tests=Array.from({length:w},(_,i)=>bits<<(w-1-i))
const chain=x=>x&(x>>>1)&(x>>>2)&(x>>>3)&(x>>>4)
let orig=0,score=0,entered=0,revised=0,singletons=0
const byB=[0,0,0,0]
for(let u=0;u<M-1;u++){
  const low=chain(u^(M-1)),high=chain(u)
  if(!(low|high))continue
  const l=C[u]>>>4,h=C[u]&15
  const a=tests[l],b=tests[h]
  if(!((a|b)&(low|high)))continue
  const r=pop[u&16383]+pop[u>>>14]
  const x=(low&a)?all[r]:union(high&a,r)
  const y=(low&b)?all[r]:union(high&b,r)
  const either=(low&(a|b))?all[r]:union(high&(a|b),r)
  const v=u>>>1,z=v+(M>>>1)
  const t=T[u],flagged=t===l?x:y
  if(t!==l&&t!==h)throw Error('seed')
  const eq=Number(T[v]!==t+1),gt=Number(T[z]!==t+1)
  const eq2=Number((C[v]>>>4)!==l+1),gt2=Number((C[z]>>>4)!==l+1)
  for(let q=0;q<=3;q++){
    const old=flagged[q],now=x[q]+y[q]-either[q]
    if(now<0||now>old)throw Error('bad intersection')
    orig+=old;score+=now
    entered+=(3-q+eq+q*gt)*old
    revised+=(3-q+eq2+q*gt2)*now
    singletons+=(3-q)*(old-now)
    byB[q]+=old-now
  }
}
for(const s of [orig,score,entered,revised,singletons])assert(Number.isSafeInteger(s))
assert.equal(entered-revised,singletons)
const n=m+1
const charged=4n+(4n**BigInt(n)-4n)/BigInt(n)*BigInt(Math.ceil(n/w))
console.log(JSON.stringify({w,k,windows:String(4n**BigInt(m)),orig,score,saved:orig-score,byB,reduction:100*(orig-score)/orig,charged:String(charged),entered,revised,singletons,entryReduction:100*singletons/entered}))
