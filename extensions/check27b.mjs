import {choose27,weight} from './rule27b.mjs'
import assert from 'node:assert/strict'
function check(s,excess=0) {
  const z=s+s, p=z.indexOf(s,1)
  let a=choose27(z.slice(0,26)),cost=0
  for(let j=1;j<=p;j++){
    const b=choose27(z.slice(j,j+26))
    if (!(b>=0 && b<13 && Number.isInteger(b) && a<=1+b)) throw Error(s+' '+j+' '+a+' '+b)
    cost+=Number(a<=b)
    a=b
  }
  if (cost!==Math.ceil(p/13)+excess) throw Error(s+' cost '+cost)
}

function* tails(t) {
  if (t===0) yield ''
  if (t>=1) for(let v of tails(t-1)) yield '0'+v
  if (t>=2) for(let v of tails(t-2)) yield '01'+v
}
function* rest(t,j=0,prefix='') {
  if (t>=2) yield* rest(t-2,j,prefix+'02')
  if (t>=3) yield* rest(t-3,j+1,prefix+'002')
  if (j) for(let v of tails(t))yield prefix+v
}
function* forms(){
  for(let m=2;m<=24;m++){
    for(let v of rest(27-m)) {
      for (const b of (m===2?'23':'123')) yield '0'+b+'1'.repeat(m-2)+v
    }
  }
}

let count=0
for (const s of forms()) {check(s); count++}
console.log({forms:count})
assert.equal(count,815993)
function* lists(t,q,skip) {
  if (t===0) yield []
  for(let j=q;j<=t;j++){
    if (q===3 && j%2===0 || j===skip)continue
    for(const d of lists(t-j,q,skip))yield [j,...d]
  }
}
let odd=0
for(const d of lists(27,3)){ check(d.map(x=>'02'.repeat(x>>1)+'0').join('')); odd++ }
console.log({odd})
function spacing(q,m,d,labels=0) {
  const k=d.length
  function key(i){return {a:'0'.repeat(m),b:'0'.repeat(q-m-1)+((labels>>i)&1)}}
  const weights=d.map((x,i)=>weight(x,key((i+1)%k),27,key(i)))
  const pos=weights.reduce((x,y)=>x+y)>0
  let kept=[],u=0
  for(let i=0;i<k;i++){
    let a=0,ok=true
    for(let j=1;j<k;j++){
      a+=weights[pos?(i-j+k)%k:(i+j-1)%k]
      if(pos?a<=0:a>0){ok=false;break}
    }
    if(ok)kept.push(u)
    u+=d[i]
  }
  const total=kept.reduce((v,x,i)=>v+Math.ceil(((kept[i+1]??kept[0]+27)-x)/13),0)
  const bad=q===5&&m===2&&k===5&&d.every(x=>x<=6)&&(labels===0||labels===(1<<k)-1)
  assert.equal(total,bad?5:3)
  return Number(bad)
}
for (const [q,m,skip] of [[4,2,5],[5,3,6],[5,2],[6,3],[7,4],[8,4],[9,5]]){
  let tried=0,bad=0
  for (const d of lists(27,q,skip)){
    if (d.length<3)continue
    const bound=q===5&&m===2?1<<d.length:1
    for(let t=0;t<bound;t++){bad+=spacing(q,m,d,t);tried++}
  }
  console.log({q,m,tried,bad})
}
function canonical(s) {
  return Array.from(s,(_,j)=>(s+s).slice(j,j+s.length)).sort()[0]
}
let cases=0
const fails=new Set(), fixed=new Set()
for(let a=0;a<=2;a++)for(let b=a+1;b<4;b++){
  const S=String(a),A=S+b
  for(let form of ['SSS','CS','SC']){
    function enumerate(d,p='',colors='') {
      if(!d.length) {
        assert.equal((p+p).indexOf(p,1),27)
        const fail=new Set(colors).size<=1
        check(p,fail?2:0)
        if(fail)fails.add(canonical(p))
        else fixed.add(canonical(p))
        cases++
        return
      }
      const pre=p+A+S.repeat(d[0]-5)
      if(form==='SSS')enumerate(d.slice(1),pre+S.repeat(3))
      else for(let c=a+1;c<b;c++){
        const C=S+c
        enumerate(d.slice(1),pre+(form==='CS'?C+S:S+C),colors+c)
      }
    }
    enumerate([5,5,5,6,6]);enumerate([5,5,6,5,6])
  }
}
assert.equal(fails.size,28)
assert.equal(fixed.size,120)
assert.equal(cases,148)
console.log({repaired:fixed.size})
console.log({exceptions:fails.size})
const target=4n+(4n**3n-4n)/3n+(4n**9n-4n**3n)/9n+3n*((4n**27n-4n**9n)/27n)
console.log({target,observed:target+2n*BigInt(fails.size),denominator:4n**27n})
let seed=387147
function pick(n){
  seed=(Math.imul(seed,1664525)+1013904223)>>>0
  return Math.floor(seed/2**32*n)
}
for(let j=0;j<50000;j++){
  let s=''
  if (j%3===0){
    for(let i=0;i<27;i++)s+=i&&s[i-1]!=='0'?'0':String(pick(4))
  }else if (j%3===1){
    for(let i=0;i<27;i++)s+=String(pick(4))
  }else{
    const d=pick(2)?9:3
    for(let i=0;i<d;i++)s+=String(pick(4))
    s=s.repeat(27/d)
    if(pick(2)) {
      const h=pick(27)
      s=s.slice(0,h)+pick(4)+s.slice(h+1)
    }
  }
  check(s,fails.has(canonical(s))?2:0)
}
console.log({seeded:50000})
