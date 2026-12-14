// A separate four-symbol calculation. Keep the first and last actual letters
// for each partial mask. Close the circle by paying the final transition.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const binary=readFileSync(new URL('../alternation-16/runs.bin',import.meta.url))
assert.equal(binary.length,65536)
const standard=['../six-exceptions/21141.bin','../six-exceptions/18725.bin','../threshold-16/offsets.bin'].map(
  name=>readFileSync(new URL(name,import.meta.url)))
for(const t of standard){
  assert.equal(t.length,65536)
  assert.deepEqual([t[32767],t[65534]],[0,15])
}
function run(A,H){
  let mass=4n*A**17n,score=mass
  const choices=[]
  for(let b=1;b<=3;b++){
    const tables=b===1?[standard[0],standard[1],binary]:standard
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
          assert(u<=15&&u<=1+v)
          if(b>1&&((x>>1)===65535||(x&65535)===65535))assert(u<=v)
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
        [price(7n),price(6n),b===1?6n*price(3n)+10n*price(4n)+2n*price(5n):3n*price(3n)+5n*price(4n)+4n*price(5n)])
    mass+=part
    const low=paid.reduce((x,y)=>x<y?x:y)
    score+=low
    choices.push(paid.indexOf(low))
  }
  assert.equal(mass,(A+3n*H)**17n+3n*(A-H)**17n)
  console.log('q 4 change',String(H)+'/'+String(A),'score',String(score),'mass',String(mass),
              'tables by layer',choices.join(','))
}
for(const [a,h] of [[3n,1n],[1n,1n],[5n,6n],[2n,3n],[1n,2n],[2n,5n],[1n,4n],[1n,20n]])run(a,h)
