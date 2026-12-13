// Pack a verified low-bit-first 2^30-byte offset list for random access.
// Child 0 is a minimum. Each level groups identical pairs of subtrees.
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const hash=x=>createHash('sha256').update(x).digest('hex')
let a=readFileSync(process.argv[2])
assert.equal(a.length,2**30)
const digest=hash(a)
assert.equal(digest,'3f80f7a1209a6ab010224905cdc46172104dad8900e86beb327c79a33d38201c')
const sizes=[], blocks=[Buffer.from('Q153')]
for(let level=0;level<30;level++){
  const ids=new Map()
  const next=level===0?new Uint16Array(a.length/2):new Uint32Array(a.length/2)
  const scale=2**24
  for(let i=0;i<next.length;i++){
    const pair=a[2*i]*scale+a[2*i+1]
    let p=ids.get(pair)
    if(p===undefined){p=ids.size;ids.set(pair,p)}
    next[i]=p
  }
  assert(ids.size<=scale && (level>0||ids.size<=65536))
  const buf=Buffer.alloc(4+8*ids.size)
  buf.writeUInt32LE(ids.size)
  for(const [pair,j] of ids){
    buf.writeUInt32LE(Math.floor(pair/scale),4+8*j)
    buf.writeUInt32LE(pair%scale,8+8*j)
  }
  a=next
  sizes.push(ids.size)
  blocks.push(buf)
}
assert.deepEqual([...a],[0])
const out=Buffer.concat(blocks)
console.log(JSON.stringify({sizes,bytes:out.length,sha256:hash(out)}))
writeFileSync(process.argv[3],out)
