import {choose27} from './rule27c.mjs'
// Exhaustive supplementary check over representatives with no adjacent
// nonminimum symbols. Digits 1 and 2 represent smaller and maximal markers.
// Uses integer token codes, independently of the string implementation.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const load=name=>JSON.parse(readFileSync(new URL(name,import.meta.url),'utf8'))
const direct=load('direct27.json'),ties=load('tie27-relative-prefix.json')
const four=new Int16Array(27)
for(let i=4;i<=19;i++)four[i]=i%2?(i<13?-27:-1):1
four[18]=0
const count=27
const U=new Uint8Array(54)
const tokens=new Uint8Array(26), J=new Uint8Array(13)
const tiekeys=new Map()
for(const [s,v] of Object.entries(ties)){
 let z=0
 if(s)for(const a of s.split(',')) z=32*z+Number(a)
 tiekeys.set(z,v)
}
const masks=new Map()
for(const [s,v] of Object.entries(direct)){
 let a=s.split(',').map(Number)
 if(a[2]>1)continue // impossible when nonminimum letters are isolated
 let z=4*a[1]+2*a[0]+a[2]
 for(let j=3;j<a.length;j++) z=32*z+a[j]
 let k=a.length
 if(!masks.has(k))masks.set(k,new Map())
 let D=masks.get(k)
 if(D.has(z))throw Error(s)
 D.set(z,v)
}
function sample(start){
 // The initial skipped prefix, if any, consists of one nonminimum.
 const first=U[start]?1:0
 let hi=0
 for(let i=first;i<26;){
    const val=i===25?0:U[start+i+1]
    tokens[i]=val
    if(val>hi)hi=val
    i+=1+(val>0)
 }
 if(!hi)return first
 let prev=3,older=3,third=3,r=-1,m=0
 for(let i=first;i<26;){
    const v=tokens[i]
    if(v===hi){
       let b=0
       if(prev<hi){
          if(prev>0)b=older===0?6:5
          else if(older>=hi)b=1
          else if(older>0)b=2
          else b=third===0?4:3
       }
       if(b>r){r=b;m=0}
       if(b===r)J[m++]=i
    }
    third=older;older=prev;prev=v
    i+=1+(v>0)
 }
 const bit=x=>x>=13&&U[start+x-12]===0&&U[start+x-11]!==0?1:0
 let winner=0
 if(m>1&&r===1){
    let F=0
    for(let i=0;i<m;i++)F|=bit(J[i])<<i
    let z=4*F+2*Number(U[start+25]!==0)+first
    for(let i=0;i<m;i++)z=32*z+J[i]
    return masks.get(m+3).get(z)
 }
 if(m>1&&(r===2||r===4||r===6)){
    let z=0
    for(let i=1;i<m;i++)z=32*z+J[i]-J[i-1]
    winner=tiekeys.get(z)
 }else if(m>1){
    let h=0,b=0
    for(let i=1;i<m;i++){
       const d=J[i]-J[i-1]
       h+=r===0?Number(d>2):four[d]
       if(h>b){b=h;winner=i}
    }
 }
 let x=J[winner]
 return x%13+bit(x)
}
const a=new Uint8Array(28)
let cycles=0,words=0,charges=0
function test(p){
 for(let i=0;i<27;i++)U[i]=U[i+27]=a[i+1]
 let f=sample(0),last=f,cost=0
 for(let j=1;j<=p;j++){
    const x=j===p?f:sample(j)
    if(!(x>=0&&x<=12&&last<=x+1))throw Error([Array.from(U.slice(0,27)).join(''),j,last,x])
    cost+=Number(last!==x+1)
    last=x
 }
 if(cost!==Math.ceil(p/13)){
    const s=Array.from(U).join('')
    console.log(s.slice(0,27),Array.from({length:p},(_,i)=>sample(i)),Array.from({length:p},(_,i)=>choose27(s.slice(i,i+26))))
 }
 if(cost!==Math.ceil(p/13))throw Error([Array.from(U.slice(0,27)).join(''),p,cost])
 cycles++;words+=p;charges+=cost
}
function gen(i,p){
 if(i>count){
    if(count%p===0&&a[1]===0)test(p)
    return
 }
 const stop=a[i-1]===0?3:1,first=a[i-p]
 if(first>=stop)return
 a[i]=first;gen(i+1,p)
 for(let j=first+1;j<stop;j++){a[i]=j;gen(i+1,i)}
}
gen(1,1)
const total=p=>2**p+(-1)**p
const expected=(total(27)+2*total(9)+6*total(3)+18*total(1))/27
assert.equal(cycles,expected)
assert.equal(words,total(27))
console.log({cycles,words,charges})
