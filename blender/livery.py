import sys
sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math
P=Path(__file__).parent/'textures'
ink='#10182e'
nav='#0a1a39'
cyan='#32b7e5'
red='#e51227'
paper='#fafaf7'
gold='#dba646'
black='#0c1016'
fonts=['arialbd','impact','arialbi','ARIALNB','timesbd','arial']
def start(w,h,bounds,col=paper):
    global im,d,X,Y,output_size
    output_size=(w,h)
    if w in (5000,2400):
        # Sample the narrow racing stripes at subpixel resolution.
        w,h=w*3,h*3
    im=Image.new('RGB',(w,h),col)
    d=ImageDraw.Draw(im)
    l,r,b,t=bounds
    X=lambda x:round((x-l)/(r-l)*w)
    Y=lambda z:round((t-z)/(t-b)*h)
def artwork():
    if im.size==output_size:return im
    return im.resize(output_size,Image.Resampling.LANCZOS)
def save(name):
    artwork().save(P/(name+'.png'),compress_level=3)
def poly(ps,c):
    d.polygon([(X(x),Y(z)) for x,z in ps],c)
def rect(x,z,w,h,c):
    d.rectangle((X(x-w/2),Y(z+h/2),X(x+w/2),Y(z-h/2)),c)
def oval(x,z,w,h,c):
    d.ellipse((X(x-w/2),Y(z+h/2),X(x+w/2),Y(z-h/2)),c)
def label(x,z,w,h,t,c=ink,f=0,angle=0):
    a=ImageFont.truetype('C:/Windows/Fonts/'+fonts[f]+'.ttf',180)
    m=Image.new('L',(round(a.getlength(t))+90,310))
    ImageDraw.Draw(m).text((40,10),t,255,font=a)
    m=m.crop(m.getbbox()).resize((max(1,X(w)-X(0)),max(1,Y(0)-Y(h))),Image.Resampling.LANCZOS)
    if angle:m=m.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True)
    im.paste(c,(X(x)-m.width//2,Y(z)-m.height//2,X(x)-m.width//2+m.width,Y(z)-m.height//2+m.height),m)
def sport(x,z,w):
    oval(x,z,w,w*.91,nav)
    oval(x,z-.024*w,w*.75,w*.64,paper)
    oval(x,z,w*.328,w*.328,red)
    rect(x,z,w*.684,w*.18,gold)
    rect(x,z,w*.654,w*.155,black)
    label(x,z,w*.6,w*.098,'MARTINI',paper,0)
    for i,c in enumerate('SPORTLINE'):
        t=(i-4)*.196
        label(x+math.sin(t)*w*.388,z+math.cos(t)*w*.373,w*.053,w*.106,c,paper,1,-t*57)
    for c,ww in [(paper,.665),(ink,.63)]:
        poly([(x+u*w*ww,z+v*w) for u,v in [(-.36,-.23),(.5,-.344),(.59,-.41),(.45,-.462),(-.427,-.352)]],c)
    for i in range(4):
        for j,c in [(.048,paper),(.027,nav)]:oval(x+w*(-.085+i*.104),z-w*(.32+.022*i),w*j,w*j,c)
    for i,c in [(.126,paper),(.104,nav),(.075,paper),(.063,nav)]:rect(x-.203*w,z-.29*w,w*i,w*i*1.35,c)
def badge(x,z,w):
    poly([(x+u*w,z+v*w) for u,v in [(0,.46),(.34,.33),(.51,.095),(.45,-.176),(.29,-.372),(0,-.52),(-.29,-.372),(-.45,-.176),(-.51,.095),(-.34,.33)]],nav)
    for l,c in [(.8,paper),(.74,nav),(.708,paper),(.585,nav),(.555,paper)]:oval(x,z,w*l,w*l,c)
    rect(x,z,w*.021,w*.58,nav)
    rect(x,z,w*.58,w*.021,nav)
    rect(x-w*.218,z,w*.016,w*.47,nav)
    rect(x,z,w*.644,w*.185,nav)
    label(x,z,w*.54,w*.121,'LANCIA',paper,4)
def shell(x,z,w):
    rect(x,z,w,w,red)
    for i in range(7):
        a,b=(i-3.5)*.367,(i-2.5)*.367
        poly([(x,z-w*.36),(x+.52*w*math.sin(a+.02),z+w*(math.cos(a+.02)*.78-.36)),(x+.52*w*math.sin(b-.02),z+w*(math.cos(b-.02)*.78-.36))],'#ffce17')
    rect(x,z-w*.33,w*.6,w*.16,red)
    label(x,z-w*.33,w*.56,w*.125,'Shell','#ffe24a')
def small(x,z,t,w,h):
    rect(x,z,w,h,nav)
    rect(x,z,w-.006,h-.006,paper)
    label(x,z,w*.83,h*.67,t,ink,2)
bands=[nav,cyan,nav,cyan,nav]
def ribbon(points,cols):
    for i,col in enumerate(cols):
        def edge(r):
            return [(x,a+(b-a)*r/len(cols)) for x,a,b in points]
        poly(edge(i)+edge(i+1)[::-1],col)
def interp(x,p):
    for (a,u),(b,v) in zip(p,p[1:]):
        if x<=b:
            t=max(0,(x-a)/(b-a))
            return u+(v-u)*t
    return p[-1][1]
def side(s):
    start(5000,1536,(-2.1,1.9,.15,1.38))
    a=[(-2.1,.71),(-1.9,.724),(-1.63,.716),(-1.46,.695),(-1.27,.653),(-1.12,.719),(-.96,.777),(-.79,.813),(-.51,.833),(-.1,.838),(.22,.844),(.44,.846),(.62,.834),(.81,.8),(1.01,.742),(1.21,.651),(1.52,.485),(1.9,.43)]
    b=[(-2.1,.639),(-1.9,.629),(-1.64,.602),(-1.48,.57),(-1.27,.49),(-1.01,.636),(-.82,.709),(-.58,.751),(-.28,.776),(.18,.785),(.39,.775),(.56,.747),(.73,.692),(.89,.614),(1.04,.506),(1.4,.33),(1.9,.3)]
    p=[(x,interp(x,a),interp(x,b)) for x in sorted(set(k for k,v in a+b))]
    poly([(x,y) for x,y,h in p]+[(1.9,1.39),(1,1.39),(.71,.875),(-.815,.887),(-.85,.88),(-1.9,.815),(-2.1,.789)],red)
    ribbon(p,bands)
    # Drop the door ribbon behind the wheel. The stripes from the C-pillar
    # continue over the pressed wing to the bumper without crossing it.
    poly([(1.26,.15),(1.26,.852),(1.9,.852),(1.9,.15)],red)
    poly([(1.012,1.38),(1.88,1.38),(1.88,.18),(1.788,.18),(1.706,.87),(1.406,.88)],paper)
    # Each row follows the five bands from the front of the pillar rearward.
    quarter=[
        (1.38, .978, .978, .978, .978, .978,1.106),
        (1.32,1.014,1.023,1.039,1.069,1.124,1.174),
        (1.20,1.087,1.114,1.148,1.189,1.242,1.311),
        (1.05,1.182,1.219,1.264,1.320,1.392,1.490),
        ( .95,1.246,1.290,1.342,1.408,1.494,1.614),
        ( .87,1.298,1.346,1.405,1.479,1.558,1.708),
        ( .69,1.411,1.467,1.534,1.613,1.711,1.896),
        ( .52,1.484,1.553,1.635,1.733,1.852,2.014),
        ( .15,1.540,1.638,1.766,1.914,2.082,2.290)]
    for i,c in enumerate(bands):
        poly([(row[i+1],row[0]) for row in quarter]+[(row[i+2],row[0]) for row in reversed(quarter)],c)
    if s==1:
        im2=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        im.paste(im2)
    def u(x):return x if s==-1 else -.2-x
    sport(u(.373),.545,.517)
    x=u(-.235)
    label(x,.519,.176,.346,'4',black,1)
    label(x,.291,.441,.067,'SESTRIERES',black,3)
    rect(x,.816,.49,.108,nav)
    label(x,.814,.232,.085,'PREP',paper,1)
    for e in [-1,1]:shell(x+.19*e,.816,.108)
    for i,t in enumerate(['SELÈNIA','CECOMP','sparco','brembo','TRW Sabelt','CHAMPION']):
        small(u(-.63),.608-i*.061,t,.173,.055)
    for i,t in enumerate(['SKF','BILSTEIN']):small(u(-.898),.603-i*.054,t,.148,.05)
    for i,t in enumerate(['D. AURIOL     A+','B. OCCELLI    A+']):
        x=u(-1.282)
        z=.783-i*.042
        label(x,z,.305,.032,t,paper,3)
        for k,c in enumerate(['#154ca5',paper,red]):rect(x-.214+.016*k,z,.016,.034,c)
    label(u(-1.751),.558,.355,.053,'MICHELIN',black,2,4 if s==1 else -4)
    for i,t in enumerate(['MAGNETI','MARELLI','WEBER','SELÈNIA']):
        small(u(-1.767),.436-i*.045,t,.154,.041)
    oval(u(-.497),.679,.081,.081,red)
    label(u(-.497),.679,.037,.044,'A',ink,2)
    for k in range(2):
        oval(u(-.888),.384-.054*k,.042,.042,'#ffcb13')
        label(u(-.888),.384-.054*k,.025,.025,'↑',ink,0)

    x=u(.795)
    for i in [-1,1]:
        for k in range(3):
            oval(x+.034*i,.362+.017*k,.054,.03,nav)
            oval(x+.034*i,.362+.017*k,.044,.022,paper)
        for k in range(4):
            oval(x+i*(.049+k*.01),.49-.016*k,.038,.033,nav)
            oval(x+i*(.049+k*.01),.49-.016*k,.031,.024,paper)
    for k,w in enumerate([.088,.106,.114,.11,.099,.075,.062,.054]):
        oval(x,.397+.02*k,w,.04,nav)
        oval(x,.397+.02*k,w-.01,.032,paper)
    for i in [-1,1]:oval(x+i*.011,.539,.008,.014,ink)
    label(x,.447,.092,.012,'MICHELIN',ink,2,-27)
    save('left' if s==-1 else 'right')
for s in [-1,1]:side(s)
start(2400,1800,(-.9,.9,-2.05,-.7))
for s in [-1,1]:
    edges=[(-2.05,.593,.675),(-1.89,.565,.648),(-1.61,.524,.63),(-1.34,.463,.613),(-1.113,.394,.596),(-.945,.332,.57),(-.83,.285,.536),(-.7,.222,.51)]
    poly([(s*b,x) for x,a,b in edges]+[(s*.91,-.7),(s*.91,-2.05)],red)
    for j,c in enumerate(bands):
        def edge(i):return [(s*(a+(b-a)*i/5),x) for x,a,b in edges]
        poly(edge(j)+edge(j+1)[::-1],c)
    label(.395*s,-1.936,.326,.047,'MICHELIN',ink,2)
    label(.382*s,-1.989,.185,.022,'MAGNETI MARELLI',ink,3)
for i in range(6):
    rect(0,-1.644+i*.021,1.013,.009,ink)
for i in range(5):rect(0,-1.057+i*.026,.715,.012,ink)
sport(0,-1.628,.604)
badge(0,-1.243,.31)
for w,c in [(.357,red),(.338,paper),(.318,red)]:
    poly([(.308+u*w,-1.257+v*w) for u,v in [(-.5,-.177),(-.48,.157),(-.23,.157),(-.165,.245),(.165,.245),(.23,.157),(.48,.157),(.5,-.177)]],c)
label(.308,-1.27,.292,.061,'RALLYE MONTE-CARLO',paper,3)
label(.308,-1.227,.235,.018,'1992      4      ACM',paper,0)
save('bonnet')
start(2048,2304,(-.75,.75,-.33,1.19))
for j,c in enumerate(bands+[red]*4+bands):
    rect(0,.841+j*.02,1.51,.0203,c)
sport(0,.66,.54)
badge(0,.222,.341)
save('roof')
def sign(name,t,fg,bg,f=0,w=1536,h=144,pad=.9):
    start(w,h,(0,1,0,1),bg)
    label(.5,.5,pad,.74,t,fg,f)
    save(name)
sign('visor','MARTINI RACING',paper,ink,2)
sign('wing','MARTINI RACING',nav,paper,2)
sign('lip','Fiat Lubrificanti',ink,paper,2)
sign('reg','TO  45703S',paper,black,3,736,176)
sign('hatch','LANCIA     Δ HF integrale',paper,black,2)
sign('tyre','MICHELIN',paper,'#232326',2,640,110)
sign('lens','CARELLO',ink,'#c1cad2',2,512,90)
sign('badge','HF',gold,ink,2,250,146)
sign('seat','sparco',paper,ink,2,420,112)
sign('sponsor','MICHELIN',ink,paper,2)
sign('rear','MARTINI',paper,ink,0,768,170)
