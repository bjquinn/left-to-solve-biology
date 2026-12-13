// Exact grouped counts. The letters in a group need not be consecutive.
import assert from "node:assert/strict"
import {readFileSync,writeFileSync} from "node:fs"
const read = f => readFileSync(new URL(f,import.meta.url))
const seed=read('../binary-optimum/offsets.bin'), opt=read('../stability/16-offset.bin')
const N=65536, alpha="ACGT", override="GCCTCCCCCCCCTCCC"
const kinds=['seed','stable','alternate']
const groupings=[['AC','GT'],['AG','CT'],['AT','CG'],['A','CGT'],['C','GT']]
const ones=new Uint8Array(N*2)
for(let i=1;i<2*N;i++)ones[i]=ones[i>>1]+(i&1)
function table(kind,c) {
  if(kind==='seed')return seed
  const start=Math.max(0,2-alpha.indexOf(c))*N
  return opt.subarray(start,start+N)
}
function offset(kind,s) {
  if(kind==='alternate'&&s===override)return 13
  const m=Array.from(s).sort()[0]
  let x=0
  for(const c of s)x=2*x+Number(c!==m)
  return table(kind,m)[x]
}
// Exact charges of the unsorted rules restricted to the specified subalphabet.
// When a minimum disappears both transitions incident to its missing
// window are charged regardless of the contents of the replacement window.
function charges(kind,abc) {
  let total=0
  for(const c of abc) {
    const t=table(kind,c), b=Array.from(abc).filter(z=>z>c).length
    assert.equal(t[32767],0)
    assert.equal(t[65534],15)
    for(let x=0;x<2*N-1;x++){
      const diff=1+t[x%N]-t[x>>1]
      assert.ok(diff>=0)
      if(diff)total+=b**ones[x]
    }
  }
  if(kind==='alternate'&&Array.from(override).every(c=>abc.includes(c))) {
    assert.equal(offset('stable',override),1)
    for(const c of abc){
      for(const [u,v] of [[c+override.slice(0,-1),override],[override,override.slice(1)+c]]){
        const delta=f=>1+offset(f,v)-offset(f,u)
        assert.ok(delta(kind)>=0)
        total+=Number(delta(kind)>0)-Number(delta('stable')>0)
      }
    }
  }
  return total
}
function histogram(kind,g) {
  // Start with the minimum mask as input. Convert its 16 indices
  // one by one to group indices, counting compatible concrete letters.
  const H=new Int32Array(16*N)
  for(const m of g.join('')){
    const t=table(kind,m), tmp=new Int32Array(16*N)
    for(let z=0;z<N-1;z++)tmp[16*z+t[z]]=1
    const [a,b]=g.map(h=>Number(h.includes(m)))
    const [c,d]=g.map(h=>Array.from(h).filter(v=>v>m).length)
    for(let jump=16;jump<16*N;jump*=2){
      for(let block=0;block<16*N;block+=2*jump)for(let j=block;j<block+jump;j++){
        const x=tmp[j],y=tmp[j+jump]
        tmp[j]=a*x+c*y
        tmp[j+jump]=b*x+d*y
      }
    }
    for(let i=0;i<16*N;i++)H[i]+=tmp[i]
  }
  if(kind==='alternate'){
    let x=0
    for(const c of override)x=2*x+Number(g[1].includes(c))
    assert.ok(Array.from(override).every(c=>g.join('').includes(c)))
    H[16*x+1]--
    H[16*x+13]++
  }
  for(let x=0;x<N;x++){
    let sum=0
    for(let j=0;j<16;j++){
      assert.ok(H[16*x+j]>=0)
      sum+=H[16*x+j]
    }
    assert.equal(sum,g[0].length**(16-ones[x])*g[1].length**ones[x])
  }
  return H
}
function compare(kind,g){
  const [a,b]=g.map(s=>s.length)
  const h=histogram(kind,g)
  const count=(a+b)**17-a**17-b**17
  const base=2*count/17
  const actual=charges(kind,g.join(''))-charges(kind,g[0])-charges(kind,g[1])
  let sorted=count,seen=0
  for(let x=1;x<2*N-1;x++){
    const w=a**(17-ones[x])*b**ones[x]
    const u=16*(x>>1),v=16*(x%N)
    const left=x&1?b:a,right=x>=N?b:a
    let cumLeft=left*h[u],cumRight=0
    for(let j=1;j<16;j++){
      cumRight+=right*h[v+j-1]
      const overlap=Math.max(0,cumRight-cumLeft)
      cumLeft+=left*h[u+j]
      assert.ok(cumLeft>=cumRight)
      sorted-=overlap
    }
    assert.equal(cumLeft,w)
    assert.equal(cumRight+right*h[v+15],w)
    seen+=w
  }
  assert.equal(seen,count)
  const mixedExtra=actual-base, projectionExtra=sorted-base, paired=sorted-actual
  assert.ok(paired>=0)
  assert.ok(projectionExtra>=Math.min(a,b)**11*Math.max(a,b)**6)
  if(a===b)assert.ok(projectionExtra%2===0 && paired>=130280)
  else assert.equal(paired,0)
  return {kind,split:g.join('|'),contexts:count,mixedExtra,projectionExtra,paired}
}
const rows=[]
for(const kind of kinds){
  assert.equal(charges(kind,alpha),2021161878)
  for(const g of groupings){
    const row=compare(kind,g)
    rows.push(row)
    console.log(JSON.stringify(row))
  }
}
if(process.argv.includes('--write'))writeFileSync(new URL('counts.json',import.meta.url),JSON.stringify(rows,null,2)+'\n')
else assert.deepEqual(rows,JSON.parse(read('counts.json')))
