// Second proof reader using Node.js with built-in modules only.
// Regenerate the base clauses independently with strings and array indices.
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import assert from 'node:assert/strict'
const label=process.argv[2]
const capsByName={
    "first": [2,0],
    "second": [2,1],
    "third": [2,2],
    "rise": [3,0],
    "four": [4,5,2],
    "six": [3,8,5],
    "eleven": [2,0,7,1,1,1,1,0,2],
    "ridge": [3,0,1,0,0],
    "alone": [3,0,0,1,0,2,0],
    "short": [3,0,1,1,0,1,0,0,0],
    "raise2": [2,0,2,1,1,0,0,0],
    "raise3": [2,0,0,2,1,0,0,0],
    "raise5": [2,0,1,1,0,1,0,0],
    "raise4": [2,0,1,0,2,0,0,0]
}
const groupSizes={
    "first": [2288,1920],
    "second": [2288,2340],
    "third": [2288,2640],
    "rise": [2288,2640],
    "four": [2288,2860,1456],
    "six": [2288,2860,1456],
    "eleven": [66,2222,55,165,300,420,490,1430,1456],
    "ridge": [66,2222,720,1920,924],
    "alone": [66,2222,165,720,1920,572,352],
    "short": [66,2222,165,300,2340,572,532,85,1],
    "raise2": [66,2222,300,420,490,490,940,924],
    "raise3": [66,2222,300,420,490,490,940,924],
    "raise5": [66,2222,300,420,490,490,940,924],
    "raise4": [66,2222,300,420,490,490,940,924]
}
assert(Object.hasOwn(capsByName,label))
const caps=capsByName[label]
const n=17,w=n-1,N=2**w,base=N*(w-1)
const buckets=Array.from({length:9},()=>[])
function rot(s,i){return s.slice(i)+s.slice(0,i)}
// Each nonconstant word has 17 orientations. Group by the number of 01 edges.
const rings=[]
for(let x=1;x<2*N-1;x++){
  const s=x.toString(2).padStart(17,'0')
  let least=true
  for(let h=1;h<17;h++)if(rot(s,h)<s){least=false;break}
  if(!least)continue
  const j=[...s].filter((c,i)=>c==='0'&&s[(i+1)%17]==='1').length
  buckets[j].push(s)
  rings.push([s,j])
}
assert.deepEqual(buckets.map(a=>a.length),[0,16,280,1456,2860,2288,728,80,2])
function groupIndex(s,j){
  const ell=s.split('').reduce((a,c,i)=>a+Number(c==='1' && s[(i+1)%n]==='1'),0)
  if(j>5)return -1
  // Identify the group from the conditions of each exclusion.
  if(['four','six'].includes(label))return j>=3 ? 5-j : 99
  if(['first','second','third','rise'].includes(label)){
    if(j===5)return 0
    const least={first:4,second:3,third:2,rise:2}
    return j===4 && ell>=least[label] ? 1 : 99
  }
  if(j===5)return ell===0 ? 0 : 1
  if(label==='eleven'){
    if(j===4)return 2+Math.min(5,ell)
    if(j===3)return 8
  }
  if(label.startsWith('raise')){
    if(j===4 && ell>=2)return Math.min(ell,6)
    if(j===3 && ell>=5)return 7
  }
  if(label==='ridge'){
    if(j===4 && ell>=2)return ell<=3 ? 2 : 3
    if(j===3 && ell>=5)return 4
  }
  if(label==='alone'){
    if(j===4 && ell>=1)return ell===1 ? 2 : ell<=3 ? 3 : 4
    if(j===3 && ell>=5)return ell<=7 ? 5 : 6
  }
  if(label==='short'){
    if(j===4 && ell>0)return Math.min(4,ell+1)
    if(j===3 && ell>=4)return ell<=6 ? 5 : 6
    if(j===2 && ell>=9)return 7
    if(j===1 && ell===15)return 8
  }
  return 99
}
const byClass=caps.map(()=>[])
for(const [s,j] of rings){
  const k=groupIndex(s,j)
  if(k>=0 && k<caps.length)byClass[k].push(s)
}
assert.deepEqual(byClass.map(v=>v.length),groupSizes[label])
const last=base+2*N-2
const M=caps.reduce((m,c,i)=>m+(c===0 ? 0 : byClass[i].reduce((b,s)=>b+c+c*c+16*(c+2),0)),last)
const read=name=>gunzipSync(readFileSync(new URL(label+'-'+name+'.gz',import.meta.url)))
const mask=read('used'), proof=read('proof').toString('utf8').trim().split(/\r?\n/)
const total=mask.length
assert(total>0 && proof.at(-1)==='0')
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
const guards=new Map()
let pos=last
for(const [level,cap] of caps.entries()){
   if(!cap)continue
   const group=byClass[level],size=group.length
   const initial=pos
   for(const s of group)guards.set(s,++pos)
   pos+=(cap-1)*size
   // Count all extra visits across this group, threshold by threshold.
   let started=false
   for(let f=initial+1;f<=initial+cap*size;f++){
      add([-f,pos+1])
      if(started)for(let i=1;i<=cap;i++){
         const prev=pos-cap+i
         add([-prev,pos+i])
         add([-prev,-f,...(i<cap?[pos+i+1]:[])])
      }
      pos+=cap
      started=true
   }
   for(const s of group){
      let old
      for(let h=0;h<n;h++){
        const x=base+parseInt(rot(s,h),2)
        let dest
        if(h===n-1){
          dest=[0,0,...Array.from({length:cap},(_,i)=>guards.get(s)+i*size)]
        }else{
          dest=Array.from({length:cap+2},()=>++pos)
          add([-x,dest[0]])
        }
        if(old)for(const [i,y] of old.entries()){
          if(dest[i])add([-y,dest[i]])
          if(i===dest.length-1)add([-y,-x])
          else if(dest[i+1])add([-y,-x,dest[i+1]])
        }
        old=dest
      }
   }
}
assert.equal(pos,M)
// Nested offset thresholds.
for(let u=0;u<N;u++)for(let j=2;j<w;j++)add([-15*u-j,15*u+j-1])
let necklaces=0,edges=0
for(const [s,j] of rings){
  necklaces++
  const chosen=[],win=[]
  for(let h=0;h<n;h++){
     const oriented=rot(s,h)
     chosen.push(base+parseInt(oriented,2))
     win.push(15*parseInt(oriented.slice(1),2))
  }
  const guard=guards.has(s)?[guards.get(s)]:[]
  for(let h=0;h<n;h++){
     edges++
     const u=win[h],v=win[(h+1)%n]
     for(let i=2;i<w;i++)add([-u-i,v+i-1])
     if(groupIndex(s,j)>=caps.length)continue
     for(let p=0;p<n;p++){
       if(p===h)continue
       const i=(p-h-1+n)%n
       // Exact offset forces a position flag.
       const tests=[]
       if(i>0)tests.push(u+i)
       if(i<w-1)tests.push(-u-i-1)
       add([chosen[p],...tests.map(t=>-t)])
       // In a two-move circle, hiding a visited position forces the other one.
       for(const test of tests)add([-chosen[h],-chosen[p],test,...guard])
     }
  }
}
assert.equal(edges,2*N-2)
assert.equal(necklaces,7710)
assert.equal(rows,total)
building=false
const original=rows
console.log(label,'variables',M,'clauses',original,'used',mask.reduce((a,x)=>a+x,0),'proof lines',proof.length)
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
