// Independent exact check. Polynomials are lists of [coefficient,x degree,z degree].
// Use scaled costs times x^3, so all degrees are nonnegative.
import assert from 'node:assert/strict'

const P = [[1,5,0]]
const Q = [[4,4,0],[5,3,0],[3,2,0]]
const V = [[3,4,0],[6,3,0],[1,3,1],[1,3,2],[4,2,0],[1,2,4],[1,2,5]]
const G = [[2,4,0],[1,3,3],[1,3,4],...V.slice(1)]
const D = [[2,4,0],[6,3,0],[1,3,1],[1,3,2],[1,3,3],[1,3,4]]
const cases = {
  five: [[4,4,0],[1,4,1]],
  'two-shift': [...D,[6,2,0],[1,4,1],[-1,4,0],[1,3,0],[-1,3,1]],
  'two-rise': [...D,[6,2,0],[1,3,3],[-1,3,1]],
  spare: [...D,[6,2,0],[2,3,2],[-1,3,1],[-1,3,0]],
  ten: [...D,[5,2,0],[1,2,5],[1,3,2],[-1,3,1]],
  'eleven-plus': [...D,[1,3,1],[1,2,5],[1,2,0]],
  'eleven-flat': [...D,[1,3,0],[1,2,5],[2,2,0]],
  twelve: [...D,[2,3,0],[1,2,5]]
}

// Begin with 3x + 8 plus the terms mandatory at fewer runs.
// Replace one unit by z^ell for each nonzero four-run entry.
function add(name, four, three=[], extra=[]) {
  const r = [[3,4,0],[8,3,0],...extra]
  for(const k of four)r.push([1,3,k],[-1,3,0])
  for(const k of three)r.push([1,2,k])
  cases[name+'-8'] = [...r,[6-three.length,2,0]]
  cases[name+'-9'] = [...r,[1,3,0]]
}
add('three-shift',[2],[],[[1,4,1],[-1,4,0]])
add('high',[4])
add('mixed',[2,3])
add('triple',[2,2,2])
add('double',[2,2],[5])
add('alone-eight',[2],[8])
add('alone-three',[2],[5,5,5])
add('high-one',[1,3],[5])
add('seven',[1,2],[7])
add('paired',[1,2],[4,5])
add('nine',[1,2],[5],[[1,1,9]])
add('fifteen',[1,2],[5],[[1,0,15]])
add('four-ones',[1,1,1,1,2],[5])
add('six',[1,1,2],[6])
add('thirteen',[1,1,2],[5],[[1,0,13]])
add('low-seven',[1,1,1,2],[5],[[1,1,7]])
add('low-ten',[1,1,1,2],[5],[[1,0,10]])
cases['three-ones'] = [[3,4,0],[6,3,0],[3,3,1],[1,3,2],[1,2,5]]

// Work in the basis (1-t)^(n-i) t^i. A product has coefficients
// given by ordinary convolution. Build each transformed monomial.
function product(n,i,lo,hi,den){
  let a=[1n]
  for(let k=0;k<n;k++){
    const b=Array(k+2).fill(0n)
    for(const [j,v] of a.entries()){
      b[j]+=v*(k<i?lo:den)
      b[j+1]+=v*(k<i?hi:den)
    }
    a=b
  }
  return a
}
function rectangle(cost,target){
  const terms = [...cost,...target.map(([v,i,k])=>[-v,i,k])]
  const m=Math.max(...terms.map(r=>r[1])), n=Math.max(...terms.map(r=>r[2]))
  const a=Array.from({length:m+1},()=>Array(n+1).fill(0n))
  for(const [v,i,k] of terms){
    const xs=product(m,i,9n,228n,2n)
    const zs=product(n,k,1n,3n,1n)
    for(const [u,x] of xs.entries())
      for(const [w,z] of zs.entries())a[u][w]+=BigInt(v)*x*z
  }
  return a
}
// 2^n p(t/2) has terms c_i t^i (2(1-t)+t)^(n-i).
const choose=[[1n]]
for(let i=1;i<=15;i++){
  const p=choose.at(-1)
  choose.push(Array.from({length:i+1},(_,j)=>(p[j]??0n)+(p[j-1]??0n)))
}
function left(a){
  const n=a.length-1
  return a.map((_,k)=>{
    let s=0n
    for(let i=0;i<=k;i++)s+=a[i]*choose[n-i][k-i]
    return s << BigInt(n-k)
  })
}
const right = a=>left([...a].reverse()).reverse()
const transpose = a=>a[0].map((_,i)=>a.map(row=>row[i]))
function part(a,side,x){
  return x ? transpose(transpose(a).map(side)) : a.map(side)
}
function cover(diffs,depth=0){
  if(diffs.some(a=>a.every(row=>row.every(c=>c>=0n))))return 1
  assert(depth<52,'could not certify comparison')
  const x=depth%2===1  // z first, opposite to the Python reader
  return cover(diffs.map(a=>part(a,left,x)),depth+1)+
         cover(diffs.map(a=>part(a,right,x)),depth+1)
}
assert.equal(Object.keys(cases).length,43)
let total=0
for(const [name,v] of Object.entries(cases)){
  const count=cover([P,Q,V,G].map(t=>rectangle(v,t)))
  console.log(name,count)
  total+=count
}
console.log('Verified',Object.keys(cases).length,'lower bounds on',total,'rectangles')
