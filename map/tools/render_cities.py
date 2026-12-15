import sys, math, json
sys.path.insert(0,'/mnt/project-files/map/tools'); from cities import C
from PIL import Image, ImageDraw, ImageFont
OUT=sys.argv[1]; LABELS=sys.argv[2]=='1' if len(sys.argv)>2 else True
F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fnt=lambda s,b=False: ImageFont.truetype(FB if b else F,s)
base=Image.open('/mnt/project-files/map/stonksland-base-clean.png').convert('RGB')
W,H=2460,1870
img=Image.new('RGB',(W,H),(29,31,40)); img.paste(base,(0,0))
d=ImageDraw.Draw(img,'RGBA')
NAT={1:('BOMBLANDIA',(250,640)),2:('UNION OF SOVION',(680,520)),3:('ALTERAN',(1060,240)),4:('BELLARUS',(1325,235)),5:('KOINGRAD',(345,1005)),
 6:('NUENBERG',(640,700)),7:('ASVANII',(1075,610)),8:('FRANKISH REPUBLIC',(1250,720)),9:('GORDUNSTURN',(975,800)),10:('HAUSWITZ',(1140,975)),
 11:('BELKUKE',(1325,1018)),12:('SHARNHORST',(1060,1110)),13:('EVEREST AND NEW WETLANDS',(700,1330)),14:('WINCHESTER',(1290,1350)),15:('ALANDIC',(80,1268)),16:('ARADIC',(455,60))}
for n,(s,(x,y)) in NAT.items():
    f=fnt(30 if len(s)<16 else 24,True)
    d.text((x,y),s,font=f,fill=(255,255,255,120),anchor='mm',stroke_width=2,stroke_fill=(0,0,0,90))
def star(x,y,r,fill):
    pts=[(x+(r if i%2==0 else r*0.45)*math.cos(-math.pi/2+i*math.pi/5),y+(r if i%2==0 else r*0.45)*math.sin(-math.pi/2+i*math.pi/5)) for i in range(10)]
    d.polygon(pts,fill=fill,outline=(0,0,0),width=2)
for c in C:
    x,y,t=c['x'],c['y'],c['type']
    if t=='C':
        d.ellipse([x-13,y-13,x+13,y+13],fill=(0,0,0)); star(x,y,11,(255,215,0)); f=fnt(20,True)
    elif t=='M':
        d.ellipse([x-7,y-7,x+7,y+7],fill=(255,255,255),outline=(0,0,0),width=3); f=fnt(16,True)
    else:
        d.ellipse([x-4,y-4,x+4,y+4],fill=(255,255,255),outline=(0,0,0),width=2); f=fnt(13)
    if LABELS and not (c['nation']==5 and t!='C'):
        side=c.get('lab','r'); off={'C':15,'M':10,'T':7}[t]
        if c['nation']==5 and t=='M': f=fnt(13,True)
        pos={'r':((x+off,y),'lm'),'l':((x-off,y),'rm'),'t':((x,y-off),'md'),'b':((x,y+off),'ma')}[side]
        d.text(pos[0],c['name'],font=f,fill=(255,255,255) if t!='C' else (255,235,140),anchor=pos[1],stroke_width=3,stroke_fill=(0,0,0))
# Koingrad inset
IX0,IY0,IX1,IY1=195,640,505,990; SC=1.6
ins=img.crop((IX0,IY0,IX1,IY1)).resize((int((IX1-IX0)*SC),int((IY1-IY0)*SC)),Image.LANCZOS)
ins=Image.blend(ins,Image.fromarray(__import__('numpy').array(Image.open('/mnt/project-files/map/stonksland-base-clean.png').convert('RGB').crop((IX0,IY0,IX1,IY1)).resize(ins.size,Image.LANCZOS))),1.0)
INS_POS=(1890,1290)
img.paste(ins,INS_POS)
d=ImageDraw.Draw(img,'RGBA')
d.rectangle([INS_POS[0]-3,INS_POS[1]-3,INS_POS[0]+ins.width+3,INS_POS[1]+ins.height+3],outline='white',width=3)
d.rectangle([IX0,IY0,IX1,IY1],outline=(255,255,255,160),width=2)
d.text((IX1-4,IY1-4),'inset',font=fnt(14,True),fill='white',anchor='rd')
ISIDE={'Kalinenberg':'l','Vänersborg':'l','Henån':'l','Munkedal':'t','Gunnarn':'b','Køge':'l','Orust':'l','Borås':'r','Visby':'l','Söderhamn':'b',
 'Solna':'l','Malmö':'r','Gothenburg':'r','Mölndal':'b','Åsa':'l','Hovås':'b','Barnarp':'r','Jönköping':'r','Varberg':'r','Taberg':'r','Fårö':'l','Nar':'r',
 'Helsingborg':'r','Koingrad':'t','Rønne':'r','Stege':'r','Nysted':'l','Höllviken':'b','Rødby':'b','Binz':'r','City Rügen':'b'}
for c in C:
    if c['nation']!=5: continue
    x=INS_POS[0]+(c['x']-IX0)*SC; y=INS_POS[1]+(c['y']-IY0)*SC; t=c['type']
    if t=='C': d.ellipse([x-12,y-12,x+12,y+12],fill=(0,0,0)); star(x,y,10,(255,215,0)); f=fnt(17,True)
    elif t=='M': d.ellipse([x-6,y-6,x+6,y+6],fill='white',outline='black',width=2); f=fnt(14,True)
    else: d.ellipse([x-4,y-4,x+4,y+4],fill='white',outline='black',width=2); f=fnt(12)
    side=ISIDE.get(c['name'],'r'); off=9
    pos={'r':((x+off,y),'lm'),'l':((x-off,y),'rm'),'t':((x,y-off),'md'),'b':((x,y+off),'ma')}[side]
    d.text(pos[0],c['name'],font=f,fill=(255,235,140) if t=='C' else 'white',anchor=pos[1],stroke_width=3,stroke_fill='black')
d.text((INS_POS[0]+8,INS_POS[1]+6),'Koingrad (x1.6)',font=fnt(18,True),fill='white',stroke_width=3,stroke_fill='black')
# legend
px=1890; y=40
d.text((px,y),'Stonksland, 1800',font=fnt(36,True),fill='white'); y+=50
d.text((px,y),'Cities and towns: base map for war maps',font=fnt(20),fill=(190,190,200)); y+=48
for kind,s in (('C','Capital'),('M','City'),('T','Town')):
    cx,cy=px+18,y+12
    if kind=='C': d.ellipse([cx-13,cy-13,cx+13,cy+13],fill=(0,0,0)); star(cx,cy,11,(255,215,0))
    elif kind=='M': d.ellipse([cx-7,cy-7,cx+7,cy+7],fill='white',outline='black',width=3)
    else: d.ellipse([cx-4,cy-4,cx+4,cy+4],fill='white',outline='black',width=2)
    d.text((px+48,y),s,font=fnt(20),fill='white'); y+=38
y+=16
d.text((px,y),'Scale',font=fnt(20,True),fill='white'); y+=34
px200=200/1.5
d.line([px,y,px+px200,y],fill='white',width=5)
for t in (0,.5,1): d.line([px+px200*t,y-8,px+px200*t,y+8],fill='white',width=3)
d.text((px+px200+12,y-11),'200 km (1 px = 1.5 km)',font=fnt(17),fill='white'); y+=44
d.text((px,y),'Capitals',font=fnt(20,True),fill='white'); y+=32
names={1:'Bomblandia',2:'Sovion',3:'Alteran',4:'Bellarus',5:'Koingrad',6:'Nuenberg',7:'Asvanii',8:'Frankish Rep.',9:'Gordunsturn',10:'Hauswitz',11:'Belkuke',12:'Sharnhorst',13:'Everest & N.W.',14:'Winchester'}
for n,s in names.items():
    cap=[c['name'] for c in C if c['nation']==n and c['type']=='C']
    d.text((px,y),s,font=fnt(17),fill=(190,190,200)); d.text((px+175,y),cap[0] if cap else '-',font=fnt(17,True),fill=(255,235,140)); y+=27
y+=18
d.multiline_text((px,y),'Positions: the dots on the GM\'s pre-war\nregions map, road map and Koingrad city\nmap, lined up on the nation map. Towns\nadded where a nation had no dots.\nNames are mediator proposals in each\nnation\'s naming style unless already in\nthe lore. See stonksland-cities-1800.md.',font=fnt(16),fill=(170,170,180),spacing=5)
img.save(OUT)
