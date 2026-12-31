import {run,points,world,agent} from './engine.mjs'
import assert from 'node:assert/strict'
for(let t of [2,1,-1,0,3])for(let s of [0,1,2]){
 let r=run(s,t,t!==2)
 assert.equal(r.found,t!==-1)
 assert.deepEqual(r,run(s,t,t!==2))
 console.log(t,s,r.meters,r.views,r.found)
}
assert.equal(run(2,2,true).events[1].result,'遮挡')
assert.equal(run(2,2,true).events[1].belief[2],.52)
assert.equal(run(2,2,true,[points[2]]).found,true)
assert.equal(run(2,2,true,[points[2],[1,-1]]).found,false)
assert.throws(()=>world(1,true)([0,2],1))
for(let t of [0,1,2,3,-1])assert.equal(agent(2).step(world(t,false)).i,2)
