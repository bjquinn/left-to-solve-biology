// Sequence-level census of every substitution within a valid segment.
// Three rules in four worlds, one for each possible letter at the site.
import {Worker,isMainThread,parentPort,workerData} from 'node:worker_threads'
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

// The 33-letter coordinate frame has its edit at 16 even near an end.
// Only complete sixteen-letter windows are included. In a single sweep,
// shift three occupancy masks as if the site had none of A,C,G.
// For each proposed replacement insert its bit at the current position.
function collect(z,i,lo,hi,out) {
  let a=0,c=0,g=0
  out.fill(0)
  for(let h=lo;h<hi;h++){
    const letter=h===i?3:z[h]
    a=((a<<1)|Number(letter===0))&65535
    c=((c<<1)|Number(letter===1))&65535
    g=((g<<1)|Number(letter===2))&65535
    if(h<lo+15)continue
    const k=h-i+1
    const bit=(k>=1&&k<=16)?(1<<(k-1)):0
    const key=a?65535-a:c?131071-c:g?196607-g:196608
    const ka=bit?65535-(a|bit):key
    const kc=bit&&!a?131071-(c|bit):key
    const kg=bit&&!a&&!c?196607-(g|bit):key
    out[0]|=1<<(k+initial[ka])
    out[1]|=1<<(k+stable[ka])
    out[2]|=1<<(k+match[ka])
    out[3]|=1<<(k+initial[kc])
    out[4]|=1<<(k+stable[kc])
    out[5]|=1<<(k+match[kc])
    out[6]|=1<<(k+initial[kg])
    out[7]|=1<<(k+stable[kg])
    out[8]|=1<<(k+match[kg])
    out[9]|=1<<(k+initial[key])
    out[10]|=1<<(k+stable[key])
    out[11]|=1<<(k+match[key])
  }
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
  let lo=center,hi=center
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

function census(name,orientation){
  const z=get('../reference-evaluation/'+name+'.codes')
  assert.equal(createHash('sha256').update(z).digest('hex'),hashes[name])
  const rev=orientation==='reverse'
  if(rev){z.reverse();for(let h=0;h<z.length;h++)if(z[h]<4)z[h]^=3}
  let sites=0,segments=0,windows=0,checks=0,boundary=0,sampleSites=0
  const totals=schemes.map(()=>[0,0,0,0,0]),sample=schemes.map(()=>[0,0,0,0])
  const out=new Int32Array(12)
  for(let start=0;start<z.length;){
    if(z[start]>3){start++;continue}
    let end=start+1
    while(end<z.length&&z[end]<4)end++
    if(end-start>=16){
      segments++
      windows+=end-start-15
      for(let i=start;i<end;i++){
        sites++
        const lo=Math.max(start,i-16),hi=Math.min(end,i+17)
        const edge=hi-lo<33
        if(edge)boundary++
        const check=edge||sites%65536===1
        if(check)checks+=3
        const subsample=!edge&&((rev?z.length-1-i:i)-16)%101===0
        if(subsample)sampleSites++
        collect(z,i,lo,hi,out)
        const old=z[i]
        for(let next=0;next<4;next++){
          if(next===old)continue
          for(let r=0;r<3;r++){
            const a=out[3*old+r],b=out[3*next+r],common=a&b&~(511<<8)
            const u=pop(a&~b),v=pop(b&~a),f=pop(a&~common),lost=pop(cover(a)&~cover(common))
            const t=totals[r]
            t[0]+=u;t[1]+=v;t[2]+=f;t[3]+=lost;t[4]+=Number(f===0)
            if(subsample){
              const s=sample[r]
              s[0]+=u;s[1]+=v;s[2]+=f;s[3]+=lost
            }
            if(check)assert.deepEqual([u,v,f,lost],brute(z,i,next,false,tables[r]))
          }
        }
      }
    }
    start=end
  }
  const reference=JSON.parse(get("observed.json")).filter(x=>x.name===name&&x.orientation===orientation&&x.w===8)
  const trial=JSON.parse(get("isolated.json")).filter(x=>x.name===name&&x.orientation===orientation)
  assert.equal(sites,windows+15*segments)
  return schemes.map((kind,r)=>{
    const k=trial.find(x=>x.kind===kind),w=reference.find(x=>x.kind===kind)
    assert.equal(k.sites,sampleSites)
    assert.deepEqual([k.lost,k.gained,k.missing,k.uncovered],sample[r])
    assert.equal(w.windows,windows)
    assert.equal(w.segments,segments)
    const [lost,gained,missing,uncovered,noLoss]=totals[r]
    // Each stored pair is necessarily lost under each of the 27 edits
    // within its text. Additional losses must occur outside the text.
    const direct=27*w.positions
    assert.ok(missing>=direct&&lost>=missing-direct&&missing>=lost)
    return {name,orientation,kind,segments,sites,boundary,substitutions:3*sites,
            positions:w.positions,lost,gained,missing,direct,outside:missing-direct,
            uncovered,noLoss,checks,sampleSites}
  })
}
if(isMainThread){
  const workers=[]
  for(const name of Object.keys(hashes)){
    for(const orientation of ['reference','reverse']){
      workers.push(new Promise((resolve,reject)=>{
        const w=new Worker(new URL(import.meta.url),{workerData:{name,orientation}})
        w.once('message',data=>{console.log(name,orientation,'checked',data[0].sites,'sites');resolve(data)})
        w.once('error',reject)
        w.once('exit',n=>{if(n!==0)reject(Error('worker exited '+n))})
      }))
    }
  }
  const rows=(await Promise.all(workers)).flat()
  const path=new URL("census.json",here)
  if(process.argv.includes('--check'))assert.deepEqual(JSON.parse(readFileSync(path)),rows)
  else writeFileSync(path,JSON.stringify(rows,null,2)+"\n")
  for(const row of rows)console.log(JSON.stringify(row))
}else{
  parentPort.postMessage(census(workerData.name,workerData.orientation))
}
