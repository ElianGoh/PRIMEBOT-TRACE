import {chromium} from 'playwright'
import fs from 'node:fs'
import {spawn} from 'node:child_process'
const b=await chromium.launch({channel:'msedge',args:['--enable-unsafe-swiftshader']})
const p=await b.newPage({viewport:{width:1440,height:900}})
p.on('pageerror',e=>console.log(e.message));p.on('console',m=>{if(m.type()==='error')console.log(m.text())})
fs.mkdirSync('tour',{recursive:true})
const sleep=t=>p.waitForTimeout(t),shot=async n=>{await sleep(420);await p.screenshot({path:'tour/'+n+'.png'})},click=t=>p.getByText(t,{exact:true}).click()
try{
await p.goto('http://127.0.0.1:5192/trace.html')
await p.waitForFunction(()=>window.traceReady,undefined,{timeout:20000})
await shot('01')
if(!process.argv.includes('quick')){
const c=await p.context().newCDPSession(p)
const proc=spawn('D:/Program Files/ffmpeg-master-latest-win64-gpl/bin/ffmpeg.exe',['-loglevel','error','-y','-f','image2pipe','-framerate','20','-vcodec','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart','tour/TRACE.mp4'],{stdio:['pipe','ignore','inherit']})
let start=Date.now(),frame=0,latest
c.on('Page.screencastFrame',e=>{latest=Buffer.from(e.data,'base64');c.send('Page.screencastFrameAck',{sessionId:e.sessionId}).catch(()=>{})})
await c.send('Page.startScreencast',{format:'jpeg',quality:88,everyNthFrame:3})
let timer=setInterval(()=>{if(latest)while(frame<Math.round((Date.now()-start)/50)&&frame<1780){proc.stdin.write(latest);frame++}},50)
try{
await sleep(3000);await p.click('#setup');await shot('02');await sleep(2200);await p.click('#apply');await click('帮我找红杯　→')
await sleep(1800);await click('跟随');await shot('03');await sleep(3300);await click('第一视角');await shot('04');await sleep(2350);await click('证据感知')
await p.waitForSelector('#ask button');await shot('05');await sleep(3100);await p.locator('#ask button').filter({hasText:'厨房'}).click()
await sleep(2000);await shot('06');await click('跟随');await sleep(3600);await click('第一视角')
await clickReady();await shot('07');await sleep(2200);await click('自由');await click('回放证据');await sleep(5000);await click('证据感知');await shot('08');await clickReady()
await sleep(2400);await click('再来一次');await click('自由');await p.click('#setup');await p.selectOption('#target','-1');await p.selectOption('#block','-1');await p.click('#apply');await click('帮我找红杯　→');await p.waitForSelector('#ask button');await click('不记得了');await clickReady();await shot('09')
console.log(await p.innerText('#title'),await p.evaluate(()=>[window.traceFPS.length,window.traceFPS.reduce((a,b)=>a+b)]))
await sleep(Math.max(1800,65000-(Date.now()-start)))
}finally{clearInterval(timer);await c.send('Page.stopScreencast');proc.stdin.end();await new Promise(res=>proc.on('close',res));console.log(frame/20)}
}
}finally{await b.close()}
async function clickReady(){await p.getByText('回放证据',{exact:true}).waitFor({timeout:40000})}
