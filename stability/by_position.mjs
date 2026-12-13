// Recompute the loss of stored pairs in order of original position.
// No edited string or 33-letter block is needed. Use a sliding buffer
// containing only the last eight complete windows.
import {Worker, isMainThread, parentPort, workerData} from 'node:worker_threads'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const get=path=>readFileSync(new URL(path,import.meta.url))
const expected={
  ce11:'12c8c138977ccc09348fafde1b65582fe1d0267441cd6c369113767d923589ba',
  dm6:'0ba1db1822d5f5224420434a2da7c8794b5747cdb3b7c4900fd1211197a03caa'
}
const rules=['seed','offset','fragment']
const data=[get('../seed-8-9.bin'),get('8-offset.bin'),get('8-fragment.bin')]
const tables=data.map((x,r)=>[r?131072:0,r?65536:0,0,0].map(i=>x.subarray(i,i+65536)))
function scan(name,orientation) {
  const z=get('../reference-evaluation/'+name+'.codes')
  assert.equal(createHash('sha256').update(z).digest('hex'),expected[name])
  if(orientation==='reverse'){z.reverse();for(let i=0;i<z.length;i++)if(z[i]<4)z[i]=3-z[i]}
  const counts=rules.map(()=>({positions:0,slots:0,outside:0}))
  // Occurrences of each letter, and the first and last window producing p.
  const masks=new Uint16Array(32),live=new Uint16Array(4)
  const first=new Int32Array(24),last=new Int32Array(24)
  function retained(t,p,j,alt,a,b) {
    for(let i=a;i<=b;i++){
      const bit=1<<(i+15-j),base=(i&7)*4
      let c=0
      while(c<alt&&!(masks[base+c]&~bit))c++
      const ones=(masks[base+c]&~bit)|(c===alt?bit:0)
      if(i+t[c][65535-ones]===p)return true
    }
    return false
  }
  function count(p,low,high){
    for(let r=0;r<3;r++){
      const key=8*r+(p&7)
      const l=first[key]
      if(l<0)continue
      const u=last[key],s=counts[r],t=tables[r]
      first[key]=-1
      s.positions++
      // The edit must hit every supporting window, hence j in [u,l+15].
      // If it hits the stored fragment then the pair is lost for certain.
      for(let j=u;j<p;j++){
        s.slots+=3
        for(let v=0;v<4;v++){
          if(v!==z[j]&&!retained(t,p,j,v,low,Math.min(j,high)))s.outside++
        }
      }
      for(let j=p+9;j<=l+15;j++){
        s.slots+=3
        for(let v=0;v<4;v++){
          if(v!==z[j]&&!retained(t,p,j,v,Math.max(low,j-15),high))s.outside++
        }
      }
    }
  }
  let windows=0
  for(let start=0;start<z.length;){
    if(z[start]>3){start++;continue}
    let end=start+1
    while(end<z.length&&z[end]<4)end++
    if(end-start>=16){
      first.fill(-1)
      live.fill(0)
      for(let j=start;j<end;j++){
        for(let c=0;c<4;c++)live[c]<<=1
        live[z[j]]++
        if(j<start+15)continue
        windows++
        const i=j-15
        const base=(i&7)*4
        for(let c=0;c<4;c++)masks[base+c]=live[c]
        let c=0
        while(!live[c])c++
        const x=65535-live[c]
        for(let r=0;r<3;r++){
          const p=i+tables[r][c][x],at=8*r+(p&7)
          if(first[at]===-1)first[at]=i
          else assert.equal(last[at]+1,i)
          last[at]=i
        }
        count(i,Math.max(start,i-7),i)
      }
      for(let p=end-15;p<=end-9;p++)count(p,Math.max(start,p-7),end-16)
      assert.ok(first.every(x=>x===-1))
    }
    start=end
  }
  const obs=JSON.parse(get('observed.json'))
  return rules.map((kind,r)=>{
    let {positions,slots,outside}=counts[r]
    assert.equal(slots,3*(8*positions-windows))
    assert.ok(0<=outside&&outside<=slots)
    const row=obs.find(x=>x.name===name&&x.orientation===orientation&&x.w===8&&x.kind===kind)
    assert.equal(row.positions,positions)
    return {name,orientation,kind,positions,slots,outside,missing:27*positions+outside}
  })
}
if(isMainThread){
  const runs=[]
  for(let name of Object.keys(expected)){
    for(let orientation of ['reference','reverse']){
      runs.push(new Promise((resolve,reject)=>{
        const worker=new Worker(new URL(import.meta.url),{workerData:{name,orientation}})
        worker.once('message',resolve)
        worker.once('error',reject)
        worker.once('exit',n=>{if(n!==0)reject(Error('worker exited '+n))})
      }))
    }
  }
  const rows=(await Promise.all(runs)).flat()
  const census=JSON.parse(get('census.json'))
  assert.equal(census.length,rows.length)
  for(let row of rows){
    console.log(JSON.stringify(row))
    const found=census.find(x=>x.name===row.name&&x.orientation===row.orientation&&x.kind===row.kind)
    for(const k of ['positions','outside','missing'])assert.equal(row[k],found[k])
  }
  console.log('All 12 counts of missing pairs match.')
}else{
  parentPort.postMessage(scan(workerData.name,workerData.orientation))
}
