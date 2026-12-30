import * as T from 'three'

// Render the scene through a virtual eye reflected across each piece of glass.
// The projection is skewed so its edges coincide with the mirror in world space.
export function makeMirrors(renderer,scene,camera,car){
  const mirrors=new Map(),housings=[]
  const virtual=new T.PerspectiveCamera()
  const V=(a)=>new T.Vector3().fromArray(a)
  const mapBasis=new T.Matrix4()
  const ground=new T.Mesh(new T.PlaneGeometry(90,90),new T.MeshBasicMaterial({color:0xb8bfc8}))
  ground.position.y=-.004
  ground.rotation.x=-Math.PI*.5
  const sky=new T.Color(0xe4e9ef)
  car.traverse(o=>{
    if(o.isMesh&&o.name.startsWith('Mirror'))housings.push(o)
    if(!o.userData.mirrorId)return
    const info=o.userData
    const w=info.mirrorWidth,h=info.mirrorHeight
    const pixels=info.mirrorId==='cabin'?1024:512
    const target=new T.WebGLRenderTarget(pixels,Math.ceil(pixels*h/w),{samples:info.mirrorId==='cabin'?4:2,type:renderer.extensions.has('EXT_color_buffer_float') ? T.HalfFloatType : T.UnsignedByteType})
    target.texture.generateMipmaps=true
    target.texture.minFilter=T.LinearMipmapLinearFilter
    target.texture.repeat.y=-1
    target.texture.offset.y=1
    target.texture.updateMatrix()
    const live=new T.MeshBasicMaterial({map:target.texture,color:0xd9e1e5})
    mirrors.set(info.mirrorId,{o,target,live,old:o.material,w,h,info})
  })
  function pose(id){
    const {o,info}=mirrors.get(id)
    const c=V(info.mirrorCenter).applyMatrix4(o.matrixWorld)
    const up=V(info.mirrorUp).transformDirection(o.matrixWorld)
    const n=V(info.mirrorN).transformDirection(o.matrixWorld)
    const h=n.clone().cross(up).normalize()
    return {c,up,n,h}
  }
  function update(){
    camera.updateMatrixWorld()
    car.updateMatrixWorld(true)
    const draws=[]
    for(const [id,m] of mirrors){
      const {o,w,h}=m
      const {c,up,n,h:right}=pose(id)
      const delta=camera.position.clone().sub(c)
      const d=delta.dot(n)
      const ndc=c.clone().project(camera)
      const size=w*renderer.domElement.height*camera.projectionMatrix.elements[5]/(2*delta.length())
      if(d<.015||d/delta.length()<.10||Math.abs(ndc.z)>1||
         Math.abs(ndc.x)>1.24||Math.abs(ndc.y)>1.25||size<48){
        o.material=m.old
        continue
      }
      draws.push({c,up,n,right,d,delta,m})
    }
    if(!draws.length)return
    const clear=scene.background,previous=renderer.getRenderTarget()
    try{
      // Keep glass and edge beads out of the secondary view.
      for(const o of housings)o.visible=false
      for(const {o} of mirrors.values())o.visible=false
      scene.add(ground)
      scene.background=sky
      for(const {c,up,n,right,d,delta,m} of draws){
        const {target,w,h,info}=m
        const x=-delta.dot(right),y=-delta.dot(up)
        const extra=Math.min(.48,info.mirrorBulge*4*d/(w*w))
        const hw=w*(.5+extra),hh=h*(.5+extra)
        virtual.position.copy(camera.position).addScaledVector(n,-2*d)
        virtual.quaternion.setFromRotationMatrix(mapBasis.makeBasis(right,up,n.clone().negate()))
        virtual.updateMatrixWorld()
        virtual.near=d
        virtual.far=d+35
        virtual.projectionMatrix.makePerspective(x-hw,x+hw,y+hh,y-hh,d,virtual.far)
        virtual.projectionMatrixInverse.copy(virtual.projectionMatrix).invert()
        renderer.setRenderTarget(target)
        renderer.render(scene,virtual)
        m.o.material=m.live
      }
    }finally{
      renderer.setRenderTarget(previous)
      scene.background=clear
      scene.remove(ground)
      for(const o of housings)o.visible=true
      for(const {o} of mirrors.values())o.visible=true
    }
  }
  return {update,pose}
}
