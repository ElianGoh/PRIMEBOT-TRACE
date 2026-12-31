import * as T from 'three'
import Loader from 'urdf-loader'
import {STLLoader} from 'three/addons/loaders/STLLoader.js'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js'
import {agent,world,run,sites,strategies,start} from './engine.mjs'
import {build} from './room.js'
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
scene.environment=new T.PMREMGenerator(r).fromScene(new RoomEnvironment()).texture
scene.environmentIntensity=.45
let room=build(scene,0),first=false,base=new T.Group(),loader=new Loader(),jobs=[],full=location.search.includes('full')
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
let target,cover,a,sense,active,route=[],next=0,heading=-Math.PI/2
function show(e){
 $('bars').innerHTML=e.belief.map((v,i)=>sites[i]+'　'+Math.round(v*100)+'%<i style="width:'+v*100+'%"></i>').join('')
 $('log').innerText=a.memory.map(x=>x.time+'s　'+sites[x.i]+' · '+x.result).join('\n');$('log').scrollTop=9999
}
function reset(){
 pending=null
 active=false;route=[];target=$('place').selectedIndex; if(target===4)target=-1
 cover=$('preset').selectedIndex!==0;room.set(target,cover)
 a=agent($('policy').selectedIndex);sense=world(target,cover)
 base.position.set(start[0],0,start[1]);heading=-Math.PI/2
 $('state').innerText='寻找红杯 · 上次在书桌';show(a.memory[0])
 $('go').disabled=false
 $('panel').innerText=strategies.map((s,i)=>{let v=run(i,target,cover);return s+'　'+v.meters+' m / '+v.views+' 次 '+(v.found?'✓':'未见')}).join('\n')
}
$('preset').onchange=()=>{$('place').selectedIndex=[2,1,4][$('preset').selectedIndex];reset()}
$('place').onchange=$('policy').onchange=$('reset').onclick=reset
$('art').onchange=()=>{scene.remove(room.group);room.group.traverse(o=>{o.geometry?.dispose();o.material?.dispose()});room=build(scene,$('art').selectedIndex);room.set(target,cover)}
$('look').onclick=()=>{first=!first;ctl.enabled=!first;$('look').innerText=first?'回到自由视角':'切换第一视角'}
$('go').onclick=()=>{active=true;$('go').disabled=true;next=0}
let prev=performance.now(),frames=0,last=prev,pending=null
reset()
window.samples=[]
function loop(t){
 let dt=Math.min(.12,(t-prev)/1000);prev=t
 if(!active)pending=null
 if(active&&!route.length&&t>next){
 if(pending){
 let e=a.step(sense);show(e);pending=null;next=t+650
 $('state').innerText=sites[e.i]+' · '+e.result+'　'+e.dist+' m'
 if(e.result==='看见')active=false
 }else{
 let plan=a.choose()
 if(!plan){active=false;$('state').innerText='搜索结束 · 未找到红杯'}
 else{pending=plan;route=plan.route.slice(1);$('state').innerText=strategies[$('policy').selectedIndex]+' → '+sites[plan.i]+(plan.n?' · 侧视':'')+'　'+plan.cost+' m'}
 }}
 if(route.length){
 let [x,z]=route[0],p=base.position,d=Math.hypot(x-p.x,z-p.z)
 heading=Math.atan2(z-p.z,x-p.x)
 if(d<=dt*2.6){p.set(x,0,z);route.shift();if(!route.length)next=t+400}
 else p.lerp(new T.Vector3(x,0,z),dt*2.6/d)
 }
 if(pending&&!route.length){let [x,z]=[[-3.62,.82],[-2,-2.1],[2,-2.4],[3.71,1]][pending.i];heading=Math.atan2(z-base.position.z,x-base.position.x)}
 base.rotation.y=-heading
 for(let [i,leg] of ['FL','FR','RR','RL'].entries()){
 let v=route.length?.24*Math.sin(t*.016+i*Math.PI):0
 bot.setJointValue(leg+'_HIP_PITCH_Joint',v);bot.setJointValue(leg+'_KNEE_Joint',-Math.abs(v))
 }
 eye.position.copy(base.position);eye.position.y=.76;eye.lookAt(eye.position.x+Math.cos(heading),.8,eye.position.z+Math.sin(heading))
 r.render(scene,first?eye:cam)
 if(!window.ready){r.getContext().finish();window.ready=performance.now();window.gpu=r.getContext().getParameter(r.getContext().getExtension('WEBGL_debug_renderer_info')?.UNMASKED_RENDERER_WEBGL||7937)}
 frames++;if(t-last>=1000){let fps=frames*1000/(t-last);window.samples.push(+fps.toFixed(1));$('stats').innerText='T1 '+(full?'FULL':'LITE')+'   /   '+fps.toFixed(1)+' FPS   /   '+Math.round(window.ready)+' ms';last=t;frames=0}
 requestAnimationFrame(loop)
}
requestAnimationFrame(loop)
