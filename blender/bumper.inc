# Continuous bumper skin, with a tighter radius just under the wing and
# wraparound lenses. The rear stations dive behind the front arches.
def bumper_shell():
    def band(label,sections,mat):
        vs=[];fs=[]
        for j,(z,x0,w,drop) in enumerate(sections):
            near=[(x0,.15),(x0,.398),(x0,.568),(x0,.665),(x0,.711)]
            for a in seq(0,pi/2,24):
                near.append((-1.967+(x0+1.967)*cos(a),.748+(w-.748)*sin(a)))
            for x in seq(-1.967,-1.899,16)[1:]:
                t=(x+1.967)/.068
                # Fade into the existing fender surface over the side return.
                out=sy(x,min(z,.51))-.00015-drop
                width=mix(w,out,t*t*(3-2*t))
                # Keep the tip of the bumper tucked under the wing seal.
                width+=.0044*clamp((z-.48)/.02)*(16*t*t*(1-t)**2)
                near.append((x,width))
            near.extend([(-1.886,.780-drop),(-1.82,.746-drop),(-1.727,.703-drop)])
            row=[(x,-y,z) for x,y in reversed(near)]+[(x,y,z) for x,y in near]
            n=len(row)
            vs.extend(row)
            if j:
                for i in range(n):
                    a=(j-1)*n+i
                    b=(j-1)*n+(i+1)%n
                    fs.append((a,b,b+n,a+n))
        fs.extend([tuple(range(n)),tuple(range(len(vs)-n,len(vs)))])
        b=mesh(label,vs,fs,mat,closed=True,smooth=True)
        for f in b.data.polygons:
            if len(f.vertices)>4:f.use_smooth=False
        return b
    main=band('Front • bumper',[
        (.194,-2.015,.802,.018),(.195,-2.025,.813,.012),
        (.197,-2.032,.820,.008),(.201,-2.038,.825,.004),
        (.206,-2.042,.829,.002),(.212,-2.044,.831,0),
        (.219,-2.045,.832,0),(.246,-2.045,.832,0),
        (.326,-2.045,.832,0),(.357,-2.047,.833,0),
        (.366,-2.048,.834,0),(.371,-2.049,.835,0),
        (.475,-2.049,.835,0),(.48,-2.050,.838,0),
        (.486,-2.051,.844,0),(.492,-2.0517,.846,0),
        (.498,-2.0516,.846,0),(.501,-2.051,.845,0),
        (.5035,-2.0498,.844,0),(.505,-2.048,.842,0),
        (.5058,-2.046,.840,0),(.506,-2.044,.838,0),
        (.506,-2.038,.832,.003)],white)
    return main

bumper=bumper_shell()

def front_indicator(sign):
    # Developed length, height and outward relief of the oblong lens.
    reach=.083+.0865*pi/2
    def surface(u,h,d):
        if u<.083:return V((-2.052-d,sign*(.665+u),.423+h))
        a=(u-.083)/.0865
        return V((-1.967-(.085+d)*cos(a),sign*(.748+(.088+d)*sin(a)),.423+h))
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
