import subprocess, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC, OUT = sys.argv[1], sys.argv[2]
W, H, FPS = 720, 1280, 30
N = int(61.48 * FPS)

CREAM = (250, 243, 230); GOLD = (201, 164, 92); GOLD_L = (236, 214, 160)
BROWN = (59, 42, 26); WHITE = (255, 255, 255)
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
F = lambda p, s: ImageFont.truetype(p, s)
_ef = ImageFont.truetype(EMOJI, 109)

def emoji(ch, size):
    im = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=_ef, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def ctext(d, y, txt, font, fill, cx=W // 2):
    w = d.textlength(txt, font=font); d.text((cx - w / 2, y), txt, font=font, fill=fill)

def pill(d, cy, txt, cx=W // 2):
    f = F(SANS, 30); w = d.textlength(txt, font=f) + 56
    d.rounded_rectangle((cx - w / 2, cy - 30, cx + w / 2, cy + 30), 30, fill=GOLD)
    ctext(d, cy - 19, txt, f, WHITE, cx)

def card_base(t, step, title, sub=None):
    c = Image.new("RGBA", (620, 760), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, 619, 759), 44, fill=CREAM, outline=GOLD_L, width=4)
    if step: pill(d, 80, step, 310)
    ctext(d, 140, title, F(SERIF, 64), BROWN, 310)
    if sub: ctext(d, 222, sub, F(SANS, 26), GOLD, 310)
    return c, d

# ---- individual inserts: fn(t in seconds since start, dur) -> RGBA card 620x760
def c1(t, D):
    c, d = card_base(t, "ÉTAPE 1", "Filme-toi", "en train de faire un truc simple")
    items = [("🛏️", "Faire ton lit"), ("☕", "Boire un café"), ("🌲", "Marcher en forêt")]
    for i, (e, txt) in enumerate(items):
        k = ease((t - 0.25 - i * 0.25) / 0.3)
        if k <= 0: continue
        y = 300 + i * 130; x = 70 + int((1 - k) * 80)
        d.rounded_rectangle((x, y, x + 480, y + 100), 26, fill=WHITE)
        c.alpha_composite(emoji(e, 60), (x + 24, y + 20))
        d.text((x + 110, y + 30), txt, font=F(SANS, 32), fill=BROWN)
    return c

def c2(t, D):
    c, d = card_base(t, "ÉTAPE 2", "Coupe à 7 s", "le chiffre magique ✨".replace(" ✨", ""))
    x0, x1, y = 60, 560, 400
    d.rounded_rectangle((x0, y, x1, y + 90), 18, fill=(232, 222, 202))
    for i in range(12):  # fake clip thumbnails
        xx = x0 + 8 + i * 41
        d.rounded_rectangle((xx, y + 10, xx + 35, y + 80), 6, fill=(214, 196, 160))
    cut = x0 + (x1 - x0) * 7 / 15
    k = ease((t - 0.2) / 0.9); ph = x0 + (cut - x0) * k
    if k >= 1:  # greyed out part after the cut
        d.rectangle((cut, y, x1, y + 90), fill=(200, 190, 175, 255))
        d.line((cut + 10, y + 10, x1 - 10, y + 80), fill=(170, 160, 145), width=4)
    d.rectangle((ph - 3, y - 25, ph + 3, y + 115), fill=BROWN)
    d.ellipse((ph - 14, y - 40, ph + 14, y - 12), fill=BROWN)
    if k >= 1: c.alpha_composite(emoji("✂️", 64), (int(cut) + 14, y + 100))
    for s, lab in ((0, "0 s"), (7, "7 s"), (15, "15 s")):
        xx = x0 + (x1 - x0) * s / 15
        ctext(d, y + 200, lab, F(SANS, 28 if s != 7 else 40), GOLD if s == 7 else BROWN, int(xx))
    ctext(d, 650, "Court = regardé jusqu'au bout", F(SANS, 28), BROWN, 310)
    return c

def c3(t, D):
    c, d = card_base(t, "ÉTAPE 3", "Volume d'origine", "on coupe le son de ta vidéo")
    k = ease((t - 0.3) / 0.9); v = 1 - k
    x0, x1, y = 90, 530, 470
    d.rounded_rectangle((x0, y - 8, x1, y + 8), 8, fill=(225, 214, 192))
    d.rounded_rectangle((x0, y - 8, x0 + (x1 - x0) * v + 8, y + 8), 8, fill=GOLD)
    kx = x0 + (x1 - x0) * v
    d.ellipse((kx - 22, y - 22, kx + 22, y + 22), fill=WHITE, outline=GOLD, width=5)
    c.alpha_composite(emoji("🔇" if v < 0.05 else "🔊", 90), (265, 300))
    ctext(d, 540, f"{round(v * 100)} %", F(SANS, 96), BROWN, 310)
    return c

def c4(t, D):
    c, d = card_base(t, "ÉTAPE 4", "Dashboard pro", "tout en bas ↓")
    rows = ["Statistiques", "Outils", "Sons tendance"]
    sel = ease((t - 0.9) / 0.3)
    for i, r in enumerate(rows):
        k = ease((t - 0.15 - i * 0.2) / 0.3)
        if k <= 0: continue
        y = 300 + i * 120; hi = i == 2 and sel > 0
        d.rounded_rectangle((70, y, 550, y + 96), 24, fill=GOLD if hi else WHITE)
        d.text((110, y + 28), r, font=F(SANS, 34), fill=WHITE if hi else BROWN)
        if hi: c.alpha_composite(emoji("🎵", 52), (470, y + 22))
    ctext(d, 680, "Choisis-en un → ajoute-le", F(SANS, 28), BROWN, 310)
    return c

def c5(t, D):
    c, d = card_base(t, "ÉTAPE 5", "La plus", None)
    ctext(d, 215, "importante", F(SERIF, 64), BROWN, 310)
    s = 1 + 0.08 * math.sin(t * 8) * (1 - ease(t / 1.5))
    e = emoji("🔑", int(170 * s)); c.alpha_composite(e, (310 - e.width // 2, 330))
    d.rounded_rectangle((100, 600, 520, 680), 40, fill=BROWN)
    ctext(d, 622, "Ne la saute pas", F(SANS, 32), CREAM, 310)
    return c

def c6(t, D):
    c, d = card_base(t, None, "Cherche les", None)
    ctext(d, 60, "Dans ta niche", F(SANS, 30), GOLD, 310)
    ctext(d, 215, "Reels à +1M", F(SERIF, 64), BROWN, 310)
    k = ease((t - 0.1) / 1.4); n = int(1_000_000 * k)
    ctext(d, 360, f"{n:,}".replace(",", " "), F(SANS, 84), GOLD, 310)
    ctext(d, 470, "vues", F(SANS, 34), BROWN, 310)
    d.rounded_rectangle((70, 570, 550, 680), 28, fill=WHITE)
    c.alpha_composite(emoji("🎣", 56), (95, 596))
    d.text((170, 590), "Reprends leur", font=F(SANS, 28), fill=BROWN)
    d.text((170, 626), "accroche mot pour mot", font=F(SANS, 28), fill=GOLD)
    return c

def c7(t, D):
    c, d = card_base(t, "RÉCAP", "Ton Reel à 1M", None)
    steps = ["Filme-toi", "Coupe à 7 s", "Volume à 0", "Son tendance", "Accroche qui a cartonné"]
    for i, s in enumerate(steps):
        k = ease((t - 0.15 - i * 0.3) / 0.25)
        y = 250 + i * 96
        d.rounded_rectangle((60, y, 560, y + 78), 22, fill=WHITE)
        d.ellipse((80, y + 17, 124, y + 61), fill=GOLD if k > 0 else (225, 214, 192))
        if k > 0: d.line((91, y + 40, 100, y + 50, 115, y + 28), fill=WHITE, width=6, joint="curve")
        d.text((145, y + 22), f"{i + 1}. {s}", font=F(SANS, 30), fill=BROWN)
    return c

MASK = Image.linear_gradient("L").resize((W, 60)).crop((0, 0, W, 60))
MASK = Image.new("L", (W, H - 940), 255); MASK.paste(Image.linear_gradient("L").resize((W, 60)), (0, 0))
INSERTS = [(4.55, 2.3, c1), (12.2, 2.2, c2), (16.4, 2.2, c3), (20.3, 2.2, c4),
           (29.6, 2.3, c5), (39.2, 2.3, c6), (46.9, 2.6, c7)]
PUNCH = [(2.0, 4.5), (14.4, 16.4), (23.0, 26.5), (34.0, 37.0), (42.0, 44.0), (50.0, 53.0), (57.0, 59.5)]

def punch(fr, z=1.15):
    w, h = int(W / z), int(H / z)
    return fr.crop(((W - w) // 2, (H - h) // 2, (W - w) // 2 + w, (H - h) // 2 + h)).resize((W, H), Image.LANCZOS)

dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                        "-i", "-", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "video_only.mp4"], stdin=subprocess.PIPE)
i = 0
while True:
    raw = dec.stdout.read(W * H * 3)
    if len(raw) < W * H * 3: break
    tt = i / FPS; fr = Image.frombytes("RGB", (W, H), raw)
    if any(a <= tt < b for a, b in PUNCH): fr = punch(fr)
    for st, du, fn in INSERTS:
        if st <= tt < st + du:
            lt = tt - st
            kin = ease(lt / 0.28); kout = ease((st + du - tt) / 0.22)
            k = min(kin, kout)
            bg = fr.filter(ImageFilter.GaussianBlur(18))
            bg = Image.blend(bg, Image.new("RGB", (W, H), BROWN), 0.35)
            orig = fr
            fr = Image.blend(fr, bg, k)
            fr.paste(orig.crop((0, 940, W, H)), (0, 940), MASK)
            fr = fr.convert("RGBA")
            card = fn(lt, du)
            sc = 0.85 + 0.15 * k
            card = card.resize((int(620 * sc), int(760 * sc)), Image.LANCZOS)
            a = card.getchannel("A").point(lambda p: int(p * k)); card.putalpha(a)
            y = (H - card.height) // 2 - 40 + int((1 - kin) * 120)
            fr.alpha_composite(card, ((W - card.width) // 2, y)); fr = fr.convert("RGB")
    enc.stdin.write(fr.tobytes()); i += 1
enc.stdin.close(); enc.wait(); dec.wait()
print("frames", i, "insert starts:", ",".join(str(s) for s, _, _ in INSERTS))
