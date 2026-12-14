// Test the rotation condition for a deterministic offset callback.
// The theorem also requires forwardness, which this routine does not test.
// Word encoding uses A=0,C=1,G=2,T=3 in two bits, first letter highest.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {pathToFileURL} from 'node:url'

const letters='ACGT'
const supports=['ACG','ACT','AGT','CGT','ACGT']
const cuts={8:[0,1,3,4,6],9:[0,1,4,6],10:[0,1,4],11:[0,1,6]}
const shift=(w,i)=>w.slice(i)+w.slice(0,i)
const groups=new Map()

// Enumerate all linear words, including periodic ones. Visit a class
// once via its least rotation. Each output row is one equality group.
function requirements(b,k){
  const key=100*b+k
  if(groups.has(key)) return groups.get(key)
  const rows=[]
  let oldSize=0,oldTests=0,newSize=0,newTests=0
  for(let n=0;n<b**k;n++){
    const w=n.toString(b).padStart(k,'0')
    if(new Set(w).size!==b) continue
    let least=true
    for(let i=1;i<k;i++) if(shift(w,i)<w){least=false;break}
    if(!least) continue
    const all=new Set(),starts=[]
    let runs=0
    for(let i=0;i<k;i++){
      const u=shift(w,i)
      all.add(u)
      if(k>6 && u.startsWith(u[0].repeat(k-5))){
        starts.push(i)
        if(u[0]!==u[k-1]) runs++
      }
    }
    if(k>6 && !runs) continue
    oldSize+=all.size
    oldTests+=all.size-1
    if(k===12) continue
    let tested=all
    if(k>=8 && runs===1){
      tested=new Set()
      for(const i of starts) for(const j of cuts[k]) tested.add(shift(w,(i+j)%k))
    }
    assert(tested.size>=2)
    rows.push(Array.from(tested))
    newSize+=tested.size
    newTests+=tested.size-1
  }
  const result={rows,counts:[oldSize,oldTests,newSize,newTests]}
  groups.set(key,result)
  return result
}

const masks=Array.from({length:17},()=>[])
for(let mask=0;mask<65536;mask++){
  const positions=[]
  for(let i=15;i>=0;i--) if(mask&(1<<i)) positions.push(i*2)
  masks[positions.length].push(positions)
}

function fill(pattern,positions,base){
  let word=base
  for(let i=0;i<positions.length;i++) word|=pattern[i]<<positions[i]
  return word>>>0
}

export function decode(word){
  let s=''
  for(let i=30;i>=0;i-=2) s+=letters[(word>>>i)&3]
  return s
}

function evaluate(rule,word){
  const x=rule(word)
  if(!Number.isInteger(x)||x<0||x>15) throw Error('Invalid offset for '+decode(word))
  return x
}

// Check one support with one proposed anchor. Return a failing pair
// rather than inferring that any improvement has been achieved.
export function testSupport(rule,support,anchor){
  assert(supports.includes(support) && anchor.length===1 && support.includes(anchor))
  const other=Array.from(support.replace(anchor,''),c=>letters.indexOf(c))
  const a=letters.indexOf(anchor)
  let windows=0,comparisons=0
  for(let k=3;k<=11;k++){
    const rows=requirements(other.length,k).rows.map(row=>
      row.map(w=>Array.from(w,d=>other[Number(d)])))
    for(const positions of masks[k]){
      let base=a*0x55555555
      for(const bit of positions) base &= ~(3<<bit)
      for(const row of rows){
        const first=fill(row[0],positions,base)
        const value=evaluate(rule,first)
        windows++
        for(let i=1;i<row.length;i++){
          const word=fill(row[i],positions,base)
          const next=evaluate(rule,word)
          windows++
          comparisons++
          if(value!==next) return {pass:false,support,anchor,windows,comparisons,
            pair:[[decode(first),value],[decode(word),next]]}
        }
      }
    }
  }
  return {pass:true,support,anchor,windows,comparisons}
}

// Try each anchor until the support passes. On failure return the first
// failing support and a concrete witness for every anchor on that set.
export function screen(rule){
  const chosen={}
  let windows=0,comparisons=0
  for(const support of supports){
    const failed=[]
    for(const a of support){
      const result=testSupport(rule,support,a)
      windows+=result.windows
      comparisons+=result.comparisons
      if(result.pass){chosen[support]=a;break}
      failed.push(result)
    }
    if(!chosen[support]) return {pass:false,support,failed,windows,comparisons}
  }
  return {pass:true,chosen,windows,comparisons}
}

function countTests(){
  const sums=[0,0,0,0]
  for(const b of [2,3]){
    for(let k=3;k<=12;k++){
      const {counts}=requirements(b,k)
      for(let i=0;i<4;i++) sums[i]+=counts[i]*masks[k].length*(b===2?4:1)
    }
  }
  assert.deepEqual(sums,[209069488,185066928,127159296,104099496])
  console.log('One anchor per support, earlier and new windows and comparisons',...sums)
}

function demo(){
  const table=readFileSync(new URL('../binary-optimum/offsets.bin',import.meta.url))
  assert.equal(table.length,65536)
  const min=new Uint8Array(65536)
  const bits=Array.from({length:4},()=>new Uint8Array(65536))
  for(let n=0;n<65536;n++){
    min[n]=3
    for(let j=0;j<8;j++){
      const x=(n>>>(2*j))&3
      min[n]=Math.min(min[n],x)
      for(let a=0;a<4;a++) if(x!==a) bits[a][n]|=1<<j
    }
  }
  function reference(x){
    const hi=x>>>16,lo=x&65535
    const a=Math.min(min[hi],min[lo])
    return table[(bits[a][hi]<<8)|bits[a][lo]]
  }
  const edit=0x005555aa
  assert.equal(decode(edit),'AAAACCCCCCCCGGGG')
  assert.equal(reference(edit),3)
  const ans=screen(x=>x===edit?0:reference(x))
  assert(ans.pass && ans.windows===127159296 && ans.comparisons===104099496)
  console.log('One edit passed',ans.windows,'windows,',ans.comparisons,'comparisons')
  // Deliberately break a required equality on a different rotation class.
  const changed='AAAAACAACCCGGGGA'
  const bad=Array.from(changed).reduce((n,ch)=>4*n+letters.indexOf(ch),0)
  assert.equal(reference(bad),6)
  const test=testSupport(x=>x===bad?15:reference(x),'ACG','A')
  assert(!test.pass && test.pair.some(([w])=>w===changed))
  console.log('Detected the deliberate violation',JSON.stringify(test.pair))
  // Both of the next two rules are forward because their offsets
  // are always 0 or 1. The first uses C as a different anchor.
  const alt=screen(x=>Number((x&3)===1))
  assert(alt.pass && alt.chosen.ACG==='C' && alt.chosen.ACGT==='C')
  console.log('Alternative anchors passed',JSON.stringify(alt.chosen))
  const none=screen(x=>Number((x&3)===((x>>>2)&3)))
  assert(!none.pass && none.support==='ACG' && none.failed.length===3)
  console.log('All anchors failed on ACG as expected')
  console.log('These tests concern rotation agreement only. Check forwardness separately.')
}

if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href){
  countTests()
  if(process.argv.includes('--demo')) demo()
}
