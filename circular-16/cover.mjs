// Independent exhaustive coverage check. Node.js 18+, no dependencies.
import assert from 'node:assert/strict'

const choices = {
  6: [0,1,2,3,4,5],
  7: [0,1,2,3,4,5,6],
  8: [0,1,3,4,6],
  9: [0,1,4,6],
  10:[0,1,4],
  11:[0,1,6]
}

// Three cuts immediately before positions i,j,k. A bit set in all
// three interval unions supplies a single placement meeting every arc.
function partitions(at){
  const n=at.length
  const left=new Int32Array(n+1), right=new Int32Array(n+1)
  for(let i=0;i<n;i++) left[i+1]=left[i]|at[i]
  for(let i=n-1;i>=0;i--) right[i]=right[i+1]|at[i]
  let count=0
  for(let i=0;i<n-2;i++){
    let first=0
    for(let j=i+1;j<n-1;j++){
      first |= at[j-1]
      let second=0
      for(let k=j+1;k<n;k++){
        second |= at[k-1]
        if(!(first & second & (right[k]|left[i]))) throw Error([at,i,j,k].join(' '))
        count++
      }
    }
  }
  assert.equal(count,n*(n-1)*(n-2)/6)
  return count
}

const masks = new Array(12).fill(0), tests=new Array(12).fill(0)
for(let x=0;x<2**17;x++){
  const ring=x.toString(2).padStart(17,'0')
  const r=ring.split('1').length-1
  if(r<7 || r>11) continue
  const at=new Int32Array(17)
  for(let placement=0;placement<r;placement++){
    let slot=0
    for(let h=0;h<17;h++){
      const j=(slot-placement+r)%r
      if(ring[h]==='1'){
        if(j<r-5 && choices[r-1].includes(j)) at[h]|=1<<placement
        slot++
      }else if(choices[r].includes(j)) at[h]|=1<<placement
    }
  }
  masks[r]++
  tests[r]+=partitions(at)
}
assert.deepEqual(masks.slice(7),[19448,24310,24310,19448,12376])
for(let r=7;r<=11;r++){
  console.log(r,'ones,',masks[r],'masks,',tests[r],'three-arc tests')
}

// The last layer uses only the twelve one holes. No zero-hole choices
// are prescribed, so their locations in the full 17-circle are immaterial.
const last=new Int32Array(12)
for(let start=0;start<12;start++){
  for(const j of choices[11]) if(j<7) last[(start+j)%12]|=1<<start
}
console.log('Twelve one holes,',partitions(last),'three-arc tests')
console.log('All cyclic partitions covered.')
