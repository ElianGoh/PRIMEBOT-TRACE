import {detective,sensor} from './case.mjs'
import fs from 'node:fs'
import assert from 'node:assert/strict'
let seed=30217
function rand(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
const rows=[]
for(let n=0;n<500;n++){
 let target=Math.floor(rand()*5)-1,cover=Math.floor(rand()*5)-1,age=Math.floor(rand()*120),noise=Array.from({length:4},()=>[rand(),rand()])
 for(let v of [1,2]){
 let a=detective(v,age),s=sensor(target,cover,noise),answer=-1,dist=0,views=0,asks=0
 while(true){let p=a.plan();if(p.end)break
 if(p.ask){asks++;a.hint(-1);continue}
 let e=a.observe(p,s);views++;dist+=p.cost;if(e.found)answer=p.i;assert(views<=8)}
 rows.push({n,v,target,cover,age,noise:noise.flat().join('|'),answer,success:+(answer===target),dist,views,falsePositive:+(answer>=0&&answer!==target),asks})
 }}
fs.writeFileSync('trials.csv',[Object.keys(rows[0]),...rows.map(Object.values)].join('\n'))
for(let v of [1,2]){let r=rows.filter(x=>x.v===v);console.log(v,['success','dist','views','falsePositive','asks'].map(k=>r.reduce((s,x)=>s+x[k],0)),r.filter(x=>x.target>=0&&x.success).length,r.filter(x=>x.target>=0).length)}
for(let t of [-1,0,1,2,3])for(let c of [-1,0,1,2,3]){
 let a=detective(),e;assert.equal(a.plan().i,0)
 while(true){let p=a.plan();if(p.end)break;if(p.ask)a.hint(3);else e=a.observe(p,sensor(t,c))}
 assert.equal(e.found?e.i:-1,t)
}
