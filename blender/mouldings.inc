# Preserve hinge pivots and actions, replace only their attached meshes.
glass=bpy.data.materials['Smoked laminated glass']
for name in [glazing,*doors.values()]:
    use(name)
    for o in list(collection.objects):
        if o.type=='MESH':bpy.data.objects.remove(o,do_unlink=True)
def sideDecal(s):return tex['left' if s==-1 else 'right']
for s in sides:
    use(doors[s])
    exec('if True:\n'+source(src,'    dx=seq(-.755','    use(body)\n    cyl(').replace('for x in [.011,.871]','for x in [.011]'))
use(glazing)
# Share exactly the same boundary samples between each pillar, screen and roof.
exec(source(src,'def front(t)','def winEdge(').replace('    ts=seq(a,b,20)',"""    ts=seq(a,b,20)
    if n in ('A-post','C-post • Martini'):
        lead=.082 if n=='A-post' else .131
        ts=seq(0,lead,12)[:-1]+seq(lead,.926,12)[:-1]+seq(.926,1,12)"""))
# Same spline for glass, recess and daylight opening. Trim offset is measured
# across the glazing surface, so it remains flush even on raked pillars.
def glazing_path(fn,cornerU,cornerV,jambs=None):
    # Rounded parametric corners, with uninterrupted moulding through each bend.
    def transition(u):
        # Join the straight post to the sloping frame with matching tangents.
        a=V(jambs[u])
        b=a+.028*ez
        d=V(fn(u,cornerV))
        c=d-.034*(V(fn(u,cornerV+.001))-d).normalized()
        return [a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3
                for t in seq(0,1,18)]
    result=transition(1)[:-1] if jambs else []
    q=[(0,0),(1,0),(1,1),(0,1)]
    if jambs:
        result.extend(fn(1,t) for t in seq(cornerV,1-cornerV,52)[:-1])
    for i in range(2 if jambs else 0,4):
        x,y=q[i];u,v=q[(i+1)%4]
        p=lambda a,b:V((x+(a-x)*cornerU,y+(b-y)*cornerV))
        a=p(*q[i-1]);b=p(u,v);c=V((x,y))
        for t in seq(0,1,16)[:-1]:
            result.append(fn(*(a*(1-t)**2+c*(2*t*(1-t))+b*t*t)))
        e=V((u+(x-u)*cornerU,v+(y-v)*cornerV))
        for t in seq(0,1,52)[:-1]:result.append(fn(*b.lerp(e,t)))
    if jambs:result.extend(reversed(transition(0)))
    return result
def mould(n,path,normal,section,m,loop=True):
    points=list(map(V,path));vs=[];faces=[]
    length=len(points);steps=len(section)
    for i,p in enumerate(points):
        b=points[i-1] if i or loop else p
        a=points[(i+1)%length] if i+1<length or loop else p
        T=((a-p).normalized()+(p-b).normalized()).normalized()
        S=T.cross(normal).normalized()
        N=S.cross(T).normalized()
        for x,z in section:vs.append(p+x*S+z*N)
        if i+1<length or loop:
            for j in range(steps):
                k=(j+1)%steps;h=(i+1)%length
                faces.append((i*steps+j,h*steps+j,h*steps+k,i*steps+k))
    if not loop:
        faces.extend([tuple(reversed(range(steps))),tuple(range((length-1)*steps,length*steps))])
    out=mesh(n,vs,faces,m,smooth=True,closed=True)
    if not loop:
        for f in out.data.polygons:
            if len(f.vertices)>4:f.use_smooth=False
    return out
# Rounded, flat-backed weatherstripping. Width, channel and lip are one piece.
def section(w,h,d):
    return [(x*w,y*(h if y>=0 else d)) for x,y in [
        (-.96,-.88),(-1,-.54),(-1,.11),(-.94,.45),(-.74,.81),(-.59,.91),
        (-.40,.92),(-.34,.66),(-.22,.66),(-.14,.94),(.54,1),(.72,.93),
        (.88,.73),(.99,.31),(1,-.56),(.94,-.91),(.79,-1),(-.80,-1)]]
for s in sides:
    F=lambda t:front(t)+.078
    A=lambda t:.067+.088*t
    B=lambda t:A(t)+.083
    C=lambda t:1.034-.241*t
    D=lambda t:1.286-.302*t
    use(glazing)
    sidePatch('A-post',s,front,F,0,1,white)
    sidePatch('B-post',s,A,B,0,1,blk)
    sidePatch('C-post • Martini',s,D,back,0,1,sideDecal(s),paint=True)
    for L,U in [(F,A),(B,D)]:
        use(doors[s] if L is F else glazing)
        sidePatch('Door • glass',s,L,U,.049,.935,glass,-.003)
        sidePatch('Waist moulding',s,L,U,0,.049,blk)
        sidePatch('Drip moulding',s,L,U,.935,.988,blk)
        path=glazing_path(lambda u,v:ws(mix(L(.049+v*.886),U(.049+v*.886),u),.049+v*.886,s,.001),.069 if L==F else .044,.097)
        mould('One-piece window frame',path,V((0,s,.28)),section(.012,.006,.014),trim)
    mould('Quarter light divider',[ws(C(t),t,s,.001) for t in seq(.043,.941,32)],V((0,s,.29)),section(.012,.006,.006),blk,False)
    use(doors[s])
    sidePatch('Front frame',s,lambda t:F(t)-.012,F,0,.97,blk,.001)
    sidePatch('Rear frame',s,A,lambda t:A(t)+.038,0,.984,blk,.001)
    # Continuous door perimeter. Set its upper face below the fixed rain rail.
    path=glazing_path(lambda u,v:ws(mix(F(.012+v*.948)-.002,A(.012+v*.948)+.019,u),.012+v*.948,s,-.009),.105,.084)
    mould('Door sash',path,V((0,s,.29)),section(.014,.011,.014),blk)
    # A folded upper hem hides the edge of the outer sheet with the door swung out.
    edging=glazing_path(lambda u,v:ws(mix(F(.012+v*.964),A(.012+v*.964)+.019,u),.012+v*.964,s,-.006),.09,.072)
    mould('Sash return',edging,V((0,s,.28)),section(.006,.006,.014),blk)
    use(glazing)
    # Only the moving sash has a beltline. Both fixed returns turn into
    # their respective jambs, leaving the full doorway clear when open.
    seals=((-.760,s*.710,.827),(.116,s*.710,.827))
    posts=((-.771,s*.716,.826),(.134,s*.716,.826))
    path=glazing_path(lambda u,v:ws(mix(F(.011+v*.956)-.023,A(.011+v*.956)+.057,u),.011+v*.956,s,-.022),.106,.102,seals)
    reveal=glazing_path(lambda u,v:ws(mix(F(.012+v*.968)-.028,A(.012+v*.968)+.063,u),.012+v*.968,s,-.012),.12,.09,posts)
    mould('Pillar • pressed return',reveal,V((0,s,.29)),section(.012,.008,.024),white,False)
    mould('Jamb weatherstrip',path,V((0,s,.3)),section(.011,.013,.012),trim,False)
    sidePatch('A-pillar shadow line',s,lambda t:F(t)-.016,F,.003,1,gap,-.002)
    sidePatch('B-pillar cut',s,lambda t:A(t)+.039,lambda t:A(t)+.045,0,1,gap,.001)
    # One low folded rain channel runs from the scuttle, around both bends
    # and down the hatch pillar. No end caps or intersecting rods at the roof.
    front_trim=lambda t:V(ws(F(t)-.019,t,s,.0014))
    rear_trim=lambda t:V(ws(back(t)-.049,t,s,.0014))
    def turn(start,corner,end):
        return [(1-v)**2*start+2*v*(1-v)*corner+v*v*end for v in seq(0,1,28)[1:-1]]
    rail=lambda x:V((x,s*.6144,1.312))
    A0=front_trim(.907)
    B0=rear_trim(.901)
    path=[front_trim(t) for t in seq(.002,.907,72)]
    path+=turn(A0,front_trim(1),rail(-.06))
    path+=[rail(x) for x in seq(-.06,.964,68)]
    path+=turn(rail(.964),rear_trim(1),B0)
    path+=[rear_trim(t) for t in seq(.901,.003,72)]
    flange=[(x*.008*s,y*.005) for x,y in [
        (-.88,-1.3),(-1,-.9),(-1,.03),(-.89,.43),(-.7,.58),
        (.13,.58),(.25,.39),(.41,.39),(.52,.7),(.75,.74),(.94,.57),
        (1,.2),(1,-.93),(.9,-1.3)]]
    mould('Rain channel • pillar to pillar',path,V((0,s,.28)),flange,trim,False)
srcGlass=source(src,'def screen(','def roofPt(')
srcGlass=srcGlass.replace("        line('Glass seal',[screen(f,t,s*w,.002) for t in seq(a,.926,26)],.013,blk)","")
srcGlass=srcGlass.replace("    for t in [a,.926]:\n        line('Glass seal',[screen(f,t,u,.002) for u in seq(-w,w,38)],.012,blk)","""    belt=glazing_path(lambda p,q:screen(f,mix(a,.926,q),w*(2*p-1),.0008),.032,.063)
    mould('Windshield seal' if f<0 else 'Tailgate seal',belt,V((f,0,1.23)).normalized(),section(.013,.006,.009),blk)""")
srcGlass=srcGlass.replace("tex['visor'],.0003,True","tex['visor'],0,True")
assert "line('Glass seal'" not in srcGlass and "mould('Windshield seal'" in srcGlass
# The blades in the mirror and next to the pillar have molded end faces.
def wiper_section(label,points,r,mat):
    normal=V((1 if label.startswith('Tailgate') else -1,0,1.23)).normalized()
    profile=section(.79*r,.53*r,.61*r)
    mould(label,points,normal,profile,mat,False)
for label in ['Wiper arm','Wiper blade','Tailgate • wiper','Tailgate • blade']:
    srcGlass=srcGlass.replace("line('"+label+"',","wiper_section('"+label+"',")
exec(srcGlass)
exec(source(src,'def roofPt(',"group('03").replace('+.014*(sin(pi*t)**.62','+.014*(1-u*u)*(sin(pi*t)**.62').replace('seq(-1,1,40),roofPt','seq(-1,1,36),roofPt'))
for name in [glazing,*doors.values()]:
    use(name)
    merge_parts()
sc.frame_set(1)
bpy.context.view_layer.update()
