# Shared by the base scene and the final cockpit. The installed position
# follows LMP Cars' 1992 Argentina Delta. The lever section and pivot bracket
# are inferred from the Group A mechanism photographed by MCC Rally.
def tunnel_controls(satin,boot,knob):
    def bolt(p,n,r=.0045):
        cyl('Tunnel • washer',p,n,1.31*r,.0014,al,24,.00025)
        c=V(p)+n*.002
        cyl('Tunnel • bolt',c,n,r,.0031,satin,6,.00036)
        cyl('Tunnel • socket',c+n*.0016,n,r*.46,.00025,deep,6)

    # The folded rubber gaiter sits on a low alloy plate above the tunnel.
    center=V((-.176,0,.4125))
    block('Selector • plinth',center+.006*ez,(.173,.132,.013),steel,.003)
    block('Selector • retaining plate',center+.0165*ez,(.178,.137,.009),satin,.0025)
    for sx in (-1,1):
        for sy in (-1,1):
            bolt(center+sx*.074*ex+sy*.055*ey+.021*ez,ez)
    cyl('Selector • gaiter foot',center+.022*ez,ez,.056,.005,trim,64,.0012)
    ring('Selector • retaining lip',center+.024*ez,ez,.053,.0017,satin,72,8)
    base=center+.023*ez
    neck=base+V((.006,-.002,.073))
    profile=[(0,.05)]
    for j in range(5):
        r=.051-.0065*j
        for t,dr in ((.09,-.004),(.31,0),(.49,.0004),(.67,0),(.96,-.0079)):
            profile.append(((j+t)*.013,r+dr))
    profile.extend([(.066,.0165),(.068,.0154),(.071,.015),(.073,.013),(.0733,.008)])
    grid('Selector • rubber bellows',seq(0,2*pi,64)[:-1],profile,
         lambda a,p:base+(neck-base)*(p[0]/.073)+p[1]*(ex*cos(a)+ey*sin(a)),boot,cycle=True)
    top=V((-.143,-.011,.699))
    up=(top-neck).normalized()
    rod('Selector • slim shaft',neck-.005*up,top,.008,steel,40)
    # A machined sleeve with a broad lip, followed by a short exposed neck.
    spin('Selector • sliding sleeve',top,up,[
        (.011,-.107),(.013,-.1055),(.0138,-.102),(.0138,-.068),
        (.0145,-.066),(.018,-.064),(.0268,-.0625),(.028,-.0614),
        (.028,-.059),(.027,-.058),(.017,-.0578),(.014,-.0568),
        (.012,-.0555),(.011,-.054),(.008,-.054)],satin,64,True,True)
    spin('Selector • ferrule',top,up,[(.008,-.033),(.0102,-.032),
         (.0102,-.027),(.012,-.025),(.013,-.020)],al,40,True,True)
    spin('Selector • polished ball',top,up,[(.024*cos(a),.024*sin(a))
          for a in seq(-1.11,pi/2-.012,40)],knob,64,True,True)
    # Thin flexible line visible on the driver's side of the selector.
    olive=bpy.data.materials.get('Selector • olive line') or material('Selector • olive line','64702d',.54)
    a=top-.098*up
    cyl('Selector • side boss',a-.014*ey,ey,.006,.009,al,16,.0006)
    cyl('Selector • union',a-.020*ey,ey,.005,.006,satin,6,.00045)
    anchors=[a-ey*.022,a-ey*.024-ez*.002,a-ey*.026-ez*.007,a-ey*.027-ez*.011,
             V((-.182,-.046,.545)),V((-.211,-.061,.505)),V((-.249,-.074,.47)),
             V((-.280,-.078,.45)),V((-.312,-.074,.436)),V((-.361,-.066,.427)),
             V((-.407,-.051,.419)),V((-.424,-.041,.404))]
    for _ in range(3):
        anchors=[anchors[0]]+[p.lerp(q,t) for p,q in zip(anchors,anchors[1:]) for t in (.25,.75)]+[anchors[-1]]
    line('Selector • line',anchors,.003,olive,12)

    # Low, forward-pointing Group A handbrake. Two pierced side plates
    # carry the pin in double shear. The arm is a flat alloy section.
    y=.008
    pivot=V((.140,y,.436))
    angle=math.radians(26)
    axis=V((-cos(angle),0,sin(angle)))
    normal=axis.cross(ey)
    rot=Matrix((axis,ey,normal)).transposed()
    block('Handbrake • shoe',(.18,y,.4143),(.204,.071,.0044),blk,.0016)
    for side in (-1,1):
        for x in (.094,.257):
            bolt((x,y+side*.027,.4165),ez,.004)

    # Connect the rounded outline to a real through-hole with four rings.
    def cheek(side):
        outline=[(.086,.417),(.267,.417),(.270,.420),(.270,.471),
                 (.267,.474),(.246,.474),(.217,.471),(.185,.465),
                 (.146,.455),(.113,.445),(.092,.436),(.086,.43)]
        c=V((.212,.442))
        border=[]
        for i,p in enumerate(outline):
            a=V(outline[i-1])
            b=V(p)
            d=V(outline[(i+1)%len(outline)])
            corner=min(.003,(a-b).length*.28,(d-b).length*.28)
            u=b+(a-b).normalized()*corner
            w=b+(d-b).normalized()*corner
            for t in (0,.25,.5,.75,1):border.append(u*(1-t)**2+2*t*(1-t)*b+w*t*t)
            steps=math.ceil((d-b).length/.003)
            for k in range(1,steps):
                t=k/steps
                if .0032<t*(d-b).length<(d-b).length-.0032:border.append(b.lerp(d,t))
        n=len(border)
        vs=[]
        faces=[]
        for yi,outer in ((.012,True),(.015,True),(.015,False),(.012,False)):
            for p in border:
                q=p if outer else c+(p-c).normalized()*.015
                vs.append((q.x,y+side*yi,q.y))
        for layer in range(4):
            for i in range(n):
                j=(i+1)%n
                k=(layer+1)%4
                faces.append((layer*n+i,layer*n+j,k*n+j,k*n+i))
        mesh('Handbrake • drilled side plate',vs,faces,blk,closed=True)
    for side in (-1,1):
        cheek(side)
        cy=pivot+ey*(side*.0153)
        cyl('Handbrake • thrust washer',cy,ey,.010,.0014,steel,32,.0003)
        cyl('Handbrake • nut',cy+ey*(side*.003),ey,.0073,.0055,satin,6,.00056)
        cyl('Handbrake • axle end',cy+ey*(side*.0058),ey,.004,.0012,steel,28,.00035)
    block('Handbrake • rear bridge',(.266,y,.444),(.005,.025,.054),blk,.0014)
    cyl('Handbrake • pivot',pivot,ey,.009,.038,al,40,.0008)
    cyl('Handbrake • boss',pivot,ey,.014,.023,satin,36,.001)
    block('Handbrake • alloy arm',pivot+.101*axis,(.216,.014,.024),satin,.0022,rot)
    block('Handbrake • flat black grip',pivot+.175*axis,(.104,.020,.029),boot,.0032,rot)
    # A short linkage below the flat arm and its retaining pin.
    a=pivot+.038*axis+.018*normal
    b=pivot+.117*axis+.018*normal
    rod('Handbrake • linkage',a,b,.0025,al,18)
    for p in (a,b):
        block('Handbrake • clevis',p-.004*normal,(.010,.009,.018),satin,.0013,rot)
        cyl('Handbrake • clevis pin',p,ey,.0037,.013,steel,20,.00035)
