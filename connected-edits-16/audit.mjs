// Independent verifier for the two price files. Uses only Node built-ins.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
const read=name=>readFileSync(new URL(name,import.meta.url))
const ref=read('../binary-optimum/offsets.bin')
assert.equal(ref.length,65536)
for(const a of ref) assert(a<16)
assert.equal(ref[32767],0)
assert.equal(ref[65534],15)
const target='00100100100100101'
const cut=(w,h)=>w.slice(h)+w.slice(0,h)
const bitString=x=>x.toString(2).padStart(16,'0')

// Enumerate the two visited positions and the switch on each arc.
// At hole a choose d. At hole d choose a. Each intervening arc has
// one choice of switch boundary, including at the right endpoint.
const twos=[]
for(let a=0;a<17;a++) for(let d=a+1;d<17;d++){
  for(let i=a+1;i<=d;i++) for(let j=d+1;j<=a+17;j++){
    const row=[]
    for(let h=0;h<17;h++){
      const k=h<a?h+17:h
      const p=i<=k && k<j?a:d
      row.push((p-h+16)%17)
      assert.notEqual(p,h)
    }
    const moves=row.map((p,h)=>1+row[(h+1)%17]-p)
    assert(moves.every(x=>x>=0) && moves.filter(x=>x>0).length===2)
    twos.push(row)
  }
}
assert.equal(twos.length,6936)
assert.equal(new Set(twos.map(row=>row.join(','))).size,6936)
const baseline=Array.from({length:17},(_,i)=>ref[parseInt(cut(target,i).slice(1),2)])
const distance=Math.min(...twos.map(r=>r.filter((x,j)=>x!==baseline[j]).length))
assert.equal(distance,4)
console.log('Distinct two-position patterns',twos.length,'minimum changes at the exceptional mask',distance)

for(const b of [2,3]){
  const [given,U,R,rows]=JSON.parse(gunzipSync(read('price-'+b+'.json.gz')).toString())
  assert.equal(given,b)
  assert.equal(U,b===2?18432:78732)
  assert.equal(R,b===2?7621632:50795262)
  let tested=0,peak=b*R
  const vectors=new Map()
  for(const [u,values] of rows){
    assert(Number.isInteger(u) && u>0 && u<65535 && values.length===15)
    const w=bitString(u)
    assert(!vectors.has('0'+w))
    tested+=b**(w.split('1').length-1)
    const p=ref[u]
    values.splice(p,0,0)
    const zero=[],one=[]
    for(const [i,x] of values.entries()){
      assert(Number.isSafeInteger(x))
      const a=b*x,c=i===p?0:U-x
      assert(Number.isSafeInteger(a) && Number.isSafeInteger(c))
      assert.equal(a+b*c,i===p?0:b*U)
      peak=Math.max(peak,Math.abs(a),Math.abs(c))
      zero.push(a)
      one.push(c)
    }
    vectors.set('0'+w,zero)
    vectors.set('1'+w,one)
  }
  // Every sum and product below is therefore an exact integer.
  assert(Number.isSafeInteger(40*peak))
  assert.equal(tested,b===2?2365060:50712633)
  const empty=Array(16).fill(0)
  let total=0,checked=0,hard=0
  for(let m=1;m<131071;m++){
    const w=m.toString(2).padStart(17,'0')
    const rot=Array.from({length:17},(_,i)=>cut(w,i))
    if(rot.some(s=>s<w)) continue
    total++
    const offsets=rot.map(s=>ref[parseInt(s.slice(1),2)])
    const steps=offsets.map((v,i)=>1+offsets[(i+1)%17]-v)
    assert(steps.every(x=>x>=0))
    const center=w===target
    assert.equal(steps.filter(x=>x>0).length,center?3:2)
    const a=rot.map(s=>vectors.get(s)??empty)
    const low=a.reduce((sum,v)=>sum+Math.min(...v),0)
    if(low<(center?0:-b*R)) hard++
    if(!center && low===0) continue
    checked++
    // Directly relax every allowed edge. Pay at the departing offset.
    const startCost=b*R*(center?3:2)
    for(let start=0;start<16;start++){
      let d=new Float64Array(16),next=new Float64Array(16)
      d.fill(Infinity)
      d[start]=0
      for(const v of a){
        next.fill(Infinity)
        for(let i=0;i<16;i++){
          const base=d[i]+v[i]
          for(let j=Math.max(0,i-1);j<16;j++){
            const trial=base+(j>=i?b*R:0)
            if(trial<next[j]) next[j]=trial
          }
        }
        const tmp=next
        next=d
        d=tmp
      }
      assert(d[start]>=startCost)
    }
    const targetPrice=center?b*R:0
    for(const row of twos){
      let amount=0
      for(let j=0;j<17;j++) amount+=a[j][row[j]]
      assert(amount>=targetPrice)
    }
  }
  assert.equal(total,7710)
  assert.equal(checked,b===2?1789:1148)
  console.log('Layer',b,'masks',rows.length,'windows',tested,'active',checked,
              'classes needing more than coordinate minima for 3+ charges',hard)
}
console.log('All two-position patterns and full forward-walk bounds verified.')
