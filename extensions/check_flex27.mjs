// Exhaustive independent check of the binary (13,14) option file.
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import {gunzipSync} from 'node:zlib'
const T=gunzipSync(readFileSync(new URL('options-13-14-binary.bin.gz',import.meta.url)))
assert.equal(createHash('sha256').update(T).digest('hex'),'85c3ae8f5dd82949cf2b43359cf3c24d01460a67ad564ad826b6583013089cc6')
const N=2**26
assert.equal(T.length,N)
const cost=(p,x,s)=>Number(p!==x+1)+Number(x!==s+1)
let charges=0, free=0, pairs=0
for(let u=0;u<N;u++){
  const x=T[u]>>4,y=T[u]&15
  if(x>y||y>=13)throw Error('range '+u)
  if(x!==y)free++
  for(let a=0;a<2;a++){
    const prev=T[(u>>1)+a*(N/2)]
    const next=T[(2*u+a)&(N-1)]
    if(y>(next>>4)+1)throw Error('backward '+u)
    charges+=Number(x!==1+(next>>4))
    if(x!==y){
      for(let i=0;i<2;i++)for(let j=0;j<2;j++){
        let p=i?prev&15:prev>>4,s=j?next&15:next>>4
        if(cost(p,x,s)!==cost(p,y,s))throw Error('cost change '+[u,a,p,x,y,s])
        pairs++
      }
    }
  }
}
assert.equal(charges,2+(2**3-2)/3+(2**9-2**3)/9+3*((2**27-2**9)/27))
assert.equal(free,1787965)
console.log({contexts:2*N,charges,free,pairs})
