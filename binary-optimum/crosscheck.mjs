// A separate check using absolute positions on circular words.
// For the unique minimum case, try every possible substitute offset.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { createHash } from 'node:crypto'
const T = readFileSync(new URL('offsets.bin', import.meta.url))
assert.equal(T.length, 2 ** 16)
for (const x of T) assert.ok(x < 16)
console.log('SHA-256', createHash('sha256').update(T).digest('hex'))
const visited = new Set()
const scores = new Array(18).fill(0)
const classes = new Array(18).fill(0)
for (let v = 0; v < 131072; ++v) {
  if (visited.has(v)) continue
  const circle = v.toString(2).padStart(17, '0')
  const copies = circle.repeat(2)
  const zeros = circle.split('0').length - 1
  const positions = []
  for (let i = 0; i < 17; ++i) {
    visited.add(parseInt(copies.slice(i, i + 17), 2))
    const index = parseInt(copies.slice(i, i + 16), 2)
    positions.push(i + T[index])
  }
  const first = zeros === 1 ? (circle.indexOf('0') + 1) % 17 : -1
  let changes
  for (let value = 0; value < (first < 0 ? 1 : 16); ++value) {
    if (first >= 0) positions[first] = first + value
    const next = positions.slice(1).concat([positions[0] + 17])
    const delta = next.map((p, i) => p - positions[i])
    assert.ok(delta.every(x => x >= 0 && x <= 16))
    const count = delta.filter(x => x !== 0).length
    if (value > 0) assert.equal(count, changes)
    changes = count
  }
  if (zeros === 0 || zeros === 17) {
    assert.equal(changes, 17)
    continue
  }
  assert.equal(changes, v === 18725 ? 3 : 2)
  scores[zeros] += changes
  classes[zeros]++
}
assert.equal(visited.size, 2 ** 17)
for (const q of [2, 3, 4]) {
  // Include constant circles once. The remaining arithmetic is exact
  // in JavaScript for these q. Multiply copies explicitly by position.
  let mass = q
  let charged = q
  for (let a = 0; a < q; ++a) {
    for (let z = 1; z <= 16; ++z) {
      let copies = 1
      for (let i = z; i < 17; ++i) copies *= q - a - 1
      mass += classes[z] * 17 * copies
      charged += scores[z] * copies
    }
  }
  assert.equal(mass, q ** 17)
  if (q === 2) assert.equal(charged, 15423)
  if (q === 4) assert.equal(charged, 2021161878)
  console.log({ q, mass, charged })
}
