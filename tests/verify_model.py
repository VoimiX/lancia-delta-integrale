import sys
sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")
from pathlib import Path
import struct,json
root=Path(__file__).resolve().parents[1]
p=root/('build' if '--rebuilt' in sys.argv else 'model')
glb=next(p.glob('*.glb')).read_bytes()
m,v,n,j,k=struct.unpack_from('<4sIII4s',glb)
assert m==b'glTF' and n==len(glb) and v==2 and k==b'JSON'
d=json.loads(glb[20:20+j])
assert all('bufferView' in x for x in d['images'])
print('Size',n,'nodes',len(d['nodes']),'meshes',len(d['meshes']),'embedded textures',len(d['images']))
triangles=sum(d['accessors'][prim['indices']]['count']//3 for o in d['nodes'] if 'mesh' in o for prim in d['meshes'][o['mesh']]['primitives'])
print('GLB scene triangles',triangles)
assert len(d['scenes'])==1 and all(prim.get('mode',4)==4 for m in d['meshes'] for prim in m['primitives'])
print('Blend',next(p.glob('*.blend')).stat().st_size)
import base64,bpy
assert base64.b64encode(glb) in next(p.glob("*.html")).read_bytes()
print("HTML • same asset")
bpy.ops.wm.open_mainfile(filepath=str(next(p.glob('*.blend')).resolve()),use_scripts=False)
scene=bpy.context.scene
images=[i for i in bpy.data.images if i.source=='FILE' and i.users]
print('Packed textures',len(images))
assert all(i.packed_file for i in images)
assert not bpy.data.libraries and not bpy.data.texts
assert not scene.render.use_stamp_filename
for i in images:
    assert i.filepath.replace('\\','/').startswith('//../blender/'),(i.name,Path(i.filepath).parent.name)
    asset=Path(bpy.path.abspath(i.filepath))
    assert asset.read_bytes()==i.packed_file.data,asset
    assert all(f.filepath.replace('\\','/')==i.filepath.replace('\\','/') for f in i.packed_files),i.name
objects=[ob for ob in scene.objects if ob.type=='MESH' and not ob.users_collection[0].name.startswith('Studio')]
faces=sum(len(o.data.polygons) for o in objects)
blender_tris=sum(len(o.data.loop_triangles) for o in objects)
assert triangles==blender_tris,(triangles,blender_tris)
print('Car mesh count',len(objects),'Blender polygons',faces,'triangles',blender_tris)
assert len(scene.collection.children)==17
assert len(d['animations'])==3
assert {d['nodes'][a['channels'][0]['target']['node']]['name'] for a in d['animations']}=={'Door_L','Door_R','Bonnet'}
assert 'Auxiliary lights' not in str(d)
import math
for frame,factor in [(1,0),(19,1),(33,1),(78,0)]:
    scene.frame_set(frame)
    for name,i,deg in [('Door_L',2,-63),('Door_R',2,63),('Bonnet',1,64)]:
        obj=bpy.data.objects[name]
        assert abs(math.degrees(obj.rotation_euler[i])-deg*factor)<.0001
print('Three hinges verified')
assert len([o for o in scene.objects if o.type=='CAMERA'])==13
print('Camera',scene.camera.name)
for o in scene.objects:
    if o.type=='EMPTY' and o.name.startswith('Wheel'):
        before=o.location.copy()
        o.rotation_euler.y=1.5
        bpy.context.view_layer.update()
        assert (o.location-before).length<1e-6
        assert len(o.children)==15
print('BLEND verified')

from mathutils import Vector
from mathutils.bvhtree import BVHTree
scene.frame_set(1)
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()

def surface(items):
    points=[]
    tris=[]
    for ob in items:
        if ob.type!='MESH':continue
        base=len(points)
        transform=ob.matrix_world.copy()
        points.extend(transform@v.co for v in ob.data.vertices)
        tris.extend(tuple(base+v for v in tri.vertices) for tri in ob.data.loop_triangles)
    return BVHTree.FromPolygons(points,tris,all_triangles=True)

def validate_bonnet():
    moving=bpy.data.collections['Bonnet'].objects
    # Ignore compression of the rubber seals when the hood closes.
    obstacles=surface([ob for ob in objects if ob.name=='Bodywork • continuous front wings'
                       or (ob.name.startswith('Nose and grille • ') and
                           ob.active_material.name!='Weatherstripping')])
    bracket=surface([moving['Bonnet • Gunmetal']])
    hoop=surface([moving['Bonnet • Nickel']])
    assert bracket.overlap(surface([moving['Bonnet • OZ • enamel']])), 'Detached striker bracket'
    assert bracket.overlap(hoop), 'Detached latch hoop'
    for frame in (1,2,4,8,12,16,19,33,61,72,77,78):
        scene.frame_set(frame)
        assert not surface(moving).overlap(obstacles),('Hood intersects the front panels',frame)
    scene.frame_set(1)
    print('Hood clears wings, cowl, lights and radiator carrier throughout sampled travel')
validate_bonnet()

# Check the actual cage triangles after joining and exporting. A disconnected
# bar is a separate island even if Blender joined it into the same object.
def validate_cage():
    from collections import defaultdict
    cage=[ob for ob in objects if ob.active_material.name.startswith('Cage • ')]
    tubes,=[ob for ob in cage if ob.active_material.name=='Cage • satin silver']
    assert all(ob.users_collection[0].name.startswith('03') for ob in cage)
    verts=[tubes.matrix_world@v.co for v in tubes.data.vertices]
    faces=[tuple(f.vertices) for f in tubes.data.loop_triangles]
    parent=list(range(len(verts)))
    def label(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    def connect(i,j):
        parent[label(i)]=label(j)
    for i,j,k in faces:
        connect(i,j)
        connect(i,k)
    pieces=defaultdict(list)
    for f in faces:pieces[label(f[0])].append(f)
    # Intersect separate tube surfaces. Count contact only at a physical joint.
    trees=[]
    for i,triangles in pieces.items():
        local={v:idx for idx,v in enumerate(sorted({a for face in triangles for a in face}))}
        tree=BVHTree.FromPolygons([verts[v] for v in local],
              [tuple(local[v] for v in t) for t in triangles],all_triangles=True)
        for j,other in trees:
            if tree.overlap(other):connect(i,j)
        trees.append((i,tree))
    groups={label(i) for i in pieces}
    assert len(groups)==1,('Suspended components',[(i,verts[i]) for i in groups])
    metal=BVHTree.FromPolygons(verts,faces,all_triangles=True)
    for s in (-1,1):
        for x in (-.679,-.114,.478):
            # Cast up from inside the floor. Every flange is seated into the floorpan.
            point=Vector((x,s*.623,.235))
            foot=metal.ray_cast(point,Vector((0,0,1)),.085)[0]
            assert foot and .285<foot.z<.2915,(point,foot)
        for x,z in [(-.679,.429),(.478,.428),(-.28,.511)]:
            hit=metal.ray_cast(Vector((x,s*.75,z)),Vector((0,-s,0)),.20)[0]
            assert hit and abs(s*hit.y-.643)<.00025,(x,s,z,hit)
        pos=metal.ray_cast(Vector((-.114,s*.75,.67)),Vector((0,-s,0)),.20)[0]
        assert pos is None,('Old high door crossing',pos)
    print('Joined cage',len(pieces),'pieces, floor mounts and door bars verified')

    assembly=surface(cage)
    for frame in (1,2,4,8,12,16,19,33,78):
        scene.frame_set(frame)
        for name in ('Door_L','Door_R'):
            door=surface(bpy.data.collections[name].objects)
            assert not door.overlap(assembly),('Door cuts into cage',name,frame)
    # With the doors open the waist strip must leave with the sash. A fixed
    # closed loop across the empty window opening used to look like a stray bar.
    scene.frame_set(33)
    for s in (-1,1):
        for x in (-.46,-.32,-.20,-.04,.04):
            for z in (.843,.849,.855,.861,.867,.873,.879):
                hit,pos,_,_,obj,_=scene.ray_cast(dg,Vector((x,s*.801,z)),Vector((0,-s,0)),distance=.110)
                assert not hit,('Strip across doorway',s,obj,pos)
    scene.frame_set(1)
    print('Both doors clear the cage including the handles and the A-pillar sleeves')
validate_cage()

def validate_spare_straps():
    hub=Vector((1.008,0,0))
    down=Vector((0,0,-1))

    def webbing(origin,ray):
        hit,pos,_,idx,obj,_=scene.ray_cast(dg,origin,ray,distance=.08)
        assert hit and obj.data.materials[obj.data.polygons[idx].material_index].name=='Sabelt • webbing',(origin,obj)
        return pos

    # Both edges of each band must rest close to the rim and turn down the tyre.
    for side in (-1,1):
        axis=Vector((.3035,side*.274,0)).normalized()
        across=axis.cross(down)
        for end in (-1,1):
            radial=end*axis
            for offset in (-.019,0,.019):
                p=hub+offset*across
                top=webbing(p+.155*radial-.86*down,down)
                flank=webbing(p+.335*radial-.72*down,-radial)
                assert .825<top.z<.826 and .297<(flank-hub).dot(radial)<.298,(top,flank)

    # Follow the same ray through both layers. Leave a small gap at the overlap.
    origin=hub-.86*down
    heights=[]
    for _ in range(4):
        pos=webbing(origin,down)
        heights.append(pos.z)
        origin=pos+.00001*down
    assert 0<heights[1]-heights[2]<.0005 and .004<heights[0]-heights[3]<.005,heights
    print('Two flat spare wheel straps verified at the rim, shoulders and crossing')
validate_spare_straps()

def trace(y,z,slope=0):
    direction=Vector((1,slope,0)).normalized()
    hit,pos,n,idx,obj,mat=scene.ray_cast(dg,Vector((-1.969,y,z))-direction*.19,direction,distance=.65)
    assert hit,(y,z,slope)
    return pos.x,obj.data.materials[obj.data.polygons[idx].material_index].name

# Check the actual outer surfaces in profile. Probe beside the axis of each
# lens to avoid the pole of its spherical cap. X increases towards the rear.
for side in (-1,1):
    for y,step in [(.67375,.053),(.49725,.0555)]:
        shelf,paint=trace(side*y,.492)
        glass,lens=trace(side*y,.629)
        edge,_=trace(side*y,.685)
        mask,trim=trace(side*y,.722)
        assert paint=='Enamel / nose' and lens=='Headlamps • convex crystal',(paint,lens)
        assert trim=='ABS • satin' and glass+.007<edge<mask,(glass,edge,mask,trim)
        assert abs(glass-shelf-step)<.0008,(side,y,glass,shelf)
    # The upper support must stay behind the black panel at the
    # rounded corner of the grille.
    support,material=trace(side*.410,.741)
    assert material=='ABS • satin' and abs(support-mask)<.0002,(side,support,material)
    rim,_=trace(side*.35,.492)
    chin,label=trace(side*.35,.184)
    crest,_=trace(side*.010,.711)
    assert label=='Graphics / lip' and .070<chin-rim<.077,(chin,rim,label)
    assert rim<crest<glass,(rim,crest,glass)
print('Both bumper shelves, four convex headlights, grille badge and lower rake verified')

for slope in (0,-.3,.3):
    depths=[]
    for side in (-1,1):
        z=.6168
        pitch=(.352+.043*(z-.523)/.215)/17
        for blade in range(1,17):
            y=(.008+blade*pitch)*side
            x,mat=trace(y,z,slope)
            assert mat=='Grille / anodised blades',(y,x,mat)
            if blade>=3 and blade<15:
                x2,mat=trace(y+side*.5*pitch,z,slope)
                assert mat=='Radiator / coolant tubes',(slope,blade,y,x2,mat)
                depths.append((x2-x)*1000)
    print(f'Rays from slope {slope}: 32 blades, {len(depths)} open gaps to coolant tubes at {min(depths):.1f}–{max(depths):.1f} mm')
for y,z in [(.09,.42),(-.09,.42),(.101,.299),(-.101,.299),(.51,.43),(-.51,.43),(.627,.252),(-.627,.252)]:
    x,mat=trace(y,z)
    print('Bumper',y,z,x,mat)
    assert x> -2.02
# Both front inserts sit behind the bumper. Probe the fitting separately
# from the indicator, and pass rays between the actual screen wires.
for side in (-1,1):
    for i in range(9):
        x,mat=trace(side*(.431+.221*i/8),.424)
        assert x> -2.021,(side,i,x,mat)
    for y,z,material,depth in [(.568,.423,'Nickel',-2.0062),
                                (.568,.444,'Aluminium',-1.9914),
                                (.604,.423,'ABS • satin',-2.0162),
                                (.651,.400,'Recess',-2.0164),
                                (.651,.446,'Recess',-2.0164)]:
        x,mat=trace(side*y,z)
        assert mat==material and abs(x-depth)<.0008,(side,y,z,x,mat)
    for start,stop,z,front,back in [(.435,.503,.412,-1.990,-1.966),
                                    (.614,.641,.409,-2.007,-1.987),
                                    (.590,.684,.252,-1.96982,-1.95082)]:
        hits=[trace(side*(start+i*(stop-start)/160),z)[0] for i in range(161)]
        assert min(hits)>front-.002 and abs(min(hits)-front)<.002,(side,start,min(hits))
        assert sum(x>back for x in hits)>65,(side,start,max(hits))
print('Recessed bumper inserts and open wire screens checked on both sides')

def quarter_width(side,x,z):
    hit,pos,n,idx,obj,mat=scene.ray_cast(dg,Vector((x,side*1.1,z)),Vector((0,-side,0)),distance=.45)
    assert hit,(side,x,z)
    return abs(pos.y)

# The upper sheet is nearly flat. Most of the flare is carried by a narrow
# sloping shelf, which continues into the upright portion of the rear lamp.
for x in (1.01,1.105,1.18,1.27,1.36,1.495,1.61,1.705):
    z=.695-.059*(x-.92)/.849
    widths=[]
    for side in (-1,1):
        profile=[quarter_width(side,x,z+offset) for offset in (-.009,.008,.021,.047,.095)]
        lower,outer,mid,inner,waist=profile
        assert lower>outer>mid>inner>waist and lower-inner>.045 and inner-waist<.008,(side,x,profile)
        widths.append(profile)
    assert max(abs(u-v) for u,v in zip(*widths))<.0002,(x,widths)
for side in (-1,1):
    for z in (.499,.552,.635,.707,.763,.778,.79,.80,.81):
        a=quarter_width(side,1.768,z)
        b=quarter_width(side,1.771,z)
        assert abs(a-b)<.006,(side,z,a,b)
    # Only the white bumper should be visible under the joint, up to each wheel arch.
    for x,z in ((1.57,.428),(1.618,.326),(1.685,.23),(1.735,.196)):
        hit,pos,n,idx,obj,mat=scene.ray_cast(dg,Vector((x,side*1.1,z)),Vector((0,-side,0)),distance=.45)
        assert hit,(side,x,z)
        finish=obj.data.materials[obj.data.polygons[idx].material_index].name
        assert finish=='Enamel / tail',(side,x,z,finish)
print('Both quarter profiles, lamp surrounds and white bumper returns checked')
print('Clearances OK')
print('Assembly check')
assert len(d['images'])>=15
for key in ('Gearbox and differential','Pedal box','Shift linkage and safety equipment'):
    assert any(key in node['name'] and node.get('children') for node in d['nodes'])
for y,z in [(-.469,.432),(-.344,.432),(-.231,.406)]:
    eye=bpy.data.objects['09  •  Pedals'].location
    target=Vector((-.586 if z>.42 else -.606,y,z))
    hit,pos,n,idx,obj,mat=scene.ray_cast(dg,eye,(target-eye).normalized(),distance=.7)
    assert hit and obj.users_collection[0].name.startswith('08'),(y,obj)
    print('Pedal face',y,'at',pos)
for y,front in [(-.344,-.209),(.344,-.179)]:
    hit,pos,n,idx,obj,mat=scene.ray_cast(dg,Vector((-.229,y,.405)),Vector((1,0,0)),distance=.55)
    print('Seat nose',y,pos,obj.name)
    assert abs(pos.x-front)<.001 and 'Cockpit' in obj.name
    assert pos.x-(-.458)>.245
# Both boots must have a clear path between the bucket seat and the
# sloping footrest. Probe at the former tray, bottle and clamp locations
# as well as across the floor so merged geometry cannot evade the check.
for x in (-.53,-.42,-.36,-.307,-.255,-.205):
    for y in (.16,.2,.245,.31,.367,.42,.489,.54):
        hit,pos,_,_,obj,_=scene.ray_cast(dg,Vector((x,y,.515)),Vector((0,0,-1)),distance=.24)
        assert hit and abs(pos.z-.295)<.001,('Co-driver floor obstructed',x,y,pos,obj)
for y in (.245,.44):
    hit,pos,_,_,obj,_=scene.ray_cast(dg,Vector((-.515,y,.4)),Vector((-1,0,0)),distance=.12)
    assert hit and -.615<pos.x<-.598 and 'Pedal box' in obj.name,('Missing footrest',y,pos,obj)
print('Co-driver footwell clear from the seat to the footrest')

# The low handbrake angles up towards the nose. Probe with the seats in
# place to catch a blocked sightline as well as a displaced grip or pivot.
def tunnel_hit(eye,target):
    ray=Vector(target)-Vector(eye)
    hit,pos,n,idx,obj,mat=scene.ray_cast(dg,Vector(eye),ray.normalized(),distance=ray.length+.002)
    assert hit and obj.users_collection[0].name.startswith('09'),(eye,target,obj)
    return pos,obj.data.materials[obj.data.polygons[idx].material_index].name

tip,grip=tunnel_hit((-.045,.008,.78),(-.045,.008,.51))
heel,sleeve=tunnel_hit((.020,.008,.78),(.020,.008,.48))
ball,resin=tunnel_hit((-.143,-.011,.92),(-.143,-.011,.68))
assert grip==sleeve=='Cockpit • antislip rubber' and resin=='Selector • polished resin'
assert .539<tip.z<.545 and .718<ball.z<.725 and ball.z-tip.z>.17
assert abs(math.degrees(math.atan2(tip.z-heel.z,heel.x-tip.x))-26)<.3
eye=(-.195,-.201,.89)
for pt,finish in [((-.143,-.011,.699),'Selector • polished resin'),
                  ((-.045,.008,.526),grip),((.063,.008,.473),'Cockpit • satin stainless')]:
    pos,material=tunnel_hit(eye,pt)
    assert material==finish,(pt,pos,material)
up=Vector((.027,-.009,.191)).normalized()
for h,r,finish in ((0,.024,resin),(.060,.028,'Cockpit • satin stainless'),(.135,.008,'Gunmetal')):
    target=Vector((-.143,-.011,.699))-up*h
    pos,material=tunnel_hit(target+Vector((0,.079,0)),target)
    assert material==finish and abs((pos-target).length-r)<.0008,(h,material,pos)
print('Low handbrake, slim selector shaft, collar, ball and cabin sightlines checked')

# Front and rear wheel openings on both sides must be clear of the old
# rectangular mud flaps and the fasteners that used to project past the arch.
for side in (-1,1):
    for x in (-.885,1.59):
        for z,stop in ((.09,.62),(.13,.62),(.245,.858)):
            for offset in (-.01,0,.01,.02):
                hit,pos,n,idx,obj,mat=scene.ray_cast(dg,Vector((x+offset,side*1.04,z)),
                                                    Vector((0,-side,0)),distance=1.04-stop)
                assert not hit,(side,x+offset,z,pos,obj)
print('All four wheel openings clear of projecting flaps and retainers')
print('Frame corner junction')
for side in [-1,1]:
    for radius,cz,cy,angle in [(.010,.716,.39-.002-.010*math.sqrt(1.04),0),(.014,.544,.390-.182*.2-.014*math.sqrt(1.04),-90)]:
        for i in range(19):
            a=math.radians(angle+(4.2 if angle<0 else 5)*i)
            names=[]
            for j in range(17):
                r=radius+.0005*j
                x,name=trace(side*(cy+math.cos(a)*r),cz+math.sin(a)*r)
                names.append(name)
            assert all(q in ('Nickel','Rosso corsa') for q in names) and len(set(names))==2,(side,a,names)
print('Bezel-to-inlay continuity OK')
print('Paint and glazing check')
mirrors={n['extras']['mirrorId']: n for n in d['nodes'] if 'mirrorId' in n.get('extras',{})}
assert set(mirrors)=={'L','R','cabin'}
for i in ('L','R','cabin'):
    name='Door_'+i if i!='cabin' else '03   /   Cockpit and cage'
    node=next(o for o in d['nodes'] if o['name']==name)
    assert d['nodes'].index(mirrors[i]) in node['children']
    ob=bpy.data.objects['Rear view • '+i]
    assert ob.parent.name==name
    c=ob.matrix_world@ob.data.vertices[0].co
    scene.frame_set(33)
    c2=ob.matrix_world@ob.data.vertices[0].co
    assert (c2-c).length>.19 if i!='cabin' else (c2-c).length<1e-5
    scene.frame_set(1)
maps={m['name'] for m in d['materials'] if 'metallicRoughnessTexture' in m.get('pbrMetallicRoughness',{})}
assert {'Enamel / rockerL','Enamel / rockerR','Enamel / nose','Enamel / tail','Graphics / left','Graphics / right','Graphics / bonnet'}<=maps
assert bpy.data.materials['Bianco • paint'].diffuse_color[0]<.76
for k in ['L','R']:
    c=bpy.data.collections['Door_'+k]
    assert any(o.name.startswith('Mirror • aerodynamic fairing') for o in c.objects)
    for o in c.objects:
        if o.name.startswith('Mirror • aerodynamic fairing'):
            assert max((o.matrix_world@v.co).length for v in o.data.vertices)<1.6
            assert max(abs((o.matrix_world@v.co).y) for v in o.data.vertices)<.93
print('Three independent mirror faces, linked to the correct assemblies. Paint textures OK.')
# Signed separation from the modeled sunstrip. An outside shoe used to
# pierce the racing banner even though the main mirror was in the cabin.
sc=scene
for ob in sc.objects:
    if ob.type=='MESH' and any(m and m.name=='Graphics / visor' for m in ob.data.materials):
        verts=[ob.matrix_world@v.co for v in ob.data.vertices]
        faces=[list(f.vertices) for f in ob.data.loop_triangles if ob.data.materials[f.material_index].name=='Graphics / visor']
        wind=BVHTree.FromPolygons(verts,faces,all_triangles=True)
separations={}
for ob in sc.objects:
    if ob.type!='MESH' or not ob.name.startswith(('Mirror •','Rear view •')):continue
    pts=[ob.matrix_world@v.co for v in ob.data.vertices]
    if abs(pts[0].y)>.3:continue
    ds=[]
    for q in pts:
        hit,n,i,distance=wind.find_nearest(q)
        if n.x<0:n=-n
        ds.append((q-hit).dot(n)*1000)
    separations[ob.name]=min(ds)
    assert min(ds)>0,(ob.name,min(ds))
assert 0<separations['Mirror • screen cushion']<1
assert separations['Mirror • mounting shoe']>=2.8
print('Cabin mirror clearance (mm)',min(separations.values()),'including rubber support')
wing=bpy.data.objects['Bodywork • continuous front wings']
assert {'Graphics / left','Graphics / right','Graphics / bonnet'} <= {m.name for m in wing.data.materials}
assert len(wing.data.uv_layers)==1
# Test the central region of all three mirrors from just outside each bezel.
for key in ('L','R','cabin'):
    face=bpy.data.objects['Rear view • '+key]
    def local(field):
        x,z,negative_y=face[field]
        return Vector((x,-negative_y,z))
    c,n,up=local('mirrorCenter'),local('mirrorN'),local('mirrorUp')
    u=n.cross(up)
    assert abs(u.length-1)<.00001
    for a in [-.15,0,.15]:
        for b in [-.20,.0,.20]:
            origin=c+u*(a*face['mirrorWidth'])+up*(b*face['mirrorHeight'])+n*.025
            hit,pos,normal,idx,obj,mat=scene.ray_cast(dg,origin,-n,distance=.03)
            assert hit and obj==face,(key,a,b,obj)
print('All three mirrors have clear glass and correct orientation.')
