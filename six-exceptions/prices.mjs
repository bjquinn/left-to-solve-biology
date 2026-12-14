// Sum the contributions of all input strings, including the closing edge.
// This check uses BigInt arithmetic. It does not group strings by rotations.
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const tables=['21141.bin','18725.bin','../threshold-16/offsets.bin']
  .map(name=>readFileSync(new URL(name,import.meta.url)))
for (const t of tables) assert.equal(t.length,65536)
const cases=[[4,1,1,4],[2,3,1,4],[2,4,1,5],[2,8,1,9],[4,36,3,37],[1,1,1,1],[10,11,10,10]]
const matrices=cases.map(row=>row.map(BigInt))
const totals=matrices.map(()=>[0n,0n,0n,0n])
for(let i=0;i<131072;i++) {
  const word=i.toString(2).padStart(17,'0')
  const counts=[0n,0n,0n,0n]
  for(let j=0;j<17;j++)counts[Number(word[j])*2+Number(word[(j+1)%17])]++
  assert.equal(counts[1],counts[2])
  const paid=tables.map(t=>{
    const u=t[i>>1], v=t[i%65536]
    assert(u<=15 && u<=1+v)
    return u<=v
  })
  for(let m=0;m<matrices.length;m++) {
    const factors=matrices[m]
    let mass=1n
    for(let j=0;j<4;j++)mass*=factors[j]**counts[j]
    totals[m][0]+=mass
    for(let j=0;j<3;j++)if(paid[j])totals[m][j+1]+=mass
  }
}
for(let i=0;i<matrices.length;i++) {
  const [a,b,c,d]=matrices[i], [z,...scores]=totals[i]
  const constants=a**17n+d**17n
  assert.equal((z-constants)%17n,0n)
  const bound=constants+2n*((z-constants)/17n)
  const poly=j=>a**(17n-2n*j)*(b*c)**j
  const terms=[poly(7n),poly(6n),3n*poly(3n)+5n*poly(4n)+4n*poly(5n)]
  assert.deepEqual(scores,terms.map(p=>bound+p))
  assert(a<=d && (b*c<=a*d || (b*c)**5n<=2n*a**10n))
  const best=scores.reduce((x,y)=>x<y?x:y)
  console.log(cases[i].join(','),'minimum numerator',String(best),'denominator',String(z))
}
console.log('Direct weighted sums verified on 131072 words for all three tables')
