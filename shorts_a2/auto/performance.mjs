// Tideframe production performance. Timeline is data and never evaluated as code.
const job=window.config, lines=job.lines
export const frames=job.total/2, shutter=()=>0
const {sin,cos,PI}=Math
const norm=w=>w.toLowerCase().replace(/[^a-z]/g,'')
export const words=lines.flatMap(l=>l.words.map(({s,e,w})=>[s*30,e*30,w,/twitch|tail|pulse|duck|launch|speed|escape|shock|still|stiff|glide/i.test(w)]))
export function build(api){
 const {T,V,scene,root,group,ball,rod,box,ring,lit,mat,mesh,keeper,light,practical,hemi,rim,sunLight,step,cl,cam,shadow}=api
 const wide=job.width>job.height, river=job.story==='eel', flight=job.story==='flight'
 const doug=keeper(root,false,0xffb220), gold=0xffae07, teal=0x37d7ca
 const tint=river?0x105571:0x69caca
 light(0,0,1.14);hemi.intensity=1.04;practical.intensity=1.7;rim.intensity=3
 scene.fog=new T.FogExp2(tint,river?.108:.048)
 const water=river?null:api.ocean(21,-.16)
 if(!river){
   box(root,mat(0x985133),0,-.132,0,2.48,.16,1.58)
   for(let j=-5;j<=5;j++)box(root,j%2?0xe79946:0xc97237,j*.222,-.034,0,.212,.068,1.64)
   for(let x of [-1,1])for(let z of [-.57,.57])rod(root,0x704132,[x,-1,z],[x,.06,z],.073)
 }else{
   box(root,0x13506b,0,2,-15,200,88,.4)
   box(root,0x766348,0,-1.5,0,80,.2,48)
 }
 const plants=[], bubbles=[]
 for(let j=0;j<30;j++){
   let x=(j*7.71)%24-12,z=-4-j%6*1.26
   const h=.55+2.1*(1+sin(j*49))
   if(river){
    rod(root,0x514438,[x,-1.5,z],[x+.9,5,z],.18)
    rod(root,0x433944,[x,-1.4,z+.87],[x+.4,1.4,z],.12)
   }else ball(root,j%2?0x0d5051:0x186760,x,-.1,z,1.65,h*.57,1.34)
   const leaf=group(root,x,river?-1.36:-.2,z+1.4)
   plants.push(leaf)
   for(let a of [-1,1])ball(leaf,j%2?0x239e73:0x76be52,.21*a,.68,0,.13,.85,.065).rotation.z=-.32*a
   bubbles.push(ball(root,mat(river?0x8cebe6:0xffdc6b,.18,.25),0,0,0,.009+j%4*.007))
 }
 const body=group(root),tail=group(body,-.59,0,0)
 ball(body,mat(river?gold:0x167caa,.24,.15),0,0,0,.7,.313,.28)
 ball(body,river?0xffd961:0xb9efde,.05,-.106,.012,.61,.202,.272)
 function fin(p,c,pts){
   const s=new T.Shape();pts.forEach(([x,y],i)=>i?s.lineTo(x,y):s.moveTo(x,y));s.closePath()
   return mesh(p,new T.ExtrudeGeometry(s,{depth:.024,bevelThickness:.009,bevelSize:.01,bevelSegments:2}),c,0,0,0)
 }
 fin(tail,river?0xff7822:0x105781,[[.12,0],[-.46,.25],[-.32,0],[-.52,river?-.25:-.49]])
 const fins=[]
 for(const side of [-1,1]){
   const wing=group(body,.26,.045,.19*side)
   fin(wing,river?0xf57c28:0x45baba,[[0,0],[-.89,.45],[-.72,.05],[-.35,-.067]])
   for(let k=0;k<5;k++)rod(wing,0xb3eed6,[0,0,.038],[-.73,.06+.083*k,.038],.009)
   fins.push(wing)
   if(!river){
    ball(body,0xf9eeac,.45,.079,side*.203,.084)
    ball(body,0x071830,.473,.088,side*.252,.052)
   }
 }
 const glass=group(root),lab=group(root),target=group(root)
 const metal=mat(0xb4bfcd,.17,.8)
 for(let j=-7;j<=7;j++){
  rod(lab,0x327184,[j,-1.5,-2],[j,4,-2],.014)
  rod(lab,0x327184,[-7,j*.5,-2],[7,j*.5,-2],.014)
 }
 box(lab,0x0f4664,0,1,-2.3,22,12,.24)
 ball(target,metal,0,0,0,.19);rod(target,metal,[0,0,0],[0,4,0],.027)
 const tube=new T.MeshPhysicalMaterial({color:0x98faff,transparent:true,opacity:.08,depthWrite:false,roughness:.13})
 box(glass,tube,0,0,0,2.69,1.42,1.29)
 for(let a of [-1,1])rod(glass,0x69d9ed,[-1.32,.71*a,.61],[1.32,.71*a,.61],.021)
 const eel=group(root),spine=[],pulse=[],test=group(root)
 for(let i=0;i<16;i++)spine.push(ball(eel,i%3?0x442544:0x512c49,-i*.245,0,0,.29,.21-.008*i,.205-.008*i))
 ball(eel,0x603345,.1,0,0,.43,.246,.254)
 ball(eel,0xf3bb36,.28,.086,.213,.041)
 ball(eel,0x120e25,.292,.087,.234,.026)
 rod(eel,0x200f25,[.19,-.074,.212],[.495,-.045,.085],.017)
 for(let i=0;i<4;i++)pulse.push(ring(root,lit(0x6deeff,1.7),0,0,0,1,.014))
 const twin=group(root)
 ball(twin,gold,0,0,0,.63,.255,.23);ball(twin,0x171a24,.4,.072,.17,.06)
 const twinTail=fin(twin,0xff841c,[[-.49,0],[-.91,.28],[-.82,0],[-.91,-.28]])
 for(const s of [-1,1])rod(test,mat(0x9beaf4,.17,.68),[s*1.34,-.75,0],[s*1.34,1.38,0],.04)
 const signal=group(root)
 for(let j=0;j<14;j++)ball(signal,j%2?0xeda62a:0x4bb9c4,j*.135-.95,.12*sin(j*1.6),0,.09)
 const head=group(body,.28,.06,.025)
 if(river){head.add(doug.head);doug.head.position.set(0,0,0);doug.head.rotation.y=.42}
 const foam=Array.from({length:23},()=>ball(root,lit(0xadffff,1.2),0,0,0,.025))
 let faceAngle=0
 api.after(()=>{if(river){doug.head.rotation.set(0,faceAngle,0);doug.hat.rotation.z=0}})
 return (f,t)=>{
  let i=lines.findLastIndex(l=>l.start<=t);if(i<0)i=0
  const l=lines[i],dt=t-l.start,u=cl(dt/Math.max(.01,l.end-l.start))
  const cue=(re,def=.4)=>l.words.find(v=>re.test(norm(v.w)))?.s??(l.start+def*(l.end-l.start))
  const beat=cue(/^(twitch|twitches|stops|stiff|pulses?|launch|duck|ducks|speed|escape|glide|swing|strike|lunges|locks?|stopped|interrupted|swimming|shock|drop|turn|turns|dip|spread)/)
  const b=t-beat,hit=step(-.09,.04,b)*(1-step(.16,.54,b))
  const word=l.text.toLowerCase(),hold=l.hold||river&&((i===61&&b>=0)||i>=62&&i<=75&&i!==63||i===82&&b>=0||i>=83&&i<=85||i>=89&&i<=122&&i!==107||i>=128&&i<=132||i>=148&&i<=154||i===155&&t<cue(/^moving/))
  const experiment=river&&(i>=28&&i<=34||i>=48&&i<=53||i>=123&&i<=127||i>=134&&i<=145)
  const conductor=river&&(i>=123&&i<=127||i>=139&&i<=146)
  lab.visible=experiment;glass.visible=river&&(i>=134&&i<=145||i>=28&&i<=34)
  target.visible=conductor
  body.visible=!(river&&i>=123&&i<=127)
  const phase=hold?-.95:sin(8*t)
  for(let j=0;j<plants.length;j++){
   plants[j].rotation.z=.17*sin(t*.71+j)
   bubbles[j].position.set((j*3.47)%12-6+.17*sin(t+j),((j*.79+t*.28)%5)-1,-3+(j%8)*.5)
  }
  eel.visible=river;test.visible=glass.visible
  twin.visible=river&&(/twin|two fish|another fish|other fish/.test(word)||i>=86&&i<=90||i>=98&&i<=100||i>=48&&i<=53||i===128)
  signal.visible=river&&/muscle|nerves?|messages?|signal/.test(word)
  pulse.forEach(p=>p.visible=false);foam.forEach(p=>p.visible=false)
  if(river){
   const depth=.5+.5*sin(.096*t)
   scene.fog.color.setHex(experiment?0x086581:0x173f58).lerp(new T.Color(0x227757),depth*.56)
   scene.fog.density=experiment?.058:.12+.038*depth
   hemi.color.setHex(experiment?0xafd6ff:0x82ffff);sunLight.color.setHex(depth>.55?0xffddad:0xfff0d7)
   doug.body.visible=false;doug.a.position.set(0,0,0)
   for(const o of doug.a.children)o.visible=false
   const alarm=/shock|twitch|eel|attack|pulse|lock|stiff|strike|control/.test(word)
   const twitch=/twitch|jerk/.test(word)&&!hold?hit:0
   const escape=/escape|away|glid|moving|passed|momentum|travel|swimming|slide/.test(word)
   const drive=escape?step(-.1,1.18,b):0
   const X=.47+.34*sin(.63*t)+.73*drive,Y=.76+(hold?0:.093*sin(t*2.4))+.14*twitch
   body.position.set(X,Y,0);body.rotation.z=hold?-.055:.08*sin(3*t)+.21*twitch
   tail.rotation.y=hold?-.63:.61*phase+.78*twitch
   tail.rotation.z=hold?.12:.13*phase-.37*twitch
   fins.forEach((p,j)=>p.rotation.x=(j?1:-1)*(hold?.38:.64+.43*phase))
   faceAngle=hold?.1:.32+.36*sin(t*.76)
   doug.pose({shock:hold?1:alarm?.74+hit*.26:.12,happy:hold?0:/hope|happy|escape|wonderful/.test(word)?1:0,
    gx:hold?-.8:alarm?-.82:.66,gy:.04,blink:hold?0:undefined,say:hold?.2:twitch})
   const lunge=/strike|lunge|attack|clos|approach|turn|chase/.test(word)?step(-.38,.33,b)*(1-step(.5,1.42,b)):0
   eel.position.set(X-2.73+.79*lunge-.29*drive,Y-.24+.21*sin(t*2),-.31)
   eel.rotation.z=.09*cos(t*1.4)
   spine.forEach((s,j)=>{s.position.y=.27*sin(3*t-j*.52)*j/15;s.position.z=.18*cos(t*4-j*.5)*j/15})
   twin.position.set(X+(i===90?u*4:0),Y+.94,-.62)
   twinTail.rotation.y=sin(t*10)*.73
   test.position.set(X,Y,-.61);signal.position.set(X,Y-.68,.1)
   signal.children.forEach((s,j)=>s.scale.setScalar(.067+.064*Math.exp(-((j-14*cl(b+.18))**2)/3)))
   const electric=/electric|pulse|twitch|shock|current|burst|signal/.test(word)
   if(electric)pulse.forEach((p,j)=>{
    const r=(b+.39-j*.115)/.62
    p.visible=r>0&&r<1;p.position.set(eel.position.x+.5+r*1.84,Y,-.1);p.rotation.y=1.02;p.scale.setScalar(.14+.55*cl(r))
   })
   glass.position.copy(body.position)
   const slide=sin(.96*t)
   target.position.set(.62+slide,.63+.53*cos(.96*t),.64)
   if(conductor){
    eel.position.set(target.position.x-1.36,target.position.y-.21,.48)
    eel.rotation.z=.24*cos(.96*t)
    if(body.visible)body.position.set(-1.45,1.51,-.44)
   }
   if(i>=148&&i<=154){
    let advance=step(lines[148].start,lines[150].end,t)
    eel.position.set(X-2.8+3.66*advance,Y-.67,-.2)
    eel.rotation.z=-.08
   }
   if(i>=159)eel.position.x-=2*step(lines[159].start,lines[161].end,t)
   if(i===155)tail.rotation.y=-.63+.75*step(cue(/^moving/),l.end,t)
   const angle=(i%5-2)*.21+.13*sin(t*.64),detail=signal.visible||/tail|muscle/.test(word)
   const center=conductor?0:detail?X-.48:alarm?X-1:X-.41
   const dist=experiment?5.85:twin.visible?5.47:detail?3.49:alarm?4.84:3.87
   const tilt=(i%7===2||i%7===6)?.63:.14
   const height=tilt+.1*sin(t*.59)
   cam([center+sin(angle)*dist*cos(height),Y+dist*sin(height),cos(angle)*dist*cos(height)+.16*sin(t*.89)],[center,Y+(twin.visible?.32:signal.visible?-.2:.03),0],39+.7*sin(t),.024*sin(t*.65),.25)
  }else{
   const duck=i===10?step(-.15,.14,t-cue(/^ducks/)):0
   const nap=i===1,scare=i===0||i===8||i===10,open=i===3?step(-.18,.29,t-cue(/^spread/)):1
   doug.a.position.set(.32,0,0)
   doug.pose({duck,shock:scare?.78+.2*hit:0,lean:-.34*duck,sway:-.122*duck+.043*hit,lag:.11*hit,
    look:-.32+.43*u,pitch:nap?.23:-.19,tilt:nap?.23:-.12*duck,gx:2*u-1,gy:.52,
    left:nap?.23:.34+1.82*duck+.48*hit,right:nap?.22:.4+1.72*duck+.49*hit,
    blink:nap?step(.1,.32,u):undefined,happy:i===4?step(-.17,.12,t-cue(/^smile/)):nap?.57:0,say:scare?.43:0})
   const low=[2,5,6,7,9].includes(i),load=i===2?step(-.12,.66,t-cue(/^launch/)):0
   const skim=i===7||i===5||i===9
   const contact=skim?step(-.27,.04,t-cue(/^(dip|going|glide)/))*(i===9?1-step(.08,.63,b):1):0
   const x=i===10?-2.3+4.6*step(.12,.94,u):low?-.52+u: -1.17+1.56*u
   const y=i===2?.09+1.06*load:low?.89-.61*contact:i===4?2.86-1.61*u:i===10?2.73:2.87-.29*u
   body.position.set(x,y,low?2.32:.47);body.scale.setScalar(low?.88:.53)
   body.rotation.z=i===2?.29*load:i===4?-.34:0
   body.visible=!nap
   fins.forEach((p,j)=>p.rotation.x=(j?1:-1)*(.07+open*1.07))
   tail.rotation.y=sin(t*26)*.34*(contact+1-load);tail.rotation.z=.08*sin(24*t)*contact
   if(i===6)tail.rotation.y=0
   const tip=tail.localToWorld(V(-.52,-.49,0))
   const spray=cl((.02-tip.y)*8)
   api.wake(0,tip.x,tip.z,spray)
   foam.forEach((p,j)=>{let a=(t*2.6+j/23)%1;p.visible=spray>.01;p.position.set(tip.x-a*.87,-.12+.52*sin(PI*a)*spray,tip.z+.29*sin(j)*a)})
   if(low)doug.a.visible=false
   else doug.a.visible=true
   const focus=low?[x-.19,y+.03,2.32]:[nap?.32:.07,nap?1.87:1.64,.18]
   cam([focus[0]+(low?1.3:.48)*sin(t*.7),focus[1]+.34+.28*cos(t),focus[2]+(low?4.78:nap?3.54:5.62)+.22*sin(t)],focus,41,.022*sin(t),.3)
  }
  sunLight.intensity=2+.21*sin(.48*t);rim.intensity=2.58+.47*cos(.71*t)
 }
}

