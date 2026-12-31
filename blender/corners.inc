# A pair of independent light carriers, leaving the full centre opening clear.
for s in sides:
    block('Headlight backplate',(-1.897,s*.568,.627),(.067,.337,.221),trim,.023)
block('Top rail',(-1.907,0,.739),(.033,1.455,.011),white,.004)

# Folded sheet between flat coolant tubes. Both ends of every air passage are open.
vane=material('Grille / anodised blades','262b31',.32,.56)
strut=material('Grille / cross ties','24272c',.48,.21)
fin=material('Radiator / folded fins','737e85',.53,.61)
tube=material('Radiator / coolant tubes','939ca0',.38,.68)
duct=material('Intake / shrouds','13161a',.58,.12)
# Behind the nickel there is a narrow black reveal. It remains on the
# radiator carrier as the bonnet lifts off it. Its ends blend into the lamps.
block('Upper reveal',(-1.9325,0,.745),(.047,.824,.016),duct,.002)
exec((P/'wings.inc').read_text(encoding='utf-8-sig'))
def cooling_pack(x,y,z,width,height,rows,count):
    pitch=height/rows
    for i in range(rows+1):
        block('Coolant tube',(x+.009+apron(z+i*pitch),y,z+i*pitch),(.021,width,.0034),tube,.0016)
    vs=[];fs=[]
    for i in range(rows):
        offset=len(vs)
        for j in range(count*2+1):
            t=j%2
            h=z+i*pitch+mix(.0013,pitch-.0013,t)
            b=y-width/2+j*width/(count*2)
            for dx,dy in [(.014,-.00039),(.00055,-.00039),(0,.0001),(.0004,.00039),(.014,.00039)]:
                vs.append((x+dx+apron(h),b+dy,h))
            if j:
                for k in range(4):
                    a=offset+5*(j-1)+k
                    fs.append((a,a+1,a+6,a+5))
    mesh('Folded heat exchange matrix',vs,fs,fin)
cooling_pack(-1.920,0,.516,.823,.216,15,115)
# A single pressed surround, with two openings. The reveal, the inner edge
# of the metal and the red bead all use the same circular fillet centres.
for s in sides:
    block('Radiator end tank',(-1.904,s*.414,.619),(.035,.031,.217),steel,.008)
    block('Air guide • side',(-1.926,s*.393,.624),(.049,.029,.204),duct,.007,(-s*.193,0,s*.175))
for z in [.521,.733]:
    block('Air guide',(-1.927,0,z),(.048,.764,.018),duct,.003)
block('Centre baffle',(-1.944,0,.628),(.053,.029,.219),duct,.005)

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
    bezel.append((True,-1.977-.005*sin(a),.005*(cos(a)-1),-sin(a),cos(a)))
for a in seq(0,pi/2,9):
    bezel.append((False,-1.979-.003*cos(a),.0056-.003*sin(a),-cos(a),-sin(a)))
bezel.extend([(False,-1.964,.0026,0,-1),(False,-1.961,.005,1,0),
              (True,-1.961,-.004,1,0),(True,-1.964,0,0,1)])
trim_mesh('Grille • pressed nickel surround',chrome,bezel)
trim_mesh('Grille • red inlay',red,[(False,-1.9792+.0033*cos(a),.00385*sin(a),cos(a),sin(a)) for a in seq(0,2*pi,24)[:-1]])
trim_mesh('Grille • fitted gasket',duct,[(False,-1.9766,-.0027,0,-1),(False,-1.945,-.0027,0,-1),
                   (False,-1.944,.006,1,0),(True,-1.944,-.008,1,0),(True,-1.963,-.007,0,1),
                   (False,-1.963,.003,-1,0),(False,-1.9766,.002,0,1)])
for s in sides:
    def gpoint(t,u,x):
        return (x,s*(.008+u*(.352+t*.043)),.523+t*.215)
    for t in seq(.163,.837,4):
        z=.523+t*.215
        left=.014
        if z>.662:left=.080-sqrt(.066**2-(z-.662)**2)
        right=.392+.2*(z-.726)
        block('Grille • rear ties',(-1.9595,s*(left+right)*.5,z),(.005,right-left,.0036),strut,.0014)
    for j in range(1,17):
        u=j/17
        slope=u*.043/.215
        h=.199
        if j<=3:
            h=.139+sqrt(.064**2-(.080-abs(gpoint(.9,u,0)[1]))**2)+.002
        block('Grille • blade',gpoint((h/2+.006)/.215,u,-1.965),(.008,.0058,h*sqrt(1+slope*slope)),vane,.0019,(-s*math.atan(slope),0,0))
    for y in [.426,.749]:
        for z in [.532,.719]:
            cyl('Lamp • screw seat',(-1.9586,s*y,z),ex,.006,.0012,trim,28,.0004)
            cyl('Lamp • screw head',(-1.9598,s*y,z),ex,.0043,.0017,steel,28,.00055)
            for a in [.49,.49+pi/2]:
                block('Lamp • screw slot',(-1.9607,s*y,z),(.00021,.0052,.00089),deep,0,(a,0,0))
cyl('Badge • housing',(-1.981,0,.711),ex,.0365,.013,chrome,64,.003)
cyl('Badge • enamel',(-1.988,0,.711),ex,.032,.004,blue,64)
# Slightly crowned enamel follows the circular bezel up to its rolled edge.
crest=tex['emblem']
crest_bs=crest.node_tree.nodes.get('Principled BSDF')
crest_bs.inputs['Coat Weight'].default_value=.06
crest_bs.inputs['Specular IOR Level'].default_value=.23
crest_bs.inputs['Roughness'].default_value=.37
ring('Badge • rolled lip',(-1.990,0,.711),ex,.032,.0017,chrome)
grid('Lancia crest',seq(0,2*pi,80)[:-1],seq(.00005,.0318,16),
     lambda a,r:(-1.9903-.0027*(1-(r/.0318)**2),-r*cos(a),.711+r*sin(a)),crest,-ex,
     uv=lambda a,r:(.5+r*cos(a)/.0636,.5+r*sin(a)/.0636),cycle=True)
block('HF • mounting plate',(-1.973,-.285,.59),(.009,.079,.043),blk,.002)
panel('HF emblem',(-1.979,-.285,.59),(0,-.08,0),(0,0,.044),tex['badge'])


def fascia_block(name,x,y,z,depth,width,height,material,radius=0):
    slope=rake if z<.35 else 0
    return block(name,(x+apron(z),y,z),(depth,width,height*sqrt(1+slope**2)),
                 material,radius,(0,-math.atan(slope),0))

# The lower intakes share the same construction. Cut recesses in the bumper
# and wrap the cut surfaces with dark ducts behind the painted returns.
def intake(y,z,width,height,depth,core):
    def contour(w,h):
        p=[]
        for a,b,start in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]:
            for angle in seq(start,start+90,5):
                p.append((y+a*(w*.5-.008)+.008*cos(math.radians(angle)),z+b*(h*.5-.008)+.008*sin(math.radians(angle))))
        return p
    mouth=(-2.024 if z>.35 else -2.03) if core else -2.016
    end=mouth+depth
    edge=contour(width,height)
    n=len(edge)
    quads=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    cutter=mesh('Intake cutter',[(x+apron(h),b,h) for x in (-2.095,end+.026) for b,h in edge],quads+[tuple(range(n)),tuple(range(n,2*n))],duct,closed=True)
    cut_opening(bumper,cutter)
    bpy.data.objects.remove(cutter,do_unlink=True)
    vs=[(x+apron(h),b,h) for edge in [contour(width-.009,height-.009),contour(width+.004,height+.004)] for x in (mouth,end+.01) for b,h in edge]
    faces=[]
    for i in range(n):
        j=(i+1)%n
        for a,b in [(0,1),(1,3),(3,2),(2,0)]:
            faces.append((a*n+i,a*n+j,b*n+j,b*n+i))
    mesh('Bumper • inlet surround',vs,faces,duct,closed=True)
    if not core:
        # Return the paint around the cut. The upper mouth is flush with
        # the bumper, the lower one has a small proud white surround.
        sections=([
            (-2.022,.0020),(-2.0242,.0004),(-2.024,-.0020),
            (-2.0232,-.0048),(-2.0219,-.0067),(-2.02,-.0079),
            (mouth+.002,-.0085)] if z>.35 else [
            (-2.017,.024),(-2.027,.024),(-2.031,.0234),(-2.033,.021),
            (-2.034,.017),(-2.034,.000),(-2.033,-.004),(-2.031,-.007),
            (-2.029,-.008),(mouth+.002,-.0085)])
        rings=[[(x+apron(h),b,h) for b,h in contour(width+d,height+d)] for x,d in sections]
        grid('Intake • painted return',range(n),range(len(rings)),
             lambda i,j:rings[j][i],white,-ex,cycle=True)
    fascia_block('Intake shadow',end+.018,y,z,.009,width,height,deep,.002)
    if core:cooling_pack(end-.005,y,z-height*.5,width,height,8,round(width/.008))
    else:
        for i in (-1,0,1):
            block('Intake • diverter',(end-.009+apron(z+i*height*.25),y,z+i*height*.25),(.039,width,.004),strut,.001,(0,.24,0))

# The two upper corners on the Monte Carlo car each have a dark inboard
# duct and a lighter screen with a circular recess beside the indicator.
def wire_screen(s,x,y0,y1,z0,z1,pitch,r,mat,opening=None):
    # Sink the cut ends in the surround and, where fitted, in the round seat.
    # Warp and weft touch instead of occupying the same plane.
    def spans(lo,hi,along,across):
        if opening is None or abs(across)>=opening[2]:
            return [(lo,hi)]
        d=sqrt(opening[2]**2-across**2)
        return [(lo,along-d),(along+d,hi)]
    cy,cz,_=opening or (0,0,0)
    for y in seq(y0,y1,round((y1-y0)/pitch))[1:-1]:
        for a,b in spans(z0,z1,cz,y-cy):
            rod('Screen • warp',(x-r+apron(a),s*y,a),(x-r+apron(b),s*y,b),r,mat,6)
    for z in seq(z0,z1,round((z1-z0)/pitch))[1:-1]:
        for a,b in spans(y0,y1,cy,z-cz):
            rod('Screen • weft',(x+r+apron(z),s*a,z),(x+r+apron(z),s*b,z),r,mat,6)

def rally_inserts(s):
    # The photographs show the face of the fitting, not its internal mechanism.
    y,z=.568,.423
    block('Corner • partition',(-1.987,s*.520,z),(.054,.005,.092),duct,.001)
    block('Corner • back plate',(-1.984,s*.591,z),(.002,.141,.092),matte,.0007)
    wire_screen(s,-1.99,.420,.520,.377,.469,.0048,.00044,strut)
    wire_screen(s,-2.007,.520,.662,.377,.469,.0038,.00047,steel,(y,z,.036))
    # A rolled edge, shallow spun metal dish and captive fastener. The bezel
    # captures the wire ends and its barrel stands on the backing plate.
    c=(0,s*y,z)
    spin('Corner • bezel',c,ex,[
        (.032,-1.986),(.032,-2.013),(.0325,-2.015),(.034,-2.0162),(.037,-2.0162),
        (.0385,-2.0155),(.0394,-2.014),(.0395,-2.012),(.0395,-1.9845),
        (.032,-1.9845),(.032,-1.986)],blk,64)
    spin('Corner • metal dish',c,ex,[
        (.009,-1.987),(.014,-1.988),(.018,-1.9896),(.022,-1.992),
        (.025,-1.995),(.028,-1.999),(.030,-2.003),(.031,-2.008),
        (.031,-2.013),(.0315,-2.0145),(.0328,-2.0146)],al,64)
    ring('Corner • swaged lip',(-2.0143,s*y,z),ex,.032,.00078,chrome,64)
    cyl('Corner • boss',(-1.993,s*y,z),ex,.011,.016,steel,36,.0011)
    cyl('Corner • hex',(-2.002,s*y,z),ex,.008,.005,al,6,.00055)
    cyl('Corner • cap',(-2.005,s*y,z),ex,.0041,.0024,chrome,28,.0006)
    for dz in (-.039,.039):
        block('Corner • retaining tab',(-1.9945,s*y,z+dz),(.020,.063,.012),blk,.002)
    for dz in (-.023,.023):
        block('Screen • clip',(-2,s*.655,z+dz),(.029,.020,.013),blk,.0016)
        cyl('Clip • head',(-2.015,s*.651,z+dz),ex,.0037,.0025,al,20,.0006)
        block('Clip • drive',(-2.0163,s*.651,z+dz),(.00022,.0046,.00083),deep,0,(.43,0,0))
    wire_screen(s,-2.01,.574,.696,.225,.3255,.0037,.00053,al)

intake(0,.42,.761,.118,.075,True)
intake(0,.277,1.05,.121,.058,True)
for s in sides:
    intake(s*.541,.423,.247,.097,.076,False)
    intake(s*.635,.276,.127,.106,.055,False)
    rally_inserts(s)

# The centre bridges terminate in the cast lips, which stay behind the
# leading edge of the continuous upper shelf.
for j in range(-22,23):
    block('Bumper • screen',(-2.018,j*.0166,.42),(.004,.002,.107),steel,.0006)
for i in range(-2,3):
    block('Bumper • bridges',(-2.022,.19*i,.419),(.023,.026,.148),white,.005,(.08*i,0,0))
for z in [.489,.352]:
    block('Bumper • lip',(-2.023,0,z),(.024,.804,.022),white,.006)
for i in range(25):
    fascia_block('Intercooler fins',-2.012,(i-12)*.04,.278,.005,.007,.108,steel,.001)
for i in range(3):
    fascia_block('Intercooler louvre',-2.019,0,.236+i*.04,.021,1.053,.009,matte,.0025)
for y in [-.349,-.172,0,.172,.349]:
    fascia_block('Intercooler separators',-2.022,y,.274,.013,.008,.125,matte,.001)
# The painted chin and stencil follow the same rake without a projecting box.
fascia_block('Lower air dam',-2.012,0,.185,.032,1.066,.064,white,.008)
panel('Air dam • Fiat',(-2.0302+apron(.185),0,.185),(0,-.73,0),(-rake*.053,0,.053),tex['lip'])
rod('Towing hook • base',(-1.920,.473,.194),(-2.002,.473,.194),.013,red)
ring('Towing hook',(-2.023,.473,.194),ey,.034,.01,red)
