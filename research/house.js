import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {HDRLoader} from 'three/addons/loaders/HDRLoader.js'
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js'
import {spots} from './case.mjs'
export async function house(s){
const files=import.meta.glob('./art/*.glb',{query:'?url',import:'default',eager:true})
let lib={},gl=new GLTFLoader()
await Promise.all(Object.entries(files).map(async ([path,url])=>{
 let g=(await gl.loadAsync(url)).scene
 lib[path.split('/').pop().slice(0,-4)]=g
 g.traverse(o=>{if(o.isMesh){o.castShadow=o.receiveShadow=true
 let m=o.material;m.roughness=.78
 if(/wood/i.test(m.name))m.color.set(/dark/i.test(m.name)?'#694834':'#ae7650')
 if(/plant/i.test(m.name))m.color.set('#509864')
 }})
}))
let env=await new HDRLoader().loadAsync('/art/studio.hdr');env.mapping=T.EquirectangularReflectionMapping;s.environment=env;s.environmentIntensity=.53
function put(n,x,z,w,y=0,a=0,tint){
 let g=lib[n].clone(),b=new T.Box3().setFromObject(g),c=b.getCenter(new T.Vector3()),k=w/(b.max.x-b.min.x)
 let pivot=new T.Group();g.position.set(-c.x*k,-b.min.y*k,-c.z*k);g.scale.setScalar(k);pivot.add(g);pivot.position.set(x,y,z);pivot.rotation.y=a;s.add(pivot)
 if(tint)g.traverse(o=>{if(o.isMesh){o.material=o.material.clone();o.material.color.set(tint)}})
 return pivot
}
let wood='#684331',ivory='#fff0d5',gold='#edb660'
function make(g,c,x,y,z){let m=new T.Mesh(g,new T.MeshStandardMaterial({color:c,roughness:.72}));m.position.set(x,y,z);m.castShadow=m.receiveShadow=true;s.add(m);return m}
function box(x,y,z,w,h,d,c,r=.025){return make(new RoundedBoxGeometry(w,h,d,2,r),c,x,y,z)}
function disk(x,y,z,r,c){let m=make(new T.CircleGeometry(r,64),c,x,y,z);return m}
box(0,-.24,-.25,12,.45,7.5,wood,.12)
for(let i=0;i<28;i++)box(0,-.045,-3.85+i*.263,11.87,.09,.26,['#cc985f','#cf9e73','#d9ab80','#c18b60'][i%4],.009)
box(0,1.7,-3.86,12,3.4,.18,ivory);box(-5.9,1.7,-.25,.17,3.4,7.35,ivory)
for(let y of [.12,3.4]){box(0,y,-3.8,12,.18,.26,wood);box(-5.86,y,-.24,.25,.18,7.45,wood)}
for(let x of [-2.48,2.48]){
 box(x,1.61,-2.63,.16,3.22,2.46,x<0?'#e8bd88':'#92b5a2')
 box(x,3.22,-2.63,.21,.13,2.55,wood);box(x,1.6,-1.4,.2,3.22,.16,wood)
}
for(let [x,h,z] of [[-4.1,2,-3.73],[-.15,2.07,-3.73]]){
 let d=disk(x,h,z,.84,'#ffdc89');d.material.emissive.set('#ffa234');d.material.emissiveIntensity=.78
 make(new T.TorusGeometry(.84,.075,10,64),wood,x,h,z+.025)
 box(x,h,z+.05,1.63,.062,.07,wood);box(x,h,z+.05,.06,1.66,.07,wood)
}
for(let i=0;i<3;i++){
 let z=-1.4+i*1.56
 box(-5.76,2,z,.095,1.14,1.03,wood);box(-5.69,2,z,.05,1,.9,ivory)
 let d=disk(-5.64,2,z,.32,['#df7543','#4a897b',gold][i]);d.rotation.y=Math.PI/2
}
function rug(x,z,r,c){
 for(let [i,f] of [1,.95,.91,.78,.76].entries()){let d=disk(x,.009+i*.003,z,r*f,i%2?ivory:c);d.rotation.x=-Math.PI/2;d.scale.y=.76;d.castShadow=false}
}
rug(-.2,-.52,2.12,'#547e7e');rug(-4,-.84,1.31,'#c56a49');rug(4,-.73,1.24,'#87a888')
put('desk',-4,-2.88,1.6);put('laptop',-4.42,-2.93,.58,.83);put('lampRoundTable',-3.46,-2.98,.33,.83)
put('chairDesk',-4.89,-1.83,.7,0,-2.6)
for(let x of [-5.24,-2.98]){
 put('bookcaseOpen',x,-3.29,.87)
 for(let j=0;j<4;j++)for(let i=0;i<2;i++)put('books',x-.2+i*.39,-3.23,.34,.13+j*.445,0,i%2?'#cf7650':'#507e72')
 put('plantSmall2',x,-3.27,.29,1.92)
}
put('loungeSofa',-.34,-2.66,2.54,0,0,'#769cb5')
put('bear',.28,-2.42,.51,.49)
for(let x of [-1.16,-.65])put('pillowBlue',x,-2.53,.53,.55,.18,'#ffe6a8')
put('lampRoundFloor',-1.94,-2.59,.42)
put('loungeChair',-1.88,.34,.9,0,-1.88,'#d38b50')
put('tableCoffee',-.49,-.69,1.34);put('books',-.11,-.72,.31,.47)
put('sideTableDrawers',1.54,-1.88,1.12)
put('radio',1.19,-1.87,.34,.81)
for(let i=0;i<5;i++)put(['kitchenFridge','kitchenSink','kitchenCabinetDrawer','kitchenStove','kitchenCabinet'][i],2.93+i*.65,-3.12,.65)
for(let i=0;i<4;i++)put(i===2?'hoodModern':'kitchenCabinetUpper',3.58+i*.65,-3.46,.65,1.81)
put('kitchenCoffeeMachine',5.52,-3.04,.36,.69);put('toaster',4.62,-3.08,.29,.69)
put('tableRound',5.27,.39,1.04);put('chairCushion',5.14,1.21,.43,0,-1.9);put('plantSmall1',5.27,.39,.23,.56)
for(let [x,z] of [[-5.34,2.56],[-2.09,-1.37],[2.12,-2.95],[5.52,2.8],[-5.38,-.29]])put('pottedPlant',x,z,.48)
for(let x of [-1.77,1.62]){
 box(x,2.21,-3.55,1.11,.08,.4,wood);put('plantSmall3',x-.27,-3.55,.23,2.26);put('books',x+.15,-3.54,.38,2.26)
}
for(let i=0;i<3;i++){
 let x=-4+i*4
 let l=new T.PointLight('#ffc37a',4,4);l.position.set(x,2.3,-2);s.add(l)
}
let cup=make(new T.CylinderGeometry(.119,.095,.25,40), '#ed2619',0,0,0)
let rim=make(new T.TorusGeometry(.12,.012,10,36),'#ff5844',0,0,0);rim.rotation.x=Math.PI/2
let handle=make(new T.TorusGeometry(.075,.021,10,28),'#e92514',0,0,0)
let cover=put('cardboardBoxClosed',0,0,.46)
return (t,b)=>{for(let o of [cup,rim,handle])o.visible=t>=0
 if(t>=0){let [x,y,z]=spots[t];cup.position.set(x,y+.13,z);rim.position.set(x,y+.26,z);handle.position.set(x+.13,y+.13,z)}
 cover.visible=b>=0;if(b>=0){let [x,y,z]=spots[b];cover.position.set(x,y,z+.33)}
}
}
