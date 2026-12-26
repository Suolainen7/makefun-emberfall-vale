#!/usr/bin/env python3
"""Render dossier screenshots of Emberfall Vale with Pillow.

The build environment's headless Chromium is blocked by policy, so these
images are program-rendered equivalents of the game's staged scenes
(same world layout, palette, HUD and quest states as game/index.html
#shot=1..4), NOT browser captures. Re-capture in a real browser before
submitting if possible: open game/index.html#shot=1 .. #shot=4.
"""
import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

rng = random.Random(20261226)
W, H, VW, VH = 3400, 2500, 1280, 800
TOWN=(760,1660); LIGHT=(2960,1960); CASTLE=(2620,620); SUMMIT=(560,420)
FOREST=(1750,1180); LAKE=(2050,1780,430,250); WINDMILL=(1180,980); HARBOR=(2620,2140)
RIVER=[(1500,-60),(1620,420),(1450,820),(1660,1240),(1900,1560),(2050,1780)]
ROADS=[(TOWN,WINDMILL),(WINDMILL,FOREST),(FOREST,CASTLE),(TOWN,FOREST),
       (FOREST,HARBOR),(HARBOR,LIGHT),(TOWN,SUMMIT),(CASTLE,SUMMIT)]
SERIF="/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIFB="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
def F(s,b=False): return ImageFont.truetype(SERIFB if b else SERIF,s)
def dist(x1,y1,x2,y2): return math.hypot(x2-x1,y2-y1)
def river_dist(x,y):
    m=1e9
    for (ax,ay),(bx,by) in zip(RIVER,RIVER[1:]):
        dx,dy=bx-ax,by-ay; t=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy)))
        m=min(m,dist(x,y,ax+dx*t,ay+dy*t))
    return m
def road_dist(x,y):
    m=1e9
    for (ax,ay),(bx,by) in ROADS:
        dx,dy=bx-ax,by-ay; t=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy)))
        m=min(m,dist(x,y,ax+dx*t,ay+dy*t))
    return m
def is_water(x,y):
    return ((x-LAKE[0])/LAKE[2])**2+((y-LAKE[1])/LAKE[3])**2<1 or river_dist(x,y)<52
# value-noise field, pre-rendered small and upscaled
_noise=Image.new('L',(90,66))
_noise.putdata([rng.randrange(256) for _ in range(90*66)])
_noise=_noise.resize((W,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(30))
NP=_noise.load()
def elevation(x,y):
    e=NP[int(x)%W,int(y)%H]/255*0.45
    e+=max(0,1-dist(x,y,*SUMMIT)/900)*0.85
    e+=max(0,1-dist(x,y,*CASTLE)/650)*0.45
    e+=max(0,min(1,(420-y)/420))*0.25
    return min(1.25,e)

def paint_terrain():
    img=Image.new('RGB',(W,H)); d=ImageDraw.Draw(img); T=20
    for y in range(0,H,T):
        for x in range(0,W,T):
            cx,cy=x+T/2,y+T/2; e=elevation(cx,cy); n=NP[int(cx),int(cy)]/255
            if is_water(cx,cy): c=(29,95,138) if river_dist(cx,cy)<26 else (42,118,168) if n>0.55 else (37,107,153)
            elif e>0.92: c=(238,243,248) if n>0.5 else (221,231,240)
            elif e>0.72: c=(141,143,163) if n>0.5 else (124,126,146)
            elif e>0.58: c=(168,163,126) if n>0.5 else (152,146,110)
            else:
                lake_d=((cx-LAKE[0])/(LAKE[2]+70))**2+((cy-LAKE[1])/(LAKE[3]+70))**2
                if lake_d<1 or river_dist(cx,cy)<86: c=(227,207,158) if n>0.5 else (216,194,140)
                elif n>0.62: c=(77,143,78)
                elif n>0.45: c=(87,163,86)
                elif n>0.30: c=(99,178,94)
                else: c=(111,188,102)
            d.rectangle([x,y,x+T,y+T],fill=c)
    for i in range(2600):
        x,y=rng.random()*W,rng.random()*H
        if is_water(x,y) or elevation(x,y)>0.6: continue
        d.ellipse([x-2,y-2,x+2,y+2],fill=[(255,255,255),(255,215,232),(255,232,154),(201,184,255)][i%4])
    for (ax,ay),(bx,by) in ROADS:
        mx,my=(ax+bx)/2+(rng.random()-0.5)*260,(ay+by)/2+(rng.random()-0.5)*260
        pts=[]
        for i in range(41):
            t=i/40; pts.append(((1-t)**2*ax+2*(1-t)*t*mx+t*t*bx,(1-t)**2*ay+2*(1-t)*t*my+t*t*by))
        d.line(pts,fill=(201,171,114),width=34,joint='curve')
        d.line(pts,fill=(222,192,138),width=26,joint='curve')
    d.ellipse([TOWN[0]-150,TOWN[1]-150,TOWN[0]+150,TOWN[1]+150],fill=(217,201,163),outline=(183,163,124),width=5)
    d.rectangle([HARBOR[0]-16,HARBOR[1]-10,HARBOR[0]+16,HARBOR[1]+180],fill=(138,98,56))
    return img
TERRAIN=paint_terrain()

trees=[];rocks=[];houses=[];lamps=[]
for i in range(1500):
    x,y=40+rng.random()*(W-80),40+rng.random()*(H-80); e=elevation(x,y)
    if is_water(x,y) or road_dist(x,y)<46: continue
    foresty=dist(x,y,*FOREST)<620
    if e<0.62 and rng.random()<(0.92 if foresty else 0.34): trees.append((x,y,0.75+rng.random()*0.7,rng.random()))
    elif e>=0.55 and rng.random()<0.5: rocks.append((x,y,0.6+rng.random()*1.1))
roofs=[(181,80,60),(201,111,59),(122,95,160),(63,125,140),(168,67,92)]
for i in range(14):
    a=i/14*math.pi*2; r=185+(i%3)*95
    houses.append((TOWN[0]+math.cos(a)*r,TOWN[1]+math.sin(a)*r*0.82,74+rng.random()*36,58+rng.random()*26,roofs[i%5]))
houses += [(HARBOR[0]-170,HARBOR[1]-60,96,70,roofs[3]),(HARBOR[0]+180,HARBOR[1]-90,84,62,roofs[0])]
for p in [TOWN,WINDMILL,FOREST,HARBOR,LIGHT,CASTLE]:
    for i in range(4): lamps.append((p[0]+math.cos(i*1.7)*95,p[1]+math.sin(i*1.7)*80))
crystals=[(FOREST[0]+math.cos(i/5*math.pi*2)*(210+i*55),FOREST[1]+math.sin(i/5*math.pi*2)*(170+i*40)) for i in range(5)]

def shadow(d,x,y,rx,ry): d.ellipse([x-rx,y-ry,x+rx,y+ry],fill=(30,55,35))
def label(d,x,y,txt,col=(255,255,255)):
    f=F(17,True); w=d.textlength(txt,font=f)+22
    d.rounded_rectangle([x-w/2,y-15,x+w/2,y+12],13,fill=(10,16,30))
    d.text((x,y-11),txt,font=f,fill=col,anchor='ma')
def draw_tree(d,t):
    x,y,s,hue=t; shadow(d,x,y+4,20*s,7*s)
    d.rectangle([x-3*s,y-16*s,x+3*s,y+2*s],fill=(110,76,40))
    cols=[(217,130,43),(232,163,61),(242,188,87)] if hue>0.82 else [(46,107,52),(60,133,66),(79,166,83)]
    for i in range(3):
        r=(24-i*5)*s; cx,cy=x+(i-1)*9*s,y-(26+i*13)*s
        d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=cols[i])
def draw_house(d,h,night):
    x,y,w,hh,roof=h; shadow(d,x,y+hh/2,w*0.62,12)
    d.rectangle([x-w/2,y-hh/2,x+w/2,y+hh/2],fill=(242,228,200))
    d.polygon([(x-w/2-10,y-hh/2+4),(x,y-hh/2-34),(x+w/2+10,y-hh/2+4)],fill=roof)
    d.rounded_rectangle([x-10,y+hh/2-34,x+10,y+hh/2],8,fill=(122,74,38))
    win=(255,217,77) if night>0.35 else (159,198,216)
    d.rectangle([x-w/2+12,y-12,x-w/2+27,y+3],fill=win)
    d.rectangle([x+w/2-27,y-12,x+w/2-12,y+3],fill=win)
def draw_player(d,x,y):
    shadow(d,x,y+6,18,6)
    d.rectangle([x-11,y-12,x-3,y+4],fill=(49,69,110)); d.rectangle([x+3,y-12,x+11,y+4],fill=(49,69,110))
    d.polygon([(x-16,y-4),(x-13,y-42),(x,y-48),(x+13,y-42),(x+16,y-4),(x,y+2)],fill=(38,82,94))
    d.rectangle([x-13,y-24,x+13,y-19],fill=(232,178,61))
    d.ellipse([x-12,y-66,x+12,y-42],fill=(242,201,154))
    d.polygon([(x-13,y-58),(x,y-80),(x+13,y-58),(x+8,y-52),(x-8,y-52)],fill=(38,82,94))
    d.line([(x-4,y-44),(x-24,y-34),(x-31,y-24)],fill=(192,57,43),width=6)
    d.line([(x+12,y-30),(x+52,y-44)],fill=(223,231,238),width=5)
    d.line([(x+8,y-36),(x+16,y-24)],fill=(201,162,77),width=5)
def draw_cart(d,x,y,a):
    c,s=math.cos(a),math.sin(a)
    def P(px,py): return (x+px*c-py*s,y+px*s+py*c)
    shadow(d,x,y+16,52,13)
    for wx,wy in [(-30,-24),(30,-24),(-30,24),(30,24)]:
        px,py=P(wx,wy); d.ellipse([px-13,py-13,px+13,py+13],fill=(58,63,74))
        d.ellipse([px-5,py-5,px+5,py+5],fill=(201,162,77))
    d.polygon([P(-46,-26),P(46,-26),P(46,26),P(-46,26)],fill=(140,45,68))
    d.polygon([P(16,-20),P(42,-20),P(42,20),P(16,20)],fill=(242,212,146))
    d.polygon([P(20,-15),P(37,-15),P(37,15),P(20,15)],fill=(143,208,232))
    d.polygon([P(-42,-19),P(-12,-19),P(-12,19),P(-42,19)],fill=(90,70,50))
def draw_lighthouse(d):
    x,y=LIGHT; shadow(d,x,y+10,66,15)
    for i in range(5):
        w=58-i*6; d.rectangle([x-w/2,y-40-(i+1)*38+38,x+w/2,y-40-i*38+38],fill=(192,57,43) if i%2==0 else (232,226,212))
    d.rectangle([x-16,y-268,x+16,y-236],fill=(255,217,77))
    d.polygon([(x-26,y-268),(x,y-298),(x+26,y-268)],fill=(58,63,74))
    label(d,x,y+38,'Emberlight Lighthouse')
def draw_castle(d,night):
    x,y=CASTLE; shadow(d,x,y+26,190,26)
    d.rectangle([x-150,y-120,x+150,y+30],fill=(154,160,180))
    for i in range(10): d.rectangle([x-150+i*32,y-142,x-130+i*32,y-118],fill=(135,142,166))
    for sx in (-150,150):
        d.rectangle([x+sx-34,y-210,x+sx+34,y+30],fill=(167,173,192))
        d.polygon([(x+sx-44,y-206),(x+sx,y-272),(x+sx+44,y-206)],fill=(91,111,166))
        d.polygon([(x+sx,y-272),(x+sx+30,y-262),(x+sx,y-250)],fill=(255,217,77))
    d.rounded_rectangle([x-34,y-70,x+34,y+30],16,fill=(74,50,32))
    win=(255,217,77) if night>0.35 else (207,224,234)
    for wx in (-104,-58,58,104): d.rectangle([x+wx-8,y-92,x+wx+8,y-68],fill=win)
    label(d,x,y+66,'Castle Brightmere')
def draw_beacon(d,lit):
    x,y=SUMMIT; shadow(d,x,y+10,60,13)
    d.polygon([(x-44,y+6),(x-18,y-66),(x+18,y-66),(x+44,y+6)],fill=(124,126,146))
    d.rectangle([x-26,y-84,x+26,y-64],fill=(90,70,50))
    if lit:
        glow=Image.new('RGBA',d._image.size,(0,0,0,0)); gd=ImageDraw.Draw(glow)
        for r,a in [(190,40),(120,70),(60,110)]:
            gd.ellipse([x-r,y-110-r,x+r,y-110+r],fill=(255,150,50,a))
        d._image.paste(Image.alpha_composite(d._image.convert('RGBA'),glow).convert('RGB'),(0,0))
        d.ellipse([x-22,y-146,x+22,y-70],fill=(255,140,46))
        d.ellipse([x-12,y-124,x+12,y-76],fill=(255,217,77))
    label(d,x,y+40,'Summit Beacon')
def draw_windmill(d,night):
    x,y=WINDMILL; shadow(d,x,y+8,60,14)
    d.polygon([(x-38,y),(x-24,y-128),(x+24,y-128),(x+38,y)],fill=(232,220,192))
    d.polygon([(x-32,y-124),(x,y-162),(x+32,y-124)],fill=(140,90,59))
    d.rounded_rectangle([x-11,y-40,x+11,y],9,fill=(122,74,38))
    for i in range(4):
        a=i*math.pi/2+0.6
        ex,ey=x+math.cos(a)*86,y-132+math.sin(a)*86
        d.line([(x,y-132),(ex,ey)],fill=(244,236,216),width=15)
        d.line([(x,y-132),(ex,ey)],fill=(154,124,80),width=2)
    d.ellipse([x-8,y-140,x+8,y-124],fill=(110,76,40))
    label(d,x,y+34,'Old Windmill')
def draw_fountain(d):
    x,y=TOWN; shadow(d,x,y+16,66,16)
    d.ellipse([x-64,y-30,x+64,y+30],fill=(185,196,204))
    d.ellipse([x-54,y-26,x+54,y+20],fill=(63,143,194))
    d.rectangle([x-6,y-46,x+6,y-2],fill=(213,221,226))
    d.ellipse([x-24,y-56,x+24,y-36],fill=(213,221,226))
    for i in range(-2,3):
        d.arc([x+i*20-14,y-84,x+i*20+16,y-4],200,340,fill=(200,235,255),width=3)
def draw_npc(d,x,y,cloak,name):
    shadow(d,x,y+4,17,6)
    d.polygon([(x-14,y+2),(x-11,y-34),(x,y-40),(x+11,y-34),(x+14,y+2)],fill=cloak)
    d.ellipse([x-11,y-55,x+11,y-33],fill=(242,201,154))
    d.pieslice([x-11,y-56,x+11,y-34],180,360,fill=(232,226,212))
    if name: label(d,x,y-78,name,(255,232,154))
def draw_crystal(d,x,y):
    glow=Image.new('RGBA',d._image.size,(0,0,0,0)); gd=ImageDraw.Draw(glow)
    for r,a in [(58,45),(34,80)]:
        gd.ellipse([x-r,y-26-r,x+r,y-26+r],fill=(255,150,50,a))
    d._image.paste(Image.alpha_composite(d._image.convert('RGBA'),glow).convert('RGB'),(0,0))
    d.polygon([(x,y-58),(x+15,y-26),(x,y+2),(x-15,y-26)],fill=(255,154,46))
    d.polygon([(x,y-58),(x+15,y-26),(x,y-26)],fill=(255,217,77))
def draw_slime(d,x,y):
    shadow(d,x,y+6,24,7)
    d.pieslice([x-24,y-32,x+24,y+8],180,360,fill=(105,194,78))
    d.rectangle([x-24,y-12,x+24,y+4],fill=(105,194,78))
    d.ellipse([x-11,y-18,x-5,y-11],fill=(29,51,32)); d.ellipse([x+5,y-18,x+11,y-11],fill=(29,51,32))

def panel(d,x,y,w,h):
    d.rounded_rectangle([x,y,x+w,y+h],14,fill=(12,18,36),outline=(150,125,70),width=2)
def minimap(img,d,mx,my,mw,mh,px,py,qx,qy,show_crystals=False):
    panel(d,mx-8,my-8,mw+16,mh+16)
    thumb=TERRAIN.resize((mw,mh))
    img.paste(thumb,(mx,my)); d=ImageDraw.Draw(img)
    def M(x,y): return (mx+x/W*mw,my+y/H*mh)
    for name,p in [('Town',TOWN),('Light',LIGHT),('Castle',CASTLE),('Beacon',SUMMIT),('Wood',FOREST)]:
        x,y=M(*p); d.ellipse([x-3,y-3,x+3,y+3],fill=(255,255,255))
        d.text((x+6,y-6),name,font=F(11,True),fill=(10,16,30))
    if show_crystals:
        for cx,cy in crystals:
            x,y=M(cx,cy); d.polygon([(x,y-6),(x+6,y),(x,y+6),(x-6,y)],fill=(255,154,46))
    a=M(px,py); b=M(qx,qy)
    for i in range(14):
        t0,t1=i/14,(i+0.55)/14
        d.line([(a[0]+(b[0]-a[0])*t0,a[1]+(b[1]-a[1])*t0),(a[0]+(b[0]-a[0])*t1,a[1]+(b[1]-a[1])*t1)],fill=(255,217,77),width=3)
    d.ellipse([a[0]-6,a[1]-6,a[0]+6,a[1]+6],fill=(255,255,255),outline=(192,57,43),width=3)
    d.polygon([(b[0],b[1]-14),(b[0]+7,b[1]-7),(b[0],b[1]),(b[0]-7,b[1]-7)],fill=(255,217,77))
    return d
def hud(img,quest,title,hint,px,py,qx,qy,clock,coins,msg=None,crys=False):
    d=ImageDraw.Draw(img)
    panel(d,22,20,392,104)
    d.text((42,34),f'* QUEST {quest} / 5',font=F(15,True),fill=(255,217,120))
    d.text((42,56),title,font=F(23,True),fill=(255,255,255))
    d.text((42,90),hint,font=F(15),fill=(220,225,235))
    panel(d,VW-196,20,174,52)
    d.text((VW-109,34),clock,font=F(22,True),fill=(255,255,255),anchor='ma')
    d=minimap(img,d,VW-238,86,216,158,px,py,qx,qy,crys)
    panel(d,22,VH-104,300,82)
    d.text((40,VH-92),'♥ HEALTH',font=F(14,True),fill=(255,179,171))
    d.rounded_rectangle([134,VH-88,302,VH-75],6,fill=(70,80,95))
    d.rounded_rectangle([134,VH-88,134+168*0.92,VH-75],6,fill=(224,82,82))
    d.text((40,VH-62),'⚡ STAMINA',font=F(14,True),fill=(191,232,176))
    d.rounded_rectangle([134,VH-60,302,VH-47],6,fill=(70,80,95))
    d.rounded_rectangle([134,VH-60,134+168*0.78,VH-47],6,fill=(105,194,78))
    d.text((40,VH-38),f'◉ {coins} coins',font=F(19,True),fill=(255,217,120))
    d.text((VW-24,VH-38),'WASD move · Shift sprint · E interact · Click sword · M map',
           font=F(15),fill=(235,238,245),anchor='ra')
    if msg:
        panel(d,VW/2-430,VH-182,860,54)
        d.text((VW/2,VH-166),msg,font=F(20,True),fill=(255,255,255),anchor='ma')
    return img

def scene(cx,cy,night,warm,draw_world):
    camx=max(0,min(W-VW,cx-VW//2)); camy=max(0,min(H-VH,cy-VH//2))
    img=TERRAIN.crop((camx,camy,camx+VW,camy+VH)).copy()
    d=ImageDraw.Draw(img)
    # shift world->screen by translating draw calls via wrapper image
    world=Image.new('RGB',(W,H)); world.paste(TERRAIN,(0,0))
    wd=ImageDraw.Draw(world)
    draw_world(wd)
    img=world.crop((camx,camy,camx+VW,camy+VH))
    if warm>0:
        ov=Image.new('RGB',(VW,VH),(255,140,60)); img=Image.blend(img,ov,warm*0.16)
    if night>0.3:
        ov=Image.new('RGB',(VW,VH),(12,20,58)); img=Image.blend(img,ov,night*0.42)
        d=ImageDraw.Draw(img)
        for i in range(90):
            sx,sy=(i*167.3)%VW,(i*89.7)%(VH*0.55)
            d.rectangle([sx,sy,sx+2,sy+2],fill=(255,255,255))
        d.ellipse([VW-177,59,VW-123,113],fill=(245,242,220))
        d.ellipse([VW-161,55,VW-115,101],fill=(40,52,96))
    # vignette
    vig=Image.new('L',(VW,VH),0); vd=ImageDraw.Draw(vig)
    vd.ellipse([-260,-190,VW+260,VH+190],fill=255)
    vig=vig.filter(ImageFilter.GaussianBlur(120))
    img=Image.composite(img,Image.new('RGB',(VW,VH),(5,8,20)),vig)
    return img

def base_objects(d,night,skip_crystals=()):
    items=[]
    for t in trees: items.append((t[1],lambda d,t=t:draw_tree(d,t)))
    for r in rocks:
        items.append((r[1],lambda d,r=r:(shadow(d,r[0],r[1]+3,18*r[2],6*r[2]),
            d.polygon([(r[0]-20*r[2],r[1]),(r[0]-8*r[2],r[1]-24*r[2]),(r[0]+10*r[2],r[1]-30*r[2]),(r[0]+21*r[2],r[1])],fill=(141,143,163)))))
    for h in houses: items.append((h[1]+h[3]/2,lambda d,h=h:draw_house(d,h,night)))
    for i,c in enumerate(crystals):
        if i not in skip_crystals: items.append((c[1],lambda d,c=c:draw_crystal(d,*c)))
    items.append((TOWN[1]+20,lambda d:draw_fountain(d)))
    items.append((TOWN[1]-30,lambda d:draw_npc(d,TOWN[0],TOWN[1]-40,(122,95,160),'Elder Maren')))
    items.append((LIGHT[1]+30,lambda d:draw_npc(d,LIGHT[0]-84,LIGHT[1]+16,(181,80,60),'Keeper Tobin')))
    items.append((CASTLE[1]+180,lambda d:draw_npc(d,CASTLE[0]+86,CASTLE[1]+150,(91,111,166),'Warden')))
    items.append((WINDMILL[1],lambda d:draw_windmill(d,night)))
    items.append((LIGHT[1],lambda d:draw_lighthouse(d)))
    items.append((CASTLE[1]+30,lambda d:draw_castle(d,night)))
    return items
def finish(items,d):
    for _,fn in sorted(items,key=lambda z:z[0]): fn(d)

# shot 1 — title over town at dusk
def world1(d):
    items=base_objects(d,0.25)
    items.append((SUMMIT[1],lambda d:draw_beacon(d,False)))
    items.append((TOWN[1]+166,lambda d:draw_cart(d,TOWN[0]+150,TOWN[1]+150,-0.4)))
    items.append((TOWN[1]+156,lambda d:draw_player(d,TOWN[0],TOWN[1]+150)))
    finish(items,d)
img=scene(TOWN[0],TOWN[1]+150,0.12,0.9,world1)
d=ImageDraw.Draw(img)
d.text((VW/2,128),'*  A  T I N Y   O P E N   W O R L D  *',font=F(21,True),fill=(255,217,120),anchor='ma')
d.text((VW/2,162),'EMBERFALL VALE',font=F(96,True),fill=(255,246,223),anchor='ma',
       stroke_width=2,stroke_fill=(40,30,20))
d.text((VW/2,282),'Gather the ember crystals. Kindle the lighthouse. Light the summit beacon.',
       font=F(24),fill=(255,255,255),anchor='ma')
d.text((VW/2,578),'—  Click or press Enter to begin  —',font=F(30,True),fill=(255,217,120),anchor='ma')
panel(d,VW/2-470,636,940,118)
d.text((VW/2,656),'WASD / Arrows — explore the valley      Shift — sprint      E — talk · drive the steam-cart',
       font=F(20,True),fill=(255,255,255),anchor='ma')
d.text((VW/2,692),'Mouse + Click — swing your sword      M — map of the vale      P — pause',
       font=F(20,True),fill=(255,255,255),anchor='ma')
d.text((VW/2,724),'One file · fully offline · every tree, road and sunset drawn by code',
       font=F(16),fill=(200,205,215),anchor='ma')
img.save('screenshots/shot1-title-town.png')

# shot 2 — crystal hunt in Whisperwood, midday
def world2(d):
    items=base_objects(d,0,skip_crystals=(0,1))
    items.append((SUMMIT[1],lambda d:draw_beacon(d,False)))
    for sx,sy in [(FOREST[0]+60,FOREST[1]+210),(FOREST[0]-300,FOREST[1]-40),(FOREST[0]+330,FOREST[1]+90)]:
        items.append((sy,lambda d,sx=sx,sy=sy:draw_slime(d,sx,sy)))
    items.append((FOREST[1]+156,lambda d:draw_player(d,FOREST[0]-190,FOREST[1]+150)))
    # golden quest marker over forest heart
    finish(items,d)
    x,y=FOREST; d.polygon([(x,y-122),(x+18,y-96),(x,y-70),(x-18,y-96)],fill=(255,217,77))
    d.ellipse([x-50,y-18,x+50,y+18],outline=(255,217,77),width=3)
img=scene(FOREST[0]-190,FOREST[1]+150,0,0,world2)
img=hud(img,2,'Gather 5 ember crystals','They glow among the pines of Whisperwood.',
        FOREST[0]-190,FOREST[1]+150,FOREST[0],FOREST[1],'☀ 16:05',24,
        'Two crystals gathered — three still glow in Whisperwood.',crys=True)
img.save('screenshots/shot2-crystal-forest.png')

# shot 3 — steam-cart on shore road to lighthouse, sunset
def world3(d):
    items=base_objects(d,0.3)
    items.append((SUMMIT[1],lambda d:draw_beacon(d,False)))
    items.append((2076,lambda d:draw_cart(d,2480,2060,0.32)))
    finish(items,d)
img=scene(2480,2060,0.18,1.0,world3)
img=hud(img,3,'To the lighthouse with the crystals','Keeper Tobin will kindle the lamp.',
        2480,2060,LIGHT[0],LIGHT[1],'☀ 18:41',24,
        'Riding the steam-cart along the shore road to the lighthouse.')
img.save('screenshots/shot3-cart-lighthouse.png')

# shot 4 — summit beacon lit, night
def world4(d):
    items=base_objects(d,0.9)
    items.append((SUMMIT[1],lambda d:draw_beacon(d,True)))
    items.append((SUMMIT[1]+156,lambda d:draw_player(d,SUMMIT[0]+120,SUMMIT[1]+150)))
    finish(items,d)
img=scene(SUMMIT[0]+120,SUMMIT[1]+150,0.85,0,world4)
img=hud(img,5,'The vale is safe *','Free roam: explore, chase the sunset.',
        SUMMIT[0]+120,SUMMIT[1]+150,TOWN[0],TOWN[1],'☾ 21:17',188,
        'The summit beacon burns — Emberfall Vale is safe.')
img.save('screenshots/shot4-summit-beacon.png')
print('screenshots written')
