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

# ---- elemen untuk animasi reel. Pasangan depan/belakang memakai ukuran kanvas sama supaya pas ditumpuk.
def raw(s,name,crop=None):
    s.flush(); p=os.path.join(OUT,name+'.png'); os.makedirs(os.path.dirname(p),exist_ok=True)
    a=arr(s).astype(np.float32); al=a[...,3:4]
    a[...,:3]=np.where(al>0,a[...,:3]*255/np.maximum(al,1),0)
    a=np.clip(a+.5,0,255).astype(np.uint8)
    if crop: a=a[:crop]
    cv2.imwrite(p,a)
def P(c,pts,col,line=None):
    poly(c,pts); fill(c,col,bool(line))
    if line: stroke(c,line,4)

# amplop
s,c=new(1000,900)
P(c,[(80,350),(500,60),(920,350)],'#c99f72','#a47d55')           # flap terbuka
rrect(c,80,340,840,500,24); fill(c,'#b98f63',True); stroke(c,'#a47d55',4)
raw(s,'amplop-belakang')
s,c=new(1000,900)
P(c,[(80,350),(500,640),(920,350),(920,816),(896,840),(104,840),(80,816)],'#d6ae80','#a47d55')
P(c,[(92,836),(500,540),(908,836)],'#deb98c','#a47d55')
raw(s,'amplop-depan')

# folder
s,c=new(1000,800)
path(c,[(80,150),(105,110),(380,110),(440,180),(900,180),(920,205),(920,700),(80,700)]); fill(c,'#e27d9d',True); stroke(c,'#c25f81',4)
rrect(c,140,215,720,400,14); fill(c,'#fff6f2')
raw(s,'folder-belakang')
s,c=new(1000,800)
path(c,[(80,290),(360,290),(400,330),(600,330),(640,290),(920,290),(920,690),(890,720),(110,720),(80,690)])
fill(c,lin(0,290,0,720,[(0,'#f9b7c9'),(1,'#ee92ad')]),True); stroke(c,'#c25f81',4)
raw(s,'folder-depan')

# kamera polaroid (utuh, dan bagian atas sampai tepat di atas celah foto)
s,c=new(1000,800)
rrect(c,110,90,780,480,50); fill(c,lin(0,90,0,570,[(0,'#fdfbf5'),(1,'#e6e1d6')]),True); stroke(c,'#9d978b',6)
for i,col in enumerate(('#2f7fc1','#4fae62','#f2c53d','#ee8a35','#d94a45')):
    c.rectangle(440+i*18,90,18,480); fill(c,col)
circle(c,660,270,140); fill(c,'#262524')
for r,col in ((105,'#4a4846'),(75,'#101011'),(42,'#2b4a52')): circle(c,660,270,r); fill(c,col)
circle(c,630,240,18); c.set_source_rgba(1,1,1,.6); c.fill()
rrect(c,170,150,150,110,18); fill(c,'#262524'); rrect(c,188,165,114,80,10); fill(c,'#8fb0ba')
circle(c,260,370,48); fill(c,'#d94a45',True); stroke(c,'#9b2f2b',5)
rrect(c,70,540,860,170,30); fill(c,'#2b2a29')
rrect(c,200,625,600,26,13); fill(c,'#050505')
raw(s,'kamera-polaroid'); raw(s,'kamera-polaroid-atas',crop=626)

# bingkai polaroid, jendelanya tembus
s,c=new(700,850)
rrect(c,30,30,640,790,12); fill(c,'#fdfcf8',True); stroke(c,'#d8d4cb',3)
c.set_operator(C.OPERATOR_CLEAR); c.rectangle(75,75,550,620); c.fill(); c.set_operator(C.OPERATOR_OVER)
raw(s,'bingkai-polaroid')

# konveyor
s,c=new(1600,360)
for x in (150,790,1430):
    c.rectangle(x,150,34,190); fill(c,'#8f959b'); rrect(c,x-18,330,70,22,8); fill(c,'#6c7278')
rrect(c,20,60,1560,120,55); fill(c,'#5d6369')
for x in range(75,1560,62):
    circle(c,x,120,27); fill(c,lin(0,93,0,147,[(0,'#f2f4f5'),(1,'#8d949a')])); circle(c,x,120,7); fill(c,'#565c62')
for y in (52,168): rrect(c,20,y,1560,22,11); fill(c,lin(0,y,0,y+22,[(0,'#eef0f2'),(1,'#9aa1a7')]))
raw(s,'konveyor')

# tali
s,c=new(1600,140)
c.move_to(0,45); c.curve_to(500,105,1100,105,1600,45); stroke(c,'#b08d62',20)
for i in range(0,101):
    t=i/100; u=1-t
    x=3*u*u*t*500+3*u*t*t*1100+t**3*1600; y=u**3*45+3*u*u*t*105+3*u*t*t*105+t**3*45
    c.move_to(x-7,y-8); c.line_to(x+7,y+8); stroke(c,'#8a6a45',4)
raw(s,'tali')

# jepit kayu
s,c=new(160,420)
for x in (32,84):
    rrect(c,x,20,44,380,14); fill(c,lin(x,0,x+44,0,[(0,'#e9c58f'),(1,'#c99a62')]),True); stroke(c,'#9c7446',3)
c.rectangle(26,170,108,30); fill(c,'#aeb3b8'); circle(c,80,185,22); fill(c,'#dfe2e5',True); stroke(c,'#7d848b',5)
raw(s,'jepit')

# kursor
s,c=new(240,300)
poly(c,[(30,20),(30,230),(85,180),(122,270),(166,251),(128,165),(205,160)]); fill(c,'#111111',True); stroke(c,'#ffffff',14)
raw(s,'kursor')
