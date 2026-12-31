# Continuous return around the headlights. The hood and wing use the same
# leading-edge section. One loft joins both the upper and the side panels.
def front_wing(sign):
    use(nose)
    join=-1.9
    seam=.593
    lead=hem(.588)[0]
    stations=[(x,z) for x,y,z in lead if x<=join+1e-7]
    top=20
    start,h0=stations[top]
    assert abs(start+2.029)<1e-6 and abs(stations[-1][0]-join)<1e-6
    width=sy(join,shoulder(join))
    # Traverse the top from the hood out, then roll down the lamp aperture.
    lip=[];back=[];slope=[]
    for u in seq(0,1,16):
        start_y=mix(seam,.747,u)
        end_y=mix(seam,width,u)
        lip.append(V((start_y,h0-.00032-.0057*u**1.25)))
        back.append(V((end_y,hoodZ(join,end_y))))
        def rim_section(x):
            y=mix(seam,sy(x,shoulder(x)),u)
            return V((y,hoodZ(x,y)))
        slope.append((rim_section(join+.001)-rim_section(join))/.001)
    edge=len(lip)-1
    # Match the existing side-panel mesh at every station, including the
    # belt line and the start of the flared front arch.
    depths=[.002,.005,.009,.016,.023,.031,.041,.051,.062,.075,.085,.099,.107,.116,.128,.14,.162]
    arc=[(.7520,.7550),(.7566,.7529),(.7604,.7495),(.7630,.7453),
         (.7646,.7405),(.7664,.732),(.7684,.722),(.7703,.712),
         (.7723,.701),(.7746,.688),(.7762,.678),(.7786,.664),
         (.7799,.656),(.7814,.647),(.7834,.635),(.7854,.623),(.7890,.601)]
    shoulder_z=shoulder(join)
    for k,(a,b) in enumerate(arc+[(.7918,.565),(.795,.51)]):
        depth=depths[k] if k<len(arc) else None
        def body_section(x):
            z=round(shoulder(x)-depth,6) if depth else [.57,.51][k-len(arc)]
            return V((sy(x,z),z))
        lip.append(V((a,b)))
        back.append(body_section(join))
        slope.append((body_section(join+.001)-body_section(join))/.001)
        if k==14: # short horizontal station at the existing 631 mm crease
            lip.append(V((.78537,.62317)))
            back.append(V((sy(join,.631),.631)))
            slope.append(V(((sy(join+.001,.631)-sy(join,.631))/.001,0)))
    # Outward normal in the y,z section, parallel to the paint as it curls.
    def direction(i):
        d=(lip[min(i+1,len(lip)-1)]-lip[max(0,i-1)]).normalized()
        return V((-d.y,d.x)) if i else V((0,1))
    normals=[direction(i) for i in range(len(lip))]
    span=join-start
    def surface(j,i):
        x,h=stations[j]
        p=lip[i]
        n=normals[i]
        if j<=top:
            q=p+n*(h-h0)
        else:
            t=(x-start)/span
            v=1-t
            # The inner edge tracks the moving hood to within 0.4 mm.
            q=p*(v*v*(1+2*t))+back[i]*(t*t*(1+2*v))-slope[i]*(span*t*t*v)
            q+=n*(.111*span*t*v*v)
            if i>edge:
                k=clamp((.69-p.y)/.18)
                q.x+=.0112*(16*t*t*v*v)*(k*k*(3-2*k))
            if i<=edge:
                target=h-.00032
                interpolated=lip[0].y*v*v*(1+2*t)+back[0].y*t*t*(1+2*v)+span*t*v*(.111*v-slope[0].y*t)
                q.y+=(target-interpolated)*(1-i/edge)*min(1,8*v)
        return (x,sign*q.x,q.y)
    # Share vertices through the wrap, splitting UVs only at the atlas edge.
    n=len(lip)
    vs=[surface(j,i) for j in range(len(stations)) for i in range(n)]
    fs=[];materials=[]
    for j in range(len(stations)-1):
        for i in range(n-1):
            a=n*j+i
            face=(a,a+n,a+n+1,a+1)
            fs.append(face if sign>0 else face[::-1])
            materials.append(int(i>=edge))
    wing=mesh('Wing • rolled lamp opening',vs,fs,tex['bonnet'],smooth=True)
    me=wing.data
    me.materials.append(tex['left' if sign<0 else 'right'])
    uv=me.uv_layers.new(name='Martini')
    for f,m in zip(me.polygons,materials):
        f.material_index=m
        for k in f.loop_indices:
            x,y,z=vs[me.loops[k].vertex_index]
            uv.data[k].uv=suv(x,z,sign) if m else buv(x,y)
    me.update()
    # Inturned flange and black shadow line under the opening panel.
    def header(i,h):
        y,z=lip[i]-normals[i]*.008
        return (front_station(-2.038+h),sign*y,z)
    grid('Wing • hem return',range(n),[0,.012],header,trim,smooth=False)
    grid('Wing • closing flange',range(len(stations)),[0,1],
         lambda j,v:(front_station(stations[j][0]),sign*seam,stations[j][1]-.00032-v*(.045 if j>top else .001)),
         trim,-sign*ey,smooth=False)
    grid('Wing • recessed joint',range(len(stations)),[.588,seam],
         lambda j,y:(front_station(stations[j][0]+max(0,(top-j)/top)*.003),sign*y,stations[j][1]-.0072),trim,ez)
    grid('Wing • lower return',range(len(stations)),[0,1],
         lambda j,v:(front_station(stations[j][0]),mix(surface(j,n-1)[1],sign*.748,v),.51),trim,-ez)
    # A thin rubber seat follows the actual wing return rather than an
    # independent bumper radius, even along the flared section.
    run=[(-2.0335,y) for y in [0,.38,.72,.765,.781]]
    for t in seq(0,pi/2,10)[1:]:
        run.append((-2.029-.0045*cos(t),.781+.0117*sin(t)))
    run.extend((x,abs(y)-.0023) for x,y,z in
               [surface(j,n-1) for j in range(top+1,len(stations))])
    cross=[(.505,-.003),(.5056,-.00095),(.5063,-.0004),(.507,0),
           (.5089,0),(.5097,-.00016),(.5103,-.0007),(.5112,-.003),(.5116,-.0048)]
    def seat(j,k):
        x,y=run[j]
        z,offset=cross[k]
        if k>=6:
            z+=.005*clamp((.792-y)/.009)*(k-5)*.5
        a=V(run[max(0,j-1)])
        b=V(run[min(len(run)-1,j+1)])
        tangent=(b-a).normalized()
        return (front_station(x-tangent.y*offset),sign*(y+tangent.x*offset),z)
    grid('Front • bumper seal',range(len(run)),range(len(cross)),seat,gap,(-1,sign,0))
    # The outer edge of the mask echoes the wing instead of projecting
    # through its corners. Build a single-piece, rounded pressed frame.
    def mask(name,relief,front,rear,mat,radius):
        contour=[(.364,.513),(.364,.746),(.415,.750),(.525,.751)]
        rim=[v-k*relief for v,k in zip(lip,normals)]
        usepoints=[0,5,10,14,16,17,18,19,20,21,22,23,24,26,28,30,31,34,35]
        contour.extend(tuple(rim[i]) for i in usepoints)
        contour.append((rim[-1].x,.513))
        size=len(contour)
        points=[(x,sign*y,z) for x in [front,rear] for y,z in contour]
        faces=[tuple(range(size)),tuple(range(size,2*size))]
        for i in range(size):
            k=(i+1)%size
            faces.append((i,k,k+size,i+size))
        obj=mesh(name,points,faces,mat,closed=True)
        mod=obj.modifiers.new('Mask rolled edge','BEVEL')
        mod.width=radius;mod.segments=5;mod.limit_method='ANGLE';mod.angle_limit=.55
        mod.harden_normals=True
        with bpy.context.temp_override(active_object=obj,object=obj):
            bpy.ops.object.modifier_apply(modifier=mod.name)
        # Cut after rounding the perimeter. The rubber rings cover
        # the bore edges, so a second set of fillets here is redundant.
        # Let the reflector bowl widen behind the fascia into the gasket.
        for centre,r in lamp_centres:
            radius=r*(1.033 if mat==trim else .992)
            tool=cyl('Lamp aperture',(-1.94,sign*centre,.629),ex,radius,.112,trim,96)
            cut_opening(obj,tool)
            bpy.data.objects.remove(tool,do_unlink=True)
    mask('Lamp • recessed gasket',.0067,-1.950,-1.930,trim,.0011)
    mask('Headlight trim',.0115,-1.9585,-1.950,blk,.0016)

for s in sides:front_wing(s)
