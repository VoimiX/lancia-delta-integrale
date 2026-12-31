# Section through the lower valance, shared by its ducts, grille and chin.
# Positive X runs back towards the axle. The upper shelf is horizontal.
rake=.41
def apron(z):
    return rake*max(0,.35-z)

def cut_opening(part,tool):
    bpy.context.view_layer.update()
    cut=part.modifiers.new('Through opening','BOOLEAN')
    cut.operation='DIFFERENCE'
    cut.object=tool
    cut.solver='EXACT'
    with bpy.context.temp_override(active_object=part,object=part):
        bpy.ops.object.modifier_apply(modifier=cut.name)

def bumper_shell():
    # The upper rolled edge projects past both lamps. A second, smaller
    # roll under the indicators leads into the sloping lower air intakes.
    sections=[
        (.179,-2.004,.794),(.180,-2.010,.800),(.182,-2.014,.804),
        (.185,-2.017,.808),(.189,-2.019,.810),(.194,-2.020,.811),
        (.202,-2.020,.813),(.216,-2.020,.817),(.244,-2.020,.821),
        (.282,-2.020,.826),(.325,-2.020,.831),(.339,-2.020,.832),
        (.344,-2.0206,.833),(.348,-2.022,.834),(.352,-2.0235,.835),
        (.356,-2.024,.835),(.372,-2.024,.835),(.475,-2.024,.835),
        (.478,-2.025,.836),(.481,-2.030,.839),(.484,-2.033,.842),
        (.488,-2.035,.845),(.492,-2.0355,.846),(.496,-2.035,.846),
        (.500,-2.033,.8455),(.503,-2.030,.845),(.505,-2.026,.844),
        (.506,-2.020,.843)]
    vs=[];fs=[]
    for j,(z,x0,w) in enumerate(sections):
        dx=apron(z)
        x0+=dx
        turn=-1.942+dx
        near=[(x0,.15),(x0,.398),(x0,.568),(x0,.665),(x0,.711)]
        for a in seq(0,pi/2,24):
            near.append((turn+(x0-turn)*cos(a),.748+(w-.748)*sin(a)))
        # Match the transverse section of the stamped wing at the joint.
        # The arc ends tangent to the side. Interpolating width with a
        # Hermite curve keeps the shoulder fair right up to the shut line.
        join=front_station(-1.9)
        def panel_width(station):
            return ler(z,[(h,sy(station,h)) for h in (.179,.26,.372,.465,.482,.49,.501,.51)])
        side=panel_width(-1.9)
        slope=(panel_width(-1.894)-side)/(front_station(-1.894)-join)
        for u in seq(0,1,24)[1:]:
            x=mix(turn,join,u)
            width=mix(w,side+.0005,u*u*(3-2*u))+slope*(join-turn)*(u-1)*u*u
            near.append((x,width))
        near.extend([(join+.002,side-.0006),(front_station(-1.886),.78),(-1.76,.746),(-1.70,.703)])
        row=[(x,-y,z) for x,y in reversed(near)]+[(x,y,z) for x,y in near]
        n=len(row)
        vs.extend(row)
        if j:
            for i in range(n):
                a=(j-1)*n+i
                b=(j-1)*n+(i+1)%n
                fs.append((a,b,b+n,a+n))
    fs.extend([tuple(range(n)),tuple(range(len(vs)-n,len(vs)))])
    ob=mesh('Front • bumper',vs,fs,white,closed=True,smooth=True)
    for f in ob.data.polygons:
        if len(f.vertices)>4:f.use_smooth=False
    return ob

bumper=bumper_shell()

def front_indicator(sign):
    # Developed length, height and outward relief of the oblong lens.
    reach=.083+.0865*pi/2
    def surface(u,h,d):
        if u<.083:return V((-2.027-d,sign*(.665+u),.423+h))
        a=(u-.083)/.0865
        return V((-1.942-(.085+d)*cos(a),sign*(.748+(.088+d)*sin(a)),.423+h))
    def outline(inset):
        radius=max(.0014,.009-inset)
        pts=[]
        mid=reach/2
        a=mid-inset-radius
        b=.052-inset-radius
        for j,(i,k) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
            for t in seq(j*pi/2,(j+1)*pi/2,8):
                pts.append((mid+i*a+radius*cos(t),k*b+radius*sin(t)))
            if j%2==0:
                pts.extend((mid+u*i,k*(b+radius)) for u in seq(a,-a,76)[1:-1])
        return pts
    def bezel(name,sections,mat):
        rings=[[surface(u,h,d) for u,h in outline(inset)] for inset,d in sections]
        grid(name,range(len(rings[0])),range(len(rings)),lambda i,j:rings[j][i],mat,
             hint=V((-1,sign,0)),cycle=True)
    bezel('Signal • fitted surround',[(.003,-.012),(.0006,-.004),(0,.003),
              (.00018,.0048),(.0006,.0062),(.0014,.0072),(.0028,.0077),
              (.0047,.00765),(.0058,.0071),(.0061,.0055),(.0063,.001)],trim)
    bezel('Signal • amber bevel',[(.0058,.003),(.006,.0068),(.00625,.0078),
              (.0068,.0085),(.0078,.009),(.009,.0093)],amber)
    # A shallow cylindrical lens with molded vertical prisms, inset into its rubber seat.
    grid('Signal • amber lens',seq(.0089,reach-.0089,80),seq(-.04305,.04305,10),
         lambda u,h:surface(u,h,.0093+.0007*(1-(h/.043)**2)),amber,(-1,sign,0))
    for u in seq(.013,reach-.013,36):
        grid('Signal • flutes',seq(-pi/2,pi/2,6),[-.042,-.031,0,.031,.042],
             lambda a,h:surface(u+.0011*sin(a),h,.00924+.0007*(1-(h/.043)**2)+.00058*cos(a)),
             gold,(-1,sign,0))
