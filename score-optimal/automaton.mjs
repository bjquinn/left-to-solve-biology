// A second calculation. Count valid label assignments by the suffix run length.
// For new positions use the rotation identity, without inspecting incoming offsets
// at the revised rule.
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const [w,k]=process.argv.slice(2,4).map(Number), m=w+k-1,M=2**m
const C=readFileSync('pairs-'+w+'-'+k+'.bin')
const T=readFileSync(process.argv[4]||new URL('../seed-'+w+'-'+k+'.bin',import.meta.url))
assert.equal(C.length,M);assert.equal(T.length,M)
const pop=new Uint8Array(65536)
for(let i=1;i<pop.length;i++)pop[i]=pop[i>>1]+(i&1)
function count(word,length,b,blocked){
  let previous=-1,one=0,two=0,three=0,long=0,total=1
  for(let i=length-1;i>=0;i--){
    const bit=(word>>>i)&1,y=bit?b:1
    if(previous===bit){
      long=three+((blocked>>i)&1?0:long)
      three=two;two=one;one=total*(y-1)
    }else{
      previous=bit;one=total*y;two=three=long=0
    }
    total=one+two+three+long
    if(total===0)break
  }
  return total
}
const bits=(1<<(k-4))-1, word=(1<<k)-1
function potential(x){return x&(x>>1)&(x>>2)&(x>>3)&(x>>4)}
const initial=Array.from({length:4},(_,b)=>{
  const K=new Float64Array(1<<k)
  for(let m=0;m<K.length;m++)K[m]=count(m,k,b,bits)
  return K
})
const powers=Array.from({length:4},(_,b)=>Array.from({length:m+1},(_,r)=>b**r))
let orig=0, saved=0, entered=0, singletons=0
for(let u=0;u<M-1;u++){
  const x=T[u],i=w-1-x
  const p=(u>>i)&word
  if(!(potential(p)|potential(p^word)))continue
  const a=C[u]>>4,d=C[u]&15
  if(a!==x&&d!==x)throw Error('seed lost')
  const y=a+d-x,j=w-1-y,q=(u>>j)&word
  const r=pop[u&65535]+pop[u>>>16]
  const b0=T[u>>1]===x+1,b1=T[(M>>1)+(u>>1)]===x+1
  for(let b=0;b<=3;b++){
    const total=powers[b][r]
    const fail=total-initial[b][p]*powers[b][r-pop[p]]
    if(!fail)continue
    orig+=fail
    entered+=fail*(4-Number(b0)-b*Number(b1))
    if(x===y)continue
    const clean=initial[b][q]*powers[b][r-pop[q]]
    if(!clean)continue
    const both=count(u,m,b,(bits<<i)|(bits<<j))
    const gain=clean-both
    if(!(0<=gain&&gain<=fail))throw Error('range')
    saved+=gain
    singletons+=gain*(3-b)
  }
}
const got={w,k,orig,saved,score:orig-saved,entered,singletons,revised:entered-singletons}
const expected=JSON.parse(readFileSync(new URL('expected.json',import.meta.url),'utf8')).find(r=>r.w===w&&r.k===k)
for(const key of Object.keys(got)){
  assert(Number.isSafeInteger(got[key]))
  assert.equal(got[key],expected[key],key)
}
console.log(JSON.stringify(got))
