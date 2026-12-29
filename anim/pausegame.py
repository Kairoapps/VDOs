"""Pause-game shorts (2026-12-29): 6-7 second loops the viewer tries to pause on the right frame.
Usage: python3 anim/pausegame.py <snooze|challenge> <out.mp4>
The picture is the low-poly scene (anim/lowpoly, the pixelated PS1 look of the /low-poly Claude skill, 360x640 shown 3x with
hard pixels); the game UI (title, timing bar, result pill, store bar) is drawn on top in 2D. No narration."""
import glob, json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
BOLD = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
XB = "/usr/share/fonts/truetype/google-fonts/Poppins-ExtraBold.ttf"
MED = os.path.join(HERE, "assets", "fonts", "Poppins-Medium.ttf")
if not os.path.exists(XB): XB = BOLD
def F(s, heavy=False): return ImageFont.truetype(XB if heavy else BOLD, s)
ORANGE, GREEN, RED, WHITE, INK = (240, 106, 57), (90, 220, 130), (232, 70, 86), (255, 255, 255), (20, 18, 34)

# ---------------------------------------------------------------- 3D frames from the low-poly scene
def render3d(work, shots, look):
    rdir = os.path.join(work, "render"); os.makedirs(rdir, exist_ok=True)
    total = shots[-1]["t1"]
    json.dump(dict(fps=FPS, total=total, shots=shots, id=os.path.basename(work), look=look, render="ps1"), open(os.path.join(rdir, "spec.json"), "w"), indent=1)
    lp = os.path.join(HERE, "lowpoly")
    if not os.path.exists(os.path.join(lp, "node_modules", "playwright-core")):
        subprocess.run(["npm", "install", "--silent", "--no-audit", "--no-fund"], cwd=lp, check=True)
    r = subprocess.run(["node", os.path.join(lp, "render.mjs"), rdir, "all"], capture_output=True, text=True)
    fs = sorted(glob.glob(os.path.join(rdir, "frames", "f_*.png")))
    if len(fs) < int(total * FPS) - 2: sys.exit(f"3D render failed ({len(fs)} frames)\n{r.stdout[-800:]}\n{r.stderr[-800:]}")
    return lambda i: Image.open(fs[min(max(i, 0), len(fs) - 1)]).convert("RGB").resize((W, H), Image.NEAREST).convert("RGBA")

# ---------------------------------------------------------------- 2D UI
def text_c(d, xy, s, font, fill, stroke=9, sfill=INK):
    d.text(xy, s, font=font, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=sfill)

def pill(d, cx, cy, s, font, bg, fg=WHITE, pad=(36, 18)):
    l, t, r, b = d.textbbox((0, 0), s, font=font)
    w, h = r - l + pad[0] * 2, b - t + pad[1] * 2
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=h / 2, fill=bg, outline=INK, width=6)
    d.text((cx, cy), s, font=font, fill=fg, anchor="mm")

_BAR = None
def store_bar():
    """The always-on store bar: app icon, the app's name and the App Store badge (Unsnooze is iPhone only, so one badge)."""
    global _BAR
    if _BAR: return _BAR
    bw, bh = 880, 216
    im = Image.new("RGBA", (bw + 24, bh + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 14, bw + 6, bh + 14], radius=44, fill=(0, 0, 0, 90))
    d.rounded_rectangle([0, 0, bw, bh], radius=44, fill=WHITE, outline=(110, 90, 200), width=7)
    ic = Image.open(os.path.join(HERE, "assets", "icon.png")).convert("RGBA").resize((152, 152), Image.LANCZOS)
    m = Image.new("L", ic.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 151, 151], radius=36, fill=255)
    im.paste(ic, (32, 32), m)
    d.text((216, 56), "Unsnooze", font=F(60, True), fill=(34, 26, 84), anchor="lm")
    # the App Store badge, as on the download card in build.py
    b = Image.new("RGBA", (500, 148), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
    bd.rounded_rectangle([0, 0, 499, 147], radius=26, fill=(0, 0, 0, 255)); bd.rounded_rectangle([2, 2, 497, 145], radius=24, outline=(166, 166, 166, 255), width=3)
    b.paste((255, 255, 255, 255), (26, 14), Image.open(os.path.join(HERE, "assets", "apple_mask.png")).convert("L"))
    mf = lambda s: ImageFont.truetype(MED, s)
    bd.text((156, 22), "Download on the", font=mf(30), fill=WHITE); bd.text((154, 52), "App Store", font=mf(64), fill=WHITE)
    b = b.resize((372, 110), Image.LANCZOS); im.alpha_composite(b, (214, 92))
    _BAR = im; return im

def put_bar(img, y=1404): b = store_bar(); img.alpha_composite(b, ((W - b.width + 24) // 2, y))

def tint(img, col, a): return Image.blend(img, Image.new("RGBA", img.size, col + (255,)), a)

# ---------------------------------------------------------------- 1: pause before he hits snooze
def frames_snooze(work):
    cycles = [1.7, 1.55, 1.4, 1.3]                    # each reach is a little faster
    hit, g0 = 0.80, 0.74                              # the hand lands at 80 %; the green window is the 2 frames before
    cam = {"c": [-1.2, 2.75, 0.75], "l": [-1.82, 0.55, -1.6], "fov": 54, "mood": "dawn"}
    shots = []; t = 0.0; clock = 6 * 60; ns = []
    cs = lambda c: f"{c // 60}:{c % 60:02d}"
    for T in cycles:
        n = round(T * FPS); ns.append(n)
        shots.append(dict(name="pause_snooze", t0=round(t, 4), t1=round(t + n / FPS, 4), p=dict(cam, clock=cs(clock), clock2=cs(clock + 9)))); t += n / FPS; clock += 9
    look = {"hairStyle": "spiky", "hair": "#3a6ad0", "top": "#f2d24a", "top2": "#d0b030"}
    get = render3d(work, shots, look)
    fr = []; ev = []; clock = 6 * 60; gi = 0
    for T, n in zip(cycles, ns):
        for i in range(n):
            p = i / n; snoozed = p >= hit; perfect = g0 <= p < hit
            img = get(gi); gi += 1
            if snoozed: img = tint(img, (190, 30, 60), 0.42)
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([0, 0, W, 640], fill=(14, 12, 40, 120)); img.alpha_composite(sh)
            d = ImageDraw.Draw(img, "RGBA")
            text_c(d, (540, 236), "pause before he hits", F(68, True), WHITE)
            text_c(d, (540, 326), "SNOOZE", F(100, True), ORANGE)
            d.text((540, 404), "6:00 AM, gym day 1", font=F(36), fill=(226, 222, 250), anchor="mm", stroke_width=4, stroke_fill=INK)
            bx0, bx1, by = 140, 940, 500                      # the timing bar
            d.rounded_rectangle([bx0, by - 18, bx1, by + 18], radius=18, fill=(96, 110, 220), outline=INK, width=6)
            gx0, gx1 = bx0 + (bx1 - bx0) * g0, bx0 + (bx1 - bx0) * hit
            d.rectangle([gx1, by - 12, bx1 - 7, by + 12], fill=RED); d.rectangle([gx0, by - 12, gx1, by + 12], fill=GREEN)
            mx = bx0 + (bx1 - bx0) * p
            d.polygon([(mx - 24, by - 62), (mx + 24, by - 62), (mx, by - 22)], fill=WHITE, outline=INK)
            ms = round((p - (g0 + hit) / 2) * T * 1000)
            if perfect: pill(d, 540, 592, "PERFECT! HE'S UP", F(42, True), GREEN, INK)
            elif snoozed: pill(d, 540, 592, f"TOO LATE  +{ms} ms", F(42, True), RED)
            elif p > g0 - 0.14: pill(d, 540, 592, f"SO CLOSE  {ms} ms", F(42, True), ORANGE)
            else: pill(d, 540, 592, f"TOO EARLY  {ms} ms", F(42, True), (70, 150, 240))
            c = clock + (9 if snoozed else 0)
            d.rounded_rectangle([700, 660, 980, 770], radius=22, fill=INK, outline=(90, 80, 140), width=5)
            d.text((840, 714), cs(c), font=F(78, True), fill=(255, 90, 80) if snoozed else (255, 196, 70), anchor="mm")
            if snoozed:
                d.text((840, 812), "+9 MIN", font=F(42, True), fill=WHITE, anchor="mm", stroke_width=6, stroke_fill=INK)
                k = min(1.0, (p - hit) * n / 4); s = int(150 - 30 * k)
                st = Image.new("RGBA", (860, 280), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
                sd.text((430, 140), "SNOOZED!", font=F(s, True), fill=(255, 214, 90), anchor="mm", stroke_width=14, stroke_fill=INK)
                st = st.rotate(8, resample=Image.BICUBIC); img.alpha_composite(st, (190, 1090))
            put_bar(img)
            fr.append(img.convert("RGB"))
            if i == round(hit * n): ev.append((len(fr) / FPS, "thud"))
            elif i % 3 == 0 and not snoozed: ev.append((len(fr) / FPS, ("tick", 500 + 900 * p)))
        clock += 9
    return fr, ev

# ---------------------------------------------------------------- 2: pause to get tomorrow's alarm challenge
CH = [("20 SQUATS", "half squats don't count", (240, 106, 57), "squats", {}, 0.3),
      ("10 PUSH-UPS", "phone on the floor", (232, 70, 86), "pushups", {}, 0.3),
      ("DANCE", "stop moving and the timer freezes", (240, 90, 170), "dance", {}, 0.2),
      ("SIMON SAYS", "touch your nose and hold", (224, 160, 30), "simon_says", {}, 0.6),
      ("CLIMB THE STAIRS", "real stairs", (40, 170, 150), "stair_climb", {}, 0.3),
      ("THE 67", "both hands, keep going", (150, 110, 240), "hands_67", {}, 0.3),
      ("SHAKE YOUR PHONE", "hard", (232, 70, 86), "shake_phone", {}, 0.3),
      ("SCAN YOUR TOOTHPASTE", "walk to the bathroom first", (70, 150, 240), "bathroom", {"mode": "scan"}, 0.4),
      ("WALK IT OFF", "phone in hand, keep moving", (90, 190, 110), "kitchen_walk", {}, 0.3),
      ("TYPE A SENTENCE", "one you wrote last night", (240, 140, 60), "phone_tap", {}, 0.3)]
SEG = 1.6

def frames_challenge(work):
    shots = [dict(name=c[3], t0=round(i * SEG, 3), t1=round((i + 1) * SEG, 3), p=c[4]) for i, c in enumerate(CH)]
    look = {"hairStyle": "bun", "hair": "#15100e", "skin": "#7a4a2e", "skinD": "#5a321c", "cheek": "#9a4a32", "glasses": True, "top": "#f2d24a", "top2": "#d0b030", "pants": "#3a4a3a"}
    get = render3d(work, shots, look)
    fr = []; ev = []; total = int(6.6 * FPS); hold = 3; order = list(range(len(CH)))
    r = np.random.RandomState(11); seq = []
    while len(seq) < total // hold + 2:
        r.shuffle(order); seq += [o for o in order if not seq or o != seq[-1]]
    for f in range(total):
        k = f // hold; ci = seq[k]; name, sub, col = CH[ci][:3]
        src = ci * SEG + CH[ci][5] + (f / FPS) % (SEG - CH[ci][5] - 0.1)
        img = get(int(src * FPS))
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([0, 0, W, 470], fill=(14, 12, 40, 120)); img.alpha_composite(sh)
        d = ImageDraw.Draw(img, "RGBA")
        text_c(d, (540, 222), "pause to get", F(72, True), WHITE)
        text_c(d, (540, 318), "tomorrow's alarm", F(90, True), (255, 226, 110))
        d.text((540, 404), "you have to do it to turn it off", font=F(36), fill=WHITE, anchor="mm", stroke_width=4, stroke_fill=INK)
        d.rounded_rectangle([90, 478, 990, 730], radius=44, fill=col, outline=INK, width=9)
        d.text((540, 506), "TOMORROW, 6:30 AM", font=F(30, True), fill=WHITE, anchor="mt")
        fs = 88
        while d.textlength(name, font=F(fs, True)) > 830: fs -= 4
        d.text((540, 612), name, font=F(fs, True), fill=WHITE, anchor="mm")
        d.text((540, 688), sub, font=F(34), fill=WHITE, anchor="mm")
        put_bar(img)
        fr.append(img.convert("RGB"))
        if f % hold == 0: ev.append((f / FPS, ("tick", 700 + 60 * (ci % 5))))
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
    work = os.path.join(os.path.dirname(HERE), "work", "pause", kind)
    fr, ev = frames_snooze(work) if kind == "snooze" else frames_challenge(work)
    wav = out + ".wav"; audio(ev, len(fr) / FPS, wav)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for f in fr: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait(); os.remove(wav)
    import shutil; shutil.rmtree(os.path.join(work, "render", "frames"), ignore_errors=True)
    n = len(fr); idx = [int(i * (n - 1) / 7) for i in range(8)] if kind != "snooze" else [10, 30, 39, 42, 60, 87, 96, n - 1]
    sheet = Image.new("RGB", (270 * 8, 480))
    for j, i in enumerate(idx): sheet.paste(fr[i].resize((270, 480)), (270 * j, 0))
    sheet.save(out.replace(".mp4", ".sheet.jpg"), quality=85)
    print(out, round(n / FPS, 2), "s")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
