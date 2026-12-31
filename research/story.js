import * as T from 'three'
import Loader from 'urdf-loader'
import {STLLoader} from 'three/addons/loaders/STLLoader.js'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js'
import {agent,world,run,sites,strategies,start} from './engine.mjs'
import {house} from './house.js'
const $=id=>document.getElementById(id),scene=new T.Scene(),r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
document.body.append(r.domElement)
r.toneMapping=T.ACESFilmicToneMapping
r.toneMappingExposure=.82
r.shadowMap.enabled=true;r.shadowMap.type=T.PCFShadowMap
let cam=new T.PerspectiveCamera(39,1,.03,70),eye=new T.PerspectiveCamera(76,1,.03,50),ctl=new OrbitControls(cam,r.domElement)
cam.position.set(5.6,7.8,10.9);ctl.target.set(.3,.75,0);ctl.maxPolarAngle=1.52;ctl.update()
onresize=()=>{r.setSize(innerWidth,innerHeight);for(let c of [cam,eye]){c.aspect=innerWidth/innerHeight;c.updateProjectionMatrix()}}
onresize()
let sun=new T.DirectionalLight(0xffecd2,2.3);sun.position.set(3,8,4);sun.castShadow=true;Object.assign(sun.shadow.camera,{left:-7,right:7,top:7,bottom:-7});sun.shadow.mapSize.set(1024,1024);sun.shadow.normalBias=.025
scene.add(sun,new T.HemisphereLight(0xfffaff,0xffccaa,1.2))
let room=await house(scene),first=false,base=new T.Group(),loader=new Loader(),jobs=[],full=location.search.includes('full')
scene.add(base)
loader.loadMeshCb=(file,m,mat,done)=>{
 let f=file.split('/').pop()
 jobs.push((async()=>{
 let res=await fetch(full?'/cache/t1-urdf/meshes/'+f:'/cache/lite/'+f+'.bin')
 if(!res.ok)throw Error(f)
 let data=await res.arrayBuffer()
 let g=full?new STLLoader().parse(data):new T.BufferGeometry().setAttribute('position',new T.BufferAttribute(new Float32Array(data),3))
 g.computeVertexNormals()
 let obj=new T.Mesh(g,new T.MeshStandardMaterial({color:/roll|foot/i.test(f)?0x233745:0xeaf1f3,metalness:.32,roughness:.4}));obj.castShadow=true;done(obj)
 })())
}
let bot=loader.parse(await (await fetch('/cache/t1-urdf/urdf/T1-V2.urdf')).text())
await Promise.all(jobs)
bot.rotation.x=-Math.PI/2;bot.position.y=-new T.Box3().setFromObject(bot).min.y+.015;base.add(bot)
let ring=new T.Mesh(new T.RingGeometry(.49,.508,64),new T.MeshBasicMaterial({color:0xff9c24,side:T.DoubleSide}));ring.rotation.x=-Math.PI/2;ring.position.y=.055;base.add(ring)

import {detective,names,spots,origin,sensor} from './case.mjs'
scene.background=new T.Color('#eadbc7')
sun.position.set(3,8,5);sun.intensity=1.95;sun.shadow.radius=5;sun.shadow.mapSize.set(2048,2048)
let mode=0,serial=0,heading=-Math.PI/2,move=null,mood='等待',a,save=[],shown=[],target=3,block=0,live=false
let audio
function ping(f){if(!audio)return;let o=audio.createOscillator(),g=audio.createGain();o.frequency.value=f;o.connect(g);g.connect(audio.destination);g.gain.value=.05;g.gain.exponentialRampToValueAtTime(.0001,audio.currentTime+.38);o.start();o.stop(audio.currentTime+.4)}
function view(i){
 mode=i;ctl.enabled=i===0||i===3
 cam.position.set(5.2,10.9,15.35);ctl.target.set(0,.64,-.28);ctl.update()
 document.querySelectorAll('nav button').forEach((b,j)=>b.classList.toggle('active',i===j))
 $('tags').hidden=i!==3
}
document.querySelectorAll('nav button').forEach((b,i)=>b.onclick=()=>view(i))
view(0)
for(let id of ['target','block']){for(let [i,n] of names.entries())$(id).add(new Option(n,i));$(id).add(new Option(id==='target'?'不在家里':'无遮挡',-1))}
function button(text,fn,id='actions'){let b=document.createElement('button');b.textContent=text;b.onclick=fn;if(!$(id).children.length)b.className='primary';$(id).append(b)}
function say(m,t,s){mood=m;$('phase').innerText='T1　/　模拟 · '+m;$('title').innerText=t;$('say').innerText=s}
function log(){
 $('log').innerText=shown.map(e=>Math.round(e.time)+'s　'+e.text+(e.q?' · '+Math.round(e.q*100)+'%':'')).join('\n')
 $('tags').innerHTML=names.map((n,i)=>'<span>'+n+'　'+Math.round(shown.at(-1).w[i]*100)+'%</span>').join('')
}
function reset(){
 serial++;live=false;move=null;heading=-Math.PI/2;room(target,block);base.position.set(0,0,2)
 $('edit').hidden=$('notes').hidden=true;$('ask').replaceChildren();$('actions').replaceChildren()
 say('好奇','消失的红杯','我记得它在书房。要我再去看一眼吗？')
 a=detective();shown=[a.history[0]];log()
 button('帮我找红杯　→',()=>{audio??=new AudioContext();play(false)})
}
$('setup').onclick=()=>{reset();$('target').value=target;$('block').value=block;$('edit').hidden=false;$('actions').replaceChildren()}
$('apply').onclick=()=>{target=+$('target').value;block=+$('block').value;reset()}
function play(replay){
 reset();live=true;let id=serial,read=sensor(target,block),index=1
 $('actions').replaceChildren();button('重新布置',$('setup').onclick)
 $('notes').hidden=false
 const after=(ms,fn)=>setTimeout(()=>{if(serial===id)fn()},ms)
 function step(){
 let p=replay?save[index++]:a.plan()
 if(!p||p.end){
 live=false;let last=shown.at(-1),found=last.found
 if(!replay)save=shown.slice()
 let checked=[...new Set(shown.filter(e=>e.route).map(e=>names[e.i].split(' · ')[0]))]
 say(found?'找到啦':'搜索结束',found?'红杯在'+names[last.i]:'没有找到红杯',checked.join('、')+' · 共走了 '+last.dist.toFixed(1)+' 米')
 $('actions').replaceChildren();button('回放证据',()=>play(true));button('再来一次',reset);ping(found?880:240);return
 }
 if(p.ask||p.source==='用户'){
 if(replay){shown.push(p);log();say('回放','收到你的回答',p.text);after(1300,step);return}
 say('求助','下一站有点难选','你最后在哪儿用过杯子？');ping(520)
 function reply(i){a.hint(i);shown=a.history.slice();log();$('ask').replaceChildren();step()}
 names.forEach((n,i)=>{if(shown.at(-1).w[i])button(n,()=>reply(i),'ask')})
 button('不记得了',()=>reply(-1),'ask');return
 }
 let [x,,z]=spots[p.i]
 say(replay?'回放':'搜索',names[p.i],(p.side?'换个角度，绕开遮挡或复核疑点':'位置权重 '+Math.round(shown.at(-1).w[p.i]*100)+'%')+' · '+p.cost.toFixed(1)+' 米')
 move={route:[...p.route],finish(){
 heading=Math.atan2(z-p.at[1],x-p.at[0]);say('环顾',names[p.i],'让我仔细看看这里…')
 after(850,()=>{
 let e=replay?p:a.observe(p,read);shown.push(e);log();ping(e.found?740:390)
 say(e.found?'发现':e.label==='遮挡'?'疑点':'思考',e.text,e.found?'位置已确认，正在整理足迹。':e.label==='遮挡'?'看不见，不能算作空位。':'重新计算剩余区域的可能性。')
 after(1350,step)
 })
 }}
 }
 say(replay?'回放':'回忆','上次在书房见过','4 分钟前 · 先去核对旧记忆');after(1200,step)
}
reset()
let last=performance.now();window.traceFPS=[]
function draw(t){
 let dt=Math.min(.1,(t-last)/1000);last=t
 if(dt>0)window.traceFPS.push(dt)
 if(move){
 let [x,z]=move.route[0],p=base.position,d=Math.hypot(x-p.x,z-p.z)
 if(d>.01)heading=Math.atan2(z-p.z,x-p.x)
 if(d<=dt*1.65){p.set(x,0,z);move.route.shift();if(!move.route.length){let m=move;move=null;m.finish()}}
 else p.lerp(new T.Vector3(x,0,z),dt*1.65/d)
 }
 let scan=mood==='环顾'||mood==='求助',angle=heading+(move?0:Math.sin(t*.003)*(scan?.24:.045))
 base.rotation.y=-angle
 bot.rotation.z=move?0:Math.sin(t*.004)*(mood==='疑点'?.11:.022)
 base.position.y=mood==='找到啦'?.048*Math.abs(Math.sin(t*.007)):0
 for(let [i,l] of ['FL','FR','RR','RL'].entries()){
 let v=move?.22*Math.sin(t*.015+i*Math.PI):.03*Math.sin(t*.004+i)
 bot.setJointValue(l+'_HIP_PITCH_Joint',v);bot.setJointValue(l+'_KNEE_Joint',-Math.abs(v))
 }
 ring.material.color.set(mode===3?'#00faff':mood==='找到啦'?'#4fffab':'#ffad35')
 ring.scale.setScalar(1+.065*Math.sin(t*.006))
 let p=base.position,dir=new T.Vector3(Math.cos(angle),0,Math.sin(angle))
 if(mode===1){cam.position.lerp(new T.Vector3(p.x+1.45,3.3,p.z+4.1),1-Math.exp(-dt*6));cam.lookAt(p.x,.72,p.z-.55)}
 eye.position.copy(p);eye.position.y=.78;eye.lookAt(dir.add(eye.position))
 if(mode===3)Array.from($('tags').children).forEach((el,i)=>{let q=new T.Vector3(...spots[i]);q.y+=.7;q.project(cam);el.style.left=(q.x+1)*50+'%';el.style.top=(1-q.y)*50+'%'})
 r.render(scene,mode===2?eye:cam);window.traceReady=true;requestAnimationFrame(draw)
}
requestAnimationFrame(draw)
