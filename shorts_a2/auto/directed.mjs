// Reusable Tideframe performance. Stage inputs are data from the checked plan.
const config=window.config, lines=config.lines
export const frames=config.total/2,shutter=()=>0
export const words=lines.flatMap(l=>l.words.map((w,j)=>[30*w.s,30*w.e,w.w,j===l.action]))
export function build(api){
 const {T,V,root,scene,group,ball,box,rod,ring,keeper,light,hemi,rim,sunLight,practical,cam,mat,lit,step,cl,sin,cos}=api
 const wide=config.width>config.height
 // Absolute-time camera marks keep adjacent cloud segments on one continuous path.
 const marks=lines.map(l=>{
  const s=l.scene,dir=(s.doug?.x??.34)<.5?1:-1
  const [fx,fy]=s.focus||[.5,.5],detail=cl(((s.zoom||1)-1)/.8)
  const low=l.event==='duck'||l.event==='impact',track=l.event==='move'
  const side=cl(fx)-.5
  return {time:l.words[l.action].s,values:[
   dir*(wide?.57:.46)+side*(wide?.4:.18),1.45+(.5-cl(fy))*.23,
   (wide?5.54:7.12)-(wide?1.18:1.17)*detail,
   dir*(track?-.38:low?.32:.12)+side*.25,low?-.055:track?.18:.22,
   41-2*detail]}
 })
 const opening=marks[0].values.slice()
 opening[2]+=.52;opening[3]-=.32
 marks.unshift({time:Math.min(-.01,marks[0].time-.86),values:opening})
 const ending=marks.at(-1).values.slice()
 ending[2]+=.44;ending[3]+=.21
 marks.push({time:Math.max(config.total/60,marks.at(-1).time+.65),values:ending})
 function framing(t){
  const k=Math.min(marks.length-2,Math.max(0,marks.findLastIndex(m=>m.time<=t)))
  const a=marks[k],z=marks[k+1],q=step(a.time,z.time,t)
  return a.values.map((v,j)=>v+(z.values[j]-v)*q)
 }
 const doug=keeper(root,false,0xffb522)
 light(0,0,1.1);practical.intensity=1.55
 const backgrounds={}, subjects=new Map(),ink=0x132238
 const colors={studio:0x25426a,home:0x925d45,jungle:0x15564a,ocean:0x075575,beach:0x389caa,desert:0xd88647,
  city:0x596d8d,swamp:0x235f54,cave:0x332d4e,sky:0x66a6ca,night:0x132342,skin:0xb35655,body:0x912e46}
 const colors2={jungle:0x64b344,ocean:0x31bac4,swamp:0x629f3c,beach:0xf9c559,desert:0xe9b75b,skin:0xf2a081,body:0xcc4c48}
 const waters=new Set(['beach','swamp'])
 if(lines.some(l=>waters.has(l.scene.set)))api.ocean(21,-.16)
 const particles=[]
 for(let j=0;j<28;j++)particles.push(ball(root,lit(0xcef9dd),0,0,0,.006+.004*(j%4)))
 for(const name of new Set(lines.map(l=>l.scene.set))){
  const g=group(root),base=colors[name],accent=colors2[name]||0x5380a1
  if(!base)throw Error('No stage for set')
  backgrounds[name]=g
  if(waters.has(name)){
   // Leave open water on both sides of the landing for contact and reflections.
   for(let j=-2;j<=2;j++)box(g,j%2?0xb76631:0xe69750,.234*j,-.05,0,.227,.1,1.85)
   for(let j of [-1,1])rod(g,0x623c31,[.47*j,-1,.74],[.47*j,.12,.74],.087)
  }else box(g,mat(accent,.64),0,-.13,0,75,.26,50)
  if(!waters.has(name))box(g,base,0,2,-15,90,40,.24)
  for(let j=0;j<26;j++){
   let x=(j*7.17)%22-11,z=-3.25-j%7,h=.56+3*(1+sin(j*4.1))
   if(['studio','city','home','night'].includes(name)){
    box(g,base,x,h*.5,z,1.35,h,.94)
    for(let n=0;n<3;n++)box(g,n%2?0x7ec8ee:0xf5db92,x,.47+n*.71,z+.48,.63,.24,.04)
   }else if(['jungle','swamp','ocean','beach'].includes(name)){
    rod(g,name==='ocean'?0x285456:0x573d32,[x,0,z],[x+.28,h,z],.16)
    for(let a=-1;a<2;a++)ball(g,a?base:accent,x+a*.51,h-.18,z,.83,.43,.58).rotation.z=.38*a
   }else {
    const obj=ball(g,j%2?base:accent,x,h*.28,z,1.19,h*.68,.8)
    if(name==='skin'||name==='body')obj.scale.set(1,.38,.98)
   }
  }
 }
 function identity(v,j){return JSON.stringify([v.kind,j,v.color,v.color2])}
 function animal({kind,color,color2}){
  const a=group(root),fallback={frog:0x87b82f,crab:0xff663b,shark:0x5593af,fish:0xffad16,jelly:0xff83b1,octopus:0x9d55bb,
   worm:0xe5916f,bee:0xffc848,larva:0xffefa4,blob:0xed7877,person:0xffbd8e,bird:0x45aadc,beast:0xc28d55,
   snake:0x5ca845,croc:0x688747,spider:0x49354c,mosquito:0x49354c,insect:0x86b743,fly:0x244a60,eel:0x514087}[kind]
  if(!fallback)throw Error('Missing native creature')
  const skin=color?parseInt(color.slice(1),16):fallback
  const accent=color2?parseInt(color2.slice(1),16):skin
  const parts=[],add=(o,axis,n,r,base=0)=>parts.push({o,axis,n,r,base})
  const long=['eel','snake','worm','larva','croc'].includes(kind)
  ball(a,mat(skin,.38),0,0,0,long?.27:.39,.27,.274)
  if(long)for(let n=1;n<10;n++)add(ball(a,skin,-n*.153,0,0,.2,.24-.014*n,.24-.014*n),'y',n,.013*n)
  if(kind==='person'){
   box(a,0x2e6494,0,-.5,0,.42,.58,.3)
   for(let k of [-1,1]){
    rod(a,ink,[.12*k,-.72,0],[.17*k,-1.15,0],.063)
    rod(a,skin,[.2*k,-.25,0],[.35*k,-.61,0],.064)
   }
  }
  if(kind==='mosquito'||kind==='bird')rod(a,kind==='bird'?0xff9616:ink,[.23,0,0],[.83,-.14,0],kind==='bird'?.087:.02)
  if(kind==='shark')ball(a,skin,-.14,.244,0,.091,.21,.025).rotation.z=.51
  if(['fish','shark'].includes(kind))for(let j of [-1,1])add(ball(a,accent,-.49,.08*j,0,.075,.18,.04),'zrot',j,.26,-.67*j)
  for(let k of [-1,1]){
   ball(a,0xfff9ed,.21,.084,.174*k,.091)
   ball(a,ink,.258,.086,.215*k,.049)
   if(['fly','bird','mosquito','insect'].includes(kind))
    add(ball(a,kind==='bird'?0x186288:0xace8f0,-.11,.22,k*.26,.36,.058,.26),'xrot',0,k*.61,-k*.42)
   if(['frog','beast','croc'].includes(kind))for(let j of [-1,1])add(ball(a,skin,j*.24,-.22,.177*k,.137,.172,.104),'zrot',k*j,.34,.38*j)
   if(['spider','fly','mosquito','insect','crab'].includes(kind)){
    const n=kind==='spider'||kind==='crab'?4:3
    for(let j=0;j<n;j++){
     const leg=group(a,-.2+.13*j,0,.11*k)
     rod(leg,ink,[0,0,0],[.04,.09,.3*k],.024)
     rod(leg,ink,[.04,.09,.3*k],[.03,-.28,.44*k],.021)
     add(leg,'xrot',j*k,.19)
    }
    if(kind==='crab')ball(a,skin,.39,.07,k*.29,.17,.12,.14)
   }
  }
  if(['octopus','jelly'].includes(kind))for(let n=0;n<8;n++)
   add(rod(a,skin,[.17*cos(n),-.12,.17*sin(n)],[.34*cos(n),-.72,.34*sin(n)],.034),'zrot',n,.25)
  return {a,parts}
 }
 for(const l of lines)for(const [j,v] of l.subjects.entries()){
  const key=identity(v,j)
  if(!subjects.has(key))subjects.set(key,animal(v))
 }
 const splash=Array.from({length:12},()=>ball(root,lit(0xc4f7fc),0,0,0,.021))
 const gleam=ring(root,lit(0xffdc78),0,0,0,1,.017)
 const camera=new T.PerspectiveCamera(40,config.width/config.height,.035,130)
 // Sweep an opaque near-lens shape across a location join. Absolute time keeps
 // both halves identical even when adjacent frames run on different workers.
 const joins=[]
 for(let i=1;i<lines.length;i++){
  const a=lines[i-1],b=lines[i]
  if(a.scene.set===b.scene.set)continue
  const cut=b.start,exit=a.words[a.action].s,arrival=b.words[b.action].s
  const protectedOut=Math.max(exit,...a.peak.map(f=>f/60))
  const protectedIn=Math.min(arrival,...b.peak.map(f=>f/60))
  const span=Math.min(.32,(cut-protectedOut-.07)*.68,(cut-a.start)*.35,(b.end-cut)*.35,
   (protectedIn-protectedOut-.12)*.45)
  if(span<.11)continue // preserve back-to-back decisive words as a matched cut
  const mid=Math.min(cut,protectedIn-span-.04)
  if(mid-span<=protectedOut+.04||a.peak.some(f=>f>=Math.floor((mid-span)*60))||b.peak.some(f=>f<=Math.ceil((mid+span)*60)))continue
  joins.push({mid,span,cut,dir:(a.scene.doug?.x??.34)<.5?1:-1,from:i-1,to:i})
 }
 const wing=new T.Group()
 scene.add(wing)
 for(const [j,color] of [0x16465a,0x207283,0x103950,0x174559].entries()){
  const fin=new T.PlaneGeometry(1,1,1,24)
  const edge=fin.attributes.position
  for(let v=0;v<edge.count;v++){
   const y=edge.getY(v)
   edge.setX(v,edge.getX(v)+.11*y*y+.046*sin(7*y+.13*j))
  }
  const layer=new T.Mesh(fin,new T.MeshBasicMaterial({color,depthTest:false,depthWrite:false,fog:false,transparent:true}))
  layer.renderOrder=10010+j
  layer.scale.set([1.62,1.55,1.44,.32][j],2,1)
  layer.position.x=j===3?-.39:0
  wing.add(layer)
 }
 const display=document.createElement('canvas')
 display.width=wide?1740:1000;display.height=wide?112:177
 const ctx=display.getContext('2d'),map=new T.CanvasTexture(display)
 map.colorSpace=T.SRGBColorSpace
 const strip=new T.Mesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({map,transparent:true,depthTest:false,depthWrite:false,fog:false}))
 scene.add(strip);strip.renderOrder=10000
 let current=-1,active,frame,checks
 function labels(l){
   ctx.clearRect(0,0,display.width,display.height)
   const items=l.labels
   strip.visible=items.length>0
   if(!items.length)return
   const rows=items.length>3?2:1
   for(let row=0;row<rows;row++){
    const rowItems=items.filter((_,i)=>i%rows===row)
    const gap=display.width/rowItems.length,h=display.height/rows
    rowItems.forEach((str,j)=>{
      ctx.font='bold '+Math.min(61,h*.73)+'px sans-serif'
      const w=Math.min(gap-10,ctx.measureText(str).width+40),x=(j+.5)*gap,y=(row+.5)*h
      ctx.fillStyle='#14223c';ctx.beginPath();ctx.roundRect(x-w/2,y-.45*h,w,.9*h,.25*h);ctx.fill()
      ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle=j?'#fff9e1':'#ffce45'
      ctx.fillText(str,x,y,w-25)
    })
   }
   map.needsUpdate=true
 }
 api.after(()=>{
   const q=window.qc
   if(!checks){
    checks=true
    Object.assign(q,{screenChecks:0,hero:0,collisions:0,rows:[],peaks:[],shown:[]})
   }
   q.screenChecks++
   const top=doug.hat.getWorldPosition(V()).project(camera)
   const face=doug.head.getWorldPosition(V()).project(camera)
   if(Math.abs(face.x)<.81&&Math.abs(face.y)<.78&&top.y<.97)q.hero++
   if((strip.visible&&top.y>.59)||face.y<(wide?-.51:-.39))q.collisions++
   if(q.rows.at(-1)!==current){
    q.rows.push(current)
    if(strip.visible)q.shown.push(...active.labels)
   }
   if(active.peak.includes(frame))q.peaks.push(frame)
 })
 return (f,t)=>{
  const join=joins.find(j=>t>=j.mid-j.span&&t<=j.cut+j.span)
  const i=join&&t>=join.mid&&t<join.cut?join.to:Math.max(0,lines.findLastIndex(l=>t>=l.start))
  const l=lines[i],s=l.scene,name=s.set
  if(current!==i){current=i;labels(l)}
  frame=Math.round(2*f);active=l
  const hit=l.peak.reduce((v,n)=>Math.max(v,Math.exp(-(((frame-n)/7)**2))),0)
  const b=t-l.words[l.action].s,u=cl((t-l.start)/(l.end-l.start))
  const enter=step(-.34,0,b),settle=step(.09,.65,b),jolt=enter-settle
  const response=step(0,.14,b)-step(.19,.76,b)
  const x=(s.doug?.x??.34)<.5?-.54:.54,dir=x<0?1:-1
  const pose=s.doug?.pose||'worry',duck=pose==='hide'||l.event==='duck'
  const scare=pose==='shock'||l.event==='impact', calm=pose==='sleep'||l.hold
  const alarm=calm?0:scare?.18+.81*response:pose==='worry'?.41:.03
  const push=pose==='point'?enter*(1-.42*settle)*(1-step(-.27,0,t-l.end)):0
  for(const [k,g] of Object.entries(backgrounds))g.visible=k===name
  scene.fog=new T.FogExp2(colors[name],.078+.018*sin(.32*t))
  hemi.intensity=.85+.19*cos(.61*t)
  rim.intensity=2.33+.72*sin(t*.71);sunLight.intensity=(name==='night'||name==='cave'?1.21:2.07)+.25*cos(t*.42)
  sunLight.color.setHex(['desert','beach','skin'].includes(name)?0xffd19e:0xe5f8ff)
  particles.forEach((p,j)=>p.position.set(7*sin(j*6.7+.13*t),((j*.61+t*.21)%4.2),-3+2.76*cos(.34*t+j)))
  const distance=l.travel+l.stride*step(0,1,u)
  const prev=lines[i-1],same=prev?.scene.set===name
  const turn=same&&((prev.scene.doug?.x??.34)<.5)!==(x<0)
  const facing=turn?dir*(2*step(0,.38,t-l.start)-1):dir
  const walking=l.stride?step(0,.15,u)*(1-step(.84,1,u)):0
  doug.a.position.set(distance,0,0)
  backgrounds[name].position.x=distance-(distance%2.34)*.05
  for(const p of particles)p.position.x+=distance
  doug.a.rotation.y=facing*.24+walking*.7
  doug.pose({travel:distance,heading:Math.PI/2,walk:walking,look:facing*(.18+.43*step(-.46,-.17,b)),gx:facing*.78,gy:.1-.43*jolt,
   shock:alarm,happy:pose==='smile'?enter:0,blink:calm?1:undefined,say:scare?.48*response:0,
   duck:duck?enter:calm?.65:.21*jolt,tilt:-dir*.12*alarm,lag:.084*sin(13*b)*jolt,
   sway:dir*(.12*push-.17*jolt),lean:calm?-.18:-.15*jolt,
   left:.24+(dir<0?1.41*push:0)+1.52*alarm,right:.23+(dir>0?1.41*push:0)+1.47*alarm})
  for(const v of subjects.values())v.a.visible=false
  let tx=.86*dir,ty=1.47,wet=false
  l.subjects.forEach((v,j)=>{
   const {a,parts}=subjects.get(identity(v,j))
   a.visible=true
   const q=v.motion==='still'||l.hold?0:step(-.62,0,b)
   const scale=cl(v.size*.67)*(wide?1.35:1)*Math.min(1,2.1/Math.sqrt(l.subjects.length))*(!l.hold&&v.motion==='grow'?.28+.72*step(-.52,.48,b):1)
   const path=(v.to||v.from),dx=path[0]-v.from[0],dy=path[1]-v.from[1]
   const approach=!l.hold&&j===0&&l.event==='impact'&&v.motion!=='still'
   const reach=approach?.47+.55*(1-jolt):.94+.25*(j%4)
   const falling=!l.hold&&v.motion==='drop',dive=falling&&waters.has(name)&&v.kind==='fish'
   const height=falling?(.63+cl(1-v.from[1])*1.61)*(1-q)+(dive?-.16:.17)*q:cl(1-v.from[1]-dy*q)*1.61+.63
   const drift=l.hold||v.motion==='still'?0:step(0,.22,t-l.start)*(1-step(-.22,0,t-l.end))
   const px=dir*reach+(v.from[0]+dx*q-.5)*.56+drift*.065*sin(t*1.36+j)
   const py=Math.max(dive?-.72:.15,height-(dive?.51*step(0,.27,b):0)+(v.motion==='pounce'?.49*sin(Math.PI*q):drift*.066*sin(t*2+j)))
   const orbit=!l.hold&&v.motion==='orbit'
   let cx=px+(orbit?.36*cos(t*3):0),cy=py+(orbit?.34*sin(t*3):0)+.24*sin(1.7*j)+(j%3)*.076
   if(wide&&l.subjects.length>=5&&v.kind==='fish'&&l.subjects.every(a=>a.kind==='fish')){
    // Separate an outsized predator from a countable shoal. Preserve actor colors.
    const predator=l.subjects.findIndex(a=>a.size>=1.25)
    if(j===predator){cx=dir*(2.43-(approach?.37*jolt:0));cy=1.51}
    else{
     const slot=j-(predator>=0&&j>predator?1:0)
     cx=dir*(.68+.357*(slot%4))+.12*dx*q
     cy=1.95-.36*Math.floor(slot/4)-.14*dy*q+.035*drift*sin(3*t+j)
    }
   }
   a.position.set(distance+cx,cy,(v.layer==='back'?-.21:.18)-.26*Math.floor(j/4));a.rotation.z=dive?-1.18*step(-.58,-.08,b):0
   a.rotation.y=dir>0?Math.PI-.24:.24;a.scale.setScalar(wide&&l.subjects.length>=5&&v.kind==='fish'?Math.min(v.size>=1.25?.76:.295,scale):scale)
   for(const p of parts){
    const m=p.base+(!drift?0:drift*p.r*sin(t*(p.axis==='xrot'?17:7)+p.n))
    if(p.axis==='y')p.o.position.y=m
    else p.o.rotation[p.axis[0]]=m
   }
   if(!j){
    tx=cx;ty=cy;wet=waters.has(name)&&cy<.37
    if(push>0)doug.targets[dir>0?1:0]={target:V(distance+dir*.76,Math.max(1.06,Math.min(1.6,ty)),.18),w:push}
   }
  })
  if(wet)api.wake(0,distance+tx,.18,response)
  else api.wake(0,0,0,0)
  splash.forEach((o,k)=>{o.visible=wet&&response>.02;o.position.set(distance+tx+(.13+.33*settle)*cos(k),-.12+(.24+.23*(k%4)/3)*response,.18+.36*sin(k)*settle)})
  gleam.visible=!wet&&l.event==='impact'&&b>=0&&b<.36&&l.subjects.length>0
  gleam.position.set(distance+tx,ty,.57);gleam.scale.setScalar(.13+.45*settle)
  const [offset,aim,radius,yaw,height,fov]=framing(t)
  const center=distance+offset,lens=radius+.075*cos(t*.78)
  const angle=yaw+.052*sin(t*.64),roll=.008*sin(t*.7)
  const pos=[center+sin(angle)*lens,aim+lens*height,lens*cos(angle)],aimAt=[center,aim,0]
  cam(pos,aimAt,fov,roll,.28)
  camera.position.set(...pos);camera.fov=fov;camera.updateProjectionMatrix()
  camera.lookAt(...aimAt);camera.rotateZ(roll);camera.updateMatrixWorld()
  const sy=2*Math.tan(fov*Math.PI/360)
  wing.visible=!!join&&Math.abs(t-join.mid)<join.span
  if(wing.visible){
   const w=sy*camera.aspect,phase=(t-join.mid)/join.span
   wing.position.copy(camera.localToWorld(V(join.dir*1.55*w*phase,0,-1)))
   wing.quaternion.copy(camera.quaternion)
   wing.scale.set(w,sy,1)
   wing.rotateZ(-join.dir*.105)
  }
  strip.position.copy(camera.localToWorld(V(0,.333*sy,-1)));strip.quaternion.copy(camera.quaternion)
  strip.scale.set(.91*sy*camera.aspect,.91*sy*camera.aspect*display.height/display.width,1)
  practical.intensity=1.55+1.44*hit
 }
}

