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
 // Scientific illustration. The two sleep states switch separately. No
 // measured amplitudes, durations or invented experimental values are shown.
 const surface=document.createElement('canvas');surface.width=720;surface.height=340
 const c=surface.getContext('2d'),tex=new T.CanvasTexture(surface)
 tex.colorSpace=T.SRGBColorSpace
 const diagram=new T.Mesh(new T.PlaneGeometry(462,218),new T.MeshBasicMaterial({map:tex,transparent:true,fog:false,depthWrite:false}))
 stage.add(diagram);diagram.position.set(229,374,55)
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
 function drawBrain(i,t){
   c.clearRect(0,0,720,340)
   c.fillStyle='#12263f';c.beginPath();c.roundRect(6,6,708,328,72);c.fill()
   c.strokeStyle=i===8?'#ffce45':'#a3ede4';c.lineWidth=7;c.stroke()
   c.textAlign='center';c.fillStyle='#caf8f6';c.font='bold 37px sans-serif';c.fillText('Illustration',360,49)
   for(let k=0;k<2;k++){
     const side=k?1:-1,sl=t>=one&&(!k||t>=both),x=360+side*142
     c.save();c.translate(x,154);c.scale(side,1)
     c.fillStyle=sl?'#899cff':'#f9ba66'
     c.beginPath();c.moveTo(-106,60);c.bezierCurveTo(-139,-106,-72,-111,-18,-89)
     c.bezierCurveTo(38,-116,84,-64,86,-43);c.bezierCurveTo(145,-23,113,64,78,64)
     c.bezierCurveTo(54,119,-101,108,-106,60);c.fill()
     c.beginPath();c.strokeStyle=sl?'#525fc3':'#c17048';c.lineWidth=8
     c.moveTo(-74,-76);c.quadraticCurveTo(-24,-31,25,-61)
     c.moveTo(-82,15);c.quadraticCurveTo(-40,-21,89,-38)
     c.moveTo(6,86);c.quadraticCurveTo(-33,25,61,33);c.stroke();c.restore()
     c.strokeStyle='white';c.lineWidth=6;c.beginPath()
     if(t<one){
       for(let n=-125;n<=125;n++){
         const z=n*.106+8*t+k
         c.lineTo(x+n,286+sin(z)*13+cos(z*2.6)*11)
       }
     }else{
       c.fillStyle='#fff7da';c.font='bold 47px sans-serif';c.fillText(sl?'Asleep':i===8?'Awake?':'Awake',x,309)
     }
     c.stroke()
   }
   tex.needsUpdate=true
 }
 return (i,l,t,bird)=>{
   const depth=4.35,unit=depth*2*Math.tan(camera.fov*Math.PI/360)*camera.aspect/1000
   stage.position.copy(camera.localToWorld(V(0,0,-depth)))
   stage.quaternion.copy(camera.quaternion);stage.scale.setScalar(unit)
   const idea=step(think-.18,think+.26,t)*(1-step(lines[2].start-.05,lines[2].start+.25,t))
   dream.visible=idea>.001;dream.position.set(183,356,0);dream.scale.setScalar(Math.max(.001,idea*.94))
   const revisit=step(guess-.32,guess+.03,t),drop=step(land-.98,land,t)-revisit+step(again-.76,again,t)
   const doze=step(sleep-.25,sleep+.04,t)-revisit+step(nap-.25,nap,t)
   const fold=step(land-.03,land+.33,t)-revisit+step(again-.03,again+.28,t)
   const flaring=sin(Math.PI*drop)
   const rush=step(guess-.22,guess+.18,t)
   clockFace.position.set(-155,12,0);clockFace.scale.setScalar(Math.max(.001,rush))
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
   const displayBrain=step(measure-.47,measure+.04,t)*(1-step(lines[9].end-.26,lines[9].end,t))
   diagram.visible=displayBrain>.001
   diagram.scale.setScalar(Math.max(.001,displayBrain))
   if(diagram.visible)drawBrain(i,t)
   // Genuine flight continues even while the brain diagram is in view.
   const fly=step(lines[2].start-.2,lines[2].start+.36,t)
   const real=bird.a
   real.visible=fly>.001
   const path=t*1.23,relative=sin(path)*105
   const offset=step(watch+.15,watch+.85,t)*(1-step(night-.2,night+.5,t))
   const elevation=419+39*sin(t*1.91)-displayBrain*327-offset*44
   const side=109+relative*(1-.51*displayBrain)+displayBrain*77
   const v=V(side,elevation,0).applyQuaternion(camera.quaternion).multiplyScalar(unit)
   real.position.copy(stage.position).add(v)
   real.scale.setScalar(unit*(222-43*displayBrain+27*cos(path))*Math.max(.001,fly))
   real.quaternion.copy(camera.quaternion)
   real.rotateY(-Math.PI/2+1.21*cos(path));real.rotateZ(.13*cos(t*1.91));real.rotateX(.37*sin(path))
   bird.animate(t*12.6,.18+.78*step(-.35,.78,cos(t*2)))
   question.visible=t>=lines[4].start&&t<lines[5].start
   question.scale.setScalar(112+12*sin(t*7));question.position.set(-151,442,135)
   const proofSleep=step(air-.21,air+.1,t)*(1-step(measure-.8,measure-.38,t))
   const landing=step(finalSleep-.38,finalSleep+.27,t)
   const z=doze*idea+proofSleep+landing
   for(let j=0;j<3;j++){
     const letter=signs[j],size=z*(47+j*12)
     letter.visible=size>1;letter.scale.setScalar(Math.max(1,size))
     letter.position.set(landing?94+j*54:proofSleep?side-155+j*60:251+55*rush+j*41,
       (landing?242:proofSleep?elevation+104:386)+42*j+8*sin(4*t-j),135)
   }
   // Doug consults his wrist and scans under the brim. His feet keep
   // the original travel coordinate so the stage can still test contact.
   const scan=step(watch-.6,watch,t)*(1-step(night-.3,night+.33,t))
   const waiting=step(guess-.45,guess,t)*(1-step(again-.42,again,t))
   const dx=doug.a.position.x
   if(waiting>0)doug.targets[0]={target:V(dx+.03,1.41,.47),w:waiting}
   if(scan>0)doug.targets[1]={target:V(dx+.35,2.08,.36),w:scan}
   if(i===10){
     doug.pose({travel:dx,heading:Math.PI/2,walk:0,blink:landing,duck:.93*landing,
       lean:-.22*landing,tilt:-.54*landing,pitch:.51*landing,sway:.085*landing,
       left:.23,right:.25,gx:.4,gy:-.5})
     for(let j=0;j<2;j++)doug.targets[j]={target:V(dx+.29+j*.07,1.31,.29),w:landing}
   }
 }
}
