// Independent check by direct enumeration. No grouping into rotation classes.
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const tables=['../six-exceptions/21141.bin',
              '../six-exceptions/18725.bin',
              '../threshold-16/offsets.bin',
              '../six-rules-16/bridge.bin',
              '../high-change-16/cross.bin',
              '../high-change-16/stair.bin']
  .map(file=>readFileSync(new URL(file,import.meta.url)))
for (const t of tables)assert.equal(t.length,65536)
const cases=[[1,1,1,1],
             [4,1,1,4],
             [1,3,1,1],
             [1,5,1,1],
             [1,3,3,1],
             [1,10,10,1],
             [2,12,4,3],
             [3,4,12,2],
             [1,12,1,15],
             [1,5,4,2],
             [1,8,16,4],
             [1,6,18,6],
             [1,3,6,3],
             [1,30,100,4],
             [1,7,4,2],
             [1,4,7,2],
             [1,10,10,3],
             [1,12,10,3],
             [1,17,18,4],
             [1,20,16,4],
             [1,20,17,4],
             [1,30,25,5],
             [1,33,27,5],
             [1,105,100,10],
             [1,111,100,10],
             [4,18,17,5],
             [5,17,18,4],
             [1,1000,1010,100],
             [1,1300,1,6],
             [1,1511,1,6],
             [1,1512,1,6],
             [1,1513,1,6],
             [1,1,2,12],
             [1,6,1,12],
             [1,467,1,12],
             [1,468,1,12],
             [1,500,1,12],
             [1,864,1,12],
             [1,869,1,12],
             [1,870,1,12],
             [1,22463,1,12],
             [1,22464,1,12],
             [1,22465,1,12],
             [12,1,500,1],
             [2,49,62,29],
             [1,2000,1,20],
             [1,6000,1,20],
             [1,100000,1,100],
             [1,25,1,3],
             [1,26,1,3],
             [1,107,1,3],
             [1,108,1,3],
             [1,109,1,3],
             [3,1,26,1],
             [1,47,1,4],
             [1,48,1,4],
             [1,119,1,6],
             [1,120,1,6],
             [4,2500,1,27],
             [4,2501,1,27],
             [1,167,1,7],
             [1,168,1,7],
             [1,174,1,7],
             [1,175,1,7],
             [1,2743,1,7],
             [1,2744,1,7],
             [1,2745,1,7],
             [10000,15627570787,1,67501],
             [0,1,1,1],
             [2,1,1,0],
             [1,1,0,2],
             [1,0,7,3],
             [0,0,0,1],
             [1,0,0,0],
             [1,0,0,1],
             [10,450,1,11],
             [10,490,1,11],
             [10,500,1,12],
             [4,81,1,5],
             [3,46,1,4],
             [3,47,1,4],
             [3,48,1,4],
             [3,50,1,4],
             [4,1,48,3],
             [10,600,1,14],
             [10,640,1,14],
             [10,660,1,14],
             [10,1200,1,18],
             [1,10,1,2],
             [1,11,1,2],
             [1,12,1,2],
             [1,23,1,2],
             [1,24,1,2],
             [1,25,1,2],
             [2,49,1,5],
             [2,100,1,5],
             [1,6,2,2],
             [2,1,10,1],
             [2,3,4,1],
             [2,5,5,1]]
const matrices=cases.map(row=>row.map(BigInt))
const totals=matrices.map(()=>[0n,...tables.map(()=>0n)])
for(let i=0;i<131072;i++){
  const s=i.toString(2).padStart(17,'0')
  const counts=[0n,0n,0n,0n]
  for(let k=0;k<17;k++)counts[Number(s[k])*2+Number(s[(k+1)%17])]++
  assert.equal(counts[1],counts[2])
  for(const [m,weights] of matrices.entries()){
    let mass=1n
    for(let j=0;j<4;j++)mass*=weights[j]**counts[j]
    totals[m][0]+=mass
    const flip=weights[0]>weights[3]?65535:0
    for(const [k,t] of tables.entries()){
      const u=t[(i>>1)^flip],v=t[(i&65535)^flip]
      assert(u<=15 && u<=1+v)
      if(u<=v)totals[m][k+1]+=mass
    }
  }
}
for(const [m,weights] of matrices.entries()){
  let [a,b,c,d]=weights
  if(a>d)[a,d]=[d,a]
  const [mass,...costs]=totals[m]
  const k=a**17n+d**17n
  assert.equal((mass-k)%17n,0n)
  const base=k+2n*((mass-k)/17n)
  const f=(j,l=0n)=>a**(17n-2n*j-l)*(b*c)**j*d**l
  const extra=costs.map(x=>x-base)
  const common=6n*f(4n)+f(4n,1n)+f(4n,2n)+4n*f(3n)+f(3n,4n)+f(3n,5n)
  const stair=common+2n*f(5n)+f(4n,3n)+f(4n,4n)
  const cross=common+3n*f(5n)
  assert.equal(cross-stair,f(5n)-f(4n,3n)-f(4n,4n))
  const bridge=3n*f(5n)+4n*f(4n)+3n*f(4n,1n)+3n*f(4n,2n)+3n*f(3n)+f(3n,1n)+f(3n,2n)
  assert.deepEqual(extra,[f(7n),f(6n),4n*f(5n)+5n*f(4n)+3n*f(3n),bridge,cross,stair])
  const best=extra.reduce((a,b)=>a<b?a:b)
  const winners=[...'APQNVG'].filter((r,i)=>extra[i]===best).join('')
  console.log(cases[m].join(','),'mass',String(mass),'base',String(base),'extras',extra.map(String).join(' '),'winners',winners)
}
console.log('Direct scores verified for 131072 words and six tables')
