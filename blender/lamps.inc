spec=material('Headlamps • silvered reflector','e5e9ec',.083,.99)
iris=material('Headlamps • projector lens','142632',.062,.52,coat=.88)
rim=material('Headlamps • pressed bezel','aab1b7',.18,.95)
bulb=material('Headlamps • bulb shield','737b85',.135,.91)
ridges=material('Headlamps • prismatic ribs','b6cbda',.137,.77,alpha=.52,coat=.64)
cover=material('Headlamps • convex crystal','344553',.04,.21,alpha=.215,coat=1)
edge=material('Headlamps • glass edge','8fa6ad',.078,.46,alpha=.79,coat=1)
for m in [cover,edge,iris,ridges]:
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Coat Roughness'].default_value=.042
    bs.inputs['IOR'].default_value=1.52
    bs.inputs['Specular IOR Level'].default_value=.96
def lamp(n,x,y,z,r,aux=False):
    p=V((-2.056,y,z))
    def C(k):return p-k*r*ex
    def pos(t,a,w):return C(w)+r*t*(ey*cos(a)+ez*sin(a))
    spin('Hollow surround',p,-ex,[(1.038*r,-.38*r),(1.059*r,-.197*r),(1.047*r,-.074*r),(1.014*r,-.016*r),(.956*r,.009*r),(.89*r,-.024*r),(.89*r,-.239*r)],trim,96)
    ring('Lamp • seal',C(.003),-ex,.983*r,.036*r,trim,96,12)
    ring('Lamp • bezel',C(.012),-ex,.941*r,.029*r,rim,96,12)
    ring('Lamp • rolled lip',C(.033),-ex,.924*r,.012*r,spec,96,10)
    ring('Lamp • inner ring',C(-.039),-ex,.87*r,.029*r,spec,96,12)
    # The silver bowl stays clear of the black backing at x = -2.0345 m.
    def bowl(t):return -.233+.237*t*t
    rings=seq(.91,.093,14)
    spin('Reflector bowl',p,-ex,[(t*r,r*bowl(t)) for t in rings],spec,56,False)
    for k in range(36):
        a=k*pi/18
        line('Pressed radial facets',[pos(t,a,bowl(t)+.003) for t in rings[:8]],.00039,rim,5)
    if abs(y)>.6:
        cyl('Ellipsoid • barrel',C(-.071),ex,.514*r,.013,trim,64)
        ring('Ellipsoid • mount',C(-.012),ex,.512*r,.042*r,steel,72,12)
        ring('Ellipsoid • chrome',C(.022),ex,.48*r,.022*r,spec,80)
        spin('Projector glass',p,-ex,[(u*r,(.169-.69*u*u)*r) for u in seq(.47,.0001,30)],iris,88)
    else:
        cyl('Bulb holder',C(-.162),ex,.227*r,.008,steel,48,.003)
        cyl('Bulb stem',C(-.08),ex,.077*r,.015,chrome,24,.003)
        spin('Bulb shield',p,-ex,[(u*r,r*(.038-2.05*u*u)) for u in seq(.167,.0001,9)],bulb,48)
        rod('Bulb bracket',C(-.035)-ez*.83*r,C(.025),.0014,chrome,10)
    # Spherical cap, 19.5/22 mm rise from the perimeter, rolled thick edge.
    rad=.905*r
    sag=.022 if abs(y)>.6 else .0195
    R=(rad**2+sag**2)/(2*sag)
    def depth(t):return .0045+sag-R+sqrt(max(0,R**2-(r*t)**2))
    ring('Crystal edge',C(.051),-ex,.898*r,.022*r,edge,96,12)
    ring('Crystal bead',C(.076),-ex,.878*r,.007*r,ridges,96,10)
    # Prism relief is on the *inside* of the glass, to keep the outer highlight continuous.
    for i in range(-20,21):
        v=i*.042
        h=sqrt(.868**2-v*v)
        if abs(y)<.6 and i%2:continue
        hi=h if abs(y)<.6 or abs(v)>.57 else -sqrt(.57**2-v*v)
        lo=-h
        if hi<=lo:continue
        line('Fluted glass',[p-ex*(depth(sqrt(u*u+v*v))-.0037)+r*(v*ey+u*ez) for u in seq(lo,hi,13)],.00073 if abs(y)>.6 else .00049,ridges,7)
    for k in [-.586,.587]:
        line('Horizontal prism',[p-ex*(depth(sqrt(t*t+k*k))-.0032)+r*(ey*t+ez*k) for t in seq(-.65,.65,26)],.00047,ridges,7)
    spin('Crown glass',p,-ex,[(r*t,depth(t)) for t in seq(.905,.00001,38)],cover,112)
