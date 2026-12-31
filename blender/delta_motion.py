import sys
sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")
import bpy,bmesh,math,os,time
from pathlib import Path
from mathutils import Vector as V,Matrix,Euler
from math import sin,cos,pi,sqrt,atan2
P=Path(__file__).resolve().parent
OUT=P.parent/'build'/'base'
OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.unit_settings.system='METRIC'
def linear(v):return (v/255/12.92 if v<10.32 else ((v/255+.055)/1.055)**2.4)
def col(c):return tuple(linear(v) for v in bytes.fromhex(c.strip('#')))+(1,)
def material(n,c,r=.31,m=0,tex=None,alpha=1,coat=0):
    a=bpy.data.materials.new(n)
    a.use_nodes=True
    nd=a.node_tree.nodes
    bs=nd.get("Principled BSDF")
    a.diffuse_color=col(c)[:3]+(alpha,)
    for k,v in [('Base Color',col(c)),('Roughness',r),('Metallic',m),('Coat Weight',coat),('Coat Roughness',.15),('Alpha',alpha)]:bs.inputs[k].default_value=v
    if tex:
        it=nd.new('ShaderNodeTexImage')
        it.location=(-410,300)
        it.image=bpy.data.images.load(str(P/'textures'/(tex+'.png')))
        it.image.pack()
        it.extension='EXTEND'
        a.node_tree.links.new(it.outputs[0],bs.inputs[0])
    if alpha<1:
        a.surface_render_method='BLENDED'
        a.use_transparency_overlap=False
    return a
white=material('Bianco • paint','fafaf7',.255,.065,coat=.45)
matte=material('OZ • enamel','f4f4ef',.34,.23)
rubber=material('Michelin • sidewall','232326',.58)
tread=material('Rubber • tread','1b1b1d',.7)
blk=material('ABS • satin','14151a',.355)
trim=material('Weatherstripping','090a0d',.55)
gap=material('Panel joints','26262b',.52)
deep=material('Recess','06070a',.87)
al=material('Aluminium','9ca1ac',.325,.79)
chrome=material('Nickel','dae0e5',.185,.88)
steel=material('Gunmetal','484b50',.37,.68)
gold=material('Fasteners','bc8638',.29,.71)
brake=material('Brembo','b52013',.345,.4)
amber=material('Signal • amber','ff6904',.25,.18,coat=.56)
ruby=material('Stop • ruby','b7080f',.22,.19,coat=.68)
scarlet=material('Rear • prisms','f41d0e',.27,.23)
red=material('Rosso corsa','e51227',.33,.09)
blue=material('Squadra Corse','0a1a39',.29)
cyan=material('Celeste','32b7e5',.29)
glass=material('Smoked laminated glass','223347',.145,.145,alpha=.49,coat=.12)
light=material('Reflector • silver','adb8c6',.219,.79)
lens=material('Optical glass','cddce3',.115,.21,alpha=.28,coat=.54)
rib=material('Prismatic flutes','deebfc',.225,.57)
seat=material('Alcantara','191c25',.87)
belt=material('Sabelt • webbing','db0d19',.57)
navy=material('Cloth • navy','0c1a31',.8)
tex={n:material('Graphics / '+n,'ffffff',.31,.015,n,coat=.153) for n in 'left right bonnet roof visor wing lip reg hatch tyre lens badge seat sponsor rear emblem'.split()}
def seq(a,b,n):return [a+(b-a)*i/n for i in range(n+1)]
def clamp(t):return min(1,max(0,t))
def mix(a,b,t):return a+(b-a)*t
def ler(x,p):
    for (a,u),(b,v) in zip(p,p[1:]):
        if x<=b:return mix(u,v,clamp((x-a)/(b-a)))
    return p[-1][1]
ex,ey,ez=V((1,0,0)),V((0,1,0)),V((0,0,1))
def group(name,loc=(0,0,0)):
    global collection,parent,origin
    collection=bpy.data.collections.new(name)
    sc.collection.children.link(collection)
    parent=bpy.data.objects.new(name,None)
    collection.objects.link(parent)
    parent.empty_display_size=.07
    origin=V(loc)
    parent.location=origin
def use(name):
    global collection,parent,origin
    collection=bpy.data.collections[name]
    parent=collection.objects[name]
    origin=parent.location.copy()
body='01   /   Bodywork'
glazing='02   /   Glazing and roof'
doors={-1:'Door_L',1:'Door_R'}
def obj(name,me,mat):
    ob=bpy.data.objects.new(name,me)
    collection.objects.link(ob)
    ob.parent=parent
    ob.location=-origin
    ob.data.materials.append(mat)
    return ob
def mesh(name,verts,faces,mat,uv=None,smooth=False,hint=None,closed=False):
    me=bpy.data.meshes.new(name)
    me.from_pydata(verts,[],faces)
    if closed:
        bm=bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(me)
        bm.free()
    elif hint is not None:
        if sum((f.normal.dot(V(hint))*f.area) for f in me.polygons)<0:me.flip_normals()
    if uv:
        layer=me.uv_layers.new()
        flat=[e for l in me.loops for e in uv[l.vertex_index]]
        layer.data.foreach_set('uv',flat)
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    me.update()
    return obj(name,me,mat)
def grid(n,A,B,fn,mat,hint=None,uv=None,smooth=True,cycle=False):
    v=[fn(a,b) for b in B for a in A]
    uv=[uv(a,b) for b in B for a in A] if uv else None
    k=len(A)
    f=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(B)-1) for j in range(k if cycle else k-1)]
    return mesh(n,v,f,mat,uv,smooth,hint)
def panel(n,c,u,v,mat):
    return grid(n,[-.5,.5],[-.5,.5],lambda a,b:V(c)+a*V(u)+b*V(v),mat,uv=lambda a,b:(a+.5,b+.5))
def block(n,c,d,mat,bevel=.004,rot=None):
    bm=bmesh.new()
    bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts:v.co=V([v.co[i]*d[i] for i in range(3)])
    if bevel:
        r=min(bevel,min(d)*.485)
        bmesh.ops.bevel(bm,geom=list(bm.edges),offset=r,segments=(10 if r>.015 else 6 if r>.006 else 3 if r>.002 else 2),profile=.5,affect='EDGES')
    if rot:
        R=rot if isinstance(rot,Matrix) else Euler(rot).to_matrix()
        for v in bm.verts:v.co=R@v.co
    bm.normal_update()
    for face in bm.faces:
        face.smooth=bool(bevel)
    me=bpy.data.meshes.new(n)
    bm.to_mesh(me)
    bm.free()
    if bevel:
        # Keep broad flat faces planar, with continuous normals on the fillets.
        unrotate=R.transposed() if rot else Matrix.Identity(3)
        ns=[]
        for v in me.vertices:
            pt=unrotate@v.co
            nearest=V([max(-d[k]/2+r,min(d[k]/2-r,pt[k])) for k in range(3)])
            normal=(pt-nearest).normalized()
            ns.append((R@normal if rot else normal)[:])
        me.normals_split_custom_set_from_vertices(ns)
    o=obj(n,me,mat)
    o.location=V(c)-origin
    return o
def basis(axis):
    w=V(axis).normalized()
    u=(ey if abs(w.dot(ey))<.8 else ez).cross(w).normalized()
    return u,w.cross(u),w
def spin(n,c,axis,rz,mat,N=48,smooth=True,seal=False):
    u,v,w=basis(axis)
    p=V(c)
    vs=[p+w*z+r*(cos(a)*u+sin(a)*v) for r,z in rz for a in seq(0,2*pi,N)[:-1]]
    f=[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(len(rz)-1) for j in range(N)]
    if seal:
        f+=[tuple(reversed(range(N))),tuple(range(len(vs)-N,len(vs)))]
    ob=mesh(n,vs,f,mat,smooth=smooth)
    if seal:
        for j in [-1,-2]:ob.data.polygons[j].use_smooth=False
    return ob
def cyl(n,c,axis,r,h,mat,N=32,bevel=0):
    b=min(h*.42,bevel,r*.4)
    rz=[(r,-h/2),(r,h/2)] if not b else [(r-b,-h/2),(r,-h/2+b),(r,h/2-b),(r-b,h/2)]
    return spin(n,c,axis,rz,mat,N,N>10,True)
def rod(n,a,b,r,m,N=12):
    a,b=V(a),V(b)
    return cyl(n,(a+b)*.5,b-a,r,(a-b).length,m,N)
def line(n,pts,r,m,N=8,loop=False):
    ps=[V(p) for p in pts]
    vs=[]
    for i,p in enumerate(ps):
        w=(ps[(i+1)%len(ps)]-ps[i-1]).normalized() if loop or 0<i<len(ps)-1 else (ps[1]-ps[0] if not i else ps[-1]-ps[-2]).normalized()
        if not i:u=basis(w)[0]
        v=w.cross(u).normalized()
        u=v.cross(w)
        vs.extend(p+r*(cos(a)*u+sin(a)*v) for a in seq(0,2*pi,N)[:-1])
    f=[(i*N+j,i*N+(j+1)%N,((i+1)*N+(j+1)%N)%len(vs),((i+1)*N+j)%len(vs)) for i in range(len(ps)-(not loop)) for j in range(N)]
    return mesh(n,vs,f,m,smooth=True)
def ring(n,c,axis,r,t,m,N=56,K=8):
    return spin(n,c,axis,[(r+t*cos(a),t*sin(a)) for a in seq(0,2*pi,K)],m,N)
def path(n,p,r,mat):
    return line(n,[V(a).lerp(V(b),u) for a,b in zip(p,p[1:]) for u in [0,.12,.88]]+[p[-1]],r,mat)
sides=[-1,1]
axles=[-1.27,1.21]
zc=.304
R=.343
def blend(x,keys):
    if x<=keys[0][0]:return keys[0][1]
    if x>=keys[-1][0]:return keys[-1][1]
    def slope(i):
        if i==0 or i==len(keys)-1:return 0
        a,b,c=keys[i-1:i+2]
        l=(b[1]-a[1])/(b[0]-a[0])
        r=(c[1]-b[1])/(c[0]-b[0])
        return 0 if l*r<=0 else 2*l*r/(l+r)
    for i,((a,u),(b,v)) in enumerate(zip(keys,keys[1:])):
        if x<=b:
            t=(x-a)/(b-a)
            return mix(u,v,t*t*(3-2*t))+t*(1-t)*(b-a)*((1-t)*slope(i)-t*slope(i+1))
def shoulder(x):
    return blend(x,[(-2.01,.739),(-1.945,.764),(-1.61,.799),(-1.16,.831),(-.794,.853),(.5,.862),(1.19,.867),(1.585,.857),(1.769,.829)])
def base(x):
    return blend(x,[(-2.05,.702),(-1.96,.777),(-1.83,.794),(-1.4,.801),(-.8,.797),(-.4,.795),(.5,.795),(.87,.799),(1.4,.794),(1.66,.784),(1.769,.778)])
def wide(x):
    return blend(x,[(-2.05,.0),(-1.972,.022),(-1.9,.065),(-1.685,.086),(-1.1,.089),(-.907,.082),(-.849,.066),(-.814,.009),(-.794,0),(.476,0),(.535,.002),(.635,.018),(.79,.055),(.95,.080),(1.2,.092),(1.44,.085),(1.61,.068),(1.72,.043),(1.769,.019)])
def rear_fold(x):
    # The upper fold starts below the rear handle and runs into the amber lens.
    return .695-.059*clamp((x-.92)/.849)
def fold_height(x):
    return .017+.020*clamp(wide(x)/.092)
def soft_ramp(z,r):
    # Straight sheet between two small tangent bends.
    if z<=-r:return 0
    if z>=r:return z
    return (z+r)**2/(4*r)
def flare_width(x,z):
    h=fold_height(x)
    u=rear_fold(x)-z
    flare=(soft_ramp(u+h,.010)-soft_ramp(u,.006))/h
    draw=blend(u,[(0,1),(.085,.986),(.20,.946),(.34,.83),(.53,.59)])
    return wide(x)*flare*draw
def sy(x,z):
    t=shoulder(x)-z
    width=base(x)+ler(z,[(.14,-.049),(.258,-.02),(.466,0),(.483,.001),(.49,.004),(.501,.004),(.51,-.001),(.67,-.003),(.92,-.026)])
    lip=blend(t,[(0,-.026),(.008,-.012),(.021,-.004),(.041,0)])
    if x<=.476:
        return width+wide(x)*blend(t,[(0,.02),(.058,.30),(.101,.83),(.128,.975),(.165,1),(.361,.97),(.53,.87),(.7,.62)])+lip
    # Keep the area behind the handle nearly flat. The flare begins below it.
    panel=width+lip+flare_width(x,z)
    # Return the panel to the rubber seat of the vertical rear lamp.
    seat=.771-.013*clamp((z-.491)/.276)
    return mix(panel,seat,blend(x,[(1.721,0),(1.754,.31),(1.769,1)])*blend(z,[(.422,0),(.483,1),(.768,1),(.823,0)]))
def sidept(x,z,s,o=0):return (x,s*(sy(x,z)+o),z)
def suv(x,z,s):
    if x>.65:
        # Unfold some of the distance across the bends into the side artwork.
        # The top edge stays in register with the pillar on both sides.
        amount=blend(x,[(.65,0),(.96,.72),(1.34,1)])
        if x<1.17:amount*=blend(z,[(.56,0),(.65,1)])
        lip=blend(shoulder(x)-z,[(0,0),(.008,.010),(.02,.015),(.049,.018)])
        x-=amount*.64*(lip+flare_width(x,z))
    return ((x+2.1)/4 if s==-1 else (1.9-x)/4,(z-.15)/1.23)
def arch(x):
    u=min(abs(x-a) for a in axles)
    if u>R+.012:return .179
    if u>R:return mix(zc,.179,(u-R)/.012)
    return zc+sqrt(max(0,R**2-u*u))
def rear_arch_limit(z,r=R,hub=zc,x=axles[1]):
    if z<hub:return x+r+.012*(hub-z)/(hub-.179)
    return x+sqrt(max(0,r*r-(z-hub)**2))
def body_stations(radius=R):
    stations=seq(-1.98,1.769,280)[:-1]+seq(1.712,1.769,16)
    stations+=[-1.95,-1.908,-1.9,-.908,-.849,-.835,-.814,-.794,-.758,.115,
               .476,.535,.596,.92,1.286,rear_arch_limit(.482),1.67,1.721,1.726,1.754]
    stations+=[a+s*(radius+b) for a in axles for s in sides for b in [0,.006,.012,.014]]
    stations+=[a+radius*cos(t) for a in axles for t in seq(.01,pi-.01,88)]
    return sorted(set(stations))
def sideDecal(s):return tex['left' if s==-1 else 'right']
group('01   /   Bodywork')
xs=body_stations()
for s in sides:
    verts=[];uv=[];fs=[]
    for idx,x in enumerate([x for x in xs if x<=-.758 or x>=.115]):
        top=shoulder(x);bot=arch(x)
        if x>axles[1]:bot=max(bot,.482)
        zs=[bot]+[max(bot+.0001,z) for z in [.26,.372,.465,.482,.49,.501,.51,.57,.631]]+[top-k for k in [.162,.14,.128,.116,.107,.099,.085,.075,.062,.051,.041,.031,.023,.016,.009,.005,.002,0]]
        if x>.476:
            # Follow both bends with continuous rows, including the last
            # few millimetres of the return beside the lamp gasket.
            fold=rear_fold(x)
            zs=[bot,.26,.372,.422,.465,.482,.49,.501,.51,.57,fold-.038]
            zs.extend(fold+d for d in (-.016,-.009,-.006,-.004,-.002,0,.002,.004,.006,.009))
            zs.extend(fold+fold_height(x)+d for d in (-.010,-.006,-.003,0,.003,.006,.010,.018,.034))
            zs.extend([.753,.767,.778,.79,.80,.81])
            zs.extend(top-k for k in (.041,.031,.023,.016,.009,.005,.002,0))
        zs=sorted(set(round(z,6) for z in zs if z>=bot-.000001))
        zs=[z for z in zs if z>bot+.0002]
        zs=[bot]+zs
        # The front of the wing is lofted around the lamp opening in wings.inc.
        if x < -1.90:zs=[z for z in zs if z<=.51]
        verts.extend(sidept(x,z,s) for z in zs)
        uv.extend(suv(x,z,s) for z in zs)
        j=len(verts)-len(zs)
        if idx and x!=.115:
            a=b=0
            while a<len(prev)-1 or b<len(zs)-1:
                if x==-1.90 and zs[b]>=.51 and a==len(prev)-1:break
                if b==len(zs)-1 or (a<len(prev)-1 and prev[a+1]<zs[b+1]):
                    fs.append((i+a,j+b,i+a+1));a+=1
                else:
                    fs.append((i+a,j+b,j+b+1));b+=1
        i=j;prev=zs
    mesh('Evoluzione • flared side panels',verts,fs,sideDecal(s),uv,True,ey*s)
    for cx in axles:
        q=[(cx-R-.012,.179)]+[(cx-R*cos(t),zc+R*sin(t)) for t in seq(0,pi,112)]
        if cx==axles[1]:
            # Roll the end of the liner under the bumper's curved lower edge.
            q.extend((rear_arch_limit(z)+dx,z) for z,dx in
                     ((.260,0),(.223,0),(.207,.0005),(.197,.002),(.192,.004),(.190,.008)))
        else:
            q.append((cx+R+.012,.179))
        def lip_inset(x,z):
            if cx!=axles[1] or x<=cx or z>=zc:return 0
            return ler(z,[(.19,.018),(.197,.009),(.223,.005),(.26,.003),(zc,0)])
        grid('Rolled arch lip',q,[0,.008,.024],lambda p,h:sidept(*p,s,-h-lip_inset(*p)),white,None)
        line('Wheel opening edge',[sidept(x,z,s,-.001-lip_inset(x,z)) for x,z in q],.0035,gap)
        grid('Inner wheel housing',q,[.585,.855],lambda p,w:(p[0],s*min(w,sy(*p)-.015-lip_inset(*p)),p[1]),trim)
        cyl('Arch • light trap',(cx,.589*s,zc+.044),ey,.302,.04,deep,56)
    block('Sill • aero extension',(-.031,s*.785,.206),(1.696,.079,.104),white,.023)
    block('Sill • return',(-.031,s*.785,.165),(1.66,.08,.019),blk)
    def seam(points,th=.0026):
        # Trace the door gap right up to the waist seal. Sample the bends
        # closely so the seam follows the sheet rather than bridging it.
        ps=[]
        for (x,z),(X,Z) in zip(points,points[1:]):
            count=max(1,math.ceil(math.hypot(X-x,Z-z)/.0035))
            ps.extend((mix(x,X,t),mix(z,Z,t)) for t in seq(0,1,count)[:-1])
        line('Shut line',[sidept(x,z,s,-.00015) for x,z in ps+[points[-1]]],th,gap,8)
    seam([(.115,.258),(.523,.253),(.576,.267),(.866,.501),(.960,.554),
          (.964,.561),(.980,.826),(.973,shoulder(.973))])
    # Boxed door posts, threshold and inner weather seal
    for xx in [-.76,.116]:
        block('Jamb', (xx+(-.017 if xx<0 else .017),s*.711,.55),(.046,.066,.589),white,.012)
        block('Vertical seal',(xx,s*.71,.565),(.019,.024,.597),trim,.009)
        line('Seam',[sidept(xx,z,s,.0003) for z in seq(.261,shoulder(xx),47)],.003,gap)
    block('Threshold',(-.32,s*.718,.234),(.88,.108,.049),white,.013)
    block('Threshold • trim',(-.32,s*.719,.261),(.808,.066,.013),steel,.006)
    line('Threshold • seal',[(x,s*.704,.268) for x in seq(-.76,.119,21)],.009,trim)
    block('Rear door • striker',(.113,s*.741,.662),(.021,.043,.051),chrome,.005)
    for z in [.396,.732]:
        block('Hinge clevis',(-.76,s*.751,z),(.066,.055,.062),al,.009)
        cyl('Hinge • pivot',(-.743,s*.772,z),ez,.012,.097,chrome,24,.003)
    group(doors[s],(-.743,s*.772,.556))
    dx=seq(-.755,.112,48)
    steps=[.26,.272,.31,.378,.42,.465,.482,.49,.501,.51,.58,.635,.688,.718,.746,.766,.787,.8,.812,.82,.83,.836,.844,.849,.855]
    def outline(x,z):return mix(.26,shoulder(x),(z-.26)/.595)
    def skin(x,z):return sidept(x,outline(x,z),s)
    grid('Front door • outer skin',dx,steps,skin,sideDecal(s),s*ey,lambda x,z:suv(x,outline(x,z),s))
    def lip(x,z,t):
        a,b,h=skin(x,z)
        return a,mix(b,s*.715,t),h
    for xx in [dx[0],dx[-1]]:
        grid('Door • edge',steps,[0,1],lambda z,t:lip(xx,z,t),white,ex*(1 if xx>0 else -1))
        line('Door • hem',[lip(xx,z,.02) for z in steps],.0025,white)
    for z in [steps[0],steps[-1]]:
        grid('Door • return',dx,[0,1],lambda x,t:lip(x,z,t),white,ez*(1 if z>.6 else -1))
    grid('Door • inner pressing',dx,steps,lambda x,z:lip(x,z,1),white,-ey*s)
    line('Door • seal',[(-.74,s*.719,.281),(.089,s*.719,.281),(.097,s*.719,.831)],.007,trim)
    block('Door • trim',(-.32,s*.711,.559),(.784,.025,.523),seat,.012)
    block('Door • bolster',(-.322,s*.705,.79),(.79,.034,.067),blk,.015)
    block('Door • inset',(-.322,s*.695,.565),(.714,.01,.308),gap,.005)
    block('Door • latch',(-.517,s*.682,.706),(.156,.019,.055),blk,.008)
    block('Door • release',(-.526,s*.67,.709),(.105,.014,.017),chrome,.006)
    for j in [-1,1]:
        for z in [.338,.771]:cyl('Door • clips',(-.32+j*.351,s*.689,z),ey,.008,.021,al,16)
    for x in [-.398,-.218]:
        block('Door • pull base',(x,s*.688,.589),(.03,.022,.04),blk)
        rod('Door • webbing',(x,s*.68,.588),(x,s*.659,.527),.012,red)
    block('Door • pull',(-.308,s*.659,.527),(.201,.023,.022),red,.01)
    block('Door • lock face',(.114,s*.749,.662),(.005,.046,.09),steel,.002)
    cyl('Door • lock catch',(.118,s*.749,.662),ex,.016,.005,blk)
    for x in [.011,.871]:
        if x>.4:use(body)
        w=sy(x,.76)
        block('Recessed handle',(x,s*(w+.006),.759),(.185,.02,.068),blk,.009)
        block('Latch',(x+.009,s*(w+.018),.766),(.133,.01,.025),gap)
        cyl('Lock cylinder',(x-.067,s*(w+.02),.753),ey,.009,.006,chrome)
    use(body)
    cyl('Repeaters',sidept(-.86,.706,s,.004),ey,.021,.019,amber,24,.004)
block('Floorpan',(-.043,0,.23),(3.67,1.201,.13),trim,.025)
block('Passenger cell floor',(-.04,0,.229),(1.761,1.53,.125),blk,.025)
for x in axles:
    rod('Crossmember',(x,-.74,.291),(x,.74,.291),.054,steel)
    block('Inner tub',(x,0,.425),(.779,1.17,.455 if x>0 else .094),trim,.042)
def hoodZ(x,y):
    w=sy(x,shoulder(x))
    return shoulder(x)+.032*(1-(abs(y)/w)**2)+blend(x,[(-1.98,0),(-1.74,.012),(-1.26,.033),(-.99,.034),(-.8,0)])*blend(abs(y),[(0,1),(.326,1),(.349,.86),(.39,.04),(.407,0)])
hx=sorted(set(seq(-1.98,-.788,82)+[-.835]+[-1.945,-1.9,-1.16,-.849,-.814,-.794]))
def hoodP(x,v):
    y=v*sy(x,shoulder(x))
    return (x,y,hoodZ(x,y))
def bonnet(x,y):return (x,y,hoodZ(x,y))
def buv(x,y):return ((.9-y)/1.8,(x+2.05)/1.35)
track=[x for x in hx if x<=-.835]
for s in sides:
    def rail(x,u):return s*mix(.593,sy(x,shoulder(x)),u)
    # Use the same longitudinal samples on both sides of the shoulder.
    fixed_track=[x for x in xs if -1.90<=x<=-.835]
    def wing_point(x,u):
        if u<1:return bonnet(x,rail(x,u))
        height=round(shoulder(x),6)
        return sidept(x,height,s)
    grid('Fender top',fixed_track,seq(0,1,16),wing_point,tex['bonnet'],ez,lambda x,u:buv(x,rail(x,u)))
    grid('Bonnet seal',fixed_track,[.586,.593],lambda x,y:(x,s*y,hoodZ(x,.593)-.007),trim,ez)
    grid('Fender return',fixed_track,[0,1],lambda x,t:(x,s*.593,hoodZ(x,.593)-t*.181),white,-ey*s)
    block('Hinge foot',(-.849,s*.512,.823),(.108,.045,.044),steel,.011)
    cyl('Hinge axle',(-.835,s*.512,.854),ey,.013,.067,al,24,.002)
grid('Fixed cowl',[x for x in hx if x>=-.835],seq(-1,1,82),hoodP,tex['bonnet'],ez,lambda x,u:buv(x,hoodP(x,u)[1]))
group('Bonnet',(-.835,0,.866))
ys=seq(-.588,.588,112)
grid('Bonnet • exterior',track,ys,bonnet,tex['bonnet'],ez,buv)
grid('Bonnet • backing',track,ys,lambda x,y:(x,y,hoodZ(x,y)-.013),matte,-ez)
for x in [track[0],track[-1]]:
    grid('Bonnet • edge',ys,[0,.013],lambda y,t:(x,y,hoodZ(x,y)-t),white)
for s in sides:
    grid('Bonnet • side',track,[0,.013],lambda x,t:(x,s*.588,hoodZ(x,.588)-t),white,ey*s)
    for y in [.558,.38]:
        line('Bonnet • stamped rib',[(x,s*y,hoodZ(x,y)-.015) for x in track[2:-2]],.0125,matte,16)
    for x,y in [(-1.82,.548),(-.912,.544)]:
        z=hoodZ(x,y)
        cyl('Dzus plate',(x,s*y,z+.002),ez,.025,.008,al,24,.002)
        cyl('Dzus pin',(x,s*y,z+.009),ez,.01,.011,chrome,8)
        ring('Lock loop',(x-.017,s*y,z+.015),ez,.015,.002,steel,20)
    for j in range(6):
        x=-1.644+j*.021
        line('Bonnet • louvre',[(x,s*y,hoodZ(x,y)+.001) for y in seq(.296,.505,36)],.0052,trim,12)
        line('Bonnet • louvre inside',[(x,s*y,hoodZ(x,y)-.013) for y in seq(.296,.505,36)],.0052,blk,8)
    for j in range(5):
        x=-1.057+j*.026
        line('Cowl • vents',[(x,s*y,hoodZ(x,y)+.001) for y in seq(.006,.36,36)],.006,blk,12)
        line('Cowl • vent inside',[(x,s*y,hoodZ(x,y)-.013) for y in seq(.006,.36,36)],.006,blk,8)
    block('Hinge bracket',(-.881,s*.511,.839),(.116,.025,.037),al,.008,(0,-.076,0))
for x in [-1.917,-1.47,-1.128,-.879]:
    line('Bonnet cross rib',[(x,y,hoodZ(x,y)-.017) for y in ys[3:-3]],.012,matte,16)
for s in sides:
    line('Bonnet • brace',[(x,s*(x+1.47)*.787,hoodZ(x,(x+1.47)*.787)-.016) for x in track[5:-8]],.011,matte,14)
line('Leading edge',[(x,y,hoodZ(x,y)-.004) for x in [-1.98] for y in ys],.005,white,16)
block('Bonnet latch',(-1.916,0,.747),(.054,.14,.033),steel,.011)
ring('Latch hoop',(-1.919,0,.729),ex,.022,.005,chrome)
group('06   /   Engine bay')
block('Engine cradle',(-1.35,0,.365),(1.144,1.195,.214),trim,.041)
block('Firewall',(-.819,0,.575),(.079,1.409,.55),white,.026)
block('Bulkhead • lining',(-.863,0,.609),(.026,.894,.354),gap,.01)
for s in sides:
    block('Wheelhouse',(-1.38,s*.575,.582),(1.092,.129,.312),matte,.052)
    block('Upper rail',(-1.39,s*.573,.715),(1.05,.046,.069),white,.019)
    c=V((-1.145,.468*s,.472))
    spin('Turret',c,ez,[(.154,0),(.149,.154),(.114,.27),(.101,.291),(.083,.299)],al,64,True,True)
    cyl('Upper spring seat',c+.296*ez,ez,.083,.012,chrome,56,.004)
    cyl('Top bearing',c+.305*ez,ez,.05,.024,steel,48,.006)
    ring('Bearing • ring',c+.319*ez,ez,.034,.004,al)
    cyl('Damper • adjuster',c+.322*ez,ez,.018,.028,gold,6)
    for t in seq(0,2*pi,4)[:-1]:
        cyl('Damper • securing nut',c+V((.067*cos(t),.067*sin(t),.312)),ez,.009,.022,steel,6)
    for x in [-1.832,-1.62,-1.411,-.981]:cyl('Apron bolts',(x,s*.563,.751),ez,.009,.008,steel,6)
    line('Loom',[(x,s*.478,.657+.026*sin(9*x)) for x in seq(-1.83,-.92,36)],.019,blk,16)
    cyl('Fluid reservoir',(-.959,s*.354,.705),ez,.058,.129,al,36,.009)
    cyl('Filler',(-.959,s*.354,.784),ez,.038,.033,blk,32,.008)
    rod('Breather',(-.96,s*.354,.74),(-.934,s*.257,.706),.012,rubber)
# Leave room for the rows of fins under the upper crossmember.
block('Slam panel',(-1.861,0,.706),(.056,1.148,.067),matte,.012)
for y in seq(-.488,.488,10):cyl('Crossmember rivets',(-1.868,y,.741),ez,.007,.008,steel,6)
block('Radiator',(-1.794,0,.572),(.069,.837,.25),steel,.008)
for y in seq(-.394,.394,35):block('Cooling fins',(-1.79,y,.687),(.071,.004,.03),al,.001)
rod('Radiator top tube',(-1.805,-.445,.709),(-1.805,.44,.709),.021,al,24)
cyl('Pressure cap',(-1.805,.242,.73),ez,.024,.022,blk)
block('Latch plate',(-1.875,0,.741),(.066,.121,.015),steel,.006)
block('Latch recess',(-1.875,0,.75),(.039,.081,.009),deep)
# Transverse twin cam with two red cam boxes and a central ignition valley
oxide=material('Cam covers • vermilion','bc1811',.317,.39,coat=.16)
alloy=material('Cast alloy','797b7f',.42,.61)
copper=material('Heat treated steel','8b684f',.36,.63)
hose=material('Silicone • blue','124294',.41,.03)
block('Inline four',(-1.43,.031,.547),(.34,.553,.211),alloy,.029)
block('Head',(-1.436,.032,.666),(.356,.56,.091),steel,.013)
block('Cam cover gasket',(-1.442,.035,.711),(.319,.555,.025),trim,.009)
block('Cam box',(-1.441,.036,.729),(.32,.54,.041),oxide,.012)
for x in [-1.538,-1.346]:
    block('Camshaft cover',(x,.034,.749),(.127,.536,.063),oxide,.022)
    for dx in seq(-.044,.044,6):
        block('Casting rib',(x+dx,.033,.78),(.006,.501,.008),red,.003)
    for y in [-.215,.281]:
        for dx in [-.05,.05]:cyl('Cam carrier screws',(x+dx,y,.774),ez,.009,.013,chrome,6)
block('Timing gear housing',(-1.441,.319,.671),(.335,.053,.205),blk,.024)
for x in [-1.54,-1.346]:
    cyl('Camshaft • housing',(x,.331,.704),ey,.078,.052,blk,56,.007)
    cyl('Dust cap',(x,.357,.704),ey,.047,.006,steel)
cyl('Oil neck',(-1.344,-.166,.789),ez,.039,.037,trim,40,.006)
block('Oil cap grip',(-1.344,-.166,.809),(.021,.065,.016),gap,.006)
block('ID plate',(-1.53,-.147,.788),(.049,.119,.007),al,.002)
for x in [-1.537,-1.523]:block('ID plate • engraving',(x,-.147,.792),(.006,.083,.002),steel,.0006)
rod('Inlet plenum',(-1.09,-.255,.694),(-1.09,.231,.694),.081,alloy,52)
for y in [-.245,.213]:
    ring('Plenum • weld',(-1.09,y,.694),ey,.079,.005,al)
rod('Fuel rail',(-1.196,-.195,.761),(-1.196,.257,.761),.019,oxide,32)
for y in [-.207,.26]:cyl('Rail fitting',(-1.196,y,.761),ey,.024,.03,gold,8)
def pipe(n,coords,r,m):
    points=[V(q) for q in coords]
    curve=[]
    for i in range(len(points)-1):
        a,b,c,d=points[max(i-1,0)],points[i],points[i+1],points[min(len(points)-1,i+2)]
        for t in seq(0,1,7)[:-1]:
            curve.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    line(n,curve+[points[-1]],r,m,20 if r>.015 else 12)
for i in range(4):
    y=-.137+.108*i
    cyl('Plug boot',(-1.443,y,.76),ez,.023,.042,blk,24,.005)
    pipe('Ignition lead',[(-1.443,y,.775),(-1.427,y,.802),(-1.31,y+.011,.806),(-1.254,.115+i*.035,.778),(-1.272,.33,.648)],.0072,trim)
    pipe('Intake runner',[(-1.31,y,.634),(-1.218,y,.689),(-1.182,y,.708),(-1.085,y,.692)],.037,blk)
    cyl('Injector',(-1.196,y,.725),ez,.014,.068,chrome)
    pipe('Primary header',[(-1.574,y,.63),(-1.654,y,.645),(-1.688,.65*y,.562),(-1.671,.22*y,.501)],.028,copper)
    cyl('Runner clamp',(-1.242,y,.68),ex,.04,.019,al)
    ring('Pipe • weld',(-1.63,y,.645),ex,.028,.0025,al,32)
cyl('Turbo • core',(-1.673,-.214,.602),ey,.084,.162,steel,52,.013)
ring('Compressor',(-1.672,-.279,.603),ey,.065,.031,al,64,16)
cyl('Compressor inlet',(-1.675,-.315,.608),ey,.044,.094,alloy,48)
pipe('Charge air duct',[(-1.671,-.317,.607),(-1.666,-.423,.676),(-1.479,-.436,.73),(-1.334,-.398,.718),(-1.133,-.308,.697),(-1.093,-.222,.697)],.046,al)
for y in [-.016,.016]:
    cyl('Silicone coupler',(-1.485+y,-.435,.73),ex,.05,.033,hose)
    ring('Coupler clamp',(-1.485+1.5*y,-.435,.73),ex,.051,.003,chrome,42)
block('Airbox',(-1.596,.422,.601),(.308,.161,.21),blk,.034)
for x in seq(-1.704,-1.487,12):
    block('Airbox • ribs',(x,.422,.703),(.009,.12,.016),gap,.004)
pipe('Intake duct',[(-1.107,.203,.694),(-1.119,.303,.682),(-1.314,.419,.652),(-1.49,.418,.632)],.044,trim)
for k in range(2):
    y=.32+k*.032
    pipe('Oil lines',[(-1.749,y,.601),(-1.668,y,.741),(-1.46,y-.032,.786),(-1.237,y-.043,.779),(-1.203,y,.617)],.009,chrome)
    cyl('AN connector',(-1.666,y,.744),(.7,0,.5),.016,.041,oxide,8)
rod('Oil dipstick',(-1.637,.21,.597),(-1.644,.211,.742),.005,al)
ring('Dipstick ring',(-1.644,.211,.756),ex,.019,.005,red,32)
group('02   /   Glazing and roof')
def front(t):return -.788+.591*t-.012*sin(pi*t)
def back(t):return 1.769-.663*t+.016*sin(pi*t)
def wz(x,t):return mix(shoulder(x),1.312,t)
def wy(x,t):return mix(sy(x,shoulder(x)),.613,t)+.01*sin(t*pi)
def ws(x,t,s,h=0):return (x,s*(wy(x,t)+h),wz(x,t))
def sidePatch(n,s,L,U,a,b,m,o=0,paint=False):
    ts=seq(a,b,20)
    def f(k,t):
        x=mix(L(t),U(t),k)
        return ws(x,t,s,o)
    steps=[(x-L(0))/(U(0)-L(0)) for x in body_stations() if L(0)<x<U(0)] if paint else seq(0,1,24)[1:-1]
    grid(n,[0]+steps+[1],ts,f,m,ey*s,(lambda k,t:suv(f(k,t)[0],f(k,t)[2],s)) if paint else None)
def winEdge(s,L,U,a,b,r,m,offset):
    path=[ws(L(t),t,s,offset) for t in seq(a,b,22)]+[ws(x,b,s,offset) for x in seq(L(b),U(b),22)[1:]]+[ws(U(t),t,s,offset) for t in seq(b,a,22)[1:]]+[ws(x,a,s,offset) for x in seq(U(a),L(a),22)[1:-1]]
    line('Window seal',path,r,m,10,True)
for s in sides:
    F=lambda t:front(t)+.078
    A=lambda t:.067+.088*t
    B=lambda t:A(t)+.083
    C=lambda t:1.034-.241*t
    D=lambda t:1.286-.302*t
    sidePatch('A-post',s,front,F,0,1,white)
    sidePatch('B-post',s,A,B,0,1,blk)
    sidePatch('C-post • Martini',s,D,back,0,1,sideDecal(s),paint=True)
    for L,U in [(F,A),(B,D)]:
        use(doors[s] if L is F else glazing)
        sidePatch('Door • glass',s,L,U,.049,.935,glass,-.003)
        sidePatch('Waist moulding',s,L,U,0,.049,blk)
        sidePatch('Drip moulding',s,L,U,.935,1,blk)
        winEdge(s,L,U,.049,.935,.011,trim,.001)
        winEdge(s,L,U,.061,.922,.003,steel,.003)
    line('Quarter light • divider',[ws(C(t),t,s,.002) for t in seq(.049,.935,12)],.013,blk)
    line('B-post joint',[ws(A(t)+.031,t,s,.004) for t in seq(0,1,14)],.0035,gap)
    use(doors[s])
    sidePatch('Front frame',s,lambda t:F(t)-.012,F,0,.953,blk,.004)
    sidePatch('Rear frame',s,A,lambda t:A(t)+.038,0,.964,blk,.004)
    line('Door • front post',[ws(F(t),t,s,-.005) for t in seq(.013,.95,36)],.015,blk,14)
    line('Door • rear post',[ws(A(t)+.02,t,s,-.007) for t in seq(.003,.945,32)],.018,blk,14)
    line('Door • roof edge',[ws(x,.947,s,-.006) for x in seq(F(.947),A(.947)+.018,29)],.014,blk,14)
    sidePatch('Mirror mount',s,F,lambda t:mix(-.505,F(.286),t/.286),.027,.286,blk,.009)
    p=ws(-.569,.135,s,.006)
    rod('Mirror • arm',p,(-.603,s*.865,.927),.018,blk)
    block('Vitaloni • shell',(-.613,s*.908,.949),(.106,.151,.093),blk,.038,(0,-.08,.22*s))
    block('Mirror • glass',(-.561,s*.896,.95),(.009,.122,.066),chrome,.004,(0,-.08,.22*s))
    use(glazing)
    line('A-post • seal',[ws(F(t)-.019,t,s,-.019) for t in seq(0,1,29)],.018,trim,16)
    line('B-post • trim',[ws(A(t)+.067,t,s,-.022) for t in seq(0,1,25)],.025,blk,14)
    line('Roof • inside seal',[ws(x,.981,s,-.017) for x in seq(F(1)-.027,B(1),23)],.014,trim,14)
    line('Rain rail',[(x,s*.619,1.316) for x in seq(-.199,1.108,22)],.009,blk)
    line('Hatch seam',[ws(back(t)-.049,t,s,.001) for t in seq(0,1,26)],.003,gap)
def screen(f,t,u,h=0):
    x=front(t) if f<0 else back(t)
    z=wz(x,t)
    w=wy(x,t)
    return V((x+f*(.032*sin(t*pi)*(1-u*u)+h),u*w,z+(.032+.005*t)*(1-u*u)+h))
for f in sides:
    def strip(t,T,u,U,m,o=0,graphic=False):
        grid('Windshield' if f==-1 else 'Hatch glass',seq(u,U,36),seq(t,T,12),lambda a,b:screen(f,b,a,o),m,V((f,0,1)),(lambda a,b:(.5+f*.5*a/U,(b-t)/(T-t))) if graphic else None)
    a=.082 if f==-1 else .131
    b=.798 if f==-1 else .926
    w=.929 if f==-1 else .87
    strip(0,a,-1,1,white)
    strip(a,b,-w,w,glass)
    strip(.926,1,-1,1,white)
    if f<0:strip(b,.926,-w,w,tex['visor'],.0003,True)
    for s in sides:
        strip(a,.926,s*w,s,white)
        line('Glass seal',[screen(f,t,s*w,.002) for t in seq(a,.926,26)],.013,blk)
    for t in [a,.926]:
        line('Glass seal',[screen(f,t,u,.002) for u in seq(-w,w,38)],.012,blk)
    if f==1:
        for t in seq(.235,.834,9):line('Heated screen',[screen(1,t,u,.001) for u in seq(-.831,.831,30)],.00075,steel,4)
        line('Tailgate • wiper',[screen(1,t,u,.013) for t,u in [(.092,-.44),(.19,-.29),(.233,.04)]],.009,blk)
        line('Tailgate • blade',[screen(1,.234,u,.011) for u in seq(-.296,.483,24)],.008,trim)
    else:
        for j in [-.14,.687]:
            cyl('Wiper pivot',screen(-1,.061,j,.012),ez,.021,.022,blk)
            line('Wiper arm',[screen(-1,t,u,.022) for t,u in [(.06,j),(.132,j-.084),(.174,j-.335)]],.008,blk)
            line('Wiper blade',[screen(-1,.155+.035*t,j-.348+t*.344,.011) for t in seq(-1,1,21)],.009,trim)
def roofPt(x,u):
    t=(x-front(1))/(back(1)-front(1))
    return (x,u*.613,1.312+.037*(1-u*u)+.014*(sin(pi*t)**.62 if 0<t<1 else 0)+.009*(1-abs(u)**10)*sin(pi*t))
grid('Roof • competition',seq(front(1),back(1),45),seq(-1,1,40),roofPt,tex['roof'],ez,lambda x,u:((.75-u*.613)/1.5,(x+.33)/1.52))
block('Roof • ventilation intake',(-.089,0,1.381),(.285,.396,.061),white,.026,(0,.091,0))
block('Roof • air duct',(-.228,0,1.385),(.011,.331,.029),deep,.005)
for i,m in enumerate([blue,white,red]):block('Tricolore',(-.19,(i-1)*.025,1.422),(.061,.025,.002),m,.0005,(0,.091,0))
cyl('Whip mount',(.528,0,1.387),ez,.029,.03,blk,32,.005)
rod('Aerial',(.528,0,1.395),(.633,0,1.789),.0032,steel)
for s in sides:
    block('Rear wing • riser',(1.202,s*.553,1.348),(.185,.049,.136),white,.018,(0,-.304,0))
    block('Rear wing • end plate',(1.255,s*.593,1.395),(.236,.027,.077),white,.012,(0,-.39,0))
block('Rear wing • aerofoil',(1.252,0,1.399),(.217,1.188,.045),white,.02,(0,-.39,0))
panel('Rear wing • lettering',(1.243,0,1.422),(0,1.11,0),(-.137,0,-.0564),tex['wing'])
group('03   /   Cockpit and cage')
exec((P/'cage.inc').read_text(encoding='utf-8-sig'))
build_cage()
for s in sides:
    block('Interior • door card',(.566,.741*s,.554),(.889,.064,.583),seat,.021)
    y=.344*s
    block('Bucket • base',(-.097,y,.404),(.484,.435,.144),seat,.058)
    block('Bucket • shell',(.109,y,.748),(.134,.433,.741),seat,.062,(0,.151,0))
    block('Bucket • headrest',(.146,y,1.058),(.167,.319,.224),seat,.065,(0,.151,0))
    panel('Bucket • embroidery',(.061,y,1.068),(0,-.179,0),(.006,0,.039),tex['seat'])
    for k in sides:
        block('Bucket • bolster',(-.068,y+.192*k,.549),(.451,.091,.22),seat,.042,(0,-.29,0))
        block('Bucket • lateral support',(.009,y+.19*k,.753),(.234,.102,.382),seat,.046,(0,.29,0))
        block('Belt • pass-through',(.028,y+.094*k,.934),(.052,.109,.064),blk,.023)
        block('Harness • shoulder',(-.029,y+.088*k,.736),(.026,.06,.414),belt,.011,(0,.294,.04))
        block('Harness • buckle',(-.041,y+.088*k,.708),(.032,.068,.052),al,.007,(0,.294,.04))
        harness_return(0,y+.087*k)
    cyl('Harness lock',(-.142,y,.522),ex,.044,.027,gold)
block('Dashboard',(-.616,0,.752),(.316,1.399,.253),seat,.046)
block('Binnacle',(-.5,-.35,.86),(.169,.429,.113),blk,.029)
for j in range(5):
    y=-.35+(j-2)*.077
    cyl('Gauge rim',(-.413,y,.863),ex,.036,.014,al)
    cyl('Gauge',(-.402,y,.863),ex,.032,.011,deep)
    rod('Needle',(-.395,y,.863),(-.395,y-.012,.882),.0025,red)
rod('Steering column',(-.499,-.35,.723),(-.315,-.35,.823),.032,blk)
axis=V((1,0,.458)).normalized()
ctr=V((-.319,-.35,.823))
ring('Momo steering wheel',ctr,axis,.161,.017,trim,56,12)
for v in [ey,-ey,ey.cross(axis)]:rod('Wheel spoke',ctr,ctr+v*.154,.016,steel)
cyl('Steering boss',ctr,axis,.042,.054,blk)
cyl('Horn',ctr+axis*.031,axis,.022,.011,gold)
block('Transmission tunnel',(-.071,0,.335),(.965,.173,.155),blk,.04)
exec((P/'tunnel.inc').read_text(encoding='utf-8-sig'))
tunnel_controls(al,rubber,blk)
block('Mirror • interior',(-.226,0,1.179),(.044,.222,.069),blk,.02)
rod('Mirror • stem',(-.236,0,1.183),(-.181,0,1.296),.009,blk)
cyl('Spare • rubber',(1.008,0,.718),ez,.295,.168,rubber,56,.031)
cyl('Spare • rim',(1.008,0,.804),ez,.211,.024,matte,56)
for a in seq(0,2*pi,18)[:-1]:cyl('Spare • slots',(1.008+.155*cos(a),.155*sin(a),.819),ez,.021,.008,deep,14)
def spare_strap(side):
    # Lay the webbing over the raised rim details, down both shoulders and
    # under the spare. The upper strap steps up by one layer at the crossing.
    along=V((.3035,side*.274,0)).normalized()
    across=ez.cross(along)
    rise=.0024 if side>0 else 0
    half=[(0,.82304+rise),(.026,.82304+rise),(.034,.82304+.97*rise),
          (.123,.82304+.03*rise),(.132,.82304),(.175,.82304),
          (.177,.82294),(.209,.81672),(.211,.81626),(.213,.81575),
          (.262,.80269),(.264,.80208),(.2655,.80074),
          (.294,.7722),(.29504,.7709),(.29508,.769),
          (.29508,.667),(.29504,.665),(.294,.66383),
          (.2655,.63527),(.2638,.6339),(.215,.6339)]
    path=[V((1.008,0,z))+along*r for r,z in [(-r,z) for r,z in half[:0:-1]]+half]
    # A thin rectangular section with soft edges and a narrow woven selvage.
    edge=[(.0204,0),(.02082,.00018),(.021,.0006),(.021,.0016),
          (.02082,.00202),(.0204,.0022),(.0191,.0022),(.0185,.00235),
          (.0178,.00235),(.0172,.0022)]
    section=edge+[(-w,h) for w,h in reversed(edge)]
    n=len(section)
    verts=[]
    for i,p in enumerate(path):
        before=(p-path[max(0,i-1)]).normalized()
        after=(path[min(i+1,len(path)-1)]-p).normalized()
        normal=(before+after).cross(across).normalized()
        verts.extend(p+w*across+h*normal for w,h in section)
    faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)
           for i in range(len(path)-1) for j in range(n)]
    faces.extend([tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))])
    ob=mesh('Spare • webbing',verts,faces,belt,smooth=True)
    for i in (-2,-1):ob.data.polygons[i].use_smooth=False
for s in sides:spare_strap(s)
group('04   /   Nose and grille')
block('Front • bumper',(-1.884,0,.353),(.32,1.663,.318),white,.075)
block('Front • valance',(-1.908,0,.248),(.227,1.615,.152),white,.032)
block('Front • chin',(-1.954,0,.175),(.199,1.572,.052),blk,.022)
block('Front • rub strip',(-1.933,0,.502),(.164,1.604,.012),gap,.005)
block('Headlight backplate',(-1.946,0,.632),(.136,1.612,.235),white,.048)
block('Top rail',(-1.944,0,.735),(.104,1.529,.045),white,.018)
# Cap the small crown under the bonnet.
grid('Bonnet • return',seq(-1,1,80),[0,1],lambda v,t:(-1.981,hoodP(-1.98,v)[1],mix(.7,hoodP(-1.98,v)[2],t)),white,-ex)
block('Grille • foundation',(-2.01,0,.63),(.039,.803,.226),blk,.016)
for s in sides:
    def gpoint(t,u,x):
        z=.523+t*.215
        y=.008+u*(.352+t*.043)
        return (x,y*s,z)
    grid('Grille • black honeycomb',[0,1],[0,1],lambda t,u:gpoint(t,u,-2.035),deep,-ex)
    for t in seq(.061,.94,10):
        rod('Grille mesh',gpoint(t,.01,-2.037),gpoint(t,.99,-2.037),.0014,steel,6)
    for j in seq(.04,.96,20):
        rod('Grille • black bars',gpoint(.034,j,-2.046),gpoint(.966,j,-2.046),.004,blk,12)
        rod('Grille • rib face',gpoint(.034,j,-2.049),gpoint(.966,j,-2.049),.0015,steel,6)
    for inset,r,m,x in [(0,.012,chrome,-2.052),(.012,.0045,red,-2.059)]:
        pts=[]
        for a,b,start in [(1,1,0),(1,0,90),(0,0,180),(0,1,270)]:
            for angle in seq(start,start+90,12):
                t=a+(1-2*a)*(.027+inset)/.215+.027/.215*sin(math.radians(angle))
                u=b+(1-2*b)*(.027+inset)/.378+.027/.378*cos(math.radians(angle))
                pts.append(gpoint(t,u,x))
        line('Grille • radiused surround',pts,r,m,14,True)
    for y in [.42,.767]:
        for z in [.538,.715]:cyl('Trim screw',(-2.038,s*y,z),ex,.006,.008,steel,8)
block('Centre spar',(-2.057,0,.627),(.022,.019,.214),chrome,.009)
cyl('Badge • housing',(-2.067,0,.698),ex,.05,.024,chrome,64,.006)
cyl('Badge • enamel',(-2.081,0,.698),ex,.045,.009,blue,64)
panel('Lancia crest',(-2.087,0,.698),(0,-.074,0),(0,0,.074),tex['emblem'])
panel('HF emblem',(-2.061,-.285,.59),(0,-.08,0),(0,0,.044),tex['badge'])
block('Bumper • centre vent',(-2.048,0,.42),(.015,.758,.119),deep,.007)
for j in range(-22,23):block('Bumper • screen',(-2.057,j*.0166,.42),(.004,.002,.107),steel,.0006)
for i in [-2,-1,0,1,2]:block('Bumper • bridges',(-2.059,.19*i,.421),(.041,.027,.154),white,.008,(.08*i,0,0))
for z in [.488,.352]:block('Bumper • lip',(-2.057,0,z),(.042,.804,.024),white,.007)
block('Intercooler • intake',(-2.046,0,.277),(.019,1.05,.122),deep,.009)
for i in range(25):block('Intercooler fins',(-2.055,(i-12)*.04,.278),(.005,.007,.108),steel,.001)
for i in range(3):block('Intercooler louvre',(-2.064,0,.236+i*.04),(.028,1.049,.009),matte,.003)
for y in [-.349,-.172,0,.172,.349]:block('Intercooler separators',(-2.068,y,.274),(.018,.009,.125),matte)
block('Lower air dam',(-2.048,0,.186),(.131,1.069,.071),white,.016,(0,.218,0))
panel('Air dam • Fiat',(-2.116,0,.199),(0,-.73,0),(.013,0,.057),tex['lip'])
def lamp(n,x,y,z,r,aux=False):
    p=V((x,y,z))
    def C(k):return p-k*r*ex
    cyl(n+' • bucket',C(-.35),-ex,1.1*r,.73*r,blk,56,.011)
    ring(n+' • outer lip',C(-.038),-ex,1.047*r,.057*r,steel if aux else trim,64)
    ring(n+' • glass seal',C(.023),-ex,.914*r,.018*r,trim,64)
    ring(n+' • bezel',C(.003),-ex,.973*r,.038*r,chrome,64)
    spin(n+' • reflector',p,-ex,[(.003*r,-.33*r),(.26*r,-.319*r),(.54*r,-.253*r),(.779*r,-.149*r),(.96*r,-.024*r)],light,48,False)
    cyl(n+' • bulb',C(-.102),ex,.217*r,.186*r,chrome,28,.006)
    for k in range(32):
        a=k*pi/16
        v=ey*cos(a)+ez*sin(a)
        rod(n+' • facets',C(-.238)+v*r*.552,C(-.015)+v*r*.928,.0013,rib,5)
    for i in range(-9,10):
        t=i*.085
        h=sqrt(.88-t*t)
        if abs(y)<.6 and i%3:continue
        a=V((0,y+t*r,z))
        rod(n+' • optics',a+ex*(x-.002)-ez*h*r,a+ex*(x-.002)+ez*h*r*(.98 if abs(y)<.6 else -.12),.00082,rib if i%3 else steel,5)
    if abs(y)>.6:
        cyl('Projector • pupil',C(.04),ex,r*.51,.005,steel,48)
        ring('Projector • rim',C(.058),ex,.5*r,.031*r,chrome,64)
        spin('Projector • lens',p,-ex,[(u*r,(.148-.41*u*u)*r) for u in seq(.47,.001,14)],blk,48)
    for k in [-.44,.44]:
        rod(n+' • fresnel',C(.032)+ez*r*k-ey*r*.79,C(.032)+ez*r*k+ey*r*.79,.0011,chrome)
    spin(n+' • cover',p,-ex,[(r*u,r*(.167-.157*u*u)) for u in seq(.955,.001,14)],lens,48)
    if aux:panel(n+' • Carello',C(.172)+ez*.004,(0,-.97*r,0),(0,0,.169*r),tex['lens'])
for s in sides:
    block('Headlight trim',(-2.003,s*.596,.624),(.063,.391,.215),blk,.024)
    for y,r in [(.497,.076),(.674,.083)]:lamp('Main',-2.041,s*y,.629,r)
    block('Bumper • brake duct',(-2.046,s*.541,.423),(.019,.25,.095),blk,.008)
    # Recessed wraparound indicators with a continuous rounded lens
    def indicator(u,z,d):
        if u<.35:return (-2.052-d,s*mix(.665,.748,u/.35),z)
        a=(u-.35)/.65*pi/2
        return (-1.967-(.085+d)*cos(a),s*(.748+(.088+d)*sin(a)),z)
    grid('Signal surround',seq(0,1,41),[.371,.475],lambda t,z:indicator(t,z,.004),blk)
    grid('Signal • amber lens',seq(0,1,41),[.377,.399,.455,.469],lambda t,z:indicator(t,z,.008),amber)
    for t in seq(.018,.988,25):
        rod('Signal • flutes',indicator(t,.381,.008),indicator(t,.466,.008),.0011,gold,6)
    for z in [.376,.472]:
        line('Signal • rubber bead',[indicator(t,z,.009) for t in seq(0,1,32)],.004,trim)
    for t in [0,1]:
        rod('Signal • side seal',indicator(t,.372,.009),indicator(t,.476,.009),.004,blk)
    block('Bumper • corner vent',(-2.046,s*.635,.276),(.023,.132,.11),al,.011)

rod('Towing hook • base',(-2.01,.473,.187),(-2.151,.473,.187),.013,red)
ring('Towing hook',(-2.172,.473,.186),ey,.034,.01,red)

group('05   /   Tailgate and rear bumper')
block('Tailgate', (1.711,0,.583),(.145,1.495,.489),white,.026)
grid('Hatch • lower edge',seq(-1,1,55),[0,1],lambda u,t:(1.769+.015*(1-t),u*wy(back(0),0),mix(.753,screen(1,0,u)[2],t)),white,ex)
exec((P/'rear_bumper.inc').read_text(encoding='utf-8-sig'))
block('Rear • black trim',(1.751,0,.473),(.175,1.575,.019),blk)
block('Tail panel',(1.791,0,.642),(.032,1.512,.259),blk,.011)
block('Registration recess',(1.81,0,.621),(.021,.634,.19),deep)
block('Licence • trim',(1.828,0,.613),(.017,.47,.121),al,.007)
panel('Registration',(1.838,0,.613),(0,.456,0),(0,0,.109),tex['reg'])
panel('HF integrale',(1.814,0,.741),(0,.626,0),(0,0,.045),tex['hatch'])
for s in sides:
    y=.564*s
    block('Tail lights • surround',(1.812,y,.643),(.054,.39,.238),gap,.019)
    for j in range(3):
        for k in range(2):
            c=[(ruby,amber),(ruby,ruby),(light,ruby)][j][k]
            Y=y+s*(1-j)*.12
            Z=.591+.104*k
            block('Tail light • segment',(1.84,Y,Z),(.042,.116,.099),c,.008)
            for z in seq(Z-.039,Z+.039,6):
                block('Lens • flutes',(1.862,Y,z),(.005,.109,.003),scarlet if c==ruby else c,.001)
    block('Reflector • inset',(1.86,s*.593,.334),(.017,.198,.049),blk,.006)
    block('Reflector',(1.87,s*.593,.334),(.011,.184,.037),ruby,.005)
    for k in [-1,1]:cyl('Plate fixing',(1.84,s*.207,.613+.036*k),ex,.005,.007,chrome,12)
panel('Bumper • rear logo',(1.865,0,.342),(0,.563,0),(0,0,.064),tex['sponsor'])
cyl('Exhaust • can',(1.565,-.493,.158),ex,.075,.394,steel,36,.009)
cyl('Exhaust • tip',(1.795,-.493,.159),ex,.053,.273,al,48,.003)
cyl('Exhaust • bore',(1.933,-.493,.159),ex,.046,.006,deep,48)
ring('Exhaust • rolled edge',(1.936,-.493,.159),ex,.05,.004,chrome)
rod('Rear tow',(1.77,.429,.186),(1.932,.429,.186),.019,red)
ring('Rear tow loop',(1.94,.429,.185),ey,.049,.012,red)
for j,x in enumerate(axles):
    for s in sides:
        w=.779-.005*j
        center=V((x,w*s,zc))
        group('Wheel   /   '+('Rear' if j else 'Front')+(' L' if s<0 else ' R'),center)
        axis=ey*s
        def C(u):return center+u*axis
        def radial(a):return (-s*cos(a))*ex+sin(a)*ez
        def polar(a,r,t):return C(t)+radial(a)*r
        profile=[(.207,-.093),(.221,-.101),(.232,-.106),(.267,-.108),(.283,-.105),(.293,-.098),(.301,-.083),(.304,-.067)]
        for t in [-.054,-.02,.02,.054]:profile.extend([(.304,t-.0025),(.299,t-.0014),(.299,t+.0014),(.304,t+.0025)])
        profile.extend([(r,-t) for r,t in profile[7::-1]])
        profile.append(profile[0])
        spin('Michelin • asphalt tyre',center,axis,profile,tread,96)
        for r in [.227,.234,.281,.286]:
            ring('Sidewall rib',C(.105),axis,r,.0018,rubber,80,6)
        for a in seq(0,2*pi,68)[:-1]:
            for k in sides:
                line('Tread • lateral groove',[polar(a,.292,k*.097),polar(a+.012,.3014,k*.081),polar(a+.023,.3039,k*.063),polar(a+.038,.304,k*.045)],.00155,deep,5)
        for a in [pi/2,1.5*pi]:
            grid('Michelin • sidewall graphics',seq(-.51,.51,40),[.241,.276],lambda u,r:polar(a-u,r,.1087),tex['tyre'],axis,lambda u,r:(u/1.02+.5,(r-.241)/.035))
        spin('OZ • rim well',center,axis,[(.213,-.087),(.216,.094),(.222,.098),(.224,.105),(.22,.112),(.207,.112),(.198,.1),(.191,.042),(.195,-.074)],matte,80)
        ring('OZ • lip',C(.109),axis,.215,.005,white,80)
        cyl('Brake rotor',C(.031),axis,.175,.023,steel,64,.003)
        for r in [.113,.149,.169]:ring('Brake rotor • machined',C(.044),axis,r,.001,al,64)
        block('Brake caliper',C(.049)+.131*ex,(.062,.043,.151),brake,.021)
        cyl('OZ • hub',C(.078),axis,.094,.069,matte,64,.008)
        for i in range(18):
            a=2*pi*i/18
            for k in sides:
                v=[]
                for radius,aa,half,t in [(.073,.002,.087,.104),(.11,.013,.064,.106),(.173,.063,.043,.095),(.203,.09,.056,.104)]:
                    v.extend(polar(a+k*aa+b*half,radius,t+h) for b,h in [(-1,-.027),(1,-.027),(1,-.003),(.7,0),(-.7,0),(-1,-.003)])
                faces=[(q*6+i,q*6+(i+1)%6,(q+1)*6+(i+1)%6,(q+1)*6+i) for q in range(3) for i in range(6)]
                mesh('OZ • split spoke',v,faces,matte,closed=True)
        for i in range(5):
            a=2*pi*i/5
            cyl('Lug • socket',polar(a,.049,.112),axis,.013,.006,steel,18)
            cyl('Lug • nut',polar(a,.049,.12),axis,.009,.014,gold,6)
            cyl('Lug • recess',polar(a+pi/5,.068,.112),axis,.009,.004,blk,20)
        ring('Hub • lip',C(.114),axis,.029,.003,chrome,36)
        cyl('Centre • cap',C(.114),axis,.027,.014,blk)
        cyl('Centre • insert',C(.123),axis,.014,.006,al,8)
        cyl('Valve stem',polar(.84,.192,.117),axis,.005,.023,blk,12)
        for a in [0,pi]:
            for k in range(3):
                grid('OZ • stripes',seq(a-.116+k*.065,a-.062+k*.065,4),[.204,.215],lambda u,r:polar(u,r,.1146),[red,blue,cyan][k],axis)
print('Built',len(bpy.data.objects),'parts')
# Consolidate repeated hardware into one editable mesh per material within its assembly.
for collection in list(sc.collection.children):
    groups={}
    for o in collection.objects:
        if o.type=='MESH':groups.setdefault(o.data.materials[0],[]).append(o)
    for m,parts in groups.items():
        if len(parts)<2:continue
        master=parts[0]
        with bpy.context.temp_override(active_object=master,object=master,selected_editable_objects=parts,selected_objects=parts):
            bpy.ops.object.join()
        master.name=collection.name.split('/')[-1].strip()+' • '+m.name
sc.frame_start=1
sc.frame_end=78
sc.render.fps=24
for name,axis,angle in [('Door_L',2,-63),('Door_R',2,63),('Bonnet',1,64)]:
    o=bpy.data.objects[name]
    o['travelDegrees']=angle
    o['handle']=name
    for fr,travel in [(1,0),(19,1),(60,1),(78,0)]:
        o.rotation_euler[axis]=math.radians(angle*travel)
        o.keyframe_insert(data_path='rotation_euler',frame=fr)
    o.animation_data.action.name=name+' • open and close'
sc.frame_set(1)
print('Consolidated',len(bpy.data.objects),'objects')
if 'release' in sys.argv:
    bpy.ops.export_scene.gltf(filepath=str(OUT/'Delta-Integrale-Martini.glb'),export_format='GLB',export_apply=True,export_yup=True,export_cameras=False,export_lights=False,export_extras=True,export_animations=True,export_animation_mode='ACTIONS',export_texcoords=True,export_normals=True,export_materials='EXPORT',export_image_format='AUTO')
group('Studio   /   Preview')
floor=material('Stage • graphite','393d45',.49,.12)
block('Stage',(0,0,-.055),(1200,1200,.102),floor,.001)
world=bpy.data.worlds.new('Studio • ambient')
world.use_nodes=True
world.node_tree.nodes.get('Background').inputs[0].default_value=(.37,.455,.61,1)
world.node_tree.nodes.get('Background').inputs[1].default_value=.36
sc.world=world
def aim(o,p):
    o.rotation_euler=(V(p)-o.location).to_track_quat('-Z','Y').to_euler()
def soft(n,c,p,w,h,e,color):
    d=bpy.data.lights.new(n,'AREA')
    d.shape='RECTANGLE';d.size=w;d.size_y=h
    d.energy=e;d.color=color
    o=bpy.data.objects.new(n,d);collection.objects.link(o)
    if n=='Strip':o.visible_glossy=False
    o.location=c;aim(o,p)
soft('Key',(-2.1,-4.5,5.6),(0,0,.7),4.4,2.4,438,(1,.957,.919))
soft('Strip',(1.81,2.98,3.25),(.1,0,.81),4.2,1.15,505,(.812,.914,1))
soft('Rear',(4,-1.34,2.79),(0,0,.69),2.61,1.9,283,(1,.955,.878))
soft('Front',(-4.4,1.01,1.55),(-1,0,.48),1.25,2.56,158,(.92,.963,1))
soft('Overhead',(.3,-1.7,6.6),(0,0,.4),4.6,2.4,156,(1,1,1))
def camera(name,c,target,lens):
    data=bpy.data.cameras.new(name)
    cam=bpy.data.objects.new(name,data)
    collection.objects.link(cam);cam.location=c;aim(cam,target);data.lens=lens
    data.clip_start=.025
    return cam
cameras={
'opened':camera('05 • Service',(-5.344,-5.618,4.157),(-.132,0,.78),56),
'front':camera('01  •  Monte Carlo',(-6.71,-6.344,2.964),(-.191,0,.674),71),
'back':camera('02  •  Rear',(5.198,6.774,2.8),(-.08,0,.68),70),
'side':camera('03  •  Profile',(-.21,-10.4,1.58),(-.15,0,.75),77),
'top':camera('04  •  Livery',(-3.721,-4.92,6.582),(-.189,0,.713),57)}
sc.camera=cameras['front']
sc.render.engine='CYCLES'
sc.cycles.samples=6
sc.cycles.max_bounces=5
sc.cycles.transparent_max_bounces=8
sc.cycles.use_denoising=True
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.view_settings.view_transform='AgX'
sc.view_settings.exposure=-.08
sc.view_settings.look='AgX - Medium High Contrast'
sc.render.resolution_x=1800;sc.render.resolution_y=1125
sc.render.threads_mode='FIXED'
sc.render.threads=6
if 'release' in sys.argv:
    sc.cycles.samples=44
    sc.render.filepath='//Delta-hero.png'
    for ob in bpy.context.selected_objects:ob.select_set(False)
    for screen_area in bpy.context.screen.areas:
        if screen_area.type=='VIEW_3D':
            space=screen_area.spaces.active
            space.region_3d.view_perspective='CAMERA'
            space.overlay.show_overlays=False
            space.shading.color_type='TEXTURE'
            space.shading.light='STUDIO'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Delta-Integrale-Martini.blend'),compress=True)
for nm in cameras:
    if nm not in sys.argv:continue
    sc.frame_set(33 if nm=='opened' else 1)
    sc.camera=cameras[nm]
    if 'release' in sys.argv:
        sc.cycles.samples=12 if nm=='front' else 9
        sc.render.resolution_x=1920 if nm=='front' else 1536
        sc.render.resolution_y=1200 if nm=='front' else 960
        sc.render.filepath=str(OUT/(nm+'.png'))
    else:
        sc.cycles.samples=4
        sc.render.resolution_x=1040
        sc.render.resolution_y=650
        sc.render.filepath=str(P/(nm+'.png'))
    bpy.ops.render.render(write_still=True)
print('Ready')
