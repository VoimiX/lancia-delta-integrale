import json
# Rebuild the interior and retain the original exterior, glazing and door assemblies.
cock='03   /   Cockpit and cage'
old=bpy.data.collections[cock]
for ob in list(old.objects):bpy.data.objects.remove(ob,do_unlink=True)
bpy.data.collections.remove(old)
for var in ['seat','belt','rubber']:
    globals()[var]=bpy.data.materials[src.split('\n'+var+"=material('")[1].split("'")[0]]
scarlet=bpy.data.materials.get('Rear • prisms') or red
alloy=bpy.data.materials['Cast alloy']
brushed=material('Cockpit • satin stainless','c5c6c3',.34,.73)
grip=material('Cockpit • suede','20232a',.91)
flock=material('Cockpit • flocked dash','292d32',.88)
knurl=material('Cockpit • antislip rubber','171a1c',.68)
safety=material('Cockpit • yellow index','ffbc27',.37,.13)
digits=material('Cockpit • dial artwork','ffffff',.54,.02,'instruments')
mark=json.loads((P/'textures'/'instruments.json').read_text())
def decal(key,c,u,v,disc=False):
    a,b,d,e=mark[str(key)]
    def uv(t,h):return (mix(a,d,.5+t),mix(b,e,.5+h))
    if disc:
        coords=[(0,0)]+[(.5*cos(t),.5*sin(t)) for t in seq(0,2*pi,64)[:-1]]
        return mesh('Instruments • '+str(key),[V(c)+V(u)*t+V(v)*h for t,h in coords],[(0,1+i,1+(i+1)%64) for i in range(64)],digits,[uv(*q) for q in coords])
    return grid('Instruments • '+str(key),[-.5,.5],[-.5,.5],lambda t,h:V(c)+t*V(u)+h*V(v),digits,uv=uv)
def merge_parts():
    exec(source(src,'    groups={}\n    for o in collection.objects:', 'sc.frame_start=1').replace('    groups={}', 'if True:\n    groups={}'),globals())
def beam(n,a,b,w,h,m):
    delta=V(b)-V(a)
    return block(n,(V(a)+V(b))*.5,(w,h,delta.length),m,min(w,h)*.23,delta.to_track_quat('Z','Y').to_matrix())
def flex(n,pts,r,m):
    spline=[V(q) for q in pts];curve=[]
    for i in range(len(spline)-1):
        a,b,c,d=spline[max(i-1,0)],spline[i],spline[i+1],spline[min(i+2,len(spline)-1)]
        for t in seq(0,1,7)[:-1]:
            curve.append(.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
    line(n,curve+[spline[-1]],r,m,12)
def cap(c,n,r,m=brushed):
    cyl('Fastener',c,n,r,r*.67,m,6,.00045)
    cyl('Hex socket',V(c)+V(n)*r*.35,n,r*.46,r*.09,trim,6)
group(cock)
cab=source(src,"    block('Interior • door card'","    y=.344*s")
cab=cab.replace('.318,','.488,').replace('.316,','.486,').replace('.314,','.484,').replace('.313,','.483,').replace('(.31,','(.48,').replace('.35+.027*s','.52+.027*s')
shell=source(src,"    y=.344*s","    for k in sides:\n        block('Bucket • bolster'")+source(src,"    for k in sides:\n        block('Bucket • bolster'","for x,z,w in [(-.12")
shell=shell.replace('(.422,y+.087*k,.867),(.717','(.294,y+.087*k,.868),(.443')
for s in sides:
    exec('if True:\n'+cab)
    slide=.130 if s<0 else .160
    before=len(collection.objects)
    exec('if True:\n'+shell)
    for ob in list(collection.objects)[before:]:ob.location.x+=slide
    for side in (-1,1):
        y0=y+side*.165
        block('Rail • steel slider',(-.096+slide,y0,.311),(.481,.034,.032),steel,.005)
        for tx in [-.299,.097]:
            block('Bucket • mount',(tx+slide,y0,.339),(.047,.036,.056),al,.006)
            cap((tx+slide,y0+side*.021,.34),side*ey,.008)
        decal('belt',V((slide-.019,y+.088*side,.828)),.096*V((-.29,0,-.957)),.041*ey)
        for z in [.738,.693]:
            block('Adjuster • roller',(slide-.061,y+.088*side,z),(.011,.072,.009),brushed,.003,(0,.29,.04))
        beam('Lap belt',(slide-.174,y+side*.202,.453),(slide-.15,y+side*.017,.512),.045,.009,belt)
    rod('Cage • padding',(-.57,s*.649,.923),(-.232,s*.574,1.183),.032,knurl,28)
    cyl('Harness lock • dial',(slide-.142,y,.543),ez,.031,.011,blk,32,.002)
    block('Harness • release',(slide-.142,y,.551),(.054,.012,.008),red,.003)
for x,z,w in [(-.12,1.264,.535),(.51,.787,.651),(.504,.367,.654),(.766,.801,.578)]:
    rod('Safety cage • cross tube',(x,-w,z),(x,w,z),.02,matte)
exec(source(src,"cyl('Spare • rubber'" if 'patina' in sys.argv else "block('Mirror • interior'","group('04"))
block('Transmission tunnel',(-.071,0,.335),(.965,.173,.155),blk,.04)
# Cabin lighting, pedals, dash and transmission are assembled independently.
exec((P/'dash.inc').read_text(encoding="utf-8-sig"))
merge_parts()
exec((P/'controls.inc').read_text(encoding="utf-8-sig"))
exec((P/'transaxle.inc').read_text(encoding="utf-8-sig"))
sc.frame_set(1)
