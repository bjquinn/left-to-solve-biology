// Exhaustive construction on length-28 binary masks, followed by a length-29 edge check.
import {readFileSync, writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
const read=name=>JSON.parse(readFileSync(new URL(name,import.meta.url),'utf8'))
const direct=read('direct29.json'),ties=read('tie29-relative-prefix.json')
const extra=read('large29.json')
const filter=268435455
const M=1<<28,F=new Uint8Array(M)
const S=new Int32Array(30),Z=new Int32Array(30),L=new Int32Array(30)
const five=[0,0,0,0,0,1,0,0,-3,-2,-1,-2,1,-1,-1,3,-1,0,0,-2]
const four=[0,0,0,0,-1,0,0,1,0,0,1,0,0,3]
let invalid=0, missing=0, a1=0,a2=0,a3=0
function mark(u,fst,count,b){
  const J=[]
  let mask=0,positions=0
  for(let h=0;h<count;h++){
    if(L[h]===2){
      positions|=1<<S[h]
      let j=0
      while(j<3&&h>j&&L[h-j-1]===1)j++
      if(j===b){
        const x=S[h]
        if(x>=14&&Z[x-13]===2)mask|=1<<J.length
        J.push(x)
      }
    }
  }
  if(J.length<2)throw Error('tie list')
  if(b===3){
    a3++
    const k=ties[J.slice(1).map((x,t)=>x-J[t]).join(',')]
    const x=J[k]
    if(x===undefined)throw Error('ties '+J)
    return x%14+Number(x>=14&&Z[x-13]===2)
  }
  const key=[u&1,mask,fst]
  if(b===1)a1++
  else {a2++;key.push(positions&filter)}
  const y=(b===1?direct:extra)[key.concat(J).join(',')]
  if(y===undefined){if(++missing<5)console.error('missing',u,key,J,b);return 0}
  return y
}
function visit(i,H,t,m,rank,q,last,win,height,peak,k){
  for(let l=1;l<=28-i;l++){
    const next=i+l,u=(H<<l)+((1<<(l-1))-1)
    S[t]=i;Z[i]=l;L[t]=l
    let mm=m,rr=rank,qq=q,aa=last,xx=win,hh=height,pp=peak,kk=k
    if(l>=m){
      let b=0,v=1
      if(l<=14){
        for(let j=t-1;j>=0;j--){
          let c=L[j]
          if(c>=l)break
          if(c+b>(l===2?3:l)&&!(l===3&&b===2&&c===2))break
          b+=c
          v=(v<<c)+((1<<(c-1))-1)
        }
        if(l===3){
          // After a two-letter list an additional C may distinguish ties.
          if(v===17)v=5
          else if(v===5)v=6
          else if(v===21)v=7
        }
      }
      if(l>m||v>rank){
        mm=l;rr=v;qq=l+b;aa=xx=i;hh=pp=0;kk=1
      }else if(v===rank){
        kk++;aa=i
        const d=i-last
        hh+=q===4?(four[d]||0):q===5?(five[d]||0):q===6?(d===6||d===7?1:-1):q===7?(d===7||d===11?1:-1):Number(d>q)
        if(hh>pp){pp=hh;xx=i}
      }
    }
    if(next<28)visit(next,u,t+1,mm,rr,qq,aa,xx,hh,pp,kk)
    else{
      let y=xx%14
      if(mm===2&&qq>=3&&kk>1)y=mark(u,S[0],t+1,qq-2)
      else if(xx>=14){
        let best=0,off=0
        for(let r=0;r<mm;r++){
          const c=Z[xx-14+r]
          if(c>r&&c>best){best=c;off=r}
        }
        y+=off
      }
      if(y<0||y>13)invalid++
      F[u]=y
    }
    Z[i]=0
  }
}
const start=Date.now()
for(let i=27;i>=0;i--)visit(i,(1<<i)-1,0,0,0,0,0,0,0,0,0)
console.log({ms:Date.now()-start,invalid,missing,a1,a2,a3,left:F[(1<<27)-1],right:F[M-2],sha256:createHash('sha256').update(F).digest('hex')})

let charges=0,falls=0
for(let i=0;i<M;i++){
  const j=(2*i)&(M-1),a=F[i]-1
  if(F[j]<a){if(falls++<5)console.log('fall',2*i,a+1,F[j])}
  if(F[j+1]<a){if(falls++<5)console.log('fall',2*i+1,a+1,F[j+1])}
  charges+=Number(F[j]!==a)+Number(F[j+1]!==a)
}
console.log({ms:Date.now()-start,falls,charges,target:2+3*(2**29-2)/29})
if(invalid||missing||falls||charges!==55538372||F[(1<<27)-1]!==0||F[M-2]!==13)throw Error('verification failed')
if(createHash('sha256').update(F).digest('hex')!=='6fe774d5d83e587734fceae42b587c8945fdc59a0fded8b35fc193153e202dda')throw Error('different table')
writeFileSync('selected29.bin',F)
