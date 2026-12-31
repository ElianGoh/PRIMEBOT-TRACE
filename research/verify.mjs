import {chromium} from 'playwright'
import assert from 'node:assert/strict'
const b=await chromium.launch({channel:'msedge'})
try{
const p=await b.newPage({viewport:{width:1440,height:900}})
let errors=[]
p.on('pageerror',e=>errors.push(e.message))
p.on('response',r=>{if(!r.ok()&&r.status()!==304)errors.push(r.url())})
await p.goto('http://127.0.0.1:5192/trace.html')
await p.waitForFunction(()=>window.traceReady)
console.log('ready',await p.evaluate(()=>performance.now()))
await p.click('#setup')
await p.selectOption('#target','0')
await p.selectOption('#block','-1')
await p.click('#apply')
await p.locator('#actions button').first().click()
console.log('fps',await p.evaluate(()=>new Promise(resolve=>{let t=performance.now(),n=0;requestAnimationFrame(function tick(now){n++;if(now-t>4000)resolve(n*1000/(now-t));else requestAnimationFrame(tick)})})))
await p.getByText('回放证据',{exact:true}).waitFor()
assert.match(await p.innerText('#title'),/书房/)
assert.deepEqual(errors,[])
console.log('OK')
}finally{await b.close()}
