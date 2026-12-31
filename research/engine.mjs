export const sites=['窗边','沙发','书桌','边柜']
export const points=[[-3,1],[-2,-1],[2,-1],[3,1]]
export const strategies=['固定顺序','距离优先','证据驱动']
export const start=[0,2]
export const key=p=>p.join(',')
export function path(a,b,blocked=[]){
 let q=[[a]],seen=new Set(blocked.map(key))
 for(let route of q){
  let [x,z]=route.at(-1)
  if(key([x,z])===key(b))return route
  for(let p of [[x-1,z],[x+1,z],[x,z-1],[x,z+1]]){
   if(Math.abs(p[0])>3||p[1]<-1||p[1]>2||seen.has(key(p))||(p[1]===0&&Math.abs(p[0])<=1))continue
   seen.add(key(p));q.push([...route,p])
  }
 }
}
export function world(target,cover){
 return (pos,i)=>{
  const [x,z]=points[i]
  if(pos[1]!==z||!(pos[0]===x||pos[0]===x-Math.sign(x)))throw Error('outside sensor')
  // Intersect the sight line to the desk inspection mark with the divider at z=-2.04.
  const hitX=pos[0]+(2-pos[0])*(-2.04-pos[1])/(-2.4-pos[1])
  return cover&&i===2&&Math.abs(hitX-2)<.235?'遮挡':target===i?'看见':'空位'
 }
}
export function agent(strategy,blocked=[]){
 let pos=start,time=0,dist=0,weights=[.1,.23,.52,.15],tries=[0,0,0,0],done=false
 const memory=[{time:-60,pos:points[2],i:2,result:'上次看见',source:'历史模拟',belief:[...weights]}]
 function choose(){
  let opts=[]
  points.forEach(([x,z],i)=>{
   if(!weights[i])return
   for(let n=tries[i];n<2;n++){
    let route=path(pos,[x-n*Math.sign(x),z],blocked)
    if(route){opts.push({i,n,route,cost:route.length-1});break}
    memory.push({time,pos,i,result:'无路，换点',source:'地图',belief:[...weights]})
    tries[i]=n+1
   }
  })
  const score=o=>strategy===0?-[2,0,3,1][o.i]:strategy===1?-o.cost:weights[o.i]/(1+o.cost)
  return opts.sort((a,b)=>score(b)-score(a))[0]
 }
 function step(sense){
  if(done)return
  let o=choose()
  if(!o){done=true;return}
  let {i,n,route,cost}=o
  let reason=strategies[strategy]+' · '+sites[i]+' '+Math.round(weights[i]*100)+'% / '+cost+' m'+(n?' · 侧视':'')
  pos=route.at(-1);dist+=cost;time+=cost+1
  let result=sense(pos,i)
  tries[i]=n+1
  if(result==='看见'){done=true;weights=weights.map((_,j)=>+(i===j))}
  if(result==='空位'){weights[i]=0;let sum=weights.reduce((a,b)=>a+b);if(sum)weights=weights.map(w=>w/sum)}
  let event={time,pos,i,result,source:'模拟视点',belief:[...weights],route,reason,dist}
  memory.push(event);return event
 }
 return {memory,step,choose}
}
export function run(strategy,target,cover,blocked=[]){
 let a=agent(strategy,blocked),sense=world(target,cover)
 while(a.step(sense)){}
 let obs=a.memory.filter(e=>e.route)
 return {found:obs.at(-1)?.result==='看见',meters:obs.at(-1)?.dist??0,views:obs.length,events:a.memory}
}
