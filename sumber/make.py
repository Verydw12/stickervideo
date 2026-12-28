import math, random, os, sys
import cairocffi as C, numpy as np, cv2
OUT=sys.argv[1]
def hx(h,a=1): return (int(h[1:3],16)/255,int(h[3:5],16)/255,int(h[5:7],16)/255,a)
def new(w,h):
    s=C.ImageSurface(C.FORMAT_ARGB32,w,h); c=C.Context(s); c.set_line_join(1); c.set_line_cap(1); return s,c
def fill(c,col,keep=False):
    c.set_source_rgba(*hx(col)) if isinstance(col,str) else c.set_source(col)
    c.fill_preserve() if keep else c.fill()
def stroke(c,col,w,a=1):
    c.set_source_rgba(*hx(col,a)); c.set_line_width(w); c.stroke()
def lin(x0,y0,x1,y1,stops):
    g=C.LinearGradient(x0,y0,x1,y1)
    for p,col in stops: g.add_color_stop_rgba(p,*hx(col))
    return g
def rad(cx,cy,r,stops,fx=None,fy=None):
    g=C.RadialGradient(cx if fx is None else fx,cy if fy is None else fy,0,cx,cy,r)
    for p,col in stops: g.add_color_stop_rgba(p,*hx(col))
    return g
def rrect(c,x,y,w,h,r):
    c.new_sub_path()
    for cx,cy,a in ((x+w-r,y+r,-90),(x+w-r,y+h-r,0),(x+r,y+h-r,90),(x+r,y+r,180)):
        c.arc(cx,cy,r,math.radians(a),math.radians(a+90))
    c.close_path()
def circle(c,x,y,r): c.new_sub_path(); c.arc(x,y,r,0,2*math.pi); c.close_path()
def poly(c,p):
    c.move_to(*p[0])
    for q in p[1:]: c.line_to(*q)
    c.close_path()
def path(c,d):
    c.move_to(*d[0])
    for s in d[1:]:
        if len(s)==2: c.line_to(*s)
        else: c.curve_to(*s)
    c.close_path()
def star(c,cx,cy,R,r,n=5,rot=-90,soft=0):
    p=[]
    for i in range(n*2):
        a=math.radians(rot+i*180/n); q=R if i%2==0 else r
        p.append((cx+q*math.cos(a),cy+q*math.sin(a)))
    if not soft: poly(c,p); return
    def L(a,b,t): return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
    m=len(p); c.move_to(*L(p[0],p[1],soft))
    for i in range(1,m+1):
        a,b,d=p[i-1],p[i%m],p[(i+1)%m]
        e=L(b,a,soft); f=L(b,d,soft); c.line_to(*e); c.curve_to(*L(e,b,.66),*L(f,b,.66),*f)
    c.close_path()
def sparkle(c,x,y,r):
    c.move_to(x,y-r)
    for (a,b) in ((r,0),(0,r),(-r,0),(0,-r)):
        px,py=c.get_current_point(); c.curve_to(x+(px-x)*.12,y+(py-y)*.12,x+a*.12,y+b*.12,x+a,y+b)
    c.close_path()
def heart(c,cx,cy,w):
    s=w/2
    path(c,[(cx,cy+s*.9),(cx-s*.5,cy+s*.55,cx-s,cy+s*.1,cx-s,cy-s*.32),(cx-s,cy-s*.95,cx-s*.2,cy-s*1.02,cx,cy-s*.45),
            (cx+s*.2,cy-s*1.02,cx+s,cy-s*.95,cx+s,cy-s*.32),(cx+s,cy+s*.1,cx+s*.5,cy+s*.55,cx,cy+s*.9)])

def arr(s):
    s.flush(); h,w=s.get_height(),s.get_width()
    return np.frombuffer(s.get_data(),np.uint8).reshape(h,w,4).copy()
def save(s,name,border=22,shadow=True):
    a=arr(s).astype(np.float32)/255           # premultiplied BGRA
    pad=border+30
    a=cv2.copyMakeBorder(a,pad,pad,pad,pad,cv2.BORDER_CONSTANT,value=0)
    al=a[...,3]
    if border:
        d=cv2.distanceTransform((al<.5).astype(np.uint8),cv2.DIST_L2,5)
        w=np.clip(border-d+.5,0,1); w=np.maximum(w,al)
        base=np.dstack([w,w,w,w]); a=a+base*(1-al[...,None])
    if shadow:
        M=np.float32([[1,0,0],[0,1,7]])
        sh=cv2.GaussianBlur(cv2.warpAffine(a[...,3],M,(a.shape[1],a.shape[0])),(0,0),8)*.28
        b=np.zeros_like(a); b[...,3]=sh
        a=a+b*(1-a[...,3:4])
    al=a[...,3:4]; rgb=np.where(al>0,a[...,:3]/np.maximum(al,1e-6),0)
    out=(np.clip(np.dstack([rgb,al]),0,1)*255+.5).astype(np.uint8)
    ys,xs=np.where(out[...,3]>2); out=out[ys.min():ys.max()+1,xs.min():xs.max()+1]
    p=os.path.join(OUT,name+'.png'); os.makedirs(os.path.dirname(p),exist_ok=True); cv2.imwrite(p,out)

def text(c,t,x,y,size,col,font='Anton',align='c',bold=False):
    c.select_font_face(font,0,1 if bold else 0); c.set_font_size(size)
    e=c.text_extents(t)
    if align=='c': x-=e[2]/2+e[0]
    c.move_to(x,y); c.set_source_rgba(*hx(col)); c.show_text(t)

# ---- clapperboard
def clapper(name,l1,l2,main,dark):
    s,c=new(1100,900)
    def stripes(x,y,w,h):
        c.save(); c.rectangle(x,y,w,h); fill(c,'#1f1c1d',True); c.clip()
        for i in range(-1,8):
            u=x+i*150; poly(c,[(u+50,y),(u+125,y),(u+65,y+h),(u-10,y+h)]); fill(c,'#f4f0ee')
        c.restore()
    rrect(c,90,370,920,480,36); fill(c,lin(0,370,0,850,[(0,main),(1,main)]))
    stripes(90,300,920,90)
    c.save(); c.translate(100,300); c.rotate(math.radians(-17)); stripes(0,-92,920,90); c.restore()
    circle(c,122,315,19); fill(c,'#c9c6c6'); c.move_to(110,327); c.line_to(134,303); stroke(c,'#777777',5)
    random.seed(1)
    for i in range(500):
        circle(c,random.uniform(100,1000),random.uniform(400,840),random.uniform(.6,2)); c.set_source_rgba(1,1,1,.25); c.fill()
    for y,a,b in ((460,130,970),(720,130,970),(795,130,970)): c.move_to(a,y); c.line_to(b,y); stroke(c,dark,4)
    for x in (420,710): c.move_to(x,720); c.line_to(x,795); stroke(c,dark,4)
    for t,x,y in (('STUDIO',135,450),('ROLL',150,778),('SCENE',442,778),('TAKE',732,778)):
        text(c,t,x,y,36,dark,'Quicksand','l',True)
    text(c,l1,550,572,118,'#1f1c1d'); text(c,l2,550,698,118,'#1f1c1d')
    save(s,name)
clapper('clapper/main-character','MAIN','CHARACTER','#f2849a','#2b2023')
clapper('clapper/behind-the-scene','BEHIND THE','SCENE','#f6c9d3','#3a2a2e')
clapper('clapper/day-in-my-life','A DAY IN','MY LIFE','#c9d9a8','#2c3322')

# ---- ribbon bow
def bow(name,light,mid,deep):
    s,c=new(800,900)
    def tail(m):
        c.save(); c.translate(400,0); c.scale(m,1)
        path(c,[(5,330),(70,400,110,560,140,660),(160,720,200,780,250,840),(185,815),(150,865),(120,780,80,720,60,640),(40,560,0,470,-25,370)])
        fill(c,lin(0,330,250,860,[(0,deep),(.3,light),(.55,mid),(.75,light),(1,mid)]),True); stroke(c,deep,4)
        c.move_to(15,370); c.curve_to(70,470,90,620,170,790); stroke(c,'#ffffff',9,.55)
        c.restore()
    tail(1); tail(-1)
    for m in (1,-1):
        c.save(); c.translate(400,0); c.scale(m,1)
        path(c,[(20,270),(90,190,210,90,290,95),(370,105,385,240,360,350),(340,430,250,420,170,385),(110,360,60,335,20,325)])
        fill(c,lin(30,100,330,420,[(0,deep),(.25,mid),(.5,light),(.72,mid),(1,light)]),True); stroke(c,deep,4)
        path(c,[(30,285),(110,245,230,215,300,255),(230,270,140,310,30,310)]); fill(c,lin(30,0,300,0,[(0,deep),(1,mid)]))
        c.move_to(80,225); c.curve_to(160,140,260,115,315,160); stroke(c,'#ffffff',16,.6)
        c.move_to(140,365); c.curve_to(220,400,300,395,335,340); stroke(c,'#ffffff',9,.5)
        c.restore()
    rrect(c,352,245,96,110,38); fill(c,lin(352,0,448,0,[(0,mid),(.4,light),(1,deep)]),True); stroke(c,deep,4)
    for x in (378,415): c.move_to(x,255); c.curve_to(x-14,285,x-14,315,x,345); stroke(c,deep,3,.6)
    save(s,name)
bow('pita/pita-pink','#fde3e6','#f4b3bd','#d97f8e')
bow('pita/pita-merah','#f28b8b','#cc3b47','#8c1f2b')
bow('pita/pita-krem','#fffaf0','#f0dfc4','#c9ad86')

# ---- tulips
def tulips(name,light,deep):
    s,c=new(900,1150); random.seed(3)
    base=(450,900)
    heads=[(230,380,-26),(380,270,-9),(540,250,8),(690,360,26),(310,460,-15),(470,430,1),(610,470,17)]
    for x,y,a in heads:
        c.move_to(base[0]+(x-450)*.05,base[1]); c.curve_to(450+(x-450)*.1,750,x,y+260,x,y+60); stroke(c,'#6f8f4e',17)
        c.move_to(base[0]+(x-450)*.05,base[1]); c.line_to(450-(x-450)*.28,1080); stroke(c,'#5f7f42',17)
    for tx,ty,bend in ((110,610,-1),(800,590,1),(170,770,-1),(760,760,1),(300,520,-1),(620,540,1)):
        c.move_to(450,890); c.curve_to(450+bend*40,720,(450+tx)/2,ty-40,tx,ty); c.curve_to((450+tx)/2,ty+40,450+bend*90,780,450,890)
        fill(c,lin(450,890,tx,ty,[(0,'#5d7d43'),(1,'#a3bd7c')]),True); stroke(c,'#55713d',3)
        c.move_to(450,890); c.curve_to(450+bend*60,750,(450+tx)/2,ty,tx,ty); stroke(c,'#d3e2b4',3,.8)
    for x,y,a in heads:
        c.save(); c.translate(x,y); c.rotate(math.radians(a))
        g=lin(0,-100,0,80,[(0,deep),(1,light)])
        path(c,[(0,85),(-60,80,-82,20,-66,-85),(-35,-70,-20,-55,0,-30),(20,-55,35,-70,66,-85),(82,20,60,80,0,85)])
        fill(c,g,True); stroke(c,deep,3)
        path(c,[(0,85),(-52,55,-45,-40,0,-102),(45,-40,52,55,0,85)])
        fill(c,lin(0,-100,0,85,[(0,deep),(.55,light),(1,'#fbe6e2')]),True); stroke(c,deep,3)
        for k in (-20,0,20): c.move_to(k*.4,70); c.curve_to(k,30,k,-20,k*.5,-55); stroke(c,deep,2,.45)
        c.restore()
    rrect(c,395,875,110,34,12); fill(c,'#ecd8bd',True); stroke(c,'#b89a75',3)
    for m in (1,-1):
        c.move_to(450,892); c.curve_to(450+m*140,810,450+m*150,940,450,895); fill(c,'#f3e3cb',True); stroke(c,'#b89a75',3)
        c.move_to(450,897); c.curve_to(450+m*30,940,450+m*90,950,450+m*75,1030); stroke(c,'#b89a75',17); 
        c.move_to(450,897); c.curve_to(450+m*30,940,450+m*90,950,450+m*75,1030); stroke(c,'#f3e3cb',11)
    circle(c,450,892,17); fill(c,'#f3e3cb',True); stroke(c,'#b89a75',3)
    heart(c,520,90,100); fill(c,'#e58a8a')
    for x,y,r in ((150,250,30),(800,230,24),(100,450,18),(820,500,28),(250,930,34),(660,940,28),(330,130,20)):
        sparkle(c,x,y,r); fill(c,'#e8bd72')
    save(s,name,border=18)
tulips('bunga/buket-tulip-pink','#f7c3ca','#d9687f')
tulips('bunga/buket-tulip-kuning','#fdeaa0','#e5a832')

def sakura(c,x,y,R):
    for i in range(5):
        c.save(); c.translate(x,y); c.rotate(i*2*math.pi/5)
        path(c,[(0,0),(-R*.75,-R*.3,-R*.65,-R*1.05,-R*.18,-R),(0,-R*.86),(R*.18,-R),(R*.65,-R*1.05,R*.75,-R*.3,0,0)])
        fill(c,rad(0,0,R,[(0,'#e9728f'),(.35,'#f8c4d0'),(1,'#fde8ee')]),True); stroke(c,'#eaa8b9',2); c.restore()
    random.seed(int(x+y))
    for i in range(22):
        a=i*2*math.pi/22; q=R*random.uniform(.25,.52)
        c.move_to(x,y); c.line_to(x+q*math.cos(a),y+q*math.sin(a)); stroke(c,'#d5607c',2)
        circle(c,x+q*math.cos(a),y+q*math.sin(a),R*.028); fill(c,'#e3a93f')

# ---- buttons
def button(c,x,y,r,col,hi,lo,shape='round',holes=4,pattern=None,rot=0):
    def outline(k):
        if shape=='round': circle(c,0,0,r*k)
        elif shape=='flower':
            c.new_sub_path()
            for i in range(721):
                a=i*math.pi/360; q=r*k*(.86+.14*abs(math.sin(a*3))**.6)
                c.line_to(q*math.cos(a),q*math.sin(a))
            c.close_path()
        elif shape=='heart': heart(c,0,0,r*2.1*k)
        elif shape=='star': star(c,0,0,r*1.18*k,r*.66*k,soft=.28)
        elif shape=='bunny':
            for m in (-1,1):
                c.save(); c.translate(m*r*.38,-r*1.0); c.rotate(m*.14); c.scale(.27,.68); circle(c,0,0,r*k); c.restore()
            circle(c,0,0,r*k)
    c.save(); c.translate(x,y); c.rotate(rot)
    c.save(); c.translate(3,8); outline(1); c.set_source_rgba(0,0,0,.18); c.fill(); c.restore()
    outline(1); fill(c,lin(-r,-r,r,r,[(0,hi),(.45,col),(1,lo)]))
    k=.76
    outline(k); fill(c,lin(-r,-r,r,r,[(0,lo),(.5,col),(1,hi)]))
    outline(k*.92); fill(c,col,True)
    if pattern:
        c.save(); c.clip()
        if pattern=='dot':
            for i in range(-6,7):
                for j in range(-6,7): circle(c,i*r*.22+(j%2)*r*.11,j*r*.22,r*.045); fill(c,'#ffffff')
        else:
            for i in range(-6,7):
                c.rectangle(i*r*.26,-r*1.5,r*.13,r*3); c.set_source_rgba(1,1,1,.35); c.fill()
                c.rectangle(-r*1.5,i*r*.26,r*3,r*.13); c.fill()
        c.restore()
    else: c.new_path()
    d=r*.17
    pts=[(-d,-d),(d,-d),(-d,d),(d,d)] if holes==4 else [(-d*1.35,0),(d*1.35,0)]
    for px,py in pts:
        circle(c,px,py,r*.11); fill(c,hi); circle(c,px,py,r*.085); fill(c,lin(0,py-r*.1,0,py+r*.1,[(0,'#5c2634'),(1,'#f7dbe0')]))
    c.save(); outline(.99); c.clip()
    c.arc(0,0,r*.86,math.pi*1.08,math.pi*1.42); stroke(c,'#ffffff',r*.09,.7)
    circle(c,-r*.28,-r*.82,r*.04); c.set_source_rgba(1,1,1,.8); c.fill(); c.restore()
    c.restore()
PINK=('#ec6f95','#f9aac0','#b8426a'); SOFT=('#f4bfcb','#fde2e8','#d38d9d'); GREEN=('#a5ba6b','#cbdb9c','#75893f')
ROSE=('#c96578','#e59ba9','#8f3d50'); CREAM=('#efd2a8','#fbead0','#c29c6c'); WHITE=('#eeeae6','#ffffff','#bdb6b0'); YEL=('#f7dd74','#fdf0b0','#cfa93c')
singles={'bulat-pink':(PINK,'round',4,None),'bulat-hijau':(GREEN,'round',4,None),'polkadot':(SOFT,'round',2,'dot'),
 'kotak-kotak':(PINK,'round',2,'ging'),'bunga-rose':(ROSE,'flower',4,None),'hati-pink':(SOFT,'heart',4,None),
 'bintang-kuning':(YEL,'star',4,None),'kelinci-krem':(CREAM,'bunny',2,None),'bulat-putih':(WHITE,'round',4,None)}
for n,(col,sh,h,p) in singles.items():
    s,c=new(560,640); button(c,280,370 if sh=='bunny' else 320,190,*col,shape=sh,holes=h,pattern=p); save(s,'kancing/kancing-'+n,border=0)
s,c=new(700,620); button(c,420,260,200,*SOFT,shape='heart'); button(c,230,410,135,*YEL,shape='star',rot=-.18); save(s,'kancing/duo-hati-bintang',border=0)
# garlands
s,c=new(420,1700)
top=[(215,95,82,ROSE,'flower',4,None),(125,185,52,WHITE,'round',2,None),(262,205,90,PINK,'round',4,None),(215,330,60,PINK,'round',2,'ging'),
     (145,430,82,SOFT,'round',2,'dot'),(262,460,64,GREEN,'round',4,None),(160,540,42,PINK,'round',2,None),(235,610,70,CREAM,'flower',4,None)]
for x,y,r,col,sh,h,p in top+[(x,1700-y,r,col,sh,h,p) for x,y,r,col,sh,h,p in reversed(top)]:
    button(c,x,y,r,*col,shape=sh,holes=h,pattern=p)
sakura(c,205,850,170)
save(s,'kancing/untaian-bunga-sakura',border=0,shadow=False)
s,c=new(400,1550)
seq=[(PINK,'round',4,'dot'),(ROSE,'flower',4,None),(CREAM,'heart',4,None),(SOFT,'round',4,None),(WHITE,'round',4,None),(CREAM,'bunny',2,None),
     (PINK,'round',2,'dot'),(ROSE,'star',4,None),(SOFT,'flower',2,None),(PINK,'heart',4,None),(ROSE,'round',4,None)]
ys=[90,200,325,455,575,790,960,1090,1215,1340,1460]
for (col,sh,h,p),y in zip(seq,ys):
    button(c,200,y,112 if sh=='bunny' else 98,*col,shape=sh,holes=h,pattern=p)
save(s,'kancing/untaian-lurus',border=0,shadow=False)
for n,(col,hi,lo) in (('pink',PINK),('putih',WHITE)):
    s,c=new(600,600); sakura(c,300,300,240); 
    if n=='pink': save(s,'bunga/sakura',border=16)

# ---- chrome + flash stars, hearts, sparkles
CHR=[(0,'#ffffff'),(.22,'#d9d5d2'),(.4,'#8d8784'),(.52,'#f6f3f1'),(.68,'#b4aeab'),(.82,'#5f5a58'),(1,'#e8e4e2')]
def chrome(name,n,R,r,soft):
    s,c=new(600,600); star(c,300,310,R,r,n,soft=soft); fill(c,lin(150,90,420,520,CHR),True); stroke(c,'#8a8582',5)
    star(c,300,310,R*.66,r*.66,n,soft=soft); fill(c,lin(420,160,180,460,CHR))
    sparkle(c,235,240,42); fill(c,'#ffffff'); save(s,name,border=0)
chrome('bintang/chrome-lima',5,270,125,.25); chrome('bintang/chrome-empat',4,280,80,.06)
s,c=new(600,600)
for k,col in ((1,'#fbe9b4'),(.74,'#fbd367'),(.46,'#f8b92e')): star(c,300,300,270*k,165*k,7,rot=-82,soft=.12); fill(c,col)
save(s,'bintang/kilat-kuning',border=12)
s,c=new(600,600)
for x,y,r in ((270,320,210),(470,140,95),(470,470,65)): sparkle(c,x,y,r); fill(c,'#f2c066')
save(s,'bintang/sparkle-emas',border=14)
for n,a,b in (('pink','#f8a9b8','#e0607c'),('merah','#ef6a6a','#b5232f')):
    s,c=new(600,560); heart(c,300,285,470); fill(c,lin(100,80,500,500,[(0,a),(1,b)]))
    c.move_to(125,200); c.curve_to(135,120,210,100,260,140); stroke(c,'#ffffff',26,.7); save(s,'hati/hati-'+n)

# ---- cameras (no brand)
def cam_back(name):
    s,c=new(1100,800)
    metal=lin(0,120,0,720,[(0,'#dcd8cf'),(.5,'#bdb8ad'),(1,'#989389')])
    rrect(c,760,100,150,70,20); fill(c,metal,True); stroke(c,'#6d695f',5)
    rrect(c,80,150,940,580,55); fill(c,metal,True); stroke(c,'#6d695f',7)
    rrect(c,120,285,560,420,20); fill(c,'#1d1c1b')
    circle(c,470,215,45); fill(c,'#2a2927',True); stroke(c,'#8d897f',12)
    for y in (195,240): circle(c,545,y,12); fill(c,'#35332f')
    rrect(c,720,195,160,55,14); fill(c,'#99948a')
    for x in (745,785,825): rrect(c,x,200,18,45,6); fill(c,'#d9d6ce')
    for x,y,r in ((760,340,48),(760,640,48),(930,640,32),(855,490,118),(855,490,45)):
        circle(c,x,y,r); fill(c,lin(x-r,y-r,x+r,y+r,[(0,'#f5f3ee'),(1,'#8f8a7f')]),True); stroke(c,'#6d695f',5)
    for dx,dy in ((0,-82),(0,82),(-82,0),(82,0)): circle(c,855+dx,490+dy,9); fill(c,'#55524a')
    for i in range(3):
        for j in range(3): circle(c,900+i*28,300+j*28,6); fill(c,'#55524a')
    c.set_operator(C.OPERATOR_CLEAR); c.rectangle(145,310,510,370); c.fill(); c.set_operator(C.OPERATOR_OVER)
    for x,y,R,n in ((110,190,110,5),(985,700,115,5),(95,700,85,4)):
        star(c,x,y,R,R*(.46 if n==5 else .28),n,rot=-100,soft=.2 if n==5 else .06); fill(c,lin(x-R,y-R,x+R,y+R,CHR),True); stroke(c,'#8a8582',4)
    # white border without filling the screen
    save_cam(s,name)
def save_cam(s,name):
    save(s,name,border=0)
cam_back('kamera/frame-kamera-layar-transparan')
s,c=new(1100,780)
rrect(c,120,190,880,470,35); fill(c,'#c9c6c1',True); stroke(c,'#77736d',5)
poly(c,[(380,190),(440,110),(690,110),(750,190)]); fill(c,'#d8d5d0',True); stroke(c,'#77736d',5)
for x,w in ((180,140),(800,140)):
    rrect(c,x,140,w,55,10); fill(c,lin(x,0,x+w,0,[(0,'#8f8b85'),(.5,'#e6e3de'),(1,'#8f8b85')]))
c.rectangle(120,300,880,290); fill(c,'#3b3a39')
random.seed(5)
for i in range(3500):
    circle(c,random.uniform(125,995),random.uniform(305,585),2.2); c.set_source_rgba(1,1,1,.09); c.fill()
for r,col in ((215,'#8d8983'),(200,'#dedbd6'),(160,'#2c2b2b'),(122,'#161617'),(92,'#2d4746'),(55,'#0e1516')):
    circle(c,560,430,r); fill(c,col)
circle(c,515,385,28); c.set_source_rgba(1,1,1,.55); c.fill(); circle(c,600,470,12); c.fill()
circle(c,310,260,30); fill(c,'#222222'); rrect(c,800,225,110,60,8); fill(c,'#222a2e')
for k,col in ((1,'#fbe9b4'),(.74,'#fbd367'),(.46,'#f8b92e')): star(c,765,250,170*k,105*k,6,rot=-78,soft=.1); fill(c,col)
save(s,'kamera/kamera-retro',border=26)
