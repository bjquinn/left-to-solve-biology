// A string-based check independent of switches.py. Run from any folder.
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'

const offsets=readFileSync(new URL('../binary-optimum/offsets.bin',import.meta.url))
function pick(word){
  const min=Math.min(...word)
  return offsets[word.reduce((v,x)=>v*2+(x!==min),0)]
}
const mask=i=>i.toString(2).padStart(16,'0')
function score(x,y){return x>1+y ? Infinity : Number(x!==1+y)}
function test(b){
  const options=new Map()
  // Letters 1,...,b+1 come from the active layer. A new zero is smaller.
  const alphabet=Array.from({length:b+2},(_,i)=>i)
  let allowed=0, classes=0
  for(let i=0;i<65535;i++){
    const bits=mask(i), word=Array.from(bits,x=>1+Number(x))
    const prev=alphabet.map(y=>pick([y,...word.slice(0,15)]))
    const next=alphabet.map(y=>pick([...word.slice(1),y]))
    const base=pick(word)
    let alt
    function local(d){
      let z=0
      for(const y of alphabet){
        if(i===0&&y===1)z+=score(d,d)
        else z+=score(prev[y],d)+score(d,next[y])
      }
      return z
    }
    const cost=local(base)
    assert(Number.isFinite(cost))
    for(let v=0;v<16;v++){
      if(v===base)continue
      const c=local(v)
      assert(c>=cost)
      if(c===cost){assert(alt===undefined);alt=v}
    }
    if(alt!==undefined)options.set(bits,[base,alt])
  }
  // For a unique minimum on a boundary all hidden neighbors need not
  // agree. Inserting the minimum on the opposite side guarantees a
  // surviving move. Each displaced choice adds b+1 opposite moves.
  const sources=new Set(),targets=new Set()
  const shared=new Map()
  let backwards=0, extra=0
  for(const [left,[a,A]] of options){
    for(const sym of ['0','1']){
      const right=left.slice(1)+sym
      if(!options.has(right)||left===right)continue
      const [d,D]=options.get(right)
      const delta=score(A,D)+score(a,d)-score(A,d)-score(a,D)
      if(delta===Infinity)backwards++
      else {assert.equal(delta,1);extra++}
      sources.add(left);targets.add(right)
      const middle=left.slice(1)
      shared.set(middle,(shared.get(middle)||0)+1)
    }
  }
  assert.deepEqual([options.size,sources.size,targets.size,backwards,extra],[6227,97,97,192,1])
  for(const s of sources){
    assert(!targets.has(s))
    assert(targets.has(s.slice(1)+s[0]))
  }
  let isolated=0, pairs=0, blocks=0
  for(const [s,k] of shared){
    const copies=b**(s.split('1').length-1)
    if(k===4)blocks+=copies
    else {assert.equal(k,1);pairs+=copies}
  }
  for(const s of options.keys())if(!sources.has(s)&&!targets.has(s)){
    isolated+=b**(s.split('1').length-1)
  }
  assert.deepEqual([isolated,pairs,blocks],[[6033,1,48],[3755249,128,30528],[343121149,2187,2290032]][b-1])
  // Choose source instead of target in each conflicting pair.
  for(const s of options.keys())if(!targets.has(s)){
    const r=s.split('1').length-1
    allowed+=b**r
    let k=1
    for(let j=1;j<b;j++)k=k*(r+j)/j
    classes+=k
  }
  assert.equal(allowed,isolated+pairs+blocks*(b+1))
  return [allowed,classes]
}
const totals=[1,1]
for(const b of [1,2,3]){
  const val=test(b)
  val.forEach((x,i)=>totals[i]+=x)
}
assert.deepEqual(totals,[356136556,348695])
console.log('String audit of simultaneous changes',...totals)
