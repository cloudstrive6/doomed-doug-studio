// The imagined landing and the observation occupy separate spaces. All key
// times are read from this performance, including when a worker starts mid-line.
const birdStory=!wide&&shoreBird&&lines.length===11&&/frigatebird has to land to sleep/i.test(lines[0].text)
const birdTexts=birdStory?['Z','?','Illustration','Asleep','Awake','Awake?']:[]
const birdAct=birdStory?frigateStage():null
function birdBeat(i,l,t,bird){
 if(birdAct&&bird)birdAct(i,l,t,bird)
}
function frigateStage(){
 const white=0xfff9de,navy=0x132238,sea=0x27958f,orange=0xffaf31
 const stage=group(scene),dream=group(stage),nest=group(dream),clockFace=group(dream)
 const toe=[0x895132,0xbd7648]
 const cue=(i,word)=>lines[i].words.find(w=>w.w.toLowerCase().replace(/[^a-z]/g,'')===word)?.s??lines[i].start
 const think=cue(0,'thinks'),land=cue(0,'land'),sleep=cue(0,'sleep'),guess=cue(1,'guessing')
 const again=cue(1,'land'),nap=cue(1,'nap'),watch=cue(2,'watch'),night=cue(3,'night')
 const asleep=cue(4,'asleep'),air=cue(5,'sleep'),measure=cue(6,'recorded'),one=cue(7,'one')
 const other=cue(8,'other'),both=cue(9,'both'),finalSleep=cue(10,'asleep')
 // The sandbar meets the sea below the soles. Pebbles and shells leave the walking lane clear.
 const spit=group(root,1,0,0)
 ball(spit,0xf4c276,0,-.37,0,6.4,.371,1.59)
 box(spit,0xf4c276,0,-.045,0,3.5,.09,.7)
 for(let j=0;j<60;j++){
   const x=3.6*sin(j*7.38),z=(j%2?1:-1)*(.48+.58*(.5+.5*sin(4.5*j)))
   const y=-.373+.371*Math.sqrt(1-(x/6.4)**2-(z/1.59)**2)
   const r=j%7?.018:.062
   ball(spit,[0xcb7e47,0xffe9ad,0xe78767][j%3],x,y,z,r,r*.53,r*.67)
 }
 // Camera-relative geometry in thousandths of frame width. The clear band
 // below the upper labels starts at y=385. Soft dots lead back to his cap.
 function puff(p,x,y,z,r,h=r){
   ball(p,lit(navy),x,y,z,r+7,h+7,3)
   ball(p,lit(white),x,y,z+7,r,h,3)
 }
 puff(dream,0,0,-160,263,143)
 for(let j=0;j<10;j++){
   let a=j*Math.PI*.2
   ball(dream,lit(navy),204*cos(a),87*sin(a),-158,93,72,3)
   ball(dream,lit(white),204*cos(a),87*sin(a),-151,86,65,3)
 }
 ball(dream,lit(white),0,0,-143,241,127,4)
 puff(dream,-298,24,-132,34);puff(dream,-374,17,-131,21);puff(dream,-422,-12,-130,12)
 ball(nest,lit(0xf7bb55),0,-88,-56,185,29,40)
 ball(nest,lit(0xb78044),0,-73,-15,89,10,31)
 for(let j=-1;j<2;j++)ball(nest,lit(sea),-134+j*12,-55,-12,8,24,7).rotation.z=-j*.56
 // The close-up bird has independently folding wings, compressed ankles,
 // a nodding head and animated eyelids. Its feet stay planted on the sand.
 const chick=group(nest),neck=group(chick,48,11,0),arms=[],legs=[]
 ball(chick,0x27334a,-6,0,0,75,36,30)
 ball(chick,0xfaf3d9,14,-15,4,46,19,28)
 for(let k of [-1,1]){
   ball(chick,0x1c2e42,-96,7+k*9,0,57,6,9).rotation.z=-k*.18
   const elbow=group(chick,5,12,k*23)
   ball(elbow,0x394b63,-48,1,0,63,16,7)
   const wrist=group(elbow,-85,0,0)
   for(let j=0;j<4;j++)ball(wrist,0x25364c,-28+j*2,j*6,0,43,5,5).rotation.z=-.16*j
   arms.push({elbow,wrist,k})
   const foot=group(chick,k*18,-26,7)
   rod(foot,toe[k===1?1:0],[0,0,0],[0,-23,0],4)
   rod(foot,orange,[-4,-23,0],[16,-23,0],4)
   legs.push(foot)
 }
 ball(neck,0x24344b,8,9,0,34,31,30)
 ball(neck,orange,58,6,0,35,7,7)
 rod(neck,orange,[89,6,0],[89,-4,0],4)
 const open=group(neck,14,15,27),closed=group(neck,14,15,30)
 ball(open,lit(white),0,0,0,13,13,5);ball(open,lit(navy),4,1,5,8,8,3)
 for(let k of [-1,1])rod(closed,lit(white),[0,-4,0],[k*11,1,0],2.6)
 for(const [r,c,z] of [[65,navy,0],[57,white,4]])ball(clockFace,lit(c),0,0,z,r,r,3)
 for(let j=0;j<12;j++)ball(clockFace,lit(navy),46*cos(j*Math.PI/6),46*sin(j*Math.PI/6),10,3.5)
 const long=group(clockFace),short=group(clockFace)
 rod(long,lit(sea),[0,0,11],[0,40,11],4);rod(short,lit(navy),[0,0,12],[0,28,12],6)
 ball(clockFace,lit(orange),0,0,18,7)
 // A moving, schematic cutaway. Paired ridges and traveling light carry the state.
 const portal=group(stage),brain=group(portal),halves=[],pulses=[]
 const interior=ball(portal,lit(0x09152e),0,0,-280,1430,1480,120)
 const pivot=group(doug.a)
 pivot.add(doug.body)
 const cushion=group(root)
 ball(cushion,0xe5a566,0,-.01,0,.73,.116,.5)
 ball(cushion,0xffdca0,0,.016,0,.64,.11,.46)
 const shade=ball(cushion,lit(0x976344),.13,.112,0,.43,.016,.31)
 const contour=group(root)
 ball(contour,0xf1bc75,0,-.006,0,.9,.12,.61)
 function tag(txt,w,h,col=white){
   const cv=document.createElement('canvas');cv.width=768;cv.height=160
   const c=cv.getContext('2d')
   c.fillStyle='#0a1d38';c.beginPath();c.roundRect(3,3,762,154,65);c.fill()
   c.font='bold 105px sans-serif';c.fillStyle=col;c.textAlign='center';c.textBaseline='middle';c.fillText(txt,384,86,700)
   const tx=new T.CanvasTexture(cv);tx.colorSpace=T.SRGBColorSpace
   const mesh=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:tx,transparent:true,fog:false,depthWrite:false}))
   portal.add(mesh);return mesh
 }
 const key=tag('Illustration',308,56,'#aceafa');key.position.set(0,374,100)
 for(const sign of [-1,1]){
   const h=group(brain,sign*158,15,0)
   const mat=new T.MeshStandardMaterial({color:0xf9a751,roughness:.46,emissive:0x8f320a,emissiveIntensity:.54})
   ball(h,mat,0,0,0,151,235,125)
   for(let j=0;j<6;j++){
     const y=163-j*65
     const u=1-.32*(y/175)**2
     for(let k=0;k<3;k++){
       const x=(k-1)*81*u+9*sin(j*4.1+k)
       const z=111-28*(x/91)**2-37*(y/172)**2
       const v=ball(h,mat,x,y+14*sin(j+k*2),z,(53+j%2*9)*u,52,46)
       v.rotation.z=sign*(.64*sin(j*1.78+k))
     }
     const pts=[]
     for(let k=0;k<=10;k++){
       const x=(k-5)*22*u
       pts.push(V(x,y+19*sin(.87*k+j*1.9),143-24*(x/91)**2-39*(y/172)**2))
     }
     const ridge=new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts),32,17,8,false),mat)
     h.add(ridge)
   }
   const shape=new T.BufferGeometry()
   const trace=new T.BufferAttribute(new Float32Array(120*3),3)
   shape.setAttribute('position',trace)
   const wave=new T.Line(shape,new T.LineBasicMaterial({color:0x89fff5,fog:false}))
   wave.frustumCulled=false;portal.add(wave)
   wave.position.set(sign*179,295,145)
   const tags=['Awake','Asleep','Awake?'].map((x,k)=>tag(x,312,79,k===1?'#b9ddff':'#ffde88'))
   for(const m of tags)m.position.set(sign*179,-290,125)
   halves.push({h,mat,tags,sign,trace})
   for(let k=0;k<5;k++){
    const dot=ball(h,lit(0xfff9ce),0,0,160,9)
    pulses.push({dot,k,sign})
   }
 }
 for(let j=0;j<40;j++){
   const a=j*2.4,r=430+(j%7)*58
   const x=cos(a)*r,y=sin(a)*r
   const c=lit(j%2?0x1f6186:0x283e6d)
   ball(portal,c,x,y,-105,4+j%8)
   rod(portal,c,[x,y,-105],[x*.79-28,y*.79+13,-135],2.4)
 }
 const scopes=group(stage)
 for(const sign of [-1,1]){
   ring(scopes,lit(0x0c2037),sign*173,0,0,236,17)
   for(let k=-2;k<=2;k++)box(scopes,lit(white),sign*173+34*k,-154,1,3,k?14:29,3)
 }
 const flightDust=Array.from({length:20},(_,j)=>ball(stage,lit(0xebeaf8),0,0,-40,20+j%6*12,2.4,2))
 const eyeZoom=cue(6,'brain')
 function actBrain(i,t,amount){
   portal.visible=amount>.001
   if(!portal.visible)return
   portal.position.set(0,0,680)
   portal.scale.setScalar(Math.max(.001,amount*.85))
   const left=step(one-.25,one+.48,t),right=step(both-.12,both+.35,t)
   brain.rotation.y=.39*sin((t-eyeZoom)*1.52)*(1-right)+.12*cos(t)
   brain.rotation.z=.09*cos(t*1.46)
   const close=step(one-.8,one,t)-step(other-.8,other,t)
   brain.position.x=57*close-52*(step(other-.4,other+.33,t)-right)
   brain.scale.setScalar(1+.09*close+.024*sin(2.2*t))
   for(const {mat,h,tags,sign,trace} of halves){
     const sl=sign<0?left:right
     const guess=i===8&&sign>0
     for(let j=0;j<120;j++){
       const z=.38*j-11*t+sign
       trace.setXYZ(j,2.5*(j-60),(1-sl)*(12*sin(z)+6*cos(z*2.45)+5*sin(z*3.67))+sl*19*sin(j*.122-3.5*t),0)
     }
     trace.needsUpdate=true
     mat.color.setHex(0xff906a).lerp(new T.Color(0x799bfd),sl)
     mat.emissive.setHex(0x873409).lerp(new T.Color(0x272e7f),sl)
     mat.emissiveIntensity=.5+.22*sin(t*(sl>.5?2:8))
     h.position.x=sign*(159+18*sin(Math.PI*left)+24*sin(Math.PI*right))
     const mode=sl>.5?1:guess?2:0
     tags.forEach((m,k)=>m.visible=t>=one-.32&&k===mode)
   }
   for(const {dot,k,sign} of pulses){
     const sl=sign<0?left:right, pos=(t*(1-.78*sl)+k*.2)%1
     dot.position.set(68*sin(11*pos+sign),pos*348-174,164)
     dot.scale.setScalar((1-.52*sl)*(5+10*sin(Math.PI*pos)))
   }
 }
 function text(p,word){
   const cv=document.createElement('canvas');cv.width=cv.height=128
   const pen=cv.getContext('2d');pen.font='900 104px sans-serif';pen.textAlign='center'
   pen.lineWidth=16;pen.strokeStyle='#132238';pen.strokeText(word,64,102)
   pen.fillStyle='#fff4aa';pen.fillText(word,64,102)
   const m=new T.CanvasTexture(cv);m.colorSpace=T.SRGBColorSpace
   const panel=new T.Mesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({map:m,transparent:true,fog:false,depthWrite:false}))
   p.add(panel);return panel
 }
 const signs=[text(stage,'Z'),text(stage,'Z'),text(stage,'Z')],question=text(stage,'?')
 return (i,l,t,bird)=>{
   const depth=4.35,unit=depth*2*Math.tan(camera.fov*Math.PI/360)*camera.aspect/1000
   stage.position.copy(camera.localToWorld(V(0,0,-depth)))
   stage.quaternion.copy(camera.quaternion);stage.scale.setScalar(unit)
   const idea=step(think-.18,think+.26,t)*(1-step(lines[2].start-.05,lines[2].start+.25,t))
   dream.visible=idea>.001;dream.position.set(163,366,0);dream.scale.setScalar(Math.max(.001,idea*.96))
   const revisit=step(guess-.32,guess+.03,t),drop=step(land-.98,land,t)-revisit+step(again-.76,again,t)
   const doze=step(sleep-.25,sleep+.04,t)-revisit+step(nap-.25,nap,t)
   const fold=step(land-.03,land+.33,t)-revisit+step(again-.03,again+.28,t)
   const flaring=sin(Math.PI*drop)
   const rush=step(guess-.22,guess+.18,t)
   clockFace.position.set(-151,12,0);clockFace.scale.setScalar(Math.max(.001,rush*(1+.53*sin(Math.PI*step(guess,again,t)))))
   long.rotation.z=-5*t;short.rotation.z=-t*.46
   nest.position.x=67*rush
   chick.position.set(-86*(1-drop),49-62*drop-14*doze,0)
   neck.rotation.z=-.48*doze+.08*flaring
   open.visible=doze<.56;closed.visible=!open.visible
   for(const {elbow,wrist,k} of arms){
     elbow.rotation.z=(1-fold)*(-.58+.39*cos(t*14+k*.7)-.3*flaring)+.13*fold
     wrist.rotation.z=(1-fold)*(.23+.27*sin(14*t))-.31*fold
     wrist.scale.x=1-.72*fold
   }
   for(const foot of legs)foot.scale.y=.22+.8*drop-.61*doze
   const inside=step(eyeZoom-.37,eyeZoom+.11,t)*(1-step(both+.74,both+1.16,t))
   const punch=step(measure-1.1,eyeZoom-.02,t)*(1-step(both+1.04,lines[9].end,t))
   const follow=step(lines[3].end-.9,lines[4].start+.45,t)*(1-step(both+.75,lines[9].end,t))
   const scope=step(watch-.57,watch+.05,t)*(1-step(night-.86,night-.19,t))
   scopes.visible=scope>.02;scopes.position.set(0,288,470);scopes.scale.setScalar(Math.max(.001,scope))
   const fly=step(lines[2].start-.2,lines[2].start+.36,t)
   const real=bird.a
   real.visible=fly>.001&&inside<.99
   const path=t*1.23
   const home=step(lines[9].end-.3,lines[10].start+.4,t)
   const finalPass=step(cue(10,'beach'),lines[10].end,t)
   const elevation=(390+48*sin(t*1.91)-100*scope-80*follow+19*home)*(1-punch)
   const side=(91+113*sin(path))*(1-home)*(1-follow)+(home*(-303+603*finalPass)+follow*42*sin(t*2))*(1-punch)
   const size=230+30*cos(path)+61*scope+follow*(385+112*sin(2.2*t))+home*(62+42*sin(finalPass*Math.PI))+3650*punch**3
   real.quaternion.copy(camera.quaternion)
   real.rotateY((-Math.PI/2+1.21*cos(path))*(1-follow)*(1-home)+follow*.35*sin(path)*(1-punch))
   real.rotateZ(.11*cos(t*1.91)*(1-punch));real.rotateX((.32*sin(path)+.34*follow)*(1-punch))
   real.scale.setScalar(unit*size*Math.max(.001,fly))
   const v=V(side,elevation,0).applyQuaternion(camera.quaternion).multiplyScalar(unit)
   const eye=V(.354,.112,.137).applyQuaternion(real.quaternion).multiplyScalar(unit*size*punch)
   real.position.copy(stage.position).add(v).sub(eye)
   bird.animate(t*11,.21+.69*step(-.35,.78,cos(t*2)))
   flightDust.forEach((dot,j)=>{
     dot.visible=follow>.1&&inside<.46
     dot.position.set(610-((t*220+j*119)%1220),97+(j*103)%634,-180)
     dot.scale.y=1.4*follow
   })
   actBrain(i,t,inside)
   question.visible=t>=lines[4].start&&t<lines[5].start
   question.scale.setScalar(120+14*sin(t*7));question.position.set(-229,493,135)
   const proofSleep=step(air-.22,air+.14,t)*(1-step(measure-.97,measure-.56,t))
   const landing=step(finalSleep-1.12,finalSleep+.1,t)
   const z=doze*idea+proofSleep+landing
   for(let j=0;j<3;j++){
     const letter=signs[j],size=z*(47+j*12)
     letter.visible=size>1;letter.scale.setScalar(Math.max(1,size))
     letter.position.set(landing?-282+j*54:proofSleep?side+155+j*52:251+55*rush+j*41,
       (landing?91:proofSleep?elevation+122:386)+48*j+8*sin(4*t-j),135)
   }
   const scan=step(watch-.6,watch,t)*(1-step(night-.3,night+.33,t))
   const waiting=step(guess-.45,guess,t)*(1-step(again-.42,again,t))
   const dx=doug.a.position.x
   if(waiting>0)doug.targets[0]={target:V(dx+.03,1.41,.47),w:waiting}
   if(scan>0)doug.targets[1]={target:V(dx+.35,2.08,.36),w:scan}
   // Lower the hips, then rotate the upper body around the hip joint until the cheek rests on sand.
   const sit=step(finalSleep-1.4,finalSleep-.62,t)
   const lean=step(finalSleep-1.06,finalSleep+.04,t)
   pivot.rotation.z=1.29*lean
   pivot.position.set(-.38*sit,.888-.60*sit,0).sub(V(0,.888,0).applyQuaternion(pivot.quaternion))
   cushion.visible=contour.visible=t>lines[9].start
   cushion.position.set(dx-1.41,0,0);contour.position.set(dx-.51,0,0)
   if(sit>0){
     doug.a.rotation.y*=1-sit
     doug.pose({travel:dx,heading:Math.PI/2,walk:0,blink:sit,tilt:.14*landing,pitch:.17*landing,
       sway:.012*sin(t*2),left:.25,right:.23,gx:0,gy:0})
     for(let j=0;j<2;j++)doug.targets[j]={target:V(dx-1.15-.14*j,.19+.04*j,.32+.06*j),w:lean}
   }
 }
}
