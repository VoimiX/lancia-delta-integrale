import {makeHazards} from './hazards.js'
import {makeLights} from './lights.js'
import {makeMirrors} from './reflect.js'
import {loadOnline,showRetry} from './pages.js'
import * as T from 'three'
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
const el=x=>document.getElementById(x)
async function start(){
 const scene=new T.Scene(),camera=new T.PerspectiveCamera(26,1,.05,60)
 const renderer=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true})
 renderer.setPixelRatio(Math.min(2,window.devicePixelRatio))
 renderer.toneMapping=T.ACESFilmicToneMapping
 renderer.toneMappingExposure=.987
 const canvas=renderer.domElement
 canvas.setAttribute('aria-label','Interactive 3D model of the Lancia Delta Integrale')
 document.body.appendChild(canvas)
 const pmrem=new T.PMREMGenerator(renderer)
 scene.environment=pmrem.fromScene(new RoomEnvironment(),.025).texture
 scene.environmentIntensity=.74
 pmrem.dispose()
 scene.add(new T.HemisphereLight(0xfafcff,0x9799a2,.81))
 const sun=new T.DirectionalLight(0xfff8ec,1.66)
 sun.position.set(-4,7,3)
 scene.add(sun)
 const fill=new T.DirectionalLight(0xe4f0ff,1.06)
 fill.position.set(1,4,-5)
 scene.add(fill)
 // The pivot stays fixed through the centre of the body, even with both doors open.
 const centreX=-.15, turntable=new T.Group(), vehicle=new T.Group()
 turntable.position.x=centreX
 vehicle.position.x=-centreX
 scene.add(turntable)
 turntable.add(vehicle)
 const toVehicle={value:new T.Matrix4()}
 function rotateCar(yaw){
   turntable.rotation.y=yaw
   vehicle.updateWorldMatrix(true,false)
   toVehicle.value.copy(vehicle.matrixWorld).invert()
 }
 function shade(x,z,w,h,opacity,power){
   const image=document.createElement('canvas')
   image.width=512;image.height=256
   const ctx=image.getContext('2d')
   const pixels=ctx.createImageData(512,256)
   for(let i=0;i<512*256;i++){
    const u=Math.abs((i%512)/256-1),v=Math.abs(Math.floor(i/512)/128-1)
    pixels.data[i*4]=12; pixels.data[i*4+1]=20; pixels.data[i*4+2]=36
    pixels.data[i*4+3]=255*opacity*Math.max(0,1-(u**power+v**power))**3
   }
   ctx.putImageData(pixels,0,0)
   const map=new T.CanvasTexture(image)
   map.colorSpace=T.SRGBColorSpace
   const mesh=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map,transparent:true,depthWrite:false,toneMapped:false}))
   mesh.rotation.x=-Math.PI/2;mesh.position.set(x,-.001,z)
   vehicle.add(mesh)
   return mesh
 }
 shade(0,-.08,6.45,3.54,.34,2)
 shade(-.085,0,4.92,2.4,.74,4)
 for(let x of [-1.27,1.21])for(let z of [-.776,.776])shade(x,z,1.02,.52,.86,2)
 const ctl=new OrbitControls(camera,canvas)
 ctl.enablePan=false
 ctl.maxPolarAngle=Math.PI*.5-.006
 ctl.minDistance=2.3;ctl.maxDistance=28
 ctl.zoomSpeed=.84
 const data=__PAGES__
   ? await loadOnline(JSON.parse(el('data').textContent))
   : Uint8Array.from(atob(el('data').textContent),c=>c.charCodeAt(0))
 el('data').remove()
 const dataModel=await new GLTFLoader().parseAsync(data.buffer,'')
 const car=dataModel.scene
 vehicle.add(car)
 const lights=makeLights(vehicle,el('Lights'),toVehicle)
 const hazards=makeHazards(vehicle,el('Hazards'),toVehicle)
 for(const control of [lights,hazards])control.button.onclick=()=>toggle(control)
 // Studio cards in world space. Intersect the actual reflected ray at each
 // point of the curved cap, with a soft edge for the spread of reflected light.
 function optics(o){
    const mat=o.material
    if(!mat.name.startsWith('Headlamps'))return
    owners.set(o,lights)
    const cap=mat.name.includes('convex crystal')
    const lens=mat.name.includes('projector lens')
    const bowl=mat.name.includes('silvered reflector')
    if(mat.name.includes('ribs')){o.renderOrder=3;mat.opacity=.29}
    if(mat.name.includes('glass edge')){o.renderOrder=4;mat.opacity=.65}
    if(!cap&&!lens&&!bowl){
      const part=mat.name.includes('ribs')?'ribs':mat.name.includes('shield')?'shield':'edge'
      mat.customProgramCacheKey=()=> 'lamp-'+part
      mat.onBeforeCompile=shader=>lights.mount(shader,part)
      return
    }
    if(cap){o.renderOrder=5;mat.opacity=.24;mat.envMapIntensity=.68}
    if(bowl)mat.envMapIntensity=.67
    mat.customProgramCacheKey=()=>cap?'cap-gloss-1':lens?'projector-gloss-1':'bowl-gloss-1'
    mat.onBeforeCompile=shader=>{
      shader.fragmentShader=shader.fragmentShader.replace('#include <common>',`#include <common>
         float lightPanel(vec3 p,vec3 r,vec3 center,vec2 size,float blur){
           vec3 aim=normalize(center-vec3(-1.98,.63,0.));
           float incidence=dot(aim,r);
           if(incidence<.08)return 0.;
           vec3 u=normalize(cross(aim,vec3(0.,1.,0.)));
           vec3 v=cross(u,aim);
           vec3 q=p+r*(dot(aim,center-p)/incidence)-center;
           vec2 d=abs(vec2(dot(q,u),dot(q,v)))-size*.5;
           float sdf=length(max(d,vec2(0.)))+min(max(d.x,d.y),0.);
           return 1.-smoothstep(-blur,blur,sdf);
         }
      `).replace('#include <opaque_fragment>',`
         vec3 Vw=inverseTransformDirection(normalize(vViewPosition),viewMatrix);
         vec3 Nw=inverseTransformDirection(normal,viewMatrix);
         vec3 P=cameraPosition-Vw*length(vViewPosition);
         vec3 R=reflect(-Vw,Nw);
         float blur=${cap?'0.075':lens?'0.072':'0.139'};
         float a=lightPanel(P,R,vec3(-4.4,1.55,-1.01),vec2(1.13,2.13),blur);
         float b=lightPanel(P,R,vec3(-3.85,3.8,1.98),vec2(3.12,.42),blur);
         float c=lightPanel(P,R,vec3(-4.2,1.42,3.42),vec2(.36,1.41),blur);
         float f=pow(1.-clamp(dot(Nw,Vw),0.,1.),5.);
         vec3 studio=a*vec3(1.,1.09,1.24)+b*vec3(.89,.82,.77)+c*vec3(.57,.68,.88);
         ${cap?`
            // Preserve bright specular reflections over a clear background.
            float mask=max(a,max(.68*b,.56*c));
            float alpha=clamp(.19+.73*mask+.78*f,.0,1.);
            outgoingLight=mix(outgoingLight*.43+vec3(.009,.021,.031),studio*1.52,mask);
            diffuseColor.a=alpha;
         `:lens?`outgoingLight+=studio*.81;`:`outgoingLight=outgoingLight*vec3(.51,.605,.68)*(.31+.69*smoothstep(-.46,.52,R.y))+studio*1.63;`}
         #include <opaque_fragment>
      `)
      lights.mount(shader,cap?'glass':lens?'projector':'reflector')
    }
 }
 const parts=new Map(), owners=new WeakMap()
 const mixer=new T.AnimationMixer(car)
 car.traverse(o=>{
   if(o.userData.handle){
     const key=o.userData.handle
     const clip=dataModel.animations.find(a=>a.name.startsWith(key))
     const action=mixer.clipAction(clip)
     action.play()
     action.paused=true
     const p={node:o,button:el(key),t:0,open:false,action}
     parts.set(key,p)
     o.traverse(child=>owners.set(child,p))
     p.button.onclick=()=>toggle(p)
     if(key!=='Bonnet')p.shadow=shade(0,0,1.52,.68,.23,2)
   }
   if(o.isMesh&&o.material.map)o.material.map.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy())
   if(o.isMesh&&o.material.transparent){
     o.material.depthWrite=false
     o.material.side=owners.has(o)?T.DoubleSide:T.FrontSide
     o.renderOrder=2
   }
   if(o.isMesh){
      optics(o)
      if(hazards.attach(o))owners.set(o,hazards)
      // Occlusion inside the duct in the real-time viewer.
      const mat=o.material
      const matrix=mat.name.startsWith('Radiator')
      const shroud=mat.name.startsWith('Intake')
      const frame=mat.name==='OZ • enamel'||mat.name==='Gunmetal'
      if(matrix||shroud||frame){
        const id=matrix?(mat.name.includes('folded')?'fin':'tube'):shroud?'duct':'back'
        mat.customProgramCacheKey=()=> 'inlet-occlusion-'+id
        mat.onBeforeCompile=shader=>{
          shader.uniforms.uToVehicle=toVehicle
          shader.fragmentShader='uniform mat4 uToVehicle;\n'+shader.fragmentShader
          const attenuation={
            fin:'float faceX=pInlet.y>.5 ? -1.920 : (pInlet.y>.35 ? -1.954 : -1.977+.41*(.35-pInlet.y)); outgoingLight*=mix(.255,.023,smoothstep(.0002,.006,pInlet.x-faceX));',
            tube:'outgoingLight*=.45;',
            duct:'outgoingLight*=mix(.68,.042,smoothstep(-2.031,-1.94,pInlet.x-.41*max(0.,.35-pInlet.y)));',
            back:'if(pInlet.x> -1.90 && pInlet.x< -1.825 && abs(pInlet.z)<.43 && pInlet.y<.729 && pInlet.y>.51)outgoingLight*=.017;'
          }[id]
          shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',`
            vec3 pInlet=(uToVehicle*vec4(cameraPosition-transpose(mat3(viewMatrix))*vViewPosition,1.)).xyz;
            ${attenuation}
            #include <opaque_fragment>
          `)
        }
      }
   }
 })
 const reduced=matchMedia('(prefers-reduced-motion: reduce)')
 let animating=false,lastFrame
 function updatePose(){
   for(const p of parts.values())p.action.time=p.t*.75
   mixer.update(0)
   for(const p of parts.values())if(p.shadow){
     const a=p.node.rotation.y
     const dir=new T.Vector3(.435,0,0).applyQuaternion(p.node.quaternion)
     p.shadow.position.set(p.node.position.x+dir.x,-.0005,p.node.position.z+dir.z)
     p.shadow.rotation.set(-Math.PI/2,a,0,'YXZ')
     p.shadow.material.opacity=p.t
   }
 }
 const spinButton=el('Spin')
 const revolution=36
 let spinning=false, turnTime=null, frame=0, flashTimer=0
 function schedule(){
   clearTimeout(flashTimer)
   flashTimer=0
   if(!frame&&!document.hidden)frame=requestAnimationFrame(advance)
 }
 function advance(now){
   frame=0
   if(animating){
     const dt=Math.max(0,now-lastFrame)/1000
     lastFrame=now
     animating=false
     for(const p of parts.values()){
       const goal=p.open?1:0
       if(p.t===goal)continue
       const delta=reduced.matches?1:dt/(p.node.name==='Bonnet'?.8:.66)
       p.t+=Math.sign(goal-p.t)*Math.min(delta,Math.abs(goal-p.t))
       if(Math.abs(p.t-goal)<.00001)p.t=goal
       if(p.t!==goal)animating=true
     }
     updatePose()
     if((preset>=0&&preset<6)||preset===10||preset===11||preset===19)positionCamera(preset)
     if(!animating)canvas.setAttribute('aria-busy','false')
   }
   if(spinning&&!down){
     const elapsed=turnTime===null?0:Math.max(0,now-turnTime)/1000
     turnTime=now
     rotateCar((turntable.rotation.y+elapsed*2*Math.PI/revolution)%(2*Math.PI))
   }
   const delay=hazards.update(now)
   paint()
   if(animating||(spinning&&!down)||delay===0)schedule()
   else if(Number.isFinite(delay))flashTimer=setTimeout(schedule,delay)
 }
 document.addEventListener('visibilitychange',()=>{
   turnTime=null
   if(document.hidden){
     clearTimeout(flashTimer)
     cancelAnimationFrame(frame)
     frame=0
   }else{
     lastFrame=performance.now()
     schedule()
   }
 })
 function toggle(p){
   if(p===lights||p===hazards){
     p.toggle()
     schedule()
     return
   }
   canvas.setAttribute('aria-busy','true')
   p.open=!p.open
   p.button.setAttribute('aria-pressed',String(p.open))
   if(!animating){
     animating=true
     lastFrame=performance.now()
   }
   schedule()
 }
 const ray=new T.Raycaster(),uv=new T.Vector2()
 function pick(x,y,touch=false){
    const rect=canvas.getBoundingClientRect()
    uv.set(2*(x-rect.left)/rect.width-1,1-2*(y-rect.top)/rect.height)
    ray.setFromCamera(uv,camera)
    const hit=ray.intersectObject(car,true)[0]
    if(!hit)return null
    const owner=owners.get(hit.object)
    if(owner)return owner
    if((preset===6||preset===15||preset===16)&&hazards.nearKey(hit,camera,uv,rect,touch?22:14))return hazards
    return null
 }
 let down=null,queuedHover=0,highlight=null
 function hover(p){
    if(highlight===p)return
    if(highlight)highlight.button.classList.remove('pointed')
    highlight=p
    canvas.style.cursor=p?'pointer':'grab'
    // The matching control already names the part. Keep the model unobscured.
    if(p)p.button.classList.add('pointed')
 }
 canvas.addEventListener('pointerdown',e=>{
    cancelAnimationFrame(queuedHover)
    down=!e.isPrimary||e.button!==0?null:{id:e.pointerId,x:e.clientX,y:e.clientY}
    hover(null)
 },true)
 canvas.addEventListener('pointermove',e=>{
    if(e.buttons||down){
      if(down&&Math.hypot(e.clientX-down.x,e.clientY-down.y)>5)down=null
      return
    }
    if(e.pointerType!=='mouse'||animating||spinning)return
    cancelAnimationFrame(queuedHover)
    queuedHover=requestAnimationFrame(()=>hover(pick(e.clientX,e.clientY)))
 })
 function releasePointer(){
    down=null
    if(spinning){
      turnTime=null
      schedule()
    }
 }
 canvas.addEventListener('pointercancel',releasePointer)
 canvas.addEventListener('pointerleave',()=>{cancelAnimationFrame(queuedHover);releasePointer();hover(null)})
 canvas.addEventListener('pointerup',e=>{
    const d=down
    releasePointer()
    if(!d||e.pointerId!==d.id||Math.hypot(e.clientX-d.x,e.clientY-d.y)>5)return
    const p=pick(e.clientX,e.clientY,e.pointerType!=='mouse')
    if(p)toggle(p)
 },true)
 updatePose()
 const buttons=Array.from(el('views').querySelectorAll('button'))
 const detail=el('detail')
 const reflectors=makeMirrors(renderer,scene,camera,car)
 detail.onchange=()=>{if(detail.value)set(Number(detail.value));detail.selectedIndex=0}
 const nav=document.querySelector('nav')
 const closeUps=new Map([['#panel',15],['#console',16],['#mirror',12],['#left-mirror',10],['#right-mirror',11],
   ['#housing',19],['#bracket',20],['#fender',17],['#windshield',18],['#bumper',21],['#quarter',22],['#handbrake',23],
   ['#cage',24],['#cage-right',25]])
 let preset=closeUps.get(location.hash)??0,placing=false,exterior=true
 window.addEventListener('hashchange',()=>set(closeUps.get(location.hash)??0))
 function paint(){
   reflectors.update()
   renderer.render(scene,camera)
 }
 // Leave room for the corners, roof and raised hood over a complete turn.
 // Only back the camera away when the current view would crop the model.
 function frameTurn(){
   const offset=camera.position.clone().sub(ctl.target)
   const distance=offset.length()
   const vertical=offset.y/distance, level=Math.sqrt(Math.max(0,1-vertical*vertical))
   const tangent=Math.tan(T.MathUtils.degToRad(camera.fov*.5))
   const margin=T.MathUtils.clamp(nav.getBoundingClientRect().top/innerHeight*2-1.04,.42,.90)
   const base=ctl.target.y
   const bottom=(radius,h)=>radius*level-h*vertical+(radius*vertical+h*level)/(tangent*margin)
   const top=(radius,h)=>radius*level+h*vertical+Math.abs(radius*vertical-h*level)/(tangent*.74)
   const bonnet=parts.get('Bonnet').t
   const safe=Math.max(10.25/camera.aspect,bottom(1.63,base),bottom(2.14,base-.155),
      top(1.73,1.49-base),top(1.95-.68*bonnet,.80+1.14*bonnet-base))
   if(distance<safe){
      camera.position.copy(ctl.target).addScaledVector(offset,safe/distance)
      ctl.maxDistance=Math.max(ctl.maxDistance,safe*1.1)
   }
 }
 function mark(){
   const turned=spinning||turntable.rotation.y!==0
   detail.classList.toggle('selected',preset>=10)
   buttons.forEach((b,j)=>b.setAttribute('aria-pressed',j===preset&&!turned))
 }
 function setSpin(on){
    if(spinning===on)return
    spinning=on
    turnTime=null
    spinButton.textContent=on?'Stop':'Start'
    spinButton.title=on?'Stop rotating the car':'Start rotating the car'
    spinButton.setAttribute('aria-pressed',String(on))
    if(on){
       cancelAnimationFrame(queuedHover)
       hover(null)
       if(!exterior){
         preset=0
         positionCamera(0)
       }else{
         placing=true
         frameTurn()
         ctl.update()
         placing=false
       }
       schedule()
    }
    mark()
 }
 // Open the door only on entry. Resizing and orbiting keep the user's door position.
 function revealCage(i){
    if(i!==24&&i!==25)return
    const door=parts.get(i===24?'Door_L':'Door_R')
    door.open=true
    door.t=1
    door.button.setAttribute('aria-pressed','true')
    updatePose()
 }
 function set(i){
    setSpin(false)
    revealCage(i)
    rotateCar(0)
    preset=i
    mark()
    positionCamera(i)
    paint()
 }
 function positionCamera(i){
    placing=true
    exterior=i<4
    spinButton.hidden=i===6||i===12||i===15||i===16||i===20||i===23
    const bonnet=parts.get('Bonnet').t
    const doors=Math.max(parts.get('Door_L').t,parts.get('Door_R').t)
    const stretch=Math.max(bonnet,doors)

    const aspect=camera.aspect
    document.querySelector('header').style.display=i>=4?'none':''
    camera.clearViewOffset()
    camera.near=i===6 ? .068:.05
    camera.fov=26
    camera.updateProjectionMatrix()
    if(i===23){
       // A direct cabin link keeps the two levers in frame without adding a menu entry.
       const eye=new T.Vector3(-.195,.89,.201)
       ctl.target.set(-.051,.518,0)
       const d=eye.distanceTo(ctl.target)
       const span=T.MathUtils.clamp(.56*aspect,.52,1.08)
       camera.near=.012
       camera.fov=T.MathUtils.clamp(T.MathUtils.radToDeg(2*Math.atan(.5*span/(aspect*d))),42,112)
       camera.updateProjectionMatrix()
       const lift=Math.min(.14,nav.offsetHeight/innerHeight*.47)
       camera.setViewOffset(innerWidth,innerHeight,0,innerHeight*lift,innerWidth,innerHeight)
       ctl.minDistance=.317
       ctl.maxDistance=.62
       ctl.minAzimuthAngle=-1.05
       ctl.maxAzimuthAngle=.40
       ctl.minPolarAngle=.31
       ctl.maxPolarAngle=.83
       camera.position.copy(eye)
       ctl.update()
       placing=false
       return
    }
    if(i===16){
       ctl.target.set(-.408,.633,-.007)
       // Place the camera between the shifter and the console, even when zoomed out.
       camera.position.set(-.205,.686,.015)
       const d=camera.position.distanceTo(ctl.target)
       const span=T.MathUtils.clamp(.308*aspect,.275,.72)
       camera.near=.017
       camera.fov=T.MathUtils.clamp(T.MathUtils.radToDeg(2*Math.atan(.5*span/(aspect*d))),30,108)
       camera.updateProjectionMatrix()
       const lift=Math.min(.13,nav.offsetHeight/innerHeight*.47)
       camera.setViewOffset(innerWidth,innerHeight,0,innerHeight*lift,innerWidth,innerHeight)
       ctl.minDistance=.102
       ctl.maxDistance=.232
       ctl.minAzimuthAngle=1.07
       ctl.maxAzimuthAngle=1.97
       ctl.minPolarAngle=.91
       ctl.maxPolarAngle=1.72
       ctl.update()
       placing=false
       return
    }
    if(i===15){
       const narrow=aspect<.93
       const eye=narrow ? new T.Vector3(.025,1.08,.354) : new T.Vector3(.018,1.071,.327)
       ctl.target.set(-.453,narrow ? .792 : .787,narrow ? .275 : .232)
       const d=eye.distanceTo(ctl.target)
       const span=narrow ? .708:.917
       const fov=T.MathUtils.radToDeg(2*Math.atan(.5*span/(aspect*d)))
       camera.near=.023
       camera.fov=T.MathUtils.clamp(fov,41,108)
       camera.updateProjectionMatrix()
       const lift=Math.min(.13,document.querySelector('nav').offsetHeight/innerHeight*.44)
       camera.setViewOffset(innerWidth,innerHeight,0,innerHeight*lift,innerWidth,innerHeight)
       ctl.minDistance=d*.61
       ctl.maxDistance=d*1.07
       ctl.minAzimuthAngle=.745
       ctl.maxAzimuthAngle=2.27
       ctl.minPolarAngle=.815
       ctl.maxPolarAngle=1.38
       camera.position.copy(eye)
       ctl.update()
       placing=false
       return
    }
    if(i===6){
       const narrow=aspect<.87
       const eye=new T.Vector3(.097,.995,narrow ? .203:.038)
       const target=new T.Vector3(-.515,.654,narrow ? .230:.053)
       const d=eye.distanceTo(target)
       const fov=T.MathUtils.radToDeg(2*Math.atan(.5*2.41/aspect))
       camera.fov=T.MathUtils.clamp(fov,72,narrow?Math.min(119,T.MathUtils.radToDeg(2*Math.atan(.755/aspect))):104)
       const safeHeight=Math.min(.13,document.querySelector('nav').offsetHeight/innerHeight*.45)
       camera.setViewOffset(innerWidth,innerHeight,0,innerHeight*safeHeight,innerWidth,innerHeight)
       ctl.minDistance=d*.66
       ctl.maxDistance=d*1.014
       ctl.minAzimuthAngle=1.31
       ctl.maxAzimuthAngle=1.9
       ctl.minPolarAngle=.855
       ctl.maxPolarAngle=1.22
       ctl.target.copy(target)
       camera.position.copy(eye)
       ctl.update()
       placing=false
       return
    }
    if(i>=10){
       const left=i===10,right=i===11,mirror=left||right||i===12
       const cage=i===24||i===25
       let delta,span,dist
       if(mirror){
          car.updateMatrixWorld(true)
          const {c}=reflectors.pose(left?'L':right?'R':'cabin')
          ctl.target.copy(c)
          delta=left||right?new T.Vector3(1,left ? .24:.277,left ? -.548:.925):new T.Vector3(.285,-.043,.335)
          if(left||right)delta.applyQuaternion(parts.get(left?'Door_L':'Door_R').node.quaternion)
          span=i===12 ? .312:.364
          dist=i===12 ? .418:.63
       }else if(i===19){
          car.updateMatrixWorld(true)
          const {c}=reflectors.pose('L')
          const rotation=parts.get('Door_L').node.quaternion
          ctl.target.copy(c).add(new T.Vector3(-.084,-.006,-.007).applyQuaternion(rotation))
          delta=new T.Vector3(-.76,.295,.955).applyQuaternion(rotation)
          span=.487
          dist=.805
       }else if(i===20){
          ctl.target.set(-.212,1.226,0)
          delta=new T.Vector3(-.123,-.038,.43)
          span=.385
          dist=.45
       }else if(i===17){
          ctl.target.set(-1.934,.724,.69)
          delta=new T.Vector3(-.485,.321,.601)
          span=.47
          dist=.833
       }else if(i===21){
          ctl.target.set(-2.013,.407,.575)
          delta=new T.Vector3(-.905,.132,.359)
          span=.56
          dist=.968
       }else if(i===22){
          ctl.target.set(1.335,.713,-.695)
          delta=new T.Vector3(1.46,.427,-1.89)
          span=aspect<.7 ? 1.15:1.425
          dist=2.16
       }else if(cage){
          const side=i===24 ? 1:-1
          ctl.target.set(-.32,.573,.565*side)
          delta=new T.Vector3(.503,.356,1.328*side)
          span=Math.max(1.205,1.005*aspect)
          dist=Math.max(1.47,.615/aspect)
       }else if(i===18){
          ctl.target.set(-.239,1.215,0)
          delta=new T.Vector3(-.455,.124,.345)
          span=.435
          dist=.591
       }else if(i===13){
          ctl.target.set(-.202,1.287,.582)
          delta=new T.Vector3(.012,.594,.465)
          span=.376
          dist=.694
       }else{
          ctl.target.set(-.445,.377,.794)
          delta=new T.Vector3(-.386,.184,1.09)
          span=.91
          dist=1.36
       }
       ctl.minDistance=(i===12||i===20) ? .17:i===14 ? .44:.235
       ctl.maxDistance=(i===12||i===20) ? .50:Math.max(4,dist*2.7)
       ctl.minAzimuthAngle=-Infinity
       ctl.maxAzimuthAngle=Infinity
       ctl.minPolarAngle=.02
       ctl.maxPolarAngle=Math.PI-.02
       camera.near=.012
       camera.fov=T.MathUtils.clamp(T.MathUtils.radToDeg(2*Math.atan(.5*span/(aspect*dist))),26,94)
       camera.updateProjectionMatrix()
       // Keep the lowest sill mount above the controls on wide screens.
       const lift=cage ? T.MathUtils.clamp((1-nav.getBoundingClientRect().top/innerHeight)*.54,0,.19)
                       : Math.min(.09,nav.offsetHeight/innerHeight*.32)
       camera.setViewOffset(innerWidth,innerHeight,0,innerHeight*lift,innerWidth,innerHeight)
       camera.position.copy(ctl.target).addScaledVector(delta.normalize(),dist)
       ctl.update()
       placing=false
       return
    }

    if(i===7){
       ctl.target.set(1.81,.61,0)
       ctl.minDistance=.53
       ctl.maxDistance=Math.max(12,5/aspect)
       ctl.minAzimuthAngle=.12
       ctl.maxAzimuthAngle=Math.PI-.12
       ctl.minPolarAngle=.36
       ctl.maxPolarAngle=Math.PI*.5+.11
       camera.position.copy(ctl.target).addScaledVector(new T.Vector3(1,.112,-.16).normalize(),Math.max(1.8,3.8/aspect))
       ctl.update()
       placing=false
       return
    }
    if(i>=4){
       const grille=i===5
       ctl.target.set(grille ? -1.969 : -1.956,grille ? .593 : .618,grille ? .04 : .548)
       ctl.minDistance=.53
       ctl.maxDistance=7
       ctl.minAzimuthAngle=-Math.PI+.09
       ctl.maxAzimuthAngle=-.09
       ctl.minPolarAngle=.36
       ctl.maxPolarAngle=Math.PI*.5+.11
       // Keep the amber lens below the headlights above the control bar.
       const usable=nav.getBoundingClientRect().top/innerHeight
       const d=grille?Math.max(1.285,2.1/aspect):Math.max(1.13,1.31/aspect,1.056/usable)
       if(!grille){
          const lift=Math.max(0,.5+.593/d-usable)
          camera.setViewOffset(innerWidth,innerHeight,0,innerHeight*lift,innerWidth,innerHeight)
       }
       camera.position.copy(ctl.target).addScaledVector(new T.Vector3(-1,grille ? .161 : .183,grille ? .415 : .466).normalize(),d)
       ctl.update()
       placing=false
       return
    }
    ctl.minDistance=2.3
    ctl.minAzimuthAngle=-Infinity
    ctl.maxAzimuthAngle=Infinity
    ctl.minPolarAngle=0
    ctl.maxPolarAngle=Math.PI*.5-.006
    const front=new T.Vector3(-6.75,2.64+bonnet*1.35,6.36)
    const v=[front,new T.Vector3(0,.082,1),new T.Vector3(5,1.88,-4.91),new T.Vector3(0,1,.001)][i]
    const clearance=innerWidth<=1190&&innerHeight>520&&aspect>1.22 ? .39:0
    const distance=Math.max((i===1?7.4:8.4)+clearance+stretch*(i===3?2.55:i===1?1.5:1.04)+Math.max(0,600-innerHeight)*.004,(i===1||i===3?10.81:9.65+doors*1.15)/aspect)
    ctl.maxDistance=Math.max(28,1.4*distance)
    ctl.target.set(centreX,.704+.126*bonnet,0)
    camera.position.copy(ctl.target).addScaledVector(v.normalize(),distance)
    if(spinning||turntable.rotation.y!==0)frameTurn()
    ctl.update()
    placing=false
 }
 function fit(){
    renderer.setSize(innerWidth,innerHeight)
    camera.aspect=innerWidth/innerHeight
    camera.updateProjectionMatrix()
    if(preset>=0)positionCamera(preset)
    else if(spinning){
      placing=true
      frameTurn()
      ctl.update()
      placing=false
    }
    paint()
 }
 spinButton.onclick=()=>setSpin(!spinning)
 buttons.forEach((b,i)=>b.onclick=()=>set(i))
 ctl.addEventListener('change',()=>{
   if(placing)return
   if(spinning)setSpin(false)
   if((preset>=0&&preset<6)||(preset>=10&&preset!==15&&preset!==16&&preset!==23)){preset=-1;mark()}
   schedule()
 })
 window.addEventListener('resize',fit)
 revealCage(preset)
 mark()
 fit()
 spinButton.disabled=false
 el('status').remove()
}
start().catch(e=>{
 console.error(e)
 if(__PAGES__ && document.querySelector('canvas'))return showRetry()
 el('status').textContent='To view the car, enable WebGL 2 in your browser or open the GLB file in a 3D editor.'
})
