// Reusable Tideframe performance. Stage inputs are data from the checked plan.
const config=window.config, lines=config.lines
export const frames=config.total/2,shutter=()=>0
export const words=lines.flatMap(l=>l.words.map((w,j)=>[30*w.s,30*w.e,w.w,j===l.action]))
export function build(api){
 const {T,V,root,scene,group,ball,box,rod,ring,keeper,light,hemi,rim,sunLight,practical,cam,mat,lit,step,cl,sin,cos}=api
 const wide=config.width>config.height
 // Habitat follows the subject and the story, independently of the shot's lighting preset.
 const waterAnimal=v=>['fish','shark','eel','octopus','jelly'].includes(v.kind)
 const shoalStory=lines.some(l=>l.subjects.filter(waterAnimal).length>=5)
 const shoreBird=lines.some(l=>l.scene.set==='beach')&&lines.some(l=>l.subjects.some(v=>v.kind==='bird'))
 const isDive=l=>l.subjects.some(waterAnimal)
  ?(shoalStory||!(['sky','beach'].includes(l.scene.set)&&l.subjects.some(v=>v.kind==='fish'&&['drop','fly'].includes(v.motion))))
  :shoalStory&&l.subjects.length===0
 const isCoast=l=>!isDive(l)&&(l.scene.set==='beach'||shoreBird&&['sky','night'].includes(l.scene.set))
 const habitat=l=>isDive(l)?'lagoon':isCoast(l)?'shore':l.scene.set
 // Absolute-time camera marks keep adjacent cloud segments on one continuous path.
 const marks=lines.map((l,i)=>{
  const s=l.scene,dir=(s.doug?.x??.34)<.5?1:-1
  const [fx,fy]=s.focus||[.5,.5],detail=cl(((s.zoom||1)-1)/.8)
  const low=l.event==='duck'||l.event==='impact',track=l.event==='move'
  const side=cl(fx)-.5
  const shoal=l.subjects.length>=5
  if(isDive(l)&&wide){
   // Track the school laterally. A low two-shot holds the predator's eyeline.
   const sideAngle=[-.29,.06,.28,.16,-.24,-.1][i%6]
   const lens=shoal?(low?4.28:5.12-.73*detail):4.64-.78*detail
   return {time:l.words[l.action].s,values:[
    dir*(shoal?1.08:.78),1.47+.09*sin(i*1.37),lens,
    dir*(track?-.3:sideAngle),low?-.115:track?.075:.18*cos(.91*i),
    (shoal?42:41)-1.6*detail]}
  }
  if(isCoast(l)&&shoreBird){
   return {time:l.words[l.action].s,values:[
    dir*(wide?.65:.49),1.56+.1*sin(i), (wide?5.6:7.34)-.8*detail,
    dir*(low?-.26:track?.29:.18*cos(i)),track?-.12:.13*cos(i*.71),41-detail]}
  }
  return {time:l.words[l.action].s,values:[
   dir*(wide?.57:.46)+side*(wide?.4:.18),1.45+(.5-cl(fy))*.23,
   (wide?5.54:7.12)-(wide?1.18:1.17)*detail,
   dir*(track?-.38:low?.32:.12)+side*.25,low?-.055:track?.18:.22,
   41-2*detail]}
 })
 const opening=marks[0].values.slice()
 opening[2]+=.48;opening[3]=Math.max(-.37,opening[3]-.21)
 marks.unshift({time:Math.min(-.01,marks[0].time-.86),values:opening})
 const ending=marks.at(-1).values.slice()
 ending[2]+=.44;ending[3]=Math.min(.37,ending[3]+.21)
 marks.push({time:Math.max(config.total/60,marks.at(-1).time+.65),values:ending})
 function framing(t){
  const k=Math.min(marks.length-2,Math.max(0,marks.findLastIndex(m=>m.time<=t)))
  const a=marks[k],z=marks[k+1],q=step(a.time,z.time,t)
  return a.values.map((v,j)=>v+(z.values[j]-v)*q)
 }
 const doug=keeper(root,false,0xffb522)
 const scuba=group(doug.head),pack=group(doug.body||doug.a),swimFins=[]
 const rubber=0x102942
 // Preserve the cap and animated face. The pressure mask is just the gasket
 // and highlights, leaving pupils and expressions fully readable.
 const mask=ring(scuba,rubber,0,.04,.506,.314,.022);mask.scale.y=.55
 const gleamMask=ring(scuba,lit(0xa6efff),0,.04,.509,.285,.008);gleamMask.scale.y=.535
 ball(scuba,rubber,0,-.213,.475,.101,.08,.058)
 ball(scuba,0x49cfc6,0,-.213,.528,.066,.05,.021)
 for(let k of [-1,1]){
  rod(scuba,rubber,[k*.31,.05,.497],[k*.511,.03,.034],.023)
  ball(pack,0x5fa9b5,.109*k,.346,-.212,.119,.41,.127)
  if(doug.feet)swimFins.push(box(doug.feet[k>0?1:0],0x0baaaa,0,.041,.254,.237,.038,.398))
 }
 rod(scuba,rubber,[-.05,-.22,.47],[-.37,-.33,.25],.032)
 rod(scuba,rubber,[-.37,-.33,.25],[-.34,-.34,-.19],.032)
 light(0,0,1.1);practical.intensity=1.55
 const backgrounds={}, subjects=new Map(),ink=0x132238
 const colors={studio:0x25426a,home:0x925d45,jungle:0x15564a,ocean:0x075575,beach:0x389caa,desert:0xd88647,
  city:0x596d8d,swamp:0x235f54,cave:0x332d4e,sky:0x66a6ca,night:0x132342,skin:0xb35655,body:0x912e46}
 const colors2={jungle:0x64b344,ocean:0x31bac4,swamp:0x629f3c,beach:0xf9c559,desert:0xe9b75b,skin:0xf2a081,body:0xcc4c48}
 const waters=new Set(['beach','swamp','shore'])
 if(lines.some(l=>waters.has(habitat(l))))api.ocean(21,-.16)
 const particles=[]
 for(let j=0;j<28;j++)particles.push(ball(root,lit(0xcef9dd),0,0,0,.006+.004*(j%4)))
 // One water volume stays in world space. The moving floor caustics and the
 // surface use the same phase, so a cut to a closer lens preserves wave motion.
 const clock={value:0},deep={value:0},dusk={value:0}
 const fronds=[],pearls=[],celestial=[]
 function veil(parent,mode,x,y,z,w,h,rot=0){
  const shader=new T.ShaderMaterial({
   side:T.DoubleSide,uniforms:{clock,deep,dusk},defines:{MODE:mode},
   vertexShader:`varying vec3 pt;
    void main(){pt=(modelMatrix*vec4(position,1.)).xyz;
     gl_Position=projectionMatrix*viewMatrix*vec4(pt,1.);}`,
   fragmentShader:`varying vec3 pt; uniform float clock,deep,dusk;
    float band(vec2 p,float t){
     float a=sin(1.6*p.x+sin(2.1*p.y+t)+t*.73);
     float b=sin(2.6*p.y+sin(p.x-t*.7)-t*.51);
     return pow(max(.0,1.-abs(a+b)),7.);
    }
    void main(){
     float t=clock*.87; vec3 c;
     #if MODE==0
      float f=smoothstep(-.85,5.7,pt.y);
      float x=pt.x+.49*pt.y;
      float rays=pow(.5+.5*sin(1.9*x+.4*sin(.77*x+t*.25)),5.)+
       .28*pow(.5+.5*sin(7.8*x+.3*t),3.);
      c=mix(vec3(.004,.033,.082),vec3(.035,.53,.59),f);
      c+=vec3(.11,.21,.19)*rays*f;
      c+=vec3(.15,.3,.23)*smoothstep(3.8,5.1,pt.y)*band(vec2(x,pt.y*3.),t);
      c=mix(c,c*vec3(.49,.68,.93),deep);
     #elif MODE==1
      vec2 p=pt.xz+vec2(.28*sin(t+pt.z),.24*sin(.75*t+pt.x));
      float caustic=band(p*1.55,t)+.45*band(p*2.7,-t);
      c=mix(vec3(.015,.19,.26),vec3(.018,.081,.15),deep);
      c+=vec3(.05,.17,.13)*caustic;
      c+=.015*sin(8.*pt.z+sin(pt.x*1.86));
      c=mix(c,vec3(.004,.048,.095),smoothstep(2.,11.,abs(pt.z)));
     #elif MODE==2
      float ripples=band(pt.xz*1.85,t)+.4*band(pt.zx*2.72,-t*.78);
      c=(vec3(.05,.49,.59)+vec3(.35,.55,.49)*ripples)*(1.-deep*.43);
     #else
      float y=smoothstep(-.2,9.,pt.y);
      c=mix(mix(vec3(1.,.54,.29),vec3(.072,.49,.78),y),
            mix(vec3(.115,.192,.41),vec3(.009,.029,.11),y),dusk);
     #endif
     gl_FragColor=vec4(c,1.);
     #include <tonemapping_fragment>
     #include <colorspace_fragment>
    }`})
  const panel=new T.Mesh(new T.PlaneGeometry(w,h),shader)
  panel.position.set(x,y,z);panel.rotation.x=rot;parent.add(panel)
 }
 function reef(g){
  veil(g,0,0,2,-9,54,27)
  veil(g,1,0,-.06,0,54,28,-Math.PI/2)
  veil(g,2,0,4.38,0,54,28,Math.PI/2)
  for(let j=0;j<25;j++){
   const x=(j*7.31)%23-11.5,z=-3.4-j%5*.99,h=.25+.89*(1+sin(7.7*j))
   const rock=ball(g,j%2?0x175a68:0x206973,x,-.2,z,1.12,h*.68,.7)
   rock.rotation.z=sin(2*j)*.24
   if(j%3===1)continue
   const stem=group(g,x,0,z+.59)
   fronds.push(stem)
   for(let k=-1;k<=1;k++){
    const f=ball(stem,k===0?0x14876f:0x3ab790,.26*k,h*.51+.12,0,.108,.27+h*.53,.054)
    f.rotation.z=-k*.28
   }
  }
  for(let j=0;j<28;j++){
   const sign=j%2?1:-1
   const x=sign*(1.92+.24*(j%11)),z=.88-j%4*.46
   const rock=ball(g,j%3?0x3a8091:0x7fbab1,x,-.04,z,.28+.18*sin(j),.18+.13*cos(j),.28)
   rock.rotation.z=.47*sin(j*7.21)
   if(j%4===0){
    const stem=group(g,x,.07,z);fronds.push(stem)
    for(let k=-1;k<=1;k++){
     const f=ball(stem,k===0?0xf68258:0xeb4e61,k*.112,.22,.04*k,.055,.25+.065*cos(j+k),.05)
     f.rotation.z=-k*.38
    }
   }
  }
  const glass=new T.MeshBasicMaterial({color:0xbdeeff,transparent:true,opacity:.55,depthWrite:false})
  for(let j=0;j<24;j++){
   const b=group(g)
   ring(b,glass,0,0,0,.028,.0035);ball(b,0xdbffff,-.009,.013,.008,.006)
   pearls.push(b)
  }
 }
 function shore(g){
  veil(g,3,0,6,-13,58,31)
  for(let j=0;j<22;j++){
   const x=(j*8.41)%26-13
   if(Math.abs(x)<1.6)continue
   ball(g,0x264857,x,-.31,-10-(j%3),3,.34+.57*(1+sin(j*7.5)),1.5)
  }
  const moon=ball(g,lit(0xfff4ce),3.34,4.71,-10.4,.63);celestial.push(moon)
  for(let j=0;j<55;j++)celestial.push(ball(g,lit(0xe6f6ff),((j*8.93)%24)-12,1.56+(j*3.73)%8,-10,.013+.01*(j%3)))
  for(let sign of [-1,1]){
   const x=sign*5.4
   rod(g,0x663925,[x,-1,-4],[x-sign*.62,2.06,-4],.125)
   for(let j=0;j<7;j++){
    const leaf=ball(g,j%2?0x205e51:0x398a62,x-sign*.62+.45*cos(j),2.12+.16*sin(j),-4+.28*sin(j),.72,.105,.24)
    leaf.rotation.set(.05,Math.sin(j)*.9,.36*cos(j))
   }
  }
 }
 for(const name of new Set(lines.map(habitat))){
  const g=group(root),base=colors[name],accent=colors2[name]||0x5380a1
  backgrounds[name]=g
  if(name==='lagoon'){reef(g);continue}
  if(!base&&name!=='shore')throw Error('No stage for set')
  if(waters.has(name)){
   // Leave open water on both sides of the landing for contact and reflections.
   if(!(name==='shore'&&/frigatebird has to land to sleep/i.test(lines[0].text)&&lines.length===11)){
   const boards=name==='shore'&&shoreBird?16:2
   for(let j=-boards;j<=boards;j++)box(g,j%2?0xb76631:0xe69750,.234*j,-.05,0,.227,.1,1.85)
   for(let j of [-1,1])rod(g,0x623c31,[.47*j,-1,.74],[.47*j,.12,.74],.087)
   }
  }else box(g,mat(accent,.64),0,-.13,0,75,.26,50)
  if(!waters.has(name))box(g,base,0,2,-15,90,40,.24)
  if(name==='shore'){shore(g);continue}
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
 function foil(parent,color,vertices){
  // Two-sided polygonal fins and flight feathers. Points follow the leading
  // edge out to the tip, then the trailing edge back to the joint.
  const geometry=new T.BufferGeometry()
  geometry.setAttribute('position',new T.Float32BufferAttribute(vertices.flat(),3))
  const index=[]
  for(let k=1;k+1<vertices.length;k++)index.push(0,k,k+1)
  geometry.setIndex(index);geometry.computeVertexNormals()
  const o=new T.Mesh(geometry,new T.MeshStandardMaterial({color,side:T.DoubleSide,roughness:.57}))
  parent.add(o);return o
 }
 function swimmer(a,skin,accent,kind){
  // Continuous spindle with a moving peduncle. The wave originates behind
  // the rigid head, reaches the tail later, and increases towards the fork.
  const mesh=new T.SphereGeometry(1,20,12)
  const pos=mesh.attributes.position
  const rest=[]
  for(let j=0;j<pos.count;j++){
   const x=pos.getX(j),k=.77+.36*x
   const y=.276*k*pos.getY(j),z=.206*k*pos.getZ(j)
   const u=cl((.24-x)/1.24)
   pos.setXYZ(j,.52*x,y,z)
   rest.push([u*u,.146*u*u,z])
  }
  mesh.computeVertexNormals()
  const body=new T.Mesh(mesh,new T.MeshStandardMaterial({color:skin,roughness:.29,metalness:.14,emissive:skin,emissiveIntensity:.12}))
  a.add(body)
  const tail=group(a,-.456,0,0),flippers=[]
  for(const k of [-1,1]){
   foil(tail,skin,[[0,.016*k,0],[-.305,.237*k,0],[-.21,0,0],[.024,-.02*k,0]])
   foil(tail,accent,[[-.06,.031*k,.004],[-.278,.182*k,.004],[-.21,.018*k,.004]])
   const fin=group(a,.027,-.045,k*.134)
   foil(fin,accent,[[.043,.023,0],[-.194,-.14,.087*k],[-.133,-.006,.063*k]])
   flippers.push(fin)
   ball(a,0xfffdf2,.304,.062,.139*k,.082,.086,.037)
   ball(a,ink,.332,.062,.171*k,.047,.054,.018)
   ball(a,lit(0xffffff),.344,.087,.187*k,.012)
   ball(a,lit(0xe7fbfa,.8),.048,.073,.159*k,.118,.015,.009)
   if(kind==='shark')for(let j=0;j<3;j++)ball(a,ink,.17-j*.044,.007,.164*k,.009,.053,.008)
  }
  foil(a,skin,[[.11,.17,0],[-.144,kind==='shark'?.453:.328,0],[-.24,.153,0],[-.06,.154,0]])
  ball(a,accent,.159,-.126,0,.286,.082,.127)
  ball(a,ink,.479,-.043,0,.035,.011,.065)
  return (phase,power)=>{
   for(let j=0;j<rest.length;j++){
    const [delay,amp,z]=rest[j]
    pos.setZ(j,z+power*amp*sin(phase-delay*2.63))
   }
   pos.needsUpdate=true
   tail.position.z=power*.116*sin(phase-2.13)
   tail.rotation.y=power*.68*sin(phase-2.83)
   flippers.forEach((p,i)=>p.rotation.x=(i?1:-1)*(.2+.44*power*sin(phase*.56+.6)))
  }
 }
 function glider(a,skin,accent){
  const wings=[]
  ball(a,skin,-.033,0,0,.39,.147,.149)
  ball(a,0xfff0de,.109,-.064,0,.256,.085,.122)
  ball(a,skin,.294,.081,0,.148,.127,.121)
  ball(a,0xe1a55f,.481,.065,0,.167,.031,.039)
  rod(a,0xb96d26,[.621,.056,0],[.631,.022,0],.017)
  for(const k of [-1,1]){
   ball(a,0xfff6dc,.343,.111,.107*k,.04)
   ball(a,ink,.358,.113,.137*k,.026)
   foil(a,skin,[[-.267,.017,0],[-.731,.071,k*.236],[-.593,.019,k*.048]])
   const shoulder=group(a,0,.035,.086*k)
   foil(shoulder,skin,[[.093,.038,0],[.245,.012,k*.531],[-.042,-.025,k*.55],[-.231,0,0]])
   const wrist=group(shoulder,.05,0,k*.496)
   foil(wrist,skin,[[.196,.012,0],[-.206,-.025,k*.653],[-.265,-.028,k*.432],[-.119,0,0]])
   foil(wrist,accent,[[.112,.021,.029*k],[-.165,.004,.418*k],[-.078,.016,.047*k]])
   for(let f=0;f<4;f++)foil(wrist,skin,[[.042-f*.038,0,k*.146],[-.237-f*.06,-.016,k*(.685-f*.071)],[-.13-f*.042,.001,.126*k]])
   wings.push({shoulder,wrist,k})
  }
  return (phase,power)=>{
   for(const {shoulder,wrist,k} of wings){
    shoulder.rotation.x=-k*(.28+power*.69*sin(phase))
    wrist.rotation.x=k*(.24-power*.44*sin(phase-.95))
    wrist.rotation.y=k*(.09+.28*power*cos(phase-.25))
   }
  }
 }
 function animal({kind,color,color2}){
  const a=group(root),fallback={frog:0x87b82f,crab:0xff663b,shark:0x5593af,fish:0xffad16,jelly:0xff83b1,octopus:0x9d55bb,
   worm:0xe5916f,bee:0xffc848,larva:0xffefa4,blob:0xed7877,person:0xffbd8e,bird:0x45aadc,beast:0xc28d55,
   snake:0x5ca845,croc:0x688747,spider:0x49354c,mosquito:0x49354c,insect:0x86b743,fly:0x244a60,eel:0x514087}[kind]
  if(!fallback)throw Error('Missing native creature')
  const skin=color?parseInt(color.slice(1),16):fallback
  const accent=color2?parseInt(color2.slice(1),16):skin
  const parts=[],add=(o,axis,n,r,base=0)=>parts.push({o,axis,n,r,base})
  if(kind==='fish'||kind==='shark')return {a,parts,animate:swimmer(a,skin,accent,kind)}
  if(kind==='bird')return {a,parts,animate:glider(a,skin,accent)}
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
  if(kind==='mosquito')rod(a,ink,[.23,0,0],[.83,-.14,0],.02)

  for(let k of [-1,1]){
   ball(a,0xfff9ed,.21,.084,.174*k,.091)
   ball(a,ink,.258,.086,.215*k,.049)
   if(['fly','mosquito','insect'].includes(kind))
    add(ball(a,0xace8f0,-.11,.22,k*.26,.36,.058,.26),'xrot',0,k*.61,-k*.42)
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
 const joins=config.joins||[]
 const depthOf=l=>l.scene.set==='ocean'?.81:l.scene.set==='studio'?.46:.09
 const lightAt=l=>l.scene.set==='night'?1:l.scene.set==='sky'&&shoreBird?.66:0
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
 // INJECT_STORY_ACTORS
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
  const i=join&&join.kind==='pass'&&t>=join.mid&&t<join.cut?join.to:Math.max(0,lines.findLastIndex(l=>t>=l.start))
  const l=lines[i],s=l.scene,name=s.set
  const submerged=isDive(l),coast=isCoast(l),hab=habitat(l)
  clock.value=t
  const before=lines[Math.max(0,i-1)],ease=step(0,.73,t-l.start)
  deep.value=depthOf(before)+(depthOf(l)-depthOf(before))*ease
  dusk.value=lightAt(before)+(lightAt(l)-lightAt(before))*ease
  scuba.visible=pack.visible=submerged
  for(const fin of swimFins)fin.visible=submerged
  for(const p of celestial){
   p.visible=dusk.value>.1
   if(!p.userData.rest)p.userData.rest=p.scale.clone()
   p.scale.copy(p.userData.rest).multiplyScalar(step(.1,.96,dusk.value))
  }
  if(current!==i){current=i;labels(l)}
  frame=Math.round(2*f);active=l
  const hit=l.peak.reduce((v,n)=>Math.max(v,Math.exp(-(((frame-n)/7)**2))),0)
  const b=t-l.words[l.action].s,u=cl((t-l.start)/(l.end-l.start))
  const enter=step(-.34,0,b),settle=step(.09,.65,b),jolt=enter-settle
  const response=step(0,.14,b)-step(.19,.76,b)
  const x=(s.doug?.x??.34)<.5?-.54:.54,dir=x<0?1:-1
  const pose=s.doug?.pose||'worry',duck=pose==='hide'||l.event==='duck'
  const scare=pose==='shock'||l.event==='impact', calm=pose==='sleep'||(l.hold&&!submerged&&!shoreBird)
  const alarm=calm?0:scare?.18+.81*response:pose==='worry'?.41:.03
  const push=pose==='point'?enter*(1-.42*settle)*(1-step(-.27,0,t-l.end)):0
  for(const [k,g] of Object.entries(backgrounds))g.visible=k===hab
  scene.fog=new T.FogExp2(submerged?0x0e6682:coast?new T.Color(0x5197a4).lerp(new T.Color(0x20384e),dusk.value):colors[name],
   submerged?.046:coast?.043:.078+.018*sin(.32*t))
  hemi.intensity=.85+.19*cos(.61*t)
  rim.intensity=2.33+.72*sin(t*.71);sunLight.intensity=(name==='night'||name==='cave'?1.21:2.07)+.25*cos(t*.42)
  sunLight.color.setHex(['desert','beach','skin'].includes(name)?0xffd19e:0xe5f8ff)
  if(coast){
   sunLight.intensity=2.44-1.58*dusk.value
   sunLight.color.setHex(0xffdaa5).lerp(new T.Color(0x87baff),dusk.value)
   rim.intensity=2.67+1.23*dusk.value
  }
  if(submerged){
   sunLight.color.setHex(0xdefeff)
   sunLight.intensity=2.38;rim.intensity=2.65
   fronds.forEach((o,j)=>o.rotation.z=.124*sin(1.38*t+.41*j)+.053*cos(2.21*t+j))
   pearls.forEach((o,j)=>{
    const y=(.52*t+j*.639)%4.3
    o.position.set((j*4.73)%12-6+.136*sin(3*y+j),y,-.47-(j*5)%7)
    o.scale.setScalar(.43+.23*(j%5)+.083*y)
   })
  }
  particles.forEach((p,j)=>p.position.set(7*sin(j*6.7+.13*t),((j*.61+t*.21)%4.2),-3+2.76*cos(.34*t+j)))
  const anchored=typeof minnowStory!=="undefined"&&minnowStory
  const distance=anchored?0:l.travel+l.stride*step(0,1,u)
  const prev=lines[i-1],same=prev?.scene.set===name
  const turn=same&&((prev.scene.doug?.x??.34)<.5)!==(x<0)
  const facing=turn?dir*(2*step(0,.38,t-l.start)-1):dir
  const walking=l.stride&&!submerged?step(0,.15,u)*(1-step(.84,1,u)):0
  doug.a.position.set(distance,0,0)
  backgrounds[hab].position.x=coast&&shoreBird?Math.floor((distance+2.34)/4.68)*4.68:distance-(distance%2.34)*.05
  for(const p of particles)p.position.x+=distance
  doug.a.rotation.y=facing*.24+walking*.7
  const scull=submerged&&!l.hold?.24+.16*sin(2.66*t):0
  doug.pose({travel:distance,heading:Math.PI/2,walk:walking,look:facing*(.18+.43*step(-.46,-.17,b)),gx:facing*.78,gy:coast&&shoreBird?-.42:.1-.43*jolt,
   shock:alarm,happy:pose==='smile'?enter:0,blink:calm?1:undefined,say:scare?.48*response:0,
   duck:duck?enter:calm?.65:.21*jolt,tilt:-dir*.12*alarm,lag:.084*sin(13*b)*jolt,
   sway:dir*(.12*push-.17*jolt+.12*scull),lean:calm?-.18:-.15*jolt+.25*scull,
   left:.24+scull+(dir<0?1.41*push:0)+1.52*alarm,right:.23+scull+(dir>0?1.41*push:0)+1.47*alarm})
  for(const v of subjects.values())v.a.visible=false
  let tx=.86*dir,ty=1.47,wet=false
  const predator=l.subjects.findIndex(o=>o.kind==='fish'&&o.size>=1.2)
  const schoolSize=l.subjects.length-(predator<0?0:1)
  l.subjects.forEach((v,j)=>{
   const {a,parts,animate}=subjects.get(identity(v,j))
   a.visible=true
   const q=v.motion==='still'||l.hold?0:step(-.62,0,b)
   const scale=cl(v.size*.67)*(wide?1.35:1)*Math.min(1,2.1/Math.sqrt(l.subjects.length))*(!l.hold&&v.motion==='grow'?.28+.72*step(-.52,.48,b):1)
   const path=(v.to||v.from),dx=path[0]-v.from[0],dy=path[1]-v.from[1]
   const approach=!l.hold&&j===0&&l.event==='impact'&&v.motion!=='still'
   const reach=approach?.47+.55*(1-jolt):.94+.25*(j%4)
   const falling=!submerged&&!l.hold&&v.motion==='drop',dive=falling&&waters.has(name)&&v.kind==='fish'
   const height=falling?(.63+cl(1-v.from[1])*1.61)*(1-q)+(dive?-.16:.17)*q:cl(1-v.from[1]-dy*q)*1.61+.63
   const drift=l.hold||v.motion==='still'?0:step(0,.22,t-l.start)*(1-step(-.22,0,t-l.end))
   const px=dir*reach+(v.from[0]+dx*q-.5)*.56+drift*.065*sin(t*1.36+j)
   const py=Math.max(dive?-.72:.15,height-(dive?.51*step(0,.27,b):0)+(v.motion==='pounce'?.49*sin(Math.PI*q):drift*.066*sin(t*2+j)))
   const orbit=!l.hold&&v.motion==='orbit'
   let cx=px+(orbit?.36*cos(t*3):0),cy=py+(orbit?.34*sin(t*3):0)+.24*sin(1.7*j)+(j%3)*.076
   let cz=(v.layer==='back'?-.21:.18)-.26*Math.floor(j/4)
   let yawBody=dir>0?Math.PI-.24:.24,pitchBody=dive?-1.18*step(-.58,-.08,b):0,bank=0,unit=scale
   if(submerged&&v.kind==='fish'){
    const isHunter=j===predator
    const slot=j-(predator>=0&&j>predator?1:0)
    const activeSwim=!l.hold&&v.motion!=='still'
    const timer=l.hold?0:t,stroke=activeSwim?.78:.24
    const phase=timer*(isHunter?5.3:9.5)+1.94*j
    const follow=activeSwim?step(-.74,.07,b-.042*(slot%3)):0
    const accel=activeSwim?step(-.46,.02,b)-step(.07,.53,b):0
    const dxAim=Math.abs(dx)>.02?Math.sign(dx):-dir
    // Staggered bands move with the current. A delayed steering wave runs
    // through the shoal from the closest fish to the most distant one.
    if(isHunter){
     cx=dir*(wide?(schoolSize===0?1.28:2.47):1.08)-dir*.28*accel
     cy=1.52+.11*sin(timer*1.47)-dy*follow*.53
     cz=.12+.11*sin(timer*1.1)
     unit=wide?(schoolSize===0?1.05:.75):.7
    }else{
     const cols=schoolSize<=2?1:schoolSize<=6?2:schoolSize<=9?3:4
     const rows=Math.ceil(schoolSize/cols),row=Math.floor(slot/cols),col=slot%cols
     const count=Math.min(cols,schoolSize-row*cols)
     const spacing=wide?(cols>=4?.35:.445):.23
     const wave=timer*1.93-.35*col+.48*row
     const center=wide?(predator<0?1.44:1.27):.81
     cx=dir*(center+(col-(count-1)/2)*spacing+.07*sin(.82*row+.45*timer)+.06*cos(wave))
      +(dx*follow*.22+dxAim*accel*.062)
     cy=1.51+((rows-1)/2-row)*(rows>=4?.36:.415)+.062*sin(wave)-.072*cos(col*1.8+row)-dy*follow*.27
     cz=-.14+.102*sin(phase*.28)+.092*cos(wave*.6)
     unit=wide?(schoolSize===1?.53:schoolSize<=3?.43:schoolSize<=9?.305:.253):(schoolSize>4?.185:.34)
    }
    const heading=isHunter?-dir:dxAim
    yawBody=(heading<0?Math.PI-.18:.18)+.13*sin(phase-.24)+.26*accel
    pitchBody=.044*cos(phase*.35)+Math.atan2(-dy,Math.abs(dx)+.24)*accel
    bank=.14*sin(timer*2.1+j)+.28*accel
    animate(phase,l.hold?0:stroke+.38*accel)
   }else if(v.kind==='bird'){
    const glide=shoreBird||!l.hold&&v.motion==='fly'
    const time=glide?t:0,beat=time*12.64+j
    const flap=glide?.16+.84*step(.01,.72,sin(time*2.27+j)):0
    const direction=Math.abs(dx)>.02?Math.sign(dx):dir
    if(glide){
     const path=step(0,1,u),curve=sin(Math.PI*path)
     cx=dir*(wide?1.37:1.02)+(v.from[0]+dx*path-.62)*.56+.077*sin(1.58*time)
     cy=2.3+(cl(.62-v.from[1]-dy*path)-.16)*.61+.17*curve+.041*flap*cos(beat)
     cz=-.12+.23*cos(time*1.58)
     yawBody=direction<0?Math.PI-.54:.54
     pitchBody=cl(-dy+.34)-.32+.13*cos(Math.PI*path)
     bank=.34*sin(time*1.76)+.18
     unit=wide?.92:.77+.14*cl(v.size-1)
     if(shoreBird){
      // A bank crosses the sky on one continuous path, including over a sentence break.
      const flightPhase=time*.88-.65
      cx=dir*(wide?1.47:1.02)+.41*sin(flightPhase)
      cy=2.64+.17*sin(.77*time)+.044*flap*cos(beat)
      cz=.24+.62*cos(flightPhase)
      yawBody=Math.atan2(.62*sin(flightPhase),.41*cos(flightPhase))
      pitchBody=.09*sin(.77*time)
      bank=.29*sin(flightPhase)+.22
      unit=wide?1.1:.86+.07*sin(.54*time)
     }
    }
    animate(beat,flap)
   }else if(animate)animate(8.9*t,drift*.8)
   a.position.set(distance+cx,cy,cz)
   a.rotation.set(bank,yawBody,pitchBody,'YZX')
   a.scale.setScalar(unit)
   for(const p of parts){
    const m=p.base+(!drift?0:drift*p.r*sin(t*(p.axis==='xrot'?17:7)+p.n))
    if(p.axis==='y')p.o.position.y=m
    else p.o.rotation[p.axis[0]]=m
   }
   if(!j){
    tx=cx;ty=cy;wet=!submerged&&waters.has(hab)&&cy<.37
    if(push>0)doug.targets[dir>0?1:0]={target:V(distance+dir*.76,Math.max(1.06,Math.min(1.6,ty)),.18),w:push}
   }
  })
  if(wet)api.wake(0,distance+tx,.18,response)
  else api.wake(0,0,0,0)
  splash.forEach((o,k)=>{o.visible=wet&&response>.02;o.position.set(distance+tx+(.13+.33*settle)*cos(k),-.12+(.24+.23*(k%4)/3)*response,.18+.36*sin(k)*settle)})
  gleam.visible=!wet&&!shoreBird&&!submerged&&l.event==='impact'&&b>=0&&b<.36&&l.subjects.length>0
  gleam.position.set(distance+tx,ty,.57);gleam.scale.setScalar(.13+.45*settle)
  let [offset,aim,radius,yaw,height,fov]=framing(t)
  if(anchored){
   // Project the stationary observer onto the left third with a dolly and a small orbit.
   radius=6.35+.31*sin(t*.51)+.15*cos(t*.95)
   yaw=yaw*.48; height*=.45; aim=1.46+.065*sin(t*.54)
   const lateral=1.18*Math.tan(fov*Math.PI/360)
   offset=lateral*radius/(cos(yaw)-lateral*sin(yaw))
  }
  const kind=join?.kind,phase=join?cl((t-join.mid)/join.span*.5+.5):0
  const arc=sin(Math.PI*phase)**2
  const slide=(join?.dir||1)*arc
  const center=distance+offset+(kind==='track'?.23:kind==='bank'?.091:0)*slide
  const lens=radius+.075*cos(t*.78)+(kind==='push'?-.32:kind==='rise'?.24:0)*arc
  const angle=yaw+.052*sin(t*.64)+(kind==='arc'?.18:kind==='track'?-.09:0)*slide
  const roll=.008*sin(t*.7)+(kind==='bank'?.061:0)*slide
  const pos=[center+sin(angle)*lens,aim+lens*(height+(kind==='rise'?.12*arc:0)),lens*cos(angle)],aimAt=[center,aim,0]
  if(typeof birdStory!=="undefined"&&birdStory){
   const s=step(lines[10].start-.9,lines[10].start+.55,t)
   const dx=distance-.71
   for(const [arr,target] of [[pos,[dx+.13,1.94,6.92+.28*sin(t*1.3)]],[aimAt,[dx,1.04,0]]])
     arr.forEach((v,k)=>arr[k]=v+s*(target[k]-v))
  }
  cam(pos,aimAt,fov,roll,.28)
  camera.position.set(...pos);camera.fov=fov;camera.updateProjectionMatrix()
  camera.lookAt(...aimAt);camera.rotateZ(roll);camera.updateMatrixWorld()
  const sy=2*Math.tan(fov*Math.PI/360)
  wing.visible=kind==='pass'&&Math.abs(t-join.mid)<join.span&&!(typeof birdStory!=='undefined'&&birdStory&&join.to===10)
  if(wing.visible){
   const w=sy*camera.aspect,phase=(t-join.mid)/join.span
   wing.position.copy(camera.localToWorld(V(join.dir*1.55*w*phase,0,-1)))
   wing.quaternion.copy(camera.quaternion)
   wing.scale.set(w,sy,1)
   wing.rotateZ(-join.dir*.105)
  }
  strip.position.copy(camera.localToWorld(V(0,.333*sy,-1)));strip.quaternion.copy(camera.quaternion)
  strip.scale.set(.91*sy*camera.aspect,.91*sy*camera.aspect*display.height/display.width,1)
  // RUN_STORY_ACTORS
  practical.intensity=1.55+1.44*hit
 }
}

