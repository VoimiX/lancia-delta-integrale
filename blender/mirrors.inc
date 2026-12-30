def casting(n,verts,faces,mat,r):
    bm=bmesh.new()
    vs=[bm.verts.new(v) for v in verts]
    for f in faces:bm.faces.new([vs[j] for j in f])
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bmesh.ops.bevel(bm,geom=list(bm.edges),offset=r,segments=5,profile=.5,affect='EDGES',clamp_overlap=True)
    for f in bm.faces:f.smooth=True
    bm.normal_update()
    me=bpy.data.meshes.new(n);bm.to_mesh(me);bm.free()
    ob=obj(n,me,mat)
    mod=ob.modifiers.new(name='Preserve flat panels',type='WEIGHTED_NORMAL')
    mod.keep_sharp=True
    return ob
def edge_round(poly,r):
    pts=[]
    for i,c in enumerate(poly):
        p,q=poly[i-1],poly[(i+1)%len(poly)]
        a=c+(p-c).normalized()*r
        b=c+(q-c).normalized()*r
        for t in seq(0,1,9):
            pts.append(a*(1-t)**2+c*(2*t*(1-t))+b*t*t)
    return pts
mirrorSilver=material('Mirror • coated silver','c7d2d7',.035,.997,coat=.16)
edgeSilver=material('Mirror • glass bevel','818f91',.17,.77,coat=.27)
mirrorRubber=material('Mirror • glass channel','16181a',.51,.03)
def silverface(label,center,N,U,W,quad,curve):
    # U points towards the outside of each door. Camera basis H always
    # follows the reflected view, for both left- and right-hand faces.
    H=N.cross(W).normalized()
    def point(p):return center+p.x*U+p.y*W
    def border(factor,depth):
        return [point(p*factor)+N*depth for p in edge_round(quad,.0135 if curve else .017)]
    if label!='cabin':
        # Flush glass, its polished edge and a continuous shallow rubber surround.
        def channel(name,sections,mat):
            rings=[border(f,d) for f,d in sections]
            grid('Mirror • '+name+' '+label,range(len(rings[0])),range(len(rings)),
                 lambda i,j:rings[j][i],mat,N,cycle=True)
        channel('glass bevel',[(1,0),(1.003,-.00008),(1.007,-.00032),
                               (1.009,-.00074),(1.009,-.00160)],edgeSilver)
        channel('perimeter',[(1.008,-.0011),(1.008,.0003),(1.012,.0009),
                             (1.020,.00126),(1.033,.00136),(1.046,.00118),
                             (1.059,.00065),(1.067,-.00032),(1.073,-.0029)],mirrorRubber)
    ring0=[point(p) for p in cabin_outline(.114,.026,.010)] if label=='cabin' else border(1,0)
    width=2*max(abs(p.x) for p in quad)
    height=2*max(abs(p.y) for p in quad)
    uv=[(.5,.5)]
    vs=[center+curve*N];fs=[]
    count=len(ring0)
    for k in range(1,14):
        t=k/13
        for j,q in enumerate(ring0):
            p=(q-center)*t
            vs.append(center+p+curve*(1-t*t)*N)
            uv.append((.5+p.dot(H)/width,.5+p.dot(W)/height))
            a=1+(k-1)*count+j;b=1+(k-1)*count+(j+1)%count
            fs.append((0,a,b) if k==1 else (a-count,a,b,b-count))
    ob=mesh('Rear view • '+label,vs,fs,mirrorSilver,uv,True,N)
    ob['mirrorId']=label
    def toY(v):return [float(v[0]),float(v[2]),-float(v[1])]
    ob['mirrorN']=toY(N);ob['mirrorUp']=toY(W)
    ob['mirrorCenter']=toY(center);ob['mirrorWidth']=width;ob['mirrorHeight']=height
    ob['mirrorBulge']=curve
for s in sides:
    use(doors[s])
    # Quarter-window base meets the leading post and follows its inward rake.
    def mount(x,t,d):return V(ws(x,t,s,d))
    A=mount(F(.043)+.010,.043,.004)
    B=mount(F(.332)+.003,.332,.007)
    C=mount(-.493,.325,.004)
    D=mount(-.484,.042,.004)
    def wedge(n,p,q,mat,rad):
        return casting(n,p+q,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],mat,rad)
    # The backing plate spans the gap to the inner sash. Its two fasteners
    # are seated against the actual inclined surface, including when opened.
    # Locations are estimates based on a reproduction of the Group A part.
    corners=[A,B,C,D]
    plate=wedge('Mirror • mounting pad',[p-s*ey*.017 for p in corners],
                [p+s*ey*.011 for p in corners],mirrorRubber,.003)
    for x,t in [(-.588,.111),(-.530,.244)]:
        hit,centre,axis,index=plate.ray_cast(mount(x,t,-.045),ey*s)
        assert hit and axis.dot(ey*s)<-.5
        cyl('Mirror • recessed washer',centre+axis*.0003,axis,.0067,.0010,trim,32,.00025)
        cap(centre+axis*.00196,axis,.00395,steel)
    k=.312 if s<0 else .486
    N=V((1,-k*s,.078)).normalized()
    U=V((k,s,0)).normalized()
    W=N.cross(U).normalized()*s
    center=V((-.478,s*.816,.945))
    Q=[V((-.044,-.064)),V((.047,-.050)),V((.025,.046)),V((-.069,.059))]
    def mouth(scale,recess=0):return [center+q.x*U*scale+q.y*W*scale+N*recess for q in Q]
    # The outer moulding rises from a narrow leading edge. The trailing
    # surround leaves a recessed opening for the seal and the mirror glass.
    rim=mouth(1.127,-.00235)
    a=A+.008*s*ey
    b=B+.008*s*ey
    r0,r1,r2,r3=rim
    # Fold the lower edge back to the glass surround. The upper and
    # lower planes meet the broad central face along two distinct creases.
    fold=r1+V((-.010,.008*s,.024))
    verts=[a,b,r0,r1,r2,r3,fold]
    faces=[(0,1,5,2),(0,6,4),(0,4,1),(1,4,5),(0,2,3),(2,5,4,3),(0,3,6),(6,3,4)]
    casting('Mirror • aerodynamic fairing',verts,faces,white,.0044)
    silverface('L' if s<0 else 'R',center,N,U,W,Q,.00118)
use('03   /   Cockpit and cage')
# The cabin mirror uses the pressed roof bracket and sprung screen support
# shown on the 176299180 parts sheet. The profile and dimensions are estimates.
normal=V((1,-.405,-.116)).normalized()
lateral=V((.405,1,0)).normalized()
vertical=normal.cross(lateral).normalized()
mid=V((-.192,-.013,1.185))
basisMirror=Matrix((normal,lateral,vertical)).transposed()
shellMat=material('Mirror • moulded ABS','202126',.51,.015,coat=.045)
pressed=material('Mirror • black oxide','252629',.41,.63)
def local_mirror(u,w,d):
    return mid+lateral*u+vertical*w+normal*d

def cabin_outline(a,b,r):
    # Include the flats so the back can bow gently along its entire length.
    points=[]
    for i,(su,sv) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        centre=V((su*(a-r),sv*(b-r)))
        for theta in seq(i*pi/2,(i+1)*pi/2,10):
            points.append(centre+V((r*cos(theta),r*sin(theta))))
        end=V((-su*(a-r),sv*b)) if i%2==0 else V((su*a,-sv*(b-r)))
        start=points[-1]
        points.extend(start.lerp(end,t) for t in seq(0,1,24 if i%2==0 else 6)[1:-1])
    return points

# Successive sections describe the bowed back, moulded side wall, integral
# lip and the recessed glass seat. No separate overlapping rubber tubing.
def cabin_housing():
    # Half width, half height, corner radius, centre depth and edge relief (mm).
    profile=[
        (76,15,7,-31.0,12),(97,21.7,9,-30.7,12),(106,24.3,10,-29.7,11.8),
        (110.1,25.9,10.5,-28.3,11.6),(112.4,26.8,10.9,-26.4,11.2),
        (114.1,27.7,11.4,-23.9,10.3),(115.5,28.5,11.9,-20.4,9.0),
        (116.7,29,12.4,-15.8,6.6),(117.7,29.45,12.8,-10.0,3.8),
        (118.2,29.85,13,-4.2,1.1),(118.32,29.98,13.2,-1.7,.35),
        (118.22,29.97,13.25,-.30,0),(117.98,29.8,13.18,.54,0),
        (117.55,29.45,13,1.1,0),(116.98,28.94,12.6,1.42,0),
        (116.2,28.2,12.05,1.54,0),(115.2,27.16,11.15,1.52,0),
        (114.65,26.62,10.62,1.40,0),(114.32,26.31,10.31,1.14,0),
        (114.1,26.1,10.1,.78,0),(114.04,26.04,10.04,.34,0),
        (114.04,26.04,10.04,-.85,0)]
    vs=[];fs=[]
    for j,(a,b,r,d,bow) in enumerate(profile):
        ring=cabin_outline(a*.001,b*.001,r*.001)
        n=len(ring)
        for i,p in enumerate(ring):
            drop=bow*((p.x/.118)**2+.046*(p.y/.030)**2)
            vs.append(local_mirror(p.x,p.y,(d+drop)*.001))
            if j:
                f=(j-1)*n+i
                g=(j-1)*n+(i+1)%n
                fs.append((f,g,g+n,f+n))
    # Continue the back curvature with scaled rings, ending in a centre fan.
    for j in range(1,10):
        frac=1-j/10
        start=len(vs)
        for i,p in enumerate(cabin_outline(.076,.015,.007)):
            p=p*frac
            d=-.031+.012*((p.x/.118)**2+.046*(p.y/.030)**2)
            vs.append(local_mirror(p.x,p.y,d))
            f=(0 if j==1 else start-n)+i
            g=(0 if j==1 else start-n)+(i+1)%n
            fs.append((g,f,start+i,start+(i+1)%n))
    c=len(vs)
    vs.append(local_mirror(0,0,-.031))
    for i in range(n):fs.append((start+(i+1)%n,start+i,c))
    fs.append(tuple(range((len(profile)-1)*n,len(profile)*n)))
    return mesh('Mirror • tapered shell',vs,fs,shellMat,smooth=True,closed=True)
cabin_housing()
silverface('cabin',mid,normal,lateral,vertical,[V((-.114,-.026)),V((.114,-.026)),V((.114,.026)),V((-.114,.026))],0.)
# Bond the fine seat to the face of the glass.
outer=cabin_outline(.11404,.02604,.01004)
inner=cabin_outline(.114,.026,.010)
grid('Mirror • inset seal',list(range(len(outer))),[0,1],
     lambda i,j:local_mirror(*(inner if j else outer)[i],.00001 if j else .00032),
     mirrorRubber,normal,cycle=True)
block('Mirror • dimmer pivot',local_mirror(0,-.028,-.011),(.009,.021,.009),trim,.0016,basisMirror)
block('Mirror • day night lever',local_mirror(0,-.033,-.006),(.016,.017,.0054),shellMat,.0021,
      basisMirror@Matrix.Rotation(.24,3,'Y'))
for v in [-.003,0,.003]:
    cyl('Mirror • thumb grip',local_mirror(0,-.03575-.24*v,-.005+v),lateral,.00047,.013,trim,12)

# Seat the bracket against the inner roof flange, ahead of the roll cage.
# The shallow reinforcement follows the actual roof triangles at the header.
def header_plate():
    xs=[mix(front(1),back(1),i/45) for i in range(3)]
    us=[i/18 for i in [-2,-1,0,1,2]]
    base=[V(roofPt(x,u))-.00015*ez for u in us for x in xs]
    lower=[V((v.x,v.y,1.328+(.006 if abs(v.y)>.05 else 0))) for v in base]
    idx=[0,1,2,5,8,11,14,13,12,9,6,3]
    faces=[(i,i+1,i+4,i+3) for i in range(12) if i%3!=2]
    faces.extend([tuple(15+n for n in f) for f in faces])
    faces+=[(i,j,j+15,i+15) for i,j in zip(idx,idx[1:]+idx[:1])]
    # Roll only the edges that are visible from the seats. The top remains
    # flush with the roof skin without overlapping a second exterior panel.
    support=mesh('Mirror • roof reinforcement',base+lower,faces,matte,closed=True)
    mod=support.modifiers.new('Stamped edge radius','BEVEL')
    mod.width=.0038
    mod.segments=6
    mod.limit_method='ANGLE'
    mod.angle_limit=.49
    mod.harden_normals=True
    with bpy.context.temp_override(active_object=support,object=support):
        bpy.ops.object.modifier_apply(modifier=mod.name)
header_plate()
block('Mirror • roof mounting foot',(-.168,0,1.3255),(.047,.064,.005),pressed,.002)
for x,y in [(-.180,-.020),(-.180,.020),(-.153,0)]:
    cyl('Mirror • countersunk washer',(x,y,1.3227),ez,.0058,.0012,steel,28,.00035)
    cyl('Mirror • fixing screw',(x,y,1.3214),ez,.0038,.0016,brushed,24,.00055)
    for a in [0,pi/2]:
        block('Mirror • screw slot',(x,y,1.32056),(.0046,.00072,.00018),trim,0,(0,0,a))
# Form a flat steel bracket with radiused bends in side elevation.
def formed_strip(label,points,half_width,thickness):
    path=[V((x,0,z)) for x,z in points]
    smooth=[path[0]]
    for a,b,c in zip(path,path[1:],path[2:]):
        r=min(.008,(b-a).length*.42,(c-b).length*.42)
        p=b+(a-b).normalized()*r
        q=b+(c-b).normalized()*r
        smooth.extend([(1-t)**2*p+2*t*(1-t)*b+t*t*q for t in seq(0,1,10)])
    smooth.append(path[-1])
    vs=[];fs=[]
    for i,c in enumerate(smooth):
        t=(smooth[min(i+1,len(smooth)-1)]-smooth[max(0,i-1)]).normalized()
        w=t.cross(ey)
        for a,b in [(1,1),(-1,1),(-1,-1),(1,-1)]:
            vs.append(c+half_width*a*ey+thickness*.5*b*w)
        if i:
            for j in range(4):
                f=(i-1)*4+j;g=(i-1)*4+(j+1)%4
                fs.append((f,g,g+4,f+4))
    fs+=[(0,1,2,3),tuple(range(len(vs)-4,len(vs)))]
    ob=mesh('Mirror • '+label,vs,fs,pressed,closed=True)
    bevel=ob.modifiers.new('Rolled stamping edges','BEVEL')
    bevel.width=.00042;bevel.segments=3;bevel.limit_method='ANGLE'
    bevel.angle_limit=.49
    # Apply the small radius before counting or exporting the mesh.
    with bpy.context.temp_override(active_object=ob,object=ob):
        bpy.ops.object.modifier_apply(modifier=bevel.name)
formed_strip('header bracket',[(-.162,1.324),(-.190,1.31),(-.196,1.283),
                                (-.231,1.261),(-.238,1.212)],.012,.0036)
# A spring strip ends at a rubber foot on the inside of the sunstrip.
# Derive the frame from two tangents, keeping the pad parallel to the glass.
mount_t=.843
contact=screen(-1,mount_t,0)
up=(screen(-1,mount_t+.001,0)-screen(-1,mount_t-.001,0)).normalized()
inside=ey.cross(up).normalized()
mountFrame=Matrix((inside,ey,up)).transposed()
block('Mirror • screen cushion',contact+inside*.00194,(.003,.048,.021),mirrorRubber,.00144,mountFrame)
block('Mirror • mounting shoe',contact+inside*.0062,(.006,.043,.0185),shellMat,.0027,mountFrame)
start=contact+inside*.008
formed_strip('spring stay',[(start.x,start.z),(-.282,1.263),(-.253,1.247),
                            (-.237,1.247),(-.240,1.226)],.0078,.0021)
for z in [1.2325,1.242]:
    x=-.2423+(z-1.2325)*.16
    cyl('Mirror • rivet',(x,0,z),ex,.0028,.0032,brushed,24,.00065)
block('Mirror • swivel clevis',(-.2375,0,1.213),(.013,.031,.019),pressed,.002)
pivot=local_mirror(0,.01,-.039)
block('Mirror • pivot seat',local_mirror(0,.01,-.030),(.008,.045,.024),shellMat,.003,basisMirror)
cyl('Mirror • socket',pivot,normal,.010,.015,pressed,40,.002)
cyl('Mirror • pivot pin',(-.237,0,1.210),ey,.005,.033,steel,28,.001)
for s in sides:
    cyl('Mirror • pivot cap',(-.237,.0167*s,1.210),ey,.004,.0016,brushed,24,.0005)
