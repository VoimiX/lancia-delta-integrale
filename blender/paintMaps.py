import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter,ImageChops
from math import sin,cos,pi
import random
from paintSpec import DINGS,TONE,LIMITS
ROOT=Path(__file__).parent
MAPS=ROOT.parent/'build'/'maps' if '--preview' in sys.argv else ROOT/'maps'
MAPS.mkdir(exist_ok=True,parents=True)
def finish(name,art):
    if name not in LIMITS:
        if name in ['roof','wing','sponsor','lip','hatchDisc']:
            art.save(MAPS/(name+'.png'),compress_level=4)
        return
    rng=random.Random('SS3/'+name)
    U=rng.uniform
    G=rng.gauss
    l,r,b,t=LIMITS[name]
    w,h=art.size
    scale=w/abs(r-l)
    def pt(x,y):return round((x-l)*w/(r-l)),round((t-y)*h/(t-b))
    def nfield(width,height):
        small=Image.frombytes("L",(width,height),rng.randbytes(width*height))
        return small.resize((w,h),Image.Resampling.BICUBIC)
    # A thin haze of traffic film near the wheel openings. Most of the
    # upper enamel stays clean, including all of the primary graphics.
    dust=Image.new('L',(w,h))
    haze=ImageDraw.Draw(dust)
    mask=Image.new('L',(w,h))
    scuff=ImageDraw.Draw(mask)
    def patch(x,y,a,c,opacity):
        i,j=pt(x,y)
        d=round(a*scale);e=round(c*scale)
        haze.ellipse((i-d,j-e,i+d,j+e),opacity)
    def streak(x,y,length,slope,amount,power,spread=.004):
        # Frayed ends, intermittent contact and individual hairlines.
        for n in range(amount):
            a=G(0,spread*.58)
            dx=U(-.46,.21)*length
            size=length*U(.17,.95)
            degree=slope+G(0,.026)
            width=rng.choice([1,1,1,1,2,2,3])
            strength=U(.32,1.)*power
            steps=max(8,int(size/.005))
            bend=U(-.002,.002)
            for i in range(steps):
                k=i/steps
                if U(0,1)<.25:continue
                q=dx+size*k
                j=dx+size*(k+1/steps)
                tone=round(strength*(.4+.6*sin(pi*k))*U(.55,1.0))
                scuff.line([pt(x+q,y+a+q*degree+bend*sin(pi*k)),pt(x+j,y+a+j*degree+bend*sin(pi*(k+1/steps)))],tone,width)
    def grit(x,y,size,power):
        i,j=pt(x,y)
        size*=scale
        if size<1.1:
            scuff.point((i,j),int(power))
        else:
            phi=U(0,pi*2)
            scuff.polygon([(round(i+size*cos(phi+k*1.257)*U(.61,1.12)),round(j+size*sin(phi+k*1.257)*U(.38,1.))) for k in range(5)],int(power))
    def chips(cx,cy,dx,dy,num,strength,rad=.0027,angle=0):
        for i in range(num):
            a,b1=G(0,dx),G(0,dy)
            grit(cx+a*cos(angle)-b1*sin(angle),cy+a*sin(angle)+b1*cos(angle),
                 U(.0004,.001)+rad*rng.random()**5,U(.25,1)*strength)
    if name in ('left','right'):
        for ax in (-1.27,1.21):
            for i in range(155):
                phi=U(.03,3.10)
                rr=U(.344,.424)
                patch(ax+rr*cos(phi),.304+rr*sin(phi),U(.006,.026),U(.008,.028),rng.randint(12,40))
            for i in range(270):
                phi=U(.01,3.19)
                rr=.342+abs(G(0,.024))
                grit(ax+rr*cos(phi),.305+rr*sin(phi),U(.00045,.0022),U(24,128))
            for i in range(16):
                phi=U(.23,2.95)
                rr=U(.343,.35)
                x=ax+rr*cos(phi); y=.304+rr*sin(phi)
                if i%2:chips(x,y,.014,.002,6,137,.0018,phi-pi/2)
        for i in range(110):
            patch(U(-2.,1.76),U(.186,.306),U(.025,.19),U(.012,.077),rng.randint(17,44))
        # Rearward fan behind the front tyre, with a much sparser high edge.
        for i in range(565):
            a=U(0,1)**2.1
            x=-.913+.70*a
            y=.249+G(.022,.055)+a*U(.03,.24)
            grit(x,y,U(.0004,.0020),U(16,87)*(1-.6*a))
        for x in [.011,.871]:
            # Key and fingernail arcs below each recessed door pull.
            for j in range(13):
                X,Y=pt(x+G(.007,.023),.737+G(0,.005))
                a,b1=round(U(.009,.025)*scale),round(U(.009,.022)*scale)
                scuff.arc([X-a,Y-b1,X+a,Y+b1],U(10,95),U(115,170),rng.randint(24,89),1)
        if name=='left':
            streak(-.885,.304,.144,.16,9,142,.008)
            streak(.676,.314,.133,.255,13,163,.010)
            streak(.668,.590,.063,-.4,4,91,.003)
            streak(-1.704,.493,.079,-.04,5,120,.004)
            chips(.725,.326,.032,.006,37,156)
            chips(-.749,.30,.027,.014,27,122)
            chips(-1.65,.455,.008,.015,24,163)
            chips(.101,.461,.003,.022,18,142)
        else:
            streak(-.675,.290,.104,.085,6,125)
            streak(.598,.368,.195,.176,11,148,.009)
            chips(.602,.369,.046,.006,45,138)
            chips(.844,.454,.012,.014,29,157)
            chips(-.905,.28,.009,.025,42,146)
    elif name.startswith('rocker'):
        for i in range(96):
            patch(U(-.9,.84),U(.155,.197),U(.025,.128),U(.015,.057),rng.randint(22,67))
        for i in range(700):
            grit(U(-.88,.84),G(.183,.021),U(.00025,.0016),U(14,86))
        if name=='rockerL':
            streak(-.76,.188,.234,.041,17,180,.009)
            streak(.467,.201,.199,-.026,9,137,.004)
            chips(-.785,.185,.033,.004,31,174)
            chips(.496,.219,.066,.007,46,129)
        else:
            streak(-.63,.197,.167,-.055,11,152,.008)
            streak(.646,.167,.195,.039,14,164,.006)
            chips(.623,.185,.067,.006,53,162)
    elif name=='bonnet':
        for i in range(250):
            grit(U(-.694,.708),-1.984+abs(G(0,.089)),U(.00042,.0023),U(31,157))
        for x,y in [(.548,-1.82),(-.548,-1.82),(.544,-.912),(-.544,-.912)]:
            i,j=pt(x,y)
            for k in range(9):
                a=round(U(.0245,.035)*scale)
                angle=U(0,360)
                scuff.arc((i-a,j-a,i+a,j+a),angle,angle+U(19,113),rng.randint(30,105),1)
        chips(.479,-1.887,.019,.018,17,142,.0023)
        chips(-.094,-1.963,.03,.008,21,145,.0025)
    elif name=='nose':
        for i in range(135):
            patch(U(-1.,1.),U(.145,.271),U(.016,.11),U(.015,.064),rng.randint(17,55))
        for i in range(1220):
            y=U(.147,.518)
            grit(U(-.89,.89),y,U(.00042,.0019),U(24,113)*(.7 if y>.28 else 1))
        streak(-.795,.256,.126,.107,22,182,.009)
        streak(-.842,.273,.072,.062,8,121,.006)
        streak(.724,.334,.115,-.086,9,119,.004)
        streak(.377,.167,.151,.02,11,150,.006)
        chips(-.797,.253,.03,.011,66,182)
        chips(-.413,.181,.045,.009,43,173)
        chips(.568,.22,.025,.014,55,176)
        chips(.747,.344,.033,.007,19,152)
        chips(-.16,.35,.148,.004,50,154)
        chips(-.474,.497,.048,.004,31,135)
    elif name=='tail':
        for i in range(65):
            patch(U(-1.,1.),U(.176,.24),U(.046,.124),U(.015,.073),rng.randint(19,49))
        for i in range(460):
            grit(U(-.95,.95),G(.238,.033),U(.00044,.0019),U(20,88))
        streak(-.785,.275,.093,-.035,9,116,.007)
        streak(.77,.296,.107,.056,14,159,.006)
        chips(.804,.304,.044,.007,49,121)
        chips(.106,.469,.056,.003,30,133)
        patch(-.533,.205,.135,.054,56)
    dust=dust.filter(ImageFilter.GaussianBlur(round(scale*.018)))
    clouds=nfield(max(8,w//44),max(6,h//44))
    mottling=Image.blend(clouds,nfield(max(8,w//10),max(5,h//10)),.41)
    dust=ImageChops.multiply(dust,mottling.point(lambda a:min(255,32+a)))
    # Airbrushed occlusion deep inside the smallest shallow impressions.
    shade=Image.new('L',(w,h))
    for cx,cy,a,d,angle,depth in DINGS.get(name,[]):
        rad=int(max(a,d)*scale*2.7)
        tile=Image.new('L',(2*rad+1,2*rad+1))
        pen=ImageDraw.Draw(tile)
        for j in range(28,-1,-1):
            t0=j/14
            rx,ry=a*scale*t0,d*scale*t0
            pen.ellipse([rad-rx,rad-ry,rad+rx,rad+ry],int(11*math.exp(-t0*t0)))
        x0,y0=pt(cx,cy)
        shade.paste(tile.rotate(angle*57.296*(1 if r>l else -1),Image.Resampling.BICUBIC),(x0-rad,y0-rad))
    def under(col,mask):
        art.paste(col,(0,0,w,h),mask)
    under((124,114,98),dust)
    under((46,42,38),shade)
    under((145,139,125),mask.filter(ImageFilter.GaussianBlur(2.4)).point(lambda a:a*.82))
    under((56,56,52),mask.filter(ImageFilter.GaussianBlur(.42)))
    # Pack the varying lacquer roughness and a dielectric base into glTF G/B.
    # A modest resolution avoids shimmer in very fine streaks when zoomed out.
    dim=(w//2,h//2)
    sheen=ImageChops.add(dust.point(lambda a:a*.94),mask.point(lambda a:a*.67))
    sheen=ImageChops.add(sheen,clouds.point(lambda a:74+round(a/40)))
    sheen=sheen.resize(dim,Image.Resampling.BILINEAR)
    orm=Image.merge('RGB',(Image.new('L',dim,255),sheen,Image.new('L',dim,3)))
    orm.save(MAPS/(name+'-orm.png'),compress_level=4)
    art.save(MAPS/(name+'.png'),compress_level=5)
# Compile the original vector livery directly into the body colour.
src=(ROOT/'livery.py').read_text(encoding="utf-8-sig")
src=src[src.index('ink='):].replace("paper='#fafaf7'","paper='#"+TONE+"'")
src=src[:src.index('def save')]+"""def save(name):
    finish(name,artwork())
"""+src[src.index('def poly'):]
from PIL import ImageFont
import math
exec(src)
start(480,480,(-.5,.5,-.5,.5))
sport(0,0,.98)
save('hatchDisc')
for name in ['nose','tail','rockerL','rockerR']:
    l,r,b,t=LIMITS[name]
    finish(name,Image.new('RGB',(round((r-l)*1500),round((t-b)*1500)),paper))
print('Lacquer and rally wear maps ready')
