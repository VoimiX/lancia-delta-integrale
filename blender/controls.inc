# Suspended pedal box with individual lever arms and bolted, serrated pads.
group('08   /   Pedal box')
block('Toe board',(-.767,-.367,.459),(.025,.525,.324),gap,.01)
block('Heel board',(-.547,-.358,.302),(.388,.431,.012),alloy,.005)
for i in range(10):
    block('Embossed grip',(-.653+i*.032,-.358,.309),(.009,.384,.002),steel,.0008)
for y in [-.559,-.157]:
    for x in [-.718,-.375]:cap((x,y,.309),ez,.0055)
block('Pedal bracket',(-.71,-.346,.611),(.113,.39,.042),steel,.005)
rod('Pivot shaft',(-.682,-.54,.590),(-.682,-.154,.590),.011,al,24)
for i,(y,z,w,h,ang) in enumerate([(-.469,.432,.072,.088,-.31),(-.344,.432,.078,.088,-.31),(-.231,.406,.057,.146,-.27)]):
    c=V((-.586 if i<2 else -.606,y,z))
    R=Euler((0,ang,0)).to_matrix()
    f=R@ex;v=R@ez
    cyl('Pedal bearing',(-.682,y,.59),ey,.023,.042,alloy,32,.003)
    beam('Forged pedal arm',(-.681,y,.59),(-.652,y,.517),.018,.021,steel)
    beam('Forged pedal arm',(-.652,y,.526),c-f*.013,.019,.022,steel)
    rod('Pedal • pushrod',(-.757,y,.536),(-.665,y,.55),.006,brushed)
    cyl('Grommet',(-.751,y,.537),ex,.017,.024,knurl)
    cyl('Clevis pin',(-.665,y,.55),ey,.007,.039,gold,12)
    block('Rubber pedal mount',c-f*.01,(.019,w-.006,h-.006),knurl,.006,R)
    block(['Clutch • face','Brake • face','Throttle • face'][i],c,(.007,w,h),brushed,.0033,R)
    for u in [-1,1]:
        cap(c+f*.004+v*(h*.402*u),f,.0038,steel)
    for yoff in ([-.022,0,.022] if i<2 else [-.012,.012]):
        for vOff in seq(-h*.263,h*.263,2 if i<2 else 4):
            q=c+f*.004+yoff*ey+v*vOff
            cyl('Pedal • nonslip insert',q,f,.006,.0037,knurl,20,.0012)
            cyl('Pedal • grip',q+f*.002,f,.0037,.001,grip,18)
# Co-driver foot brace
block('Navigators footrest',(-.639,.342,.417),(.029,.452,.289),steel,.012,(0,-.52,0))
for z in seq(-.104,.104,6):
    block('Footrest • rubber',(-.622-z*sin(.52),.342,.427+z*cos(.52)),(.007,.411,.013),knurl,.002,(0,-.52,0))
merge_parts()
group('09   /   Shift linkage and safety equipment')
# Six-speed lever seated in a pleated gaiter on the central tunnel.
block('Shifter • mount',(-.176,0,.421),(.193,.164,.03),steel,.011)
block('Shifter • retaining frame',(-.176,0,.438),(.177,.152,.01),brushed,.004)
for x in [-.25,-.102]:
    for y in [-.062,.062]:cap((x,y,.445),ez,.005,steel)
for i in range(5):
    r=.067-i*.0105
    spin('Selector • boot',(-.176+i*.003,0,.442+.010*i),ez,[(r,0),(r+.002,.005),(r,.008),(r-.011,.012)],knurl,56,True,True)
sh=V((-.125,-.024,.680))
lo=V((-.164,0,.478))
v=(sh-lo).normalized()
rod('Selector • shaft',lo,sh,.012,brushed,32)
cyl('Reverse collar',sh-v*.068,v,.019,.049,steel,36,.002)
ring('Reverse • ring',sh-v*.053,v,.021,.005,al)
knob=material('Selector • polished resin','131417',.19,.25,coat=.36)
spin('Selector • knob',sh,ez,[(.032*cos(a),.032*sin(a)) for a in seq(-pi/2+.03,pi/2-.02,32)],knob,64,True,True)
ring('Knob • ferrule',sh-v*.031,v,.013,.002,chrome)
block('Hydraulic brake',(.019,.032,.44),(.122,.047,.064),steel,.008)
cyl('Brake pivot',(.02,.031,.459),ey,.019,.069,al,32,.002)
rod('Handbrake',(.02,.034,.455),(-.019,.034,.644),.011,steel,24)
rod('Handbrake • grip',(-.007,.034,.584),(-.027,.034,.683),.019,grip,32)
cyl('Handbrake • release',(-.027,.034,.685),ez,.009,.017,al,24)
# Red extinguisher secured in two cradles ahead of the passenger seat.
c=V((-.307,.367,.365))
block('Fire bottle tray',c-.059*ez,(.118,.361,.025),steel,.006)
spin('Fire bottle',c,ey,[(.021,-.177),(.046,-.168),(.054,-.15),(.055,.148),(.052,.161),(.032,.175)],scarlet,56,True,True)
for d in [-.122,.122]:
    cyl('Fire bottle • clamp',c+d*ey,ey,.057,.022,brushed,48,.001)
    block('Fire bottle • catch',c+d*ey+.055*ez,(.037,.028,.009),steel,.002)
cyl('Bottle valve',c-.187*ey,ey,.016,.047,gold,16)
cap(c-.193*ey+.016*ez,ez,.012)
decal('fire',c+.0551*ez,.184*ey,-.023*ex)
flex('Fire line',[(-.307,.158,.365),(-.314,.116,.367),(-.453,.108,.358),(-.755,.108,.355)],.005,trim)
# Pace notes with binder rings on a detachable board.
R=Euler((0,-.15,0)).to_matrix()
q=V((.02,.345,.512))
block('Pace note board',q,(.281,.203,.012),steel,.005,R)
block('Route book',q+.013*ez,(.257,.18,.015),matte,.004,R)
decal('route',q+.021*ez,.174*ey,-.252*(R@ex))
for h in range(12):
    ring('Route book • binding',q+.021*ez-.126*(R@ex)+ey*(h*.014-.077),ey,.013,.0011,steel,16,6)
merge_parts()
