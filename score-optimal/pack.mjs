// Lossless reduced table. Collapse duplicate pairs from the first position to the last.
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const [w,k]=process.argv.slice(2).map(Number), m=w+k-1
let a=readFileSync('pairs-'+w+'-'+k+'.bin')
assert.equal(a.length,2**m)
const digest=x=>createHash('sha256').update(x).digest('hex')
const expected=digest(a)
const blocks=[Buffer.from([0x44,0x50,0x41,0x31,w,k,m,0])]
const sizes=[]
for(let t=0;t<m;t++){
  const n=a.length/2, b=new Uint16Array(n), map=new Map()
  for(let i=0;i<n;i++){
    const key=a[i]*65536+a[i+n]
    let id=map.get(key)
    if(id===undefined){id=map.size;map.set(key,id)}
    b[i]=id
  }
  assert(map.size<=65536)
  const out=Buffer.alloc(4+4*map.size)
  out.writeUInt32LE(map.size)
  for(const [key,j] of map) {
    out.writeUInt16LE(Math.floor(key/65536),4+j*4)
    out.writeUInt16LE(key%65536,6+j*4)
  }
  blocks.push(out);sizes.push(map.size)
  a=b
}
assert.equal(a.length,1)
assert.equal(a[0],0)
const packed=Buffer.concat(blocks)
writeFileSync('choice-'+w+'-'+k+'.dat',packed)
// Invert the mapping, checking every entry, including the all-one mask.
let z=Uint16Array.of(0)
for(let t=m;t>=1;t--){
  const block=blocks[t], n=z.length
  const next=t===1?new Uint8Array(2*n):new Uint16Array(2*n)
  for(let i=0;i<n;i++){
    next[i]=block.readUInt16LE(4*z[i]+4)
    next[i+n]=block.readUInt16LE(4*z[i]+6)
  }
  z=next
}
assert.equal(digest(z),expected)
console.log(JSON.stringify({w,k,sizes,bytes:packed.length,expanded:z.length,sha256:digest(packed),verified:expected}))
