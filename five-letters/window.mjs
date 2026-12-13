// Two window lower bounds. Uses Node built-ins only. No solver needed.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'

const extra=process.argv[2]==='230'
assert(process.argv.length===2 || (process.argv.length===3 && extra))
const W=extra ? 28 : 32
let M=1024+256*(W-1)
const all=n=>Array.from({length:n},(_,i)=>i)
const edges=all(1024), vertices=all(256)
const reverse=s=>[...s].reverse().map(x=>3-Number(x)).join('')
const rc=(i,k)=>parseInt(reverse(i.toString(4).padStart(k,'0')),4)
const fixed=new Set(vertices.filter(i=>rc(i,4)===i))
const flag=x=>1+Math.min(x,rc(x,5))
const level=(u,j)=>1024+u*(W-1)+j
const clauses=[]
function add(lits){
  const row=[...new Set(lits)]
  assert(row.length>0 && row.every(x=>Number.isInteger(x) && x!==0 && Math.abs(x)<=M))
  if(row.some(x=>row.includes(-x))) return
  clauses.push(row)
}

function pack(seeds){
  const cycles=new Set()
  for(const a of all(4)) for(const b of all(4)){
    const p=[a,b,3-b,3-a]
    if(new Set(p).size!==4) continue
    for(const seed of seeds){
      const text=[...seed].map(x=>p[x]).join('')
      for(const s of [text,reverse(text)]){
        const reps=all(s.length).map(i=>s.slice(i)+s.slice(0,i))
        cycles.add(reps.sort()[0])
      }
    }
  }
  assert.equal(cycles.size,164)
  const spare=new Set(edges)
  const paths=[]
  const tests=[]
  for(const s of cycles){
    const c=all(s.length).map(j=>parseInt(s.repeat(5).slice(j,j+5),4))
    for(const e of c){
      assert(spare.delete(e))
      assert(!fixed.has(e>>2) && !fixed.has(e%256))
    }
    tests.push(c)
  }
  assert.equal(spare.size,184)
  for(const i of vertices){
    const degree=all(4).filter(x=>spare.has(4*i+x)).length
    assert.equal(degree,all(4).filter(x=>spare.has(i+256*x)).length)
    if(fixed.has(i)) assert.equal(degree,4)
  }
  // Every such path can occur in an edge partition by pairing the
  // remaining incoming and outgoing edges at each nonfixed state.
  function extend(u,trail){
    if(trail.length && fixed.has(u)){paths.push(trail);return}
    for(let e=4*u;e<4*u+4;++e)if(spare.has(e)){
      assert(!trail.includes(e))
      extend(e%256,trail.concat(e))
    }
  }
  for(const i of fixed) extend(i,[])
  assert.equal(paths.length,88)
  assert.equal(new Set(paths.flat()).size,184)
  if(extra){
    for(const path of paths)add(path.map(flag))
    // Choose paths using a pairing that respects reverse complementation.
    const next=new Map()
    for(const v of vertices)if(v<rc(v,4)){
      const A=edges.filter(x=>spare.has(x) && x%256===v)
      const B=edges.filter(x=>spare.has(x) && (x>>2)===v)
      assert.equal(A.length,B.length)
      for(let j=0;j<A.length;++j){
        next.set(A[j],B[j])
        next.set(rc(B[j],5),rc(A[j],5))
      }
    }
    const partition=tests.slice()
    for(const e of spare)if(fixed.has(e>>2)){
      const t=[e]
      while(!fixed.has(t.at(-1)%256)){
        const x=next.get(t.at(-1))
        assert(spare.has(x) && !t.includes(x) && (x>>2)===t.at(-1)%256)
        t.push(x)
      }
      partition.push(t)
    }
    assert.equal(partition.length,228)
    assert.equal(new Set(partition.flat()).size,1024)
    assert.equal(partition.flat().length,1024)
    const sets=[...new Set(partition.map(t=>t.map(flag).sort((a,b)=>a-b).join(',')))]
      .map(s=>s.split(',').map(Number)).sort((a,b)=>a[0]-b[0])
    assert.equal(sets.length,114)
    assert.equal(sets.flat().length,512)
    assert.equal(new Set(sets.flat()).size,512)
    const doubles=[]
    for(const set of sets){
      add(set)
      if(set.length<2)continue
      const d=++M
      doubles.push(d)
      for(let i=0;i<set.length;++i)for(let j=0;j<i;++j){
        add([-set[i],-set[j],d])
        for(let k=0;k<j;++k)add([-set[i],-set[j],-set[k]])
      }
    }
    // At most one part can have a second selected pair. Prefix indicators
    // record whether a double has occurred up through an index.
    let prev=0
    for(let i=0;i<doubles.length;++i){
      if(prev)add([-doubles[i],-prev])
      if(i+1===doubles.length)break
      const curr=++M
      if(prev)add([-prev,curr])
      add([-doubles[i],curr])
      prev=curr
    }
    return
  }
  for(const t of tests.concat(paths)){
    const C=[...new Set(t.map(flag))]
    add(C)
    for(let i=0;i<C.length;++i)for(let j=0;j<i;++j)add([-C[i],-C[j]])
  }
}
pack(["0","00003","00001","00011","00012","00013","00101","00102","00103","00112","00121","00131","01012","012213","001332","010233","012132"])
pack(["0","00001","00003","00011","00012","00013","00101","00102","00103","00112","00121","00131","01012","013302","011322","031023","003123"])
for(const u of vertices){
  for(let j=2;j<W;++j)add([-level(u,j),level(u,j-1)])
  if(fixed.has(u))add([-level(u,W/2)])
  for(let e=4*u;e<4*u+4;++e){
    const v=e%256, f=flag(e)
    add([f,level(v,1)])
    add([f,-level(u,W-1)])
    for(let j=1;j<W-1;++j)add([f,-level(u,j),level(v,j+1)])
  }
}
for(let x=1;x<1023;++x){
  let t=x, ring=[]
  for(let j=0;j<5;++j){ring.push(flag(t));t=t*4%1024+(t>>8)}
  if(x+1===Math.min(...ring))add(ring)
}
console.log('variables through',M,'clauses',clauses.length)

// A true literal has value 1, false has -1. Two watched literals per
// nonunit clause. Logical clauses are never removed, only reordered.
const watches=all(2*M+1).map(()=>[])
const val=new Int8Array(2*M+1)
const trail=[]
function assign(x){
  if(val[M+x]!==0) return val[M+x]>0
  val[M+x]=1;val[M-x]=-1
  trail.push(x)
  return true
}
function attach(row){
  assert(row.length>=2)
  watches[M+row[0]].push(row)
  watches[M+row[1]].push(row)
}
function contradiction(start){
  while(start<trail.length){
    const f=-trail[start++], bucket=watches[M+f]
    let i=0
    while(i<bucket.length){
      const row=bucket[i]
      if(row[0]===f){row[0]=row[1];row[1]=f}
      if(row[1]!==f)throw Error('broken watch')
      if(val[M+row[0]]>0){++i;continue}
      let j=2
      while(j<row.length && val[M+row[j]]<0)++j
      if(j<row.length){
        const alt=row[j];row[j]=f;row[1]=alt
        bucket[i]=bucket[bucket.length-1];bucket.pop()
        watches[M+alt].push(row)
      }else{
        if(!assign(row[0])) return true
        ++i
      }
    }
  }
  return false
}
function verify(lines){
  for(const row of clauses){
    if(row.length===1)assert(assign(row[0]))
    else attach(row)
  }
  assert(!contradiction(0))
  for(let i=0;i<lines.length;++i){
    const raw=lines[i].trim().split(/\s+/).map(Number)
    assert(raw.pop()===0)
    assert(raw.every(x=>Number.isInteger(x)&&x!==0&&Math.abs(x)<=M))
    if(raw.some(x=>val[M+x]>0))continue
    const row=[...new Set(raw.filter(x=>val[M+x]===0))]
    const end=trail.length
    // The clause follows if assuming the negation of every entry forces a conflict.
    const conflict=row.some(x=>!assign(-x)) || contradiction(end)
    if(!conflict)throw Error('unsupported deduction '+(i+1))
    while(trail.length>end){
      const x=trail.pop()
      val[M+x]=val[M-x]=0
    }
    if(row.length===0)return i+1
    if(row.length===1){
      assert(assign(row[0]))
      if(contradiction(end))return i+1
    }else if(!row.some(x=>row.includes(-x)))attach(row)
  }
  throw Error('incomplete proof')
}
const bytes=readFileSync(new URL('width'+W+'.rup.gz',import.meta.url))
const lines=gunzipSync(bytes).toString('ascii').trim().split(/\r?\n/)
console.log('contradiction at step',verify(lines))
console.log(extra ? 230 : 228,'marks cannot guarantee a hit at width',W)
