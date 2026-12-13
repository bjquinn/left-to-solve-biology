// Sequence-level check for one isolated substitution at a time.
// Window starts 0..17 cover a 33-letter block. The changed base is at 16.
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const here=new URL('.',import.meta.url)
const get=p=>readFileSync(new URL(p,here))
const seed=get('../seed-8-9.bin')
const schemes=['seed','offset','fragment']
const tables=schemes.map(name=>{
  if(name==='seed')return Buffer.concat([seed,seed,seed,seed])
  const t=get('8-'+name+'.bin')
  return Buffer.concat([t.subarray(131072),t.subarray(65536,131072),t.subarray(0,65536),seed])
})
const [initial,stable,match]=tables
const hashes={
  ce11:'12c8c138977ccc09348fafde1b65582fe1d0267441cd6c369113767d923589ba',
  dm6:'0ba1db1822d5f5224420434a2da7c8794b5747cdb3b7c4900fd1211197a03caa'
}
function selected(block, out) {
  let a=0,c=0,g=0,p=0,q=0,r=0
  for(let j=0;j<33;j++) {
    const b=block[j]
    a=((a<<1)|Number(b===0))&65535
    c=((c<<1)|Number(b===1))&65535
    g=((g<<1)|Number(b===2))&65535
    if(j<15)continue
    const index=a?65535-a:c?131071-c:g?196607-g:196608
    const i=j-15
    p|=1<<(i+initial[index])
    q|=1<<(i+stable[index])
    r|=1<<(i+match[index])
  }
  out[0]=p;out[1]=q;out[2]=r
}
function pop(x){
  x=x-((x>>>1)&0x55555555)
  x=(x&0x33333333)+((x>>>2)&0x33333333)
  return (((x+(x>>>4))&0x0F0F0F0F)*0x01010101)>>>24
}
function cover(x) {
  const two=x|(x<<1), four=two|(two<<2),eight=four|(four<<4)
  // Bit 32, if covered, belongs to a right neighbor unchanged by the edit.
  return eight|(x<<8)
}
function brute(z,center,replace,reverse,rule) {
  // Include 16 more window starts on either side, where available.
  let lo=center-16,hi=center+16
  while(lo>0 && lo>center-32 && z[lo-1]<4)lo--
  while(hi+1<z.length && hi<center+32 && z[hi+1]<4)hi++
  let a=Array.from(z.subarray(lo,hi+1)),p=center-lo
  if(reverse){a=a.reverse().map(x=>x^3);p=a.length-1-p}
  const b=a.slice();b[p]=replace
  function picks(s){
    const out=new Map()
    for(let i=0;i+16<=s.length;i++){
      const w=s.slice(i,i+16),low=Math.min(...w)
      const m=Number.parseInt(w.map(x=>Number(x!==low)).join(""),2)
      const j=i+rule[65536*low+m]
      out.set(j,s.slice(j,j+9).join(""))
    }
    return out
  }
  const x=picks(a),y=picks(b),labels=new Set(),shared=new Set()
  let lost=0,changed=0,gained=0
  for(const [j,text] of x){
    if(!y.has(j))lost++
    if(y.get(j)!==text)changed++
    for(let h=j;h<j+9;h++){
      labels.add(h)
      if(y.get(j)===text)shared.add(h)
    }
  }
  for(const j of y.keys())if(!x.has(j))gained++
  return [lost,gained,changed,labels.size-shared.size]
}
let rows=[]
for(const [name,digest] of Object.entries(hashes)){
  const z=get('../reference-evaluation/'+name+'.codes')
  assert.equal(createHash('sha256').update(z).digest('hex'),digest)
  for(const reverse of [false,true]){
    let sites=0,bruteChecks=0
    const totals=schemes.map(()=>[0,0,0,0])
    const before=[0,0,0],after=[0,0,0],block=new Uint8Array(33)
    for(let i=16;i+16<z.length;i+=101){
      let good=true
      for(let j=0;j<33;j++){
        const c=z[i+j-16]
        if(c>3){good=false;break}
        if(reverse)block[32-j]=c^3
        else block[j]=c
      }
      if(!good)continue
      sites++
      const old=block[16]
      selected(block,before)
      for(let next=0;next<4;next++){
        if(next===old)continue
        block[16]=next
        selected(block,after)
        for(let r=0;r<3;r++){
          const a=before[r],b=after[r],common=a&b&~(511<<8)
          const u=pop(a&~b),v=pop(b&~a),f=pop(a&~common),lost=pop(cover(a)&~cover(common))
          totals[r][0]+=u;totals[r][1]+=v;totals[r][2]+=f;totals[r][3]+=lost
          if(sites%4096===1) {
            assert.deepEqual([u,v,f,lost],brute(z,i,next,reverse,tables[r]))
            bruteChecks++
          }
        }
      }
    }
    const orientation=reverse?'reverse':'reference'
    for(let i=0;i<3;i++){
      const [lost,gained,missing,uncovered]=totals[i]
      const row={name,orientation,kind:schemes[i],sites,substitutions:3*sites,lost,gained,missing,uncovered,bruteChecksPerRule:bruteChecks/3}
      console.log(JSON.stringify(row))
      rows.push(row)
    }
  }
}
writeFileSync(new URL("isolated.json",here),JSON.stringify(rows,null,2)+"\n")
