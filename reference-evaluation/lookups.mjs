// Exact-match lookup loads for the original w=8, k=9 case.
// Stored and queried words use the reference orientation.
import {readFileSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const get=name=>readFileSync(new URL(name,import.meta.url))
const T=get((process.argv[2]||'..')+'/seed-8-9.bin')
const P=get('../score-optimal/pairs-8-9.bin')
const K=1<<18
const min=new Uint8Array(65536),zeros=new Uint8Array(65536),flags=new Uint8Array(K)
for(let x=0;x<K;x++){
  const s=x.toString(4).padStart(9,'0')
  flags[x]=Number(/(.)\1{4}/.test(s))
  if(x<65536){
    const u=s.slice(1)
    min[x]=Math.min(...u)
    zeros[x]=parseInt([...u].map(c=>Number(+c===min[x])).join(''),2)
  }
}
function train(B,R){
  const counts=new Uint32Array(K)
  for(const r of R){
    if(r.name.startsWith('chrX'))continue
    let word=0,len=0
    for(let i=r.start;i<r.start+r.length;i++){
      if(B[i]>3){len=0;continue}
      word=((word<<2)|B[i])&(K-1)
      if(++len>=9)counts[word]++
    }
  }
  return counts
}
const values=[]
function observe(name,scope,B,R,counts){
  const N=counts?4:3
  const queries=new Uint32Array(K),lists=Array.from({length:N},()=>new Uint32Array(K))
  const prev=new Int32Array(N),choice=new Uint8Array(4),winBad=Array(N).fill(0)
  let windows=0,totalQ=0
  for(const r of R){
    if(scope==='chrX'&&r.name!=='chrX')continue
    let word=0,len=0
    for(let i=r.start;i<r.start+r.length;i++){
      if(B[i]>3){len=0;continue}
      word=((word<<2)|B[i])>>>0
      len++
      if(len>=9){queries[word&(K-1)]++;totalQ++}
      if(len<16)continue
      windows++
      const l=word>>>16,h=word&65535
      const mask=65535^((min[l]<=min[h]?zeros[l]<<8:0)|(min[h]<=min[l]?zeros[h]:0))
      const base=T[mask],p=P[mask]>>4,q=P[mask]&15
      const c=(word>>>(2*(7-p)))&(K-1),d=(word>>>(2*(7-q)))&(K-1)
      choice[0]=base
      choice[1]=flags[c]>flags[d]?q:p
      choice[2]=flags[c]===flags[d]?base:choice[1]
      if(counts)choice[3]=counts[c]===counts[d]?base:counts[c]<counts[d]?p:q
      for(let v=0;v<N;v++){
        const z=choice[v],x=z===p?c:d
        winBad[v]+=flags[x]
        const at=i-15+z
        if(len>16&&at<prev[v])throw Error('order')
        if(len===16||at!==prev[v])lists[v][x]++
        prev[v]=at
      }
    }
  }
  for(let v=0;v<N;v++){
    let entries=0,bad=0,squares=0,queryHits=0,keys=0,nonempty=0,maximum=0
    for(let i=0;i<K;i++){
      const a=lists[v][i]
      if(!a)continue
      entries+=a;bad+=a*flags[i];squares+=a*a;queryHits+=a*queries[i]
      nonempty+=queries[i];keys++;maximum=Math.max(maximum,a)
    }
    assert(Number.isSafeInteger(squares)&&Number.isSafeInteger(queryHits))
    values.push({name,scope,rule:['seed','published','stable','rare'][v],windows,winBad:winBad[v],entries,bad,keys,maximum,squares,totalQ,queryHits,nonempty})
  }
}
for(const name of ['ce11','dm6']){
  const B=get(name+'.codes'),R=JSON.parse(get(name+'.records.json'))
  assert.equal(R.filter(r=>r.name==='chrX').length,1)
  observe(name,'whole',B,R,null)
  observe(name,'chrX',B,R,train(B,R))
}
const checks=JSON.parse(readFileSync('observations.json'))
for(const r of values){
  if(r.scope==='whole'){
    const d=checks.find(q=>q.name===r.name&&q.w===8&&q.orientation==='reference')
    const key=r.rule==='seed'?'baseline':r.rule
    assert.equal(r.windows,d.windows);assert.equal(r.entries,d[key+'Positions']);assert.equal(r.bad,d[key+'Bad'])
    assert.equal(r.winBad,d[r.rule==='seed'?'baselineFlags':'revisedFlags'])
  }
  console.log(r.name,r.scope,r.rule,r.entries,r.bad,r.keys,r.maximum,(r.squares/r.entries).toFixed(3),(r.queryHits/r.totalQ).toFixed(3))
}
writeFileSync('lookups.json',JSON.stringify(values,null,2)+'\n')
