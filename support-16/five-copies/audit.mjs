// Independent count of distinct tested windows, using circular strings
// and base-b label numbers. Node.js builtins only.
import { readFileSync } from "node:fs"
import { gunzipSync } from "node:zlib"
import assert from "node:assert/strict"

const mask = gunzipSync(readFileSync(new URL("used.gz", import.meta.url)))
const bitcount = s => s.replaceAll("0", "").length
const touch = [new Set(), new Set()]
let index = mask.length - (131070 - 17*(9+189))*60
const seen = new Set()
for (let x = 1; x < 131071; ++x) {
  let circle = x.toString(2).padStart(17,"0")
  if (seen.has(circle) || bitcount(circle) < 3 || bitcount(circle) > 12) continue
  for (let h = 0; h < 17; h++) {
    const next = circle.slice(1) + circle[0]
    if (mask.subarray(index, index+14).includes(1)) {
      touch[Number(next[0])].add(next.slice(1))
    }
    if (mask.subarray(index, index+60).includes(1)) {
      touch[Number(circle[0])].add(circle.slice(1))
    }
    index += 60
    seen.add(circle)
    circle = next
  }
}
assert.equal(index, mask.length)
const shared = Array.from(touch[0]).filter(s => touch[1].has(s) && bitcount(s)>=7)
console.log("shared masks", shared.length);assert.ok(shared.every(x=>bitcount(x)<=11))

function seeds(b) {
  const fill = []
  for (let x=0; x<b**7; ++x) {
    let word = x.toString(b).padStart(7,"0")
    if (Array.from({length:b}, (_,i)=>word.split(String(i)).length-1).every(c=>c>=2))
      fill.push(word.padEnd(16,"0").split("").map(Number))
  }
  return fill.slice(0, b===2 ? 62 : 540)
}
function projection(s, bit, b, fillings, ids) {
  const doubled = (bit+s).repeat(2)
  let least = doubled.slice(0,17), start = 0
  for (let j=1; j<17; ++j) {
    const v = doubled.slice(j,j+17)
    if (v<least) { least=v; start=j }
  }
  // For each one in the canonical orientation compute its coefficient
  // in the base-b number of the actual visible labeling.
  let rank = 1
  const powers = Array(17).fill(0)
  for (let j=16; j>0; --j) if (doubled[j]==="1") {
    powers[j] = rank
    rank *= b
  }
  const coeffs = []
  for (let j=0; j<17; ++j) if (least[j]==="1") coeffs.push(powers[(start+j)%17])
  for (const fill of fillings) {
    let key=0
    for (let k=0; k<coeffs.length; ++k) key += coeffs[k]*fill[k]
    ids.add(key)
  }
}
let size = 0
for (const b of [2,3]) {
  const fillings = seeds(b)
  let count = 0
  for (const s of shared) {
    const ids = new Set()
    projection(s,"0",b,fillings,ids)
    projection(s,"1",b,fillings,ids)
    count += ids.size
  }
  for (let v=1; v<65535; ++v) {
    const k = bitcount(v.toString(2))
    if (k>=3 && k<=6) count += b===2 ? 2**k-2 : 3**k-3*2**k+3
  }
  console.log({b,count})
  size += count*(b===2?4:1)
}
assert.equal(size,25362577)
console.log("Independent window count",size)
