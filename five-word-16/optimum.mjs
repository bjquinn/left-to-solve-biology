// Verify the upper bound 199 on ternary five-word sets. Node.js 20+.
// A four-letter word is an edge between its two length-three subwords.
// 1 = source P, 2 = sink N, 3 = mixed M or the special loop case L.
// The two-bit value 0 means that the color is still unknown.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'

const size = 4096  // six slots of two bits each
const positive = 4*size
const forbidden = 100  // larger than either tested budget
const cost = new Int16Array(5*size).fill(forbidden)
const digit = (code,i) => (code >> (2*i)) & 3

// Blocks 1,2,3 are for 000,111,222. The corresponding opposite
// slots are identical. Block 4 forbids local cost zero. Block 0
// is the ordinary unrestricted case.
for (let block=0; block<5; block++) {
  const start = block*size
  for (let z=size-1; z>=0; z--) {
    const key=start+z
    let hole=0, a=0, b=0, incoming=0, outgoing=0
    for (let j=0; j<6; j++) {
      const v=digit(z,j)
      if (!v) { hole=1<<(2*j); break }
      if (j<3) {
        a+=Number(v===1)
        incoming+=Number(v===3)
      } else {
        b+=Number(v===2)
        outgoing+=Number(v===3)
      }
    }
    if (hole) {
      // All three extensions have already been evaluated.
      cost[key]=Math.min(cost[key+hole],cost[key+2*hole],cost[key+3*hole])
      continue
    }
    if (block>0 && block<4) {
      const i=block-1
      if (digit(z,i)!==digit(z,i+3)) continue
      // Isolated selected loop. No P predecessor or N successor.
      // No other M can touch this triple, as it would need a=1 or b=1.
      if (digit(z,i)===3 && !a && !b && incoming===1 && outgoing===1) {
        cost[key]=2
        continue
      }
    }
    if ((incoming && b!==1) || (outgoing && a!==1)) continue
    const value=3*(a+b)-2*a*b
    if (block!==4 || value>0) cost[key]=value
  }
}

const edges=[]
const blank = new Int32Array(27)
for (let j=0; j<3; j++) blank[13*j]=(j+1)*size
for (let i=0; i<81; i++) {
  const x=Math.floor(i/3), y=i%27
  // An outgoing slot at the prefix, an incoming slot at the suffix.
  let h=1<<(6+2*(i%3)), k=1<<(2*Math.floor(i/27))
  if (x===y) { h+=k; k=0 }
  edges.push({x,y,h,k})
}
const incident=Array.from({length:27},(_,v)=>edges.filter(e=>e.x===v || e.y===v))
const state=blank.slice()
const filled=new Int8Array(size)
for (let z=1; z<size; z++) filled[z]=filled[z>>2]+Number((z&3)!==0)

// Positive control. Translate the supplied set back into colors and
// verify that the table accepts it at cost 44, with 199 moves saved.
const chosen=new Set(JSON.parse(readFileSync(new URL('words-3.json',import.meta.url))))
const indegree=new Int16Array(81), outdegree=new Int16Array(81)
for (const s of chosen) {
  outdegree[parseInt(s.slice(0,4),3)]++
  indegree[parseInt(s.slice(1),3)]++
}
const example=blank.slice()
for (const [i,{x,y,h,k}] of edges.entries()) {
  const v=indegree[i] ? (outdegree[i] ? 3 : 2) : 1
  example[x]+=v*h
  example[y]+=v*k
}
const known=example.reduce((s,v)=>s+cost[v],0)
assert.equal(known,44)
assert.equal(243-known,2*chosen.size-indegree.reduce((s,a,i)=>s+a*outdegree[i],0))

let groups=0, leaves=0, splits=0
const budget=43

// Once all local zeros are settled, branch on an unassigned edge.
// Try every color within budget. Choice of edge affects speed only.
function finish(total) {
  splits++
  let best=-1, pick, next
  for (const edge of edges) {
    const {x,y,h,k}=edge
    const a=state[x], b=state[y]
    if (a & (3*h)) continue
    const rest=total-cost[a]-cost[b]
    const v=[]
    for (let j=1;j<=3;j++) v.push(rest+cost[a+j*h]+cost[b+j*k])
    // On a loop k=0, so one subtraction cancels out.
    const lo=Math.min(...v), hi=Math.max(...v), mid=v[0]+v[1]+v[2]-lo-hi
    if (lo>budget) return
    const score=mid>budget?1000000:1000*mid+100*lo+Math.min(hi,52)
    if (score>best) {
      best=score
      pick=edge
      next=v
      if (mid>budget) break
    }
  }
  assert(pick, 'A complete coloring meets the budget, contradicting the bound')
  const {x,y,h,k}=pick
  for (let j=1;j<=3;j++) {
    if (next[j-1]>budget) continue
    state[x]+=j*h
    state[y]+=j*k
    finish(next[j-1])
    state[y]-=j*k
    state[x]-=j*h
  }
}

// A zero-cost triple has uniform incoming color and the opposite
// uniform outgoing color. Fix either compatible orientation, or
// put this triple in the strictly positive block.
function branch() {
  let total=0, chosen=-1, best=-1
  for (let i=0;i<27;i++) {
    const v=state[i]
    total+=cost[v]
    if (total>budget) return
    if (v<size && !cost[v] && filled[v]<6 && filled[v]>best) {
      chosen=i
      best=filled[v]
    }
  }
  groups++
  if (chosen<0) {
    leaves++
    finish(total)
    return
  }
  const old=state[chosen]
  for (const color of [1,2]) {
    const full=21*color+1344*(3-color)
    if ((full & old)!==old) continue
    const added=[]
    for (const {x,y,h,k} of incident[chosen]) {
      const bit=x===chosen?h:k
      if (old & (3*bit)) continue
      const val=x===chosen?3-color:color
      state[x]+=val*h
      state[y]+=val*k
      added.push([x,y,val*h,val*k])
    }
    assert.equal(state[chosen],full)
    branch()
    for (const [x,y,dx,dy] of added) {
      state[x]-=dx
      state[y]-=dy
    }
  }
  state[chosen]=old+positive
  branch()
  state[chosen]=old
}

branch()
assert.deepEqual(state,blank)
console.log('No cost at most 43. Example cost', known, 'maximum saving',243-known)
console.log('Group states', groups,'final subproblems',leaves,'edge states',splits)
