import * as T from 'three'

// Lamp axes in the Y-up viewer. Each material can contain all four
// reflectors, so the shader derives the optical centre per fragment.
export function makeLights(vehicle,button,toVehicle){
  const power={value:0}
  const glow=new T.Group()
  glow.visible=false
  vehicle.add(glow)
  const plane=new T.PlaneGeometry(1,1)
  const vertexShader=`
    varying vec2 coord;
    void main(){
      coord=uv-.5;
      gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
    }`
  function spill(fragmentShader){
    const material=new T.ShaderMaterial({
      vertexShader,fragmentShader,uniforms:{uToVehicle:toVehicle},transparent:true,depthWrite:false,toneMapped:false
    })
    const mesh=new T.Mesh(plane,material)
    glow.add(mesh)
    return mesh
  }
  for(const z of [-.674,-.497,.497,.674]){
    // The thin veil sits in front of the glass, depth tested against the
    // rest of the car. It fades as the observer moves off the beam axis.
    const frontX=Math.abs(z)>.6 ? -1.9825 : -1.98
    const halo=spill(`
      uniform mat4 uToVehicle;
      varying vec2 coord;
      void main(){
        vec3 eye=(uToVehicle*vec4(cameraPosition,1.)).xyz;
        float incidence=normalize(eye-vec3(${frontX},.629,${z})).x;
        float gain=smoothstep(.04,.93,-incidence);
        float r=length(coord);
        float a=.28*exp(-r*r*30.)+.15*exp(-r*r*96.);
        gl_FragColor=vec4(mix(vec3(1.,.805,.512),vec3(1.,.994,.945),exp(-r*r*63.)),gain*a*(1.-smoothstep(.38,.5,r)));
      }`)
    halo.rotation.y=-Math.PI*.5
    halo.position.set(frontX-.002,.629,z)
    const w=Math.abs(z)>.6?.53:.48
    halo.scale.set(w,w,1)
    halo.renderOrder=8
  }
  for(const side of [-1,1]){
    const pool=spill(`
      varying vec2 coord;
      void main(){
        float d=.5-coord.x;
        float width=.054+.35*d;
        float t=coord.y/width;
        float hot=exp(-2.7*t*t);
        float a=smoothstep(0.,.24,d)*(1.-smoothstep(.26,1.,d));
        gl_FragColor=vec4(1.,.938,.764,.54*hot*a*(1.-smoothstep(.38,.5,abs(coord.y))));
      }`)
    pool.rotation.x=-Math.PI*.5
    pool.scale.set(4.8,3.8,1)
    pool.position.set(-4.52,.0001,.60*side)
    pool.renderOrder=1
  }
  function toggle(){
    glow.visible=!glow.visible
    power.value=Number(glow.visible)
    button.setAttribute('aria-pressed',String(glow.visible))
    button.title=glow.visible?'Turn off the headlights':'Turn on the headlights'
  }
  function mount(shader,part){
    shader.uniforms.uHeadlights=power
    shader.uniforms.uToVehicle=toVehicle
    const emission={
      projector:'vec3(20.,15.4,8.5)*exp(-18.*r*r)+warm*.41',
      reflector:`warm*(outer?.245:1.75)*(.46+.54*facets)*(.35+.65*falloff)*(.45+.93*abs(normal.y))
        +vec3(1.,.78,.44)*pow(max(0.,1.-r),3.)*13.`,
      glass:`warm*(.16+.21*falloff)+vec3(1.,.84,.51)*7.5*exp(-15.*r*r)`,
      ribs:'warm*(.90+.35*falloff)',
      shield:'warm*(.18+.16*falloff)',
      edge:'warm*.21'
    }[part]
    shader.fragmentShader='uniform mat4 uToVehicle;\nuniform float uHeadlights;\n'+shader.fragmentShader
    shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',`
      if(uHeadlights>.5){
        vec3 viewDir=inverseTransformDirection(normalize(vViewPosition),viewMatrix);
        vec3 pos=(uToVehicle*vec4(cameraPosition-viewDir*length(vViewPosition),1.)).xyz;
        viewDir=mat3(uToVehicle)*viewDir;
        bool outer=abs(pos.z)>.586;
        vec2 d=vec2(abs(pos.z)-(outer?.674:.497),pos.y-.629)/(outer?.083:.076);
        float r=length(d);
        float falloff=smoothstep(.09,.98,-viewDir.x);
        float facets=.5+.5*cos(36.*atan(d.y,d.x));
        vec3 warm=vec3(1.,.665,.274);
        outgoingLight+=(.48+.92*falloff)*(${emission});
        ${part==='glass'?'diffuseColor.a=max(diffuseColor.a,.25+.11*falloff);':''}
      }
      #include <opaque_fragment>
    `)
  }
  return {button,toggle,mount}
}
