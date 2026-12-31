import * as T from 'three'
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js'
export function build(scene,k){
const [bg,wall,oak,white,seat,accent,green,dark]=[
['#eee4d6','#f2dbbb','#b36d40','#fff1d7','#478884','#ef8844','#498354','#523d34'],
['#071929','#154365','#246485','#97e4ff','#217bb3','#00faff','#53d8cc','#11273e'],
['#321e42','#a95f73','#cb6043','#ffe2a5','#208990','#ffae24','#88b86b','#482748']][k]
scene.background=new T.Color(bg)
document.body.style.setProperty('--ink',k?'white':'#403126')
let group=new T.Group();scene.add(group)
const mats=new Map()
function mesh(g,c,x,y,z){
 if(!mats.has(c))mats.set(c,new T.MeshStandardMaterial({color:c,roughness:.72,emissive:c===accent?c:0,emissiveIntensity:k?.65:.1}))
 let m=new T.Mesh(g,mats.get(c));m.position.set(x,y,z);m.castShadow=m.receiveShadow=true;group.add(m);return m
}
let box=(x,y,z,w,h,d,c,r=.035)=>mesh(new RoundedBoxGeometry(w,h,d,2,r),c,x,y,z)
let cyl=(x,y,z,r,h,c,b=r)=>mesh(new T.CylinderGeometry(r,b,h,32),c,x,y,z)
function oval(x,y,z,a,b,d,c){let m=mesh(new T.SphereGeometry(1,20,12),c,x,y,z);m.scale.set(a,b,d);return m}
box(0,-.19,0,8.7,.35,6.6,oak,.14)
for(let i=0;i<20;i++)box(0,-.025,i*.32-3.04,8.45,.05,.315,k===1?'#174461':i%3?white:wall,.008)
box(0,1.55,-3.15,8.6,3.1,.17,wall);box(-4.2,1.55,0,.16,3.1,6.4,wall)
box(0,3.12,-3.15,8.65,.08,.21,accent);box(-4.2,3.12,0,.21,.08,6.4,accent)
for(let x of [-3.98,-1.95,.08,2.11,4.14])box(x,1.55,-3.03,.045,3.1,.05,white)
for(let j=0;j<3;j++)for(let i=0;i<2;i++)box(-4.08,1.48+i*.88,-1.3+j*.94,.08,.82,.88,k?'#66d5fc':'#b7e5e7')
box(-4,.99,-.36,.32,.12,3,oak)
for(let i=0;i<3;i++){
 let x=-2.85+i*.95
 box(x,2.15,-2.98,.79,1.04,.1,oak);box(x,2.15,-2.91,.7,.95,.05,white)
 oval(x,2.24,-2.87,.25,.26,.025,[accent,seat,green][i]);box(x,1.98,-2.84,.53,.1,.03,dark)
}
box(-2,.32,-2.32,3,.48,1.18,seat,.18);box(-2,.81,-2.78,3,1,.38,seat,.17)
for(let x of [-3.38,-.62])box(x,.63,-2.32,.32,.81,1.2,seat,.14)
for(let x of [-2.6,-1.4]){
 box(x,.59,-2.18,1.16,.23,.9,seat,.1)
 box(x,.99,-2.47,.63,.63,.25,x<-2?accent:white,.12).rotation.z=x<-2?.23:-.18
}
function table(x,z,w,d,h){
 box(x,h,z,w,.1,d,oak)
 for(let a of [-1,1])for(let b of [-1,1])cyl(x+a*(w/2-.12),h/2,z+b*(d/2-.12),.061,h,dark,.04)
}
table(2,-2.48,2.8,.97,.72);table(-3.74,1,.72,.87,.53);table(3.76,1,.72,1.35,.63)
box(3.76,.36,1,.64,.5,1.27,oak)
for(let z of [.71,1.3])box(3.42,.4,z,.04,.06,.22,white)
box(2,1.88,-2.91,2.9,.09,.35,oak)
for(let i=0;i<12;i++){let h=.27+i%4*.065;box(.8+i*.132,1.93+h/2,-2.86,.12,h,.24,[seat,white,accent,dark][i%4])}
function plant(x,y,z,s){
 cyl(x,y+.22*s,z,.28*s,.44*s,white,.2*s)
 for(let i=0;i<9;i++){
 let a=i*2.4;let leaf=oval(x+.23*s*Math.cos(a),y+(.62+i%3*.11)*s,z+.23*s*Math.sin(a),.12*s,.38*s,.065*s,i%2?green:seat)
 leaf.rotation.order='YXZ';leaf.rotation.y=-a;leaf.rotation.z=-.8
 }}
plant(.13,0,-2.4,1.43);plant(3,1.93,-2.83,.58);plant(-3.76,.59,1.23,.48);plant(3.68,0,-2.48,.96)
for(let [x,y,z,s] of [[-3.77,0,-2.55,1.22],[2.96,.78,-2.45,.54]]){
 cyl(x,y+.05,z,.24*s,.09,dark);cyl(x,y+.69*s,z,.026,1.38*s,dark);cyl(x,y+1.38*s,z,.21*s,.43*s,accent,.39*s)
}
for(let [r,c,y] of [[1.62,seat,.015],[1.51,white,.021],[1.45,seat,.027],[1.21,white,.032],[1.18,seat,.037]])cyl(0,y,0,r,.009,c).scale.z=.82
table(0,0,1.95,.88,.42)
for(let i=0;i<3;i++)box(-.39,.51+i*.065,0,.55,.064,.4,[dark,white,accent][i]).rotation.y=.14*i
plant(.49,.47,0,.52)
if(k===1){let grid=new T.GridHelper(8,32,accent,accent);grid.position.y=.05;grid.scale.z=.79;group.add(grid)}
if(k===2)for(let i=0;i<5;i++)mesh(new T.TorusGeometry(.48+i*.085,.028,8,64),i%2?accent:white,2,1.72,-3)
let cup=cyl(2,.91,-2.24,.121,.26,'#f33931',.098),handle=mesh(new T.TorusGeometry(.078,.022,8,24),'#f33931',0,0,0)
let occluder=box(2,1,-2.04,.47,.51,.09,dark)
return {group,set(t,cover){
 cup.visible=handle.visible=t>=0;occluder.visible=cover
 if(t<0)return
 cup.position.set(...[[-3.62,.72,.82],[-2,.84,-2.1],[2,.91,-2.4],[3.71,.82,1]][t])
 handle.position.copy(cup.position);handle.position.x+=.13
}}
}
