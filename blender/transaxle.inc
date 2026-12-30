# Transverse casing, integral bellhousing, differential and selector mechanism.
group('10   /   Gearbox and differential')
cast=material('Gearbox • cast aluminium','a8a69e',.51,.58)
p=V((-1.426,-.247,.532))
spin('Bell housing',p,-ey,[(.138,-.008),(.146,.004),(.146,.014),(.137,.016),(.119,.071),(.118,.098)],cast,56,True,True)
for a in seq(0,2*pi,14)[:-1]:
    radial=ez*cos(a)+ex*sin(a)
    rod('Casting gusset',p+radial*.143-.015*ey,p+radial*.119-.093*ey,.0046,al,9)
    cap(p+radial*.139-.017*ey,-ey,.007,steel)
for x,r in [(-1.43,.107),(-1.286,.099)]:
    c=V((x,-.405 if x< -1.35 else -.406,.539))
    cyl('Gear case',c,ey,r,.183,cast,48,.007)
    for t in seq(-.082,.081,5):
        cyl('Gear case • web',c+t*ey,ey,r+.0055,.006,cast,48,.001)
    cyl('End plate',c-.094*ey,ey,.068,.017,alloy,52,.003)
    ring('Housing • rolled seam',c-.102*ey,ey,.066,.0025,brushed)
    cyl('Bearing • raised flange',c-.105*ey,ey,.043,.018,cast,48,.005)
    cyl('Bearing • centre',c-.113*ey,ey,.029,.012,steel,40,.002)
    cap(c-.123*ey,-ey,.013,gold)
    for a0 in seq(0,2*pi,6)[:-1]:
        d=ex*cos(a0)+ez*sin(a0)
        beam('Plate rib',c+d*.04-ey*.103,c+d*.064-ey*.103,.005,.006,cast)
    for a in seq(0,2*pi,8)[:-1]:
        cap(c+(.055)*(ez*cos(a)+ex*sin(a))-.106*ey,-ey,.0055)
block('Casing • joint',(-1.357,-.489,.538),(.055,.016,.149),cast,.007)
block('Output casting',(-1.31,-.488,.457),(.178,.067,.088),cast,.026)
cyl('Drive flange',(-1.244,-.514,.46),ey,.059,.052,al,48,.006)
block('Gearbox • crown',(-1.36,-.383,.605),(.178,.162,.059),cast,.018)
block('Selector tower',(-1.277,-.355,.632),(.085,.091,.029),steel,.008)
cyl('Selector shaft',(-1.266,-.363,.663),ez,.011,.062,brushed)
beam('Shift • bellcrank',(-1.266,-.363,.683),(-1.215,-.413,.673),.018,.012,steel)
cap((-1.266,-.363,.695),ez,.009,gold)
for i in range(2):
    yy=-.408-.024*i
    if i:beam('Selector • fork',(-1.26,-.37,.64),(-1.217,yy,.626),.021,.015,steel)
    cyl('Cable eye',(-1.217,yy,.67-.044*i),ez,.011,.014,alloy,32,.002)
    cap((-1.217,yy,.68-.044*i),ez,.008,brushed)
    flex('Shift linkage',[(-1.105,yy,.605-.035*i),(-.968,-.333,.505-i*.036),(-.862,-.11,.425-i*.021)],.006,steel)
    rod('Ferrule',(-1.217,yy,.67-.044*i),(-1.158,yy-.003,.642-.043*i),.0092,gold,12)
    rod('Cable sleeve',(-1.161,yy-.003,.642-.043*i),(-1.105,yy,.605-.035*i),.010,trim,16)
cyl('Differential',(-1.244,-.243,.474),ey,.089,.286,cast,48,.008)
cyl('Output shaft',(-1.244,-.506,.46),ey,.028,.327,steel,28)
for t in range(5):cyl('CV boot',(-1.244,-.497-t*.014,.46),ey,.051-t*.004,.015,knurl,24,.005)
cyl('Transfer case',(-1.135,-.126,.475),ex,.077,.179,steel,48,.009)
for j in range(4):
    x=-1.118+j*.018
    cyl('Transfer case • flange',(x,-.126,.475),ex,.081,.008,cast,48,.001)
cyl('Prop • flange',(-1.036,-.126,.475),ex,.062,.025,alloy,48,.004)
cyl('Prop • spline',(-1.011,-.126,.475),ex,.037,.036,steel,32,.002)
for a in seq(0,2*pi,6)[:-1]:
    cap(V((-1.02,-.126,.475))+.049*(ez*cos(a)+ey*sin(a)),ex,.006)
merge_parts()
