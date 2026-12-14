// Cross-check by integer scaling and exhaustive exceptional-child subsets.
// Node.js 18+. Independent of paths.py and its threshold calculation.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'

const scale = 200
const cap = 90 * scale
// Columns give costs for cases a, b, c respectively, in a fixed row.
const single = {4:[0,1,1],5:[4,0,0],6:[0,15,0]}
const pair = {4:[1,3,3],5:[10,4,25],6:[15,30,30]}
const many = {4:[6,6,6],5:[25,24,30],6:[90,90,90]}
const lines = readFileSync(new URL('flow.txt',import.meta.url),'utf8').trim().split(/\r?\n/)
const rows = new Map()
for(const line of lines){
  const [b,label,u,v,f,...rest] = line.split(/\s+/)
  assert.equal(rest.length,0)
  assert(/^\d+(\/\d+)?$/.test(f))
  const [num,den=1] = f.split('/').map(Number)
  assert(num>0 && num<=1000000 && den>0 && scale%den===0)
  const key = [b,label,u,v].join('/')
  assert(!rows.has(key))
  rows.set(key,num*(scale/den))
}

function rot(w,k){return w.slice(k)+w.slice(0,k)}
function rep(w){
  let u=w
  for(let i=1;i<w.length;i++) if(rot(w,i)<u) u=rot(w,i)
  return u
}

function groups(b,r){
  const words = new Map()
  for(let i=0;i<b**r;i++){
    const x=i.toString(b).padStart(r,'0')
    if(new Set(x).size!==b) continue
    const u=rep(x)
    if(!words.has(u)) words.set(u,[])
    words.get(u).push(x)
  }
  return words
}

for(const b of [2,3]){
  const expected = b===2?62:540
  let incoming = new Map()
  let subsets=0, edges=0
  for(let r=6;r>=3;r--){
    let total=0
    const next=new Map()
    for(const [u,words] of groups(b,r)){
      const n=words.length
      const before = incoming.get(u)??[0,0,0]
      incoming.delete(u)
      if(r===3){
        const mass=before.reduce((a,x)=>a+x,0)
        assert(mass<=cap*n)
        total+=mass
        continue
      }
      const out=[0,0,0]
      const child=[]
      let high=0, doubled=0
      for(const v of groups(b,r-1).keys()){
        const matching=words.filter(w=>rep(w.slice(1))===v)
        if(!matching.length) continue
        const same=matching.filter(w=>w[0]===w[1]).length
        const arc={h:matching.length,charge:0}
        let first=0
        if(!next.has(v)) next.set(v,[0,0,0])
        for(let j=0;j<3;j++){
          const key=[b,'abc'[j],u,v].join('/')
          const x=rows.get(key)??0
          if(rows.delete(key)) edges++
          out[j]+=x
          next.get(v)[j]+=x
          first+=single[r][j]*x
          arc.charge+=pair[r][j]*x
          high+=many[r][j]*x
          doubled+=many[r][j]*x*(r<6 && j===1?2:1)
        }
        assert(first<=cap*same)
        child.push(arc)
      }
      const mass=out.reduce((a,x)=>a+x,0)
      if(r===6) assert.equal(mass,n*scale)
      else assert.deepEqual(before,out)
      total+=mass
      assert(high<=cap*n && doubled<=2*cap*n)
      for(let bits=0;bits<(1<<child.length);bits++){
        let h=0,cost=0
        for(let j=0;j<child.length;j++) if(bits&(1<<j)){
          h=Math.max(h,child[j].h)
          cost+=child[j].charge
        }
        assert(cost<=cap*h)
        subsets++
      }
    }
    assert.equal(incoming.size,0)
    assert.equal(total,scale*expected)
    incoming=next
  }
  console.log(b,'other letters, mass',expected,'positive edges',edges,'child subsets',subsets)
}
assert.equal(rows.size,0)
console.log('All integer subset checks passed.')
