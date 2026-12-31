export const names=['书房 · 写字台','客厅 · 茶几','过道 · 矮柜','厨房 · 操作台']
export const spots=[[-4,.83,-2.55],[-.74,.46,-.58],[1.54,.81,-1.87],[4.18,.69,-2.93]]
export const origin=[0,2]
export function sensor(target,cover,noise=[]){
 return ({i,side,at})=>{
 const [x,,z]=spots[i]
 if(Math.abs(at[0]-x-(side?.68:0))>.001||Math.abs(at[1]-z-1.32)>.001)throw Error('out of view')
 if(cover===i&&!side)return {label:'遮挡',q:.15}
 let u=noise[i]?.[+side]??1,noisy=u<.10
 return {label:((target===i)!==!!noisy)?'红杯':'空位',q:u>.025&&u<.25?.57:.98}
 }
}
export function detective(v=2,age=4){
 let prior=[.52,.23,.10,.15],decay=v===2?Math.exp(-age/35):1
 let w=prior.map(p=>.25+(p-.25)*decay),tries=[0,0,0,0],pos=origin,asked=false,done=false,dist=0,time=0
 let history=[{text:'记忆 · '+age+' 分钟前在书房见过红杯',pos:spots[0],source:'历史',time:-age*60,w:[...w]}]
 function record(text,source,extra={}){history.push({text,source,time,pos:[...pos],w:[...w],...extra})}
 function plan(){
 if(done)return {end:true}
 let list=[]
 for(let i=0;i<4;i++){
 if(!w[i]||tries[i]>=2)continue
 let [x,,z]=spots[i],side=tries[i]>0,at=[x+(side?.68:0),z+1.32]
 let route=pos[0]===at[0]||side&&Math.abs(pos[0]-x)<.01?[at]:[[pos[0],1.54],[at[0],1.54],at]
 let cost=0,p=pos
 for(let a of route){cost+=Math.hypot(a[0]-p[0],a[1]-p[1]);p=a}
 let score=v===1?w[i]/(1+cost):(w[i]+.13*(-w[i]*Math.log2(w[i]))+(side?.22:0))/(1+.12*cost)
 list.push({i,at,side,cost,route,score})}
 if(!list.length)return {end:true}
 if(v===2&&!asked&&history.length>1&&list.length>=2&&Math.max(...w)<.55)return {ask:true}
 return list.sort((a,b)=>b.score-a.score)[0]
 }
 function hint(i){asked=true;if(i>=0&&w[i]){w[i]*=5;normalize()}record(i<0?'没有新线索，继续排查':'线索 · '+names[i],'用户')}
 function normalize(){let sum=w.reduce((a,b)=>a+b);if(sum)w=w.map(x=>x/sum)}
 function observe(p,read){
 let {i,side,at,cost}=p;pos=at;dist+=cost;time+=cost+1;tries[i]++
 let {label,q}=read(p),conflict=(i===0&&label==='空位')||history.some(e=>e.i===i&&e.label!=='遮挡'&&e.label!==label)
 if(label==='遮挡'||v===2&&q<.75){if(v===2)w[i]*=label==='红杯'?1.4:.88}
 else if(label==='红杯'){done=true;w=w.map((_,j)=>+(i===j))}
 else w[i]=0
 normalize()
 record(names[i]+' · '+label+(conflict?'，修正旧判断':'')+(q<.75?'，需要换角度':''),'模拟观察',{...p,label,q,conflict,found:done,dist})
 return history.at(-1)
 }
 return {plan,hint,observe,history}
}
