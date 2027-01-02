 // Episode six uses persistent identities, not whichever actor happens to be first
 // in a prompt. Positions are in hundredths of image height on a 3D staging plane.
 const minnowStory=wide&&lines.length===162&&lines[0].text.includes('imaginary green bass')
 const lagoonCast=minnowStory?(()=>{
  const stage=group(scene)
  const create=(color,color2)=>{
   const v=animal({kind:'fish',color,color2})
   stage.add(v.a)
   return v
  }
  const silver=Array.from({length:15},()=>create('#C8D6E8','#FAF9EE'))
  const blue=Array.from({length:4},()=>create('#1251EE','#66DFFF'))
  const bass=Array.from({length:2},()=>{
   const v=create('#668D32','#CEE875')
   // Expanding lower lip and dark gape, aligned to the minnow contact point.
   v.gape=ball(v.a,0x331824,.477,-.056,0,.105,.095,.125)
   v.lip=ball(v.a,0xcede80,.42,-.112,0,.146,.032,.115)
   return v
  })
  const pointer=group(stage)
  ball(pointer,0x172644,-4,0,0,3.9,2.55,1.15)
  ball(pointer,0xffda9a,-4,.14,.32,3.33,2.04,1.3)
  ball(pointer,0x172644,.35,1.46,0,4.85,1.4,1.13)
  ball(pointer,0xffda9a,.35,1.46,.4,4.4,.94,1.12)
  const halo=ring(stage,lit(0xffe376),0,0,0,1,.054)
  const divider=box(stage,lit(0xb7fffb),13,0,-1,.34,54,.16)
  const surface=document.createElement('canvas')
  surface.width=1500;surface.height=96
  const pen=surface.getContext('2d'),tile=new T.CanvasTexture(surface)
  tile.colorSpace=T.SRGBColorSpace
  const legend=new T.Mesh(new T.PlaneGeometry(133,8.51),
   new T.MeshBasicMaterial({map:tile,transparent:true,fog:false,depthWrite:false}))
  stage.add(legend);legend.position.set(6,38,0)
  const research=new Map([[3,'Schools can be harder to catch'],[15,'Largemouth bass and silvery minnows'],
   [18,'Solitary minnows readily caught'],[21,'Largemouth bass'],[24,'Silvery minnow'],
   [29,'Vary the school size'],[36,'Eight silver minnows: harder to catch'],
   [41,'Larger schools: fewer successful attacks'],[46,'One: faster     |     School: slower'],
   [65,'The hunter missed more often'],[76,'The confusion effect'],[83,'Some minnows colored blue'],
   [90,'Silver fish caught more often too'],[94,'Eight minnows in total'],
   [99,'Both colors caught'],[101,'Higher capture success for blue too'],[104,'No prediction for a single chase'],
   [108,'Two blue: greater success'],[122,'Four blue and four silver tested'],
   [131,'The oddity effect'],[133,'Differences can reduce confusion'],
   [144,'Fifteen: no detected increase'],[147,'Eight: greater success for both colors'],
   [149,'Fifteen: no detected increase'],[160,'Fifteen: no detected increase']])
  return {stage,silver,blue,bass,halo,pointer,divider,tile,pen,research,prior:''}
 })():null
 const fishTexts=minnowStory?[...Array.from(lagoonCast.research.values(),v=>'STUDY   /   '+v),'REPLAY','THOUGHT EXPERIMENT','TRACK THE MINNOW','YOUR PREDICTION','IMAGINED CHASE']:[]
 function fishBeat(i,l,t){
  if(!lagoonCast)return
  const {stage,silver,blue,bass,halo,pointer,divider,tile,pen,research}=lagoonCast
  for(const v of subjects.values())v.a.visible=false
  for(const v of [...silver,...blue,...bass])v.a.visible=false
  halo.visible=pointer.visible=divider.visible=false
  const at=(word,fallback=l.words[l.action].s)=>l.words.find(w=>w.w.toLowerCase().replace(/[^a-z]/g,'')===word)?.s??fallback
  const u=cl((t-l.start)/(l.end-l.start)),beat=t-l.words[l.action].s
  const cue=step(-.5,.1,beat),rush=step(-.47,.02,beat)-step(.15,.68,beat)
  const has=(...ns)=>ns.includes(i),between=(a,b)=>i>=a&&i<=b
  const reveal=(w)=>step(-.45,.05,t-at(w))
  const study=research.has(i),replay=has(13,74,115)
  const caption=study?'STUDY   /   '+research.get(i):replay?'REPLAY':
   between(55,62)?'THOUGHT EXPERIMENT':between(67,80)?'TRACK THE MINNOW':
   has(4,17,35,53,89,107,125,143)?'YOUR PREDICTION':'IMAGINED CHASE'
  if(lagoonCast.prior!==caption){
   lagoonCast.prior=caption
   pen.clearRect(0,0,1500,96)
   pen.font='bold 50px sans-serif';pen.textAlign='center';pen.textBaseline='middle'
   const w=Math.min(1490,pen.measureText(caption).width+74)
   pen.fillStyle=study?'#082d44':'#182540'
   pen.beginPath();pen.roundRect(750-w/2,6,w,84,38);pen.fill()
   pen.fillStyle=study?'#84ffee':'#ffe68e';pen.fillText(caption,750,50,w-28)
   tile.needsUpdate=true
  }
  const d=3.08+.15*sin(t*.75),scale=2*d*Math.tan(camera.fov*Math.PI/360)/100
  stage.position.copy(camera.localToWorld(V(0,0,-d)))
  stage.quaternion.copy(camera.quaternion);stage.scale.setScalar(scale)
  // Retain Doug as an observer on the margin, bringing him up for reactions.
  const react=has(4,5,12,20,23,28,32,49,60,73,75,87,102,113,145,157,158)
  const emphasis=react?step(0,.24,u)*(1-step(.75,1,u)):0
  const distanceToDoug=4.02
  const unit=2*distanceToDoug*Math.tan(camera.fov*Math.PI/360)/100
  // World-space targets on the old rig would stretch the arm after reframing.
  doug.targets.length=0
  doug.a.scale.setScalar(unit*(20+5*emphasis))
  doug.a.position.copy(camera.localToWorld(V((-60+3*emphasis)*unit,-32*unit,-distanceToDoug)))
  doug.a.rotation.y+=.08*sin(t*1.3)
  const frozen=has(0,1,2,39,40,51,68,79,116,127,142,155,156)
  const timer=frozen?l.start:t
  let n=l.subjects.filter(v=>v.kind==='fish'&&v.size<1.2).length
  let b=l.subjects.filter(v=>v.color?.toLowerCase()==='#2274ee').length
  let hunt=l.subjects.some(v=>v.size>=1.2)
  if(between(15,80))b=0
  if(has(3,15,16,29,31,32,33,34,35,36,37,38,39,40,41,42,43,44,48,49,50,51,52,53,54,57,58,62,63,64,67,68,69,70,71,72,73,74,75,76,77,78,79,80))n=8
  if(has(45,46,47,61,62)){divider.visible=true;n=i===61?1:8;hunt=true}
  if(has(10,11,12)){n=7;b=1;hunt=true}
  if(has(6,7,8,9,13,14)){n=8;b=1;hunt=true}
  if(has(93,104)){n=8;b=1;hunt=true}
  if(has(108,117,119))n=8
  if(i===108)b=2
  if(has(150,158)){n=15;b=1;hunt=true}
  if(i===19)n=1
  if(i===103){n=8;b=1;hunt=true}
  if(i===91||i===92){n=8;b=1;hunt=true}
  if(i===106)n=8
  if(i===61)n=8
  if(i===61)b=0
  if(i===33)n=4+Math.floor(4*step(0,Math.max(.25,at('eight')-l.start),t-l.start))
  if(i===16)n=8-Math.floor(7*reveal('single'))
  if(i===96)b=t>=at('blue')?1:0
  if(i===106)b=t>=at('different')?2:1
  if(i===117)b=t>=at('blue')?4:2
  const split=divider.visible
  const cross=between(69,75)||i===79||i===80||between(84,87)
  const colorPair=between(109,116)
  const half=between(117,129)
  const finalRun=between(152,156)||i===161
  const opening=i<=14||between(91,92)||i===103
  const missed=has(3,36,37,38,41,48,49,53,63,64,77,153,161)
  const caught=has(9,18,55,56,58,90,101,103)
  const watch=has(5,10,11,12,20,28,60,69,73,74,75,98,111,112,132,145,157)
  const target=i===58?0:i===101?0:opening&&n>=7?2:i===90?2:0
  const capture=step(-.08,.08,t-at(i===9?'catches':i===58?'top':i===18?'caught':i===101||i===90?'catching':'catch'))
  const size=split?10:n<=1?29:n===2?23:n<5?19:n<10?15:12.3
  const mid=split?39:hunt?0:15
  const focus=has(1,5,6,7,14,39,66,73,74,82,91,92,97,98,100,111,112,132,140,145,157,159)
  const points=[]
  function swim(v,x,y,z,s,heading,j,tilt=0,extra=0){
   const phase=timer*(s>30?5.7:9.3)+j*1.86
   v.a.visible=s>.03
   v.a.position.set(x,y,z)
   v.a.scale.setScalar(Math.max(0,s))
   v.a.rotation.set(.11*sin(phase*.5),heading+.085*sin(phase),tilt,'YZX')
   v.animate(phase,frozen?0:.58+.44*rush+extra)
  }
  // Eight in a staggered 3/2/3 formation with the blue swimmer in the centre.
  // Fifteen expand that silhouette into three banks of five.
  for(let j=0;j<n;j++){
   const col=n<=2?0:n===4||n===3?j%2:n>9?j%5:j%3
   const row=n<=2?j:n<=4?Math.floor(j/2):n>9?Math.floor(j/5):Math.floor(j/3)
   const seq=n===8?[4,0,5,2,6,3,7,1]:n===15?[7,0,1,2,3,4,5,6,8,9,10,11,12,13,14]:null
   const k=seq?seq[j]:j
   const idx=n===8?k%3:n===15?k%5:col,band=seq?Math.floor(k/(n>9?5:3)):row
   let x=mid+(idx-(n>9?2:n>4?1:n>2?.5:0))*(split?13:n>9?15:23)
   let y=n===1?0:n<=2?10-j*20:n<=4?10-row*20:(1-band)*(split?11:17)
   let z=1.85*cos(.7*timer+j),unit=size,heading=Math.PI-.15,tilt=0
   if(n===8&&band===2)x+=split?6:9
   if(n===7&&band===2)x+=split?12:19
   if(!frozen){x+=1.92*sin(timer*1.58+j);y+=1.15*cos(timer*2.3+j*1.95)}
   if((opening||i===90)&&j===2)y=.6
   if(i===7&&j===2)x+=2*cue
   if(i===6&&j===0)unit+=4*cue
   if(i===8)x-=4*cue
   if(i===10||i===11){x-=23*step(-.8,.6,beat+.55*(i===10?-j:j*.1));y+=4*sin(u*3+j)}
   if(i===13&&j===2)unit*=cue
   if(i===19)unit*=1-step(.05,.49,beat)
   if(i===25||i===26&&j===1||i===27&&j>=2||i===57&&j>0||i===135&&j>7){
    const arrive=step(-.62,.27,beat-.064*(j%7))
    x+=32*(1-arrive);y-=20*(1-arrive);unit*=arrive
   }
   if(i===31||i===32)unit*=j<4?1:cue
   if(i===42)x+=10*cue
   if(i===43||i===44){y+=(y>=0?1:-1)*8*(i===43?cue:1);x-=4}
   if(i===50&&j===0){x-=34*cue;y+=24*cue}
   if(i===51&&j===0){x-=34;y+=24}
   if(i===58&&j===0){y=16;x=19}
   if(i===58&&j===3){x=-3;y=-1}
   if(i===58&&j===7){x=-3;y=16}
   if(cross){
    const c=i===72||i===84?step(-.94,.26,beat):i===73?1:i===74?u:i===79?.5:i===85?.54+.46*cue:u
    if(j<3){
     // Paths physically intersect at the occlusion, then diverge.
     const original=i===86?1:0
     const a=j===original
     x=(a?-28+56*c:27-55*c)+(i===69?30:3)
     y=a?17-34*c:(j===2?-19+38*c:-7+25*c)
     z=a?-7:6
     heading=a?.18:Math.PI-.18
     if(i===69&&a){x=37;y=21}
     if(i===84&&a){x=-26+52*c;y=6-11*c}
     if(i===86&&a)x=5*sin(6*u)
    }else{x=mid+((j-3)%3-1)*24;y=(j%2?20:-20);z=-4}
   }
   if(i===81&&j===0)unit*=reveal('blue')
   if(i===83&&j===0)unit*=.52+.48*cue
   if((i===95||i===96)){x=-30+30*(j%4);y=12-24*Math.floor(j/4)}
   if(i===98&&j===1){x-=15*cue;y+=10*cue}
   if(i===100&&j===0){x+=46*cue;y+=4*cue}
   if(i===105&&j===0)x+=36*(1-cue)
   if(colorPair){
    if(j<=1){
     const mix=i===109?cue:i===116?1-cue:1
     x=15+(j?1:-1)*(12+31*mix)
     y=(j?-1:1)*14*mix
     if(between(111,115)){
      const h=i===115?1-u:i===111?.42*u:i===112?.42+.58*u:1
      x=15+(j?1:-1)*(43-86*h);y=(j?-1:1)*13
      heading=j?Math.PI-.17:.17;z=6
     }
    }else{x=15+((j-2)%3-1)*19;y=8-16*Math.floor((j-2)/3);z=-5}
   }
   if(half){
    x=mid+(j%4-1.5)*(hunt?18:26)
    y=j<4?12:-12
    if(i===120&&j>=4)unit*=cue
    if(i===119&&j>=4)unit=0
    if(i===118&&j<4){x+=6*sin(5*u+j);y+=5*cos(5*u+j)}
   }
   if(finalRun&&j===0){const p=i===154?reveal('underneath'):i>=155?1:0;y-=12*p;x-=8*p}
   if(missed){
    const scatter=step(-.6,.15,beat)
    y+=(y>=0?1:-1)*scatter*(12-Math.abs(y)*.35)
    x+=scatter*(j%2?11:-9);z+=j%2?5:-5
    heading=j%2?.17:Math.PI-.17;tilt=(j%2?1:-1)*rush*.18
   }
   if(caught&&j===target)unit*=1-capture
   if(i===61&&j===2)unit=0
   const v=j<b?blue[j]:silver[j-b]
   points.push({x,y,z,unit})
   swim(v,x,y,z,unit,heading,j,tilt)
  }
  let bx=split?69:n?55:22,by=0,bz=1,bs=split?25:n?37:64
  let angle=Math.PI-.19,gape=.14
  if(has(2,7,9,22,30,44,66,92,103,157,158))bs+=6
  if(i===2||i===7)bx-=2
  if(i===42){angle=.13+(Math.PI-.27)*cue;bx=46}
  if(i===44){bx-=50*cue;bz=5}
  if(i===51)angle+=.9
  if(i===69){by=-7;bx=39}
  if(caught){
   const p=points[target],a=step(-.57,0,t-at(i===58?'top':i===18?'caught':i===9?'catches':i===101||i===90?'catching':'catch'))
   bx+=(p.x+bs*.5-bx)*a;by+=(p.y+bs*.055-by)*a;bz=p.z+2
   gape=.2+.82*a*(1-capture)
  }else if(missed){
   bx=53-74*step(-.93,.7,beat);by=3*sin(5*u);bz=0;gape=.14+.82*rush
  }else if(has(0,1,2,4,7,8,14,37,150))gape=.83
  if(hunt){
   const v=bass[0]
   swim(v,bx,by,bz,bs,angle,17,.06*sin(timer*2),missed?.49:0)
   v.lip.position.y=-.086-.096*gape;v.gape.scale.y=.095*gape
  }
  if(split){
   swim(bass[1],-5,0,0,27,Math.PI-.17,26)
   swim(silver[14],-30,0,0,14*(i===47||i===61?0:1-step(-.13,.21,beat)),Math.PI-.19,27)
  }
  // A tangible hand points and a narrow circle marks the chosen individual.
  const q=has(7,91,92)&&n>2?2:has(73,98,112)?1:i===28?Math.min(n-1,Math.floor(u*n)):0
  let p=points[q]
  if(has(20,157))p=i===157?{x:bx,y:by,unit:bs}:{x:10,y:0,unit:24}
  if(p&&(watch||focus||has(7,13,59,85,96,100,105,130,142))){
   const fade=step(0,.16,u)*(1-step(.87,1,u))
   const r=Math.max(6,p.unit*.75)
   halo.visible=fade>.1;halo.position.set(p.x,p.y,9);halo.scale.set(r,r*.66,r)
   if(watch){
    pointer.visible=true
    pointer.position.set(p.x-r-5-12*(1-cue),p.y-1.5,11)
    pointer.scale.setScalar(fade)
   }
  }
 }
