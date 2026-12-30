# A pair of independent light carriers, leaving the full centre opening clear.
for s in sides:
    block('Headlight backplate',(-1.946,s*.568,.627),(.136,.337,.221),trim,.023)
block('Top rail',(-1.947,0,.733),(.105,1.455,.022),white,.008)

# Folded sheet between flat coolant tubes. Both ends of every air passage are open.
vane=material('Grille / anodised blades','262b31',.32,.56)
strut=material('Grille / cross ties','24272c',.48,.21)
fin=material('Radiator / folded fins','737e85',.53,.61)
tube=material('Radiator / coolant tubes','939ca0',.38,.68)
duct=material('Intake / shrouds','13161a',.58,.12)
# Behind the nickel there is a narrow black reveal. It remains on the
# radiator carrier as the bonnet lifts off it. Its ends blend into the lamps.
block('Upper reveal',(-2.012,0,.745),(.054,.824,.016),duct,.002)
exec((P/'hem.inc').read_text(encoding='utf-8-sig'))
exec((P/'wings.inc').read_text(encoding='utf-8-sig'))
def cooling_pack(x,y,z,width,height,rows,count):
    pitch=height/rows
    for i in range(rows+1):
        block('Coolant tube',(x+.009,y,z+i*pitch),(.021,width,.0034),tube,.0016)
    vs=[];fs=[]
    for i in range(rows):
        offset=len(vs)
        for j in range(count*2+1):
            t=j%2
            h=z+i*pitch+mix(.0013,pitch-.0013,t)
            b=y-width/2+j*width/(count*2)
            for dx,dy in [(.014,-.00039),(.00055,-.00039),(0,.0001),(.0004,.00039),(.014,.00039)]:
                vs.append((x+dx,b+dy,h))
            if j:
                for k in range(4):
                    a=offset+5*(j-1)+k
                    fs.append((a,a+1,a+6,a+5))
    mesh('Folded heat exchange matrix',vs,fs,fin)
cooling_pack(-1.945,0,.516,.823,.216,15,115)
# A single pressed surround, with two openings. The reveal, the inner edge
# of the metal and the red bead all use the same circular fillet centres.
for s in sides:
    block('Radiator end tank',(-1.922,s*.414,.619),(.049,.031,.217),steel,.008)
    block('Air guide • side',(-1.976,s*.393,.624),(.108,.029,.204),duct,.007,(-s*.193,0,s*.175))
for z in [.521,.733]:
    block('Air guide',(-1.978,0,z),(.11,.764,.018),duct,.003)
block('Centre baffle',(-2.01,0,.628),(.089,.029,.219),duct,.005)

def rim_contour(ext):
    top,bot,out,mid=(.749,.512,.414,0) if ext else (.726,.530,.390,.016)
    slope=.20
    theta=-math.atan(slope)
    arc=[]
    spec=[(.018 if ext else .010,theta,pi/2),
          (0 if ext else .064,pi/2,pi),
          (0 if ext else .011,pi,pi*1.5),
          (.021 if ext else .014,pi*1.5,2*pi+theta)]
    for k,(r,a,b) in enumerate(spec):
        z=top-r if k<2 else bot+r
        y=out+(z-top)*slope-r*sqrt(1+slope**2) if k in (0,3) else mid+r
        for t in seq(a,b,24):
            arc.append((y+r*cos(t),z+r*sin(t),cos(t),sin(t)))
    return arc
outside,opening=rim_contour(True),rim_contour(False)
def trim_mesh(name,mat,profile):
    # Explicit profile normals keep the planar metal smooth through every arc.
    vs=[];ns=[];fs=[];seen={}
    def point(p,n):
        key=tuple(round(q,8) for q in p)
        if key not in seen:
            seen[key]=len(vs)
            vs.append(p);ns.append(n)
        return seen[key]
    for s in sides:
        rows=[]
        for ext,x,d,nx,nd in profile:
            row=[]
            for i,(y,z,a,b) in enumerate(outside if ext else opening):
                if ext and 25<=i<75:
                    a,b=0.,1. if i<50 else -1.
                row.append(point((x,s*(y+d*a),z+d*b),(nx,s*a*nd,b*nd)))
            rows.append(row)
        for k,r in enumerate(rows):
            q=rows[(k+1)%len(rows)]
            for i in range(len(r)):
                if i==49 and profile[k][0] and profile[(k+1)%len(rows)][0]:continue
                j=(i+1)%len(r)
                face=tuple(dict.fromkeys([r[i],r[j],q[j],q[i]]))
                if len(face)>2:fs.append(face)
    obj=mesh(name,vs,fs,mat,smooth=True,closed=True)
    obj.data.normals_split_custom_set_from_vertices(ns)
    bm=bmesh.new();bm.from_mesh(obj.data)
    assert all(e.is_manifold for e in bm.edges),name
    bm.free()
bezel=[]
for a in seq(0,pi/2,10):
    bezel.append((True,-2.059-.005*sin(a),.005*(cos(a)-1),-sin(a),cos(a)))
for a in seq(0,pi/2,9):
    bezel.append((False,-2.061-.003*cos(a),.0056-.003*sin(a),-cos(a),-sin(a)))
bezel.extend([(False,-2.046,.0026,0,-1),(False,-2.043,.005,1,0),
              (True,-2.043,-.004,1,0),(True,-2.046,0,0,1)])
trim_mesh('Grille • pressed nickel surround',chrome,bezel)
trim_mesh('Grille • red inlay',red,[(False,-2.0612+.0033*cos(a),.00385*sin(a),cos(a),sin(a)) for a in seq(0,2*pi,24)[:-1]])
trim_mesh('Grille • fitted gasket',duct,[(False,-2.0586,-.0027,0,-1),(False,-2.027,-.0027,0,-1),
                   (False,-2.026,.006,1,0),(True,-2.026,-.008,1,0),(True,-2.045,-.007,0,1),
                   (False,-2.045,.003,-1,0),(False,-2.0586,.002,0,1)])
for s in sides:
    def gpoint(t,u,x):
        return (x,s*(.008+u*(.352+t*.043)),.523+t*.215)
    for t in seq(.163,.837,4):
        z=.523+t*.215
        left=.014
        if z>.662:left=.080-sqrt(.066**2-(z-.662)**2)
        right=.392+.2*(z-.726)
        block('Grille • rear ties',(-2.0415,s*(left+right)*.5,z),(.005,right-left,.0036),strut,.0014)
    for j in range(1,17):
        u=j/17
        slope=u*.043/.215
        h=.199
        if j<=3:
            h=.139+sqrt(.064**2-(.080-abs(gpoint(.9,u,0)[1]))**2)+.002
        block('Grille • blade',gpoint((h/2+.006)/.215,u,-2.047),(.008,.0058,h*sqrt(1+slope*slope)),vane,.0019,(-s*math.atan(slope),0,0))
    for y in [.426,.749]:
        for z in [.532,.719]:
            cyl('Lamp • screw seat',(-2.0346,s*y,z),ex,.006,.0012,trim,28,.0004)
            cyl('Lamp • screw head',(-2.0358,s*y,z),ex,.0043,.0017,steel,28,.00055)
            for a in [.49,.49+pi/2]:
                block('Lamp • screw slot',(-2.0367,s*y,z),(.00021,.0052,.00089),deep,0,(a,0,0))
cyl('Badge • housing',(-2.067,0,.698),ex,.05,.024,chrome,64,.006)
cyl('Badge • enamel',(-2.081,0,.698),ex,.045,.009,blue,64)
# Slightly crowned enamel follows the circular bezel up to its rolled edge.
crest=tex['emblem']
crest_bs=crest.node_tree.nodes.get('Principled BSDF')
crest_bs.inputs['Coat Weight'].default_value=.06
crest_bs.inputs['Specular IOR Level'].default_value=.23
crest_bs.inputs['Roughness'].default_value=.37
ring('Badge • rolled lip',(-2.085,0,.698),ex,.0446,.0023,chrome)
grid('Lancia crest',seq(0,2*pi,80)[:-1],seq(.00005,.044,16),
     lambda a,r:(-2.086-.0045*(1-(r/.044)**2),-r*cos(a),.698+r*sin(a)),crest,-ex,
     uv=lambda a,r:(.5+r*cos(a)/.088,.5+r*sin(a)/.088),cycle=True)
block('HF • mounting plate',(-2.055,-.285,.59),(.009,.079,.043),blk,.002)
panel('HF emblem',(-2.061,-.285,.59),(0,-.08,0),(0,0,.044),tex['badge'])

# The lower intakes share the same construction. Cut recesses in the bumper
# and wrap the cut surfaces with dark ducts, leaving the screens free-standing.
def intake(y,z,width,height,depth,core):
    def contour(w,h):
        p=[]
        for a,b,start in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]:
            for angle in seq(start,start+90,5):
                p.append((y+a*(w*.5-.008)+.008*cos(math.radians(angle)),z+b*(h*.5-.008)+.008*sin(math.radians(angle))))
        return p
    mouth=-2.049 if core and z>.35 else -2.055
    end=mouth+depth
    edge=contour(width,height)
    n=len(edge)
    quads=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    cutter=mesh('Intake cutter',[(x,b,h) for x in (-2.12,end+.026) for b,h in edge],quads+[tuple(range(n)),tuple(range(n,2*n))],duct,closed=True)
    bpy.context.view_layer.update()
    for part in ([bumper,valance] if z<.33 else [bumper]):
        modifier=part.modifiers.new('Open duct','BOOLEAN')
        modifier.operation='DIFFERENCE'
        modifier.object=cutter
        modifier.solver='EXACT'
        with bpy.context.temp_override(active_object=part,object=part):
            bpy.ops.object.modifier_apply(modifier=modifier.name)
    bpy.data.objects.remove(cutter,do_unlink=True)
    vs=[(x,b,h) for edge in [contour(width-.009,height-.009),contour(width+.004,height+.004)] for x in (mouth,end+.01) for b,h in edge]
    faces=[]
    for i in range(n):
        j=(i+1)%n
        for a,b in [(0,1),(1,3),(3,2),(2,0)]:
            faces.append((a*n+i,a*n+j,b*n+j,b*n+i))
    mesh('Bumper • inlet surround',vs,faces,duct,closed=True)
    block('Intake shadow', (end+.018,y,z),(.009,width,height),deep,.002)
    if core:cooling_pack(end-.005,y,z-height*.5,width,height,8,round(width/.008))
    else:
        for i in (-1,0,1):
            block('Intake • diverter',(end-.009,y,z+i*height*.25),(.039,width,.004),strut,.001,(0,.24,0))
intake(0,.42,.761,.118,.089,True)
intake(0,.277,1.05,.121,.092,True)
for s in sides:
    intake(s*.541,.423,.247,.097,.076,False)
    intake(s*.635,.276,.127,.106,.066,False)
