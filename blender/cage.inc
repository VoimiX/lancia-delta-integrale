# Abarth Group A cage. FIA A-5448, extension 07/07 VO, pp. 131-133.
# The shared model uses metres. Locations are fitted to this bodyshell.
def build_cage():
    def finish(name,color,roughness,metal=0):
        return bpy.data.materials.get(name) or material(name,color,roughness,metal)
    alloy=finish('Cage • satin silver','b1b5b9',.395,.52)
    edging=finish('Cage • seams','8a8e93',.46,.46)
    foam=finish('Cage • foam','505158',.81)
    bands=finish('Cage • tape','c4c0aa',.61)
    n=32
    angles=seq(0,2*pi,n)[:-1]

    def skin(name,sections,mat=alloy):
        # Capped rings, with flat end faces and smooth sides.
        verts=[p for section in sections for p in section]
        faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)
               for i in range(len(sections)-1) for j in range(n)]
        faces.extend([tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))])
        obj=mesh('Cage • '+name,verts,faces,mat,smooth=True)
        for i in (-1,-2):obj.data.polygons[i].use_smooth=False
        return obj

    def tube(name,path,r=.020,start=None,end=None,bend=.061):
        # Roll a continuous section through each bend. A coped end meets the
        # cylindrical surface of its parent at every point around the rim.
        points=[V(p) for p in path]
        samples=[(points[0],(points[1]-points[0]).normalized())]
        for a,b,c in zip(points,points[1:],points[2:]):
            inc=(b-a).normalized()
            out=(c-b).normalized()
            theta=inc.angle(out)
            t=min(bend*math.tan(theta*.5),(b-a).length*.42,(c-b).length*.42)
            axis=inc.cross(out).normalized()
            center=b-t*inc+axis.cross(inc)*t/math.tan(theta*.5)
            arm=b-t*inc-center
            for ang in seq(0,theta,max(5,math.ceil(theta*12))):
                rot=Matrix.Rotation(ang,3,axis)
                samples.append((center+rot@arm,rot@inc))
        samples.append((points[-1],(points[-1]-points[-2]).normalized()))
        sections=[]
        for i,(p,w) in enumerate(samples):
            if not i:u=basis(w)[0]
            v=w.cross(u).normalized()
            u=v.cross(w)
            offsets=[(u*cos(a)+v*sin(a))*r for a in angles]
            host=start if not i else end if i==len(samples)-1 else None
            if host:
                direction,rad=host
                axis=V(direction).normalized()
                inside=w if not i else -w
                perp=inside-axis*inside.dot(axis)
                def meet(lateral):
                    q=lateral-axis*lateral.dot(axis)
                    b=q.dot(perp)
                    disc=b*b+perp.length_squared*(rad*rad-q.length_squared)
                    assert disc>-.00000001 and perp.length_squared>.001
                    return p+lateral+inside*((sqrt(max(disc,0))-b)/perp.length_squared)
                rim=[meet(q) for q in offsets]
                line('Cage • weld',[x+inside*.00035 for x in rim],.00145,edging,8,True)
                sections.append([x-inside*.0012 for x in rim])
            else:
                sections.append([p+q for q in offsets])
        skin(name,sections)

    def pressing(name,center,profiles):
        # Blend a wide stamped foot into a round socket. Its lower flange
        # intersects the floor and its neck wraps the upright.
        sections=[]
        for z,rx,ry,power in profiles:
            def exponent(t):return math.copysign(abs(t)**power,t)
            sections.append([V(center)+V((rx*exponent(cos(a)),ry*exponent(sin(a)),z)) for a in angles])
        skin(name,sections)
        line('Cage • flange weld',sections[1],.00155,edging,8,True)

    def shoe(x,y):
        pressing('Flared floor mount',(x,y,.2915),[
            (-.004,.068,.052,.39),(.0016,.068,.052,.39),(.004,.067,.051,.39),
            (.005,.061,.046,.40),(.008,.058,.044,.42),(.014,.056,.043,.46),
            (.045,.048,.038,.52),(.068,.036,.030,.67),(.081,.025,.024,.88),
            (.086,.022,.022,1),(.09,.021,.021,1),(.091,.018,.018,1)])
        ring('Cage • foot seam',(x,y,.382),ez,.0203,.0013,edging,40,8)

    # The upper door tube clears the door pulls. The V lands at the inner sill.
    front,rear,half,height=-.679,.478,.623,.511
    crown=1.285
    roof=.495
    post=(ez,.020)
    rail=(ex,.020)
    cross=(ey,.020)
    hoop=[(rear,-half,.368),(rear,-half,.891),(rear,-.554,crown),
          (rear,.554,crown),(rear,half,.891),(rear,half,.368)]
    tube('Main hoop',hoop,bend=.055)
    tube('Windscreen header',[(-.077,-roof,crown),(-.077,roof,crown)],start=rail,end=rail)
    for s in (-1,1):
        y=s*half
        for x in (front,rear):shoe(x,y)
        elbow=V((front,y,.854))
        top=V((-.14,s*roof,crown))
        tube('Continuous front leg',[(front,y,.368),elbow,top,(rear,s*roof,crown)],end=cross,bend=.069)
        # Grey protective sleeve and the two pale bindings visible through the screen.
        axis=(top-elbow).normalized()
        c=elbow.lerp(top,.503)
        cyl('Cage • foam sleeve',c,axis,.026,.495,foam,40,.0023)
        for t in (-.215,.215):
            cyl('Cage • binding',c+t*axis,axis,.0268,.0068,bands,40,.0006)

        tube('Door rail',[(front,y,height),(rear,y,height)],start=post,end=post)
        landing=-.114
        pressing('Sill reinforcement',(landing,y,.2915),[
            (-.003,.072,.044,.27),(.0015,.072,.044,.27),(.004,.069,.043,.31),
            (.006,.063,.041,.33),(.020,.053,.035,.43),(.027,.049,.033,.49),
            (.029,.046,.032,.5)])
        tube('Lower door V',[(front+.023,y,height),(landing,y,.327),
                             (rear-.023,y,height)],.015,start=rail,end=rail,bend=.051)

        # The forward pair meets the bulkhead and the front wheelhouse.
        tip=(-1.082,s*.539,.711)
        tube('Front tower tie',[(front,y,.782),tip],.015,start=post)
        tube('Lower scuttle tie',[(front,y,height),tip],.015,start=post)

        # Closed rear truss around the wheel tub, with a landing pad on the dome.
        turret=(1.174,s*.513,.754)
        pressing('Rear wheel tub mount',(1.174,s*.513,.6525),[
            (-.012,.108,.073,.64),(.001,.106,.073,.65),(.007,.101,.070,.69),
            (.012,.093,.067,.78),(.081,.081,.065,.91),(.096,.074,.061,.94),
            (.101,.070,.056,.95),(.103,.058,.048,.96)])
        tube('Rear stay',[(rear,s*.446,crown),turret],start=cross)
        tube('Rear lower rail',[(rear,y,height),(.848,s*.598,.574),turret],start=post,bend=.093)
        tube('Rear sill tie',[(rear,y,.376),(.819,s*.6,.561)],.015,start=post)
        # Triangles above and directly behind each seat, from the 07/07 VO diagram.
        tube('Side diagonal',[(.213,s*roof,crown),(rear,y,.546)],.015,start=rail,end=post)
        tube('Roof brace',[(-.077,.033*s,crown),(rear,.390*s,crown)],.015,start=cross,end=cross)
        tube('Roof corner',[(.088,s*roof,crown),(rear,s*.271,crown)],.015,start=rail,end=cross)

    # One uninterrupted diagonal and two shaped ends make a welded X.
    lo,hi=.128,.432
    low=.318
    joint=(rear,0,mix(low,crown,lo/(lo+hi)))
    axis=(0,lo+hi,crown-low)
    for s in (-1,1):
        block('Cage • diagonal foot',(rear,s*lo,.300),(.079,.094,.018),alloy,.004)
        block('Cage • heel gusset',(rear,s*lo,.313),(.055,.058,.022),alloy,.005)
    tube('Back diagonal',[(rear,-lo,low),(rear,hi,crown)],.015,end=cross)
    tube('Back diagonal upper',[joint,(rear,-hi,crown)],.015,start=(axis,.015),end=cross)
    tube('Back diagonal lower',[(rear,lo,low),joint],.015,end=(axis,.015))

def harness_return(slide,y):
    # Once the unconnected rear crossbar is gone the shoulder straps need an
    # actual return to the raised rear floor, clear of the main X and spare.
    a=V((.042+slide,y,.939))
    b=V((.794,y,.604))
    d=b-a
    angle=atan2(-d.z,d.x)
    block('Harness • tail',(a+b)*.5,(d.length,.049,.008),belt,.0038,(0,angle,0))
    block('Harness • rear anchor',(.820,y,.598),(.011,.082,.060),steel,.004)
    for k in (-1,1):
        block('Harness • ear',(.806,y+k*.030,.604),(.040,.006,.023),al,.003)
    cyl('Harness • pin',b,ey,.0075,.073,steel,28,.0006)
    cyl('Harness • loop',b,ey,.010,.050,belt,32,.001)
