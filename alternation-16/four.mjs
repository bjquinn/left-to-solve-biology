// A separate four-symbol calculation. Keep the first and last actual letters
// for each partial mask. Close the circle by paying the final transition.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const tables=['../six-exceptions/21141.bin','../six-exceptions/18725.bin','../threshold-16/offsets.bin'].map(
  name=>readFileSync(new URL(name,import.meta.url)))
for(const t of tables){
  assert.equal(t.length,65536)
  assert.deepEqual([t[32767],t[65534]],[0,15])
}
function run(A,H){
  assert(A<=H)
  const u=3n*H**2n,v=A**2n
  assert(u**3n<=2n*u**2n*v+10n*u*v**2n+6n*v**3n)
  let mass=4n*A**17n, score=mass, old=mass
  for(let b=1;b<=3;b++){
    const k=b+1
    const levels=Array.from({length:18},()=>Array(k*k).fill(0n))
    const paid=[0n,0n,0n]
    let part=0n
    function visit(n,x){
      const row=levels[n]
      if(n===17){
        if(x===0 || x===131071)return
        let w=0n
        for(let s=0;s<k;s++)for(let y=0;y<k;y++)w+=row[s*k+y]*(y===s?A:H)
        part+=w
        for(let i=0;i<3;i++){
          const u=tables[i][x>>1], v=tables[i][x&65535]
          assert(u<=1+v)
          if(u<=v)paid[i]+=w
        }
        return
      }
      const next=levels[n+1]
      for(let bit=0;bit<=1;bit++){
        next.fill(0n)
        for(let s=0;s<k;s++){
          const base=s*k
          let sum=0n
          for(let y=0;y<k;y++)sum+=row[base+y]
          for(let y=bit;y<=(bit?b:0);y++){
            next[base+y]=H*sum+(A-H)*row[base+y]
          }
        }
        visit(n+1,2*x+bit)
      }
    }
    for(let bit=0;bit<=1;bit++){
      const first=levels[1]
      first.fill(0n)
      for(let y=bit;y<=(bit?b:0);y++)first[y*k+y]=1n
      visit(1,bit)
    }
    assert.equal(part%17n,0n)
    const price=j=>A**(17n-2n*j)*(BigInt(b)*H*H)**j
    assert.deepEqual(paid.map(x=>x-2n*(part/17n)),
        [price(7n),price(6n),3n*price(3n)+5n*price(4n)+4n*price(5n)])
    mass+=part
    old+=paid[1]
    score+=paid.reduce((x,y)=>x<y?x:y)
  }
  assert.equal(mass,(A+3n*H)**17n+3n*(A-H)**17n)
  const K=4n*A**17n
  assert.equal(score,K+2n*((mass-K)/17n)+794n*A**5n*H**12n)
  assert.equal(old,score)
  console.log('Change weight',H.toString()+'/'+A.toString(),'score',score.toString(),
              'mass',mass.toString(),'excess',(794n*A**5n*H**12n).toString())
}
for(const [a,h] of [[1n,1n],[5n,6n],[1000n,1226n]])run(a,h)
