import * as T from 'three'

// Both sides share a flasher. Coordinates below are in metres in the
// unrotated car, so the lens pattern stays on the body while it turns.
export function makeHazards(vehicle,button,toVehicle){
  const level={value:0}
  const glow=new T.Group()
  glow.visible=false
  vehicle.add(glow)
  const plane=new T.PlaneGeometry(1,1)
  const veil=new T.ShaderMaterial({
    transparent:true,depthWrite:false,toneMapped:false,
    uniforms:{uFlasher:level},
    vertexShader:`
      varying vec2 offset;
      void main(){
        offset=uv-.5;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader:`
      varying vec2 offset;
      uniform float uFlasher;
      void main(){
        float r=dot(offset,offset);
        float a=.24*exp(-18.*r)*(1.-smoothstep(.15,.25,r));
        gl_FragColor=vec4(1.,.56,.075,uFlasher*a*smoothstep(0.,.04,r));
      }`
  })
  function halo(x,y,z,w,h,angle){
    const lens=new T.Mesh(plane,veil)
    lens.position.set(x,y,z)
    lens.scale.set(w,h,1)
    lens.rotation.y=angle
    lens.renderOrder=7
    glow.add(lens)
  }
  for(const s of [-1,1]){
    halo(-2.038,.423,s*.733,.38,.245,-Math.PI/2)
    halo(-2.010,.423,s*.820,.22,.215,Math.atan2(-.707,s*.707))
    halo(-.86,.706,s*.876,.126,.126,s>0?0:Math.PI)
    halo(1.838,.644,s*.674,.37,.22,Math.PI/2)
  }

  const beam={
    front:`
      vec2 d=vec2((p.z-.738)/.073,(p.y-.423)/.050);
      float centre=exp(-dot(d,d)*3.1);
      float edge=1.-.40*abs(d.y);
      float wrap=1.-.42*smoothstep(-2.025,-1.935,p.x);
      float stripe=740.*(p.z+p.x);
      float relief=.81+.19*cos(stripe)*(1.-smoothstep(1.3,4.,fwidth(stripe)));
      outgoingLight+=uFlasher*wrap*edge*relief*
        (vec3(2.6,.39,.002)+centre*vec3(8.9,3.8,.26));`,
    ribs:`
      float vertical=1.-.54*abs(p.y-.423)/.046;
      outgoingLight+=uFlasher*vertical*vec3(1.32,.19,.003);`,
    side:`
      vec2 d=(p.xy-vec2(-.86,.706))/.021;
      float centre=exp(-dot(d,d)*2.5);
      outgoingLight+=uFlasher*(vec3(3.6,.64,.009)+centre*vec3(8.5,3.8,.22));`,
    rear:`
      vec2 d=vec2((p.z-.675)/.091,(p.y-.6445)/.045);
      float centre=exp(-dot(d,d)*4.8);
      // Match the horizontal prisms and the taper of the original amber strip.
      float row=(p.y-.601)/.0058;
      float inner=.574+.322*(p.y-.599);
      float col=40.*(p.z-inner)/(.72-.004*(p.y-.491)/.276-inner);
      float facets=.62+.24*cos(6.283*row)*(1.-smoothstep(.25,.78,fwidth(row)))
                     +.14*cos(6.283*col)*(1.-smoothstep(.25,.78,fwidth(col)));
      float edge=1.-.6*pow(min(1.,abs(d.y)),3.);
      outgoingLight+=uFlasher*edge*facets*(vec3(3.7,.55,.003)+centre*vec3(17.,7.3,.52));`,
    cover:`
      vec2 d=vec2((p.z-.675)/.095,(p.y-.6445)/.0435);
      float centre=exp(-dot(d,d)*2.4);
      outgoingLight+=uFlasher*(vec3(.50,.066,.002)+centre*vec3(3.9,.75,.014));`
  }
  // The key, its bevel and the translucent double triangle are real GLB
  // meshes. Move the cap only, leaving the socket fixed to the dashboard.
  let cap,legend,rest,ink
  const ruby=new T.Color(0x9d0b09)
  function attachKey(mesh,part){
    if(part==='button'){
      cap=mesh
      rest=mesh.position.clone()
      cap.material.emissive.setRGB(.38,.005,.0015)
      // Amber-red light bleeds out from the backlit pictogram and fades
      // before reaching the dark sidewalls. Axis X is normal to the key.
      cap.material.customProgramCacheKey=()=> 'hazard-key'
      cap.material.onBeforeCompile=shader=>{
        shader.vertexShader='varying vec3 vSwitch;\n'+shader.vertexShader.replace(
          '#include <begin_vertex>', '#include <begin_vertex>\n vSwitch=position;')
        shader.fragmentShader='varying vec3 vSwitch;\n'+shader.fragmentShader.replace(
          '#include <emissivemap_fragment>',`#include <emissivemap_fragment>
           totalEmissiveRadiance*=smoothstep(.004,.0068,vSwitch.x)
               *(.06+.94*exp(-dot(vSwitch.yz,vSwitch.yz)*12500.));
          `)
      }
      cap.material.emissiveIntensity=0
    }else if(part==='triangle'){
      legend=mesh
      ink=mesh.material.color.clone()
      legend.material.emissive.setRGB(3.35,.052,.009)
      legend.material.emissiveIntensity=0
    }
    return true
  }
  const screen=new T.Vector3()
  function nearKey(hit,camera,uv,rect,radius){
    // Give small screens extra room on the bare panel. Never hit through
    // adjacent toggles, glass, the wheel or another foreground part.
    if(!legend||hit.object.material.name!=='Cockpit • flocked dash')return false
    legend.getWorldPosition(screen)
    if(screen.distanceToSquared(hit.point)>.039**2)return false
    screen.project(camera)
    if(screen.z< -1||screen.z>1||Math.abs(screen.x)>1||Math.abs(screen.y)>1)return false
    return Math.hypot((screen.x-uv.x)*rect.width,(screen.y-uv.y)*rect.height)<=2*radius
  }
  function attach(mesh){
    if(mesh.userData.hazardPart)return attachKey(mesh,mesh.userData.hazardPart)
    // Signal amber is shared with the dashboard, and the lens ribs use
    // the same metal as wheel nuts. Isolate only the exterior optics.
    const group=mesh.parent.name.slice(0,2)
    const name=mesh.material.name
    let part
    if(group==='04'&&name==='Signal • amber')part='front'
    if(group==='04'&&name==='Fasteners')part='ribs'
    if(group==='01'&&name==='Signal • amber')part='side'
    if(group==='05'&&name==='Rear lamps • direction indicators')part='rear'
    if(group==='05'&&name==='Rear lamps • amber lens')part='cover'
    if(!part)return false
    const m=mesh.material=mesh.material.clone()
    m.customProgramCacheKey=()=> 'indicator-'+part
    m.onBeforeCompile=shader=>{
      shader.uniforms.uFlasher=level
      shader.uniforms.uToVehicle=toVehicle
      shader.fragmentShader='uniform float uFlasher;\nuniform mat4 uToVehicle;\n'+shader.fragmentShader
      shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',`
        if(uFlasher>0.){
          vec3 pos=cameraPosition-transpose(mat3(viewMatrix))*vViewPosition;
          vec3 p=(uToVehicle*vec4(pos,1.)).xyz;
          p.z=abs(p.z);
          ${beam[part]}
        }
        #include <opaque_fragment>
      `)
    }
    return true
  }

  let enabled=false, start=null
  function toggle(){
    enabled=!enabled
    start=null
    if(cap)cap.position.x=rest.x-(enabled ? .0034:0)
    button.setAttribute('aria-pressed',String(enabled))
    button.title=enabled?'Turn off the hazard lights':'Turn on the hazard lights'
  }
  function setLevel(brightness){
    level.value=brightness
    if(legend){
      legend.material.color.lerpColors(ink,ruby,brightness)
      legend.material.emissiveIntensity=brightness
    }
    if(cap)cap.material.emissiveIntensity=brightness
    glow.visible=brightness>0
    button.classList.toggle('lit',brightness>.45)
  }
  // Start bright. A brief filament fade surrounds each transition.
  // Return the delay to the next change so a still car can sleep between flashes.
  function update(now){
    if(!enabled){
      if(level.value)setLevel(0)
      return Infinity
    }
    if(start===null)start=now
    const t=(now-start)%720
    const ramp=T.MathUtils.smoothstep
    if(t<300){setLevel(1);return 300-t}
    if(t<390){setLevel(1-ramp(t,300,390));return 0}
    if(t<660){setLevel(0);return 660-t}
    setLevel(ramp(t,660,720))
    return 0
  }
  return {button,attach,nearKey,toggle,update}
}
