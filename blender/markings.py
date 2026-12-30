import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,math
P=Path(__file__).parent/'textures'
ink='#13171e';fog='#ece7d9';tomato='#fa4023';amber='#ffb433';gray='#455059';blue='#153059'
image=Image.new('RGB',(2048,2048),ink)
draw=ImageDraw.Draw(image)
regions={}
def zone(name,x,y,w,h,bg=ink):
    regions[name]=[(x+.5)/2048,1-(y+h-.5)/2048,(x+w-.5)/2048,1-(y+.5)/2048]
    draw.rectangle((x,y,x+w-1,y+h-1),bg)
def text(x,y,t,size,c=fog,font='arialbd'):
    draw.text((x,y),t,c,font=ImageFont.truetype('C:/Windows/Fonts/'+font+'.ttf',size),anchor='mm')
for j,(unit,ticks,num) in enumerate([('RPM   x 1000',9,list(range(10))),('km/h',10,list(range(0,201,20))),('ACQUA',5,[40,60,80,100,120,140]),('OLIO   bar',5,[0,2,4,6,8,10]),('TURBO',5,[-1,0,1,2,3,4]),('VOLT',4,[8,10,12,14,16])]):
    if j!=2:continue
    x=256+512*(j%4);y=256+512*(j//4)
    zone(str(j),x-255,y-255,510,510,'#0e1116')
    def at(t,r):
        a=math.radians(138+t*264)
        return x+r*math.cos(a),y+r*math.sin(a)
    for k in range(ticks*5+1):
        col=tomato if k>ticks*4 and j!=1 else fog
        draw.line([at(k/(ticks*5),233),at(k/(ticks*5),199 if k%5==0 else 214)],col,7 if k%5==0 else 4)
    for i,n in enumerate(num):
        text(*at(i/ticks,165),str(n),42 if j!=1 else 34,tomato if i>ticks*.8 and j!=1 else fog)
    text(x,y+128,'VEGLIA',27,fog,'arialbi')
    text(x,y+88,unit,25,amber)
    if j in [0,1]:text(x,y-84,'HF' if not j else 'LANCIA',29,tomato if not j else fog,'arialbi')
zone('plate',1028,850,1016,148,blue)
text(1536,929,'MARTINI   RACING',99,fog,'arialbi')
zone('route',1030,1030,510,756,'#eae5d8')
text(1284,1087,'MONTE-CARLO   /   92',35,ink,'arialbi')
for i,(km,notes) in enumerate([('0.00','D4    120'),('0.48','S3+   80'),('1.25','D2    150'),('2.34','S5    300'),('3.12','D3-    70'),('4.36','S2    100')]):
    y=1180+i*99
    draw.line([(1045,y-50),(1526,y-50)],'#899299',3)
    text(1112,y,km,32,gray)
    text(1383,y,notes,46,ink if i!=2 else '#bd2218','arialbi')
    draw.line([(1254,y+22),(1254,y-21),(1274 if i%2==0 else 1234,y-21)],ink,6)
zone('belt',5,1684,1000,218,blue)
text(505,1805,'Sabelt',183,'#f8c335','arialbi')
zone('intercom',1030,1802,1004,224,'#10151d')
text(1532,1917,'SPARCO   /   INTERCOM',74,fog,'arialbi')
zone('fire',5,1920,1000,121,fog)
text(505,1983,'FIRE   •   SISTEMA ANTINCENDIO',48,'#bb1713')
# Artwork for the period bar display and the co-driver electronics.
zone('marelli',1,1,1021,509,'#080b0f')
dull='#735937';orange='#e68d37'; cream='#e8dfb5'
for i in range(72):
    a=math.radians(191+1.94*i)
    x=447+376*math.cos(a)
    y=438+347*math.sin(a)
    color=amber if i<9 else dull if i<57 else '#a3361b'
    draw.line([(x,y),(447+325*math.cos(a),438+302*math.sin(a))],color,10)
    if i%8==0:
        text(447+284*math.cos(a),438+263*math.sin(a),str(i//8),31,cream)
for j,(x,y,w,t) in enumerate([(200,330,328,'1 050'),(552,330,176,'0'),(792,170,182,'84'),(792,330,182,'4.1')]):
    draw.rounded_rectangle((x,y,x+w,y+104),4,'#352f20',outline='#695733',width=4)
    text(x+w*.5,y+54,t,79,cream,'consolab')
text(363,308,'GIRI / MIN',23,cream)
text(635,307,'km/h',23,cream)
text(884,147,'ACQUA',22,cream)
text(883,308,'OLIO',22,cream)
text(513,478,'MAGNETI    MARELLI',26,cream,'arialbi')
zone('team',1538,4,508,133,'#101217')
# The white Lancia lettering is visible next to the gauge in the Monte-Carlo onboard.
font=ImageFont.truetype('C:/Windows/Fonts/timesbd.ttf',94)
draw.text((1792,65),'LANCIA',font=font,fill='#f4f2dc',anchor='mm',stroke_width=1)
draw.line([(1592,106),(1992,106)],'#dedac7',5)
draw.line([(1601,114),(1983,114)],'#bab7a9',2)
zone('works',1538,149,508,308,'#0c1020')
for i,c in enumerate(['#244194','#58b2df','#c01425','#58b2df','#244194']):
    y=180+52*i
    draw.rectangle((1552,y,2030,y+23),c)
for i,t in enumerate(['MARTINI','RACING']):
    y=236+136*i
    draw.rectangle((1595,y-50,1989,y+49),'#0a0c11')
    text(1792,y,t,93,'#f9f8ed','impact')
zone('momo',1552,1540,488,196,'#13161b')
text(1796,1641,'momo',119,'#f6c229','arialbd')
zone('fuses',1552,1040,480,480,'#191b1d')
for j,items in enumerate([['ACC','TRIP','IGN','AUX'],['FAN 1','FAN 2','LUCI','POMPA'],['OIL','ECU','STOP','RADIO'],['ACQUA','FARI','PILOTA','MAPPA'],['START','COIL','RESET','FUEL']]):
    for i,name in enumerate(items):
        x=1564+115*i;y=1053+j*90
        draw.rectangle((x,y,x+114,y+90),outline=fog,width=3)
        text(x+57,y+45,name,23)
zone('navigator',1027,516,1018,314,'#141012')
for i,t in enumerate(['TEMPO','TOTALE','PARZIALE','MEDIA','AZZERA']):
    x=1051+i*194
    draw.rectangle((x,537,x+192,809),outline='#be8050',width=3)
    text(x+96,582,t,30,'#f6ab64')
    for j in range(4):text(x+95,644+j*41,['START','DIST','SPLIT','CLEAR'][(i+j)%4],22,'#cd895f')
zone('trip',3,1027,1018,638,'#171315')
draw.rectangle((49,1091,975,1440),'#0a080a',outline='#785d54',width=6)
text(505,1280,'003.12',238,'#e56a42','consolab')
text(511,1540,'TRIP   •   PARZIALE',59,'#dcc4b5')

image.save(P/'instruments.png')
(P/'instruments.json').write_text(json.dumps(regions)+'\n',encoding='utf-8',newline='\r\n')
