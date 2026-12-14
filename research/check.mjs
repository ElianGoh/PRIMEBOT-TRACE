import {readFileSync as read} from 'node:fs'
import assert from 'node:assert/strict'
import {JSDOM} from 'jsdom'
import {Mesh,Box3,Vector3} from 'three'
import {STLLoader} from 'three/addons/loaders/STLLoader.js'
import Loader from 'urdf-loader'
import PF from 'pathfinding'
process.chdir(import.meta.dirname)
const {window}=new JSDOM()
for(const k of ['Document','Element','DOMParser']) globalThis[k]=window[k]
for(const [id,name,expected] of [['q1','q1_v3',24],['t1','T1-V2',17]]){
  const dir='cache/'+id+'-urdf/urdf/'
  const loader=new Loader()
  let count=0, triangles=0
  loader.loadMeshCb=(file,manager,material,done)=>{
    const geom=new STLLoader().parse(Uint8Array.from(read(file)).buffer)
    triangles+=geom.attributes.position.count/3
    count++
    done(new Mesh(geom,material))
  }
  const robot=loader.parse(read(dir+name+'.urdf','utf8'),dir)
  assert.equal(count,expected)
  const size=new Box3().setFromObject(robot,true).getSize(new Vector3())
  assert.ok(size.toArray().every(n=>n>0 && Number.isFinite(n)))
  const joint=Object.values(robot.joints).find(j=>j.jointType==='revolute')
  const before=joint.matrixWorld.clone()
  joint.setJointValue(.05)
  robot.updateMatrixWorld(true)
  assert.ok(!before.equals(joint.matrixWorld))
  console.log(id,count,triangles,size.toArray(),joint.name)
}
const grid=new PF.Grid(7,5)
const route=()=>new PF.AStarFinder().findPath(0,2,6,2,grid.clone())
assert.equal(route().length,7)
grid.setWalkableAt(3,2,false)
const detour=route()
assert.equal(detour.length,9)
assert.ok(detour.every(([x,y])=>grid.isWalkableAt(x,y)))
for(let y=0;y<5;y++) grid.setWalkableAt(3,y,false)
assert.deepEqual(route(),[])
console.log('A* direct / detour / unreachable passed')
