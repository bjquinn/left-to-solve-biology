// Second count by a whole-window automaton with direct transitions.
// Read the generated high-bit-first sampling table and alternatives.
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const T=readFileSync('selected29.bin'),A=readFileSync('alternate29.bin')
const M=2**28
assert.equal(T.length,M)
assert.equal(A.length,M)
assert.equal(createHash('sha256').update(A).digest('hex'),'e318fd61c0376f6625625c243c377aa2749c7abb78cf4b1e35a47b32798f8fe0')
// Number of assignments avoiding monochromatic blocks ending at the marked positions.
// A zero letter has one possible value. Each one letter has b possible values.
function clean(u,length,blocked,b) {
  let one=0,two=0,three=0,more=0,sum=1,prev=-1
  for(let i=length-1;i>=0;i--){
    const bit=(u>>>i)&1
    const k=bit?b:1
    if(bit!==prev){one=sum*k;two=three=more=0;prev=bit}
    else{
      more=three+((blocked>>>i)&1?0:more)
      three=two
      two=one
      one=(k-1)*sum
    }
    sum=one+two+three+more
    if(!sum)break
  }
  return sum
}
const small=new Float64Array(32768*14)
for(let m=0;m<32768;m++)for(let b=1;b<=3;b++){
  const clean15=clean(m,15,2047,b)
  for(let outside=0;outside<=13;outside++)small[14*m+outside]+=clean15*b**outside
}
const weight=new Float64Array(29)
for(let r=0;r<=28;r++)for(let k=0;k<4;k++)weight[r]+=k**r
const pc=new Uint8Array(32768)
for(let x=1;x<pc.length;x++)pc[x]=pc[x&(x-1)]+1
let original=0,drop=0,windows=0
for(let u=0;u<M-1;u++){
  const x=T[u],m=(u>>>(13-x))&32767
  const r=pc[u&32767]+pc[u>>>15]
  const fail=weight[r]-small[14*m+r-pc[m]]
  original+=fail
  if(!A[u]||!fail)continue
  const y=A[u]-1
  assert(0<=y&&y<14&&y!==x)
  const z=(u>>>(13-y))&32767
  const ok=small[14*z+r-pc[z]]
  if(!ok)continue
  const flagged=(2047<<(13-y))|(2047<<(13-x))
  let both=0
  for(let b=1;b<=3;b++)both+=clean(u,28,flagged,b)
  const difference=ok-both
  assert(difference>=0&&difference<=fail)
  drop+=difference
  if(difference)windows++
}
assert.equal(original,2797902454524144)
assert.equal(drop,146328023873664)
assert.equal(windows,5016558)
console.log({original,drop,remaining:original-drop,windows})
