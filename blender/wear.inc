from paintSpec import DINGS, LIMITS, TONE
MAPS=P/'maps'
def painted(m,atlas=None):
    nodes=m.node_tree.nodes
    wire=m.node_tree.links.new
    bs=nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=col(TONE)
    m.diffuse_color=col(TONE)
    for k,v in [('Roughness',.30),('Metallic',.012),('Coat Weight',.255),('Coat Roughness',.174)]:
        bs.inputs[k].default_value=v
    def mapnode(tag,y,raw):
        im=bpy.data.images.load(str(MAPS/(tag+'.png')))
        im.name='Enamel • '+tag
        if raw:im.colorspace_settings.name='Non-Color'
        im.pack()
        t=nodes.new('ShaderNodeTexImage'); t.image=im
        t.location=(-690,y);t.extension='EXTEND'
        return t
    if atlas:
        for n in list(nodes):
            if n.type=='TEX_IMAGE':nodes.remove(n)
        wire(mapnode(atlas,390,False).outputs[0],bs.inputs['Base Color'])
        if atlas in LIMITS:
            split=nodes.new('ShaderNodeSeparateColor');split.location=(-330,-30)
            wire(mapnode(atlas+'-orm',-60,True).outputs[0],split.inputs[0])
            wire(split.outputs[1],bs.inputs['Roughness'])
            wire(split.outputs[2],bs.inputs['Metallic'])
    return m
def dimple(o,key,center):
    cx,cz,rx,rz,a,depth=center
    me=o.data
    bm=bmesh.new();bm.from_mesh(me)
    def coords(v):
        x,y,z=v.co
        if key=='bonnet':x,z=-y,x
        X=x-cx;Z=z-cz
        u=(X*cos(a)+Z*sin(a))/rx
        w=(Z*cos(a)-X*sin(a))/rz
        return u,w
    # Subdivide only near the impact so borders, shut lines and UVs stay fixed.
    edges=set()
    for f in bm.faces:
        if any(u*u+w*w<11 for u,w in map(coords,f.verts)):
            edges.update(f.edges)
    if not edges:raise ValueError((o.name,center))
    bmesh.ops.subdivide_edges(bm,edges=list(edges),cuts=3 if key!='bonnet' else 1,use_grid_fill=True,smooth=0.)
    axis={'left':ey,'right':-ey,'bonnet':-ez}[key]
    best=0
    for v in bm.verts:
        u,w=coords(v)
        q=(u+.054*w*w)**2+(w-.11*u*u)**2
        if q>=9:continue
        d=depth*(1-.178*q)*math.exp(-.59*q)*(1-q/9)**2
        v.co+=axis*d
        best=max(best,d)
    assert best>depth*.78,(best,depth)
    print(o.name,'impact mm',round(best*1000,2))
    bm.normal_update();bm.to_mesh(me);bm.free();me.update()
def wrap(o,keys):
    me=o.data
    mats=[]
    for k in keys:
        m=painted(white.copy(),k);m.name='Enamel / '+k
        me.materials.append(m)
        mats.append(len(me.materials)-1)
    layer=me.uv_layers.new(name='Clear coat')
    for f in me.polygons:
        c=o.matrix_world@f.center
        if keys[0]=='rockerL':
            if c.z>.26 or abs(c.y)<.742:continue
            i=0 if c.y<0 else 1
        else:i=0
        key=keys[i]
        l,r,b,t=LIMITS[key]
        f.material_index=mats[i]
        for j in f.loop_indices:
            x,y,z=o.matrix_world@me.vertices[me.loops[j].vertex_index].co
            if key=='nose':
                if c.z>.50599:
                    # Planar mapping on the new shelf avoids collapsing the
                    # entire top cap into a single texture scanline.
                    x,z=y,.506-.35*(x+2.02)
                else:x=y+math.copysign(max(0,x+2.024-apron(z)),y)
            if key=='tail':x=y+math.copysign(max(0,1.864-x),y)
            layer.data[j].uv=((x-l)/(r-l),(z-b)/(t-b))
    me.update()
sc.frame_set(1)
bpy.context.view_layer.update()
painted(white)
for key in ['left','right','bonnet','roof','lip','wing','sponsor','tail seals']:
    painted(bpy.data.materials['Graphics / '+key],'hatchDisc' if key=='tail seals' else key)
for o in list(sc.objects):
    if o.type!='MESH':continue
    if o.name.startswith('Bodywork • Bianco'):wrap(o,['rockerL','rockerR'])
    if o.name.startswith('Nose and grille • Bianco'):wrap(o,['nose'])
    if o.name.startswith('Tailgate and rear bumper • Bianco'):wrap(o,['tail'])
    if o.name.startswith('OZ • lip'):o.data.materials[0]=matte
    if o.name.startswith(('Front door • outer','Evoluzione • flared','Bonnet • exterior')):
        key=o.active_material.name.split(' / ')[-1]
        for q in DINGS[key]:
            if (o.name.startswith('Front door') and q[0]>0) or (o.name.startswith('Evoluzione') and q[0]<0):continue
            dimple(o,key,q)
