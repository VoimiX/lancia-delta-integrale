# Regenerate the skin and its folded front hem under the existing hinge.
# Keep the latch, louvres and braces in the same car coordinates.
use('Bonnet')
for ob in list(collection.objects):
    if ob.type=='MESH':bpy.data.objects.remove(ob,do_unlink=True)
track=[x for x in hx if x<=-.835]
ys=seq(-.588,.588,112)
sections={y:hem(y) for y in ys}
outer,inner=sections[ys[0]]
def outside_point(i,y):return sections[y][0][i]
def inside_point(i,y):return sections[y][1][i]
def paint_position(i,y):
    # Keep the original stripes and labels on top of the stamping.
    x=outside_point(i,y)[0]
    return buv(max(x,-2.047),y)
grid('Bonnet • exterior',range(len(outer)),ys,outside_point,tex['bonnet'],ez,paint_position)
grid('Bonnet • backing',range(len(inner)),ys,inside_point,matte,-ez)
grid('Bonnet • rear edge',ys,[0,.013],lambda y,t:(-.835,y,hoodZ(-.835,y)-t),white,ex)
for s in sides:
    y=ys[0] if s<0 else ys[-1]
    a,b=sections[y]
    # The end of the hem has a rounded nose and a ruled side flange.
    vs=a+b
    na=len(a)
    faces=[tuple(range(21))]
    for j in range(len(b)-1):
        faces.append((20+j,21+j,na+1+j,na+j if j else 0))
    mesh('Bonnet • folded side',vs,faces,trim,hint=ey*s)
    exec('if True:\n'+source(src,'    for y in [.558,.38]:','for x in [-1.917,'))
exec(source(src,'for x in [-1.917,',"line('Leading edge'"))
exec(source(src,"block('Bonnet latch'","group('06"))
merge_parts()
sc.frame_set(1)
bpy.context.view_layer.update()


# A narrow compression seal on the radiator carrier occludes the engine
# when the eye is level with the reveal. Sample the underside of the actual
# panel at each station. The rubber strip stays on the car when raised.
use(nose)
seal_profile=[(-.008,-.009),(-.008,-.004),(-.007,-.002),(-.005,-.0006),
              (-.003,0),(.003,0),(.005,-.0006),(.007,-.002),(.008,-.004),(.008,-.009)]
seal_vs=[];seal_fs=[]
width=len(seal_profile)
for j,y in enumerate(ys):
    inner_curve=[(x,z) for x,q,z in sections[y][1]]
    for i,(dx,dz) in enumerate(seal_profile):
        x=-1.999+dx
        t=ler(x,inner_curve)
        z=.745 if dz==-.009 else t+dz+.00007
        seal_vs.append((x,y,z))
        if j:
            a=(j-1)*width+i
            b=(j-1)*width+(i+1)%width
            seal_fs.append((a,b,b+width,a+width))
seal_fs.extend([tuple(range(width)),tuple(range(len(seal_vs)-width,len(seal_vs)))])
mesh('Upper radiator carrier • seal',seal_vs,seal_fs,trim,smooth=True,closed=True)
