// Length 27 on digits 0,1,2,3.
import {readFileSync} from 'node:fs'
const direct=JSON.parse(readFileSync(new URL('direct27.json',import.meta.url),'utf8'))
const ties=JSON.parse(readFileSync(new URL('tie27-relative-prefix.json',import.meta.url),'utf8'))
function cmp(x,y) {
  return x.length-y.length || (x>y)-(x<y)
}
function rank(b,least){
  if(b.length<2)return b.length
  if(b.length===2)return b[1]===least?3:5
  if(b[2]!==least)return 2
  return b[1]===least?4:6
}
function comparePair(x,y) {
  if (x.a===y.a && x.a.length===2) {
    const b=rank(x.b,x.a[0]), c=rank(y.b,y.a[0])
    return (b>c)-(b<c)
  }
  return cmp(x.a,y.a)||cmp(x.b,y.b)
}
const four={4:1,5:-27,6:1,7:-27,8:1,9:-27,10:1,11:-27,12:1,13:-1,14:1,15:-1,16:1,17:-1,19:-1}

const otherFive={5:1,7:-27,8:1,9:-1,10:1,12:-1,14:-1,15:1,17:-1}
export function weight(d,key,n,last){
  const q=key.a.length+key.b.length
  if(q===4)return four[d]??0
  if(q===5 && key.a.length===2)return 0
  if(q===5)return otherFive[d]??0
  return Number(d>q)
}
// The actual selector receives only the window after the hole.
export function choose27(u) {
  if (u.length!==26) throw Error('expected 26 visible symbols')
  const n = u.length+1, w = u.length/2
  let least = u[0], R = []
  for (let i=0; i<u.length; ++i) {
    if (u[i]<least) { least=u[i]; R=[] }
    if (u[i]===least) R.push({i})
  }
  let win, last, height=0, best=0
  for (let j=0; j<R.length; ++j) {
    const p = R[j]
    p.a = u.slice(p.i, R[j+1]?.i)
    p.b = ''
    for (let k=j-1; k>=0; --k) {
      const a = R[k].a
      if (cmp(a,p.a)>=0 || p.b.length+a.length>(p.a.length===2 ? 3 : p.a.length)) break
      p.b += a
    }
    const rel = win ? comparePair(p,win) : 1
    if (rel>0) {
      win=last=p
      height=best=0
    } else if (rel===0) {
      height += weight(p.i-last.i,p,n,last)
      last=p
      if (height>best) { best=height; win=p }
    }
  }
  if (win.a.length===2 && win.b.length===1) {
    const J=R.filter(p=>p.a===win.a && p.b.length===1).map(p=>p.i)
    if (J.length>=2) {
      let mask=0
      for (let t=0;t<J.length;t++) {
        const x=J[t]
        if (x>=w && u[x-12]===least && u[x-11]!==least) mask|=1<<t
      }
      const y=direct[[Number(u[25]!==least),mask,R[0].i,...J].join(',')]
      if (!Number.isInteger(y)) throw Error('missing key for '+u+' '+[mask,R[0].i,...J])
      return y
    }
  }
  if (win.a.length===2 && win.b.length===3) {
    const P=R.filter(p=>comparePair(p,win)===0)
    const name=P.slice(1).map((p,i)=>p.i-P[i].i).join(',')
    const j=ties[name]
    if(!Number.isInteger(j)||j<0||j>=P.length) throw Error('missing tie '+name)
    win=P[j]
  }
  let delta=0, top=''
  if (n-1-win.i<=w) for (const p of R) {
    const z = n-win.i+p.i-1-w
    if (p.i<win.i && z>=0 && z<p.a.length && cmp(p.a,top)>0) {
      top=p.a
      delta=z
    }
  }
  return win.i%w + delta
}
