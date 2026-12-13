// Independent direct count over oriented binary transitions, with BigInt weights.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const load = f => readFileSync(new URL(f, import.meta.url))
const rules = [load('../binary-optimum/offsets.bin'), load('offsets.bin')]
function histogram(table) {
  assert.equal(table.length, 65536)
  assert.equal(table[32767], 0)
  assert.equal(table[65534], 15)
  const result = Array(18).fill(0n)
  for (let x=0; x<131072; x++) {
    const bits = x.toString(2).padStart(17, '0')
    const r = bits.split('1').length-1
    const p = table[parseInt(bits.slice(0,16),2)]
    const q = table[parseInt(bits.slice(1),2)]
    assert(p<16 && q<16 && p<=q+1)
    if (r===0 || r===17) continue
    result[r] += p===q+1 ? -2n : 15n
  }
  return result.map(v => {
    assert(v>=0n && v%17n===0n)
    return v/17n
  })
}
const hist = rules.map(histogram)
assert.deepEqual(hist[0], Array.from({length:18}, (_,i)=>i===6?1n:0n))
assert.deepEqual(hist[1], [0n, 0n, 0n, 3n, 5n, 4n, ...Array(12).fill(0n)])
for (const masses of [[1,1,1,1],[1,9],[1,99],[1,1,1,7],[1,1,1,97],Array(6).fill(1),Array(7).fill(1),Array(8).fill(1)]) {
  const m=masses.map(BigInt)
  let old=0n, best=0n, lower=0n
  for (let i=0; i<m.length-1; i++) {
    const a=m[i], tail=m.slice(i+1)
    const b=tail.reduce((x,y)=>x+y)
    const [p,q]=hist.map(vec=>vec.reduce((s,h,r)=>s+h*a**BigInt(17-r)*b**BigInt(r),0n))
    old+=p
    best+=p<q?p:q
    for (const u of tail) {
      const one=a**11n*u**6n, two=(4n*u*u+5n*a*u+3n*a*a)*a**12n*u**3n
      lower+=one<two?one:two
    }
  }
  assert(lower<=best && best<=old)
  console.log(masses.join(','),String(lower),String(old),String(best))
}
