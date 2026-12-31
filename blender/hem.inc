# One longitudinal profile for the bonnet, wings and sealing strips.
# The shallow return becomes tangent to the body ahead of the wheel arch.
def front_station(x):
    t=clamp((-1.65-x)/.31)
    return x+.076*t*t*(3-2*t)

def fit_front_panel(ob):
    world=ob.matrix_world
    local=world.inverted()
    for v in ob.data.vertices:
        p=world@v.co
        if p.x< -1.65:
            p.x=front_station(p.x)
            v.co=local@p
    ob.data.update()

lamp_centres=((.497,.076),(.674,.083))

buv=lambda x,y:((.9-y)/1.8,(x+2.05)/1.35)
track=[x for x in hx if x<=-.835]
ys=seq(-.588,.588,112)
def bezier3(a,b,c,d,t):
    v=1-t
    return tuple(v**3*j+3*v*v*t*k+3*v*t*t*l+t**3*m for j,k,l,m in zip(a,b,c,d))
def hem(y):
    f=(y/.588)**2
    x=-2.049+.008*f
    z=.7565-.0025*f
    # The outer skin wraps around onto the inner panel. A low crown clears
    # the fixed grille over the full width including its two rolled corners.
    h=.771-.009*f
    lower=[(x+.003-.003*sin(t),z+.003-.003*cos(t)) for t in seq(0,pi/2,7)]
    upper=[bezier3((x,z+.003),(x,h-.002),(x+.003,h-.001),(x+.012,h),t)
           for t in seq(0,1,13)[1:]]
    p=(-1.945,hoodZ(-1.945,y))
    slope=(hoodZ(-1.944,y)-p[1])/.001
    crown=[bezier3(upper[-1],(x+.043,h+.00345),(p[0]-.031,p[1]-.031*slope),p,t)
           for t in seq(0,1,19)[1:]]
    top=lower+upper+crown
    top.extend((q,hoodZ(q,y)) for q in track if q>p[0])
    inside=[bezier3(lower[0],(x+.038,z),(p[0]-.033,p[1]-.013-.033*slope),(p[0],p[1]-.013),t)
            for t in seq(0,1,19)]
    inside.extend((q,hoodZ(q,y)-.013) for q in track if q>p[0])
    return [[(a,y,b) for a,b in curve] for curve in (top,inside)]
