// Exact single-letter substitution census on the two published reference files.
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const here = new URL('.',import.meta.url)
const get = path => readFileSync(new URL(path,here))
const ref = '../reference-evaluation/'
const sha = x => createHash('sha256').update(x).digest('hex')
const expected = {
  ce11:'12c8c138977ccc09348fafde1b65582fe1d0267441cd6c369113767d923589ba',
  dm6:'0ba1db1822d5f5224420434a2da7c8794b5747cdb3b7c4900fd1211197a03caa'
}
const N=65536, size=4*N, all=N-1
const schemes=[]
for (const w of [8,16]) {
  const seed = get(w===8?'../seed-8-9.bin':'../binary-optimum/offsets.bin')
  for (const kind of (w===8 ? ['seed','offset','fragment'] : ['seed','offset'])) {
    const q = kind==='seed' ? Buffer.concat([seed,seed,seed]) : get(w+'-'+kind+'.bin')
    const t=Buffer.concat([q.subarray(2*N),q.subarray(N,2*N),q.subarray(0,N),seed])
    assert.equal(t.length,size)
    schemes.push({w,kind,t})
  }
}
const index = (c,x) => c*N+x
function scan(z, reverse) {
  const seen=new Uint32Array(size), up=new Uint32Array(16*size)
  const last=new Int32Array(schemes.length), runs=new Int32Array(schemes.length)
  let len=0,windows=0,segments=0
  const m=[0,0,0,0]
  for (let i=0;i<z.length;i++) {
    let c=z[reverse?z.length-1-i:i]
    if(c>3){len=0;continue}
    if(reverse)c^=3
    for(let j=0;j<4;j++)m[j]=(2*m[j]+Number(c===j))&all
    if(++len<16)continue
    windows++
    const a=m[0]?0:m[1]?1:m[2]?2:3
    const low=m[a], key=index(a,all^low)
    seen[key]++
    if (len===16)segments++
    for(let j=0;j<schemes.length;j++) {
      let off=schemes[j].t[key]
      if(len===16||last[j]!==off+1)runs[j]++
      if(len>16&&last[j]>off+1)throw Error('negative step')
      last[j]=off
    }
    // Only replacing a sole minimum by a larger letter needs information
    // about more than the 16-bit mask. Count the resulting concrete cases.
    if ((low&(low-1))===0) {
      const pos=Math.clz32(low)-16
      for(let replacement=a+1;replacement<4;replacement++) {
        let b=a+1
        while (b<replacement && !m[b]) b++
        const bits=m[b]|(replacement===b?low:0)
        up[pos*size+index(b,all^bits)]++
      }
    }
  }
  return {seen,up,windows,segments,runs}
}
function count({seen,up,windows,segments,runs},j) {
  const {w,kind,t}=schemes[j]
  let offset=0,fragment=0,checks=0
  function cost(n,p,q,pos) {
    checks+=n
    if(p!==q)offset+=n
    if(p!==q||(p<=pos&&pos<p+17-w))fragment+=n
  }
  for(let key=0;key<size;key++) {
    let n=seen[key]
    if(!n)continue
    let a=key>>>16,x=key&all,p=t[key]
    for(let pos=0;pos<16;pos++) {
      const bit=32768>>>pos
      if(a)cost(n*a,p,pos%w,pos)
      if(x&bit){
        cost(n,p,t[key^bit],pos)
        if(a<2)cost(n*(2-a),p,p,pos)
      }else if(x+bit!==all&&a<3)cost(n*(3-a),p,t[key^bit],pos)
    }
  }
  for(let at=0;at<up.length;at++){
    if(!up[at])continue
    const pos=at>>>18
    cost(up[at],pos%w,t[at%size],pos)
  }
  assert.equal(checks,48*windows)
  return {w,kind,windows,segments,positions:runs[j],checks,offset,fragment}
}
function slow(z,reverse) {
  // Cross-check a deterministic subset using explicit mutated windows.
  const short=Buffer.alloc(17*Math.floor(z.length/8192),5)
  let n=0
  for(let i=0;i+8192<=z.length;i+=8192){
    const u=z.subarray(i+317,i+333)
    if(u.every(x=>x<4)){u.copy(short,n);n+=17}
  }
  const sample=short.subarray(0,n), counts=scan(sample,reverse)
  for(let j=0;j<schemes.length;j++){
    const {w,t}=schemes[j]
    const expected=count(counts,j)
    let offset=0,fragment=0
    function pick(u){
      let a=Math.min(...u),x=0
      for(const c of u)x=2*x+Number(c!==a)
      return t[index(a,x)]
    }
    for(let k=0;k<n;k+=17){
      const u=Array.from(sample.subarray(k,k+16))
      if(reverse){u.reverse();for(let i=0;i<16;i++)u[i]^=3}
      const p=pick(u), word=u.slice(p,p+17-w).join('')
      for(let i=0;i<16;i++){
        const old=u[i]
        for(let x=0;x<4;x++)if(x!==old){
          u[i]=x
          const q=pick(u)
          if(p!==q)offset++
          if(p!==q||word!==u.slice(q,q+17-w).join(''))fragment++
        }
        u[i]=old
      }
    }
    assert.equal(offset,expected.offset)
    assert.equal(fragment,expected.fragment)
  }
  console.log("Direct substitution checks per rule",n/17*48)
}
const results=[]
for (let [name,hash] of Object.entries(expected)){
  const z=get(ref+name+'.codes')
  assert.equal(sha(z),hash)
  for(const reverse of [false,true]){
    slow(z,reverse)
    const data=scan(z,reverse)
    for(let j=0;j<schemes.length;j++){
      const row={name,orientation:reverse?'reverse':'reference',...count(data,j)}
      console.log(JSON.stringify(row))
      results.push(row)
    }
  }
}
writeFileSync(new URL('observed.json',here),JSON.stringify(results,null,2)+'\n')
