"""Pause-game shorts (Chika, 2026-12-29: "from now on the videos should be like this"): 6-8 second loops the viewer tries to
pause on the right frame. No narration, no music; ticks and a thud.

    python3 anim/pausegame.py work/anim/<id>/spec.json [--snap]   ->  work/anim/<id>/<id>.mp4 + <id>.sheet.jpg

The picture is the low-poly scene (anim/lowpoly: the pixelated PS1 look of the /low-poly Claude skill, 360x640 shown 3x with
hard pixels). The game UI (title, timing bar, result pill) and the always-on store bar (icon, "Unsnooze", the App Store badge)
are drawn on top in 2D. Spec fields and the nightly procedure: prompts/pausegame.md."""
import glob, json, os, shutil, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
BOLD = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
XB = "/usr/share/fonts/truetype/google-fonts/Poppins-ExtraBold.ttf"
MED = os.path.join(HERE, "assets", "fonts", "Poppins-Medium.ttf")
if not os.path.exists(BOLD): BOLD = MED
if not os.path.exists(XB): XB = BOLD
def F(s, heavy=False): return ImageFont.truetype(XB if heavy else BOLD, s)
ORANGE, GREEN, RED, WHITE, INK = (240, 106, 57), (90, 220, 130), (232, 70, 86), (255, 255, 255), (20, 18, 34)

# ---------------------------------------------------------------- 3D frames from the low-poly scene
def render3d(work, shots, look, snap_at=None):
    rdir = os.path.join(work, "render"); os.makedirs(rdir, exist_ok=True)
    total = shots[-1]["t1"]
    json.dump(dict(fps=FPS, total=total, shots=shots, id=os.path.basename(work), look=look, render="ps1"), open(os.path.join(rdir, "spec.json"), "w"), indent=1)
    lp = os.path.join(HERE, "lowpoly")
    if not os.path.exists(os.path.join(lp, "node_modules", "playwright-core")):
        subprocess.run(["npm", "install", "--silent", "--no-audit", "--no-fund"], cwd=lp, check=True)
    if snap_at:
        shutil.rmtree(os.path.join(rdir, "snaps"), ignore_errors=True)
        subprocess.run(["node", os.path.join(lp, "render.mjs"), rdir, "snap", ",".join(f"{t:.2f}" for t in snap_at)], check=True)
        return sorted(glob.glob(os.path.join(rdir, "snaps", "s_*.png")))
    r = subprocess.run(["node", os.path.join(lp, "render.mjs"), rdir, "all"], capture_output=True, text=True)
    fs = sorted(glob.glob(os.path.join(rdir, "frames", "f_*.png")))
    if len(fs) < int(total * FPS) - 2: sys.exit(f"3D render failed ({len(fs)} frames)\n{r.stdout[-800:]}\n{r.stderr[-800:]}")
    return lambda i: Image.open(fs[min(max(i, 0), len(fs) - 1)]).convert("RGB").resize((W, H), Image.NEAREST).convert("RGBA")

# ---------------------------------------------------------------- 2D UI
def text_c(d, xy, s, font, fill, stroke=9, sfill=INK):
    d.text(xy, s, font=font, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=sfill)

def fit(d, s, size, maxw, heavy=True):
    while size > 40 and d.textlength(s, font=F(size, heavy)) > maxw: size -= 4
    return F(size, heavy)

def pill(d, cx, cy, s, font, bg, fg=WHITE, pad=(36, 18)):
    l, t, r, b = d.textbbox((0, 0), s, font=font)
    w, h = r - l + pad[0] * 2, b - t + pad[1] * 2
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=h / 2, fill=bg, outline=INK, width=6)
    d.text((cx, cy), s, font=font, fill=fg, anchor="mm")

_BAR = None
def store_bar():
    """The always-on store bar (Chika, 2026-12-29: "This bit is very important. We need this"): app icon, the app's name and
    the App Store badge. Unsnooze is iPhone only, so one badge. Same on every video; never remove or restyle it."""
    global _BAR
    if _BAR: return _BAR
    bw, bh = (618 if BAR_CENTER else 880), 216      # centred bar: just wide enough for the icon, name and badge
    im = Image.new("RGBA", (bw + 24, bh + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 14, bw + 6, bh + 14], radius=44, fill=(0, 0, 0, 90))
    d.rounded_rectangle([0, 0, bw, bh], radius=44, fill=WHITE, outline=(110, 90, 200), width=7)
    ic = Image.open(os.path.join(HERE, "assets", "icon.png")).convert("RGBA").resize((152, 152), Image.LANCZOS)
    m = Image.new("L", ic.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 151, 151], radius=36, fill=255)
    im.paste(ic, (32, 32), m)
    d.text((216, 56), "Unsnooze", font=F(60, True), fill=(34, 26, 84), anchor="lm")
    b = badge().resize((372, 110), Image.LANCZOS); im.alpha_composite(b, (214, 92))
    _BAR = im; return im

def badge():
    """The black "Download on the App Store" badge, 500x148."""
    b = Image.new("RGBA", (500, 148), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
    bd.rounded_rectangle([0, 0, 499, 147], radius=26, fill=(0, 0, 0, 255)); bd.rounded_rectangle([2, 2, 497, 145], radius=24, outline=(166, 166, 166, 255), width=3)
    b.paste((255, 255, 255, 255), (26, 14), Image.open(os.path.join(HERE, "assets", "apple_mask.png")).convert("L"))
    mf = lambda s: ImageFont.truetype(MED, s)
    bd.text((156, 22), "Download on the", font=mf(30), fill=WHITE); bd.text((154, 52), "App Store", font=mf(64), fill=WHITE)
    return b

# Safe zone (Chika, 2026-12-31, with a YouTube Shorts screenshot: "we need to center the text more, the ui in youtube/insta/tiktok
# is blocking it"): the apps cover the top ~230 px (their header), everything below ~1440 px (channel name, caption) and the right
# ~190 px from y 1000 down (like / comment / share). So the title starts lower (HDY), and the store bar sits higher, a little
# smaller and to the left of the buttons. Spec "bar_y" still moves it.
HDY = 90
BAR_Y, BAR_X, BAR_S = 1190, 64, 0.9
BAR_CENTER = False     # spec "bar_center": true centres the bar on screen (Chika, 2027-01-01: "center the div with the Unsnooze icon and the App Store logo")
def put_bar(img, y=None):
    b = store_bar(); b = b.resize((round(b.width * BAR_S), round(b.height * BAR_S)), Image.LANCZOS)
    img.alpha_composite(b, ((W - b.width) // 2 + 6 if BAR_CENTER else BAR_X, BAR_Y if y is None else y))

def win_cta(img, win):
    """The winning frame as the call to action (Chika, 2026-12-31: "the frame where they get it should be the CTA"): whoever
    pauses on it is looking at the app icon, the name and the App Store badge, big."""
    img = tint(img, (16, 40, 30), 0.72); d = ImageDraw.Draw(img, "RGBA")
    pill(d, 540, 400, win, fit(d, win, 64, 880), GREEN, INK, (44, 24))
    ic = Image.open(os.path.join(HERE, "assets", "icon.png")).convert("RGBA").resize((340, 340), Image.LANCZOS)
    m = Image.new("L", ic.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 339, 339], radius=80, fill=255)
    d.rounded_rectangle([360, 510, 720, 870], radius=88, fill=WHITE); img.paste(ic, (370, 520), m)
    text_c(d, (540, 975), "Unsnooze", F(124, True), WHITE, 12)
    text_c(d, (540, 1085), "the alarm that gets you out of bed", F(44), (236, 252, 240), 6)
    b = badge().resize((700, 207), Image.LANCZOS); img.alpha_composite(b, (190, 1170))
    return img

def tint(img, col, a): return Image.blend(img, Image.new("RGBA", img.size, col + (255,)), a)

def header(img, spec, shade_to, c2=ORANGE):
    """Dark band + the two title lines + the small scenario line. The title must read in 2 seconds with the sound off."""
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([0, 0, W, shade_to + HDY], fill=(14, 12, 40, 120)); img.alpha_composite(sh)
    d = ImageDraw.Draw(img, "RGBA"); t = spec.get("text") or {}
    text_c(d, (540, 236 + HDY), t.get("line1", ""), fit(d, t.get("line1", ""), 72, 980), WHITE)
    text_c(d, (540, 326 + HDY), t.get("line2", ""), fit(d, t.get("line2", ""), 100, 980), c2)
    if t.get("sub"): d.text((540, 404 + HDY), t["sub"], font=fit(d, t["sub"], 36, 960, False), fill=(236, 232, 252), anchor="mm", stroke_width=4, stroke_fill=INK)
    return d

# ---------------------------------------------------------------- kind "snooze": pause before the hand lands
def hhmm(s): h, m = s.split(":"); return int(h) * 60 + int(m)
def cs(c): return f"{(c // 60 - 1) % 12 + 1}:{c % 60:02d}"

def frames_snooze(work, spec, snap=False):
    cycles = spec.get("cycles") or [1.7, 1.55, 1.4, 1.3]      # seconds per reach; each a little faster. 4-5 of them, 1.1-1.9 s
    step = int(spec.get("snooze_min", 9)); start = hhmm(spec.get("start", "6:00"))
    hit, g0 = 0.80, 0.74                                      # the hand lands at 80 %; the green window is the ~2 frames before
    # the camera is framed so the snooze button sits above the store bar and the sleeper below the result pill
    cam = {"c": spec.get("cam_c", [-1.2, 2.75, 0.75]), "l": spec.get("cam_l", [-1.82, 0.15, -1.6]), "fov": spec.get("cam_fov", 60), "mood": spec.get("mood", "dawn")}
    shots = []; t = 0.0; clock = start; ns = []
    for T in cycles:
        n = round(T * FPS); ns.append(n)
        shots.append(dict(name="pause_snooze", t0=round(t, 4), t1=round(t + n / FPS, 4), p=dict(cam, clock=cs(clock), clock2=cs(clock + step)))); t += n / FPS; clock += step
    if snap: return render3d(work, shots, spec["look"], [s["t0"] + (s["t1"] - s["t0"]) * k for s in shots[:2] for k in (0.5, 0.77, 0.9)])
    get = render3d(work, shots, spec["look"])
    win, late, miss = spec.get("win", "PERFECT! HE'S UP"), spec.get("late", "TOO LATE"), spec.get("stamp", "SNOOZED!")
    fr = []; ev = []; clock = start; gi = 0; wf = spec.get("window_frames", 1); cta = bool(spec.get("win_cta", True)); g_old = g0      # Chika, 2026-12-31: one-frame window and the win frame as the download card are standard; "window_frames": 0 / "win_cta": false turn them off
    for T, n in zip(cycles, ns):
        hi = round(hit * n)
        if wf: g0 = (hi - int(wf)) / n                       # "window_frames": the green window is exactly that many frames (1 = hard)
        for i in range(n):
            p = i / n; snoozed = i >= hi if wf else p >= hit; perfect = (hi - int(wf) <= i < hi) if wf else g_old <= p < hit
            img = get(gi); gi += 1
            if perfect and cta:
                fr.append(win_cta(img, win).convert("RGB")); continue
            if snoozed: img = tint(img, (190, 30, 60), 0.42)
            d = header(img, spec, 640)
            bx0, bx1, by = 140, 940, 500 + HDY                      # the timing bar
            d.rounded_rectangle([bx0, by - 18, bx1, by + 18], radius=18, fill=(96, 110, 220), outline=INK, width=6)
            gx0, gx1 = bx0 + (bx1 - bx0) * g0, bx0 + (bx1 - bx0) * hit
            d.rectangle([gx1, by - 12, bx1 - 7, by + 12], fill=RED); d.rectangle([gx0, by - 12, gx1, by + 12], fill=GREEN)
            mx = bx0 + (bx1 - bx0) * p
            d.polygon([(mx - 24, by - 62), (mx + 24, by - 62), (mx, by - 22)], fill=WHITE, outline=INK)
            ms = round((p - (g0 + hit) / 2) * T * 1000)
            if perfect: pill(d, 540, 592 + HDY, win, F(42, True), GREEN, INK)
            elif snoozed: pill(d, 540, 592 + HDY, f"{late}  +{ms} ms", F(42, True), RED)
            elif p > g0 - 0.14: pill(d, 540, 592 + HDY, f"SO CLOSE  {ms} ms", F(42, True), ORANGE)
            else: pill(d, 540, 592 + HDY, f"TOO EARLY  {ms} ms", F(42, True), (70, 150, 240))
            c = clock + (step if snoozed else 0)
            d.rounded_rectangle([600, 660 + HDY, 880, 770 + HDY], radius=22, fill=INK, outline=(90, 80, 140), width=5)
            d.text((740, 714 + HDY), cs(c), font=F(78, True), fill=(255, 90, 80) if snoozed else (255, 196, 70), anchor="mm")
            if snoozed:
                d.text((740, 812 + HDY), f"+{step} MIN", font=F(42, True), fill=WHITE, anchor="mm", stroke_width=6, stroke_fill=INK)
                k = min(1.0, (p - hit) * n / 4); s = int(150 - 30 * k)
                st = Image.new("RGBA", (860, 280), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
                sd.text((430, 140), miss, font=fit(sd, miss, s, 800), fill=(255, 214, 90), anchor="mm", stroke_width=14, stroke_fill=INK)
                st = st.rotate(8, resample=Image.BICUBIC); img.alpha_composite(st, (110, BAR_Y - 250))
            put_bar(img)
            fr.append(img.convert("RGB"))
            if i == hi: ev.append((len(fr) / FPS, "thud"))
            elif i % 3 == 0 and not snoozed: ev.append((len(fr) / FPS, ("tick", 500 + 900 * p)))
        clock += step
    e1 = ns[0] + ns[1]; return fr, ev, [10, 30, round(hit * ns[0]) - 1, round(ns[0] * 0.9), ns[0] + 9, ns[0] + round(hit * ns[1]) - 1, e1 - 3, len(fr) - 1]      # sheet: early, mid, the win frame, a miss, ...

# ---------------------------------------------------------------- kind "challenge": pause to get tomorrow's alarm challenge
# key: (card title, small line, card colour, shot, shot options, seconds into the shot where the action is under way).
# Only challenges and settings the app really has (references/unsnooze-app.md).
CH = {"squats": ("20 SQUATS", "whole body in frame, half squats don't count", (240, 106, 57), "squats", {}, 0.3),
      "pushups": ("20 PUSH-UPS", "phone on the floor, half reps don't count", (232, 70, 86), "pushups", {}, 0.3),
      "dance": ("DANCE FOR 30 SECONDS", "stop moving and the timer freezes", (240, 90, 170), "dance", {}, 0.2),
      "simon_says": ("SIMON SAYS", "touch your nose and hold", (224, 160, 30), "simon_says", {}, 0.6),
      "stairs": ("CLIMB THE STAIRS", "real stairs, it can tell", (40, 170, 150), "stair_climb", {}, 0.3),
      "67": ("DO THE 67", "both hands, keep going", (150, 110, 240), "hands_67", {}, 0.3),
      "shake": ("SHAKE IT 50 TIMES", "hard", (232, 70, 86), "shake_phone", {}, 0.3),
      "scan": ("SCAN YOUR TOOTHPASTE", "walk to the bathroom first", (70, 150, 240), "bathroom", {"mode": "scan"}, 0.4),
      "walk": ("WALK 200 STEPS", "phone in hand, keep moving", (90, 190, 110), "kitchen_walk", {}, 0.3),
      "typing": ("TYPE A SENTENCE", "one you wrote last night", (240, 140, 60), "phone_tap", {}, 0.3),
      "cereal": ("SCAN THE CEREAL BOX", "it's in the kitchen", (60, 130, 220), "kitchen_scan", {}, 0.5),
      # 2026-12-31 (Chika: "try to list every challenge in the app ... be more specific about the settings"): the other ten
      "jumping_jacks": ("20 JUMPING JACKS", "it counts every one", (240, 120, 40), "jumping_jacks", {}, 0.2),
      "math": ("SOLVE 3 MATH PROBLEMS", "hard ones", (96, 110, 220), "thinking", {}, 0.3),
      "memory": ("MEMORY: 2 ROUNDS", "repeat the pattern", (170, 90, 220), "phone_tap", {"place": "kitchen"}, 0.3),
      "matching": ("MATCH THE PAIRS", "all of them", (40, 160, 190), "phone_tap", {}, 0.3),
      "unscramble": ("UNSCRAMBLE THE WORD", "half asleep", (220, 150, 30), "phone_tap", {"place": "kitchen"}, 0.3),
      "cups": ("CUP SHUFFLE: 3 CUPS", "keep your eye on the ball", (232, 90, 120), "phone_tap", {}, 0.3),
      "maze": ("SOLVE THE MAZE", "draw the path to the flag", (60, 170, 120), "phone_tap", {"place": "kitchen"}, 0.3),
      "tapping": ("TAP 60 TIMES", "until the balloon pops", (232, 70, 86), "phone_tap", {}, 0.3),
      "house_hunt": ("HOUSE HUNT", "find the thing it asks for", (60, 130, 220), "kitchen_scan", {}, 0.5),
      "make_bed": ("MAKE YOUR BED", "then take a photo. it checks", (90, 150, 240), "make_bed", {}, 0.3),
      "affirmation": ("SAY IT OUT LOUD", "your own words, word for word", (224, 160, 30), "phone_tap", {"say": True}, 0.3)}
SEG = 1.6

def frames_challenge(work, spec, snap=False):
    keys = [k for k in (spec.get("challenges") or list(CH)) if k in CH]
    ch = [CH[k] for k in keys]
    shots = [dict(name=c[3], t0=round(i * SEG, 3), t1=round((i + 1) * SEG, 3), p=c[4]) for i, c in enumerate(ch)]
    if snap: return render3d(work, shots, spec["look"], [i * SEG + c[5] + 0.3 for i, c in enumerate(ch)])
    get = render3d(work, shots, spec["look"])
    fr = []; ev = []; total = int(float(spec.get("seconds", 6.6)) * FPS); hold = int(spec.get("hold", 3)); order = list(range(len(ch)))
    r = np.random.RandomState(int(spec.get("seed", 11))); seq = []
    while len(seq) < total // hold + 2:
        r.shuffle(order); seq += [o for o in order if not seq or o != seq[-1]]
    label = spec.get("label", "TOMORROW, 6:30 AM")
    for f in range(total):
        k = f // hold; ci = seq[k]; name, sub, col = ch[ci][:3]
        src = ci * SEG + ch[ci][5] + (f / FPS) % (SEG - ch[ci][5] - 0.1)
        img = get(int(src * FPS))
        d = header(img, spec, 470, (255, 226, 110))
        d.rounded_rectangle([90, 478 + HDY, 990, 730 + HDY], radius=44, fill=col, outline=INK, width=9)
        d.text((540, 506 + HDY), label, font=F(30, True), fill=WHITE, anchor="mt")
        d.text((540, 612 + HDY), name, font=fit(d, name, 88, 830), fill=WHITE, anchor="mm")
        d.text((540, 688 + HDY), sub, font=F(34), fill=WHITE, anchor="mm")
        put_bar(img)
        fr.append(img.convert("RGB"))
        if f % hold == 0: ev.append((f / FPS, ("tick", 700 + 60 * (ci % 5))))
    n = len(fr); return fr, ev, [int(i * (n - 1) / 7) for i in range(8)]

# ---------------------------------------------------------------- kind "streak": pause exactly on day 30 (added 2026-12-31)
def frames_streak(work, spec, snap=False):
    """The wake-up streak counter races upward; pause exactly on the target day. Each run is faster (fewer frames per day),
    so the window shrinks from `holds[0]` frames to one. The winning frame is the download card."""
    lo, hi, target = int(spec.get("from", 22)), int(spec.get("to", 36)), int(spec.get("target", 30))
    holds = [int(h) for h in (spec.get("holds") or [3, 3, 2, 2, 2, 1, 1])]
    shot = spec.get("shot", "stretch_win"); L = 2.4
    shots = [dict(name=shot, t0=0.0, t1=L, p=spec.get("shot_p") or {})]
    if snap: return render3d(work, shots, spec["look"], [0.3, 0.9, 1.3, 1.9])
    get = render3d(work, shots, spec["look"])
    win = spec.get("win", f"PERFECT! DAY {target}"); fr = []; ev = []
    for h in holds:
        for day in range(lo, hi + 1):
            for j in range(h):
                f = len(fr); img = get(int((f / FPS) % (L - 0.1) * FPS))
                if day == target:
                    fr.append(win_cta(img, win).convert("RGB")); continue
                over = day > target
                if over: img = tint(img, (190, 30, 60), 0.42)
                d = header(img, spec, 470, (255, 226, 110))
                col = RED if over else (ORANGE if day >= target - 2 else (96, 110, 220))
                d.rounded_rectangle([90, 478 + HDY, 990, 730 + HDY], radius=44, fill=col, outline=INK, width=9)
                d.text((540, 506 + HDY), spec.get("label", "WAKE-UP STREAK"), font=F(30, True), fill=WHITE, anchor="mt")
                d.text((540, 618 + HDY), f"DAY {day}", font=F(120, True), fill=WHITE, anchor="mm")
                d.text((540, 696 + HDY), f"pause on day {target}", font=F(34), fill=WHITE, anchor="mm")
                if over: pill(d, 540, 790 + HDY, f"{spec.get('late', 'TOO LATE')}  +{day - target}", F(42, True), RED)
                elif day >= target - 2: pill(d, 540, 790 + HDY, f"SO CLOSE  -{target - day}", F(42, True), ORANGE)
                else: pill(d, 540, 790 + HDY, f"TOO EARLY  -{target - day}", F(42, True), (70, 150, 240))
                put_bar(img); fr.append(img.convert("RGB"))
                if j == 0: ev.append((f / FPS, "thud" if day == target + 1 else ("tick", 500 + 60 * (day - lo))))
    per = hi - lo + 1; w0 = (target - lo) * holds[0]
    return fr, ev, [3, w0 - holds[0], w0, w0 + holds[0], per * holds[0] - 2, per * (holds[0] + holds[1]) + 4, len(fr) - (hi - target) * holds[-1] - 1, len(fr) - 1]

KINDS = {"snooze": frames_snooze, "challenge": frames_challenge, "streak": frames_streak}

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

def main():
    spec_path = Path(sys.argv[1]).resolve(); snap = "--snap" in sys.argv
    spec = json.loads(spec_path.read_text()); work = str(spec_path.parent); name = spec.get("id") or spec_path.parent.name
    if spec.get("kind") not in KINDS: sys.exit(f"spec.kind must be one of {sorted(KINDS)}")
    global BAR_Y, BAR_CENTER; BAR_Y = int(spec.get("bar_y", BAR_Y)); BAR_CENTER = bool(spec.get("bar_center", BAR_CENTER))
    if "render" in spec: sys.exit('no "render" field: pause games use the pixel low-poly look only')
    if not spec.get("look"):                 # a new character + room every video, never the last ones (the story builder's picker)
        sys.path.insert(0, HERE); import build
        build.pick_look(spec, spec_path, name); print("look:", spec["look"].get("name"))
    spec.update(music="none", voice_name="none", cta_style="store_bar", cta_line="", theme="pause_game"); spec.setdefault("hook_shape", "challenge"); spec.setdefault("subject", "pause_" + spec["kind"])
    spec_path.write_text(json.dumps(spec, indent=1, ensure_ascii=False))
    if snap:
        fs = KINDS[spec["kind"]](work, spec, True); sh = Image.new("RGB", (180 * len(fs), 320))
        for i, f in enumerate(fs): sh.paste(Image.open(f).convert("RGB").resize((180, 320), Image.NEAREST), (i * 180, 0))
        sh.save(os.path.join(work, f"{name}.snaps.jpg")); print(json.dumps({"snaps": os.path.join(work, f"{name}.snaps.jpg")})); return
    fr, ev, idx = KINDS[spec["kind"]](work, spec)
    out = os.path.join(work, f"{name}.mp4"); wav = out + ".wav"; audio(ev, len(fr) / FPS, wav)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", wav, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for f in fr: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait(); os.remove(wav)
    shutil.rmtree(os.path.join(work, "render"), ignore_errors=True)
    sheet = Image.new("RGB", (270 * 8, 480))
    for j, i in enumerate(idx): sheet.paste(fr[min(i, len(fr) - 1)].resize((270, 480)), (270 * j, 0))
    sheet.save(os.path.join(work, f"{name}.sheet.jpg"), quality=85)
    print(json.dumps({"video": out, "sheet": os.path.join(work, f"{name}.sheet.jpg"), "seconds": round(len(fr) / FPS, 2), "kind": spec["kind"], "look": spec["look"].get("name")}))

if __name__ == "__main__":
    main()
