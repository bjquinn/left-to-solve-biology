// Scan entire assemblies, one parameter pair at a time. No window crosses a gap.
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const root=new URL('.',import.meta.url)
const get=name=>readFileSync(new URL(name,root))
const expected=JSON.parse(get('tables.json'))
const sha=t=>createHash('sha256').update(t).digest('hex')
const summaries=[]
const seeds=process.argv[2]||'..'
const columns=['segments','windows','baselineFlags','revisedFlags','changed','stableChanged','baselinePositions','baselineBad','publishedPositions','publishedBad','stablePositions','stableBad','allEqual','choices']
function scan(B,start,end,T,P,w,k,reverse){
  const m=w+k-1, mask=(1<<m)-1, limit=(1<<(k-4))-1
  let a=0,c=0,g=0,last=-1,run=0,bits=0,len=0,prev0=0,prev1=0,prev2=0
  let seg=0,windows=0,oldBad=0,newBad=0,changed=0,stableChanged=0,oldP=0,oldF=0,newP=0,newF=0,sp=0,sf=0,eq=0,choices=0
  for(let i=start;i<end;i++){
    let code=B[reverse?end-1-(i-start):i]
    if(code>3){len=0;last=-1;continue}
    if(reverse)code^=3
    run=code===last?run+1:1;last=code
    bits=((bits<<1)|Number(run>=5))&mask
    a=((a<<1)|Number(code===0))&mask
    c=((c<<1)|Number(code===1))&mask
    g=((g<<1)|Number(code===2))&mask
    len++
    if(len<m)continue
    const u=mask^(a||c||g||mask)
    const t=T[u], x=P[u]>>>4, y=P[u]&15
    if(t!==x&&t!==y)throw Error('seed')
    const badX=Number(!!((bits>>>(w-1-x))&limit)),badY=Number(!!((bits>>>(w-1-y))&limit))
    const flag=t===x?badX:badY,cleaner=badX>badY?y:x
    const tieSeed=badX===badY?t:cleaner,flagged=badX&badY
    windows++;oldBad+=flag;newBad+=flagged;changed+=Number(t!==cleaner);stableChanged+=Number(t!==tieSeed)
    eq+=Number(u===0);choices+=Number(x!==y)
    if(len===m){
      seg++;oldP++;newP++;sp++
      oldF+=flag;newF+=flagged;sf+=flagged
    }else{
      if(prev0>1+t||prev1>1+cleaner||prev2>1+tieSeed)throw Error('negative advance '+i)
      if(prev0!==1+t){oldP++;oldF+=flag}
      if(prev1!==1+cleaner){newP++;newF+=flagged}
      if(prev2!==1+tieSeed){sp++;sf+=flagged}
    }
    prev0=t;prev1=cleaner;prev2=tieSeed
  }
  assert.equal(stableChanged,oldBad-newBad)
  return [seg,windows,oldBad,newBad,changed,stableChanged,oldP,oldF,newP,newF,sp,sf,eq,choices]
}
function loadTable(w,k){
  const info=expected.find(z=>z.w===w&&z.k===k)
  const T=get(w===14?'../length-29/selected29.bin':seeds+'/seed-'+w+'-'+k+'.bin')
  const P=get('../score-optimal/pairs-'+w+'-'+k+'.bin')
  assert.equal(T.length,2**(w+k-1));assert.equal(P.length,T.length)
  assert.equal(sha(T),info.seed);assert.equal(sha(P),info.sha256)
  return [T,P]
}
function main(){
  for(const name of ['ce11','dm6']){
    const b=get(name+'.codes'),records=JSON.parse(get(name+'.records.json'))
    const rows=[['assembly','record','w','k','orientation',...columns].join(',')]
    for(const {w,k} of expected){
      const [T,P]=loadTable(w,k)
      for(const reverse of [false,true]){
        const orientation=reverse?'reverse':'reference'
        const total=columns.map(()=>0)
        for(const r of records){
          const a=scan(b,r.start,r.start+r.length,T,P,w,k,reverse)
          a.forEach((x,j)=>total[j]+=x)
          if(a[1])rows.push([name,r.name,w,k,orientation,...a].join(','))
        }
        const obj={name,w,k,orientation,...Object.fromEntries(columns.map((x,j)=>[x,total[j]]))}
        summaries.push(obj);console.log(JSON.stringify(obj))
      }
    }
    writeFileSync(name+'-by-record.csv',rows.join('\n')+'\n')
  }
  writeFileSync('observations.json',JSON.stringify(summaries,null,2)+'\n')
}
main()
