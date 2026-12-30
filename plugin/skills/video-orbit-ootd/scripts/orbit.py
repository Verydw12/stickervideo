#!/usr/bin/env python3
"""Video 9:16 bergaya orbit: foto melengkung berputar, satu dipilih, di-zoom jadi video.

python3 orbit.py config.json hasil.mp4
python3 orbit.py config.json --stills 1,3.3,6     (cek gambar dulu -> stills.jpg)
Butuh: ffmpeg, numpy, pillow, opencv-python-headless
"""
import json, math, os, subprocess, sys, tempfile, urllib.request, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

W, H, FPS = 1080, 1920, 60
Z0, Z1, TAP = 3.95, 4.9, 3.7                  # mulai zoom, selesai zoom, sentuhan
STEP, PX, PY, R = math.radians(22.5), 540, 1340, 545
PUTAR = ((.25, 1.15, 0, 9), (1.65, 2.35, 9, 18), (2.75, 3.5, 18, 24))
FINAL, EMAS, PUTIH, COKLAT = 24, (222, 170, 70), (255, 255, 255), (84, 52, 36)

# ---------- konfigurasi ----------
CFG = json.load(open(sys.argv[1], encoding='utf-8'))
DASAR = os.path.dirname(os.path.abspath(sys.argv[1]))
def jalur(p): return p if os.path.isabs(p) else os.path.join(DASAR, p)

FONT_DIR = os.path.expanduser('~/.cache/orbit-fonts')
def font_file(nama, berat):
    f = os.path.join(FONT_DIR, f'{nama}-{berat}.ttf')
    if not os.path.exists(f):
        os.makedirs(FONT_DIR, exist_ok=True)
        url = f'https://cdn.jsdelivr.net/fontsource/fonts/{nama}@latest/latin-{berat}-normal.ttf'
        try:
            urllib.request.urlretrieve(url, f+'.tmp'); os.replace(f+'.tmp', f)
        except Exception as e:
            print('font tidak terunduh, pakai DejaVu:', e)
            for c in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 'C:/Windows/Fonts/arialbd.ttf',
                      '/System/Library/Fonts/Supplemental/Arial Bold.ttf'):
                if os.path.exists(c): return c
            sys.exit(f'Taruh font di {f}')
    return f
FT = {'hand': font_file('caveat', 700), 'big': font_file('anton', 400), 'round': font_file('quicksand', 700)}

# ---------- dasar ----------
def smoother(u):
    u = min(max(u, 0), 1); return u*u*u*(u*(u*6-15)+10)
def out3(u):
    u = min(max(u, 0), 1); return 1-(1-u)**3

def potong(im, cx, cy, tinggi):
    """potong 9:16 berpusat (cx,cy), semuanya pecahan 0-1; hasil 1080x1920"""
    h, w = im.shape[:2]
    hc = min(tinggi*h, h, w*H/W); wc = hc*W/H
    x = min(max(cx*w-wc/2, 0), w-wc); y = min(max(cy*h-hc/2, 0), h-hc); k = H/hc
    return cv2.warpAffine(im, np.float32([[k, 0, -x*k], [0, k, -y*k]]), (W, H),
                          flags=cv2.INTER_LINEAR if k > 1 else cv2.INTER_AREA)

_x = np.arange(256)/255.
LUT = (np.interp(_x, [0, .10, .25, .50, .75, .90, 1], [0, .115, .315, .60, .815, .925, .99])*255).astype(np.uint8)
def cerah(a, kuat):
    """grade bersih: angkat bagian gelap, sedikit hangat, tajam; warna produk tetap"""
    if not CFG.get('cerah', True): return a
    kecil = cv2.resize(cv2.cvtColor(a, cv2.COLOR_RGB2GRAY), (a.shape[1]//8, a.shape[0]//8), interpolation=cv2.INTER_AREA)
    L = cv2.resize(cv2.GaussianBlur(kecil, (0, 0), 9), (a.shape[1], a.shape[0]))
    g = (256*(1+.40*kuat*np.clip(1-L/205., 0, 1))).astype(np.uint32)
    b = cv2.LUT(np.minimum((a.astype(np.uint32)*g[..., None]) >> 8, 255).astype(np.uint8), LUT)
    lab = cv2.cvtColor(b, cv2.COLOR_RGB2LAB).astype(np.int16)
    lab[..., 1] = (lab[..., 1]-128)*108//100+129
    lab[..., 2] = (lab[..., 2]-128)*108//100+130
    b = cv2.cvtColor(lab.clip(0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB)
    return cv2.addWeighted(b, 1.25, cv2.GaussianBlur(b, (0, 0), 1.2), -.25, 0)

def foto(item):
    a = np.array(ImageOps.exif_transpose(Image.open(jalur(item['file']))).convert('RGB'))
    return cerah(potong(a, *item.get('fokus', [.5, .5, 1])), .6)

# ---------- potongan video ----------
KLIP, awal = [], 0.0
for k in CFG['video']:
    KLIP.append(dict(k, a=awal, b=awal+k['durasi'])); awal += k['durasi']
END = awal
assert KLIP[0]['durasi'] >= Z1+1, f'potongan video pertama minimal {Z1+1} detik (dipakai saat orbit)'
TMP = tempfile.mkdtemp(prefix='orbit-')
FR = []
for n, k in enumerate(KLIP):
    d = os.path.join(TMP, str(n)); os.mkdir(d)
    subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(k.get('mulai', 0)), '-t', str(k['durasi']+.1), '-i', jalur(k['file']),
                    '-vf', f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}',
                    '-q:v', '2', d+'/%05d.jpg'], check=True)
    FR.append(sorted(os.path.join(d, f) for f in os.listdir(d)))
    assert FR[n], f"tidak ada frame dari {k['file']} (cek 'mulai')"
CACHE_K = {}
def klip(n, t):
    k = KLIP[n]; i = min(max(int((t-k['a'])*FPS+.001), 0), len(FR[n])-1)
    if (n, i) not in CACHE_K:
        if len(CACHE_K) > 4: CACHE_K.clear()
        CACHE_K[(n, i)] = cerah(cv2.cvtColor(cv2.imread(FR[n][i]), cv2.COLOR_BGR2RGB), 1.0)
    im = CACHE_K[(n, i)]; z = k.get('zoom', 1.0)
    return im.copy() if z <= 1.001 else potong(im, .5, k.get('zoom_y', .5), 1/z)

# ---------- kartu, teks ----------
def bingkai(a, iw, ih, p, warna):
    c = np.full((ih+2*p, iw+2*p, 3), warna, np.uint8)
    c[p:p+ih, p:p+iw] = cv2.resize(a, (iw, ih), interpolation=cv2.INTER_AREA); return c
def bulat(w, h, r):
    m = np.zeros((h, w), np.uint8)
    cv2.rectangle(m, (r, 0), (w-1-r, h-1), 255, -1); cv2.rectangle(m, (0, r), (w-1, h-1-r), 255, -1)
    for x in (r, w-1-r):
        for y in (r, h-1-r): cv2.circle(m, (x, y), r, 255, -1, cv2.LINE_AA)
    return m
def kotak(cx, cy, w, h, rot):
    co, si = math.cos(rot), math.sin(rot)
    return np.float32([(cx+x*co-y*si, cy+x*si+y*co) for x, y in ((-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2))])

def tempelq(c, im, q, blur=0.0, shadow=True):
    wq = max(np.linalg.norm(q[1]-q[0]), 2)
    if wq < im.shape[1]*.85:
        k = wq/im.shape[1]*1.15; im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    if blur > .3: im = cv2.GaussianBlur(im, (0, 0), blur*im.shape[1]/wq)
    ih, iw = im.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (iw, 0), (iw, ih), (0, ih)]), np.float32(q))
    if shadow and wq < 2500:
        sq = np.int32((q+np.float32([0, 26]))/8); x, y, w, h = cv2.boundingRect(sq)
        x0, y0, x1, y1 = max(x-12, 0), max(y-12, 0), min(x+w+12, W//8), min(y+h+12, H//8)
        if x1 > x0 and y1 > y0:
            s = np.zeros((y1-y0, x1-x0), np.float32); cv2.fillConvexPoly(s, sq-[x0, y0], .28, cv2.LINE_AA)
            s = cv2.resize(cv2.GaussianBlur(s, (0, 0), 3.2), None, fx=8, fy=8)
            d = c[y0*8:y1*8, x0*8:x1*8]; d[:] = (d*(1-s[:d.shape[0], :d.shape[1], None])).astype(np.uint8)
    x, y, w, h = cv2.boundingRect(np.float32(q))
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x+w, W), min(y+h, H)
    if x1 <= x0 or y1 <= y0: return
    T = np.float64([[1, 0, -x0], [0, 1, -y0], [0, 0, 1]]) @ M; sz = (x1-x0, y1-y0)
    a = cv2.warpPerspective(im, T, sz, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    al = cv2.warpPerspective(bulat(iw, ih, max(int(iw*.045), 2)), T, sz)[..., None].astype(np.uint16)
    d = c[y0:y1, x0:x1]; d[:] = ((a*al+d*(255-al)+127)//255).astype(np.uint8)

TEKS = {}
def teks(s, font, size, fill, stroke=0, box=None):
    key = (s, font, size, fill, stroke, box)
    if key not in TEKS:
        f = ImageFont.truetype(FT[font], size)
        while f.getbbox(s)[2] > W-220 and size > 30:          # teks panjang dikecilkan
            size -= 4; f = ImageFont.truetype(FT[font], size)
        b = f.getbbox(s, stroke_width=stroke); p = 34
        im = Image.new('RGBA', (b[2]-b[0]+2*p, b[3]-b[1]+2*p), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        if box: d.rounded_rectangle((4, 8, im.width-4, im.height-8), 28, fill=box)
        d.text((p-b[0], p-b[1]), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(35, 28, 36))
        if not box and stroke:
            sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
            sh.putalpha(im.getchannel('A').point(lambda v: v//2).filter(ImageFilter.GaussianBlur(8)))
            sh.alpha_composite(im); im = sh
        TEKS[key] = np.array(im)
    return TEKS[key]
def lembut(c, im, x, y, t, a, b=1e9, geser=40):
    u = smoother((t-a)/.45)*(1-smoother((t-b)/.25))
    if u <= 0: return
    h, w = im.shape[:2]; x0 = int(x-w/2); yf = y-h/2+geser*(1-smoother((t-a)/.45)); y0 = int(yf)
    q = cv2.warpAffine(im, np.float32([[1, 0, 0], [0, 1, yf-y0]]), (w, h+1))
    a0, b0 = max(0, -x0), max(0, -y0); a1, b1 = min(w, W-x0), min(h+1, H-y0)
    q = q[b0:b1, a0:a1]; d = c[y0+b0:y0+b1, x0+a0:x0+a1]; al = (q[..., 3:4]*u/255).astype(np.float32)
    d[:] = (q[..., :3]*al+d*(1-al)+.5).astype(np.uint8)

# ---------- aset ----------
TENGAH_A = foto(CFG['tengah'])
TENGAH = bingkai(TENGAH_A, 720, 1280, 30, PUTIH)
ITEM = [None]+[cv2.resize(foto(f), (480, 854), interpolation=cv2.INTER_AREA) for f in CFG['foto']]
ITEM[0] = cv2.resize(klip(0, 0), (480, 854), interpolation=cv2.INTER_AREA)
N = len(ITEM)
LATAR = cv2.GaussianBlur(cv2.resize(TENGAH_A, (270, 480), interpolation=cv2.INTER_AREA), (0, 0), 5)
LATAR = (cv2.resize(LATAR, (W, H), interpolation=cv2.INTER_CUBIC)*.42+np.float32([250, 244, 236])*.58).astype(np.uint8)

def posisi_p(t):
    p = 0
    for a, b, x, y in PUTAR:
        if t >= a: p = x+(y-x)*smoother((t-a)/(b-a))
    return p
# kartu yang berhenti di puncak selalu kartu video: geser urutan slot
def isi_slot(s): return (s-FINAL) % N

def adegan(t):
    c = np.empty((H, W, 3), np.uint8); p = posisi_p(t); muncul = smoother(t/.45)
    daftar = []
    for s in range(int(math.floor(p))-6, int(math.floor(p))+8):
        th = (s-p)*STEP
        if abs(th) <= math.radians(118): daftar.append((max(0, 1-abs(s-p)), s, th))
    hasil, sel = [], None
    for dekat, s, th in sorted(daftar):
        pop = 1+.34*smoother(dekat)+(.09*smoother((t-TAP)/.25) if s == FINAL else 0)
        r = R+44*smoother(dekat)
        q = kotak(PX+r*math.sin(th)*(.75+.25*muncul), PY-r*math.cos(th)+260*(1-muncul), 190*pop, 330*pop, th)
        hasil.append((s, q, dekat))
        if s == FINAL: sel = q
    u = smoother((t-Z0)/(Z1-Z0)); sc = 1; A = lambda q: q
    if u > 0:                                        # kamera maju ke kartu terpilih
        mid = sel.mean(0); wq = np.linalg.norm(sel[1]-sel[0]); s1 = W/(wq*480/504)
        sc = math.exp(math.log(s1)*u); tujuan = mid+(np.float32([W/2, H/2])-mid)*(sc-1)/(s1-1)
        A = lambda q: (q-mid)*sc+tujuan
    z = sc**.22
    c[:] = LATAR if sc == 1 else cv2.warpAffine(LATAR, np.float32([[z, 0, (1-z)*W/2], [0, z, (1-z)*H/2]]), (W, H))
    tempelq(c, TENGAH, A(kotak(PX, 1465, 350*muncul+1, 608*muncul+1, 0)), blur=6*u)
    for s, q, dekat in hasil:
        if s == FINAL:
            v = klip(0, t)
            if sc < 2: im = bingkai(v, 480, 854, 12, EMAS)
            else:
                im = np.full((H+54, W+54, 3), EMAS, np.uint8); im[27:-27, 27:-27] = v
        else:
            g = smoother(dekat)
            warna = tuple(int(255+(EMAS[j]-255)*g) for j in range(3))
            im = bingkai(ITEM[isi_slot(s)], 480, 854, 12, warna)
        tempelq(c, im, A(q), blur=0 if s == FINAL else 5*u, shadow=sc < 2)
    if t < Z0+.25:
        kata = CFG.get('kata', ['cari outfit', 'yang mana ya?', 'nah, ini dia!'])
        for s, (a, b) in zip(kata, ((.1, 1.5), (1.55, 2.65), (3.3, 3.95))):
            lembut(c, teks(s, 'round', 86, COKLAT), W/2, 330, t, a, b, 24)
        lembut(c, teks('LOOK', 'round', 44, COKLAT), W/2-95, 1070, t, .3, Z0, 0)
        lembut(c, teks(str(isi_slot(int(round(p)))+1), 'big', 100, (176, 122, 38)), W/2, 1060, t, .3, Z0, 0)
        lembut(c, teks(f'/ {N}', 'round', 44, COKLAT), W/2+90, 1070, t, .3, Z0, 0)
    if 3.4 < t < 4.15:                               # titik sentuh
        m = sel.mean(0); v = smoother((t-3.4)/.3); pt = m+np.float32([130, 230])*(1-v)+np.float32([0, 40])
        op = min((t-3.4)/.15, 1)*(1-smoother((t-3.95)/.2))
        r = int(50-12*math.sin(math.pi*min(max((t-TAP)/.22, 0), 1)))
        o = c.copy(); cv2.circle(o, (int(pt[0]), int(pt[1])), r, PUTIH, -1, cv2.LINE_AA)
        cv2.addWeighted(o, .55*op, c, 1-.55*op, 0, c)
    return c

def frame(t):
    if t < Z1:                                       # orbit + motion blur
        laju = abs(posisi_p(t+1/120)-posisi_p(t-1/120))*STEP*R
        n = max(3 if t > Z0 else 1, min(int(laju/8)+1, 30))
        if n == 1: return adegan(t)
        acc = np.zeros((H, W, 3), np.uint16)
        for k in range(n): acc += adegan(max(t+(k/(n-1)-.5)*.8/FPS, 0))
        return (acc//n).astype(np.uint8)
    n = [i for i, k in enumerate(KLIP) if k['a'] <= t][-1]; k = KLIP[n]; c = klip(n, t)
    if n:
        z = 1+.07*(1-out3((t-k['a'])/.5))
        if z > 1.001: c = potong(c, .5, .5, 1/z)
    cta = CFG.get('cta', ['suka outfitnya?', 'cek produknya', 'di bawah ya!'])
    t_cta = END-3.0
    a, b = (Z1 if n == 0 else k['a']), min(k['b'], t_cta)
    if k.get('label'):
        lembut(c, teks(k['label'], 'round', 68, (70, 45, 35), box=(255, 250, 242, 235)), W/2-40, 1500, t, a+.15, b-.2)
    if k.get('sub'):
        lembut(c, teks(k['sub'], 'hand', 90, PUTIH, 5), W/2-40, 1605, t, a+.3, b-.2)
    lembut(c, teks(cta[0], 'hand', 120, PUTIH, 5), W/2-20, 270, t, t_cta)
    lembut(c, teks(cta[1], 'big', 122, PUTIH, 4), W/2-20, 420, t, t_cta+.2)
    lembut(c, teks(cta[2], 'round', 76, (70, 45, 35), box=(255, 250, 242, 235)), W/2-20, 1560, t, t_cta+.5)
    return c

def suara(path):
    """bunyi klik tiap kartu lewat"""
    SR = 48000; out = np.zeros(int(END*SR), np.float32)
    tik = (np.random.default_rng(1).uniform(-1, 1, 900)*np.exp(-np.arange(900)/130)).astype(np.float32)
    terakhir, tl = 0, -1
    for i in range(3550):
        t = i/1000; n = round(posisi_p(t))
        if n != terakhir and t-tl > .045:
            a = int(t*SR); out[a:a+900] += tik*.25; tl = t
        terakhir = n
    a = int(TAP*SR); out[a:a+900] += tik*.5
    w = wave.open(path, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(out, -1, 1)*32767).astype(np.int16).tobytes()); w.close()

if sys.argv[2] == '--stills':
    S = [Image.fromarray(frame(float(t))).resize((360, 640)) for t in sys.argv[3].split(',')]
    o = Image.new('RGB', (360*min(len(S), 5), 640*((len(S)+4)//5)))
    for i, s in enumerate(S): o.paste(s, ((i % 5)*360, (i//5)*640))
    o.save('stills.jpg'); print('stills.jpg')
else:
    wav = os.path.join(TMP, 'klik.wav'); suara(wav)
    audio = ['-i', wav]
    if CFG.get('musik'):
        audio += ['-i', jalur(CFG['musik']), '-filter_complex', '[1][2]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[o]', '-map', '0:v', '-map', '[o]']
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          *audio, '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-ar', '48000',
                          '-movflags', '+faststart', '-t', str(END), sys.argv[2]], stdin=subprocess.PIPE)
    for i in range(int(END*FPS)): p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close(); p.wait(); print(sys.argv[2])
