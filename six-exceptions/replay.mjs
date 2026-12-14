// Second proof reader using Node.js with built-in modules only.
// Regenerate the base clauses independently with strings and array indices.
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import assert from 'node:assert/strict'
const alternating=process.argv[2]==='--alternating'
assert(process.argv.length===(alternating ? 3 : 2))
const prefix=alternating?'alternating-':''
const n=17, w=n-1, N=2**w, base=N*(w-1)
const M=alternating?1114110:1118214, total=alternating?8780684:8787858
const read=name=>gunzipSync(readFileSync(new URL(prefix+name,import.meta.url)))
const mask=read('used.gz'), proof=read('proof.gz').toString('utf8').trim().split(/\r?\n/)
assert(mask.length===total && proof.at(-1)==='0')
// Watch two literals in every nonunit clause. Store the length immediately
// before the first literal, and identify the two watches by 2*start+slot.
const capacity=64_000_000
const data=new Int32Array(capacity), next=new Int32Array(capacity)
const head=new Int32Array(2*M+1),val=new Int8Array(M+1),trail=new Int32Array(M+1)
let top=1,end=0,visits=0,props=0,rows=0
let building=true
function add(row){
  if(building){
    assert(rows<mask.length && mask[rows]<=1)
    if(!mask[rows++])return
  }
  const l=row.length
  if(l<2||top+l+1>=capacity)throw Error('bad allocation')
  const k=top+1
  data[top]=l
  for(let j=0;j<l;j++)data[k+j]=row[j]
  top=k+l
  for(let s=0;s<2;++s){
    const v=M+data[k+s]
    next[k+s]=head[v]
    head[v]=2*k+s
  }
}
function assign(lit){
 const j=Math.abs(lit),s=lit>0?1:-1
 if(val[j]!==0)return val[j]===s
 val[j]=s
 trail[end++]=lit
 return true
}
// Returns false only on a direct conflict.
function propagate(from){
 while(from<end){
   const bad=-trail[from++]
   props++
   let link=head[M+bad],last=0
   loop:while(link){
     ++visits
     const k=link>>>1, slot=link&1, here=k+slot, other=data[k+1-slot]
     if(data[here]!==bad)throw Error('broken watch')
     if(val[Math.abs(other)]*other<=0){
       const stop=k+data[k-1]
       for(let j=k+2;j<stop;j++){
         const alt=data[j]
         if(val[Math.abs(alt)]*alt<0)continue
         data[here]=alt;data[j]=bad
         const after=next[here]
         if(last!==0)next[last]=after
         else head[M+bad]=after
         next[here]=head[M+alt]
         head[M+alt]=link
         link=after
         continue loop
       }
       if(!assign(other))return false
     }
     last=here
     link=next[here]
   }
 }
 return true
}
function contradict(row){
 const fixed=end
 let ok=true
 for(const x of row)if(!assign(-x)){ok=false;break}
 if(!ok)throw Error('bad assumption')
 ok=propagate(fixed)
 while(end>fixed)val[Math.abs(trail[--end])]=0
 return !ok
}
const witnesses = [18725,19093,21141]
// Recompute forwardness and cost directly from the 131,072 transitions.
// Use strings to check the effect of reflecting or interchanging the letters.
const locations=new Set()
const words=Array.from({length:N},(_,i)=>i.toString(2).padStart(w,'0'))
function checkTable(table){
  let cost=0
  const count=new Map()
  for(let x=0;x<2*N;x++){
    const first=table[x>>1],second=table[x%N]
    assert(first<=15 && first<=second+1)
    if(first>second)continue
    cost++
    if(x===0 || x===2*N-1)continue
    const word=x.toString(2).padStart(n,'0')
    let a=word
    for(let i=1;i<n;i++)if(rot(word,i)<a)a=rot(word,i)
    count.set(a,(count.get(a)||0)+1)
  }
  assert.equal(cost,15423)
  assert.equal(count.size,7710)
  const bad=[...count].filter(([a,c])=>c!==2)
  assert.equal(bad.length,1)
  assert.equal(bad[0][1],3)
  locations.add(parseInt(bad[0][0],2))
  return parseInt(bad[0][0],2)
}
for(const x of witnesses){
  const t=readFileSync(new URL(x+'.bin',import.meta.url))
  assert.equal(t.length,N)
  assert.equal(checkTable(t),x)
  for(const flip of [false,true])for(const reversed of [false,true]){
    const u=words.map(word=>{
      if(reversed)word=[...word].reverse().join('')
      const i=parseInt(word,2), v=t[flip ? N-1-i : i]
      return reversed?15-v:v
    })
    checkTable(u)
  }
}
assert.deepEqual([...locations].sort((a,b)=>a-b),[18725,19093,21141,44379,44395,46811])
console.log('Confirmed all six locations by direct enumeration')

const guards = new Map()
const last = base + 2*N - 2
// Compare with every rotation, both directions, and both choices of names.
function canonical(s){
  const rev = [...s].reverse().join('')
  for(const word of [s,rev]){
    const inverse = [...word].map(c=>c==='1'?'0':'1').join('')
    for(let h=0;h<n;h++) if(rot(word,h)<s || rot(inverse,h)<s)return false
  }
  return true
}
for(let x=1;x<2*N-1;x++){
  if(!alternating && !witnesses.includes(x) && canonical(x.toString(2).padStart(n,'0')))
    guards.set(x,last+1+guards.size)
}
assert.equal(guards.size,alternating?0:2052)
assert.equal(last+2*guards.size,M)
let previous=0
for(const g of guards.values()){
  const t=g+guards.size
  add([-g,t])
  if(previous){
    add([-previous,t])
    add([-g,-previous])
  }
  previous=t
}
// Threshold f(U)>=j for j=1,...,15. True at 0, false at 16.
function threshold(u,j){return u*(w-1)+j}
for(let u=0;u<N;++u)for(let j=1;j<w-1;++j)add([-threshold(u,j+1),threshold(u,j)])
// Use actual strings and absolute letter positions. Variable base+v
// means the first letter of the rotation encoded by v is ever selected.
function rot(s,i){return s.slice(i)+s.slice(0,i)}
const seen=new Uint8Array(2*N)
let necklaces=0,edges=0
const free=[]
for(let x=1;x<2*N-1;x++){
 if(seen[x])continue
 const s=x.toString(2).padStart(n,'0')
 const abs=[],win=[]
 for(let h=0;h<n;h++){
    const r=rot(s,h), y=parseInt(r,2)
    assert(y>=1&&y<2*N-1&&!seen[y])
    seen[y]=1
    abs.push(base+y)
    win.push(parseInt(r.slice(1),2))
 }
 necklaces++
 const skip=alternating && [...s].filter((v,i)=>v===s[(i+1)%n]).length===1
 if(skip)free.push(x)
 for(let h=0;h<n;h++){
    const u=win[h],v=win[(h+1)%n]
    // Absence of a backward step.
    for(let i=2;i<w;i++)add([-threshold(u,i),threshold(v,i-1)])
    const guard=guards.has(x)?[guards.get(x)]:[]
    for(let p=0;p<n;p++){
       if(h===p)continue
       const i=(p-h-1+n)%n
       const a=threshold(u,i),b=threshold(u,i+1)
       // Exact choice i in the window implies selection of position p.
       const row=[abs[p]]
       if(i>0)row.push(-a)
       if(i<w-1)row.push(b)
       add(row)
       // If h and p are both selected, a hole at h forces selection of p.
       if(skip)continue
       if(i>0)add([-abs[h],-abs[p],a,...guard])
       if(i<w-1)add([-abs[h],-abs[p],-b,...guard])
    }
    edges++
 }
}
assert.equal(edges,2*N-2)
assert.equal(necklaces,7710)
assert.equal(rows,total)
assert.deepEqual(free,alternating?[21845,43691]:[])
building=false
const original=rows
console.log({necklaces,edges,variables:M,original,steps:proof.length})
let done=false
for(const [i,line] of proof.entries()){
 const row=line.trim().split(/\s+/).map(Number)
 assert(row.pop()===0 && row.every(x=>Number.isInteger(x)&&x!==0&&Math.abs(x)<=M))
 assert(new Set(row.map(Math.abs)).size===row.length)
 if(row.some(x=>val[Math.abs(x)]*x>0))continue
 if(!contradict(row))throw Error('unsupported '+i)
 const left=row.filter(x=>val[Math.abs(x)]===0)
 if(left.length===0){done=true;break}
 if(left.length===1){
    const start=end
    if(!assign(left[0]))throw Error('root')
    if(!propagate(start)){
       done=true;break
    }
 }else add(left)
}
assert(done)
console.log('Contradiction verified with string-based clause generation')
