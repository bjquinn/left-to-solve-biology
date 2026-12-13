// A literal finite check using all four-letter forward rules for w=2,k=1.
// For width two every rule is forward. There is only one interior site.
import assert from 'node:assert/strict'
function check(group,weights){
  const contexts=Array.from({length:8},()=>[])
  const windows=Array.from({length:4},()=>[])
  const totals=[0,0]
  const bit=i=>(group>>i)&1
  for(let i=0;i<4;i++)totals[bit(i)]+=weights[i]
  for(let a=0;a<4;a++)for(let b=0;b<4;b++){
    const m=2*bit(a)+bit(b)
    for(let i=0;i<weights[a]*weights[b];i++)windows[m].push(4*a+b)
    for(let c=0;c<4;c++)contexts[2*m+bit(c)].push([4*a+b,4*b+c,weights[a]*weights[b]*weights[c]])
  }
  let positive=0
  const sorted=windows.map(u=>new Uint8Array(u.length))
  for(let t=0;t<65536;t++){
    for(let j=0;j<4;j++){
      let count=0
      for(const w of windows[j])count+=(t>>w)&1
      sorted[j].fill(0)
      sorted[j].fill(1,windows[j].length-count)
    }
    for(let m=1;m<7;m++){
      let stay=0,skip=0,mass=0
      for(let i=0;i<contexts[m].length;i++){
        const [u,v,w]=contexts[m][i]
        const diff=1+((t>>v)&1)-((t>>u)&1)
        if(diff===0)stay+=w
        if(diff===2)skip+=w
        mass+=w
      }
      const x=sorted[m>>1],y=sorted[m&3]
      assert.equal(x.length*totals[m&1],mass)
      assert.equal(y.length*totals[m>>2],mass)
      let recovered=0
      for(let rank=0;rank<mass;rank++){
        const p=x[Math.floor(rank/totals[m&1])]
        const q=y[Math.floor(rank/totals[m>>2])]
        if(p===1+q)recovered++
      }
      assert.equal(stay-recovered,Math.min(stay,skip))
      positive+=Number(stay>0&&skip>0)
    }
  }
  return positive
}
for(let weights of [[1,1,1,1],[1,2,3,4]]){
  let positive=0
  for(let code=1;code<=7;code++)positive+=check(code,weights)
  console.log(weights.join(','),'rules',65536,'splits',7,'mixed pattern checks',65536*7*6,'positive',positive)
}
