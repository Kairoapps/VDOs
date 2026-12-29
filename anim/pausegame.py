"""Pause-game shorts (samples, 2026-12-29): 6-7 second loops the viewer tries to pause at the right frame.
Usage: python3 anim/pausegame.py <snooze|challenge> <out.mp4>
Pixel-art scene drawn in code at 180 px wide and shown 6x with hard pixels; text and UI at full resolution."""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
ROOT = os.path.dirname(os.path.abspath(__file__))
BOLD = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
XB = "/usr/share/fonts/truetype/google-fonts/Poppins-ExtraBold.ttf"
if not os.path.exists(XB): XB = BOLD
def F(s, heavy=False): return ImageFont.truetype(XB if heavy else BOLD, s)
ICON = Image.open(os.path.join(ROOT, "assets", "icon.png")).convert("RGBA")

ORANGE, GREEN, RED, WHITE, INK = (240, 106, 57), (90, 220, 130), (232, 70, 86), (255, 255, 255), (20, 18, 34)

def gradient(top, bot):
    a = np.linspace(0, 1, H)[:, None, None]
    img = (np.array(top)[None, None, :] * (1 - a) + np.array(bot)[None, None, :] * a)
    return Image.fromarray(np.repeat(img, W, axis=1).astype("uint8"), "RGB")

def stars(d, seed=3):
    r = np.random.RandomState(seed)
    for _ in range(70):
        x, y = r.randint(0, W), r.randint(0, 1250); s = r.choice([3, 3, 6])
        d.rectangle([x, y, x + s, y + s], fill=(255, 255, 255, 120))

def text_c(d, xy, s, font, fill, stroke=8, sfill=INK):
    d.text(xy, s, font=font, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=sfill)

def pill(d, cx, cy, s, font, bg, fg=WHITE, pad=(34, 16)):
    l, t, r, b = d.textbbox((0, 0), s, font=font)
    w, h = r - l + pad[0] * 2, b - t + pad[1] * 2
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=h / 2, fill=bg, outline=INK, width=5)
    d.text((cx, cy), s, font=font, fill=fg, anchor="mm")

def brand(img, line):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 150, 1430, 930, 1570
    d.rounded_rectangle([x0, y0, x1, y1], radius=34, fill=WHITE, outline=INK, width=6)
    ic = ICON.resize((100, 100), Image.LANCZOS)
    img.paste(ic, (x0 + 22, y0 + 20), ic)
    d.text((x0 + 144, y0 + 44), "Unsnooze", font=F(46, True), fill=INK, anchor="lm")
    d.text((x0 + 146, y0 + 98), line, font=F(26), fill=(90, 86, 110), anchor="lm")

# ---------------------------------------------------------------- pixel scene helpers (180 x 150, shown 6x)
SW, SH, SC = 180, 150, 6
def px(d, x, y, w, h, c): d.rectangle([x, y, x + w - 1, y + h - 1], fill=c)

def person_head(d, x, y, skin, hair, awake=False, size=22):
    px(d, x, y, size, size, skin)
    px(d, x - 1, y - 4, size + 2, 7, hair); px(d, x - 1, y, 4, 9, hair)
    for i in (4, 10, 15): px(d, x + i, y - 7, 4, 4, hair)
    ey = y + 11
    if awake:
        px(d, x + 5, ey - 2, 3, 4, INK); px(d, x + 14, ey - 2, 3, 4, INK)
    else:
        px(d, x + 4, ey, 5, 1, INK); px(d, x + 13, ey, 5, 1, INK)
    px(d, x + 8, y + 17, 6, 1, (150, 80, 70))
    px(d, x + 2, y + 14, 3, 2, (232, 150, 130)); px(d, x + 17, y + 14, 3, 2, (232, 150, 130))

def scene_snooze(p, snoozed, saved):
    im = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # window + moon
    px(d, 14, 22, 40, 34, (40, 44, 90)); px(d, 16, 24, 36, 30, (24, 28, 66)); px(d, 33, 24, 2, 30, (40, 44, 90)); px(d, 16, 38, 36, 2, (40, 44, 90))
    px(d, 40, 27, 8, 8, (250, 232, 160)); px(d, 43, 27, 5, 5, (24, 28, 66))
    # bed
    px(d, 8, 62, 6, 62, (70, 46, 110)); px(d, 8, 62, 112, 8, (70, 46, 110))
    px(d, 12, 86, 112, 30, (236, 232, 250))
    px(d, 16, 74, 40, 18, WHITE); px(d, 16, 90, 40, 2, (210, 206, 230))
    quilt = (122, 92, 220) if not snoozed else (160, 80, 150)
    px(d, 52, 88, 72, 34, quilt)
    for i in range(0, 72, 12): px(d, 52 + i, 88, 6, 34, (104, 76, 200) if not snoozed else (140, 66, 132))
    px(d, 12, 116, 112, 8, (58, 38, 94)); px(d, 14, 124, 6, 8, (58, 38, 94)); px(d, 116, 124, 6, 8, (58, 38, 94))
    # nightstand + phone
    px(d, 132, 96, 40, 36, (120, 84, 60)); px(d, 132, 96, 40, 4, (150, 108, 78)); px(d, 148, 112, 8, 3, (240, 200, 120))
    scr = (36, 30, 60) if snoozed else (255, 150, 60)
    px(d, 142, 66, 22, 30, INK); px(d, 144, 68, 18, 26, scr)
    if not snoozed:
        px(d, 147, 85, 12, 6, WHITE)                       # the snooze button
        for k in range(3):                                 # ring marks
            o = (k * 2 + int(p * 40)) % 6
            px(d, 138 - o, 62 + k * 10, 2, 5, (255, 220, 120)); px(d, 166 + o, 62 + k * 10, 2, 5, (255, 220, 120))
    # head on the pillow
    person_head(d, 26, 66, (224, 172, 132), (60, 40, 30), awake=saved)
    if snoozed:
        for i, (zx, zy) in enumerate([(56, 56), (64, 46), (74, 34)]):
            s = 3 + i; px(d, zx, zy, s * 2, 1, WHITE); px(d, zx, zy + s, s * 2, 1, WHITE)
            for k in range(s): px(d, zx + s * 2 - 2 - k * 2, zy + k, 2, 1, WHITE)
    # the arm: shoulder on the quilt -> the snooze button
    sx, sy = 60, 96
    reach = min(1.0, p / 0.8); e = reach * reach * (3 - 2 * reach)
    hx, hy = sx + (150 - sx) * e, sy + (86 - sy) * e - math.sin(e * math.pi) * 16
    if snoozed: hx, hy = 150, 88
    n = 14
    for i in range(n + 1):
        t = i / n; ax, ay = sx + (hx - sx) * t, sy + (hy - sy) * t - math.sin(t * math.pi) * 5
        px(d, int(ax) - 3, int(ay) - 3, 7, 7, (240, 236, 250) if i < n - 2 else (224, 172, 132))
    px(d, int(hx) - 4, int(hy) - 4, 9, 9, (224, 172, 132))
    return im.resize((SW * SC, SH * SC), Image.NEAREST)

# ---------------------------------------------------------------- sample 1: pause before he hits snooze
def frames_snooze():
    cycles = [1.7, 1.55, 1.4, 1.3]                    # each reach is a little faster
    hit, g0 = 0.80, 0.74                              # the hand lands at 80 %; the green window is the 2 frames before
    clock = 6 * 60; ev = []; fr = []
    for T in cycles:
        n = round(T * FPS)
        for i in range(n):
            p = i / n; snoozed = p >= hit; perfect = g0 <= p < hit
            bg = gradient((120, 28, 52), (160, 44, 60)) if snoozed else gradient((22, 22, 58), (52, 40, 110))
            img = bg.convert("RGBA"); d = ImageDraw.Draw(img, "RGBA"); stars(d)
            text_c(d, (540, 300), "pause before he hits", F(66, True), WHITE)
            text_c(d, (540, 384), "SNOOZE", F(92, True), ORANGE)
            d.text((540, 458), "6:00 AM, gym day 1", font=F(34), fill=(210, 206, 240), anchor="mm")
            # timing bar
            bx0, bx1, by = 150, 930, 540
            d.rounded_rectangle([bx0, by - 16, bx1, by + 16], radius=16, fill=(96, 110, 220), outline=INK, width=5)
            gx0, gx1 = bx0 + (bx1 - bx0) * g0, bx0 + (bx1 - bx0) * hit
            d.rectangle([gx1, by - 11, bx1 - 6, by + 11], fill=RED)
            d.rectangle([gx0, by - 11, gx1, by + 11], fill=GREEN)
            mx = bx0 + (bx1 - bx0) * p
            d.polygon([(mx - 22, by - 58), (mx + 22, by - 58), (mx, by - 20)], fill=WHITE, outline=INK)
            ms = round((p - (g0 + hit) / 2) * T * 1000)
            if perfect: pill(d, 540, 626, "PERFECT! HE'S UP", F(40, True), GREEN, INK)
            elif snoozed: pill(d, 540, 626, f"TOO LATE  +{ms} ms", F(40, True), RED)
            elif p > g0 - 0.14: pill(d, 540, 626, f"SO CLOSE  {ms} ms", F(40, True), ORANGE)
            else: pill(d, 540, 626, f"TOO EARLY  {ms} ms", F(40, True), (70, 150, 240))
            sc = scene_snooze(p, snoozed, perfect); img.alpha_composite(sc, (0, 520))
            d = ImageDraw.Draw(img, "RGBA")
            c = clock + (9 if snoozed else 0)
            d.rounded_rectangle([660, 700, 990, 830], radius=22, fill=INK, outline=(70, 60, 110), width=5)
            d.text((825, 765), f"{c // 60}:{c % 60:02d}", font=F(88, True), fill=(255, 90, 80) if snoozed else (255, 196, 70), anchor="mm")
            if snoozed:
                d.text((825, 866), "+9 MIN", font=F(40, True), fill=WHITE, anchor="mm", stroke_width=5, stroke_fill=INK)
                k = min(1.0, (p - hit) * n / 4); s = int(120 - 26 * k)
                st = Image.new("RGBA", (760, 240), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
                sd.text((380, 120), "SNOOZED!", font=F(s, True), fill=(255, 214, 90), anchor="mm", stroke_width=12, stroke_fill=INK)
                st = st.rotate(8, resample=Image.BICUBIC); img.alpha_composite(st, (40, 1060))
            brand(img, "the alarm you can't just tap off")
            pill(ImageDraw.Draw(img), 540, 1372, "how many tries did it take you?", F(34), WHITE, INK)
            fr.append(img.convert("RGB"))
            if i == round(hit * n): ev.append((len(fr) / FPS, "thud"))
            elif i % 3 == 0 and not snoozed: ev.append((len(fr) / FPS, ("tick", 500 + 900 * p)))
        clock += 9
    return fr, ev

# ---------------------------------------------------------------- sample 2: pause to get tomorrow's alarm challenge
CH = [("20 SQUATS", "half squats don't count", (240, 106, 57)), ("10 PUSH-UPS", "phone on the floor", (232, 70, 86)),
      ("SCAN YOUR TOOTHPASTE", "walk to the bathroom first", (70, 150, 240)), ("SOLVE THE MAZE", "draw your way to the flag", (150, 110, 240)),
      ("DANCE", "stop moving and the timer freezes", (240, 90, 170)), ("CLIMB THE STAIRS", "real stairs", (60, 190, 170)),
      ("SIMON SAYS", "touch your nose and hold", (250, 190, 60)), ("MATH", "before your eyes are open", (90, 200, 120)),
      ("MAKE YOUR BED", "then take a photo of it", (120, 170, 250)), ("CUP SHUFFLE", "follow the ball", (240, 140, 60)),
      ("SHAKE YOUR PHONE", "hard", (232, 70, 86)), ("JUMPING JACKS", "whole body in frame", (150, 110, 240)),
      ("ALL FOUR IN A ROW", "up to 4 challenges on one alarm", (20, 18, 34))]

def scene_person(k, col):
    im = Image.new("RGBA", (SW, SH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    b = [0, -3, 0, 3][k % 4]; cx = 90
    px(d, cx - 34, 138, 68, 5, (0, 0, 0, 70))
    px(d, cx - 13, 96 + b, 11, 40 - b, (46, 58, 90)); px(d, cx + 2, 96 + b, 11, 40 - b, (46, 58, 90))
    px(d, cx - 15, 134, 14, 6, WHITE); px(d, cx + 1, 134, 14, 6, WHITE)
    px(d, cx - 17, 56 + b, 34, 42, col if col != INK else ORANGE)
    up = k % 2 == 0
    for side in (-1, 1):
        ax = cx + side * 17 - (9 if side < 0 else 0)
        if up: px(d, ax, 34 + b, 9, 30, col if col != INK else ORANGE); px(d, ax, 28 + b, 9, 9, (122, 74, 46))
        else: px(d, ax, 58 + b, 9, 30, col if col != INK else ORANGE); px(d, ax, 86 + b, 9, 9, (122, 74, 46))
    person_head(d, cx - 13, 28 + b, (122, 74, 46), (20, 16, 14), awake=True, size=26)
    return im.resize((SW * 4, SH * 4), Image.NEAREST)

def frames_challenge():
    fr = []; ev = []; total = int(6.6 * FPS); hold = 3; order = list(range(12))
    r = np.random.RandomState(11); seq = []
    while len(seq) < total // hold + 2:
        r.shuffle(order); seq += [o for o in order if not seq or o != seq[-1]]
    seq[len(seq) // 2] = 12                                  # the rare one, once per loop
    bgc = gradient((250, 196, 150), (240, 128, 90))
    for f in range(total):
        k = f // hold; name, sub, col = CH[seq[k]]
        img = bgc.copy().convert("RGBA"); d = ImageDraw.Draw(img, "RGBA")
        text_c(d, (540, 290), "pause to get", F(70, True), WHITE)
        text_c(d, (540, 380), "tomorrow's alarm", F(84, True), (255, 226, 110))
        d.text((540, 458), "you have to do it to turn it off", font=F(34), fill=INK, anchor="mm")
        # the card
        d.rounded_rectangle([110, 530, 970, 800], radius=40, fill=col, outline=INK, width=8)
        d.text((540, 560), "RARE" if seq[k] == 12 else "TOMORROW, 6:30 AM", font=F(30, True), fill=(255, 226, 110) if seq[k] == 12 else (255, 255, 255), anchor="mt")
        fs = 84
        while d.textlength(name, font=F(fs, True)) > 800: fs -= 4
        d.text((540, 672), name, font=F(fs, True), fill=WHITE, anchor="mm")
        d.text((540, 752), sub, font=F(32), fill=(255, 255, 255), anchor="mm")
        img.alpha_composite(scene_person(k, col), (180, 770))
        pill(ImageDraw.Draw(img), 540, 1380, "which one did you get?", F(34), WHITE, INK)
        brand(img, "21 challenges. it rings until you finish one.")
        fr.append(img.convert("RGB"))
        if f % hold == 0: ev.append((f / FPS, ("tick", 1500 if seq[k] == 12 else 700 + 60 * (seq[k] % 5))))
    return fr, ev

# ---------------------------------------------------------------- sound + mux
def audio(ev, dur, path):
    sr = 44100; a = np.zeros(int(dur * sr) + sr // 2)
    for t, e in ev:
        i = int(t * sr)
        if e == "thud":
            n = int(0.28 * sr); x = np.arange(n) / sr
            s = np.sin(2 * np.pi * (140 * np.exp(-x * 9)) * x * 3) * np.exp(-x * 14) * 0.9
        else:
            n = int(0.035 * sr); x = np.arange(n) / sr
            s = np.sin(2 * np.pi * e[1] * x) * np.exp(-x * 90) * 0.28
        a[i:i + n] += s[:len(a) - i]
    a = np.clip(a[:int(dur * sr)], -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a * 32767).astype("<i2").tobytes())

def main(kind, out):
    fr, ev = frames_snooze() if kind == "snooze" else frames_challenge()
    wav = out + ".wav"; audio(ev, len(fr) / FPS, wav)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for f in fr: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait(); os.remove(wav)
    n = len(fr); idx = [int(i * (n - 1) / 7) for i in range(8)]
    sheet = Image.new("RGB", (270 * 8, 480))
    for j, i in enumerate(idx): sheet.paste(fr[i].resize((270, 480)), (270 * j, 0))
    sheet.save(out.replace(".mp4", ".sheet.jpg"), quality=85)
    print(out, round(n / FPS, 2), "s")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
