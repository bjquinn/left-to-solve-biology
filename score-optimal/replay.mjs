// Replay all four parameter pairs in a writable copy of this folder.
import {execFileSync} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
const folder=fileURLToPath(new URL('.',import.meta.url))
const expected=JSON.parse(readFileSync(new URL('expected.json',import.meta.url),'utf8'))
for(const row of expected){
  const {w,k}=row
  const seed=w===14?'../length-29/selected29.bin':'../seed-'+w+'-'+k+'.bin'
  const run=script=>{
    const output=execFileSync(process.execPath,[script+'.mjs',String(w),String(k),seed],{cwd:folder,encoding:'utf8'})
    const j=JSON.parse(output);console.log(script,output.trim());return j
  }
  const pair=run('pairs')
  const a=run('entries')
  assert.deepEqual(a,row)
  const b=run('automaton')
  for(const [key,v] of Object.entries(b))assert.equal(v,row[key])
  const c=run('pack')
  assert.equal(pair.sha256,c.verified)
}
console.log('All four pairs passed both counts and lossless reconstruction.')
