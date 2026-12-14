// Second proof reader using Node.js with built-in modules only.
// Regenerate the base clauses independently with strings and array indices.
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import assert from 'node:assert/strict'
const label=process.argv[2]
const cases={
  a:[[0,1,6],[4,10,25],[0,15,90]],
  b:[[1,3,6],[0,4,24],[15,30,90]],
  c:[[1,3,6],[0,25,30],[0,30,90]]
}
assert(Object.hasOwn(cases,label))
const extended=label==='b'
const counts={a:9475642,b:9607662,c:9488382}
const n=17, w=n-1, N=2**w, base=N*(w-1), M=extended?1495654:1442734
const read=name=>gunzipSync(readFileSync(new URL(label+"-"+name,import.meta.url)))
const mask=read('used.gz'), proof=read('proof.gz').toString('utf8').trim().split(/\r?\n/)
assert(mask.length===counts[label] && proof.at(-1)==='0')
// Watch two literals in every nonunit clause. Store the length immediately
// before the first literal, and identify the two watches by 2*start+slot.
const capacity=42_000_000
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
const guards = new Map()
const bits = x => x.toString(2).replaceAll('0','').length
const last = base + 2*N - 2
for (let x=1;x<2*N-1;x++) {
   if (![3,4,5,6].includes(bits(x))) continue
   let y=x
   for(let j=0;j<17;j++){
       y=(2*y)%(2*N)+(y>>16)
       if(y<x)break
   }
   if(y===x)guards.set(x,last+guards.size+1)
}
assert.equal(guards.size,1272)
const four=new Map(), flags=new Map(), more=new Map(), items=[]
let high=last+guards.size
for(const [x,v] of guards) if(bits(x)>=4) more.set(x,++high)
for(const [x,v] of guards){
  const w=bits(x)
  const cost = w===3?[1]:cases[label][w-4]
  items.push([v,cost[0]])
  if(more.has(x)){
    const p=more.get(x);add([-p,v]);items.push([p,cost[1]-cost[0]])
  }
  if(w===4||w===5) {
    const p=++high
    flags.set(x,p)
    add([-p,more.get(x)||v])
    items.push([p,cost[2]-cost[1]])
    if(extended){
      const q=p+504
      four.set(x,q)
      add([-q,p])
      items.push([q,cost[2]])
    }
  }
}
if(extended)high+=504
const cap=89
let prev=null
for(const [literal,cost] of items){
  const curr=Array.from({length:cap},()=>++high)
  for(let j=0;j<cost;j++)add([-literal,curr[j]])
  if(prev)for(let j=0;j<cap;j++) {
     add([-prev[j],curr[j]])
     let row=[-prev[j],-literal]
     if(j+cost<cap)row.push(curr[j+cost])
     add(row)
  }
  prev=curr
}
for(const [x,g] of guards){
  if(bits(x)<4)continue
  let selected=Array.from({length:17},()=>++high)
  let prevA,prevB
  for(let j=0;j<15;j++) {
    const a=++high,b=++high
    add([-selected[j],a])
    add([-a,-selected[j+1],b])
    if(more.has(x))add([-b,-g,more.get(x)])
    if(four.has(x)){
      const d=b+29-j
      add([-b,-selected[j+2],flags.get(x)])
      add([-b,-selected[j+2],d])
      if(j)add([1-d,d])
      if(j<14)add([-d,-selected[j+3]])
    }else add([-b,-selected[j+2]])
    if(j!==0){
       add([-prevA,a])
       add([-prevB,b])
    }
    prevA=a;prevB=b
  }
  if(more.has(x)){
    add([-selected[15],-selected[16],-g,more.get(x)])
    add([-prevA,-selected[16],-g,more.get(x)])
  }
  if(four.has(x))high+=15
  const bits17=x.toString(2).padStart(17,'0').repeat(2)
  for(let h=0;h<17;h++) if(bits17[h]==='0'){
    const u=parseInt(bits17.slice(h+1,h+17),2)
    for(let j=0;j<16;j++) {
      let row=[selected[(h+j+1)%17]]
      if(j>0)row.push(-15*u-j)
      if(j<15)row.push(15*u+j+1)
      if(flags.has(x))row.push(four.get(x)||flags.get(x))
      add(row)
    }
  }
}
assert.equal(high,M)
// Threshold f(U)>=j for j=1,...,15. True at 0, false at 16.
function threshold(u,j){return u*(w-1)+j}
for(let u=0;u<N;++u)for(let j=1;j<w-1;++j)add([-threshold(u,j+1),threshold(u,j)])
// Use actual strings and absolute letter positions. Variable base+v
// means the first letter of the rotation encoded by v is ever selected.
function rot(s,i){return s.slice(i)+s.slice(0,i)}
const seen=new Uint8Array(2*N)
let necklaces=0,edges=0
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
 for(let h=0;h<n;h++){
    if(bits(x)<3||bits(x)>12){edges++;continue}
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
       if(i>0)add([-abs[h],-abs[p],a,...guard])
       if(i<w-1)add([-abs[h],-abs[p],-b,...guard])
    }
    edges++
 }
}
assert.equal(edges,2*N-2)
assert.equal(necklaces,7710)
assert.equal(rows,counts[label])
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
