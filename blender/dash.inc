# Monte Carlo, 1992. Cross-sections in the x/z plane sweep from pillar to pillar.
# Instruments sit inside the moulding. Y points towards the navigator.
ruby=material('Plancia • red lens','ba0c0f',.21,.17,coat=.45)
skin=material('Plancia • padded vinyl','232529',.56,.013,coat=.045)
bezel=material('Plancia • moulded reveal','14161b',.37,.06)
fascia=material('Plancia • anodised face','101217',.47,.31)
machined=material('Plancia • satin edge','626468',.31,.68)
reveal=material('Plancia • recess','08090b',.68,.04)
dialGlass=material('Plancia • anti-reflective glass','a6b0b6',.158,.23,alpha=.057,coat=.08)
indexWhite=material('Plancia • enamel legend','d7d2c1',.56,.03)
# Crown blends towards both A posts. The raised instrument section is part
# of the crash pad rather than a second box placed on top.
def crown(y):
    return blend(y,[(-.706,.835),(-.676,.85),(-.614,.866),(-.565,.896),(-.546,.906),(-.48,.907),(.074,.907),(.103,.901),(.272,.899),(.314,.897),(.538,.878),(.61,.863),(.683,.847),(.705,.833)])
def brow(y):
    return blend(y,[(-.706,-.517),(-.67,-.487),(-.60,-.478),(-.565,-.463),(-.546,-.452),(.076,-.452),(.113,-.458),(.245,-.461),(.565,-.475),(.675,-.488),(.706,-.513)])
def pad_section(y):
    t=crown(y)
    x=brow(y)
    root=.855-.026*(y/.71)**2
    fade=max(0,(abs(y)-.675)/.032)**2
    return [(-.783,root-.014),(-.778,root-.005),(-.765,root+.001),
            (-.732,mix(root,t,.19)+.003),(-.686,mix(root,t,.46)+.005),
            (-.638,mix(root,t,.70)+.004),(-.594,mix(root,t,.870)+.003),
            (x-.087,t-.0024),(x-.058,t+.0001),(x-.032,t+.0008),
            (x-.016,t+.0005),(x-.009,t-.0001),(x-.004,t-.002),
            (x-.001,t-.0055),(x,t-.010),(x-.0015,t-.015),
            (x-.006,t-.021),(x-.014,t-.026),(x-.018,min(.828,t-.042)),
            (x-.008,.762),(x-.004,.739),(x-.006,.731),(x-.011,.727),
            (x-.026,.722),(x-.043,.720),(x-.053,.716),(x-.059,.705),
            (x-.056,.694),(x-.027,.677),(x-.005,.669),(x+.009,.667),
            (x+.014,.662),(x+.015,.655),(x+.012,.643),(x+.004,.631),
            (x-.007,.625),(x-.025,.622),(-.634,.622+.014*fade),
            (-.732,.631+.016*fade),(-.768,.649),(-.783,.690)]
ys=sorted(set(seq(-.706,.706,164)+[-.703,-.696,-.683,-.565,-.546,.074,.085,.103,.683,.696,.703]))
sections=[pad_section(y) for y in ys]
steps=len(sections[0])
pverts=[(x,y,z) for y,section in zip(ys,sections) for x,z in section]
pfaces=[(j*steps+i,j*steps+(i+1)%steps,(j+1)*steps+(i+1)%steps,(j+1)*steps+i) for j in range(len(ys)-1) for i in range(steps)]
pfaces += [tuple(range(steps)),tuple(range(len(pverts)-steps,len(pverts)))]
dashShell=mesh('Plancia • continuous crown and lower shelf',pverts,pfaces,skin,smooth=True,closed=True)
for poly in dashShell.data.polygons:
    if len(poly.vertices)>4:poly.use_smooth=False
# Inset demister grilles follow the crown instead of floating above it.
for s in sides:
    def defrost(y,x):
        pp=pad_section(y)
        return (x,y,ler(x,pp[:7])+.0008)
    for k in range(4):
        px=-.713+.0105*k
        grid('Demister • deep slots',seq(.092,.527,47),[px-.0034,px+.0034],lambda y,x:defrost(y*s,x),reveal,hint=ez)
    for i in range(12):
        yc=(.098+i*.0385)*s
        grid('Demister • ribs',[yc-.0013,yc+.0013],seq(-.717,-.676,5),lambda y,x:V(defrost(y,x))+.00065*ez,bezel,hint=ez)
# The rear of the dash joins the same curved flange as the windscreen.
exec(source(src,'def front(t)','def sidePatch('))
exec(source(src,'def screen(','for f in sides:'))
def scuttle(q,row):
    start=screen(-1,.082,q)
    x,y,z=start
    edge=ler(-.718,pad_section(y)[:7])
    h=z-edge
    return [(x+.003,y,z-.004),(x+.009,y,z-.007),(x+.011,y,z-.011),
            (x+.0115,y,z-.018),(x+.013,y,edge+.34*h),(x+.017,y,edge+.20*h),
            (-.719,y,edge+.001),(-.713,y,edge-.005),(-.719,y,edge-.030)][row]
grid('Plancia • inner scuttle closure',seq(-.961,.961,110),range(9),scuttle,grip,hint=(1,0,1))
line('Plancia • base gasket',[scuttle(q,2) for q in seq(-.957,.957,110)],.0035,trim,12)
# Inclined common mounting plane. Thin rounded lips are made from loops
# around an actual opening with separate rear walls and gaskets.
slope=.105
dashN=V((1,0,slope)).normalized()
dashU=dashN.cross(ey)
dashRot=Matrix((dashN,ey,dashU)).transposed()
def mount(y,z,d=0):
    return V((-.448,y,.824))+(z-.824)*dashU+d*dashN
def outline(y,z,w,h,r,k=10):
    res=[]
    for j,(sy0,sz0) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for a in seq(j*pi/2,(j+1)*pi/2,k):
            res.append((y+sy0*(w/2-r)+r*cos(a),z+sz0*(h/2-r)+r*sin(a)))
    return res
def rimShape(name,y,z,w,h,r,profile,m):
    points=[]
    for inset,depth in profile:
        loop=outline(y,z,w-2*inset,h-2*inset,max(.0012,r-inset))
        points.extend(mount(u,v,depth) for u,v in loop)
    n=len(loop)
    f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(profile)-1) for i in range(n)]
    return mesh(name,points,f,m,smooth=True)
def dashTile(name,y,z,w,h,r,depth,thick,m):
    loop=outline(y,z,w,h,r)
    n=len(loop)
    p=[mount(u,v,d) for d in [depth-thick,depth] for u,v in loop]
    faces=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    faces.extend([tuple(reversed(range(n))),tuple(range(n,2*n))])
    return mesh(name,p,faces,m)
# The outer part tapers into the padded shell, with a continuous radius
# across the driver's display and the secondary instrument.
frame=(-.239,.824,.652,.166,.0195)
rimShape('Plancia • return',*frame,[(.002,-.030),(.0007,-.018),(0,-.008),(0,.003),(.0005,.007),(.0018,.0095),(.0045,.011),(.008,.0105),(.010,.009)],skin)
rimShape('Plancia • satin inner lip',*frame,[(.0079,.0104),(.0085,.0112),(.0095,.0114),(.0104,.0109),(.0108,.009)],bezel)
rimShape('Plancia • internal reveal',*frame,[(.0106,.0095),(.0109,.006),(.0115,-.001),(.012,-.0065),(.0128,-.009)],reveal)
dashTile('Plancia • plate',-.239,.824,.633,.147,.009,-.007,.014,fascia)
# Black surround extends inward to the recessed Marelli screen.
rimShape('Plancia • Marelli bezel',-.355,.824,.388,.140,.009,[(0,-.0069),(.0005,-.003),(.002,-.0005),(.004,.0002),(.006,-.0002),(.010,-.0046),(.011,-.0069)],bezel)
dashTile('Plancia • Marelli well',-.355,.824,.367,.119,.004,-.0062,.0007,reveal)
decal('marelli',mount(-.355,.824,-.0056),ey*.247,dashU*.112)
dashTile('Plancia • Marelli crystal',-.355,.824,.362,.115,.004,-.0026,.00055,dialGlass)
for y in [-.533,-.177]:
    for z in [.773,.875]:cap(mount(y,z,-.002),dashN,.0042,steel)
for y in [-.51,-.20]:
    for z in [.806,.844]:
        pt=mount(y,z,-.0038)
        cyl('Lamp • black bezel',pt,dashN,.0072,.0048,blk,32,.0007)
        ring('Lamp • collar',pt+.0022*dashN,dashN,.0058,.00074,machined,32,8)
        cyl('Lamp • indicator',pt+.003*dashN,dashN,.0048,.0028,amber if z>.83 else ruby,32,.001)
# Auxiliary instrument, three toggle nuts, and the Monte-Carlo wordmark.
dashTile('Plancia • auxiliary carrier',-.041,.824,.227,.139,.0085,-.003,.0038,fascia)
rimShape('Plancia • auxiliary gasket',-.041,.824,.227,.139,.0085,[(0,-.006),(.0003,-.0012),(.0013,.0001),(.0024,-.0006),(.0032,-.003)],bezel)
for y in [-.144,.062]:
    for z in [.766,.882]:cap(mount(y,z,-.002),dashN,.0048,brushed)
gauge=mount(-.105,.820,.001)
cyl('Veglia • case',gauge,dashN,.033,.011,bezel,64,.002)
ring('Veglia • bezel',gauge+.006*dashN,dashN,.0305,.00245,machined,64,12)
ring('Veglia • ring',gauge+.006*dashN,dashN,.0279,.0012,trim,64,10)
decal(2,gauge+.0057*dashN,.055*ey,.055*dashU,True)
dir0=cos(1.847)*ey+sin(1.847)*dashU
up0=-sin(1.847)*ey+cos(1.847)*dashU
cen=gauge+.0066*dashN
mesh('Veglia • needle',[cen-.005*dir0-.0012*up0,cen+.024*dir0-.0004*up0,cen+.024*dir0+.0004*up0,cen-.005*dir0+.0012*up0],[(0,1,2,3)],amber,hint=dashN)
cyl('Veglia • cap',cen,dashN,.0035,.0025,steel,28,.0006)
cyl('Veglia • lens',gauge+.0082*dashN,dashN,.0285,.00035,dialGlass,64)
decal('team',mount(.0005,.815,-.0024),ey*.119,dashU*.032)
for i,m in enumerate([ruby,amber,al,safety]):
    c=mount(-.125+i*.0133,.868,-.002)
    cyl('Tell-tale • surround',c,dashN,.0051,.007,steel,24,.0007)
    ring('Tell-tale • edge',c+.0034*dashN,dashN,.0045,.00055,brushed,24)
    cyl('Tell-tale • glass',c+.004*dashN,dashN,.0039,.0038,m,24,.0011)
for idx in range(3):
    q=mount(-.044+.037*idx,.862,-.001)
    cyl('Auxiliary • washer',q,dashN,.008,.003,bezel,32,.0005)
    cyl('Auxiliary • locking nut',q+dashN*.002,dashN,.0061,.004,al,6,.00045)
    d=(dashN*.91-dashU*.45).normalized()
    rod('Auxiliary • lever',q+dashN*.002,q+.017*d,.002,brushed,16)
    cyl('Auxiliary • sleeve',q+.017*d,d,.0031,.009,knurl,20,.0012)
    block('Switch • line',q+.016*dashU,(.0006,.015,.0018),indexWhite,.0002,dashRot)
# Side deflectors and the top edge of the shallow lower shelf.
for s in sides:
    y=s*.636
    block('Side grille • rim',(-.484,y,.782),(.037,.095,.105),bezel,.008,(0,-.105,0))
    block('Side grille • well',(-.467,y,.782),(.009,.082,.093),reveal,.003,(0,-.105,0))
    for z in seq(.744,.821,8):
        block('Air deflector',(-.460-(z-.782)*slope,y,z),(.011,.081,.0038),gap,.0011,(0,.24,0))
    block('Air tab',(-.451,y,.783),(.009,.018,.006),machined,.001)
for lo,hi in [(-.68,-.119),(.122,.68)]:
    line('Parcel shelf • lip',[(brow(y)+.012,y,.662) for y in seq(lo,hi,48)],.0042,bezel,12)
# Three-spoke dished wheel. Rim wrapped in suede with a top index.
axis=V((1,0,.40)).normalized(); up=axis.cross(ey)
ctr=V((-.272,-.35,.801))
rod('Column',(-.505,-.35,.708),ctr,.033,blk,32)
for j in range(5):cyl('Column boot',ctr-axis*(.142-.012*j),axis,.059-j*.002,.009,rubber,44,.002)
for s in sides:
    a=ctr-.114*axis
    tip=a+ey*s*.148+up*.024
    rod('Column stalk',a,tip,.008,steel)
    cyl('Stalk grip',tip,ey,.015,.048,blk,28,.004)
ring('Steering wheel • suede',ctr,axis,.162,.0176,grip,96,20)
def wp(t):return ctr+.162*(sin(t)*ey+cos(t)*up)
line('Steering wheel • centre stripe',[wp(t) for t in seq(-.052,.052,10)],.0182,safety,24)
for a in [1.50,-1.50,pi]:
    direction=sin(a)*ey+cos(a)*up
    transverse=direction.cross(axis).normalized()
    hub=ctr-.026*axis
    rot=Matrix((axis,transverse,direction)).transposed()
    block('Momo • spoke',hub+direction*.084,(.007,.036,.129),blk,.002,rot)
    if a==1.50:decal('momo',hub+direction*.089+.0039*axis,.063*ey,.021*up)
    rod('Spoke • heel',hub+direction*.13,ctr+direction*.161,.019,grip,32)
cyl('Steering boss',ctr-.046*axis,axis,.048,.066,blk,64,.005)
cyl('Hub plate',ctr-.011*axis,axis,.044,.009,steel,60,.002)
for a in seq(0,2*pi,6)[:-1]:cap(ctr-.005*axis+.036*(ey*cos(a)+up*sin(a)),axis,.0045)
cyl('Horn',ctr-.005*axis,axis,.026,.021,red,56,.004)
ring('Horn bezel',ctr+.004*axis,axis,.026,.002,brushed)
# Auxiliaries and navigator's two stacked rally instruments.
block('Centre stack',(-.484,-.008,.585),(.115,.199,.336),flock,.018)
block('Centre stack • label surround',(-.425,-.008,.703),(.036,.190,.081),steel,.008)
decal('works',(-.4064,-.008,.703),ey*.142,ez*.073)
# The road Delta has the hazard key in the fourth position. Integrate its
# symbol and position into the competition switch bank, retaining all toggles.
def hazard_key(y,z):
    collar=material('Hazard • switch bezel','101014',.42,.09)
    capmat=material('Hazard • graphite key','302f31',.53,.022,coat=.04)
    mark=material('Hazard • translucent legend','fff7ec',.46,.025)
    frame=block('Hazards • socket',(-.424,y,z),(.009,.030,.030),collar,.002)
    frame['hazardPart']='socket'
    key=block('Hazards • pushbutton',(-.415,y,z),(.014,.0265,.0265),capmat,.00235)
    key['hazardPart']='button'
    # Two ivory triangles are printed on the cap. Their offset follows the key.
    pts=[]
    faces=[]
    for outer,inner in [(.008,.0056),(.00385,.0014)]:
        k=len(pts)
        pts += [u*ey+v*ez for w in [outer,inner] for u,v in [(0,1.05*w),(-w,-.69*w),(w,-.69*w)]]
        faces += [(k+i,k+(i+1)%3,k+3+(i+1)%3,k+3+i) for i in range(3)]
    badge=mesh('Hazards • triangle',pts,faces,mark,hint=ex)
    badge.parent=key
    badge.location=.00712*ex
    badge['hazardPart']='triangle'
for row in range(2):
    for i in range(5 if row else 6):
        yc=(i-2)*.036 if row else -.008+(i-2.5)*.030
        c=V((-.424,yc,.644-.036*row))
        if row==0 and i==3:
            hazard_key(c.y,c.z)
            continue
        cyl('Switch • mounting nut',c,ex,.0075,.007,brushed,6)
        cyl('Switch • boot',c+.004*ex,ex,.0056,.005,blk)
        n=V((1,0,.52 if i in (0,1) and not row else -.57)).normalized()
        rod('Toggle',c,c+n*.022,.0023,chrome)
        cyl('Switch • insulated tip',c+n*.021,n,.0044,.011,red if (i==0 and not row) else knurl,24,.0015)
for y in [-.067,0,.067]:
    cyl('Rheostat mount',(-.413,y,.554),ex,.022,.021,al,24,.003)
    cyl('Rheostat',(-.397,y,.554),ex,.019,.032,knurl,32,.004)
    block('Index',(-.38,y,.564),(.003,.002,.013),white,.0004)
cyl('Battery • collar',(-.40,-.052,.478),ex,.029,.052,safety,40,.003)
cyl('Battery • push',(-.377,-.052,.478),ex,.02,.014,gold,40,.003)
block('Kill switch',(-.392,.034,.486),(.052,.025,.066),red,.005,(0,.24,0))
block('Electrical box',(-.501,.193,.753),(.164,.197,.298),bezel,.009)
block('Relay carrier',(-.415,.193,.756),(.014,.186,.282),fascia,.004)
decal('fuses',(-.407,.193,.690),ey*.15,ez*.121)
for j in range(3):
    for i in range(7):
        c=V((-.404,.129+i*.0212,.854-j*.039))
        block('Fuse body',c,(.018,.019,.035),steel,.002)
        block('Fuse key',c+ex*.010,(.009,.014,.028),blk,.002)
        block('Fuse • legend',c+ex*.015+ez*.007,(.002,.010,.0035),white if i<6 else red,.0004)
for y in [.115,.27]:
    for z in [.626,.884]:cap((-.407,y,z),ex,.0055)
block('Navigator • computer',(-.425,.421,.796),(.116,.238,.166),trim,.009)
decal('navigator',(-.366,.441,.797),ey*.175,ez*.129)
for z in [.736,.853]:cap((-.364,.324,z),ex,.006)
flex('Connector',[(-.366,.337,.842),(-.33,.327,.824),(-.331,.307,.75),(-.403,.29,.744)],.007,matte)
block('Tripmeter • housing',(-.403,.41,.615),(.124,.229,.127),gap,.01)
decal('trip',(-.34,.365,.625),ey*.114,ez*.078)
for j in range(4):
    for i in range(3):
        c=V((-.336,.443+i*.028,.653-j*.026))
        cyl('Key • base',c,ex,.012,.014,blk,20)
        cyl('Key • cap',c+.009*ex,ex,.008,.01,[red,red,blue,steel,blk,blk,steel,blk,blue,steel,blk,safety][3*j+i],24,.0015)
for i in range(6):cyl('Trip • key',(-.334,.315+i*.019,.57),ex,.0065,.016,blue,16,.002)
block('Intercom',(-.426,.407,.698),(.129,.222,.034),blk,.005)
decal('intercom',(-.36,.42,.699),ey*.141,ez*.028)

flex('Map • flexible stem',[(-.45,.541,.727),(-.389,.544,.739),(-.336,.538,.793),(-.300,.49,.79),(-.295,.468,.765)],.006,blk)
cyl('Map • reading light',(-.294,.468,.748),ez,.021,.044,steel,40,.004)
cyl('Map • diffuser',(-.294,.468,.725),ez,.018,.004,matte)
# Keep the intercom leads under the tripmeter and feed them into the
# side of the centre stack. Neither lead crosses the co-driver's legs.
for i in range(2):
    x,y=-.378-i*.049,.339+i*.165
    cyl('Intercom • socket',(x,y+.011,.5515),ez,.006,.014,knurl,20,.001)
    flex('Intercom • lead',[(x,y+.011,.546),(x+.003,y+.009,.539),(x+.007,y,.537)],.0024,trim)
    line('Intercom • coil',[(x+.007*cos(a),y-a*.0014,.537+.007*sin(a)) for a in seq(0,22*pi,208)],.0024,trim)
    end=y-22*pi*.0014
    flex('Intercom • lead',[(x+.007,end,.537),(x+.001,end-.018,.537),
          (x-.012,end-.038,.539),(-.449-.036*i,.132,.557),(-.456-.036*i,.089,.568)],.0024,trim)
