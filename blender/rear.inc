# Vertical corner clusters, matched to a Delta HF Integrale Evoluzione rear
# and the trapezoidal Carello lens. All dimensions in metres.
old=bpy.data.collections['05   /   Tailgate and rear bumper']
for ob in list(old.objects):bpy.data.objects.remove(ob,do_unlink=True)
bpy.data.collections.remove(old)
exec(source(src,'def front(t)','def sidePatch('))
exec(source(src,'def screen(','for f in sides:'))
exec(source(src,"group('05","block('Tail panel'"))
tex['rear']=material('Graphics / tail bandeau','ffffff',.4,.02,'rear')
hatchDisc=material('Graphics / tail seals','ffffff',.42,.02,'hatchDisc')
rearScript=material('Graphics / integrale','ffffff',.4,.09,'rearScript')
plateArt=material('Graphics / TO 45703 S','ffffff',.34,.08,'italianPlate')
wine=material('Rear lamps • red optics','a40714',.34,.20,coat=.14)
carmine=material('Rear lamps • ruby diffuser','650310',.32,.21,coat=.13)
tangerine=material('Rear lamps • direction indicators','c54c04',.34,.18,coat=.13)
crystalWhite=material('Rear lamps • reversing prisms','bdc3bd',.24,.35,coat=.21)
scarletCap=material('Rear lamps • red lens','ef0013',.095,.02,alpha=.27,coat=.27)
orangeCap=material('Rear lamps • amber lens','ff8409',.095,.02,alpha=.32,coat=.26)
rearWhiteCap=material('Rear lamps • clear lens','e6e5d7',.115,.02,alpha=.28,coat=.26)
seal=material('Rear lamps • vulcanised rubber','141216',.55)
# Flat white tail panel with an inset number plate and two narrow reverse lenses.
block('White liftgate',(1.782,0,.644),(.028,1.389,.314),white,.012)
block('Recess frame',(1.800,0,.666),(.014,.713,.179),knurl,.006)
block('Number plate well',(1.806,0,.666),(.007,.687,.164),gap,.003)
block('Italian plate • carrier',(1.813,0,.666),(.012,.521,.125),blk,.006)
block('Registration',(1.819,0,.666),(.008,.498,.111),matte,.004)
panel('TO 45703 S',(1.8236,0,.666),ey*.484,ez*.101,plateArt)
block('Handle moulding',(1.805,0,.537),(.024,.158,.069),blk,.011)
block('Handle recess',(1.819,0,.54),(.007,.134,.043),trim,.003)
block('Hatch release',(1.826,-.014,.547),(.017,.095,.016),steel,.005)
cyl('Tail lock',(1.826,.052,.538),ex,.011,.014,chrome,32,.002)
block('Keyway',(1.834,.052,.538),(.002,.0017,.011),trim,.0005)
block('Badge plinth',(1.799,.455,.531),(.008,.182,.042),al,.003)
panel('integrale',(1.8035,.455,.531),ey*.176,ez*.036,rearScript)
# Small rear crest beneath the window.
cyl('Rear crest • rim',(1.798,0,.786),ex,.022,.008,chrome,48,.002)
cyl('Rear crest • blue enamel',(1.803,0,.786),ex,.019,.005,blue,48)
panel('Hatch • Lancia',(1.806,0,.786),ey*.027,ez*.027,tex['emblem'])
for s in sides:
    y=s*.312
    block('Reverse • bezel',(1.814,y,.666),(.024,.070,.161),blk,.007)
    block('Reverse • reflector',(1.825,y,.666),(.008,.057,.146),crystalWhite,.003)
    for r in seq(-.024,.024,12):rod('Reverse • prism',(1.829,y+r,.595),(1.829,y+r,.737),.0014,al,7)
    for z in seq(.6,.731,18):rod('Reverse • flute',(1.83,y-.027,z),(1.83,y+.027,z),.0008,crystalWhite,6)
    block('Reverse • glass',(1.831,y,.666),(.006,.060,.151),rearWhiteCap,.003)
    for z in [.606,.726]:cap((1.834,y,z),ex,.0038,steel)
    for z in [.632,.70]:cap((1.824,s*.237,z),ex,.003,steel)
    # Competition markings, in the colour of the body between the lenses.
    panel('Sportline',(1.7966,s*.459,.669),ey*.143,ez*.143,hatchDisc)
    cyl('Martini circle',(1.797,s*.402,.787),ex,.038,.002,red,48)
    panel('Hatch • Martini',(1.799,s*.402,.787),ey*.345,ez*.048,tex['rear'])
    panel('Bumper • Michelin',(1.8647,s*.472,.379),ey*.43,ez*.051,tex['sponsor'])
    def lensP(u,z,d=0):
        t=(z-.491)/.276
        edge=.774-.013*t
        inside=.574+.322*max(0,z-.599)+.002*max(0,.599-z)
        face=1.834-.016*t+.0025*sin(t*pi)
        radius=.054-.009*t
        if u<.7:
            q=u/.7
            return V((face+.0028*sin(q*pi*.64)+d,s*mix(inside,edge-radius,q),z))
        angle=(u-.7)/.3*pi*.5
        return V((face+.0028*sin(.64*pi)-radius+(radius+d)*cos(angle),s*(edge-radius+(radius+d)*sin(angle)),z))
    # Close the exposed cut edge between the top of the lens and hatch.
    # The return runs under the tailgate skin and meets the quarter panel
    # at the same height stations as the last row of the painted side.
    def lamp_corner(z,a):
        outer=sy(1.769,z)
        reach=blend(z,[(.767,.0138),(.801,.0138),(.814,.009),(.829,.0004)])
        return (1.769+reach*sin(a),s*mix(.708,outer,cos(a)),z)
    levels=sorted(set([.767,.778,.79,.80,.81]+[round(shoulder(1.769)-k,6)
                      for k in (.041,.031,.023,.016,.009,.005,.002,0)]))
    grid('Quarter • lamp return',levels,seq(0,pi/2,18),lamp_corner,white,ex+s*ey)
    # Gasket follows the angular edge on the hatch and returns around the quarter panel.
    params=seq(0,.7,24)+seq(.7,1,32)[1:]
    for z in [.491,.767]:
        line('Rear seal • return',[lensP(t,z,-.002) for t in params],.0045,seal,12)
        grid('Rear seal • lip',params,[0,1],lambda t,v:lensP(t,z,-.002)-ex*v*.056,seal,ez if z>.62 else -ez)
    for u in [0,1]:
        cen=[lensP(u,z,-.001) for z in [.491,.599,.690,.767]]
        line('Rear seal • pillar',cen,.004,seal)
        grid('Lamp surround',seq(.491,.767,38),[0,1],lambda z,v:lensP(u,z,-.002)-v*ex*.048,seal,s*ey if u else -s*ey)
    for z in [.599,.690]:
        line('Lens • dividing bead',[lensP(t,z,-.0006) for t in params],.0026,carmine,10)
    for j,(bot,top,m,capM) in enumerate([(.493,.597,wine,scarletCap),(.601,.688,tangerine,orangeCap),(.692,.765,carmine,scarletCap)]):
        # Optical ridges are behind the polished outer skin, with a refracting grid.
        U=seq(0,.7,80)+seq(.7,1,44)[1:]
        Z=seq(bot,top,2*round((top-bot)/.006))
        def cell(u,z):
            a=round((u/.7)*80) if u<.7 else round((u-.7)/.3*44)
            b=round((z-bot)/(top-bot)*(len(Z)-1))
            return lensP(u,z,-.0048+.00064*(a%2)+.00082*(b%2))
        grid('Rear lamp • prismatic optic',U,Z,cell,m,ex,smooth=False)
        grid('Rear lamp • convex cover',params,seq(bot,top,10),lambda u,z:lensP(u,z,.0009*sin((z-bot)/(top-bot)*pi)),capM,ex)
        for z in (bot,top):
            line('Lens • rolled edge',[lensP(t,z,-.001) for t in params],.00145,m,9)
        for u in [0,1]:
            line('Lens • moulded edge',[lensP(u,z,-.001) for z in seq(bot,top,9)],.0016,m,9)
    # Retroreflector in the inboard part of the lowest red band.
    grid('Retroreflector',seq(.027,.309,36),seq(.50,.59,48),lambda t,z:lensP(t,z,-.0026+.0009*((round(t*128)+round(z*533))%2)),carmine,ex,smooth=False)
    for u in [.015,.32]:
        line('Reflector • border',[lensP(u,z,-.002) for z in [.498,.593]],.0015,wine,8)
    for u,z in [(.39,.748),(.09,.617),(.757,.615),(.44,.505)]:
        c=lensP(u,z,.0007)
        a=(u-.7)/.3*pi/2 if u>.7 else 0
        n=V((cos(a),s*sin(a),.045)).normalized()
        cyl('Lens • screw recess',c,n,.006,.003,wine if z!=.617 and z!=.615 else tangerine,24)
        cyl('Lens • screw',c+n*.0017,n,.0036,.003,steel,24,.0008)
        rod('Lens • slot',c+n*.0033-.0024*ez,c+n*.0033+.0024*ez,.00058,trim,6)
exec(source(src,"cyl('Exhaust • can'","for j,x in enumerate(axles):"))
merge_parts()
