import {chromium} from 'playwright'
import fs from 'node:fs'
import {execFileSync} from 'node:child_process'
fs.mkdirSync('shots',{recursive:true})
for(let mode of ['lite','full']){
const b=await chromium.launch({channel:'msedge',headless:true,args:['--enable-unsafe-swiftshader']})
try{
let p=await b.newPage({viewport:{width:1440,height:900}})
p.on('pageerror',e=>console.log(e.message));p.on('console',e=>{if(e.type()==='error')console.log(e.text())})
await p.goto('http://127.0.0.1:5192/?'+mode)
await p.waitForFunction(()=>window.ready,undefined,{timeout:45000})
let pid=(await (await b.newBrowserCDPSession()).send('SystemInfo.getProcessInfo')).processInfo.find(x=>x.type==='GPU')?.id
function mem(){return execFileSync('powershell.exe',['-NoProfile','-Command',"(Get-CimInstance Win32_PerfFormattedData_GPUPerformanceCounters_GPUProcessMemory | Where-Object Name -like 'pid_"+pid+"_*' | Measure-Object DedicatedUsage,SharedUsage -Sum | Select-Object Property,Sum | ConvertTo-Json -Compress)"],{encoding:'utf8'}).trim()}
await p.waitForTimeout(2500)
await p.screenshot({path:'shots/'+mode+'.png'})
await p.click('#go')
await p.waitForFunction(()=>document.querySelector('#state').innerText.includes('看见'))
await p.waitForTimeout(1000)
console.log(mode,pid,await p.evaluate(()=>[window.ready,window.samples,window.gpu,document.querySelector('#state').innerText]),mem())
if(mode==='lite'){
 await p.click('#reset')
 for(let i of [1,2,0]){await p.selectOption('#art',{index:i});await p.waitForTimeout(450);await p.screenshot({path:'shots/style'+i+'.png'})}
 await p.click('#look');await p.screenshot({path:'shots/eye.png'});await p.click('#look')
 for(let i of [1,2]){await p.selectOption('#preset',{index:i});await p.click('#go');await p.waitForFunction(()=>/看见|未找到/.test(document.querySelector('#state').innerText),undefined,{timeout:60000});console.log(await p.innerText('#log'))}
}
}finally{await b.close()}
}
