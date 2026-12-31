import fs from 'node:fs'
import {STLLoader} from 'three/addons/loaders/STLLoader.js'
import {MeshoptSimplifier as S} from 'meshoptimizer'
await S.ready
let dir='cache/t1-urdf/meshes/',out='cache/lite/'
fs.mkdirSync(out,{recursive:true})
let total=0,bytes=0
for(let f of fs.readdirSync(dir).filter(f=>/\.stl$/i.test(f))){
 let p=new STLLoader().parse(Uint8Array.from(fs.readFileSync(dir+f)).buffer).attributes.position.array
 let remap=S.generatePositionRemap(p,3)
 let [indices]=S.simplifySloppy(remap,p,3,null,Math.floor(p.length/90)*3,.08)
 let flat=new Float32Array(indices.length*3)
 indices.forEach((j,i)=>flat.set(p.subarray(j*3,j*3+3),i*3))
 total+=indices.length/3; bytes+=flat.byteLength
 fs.writeFileSync(out+f+'.bin',flat)
}
console.log(total,bytes)
