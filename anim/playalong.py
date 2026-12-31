"""Play-along games (Chika, 2026-12-31: "I like all these, lets follow this game base format from now on"): finger drums, piano
tiles, dodge, phone shuffle, spot the difference. Spec fields and the nightly procedure: prompts/playalong.md.
    python3 anim/playalong.py work/anim/<id>/spec.json [--snap t1,t2,...]
Same pixel scene, safe zone, store bar and download card as pausegame.py; the sound is synthesised here."""
import json, os, subprocess, sys, wave, shutil
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pausegame as G
from pausegame import W, H, FPS, HDY, F, ORANGE, GREEN, RED, WHITE, INK, text_c, fit, pill, win_cta, tint
YEL = (255, 226, 110); SR = 44100; END = 2.4
HC = [(255, 180, 58), (63, 200, 255), (255, 106, 168), (106, 224, 138)]

# ---------------------------------------------------------------- sound
rng = np.random.RandomState(4)
def env(n, k): return np.exp(-np.arange(n) / SR * k)
def tone(f, dur, k=5.0, harm=(1, .45, .2, .1)):
    n = int(dur * SR); x = np.arange(n) / SR; a = sum(h * np.sin(2 * np.pi * f * (i + 1) * x) * np.exp(-x * k * (1 + .6 * i)) for i, h in enumerate(harm)); a[:60] *= np.linspace(0, 1, 60); a[-300:] *= np.linspace(1, 0, 300); return a
def kick(): n = int(.3 * SR); x = np.arange(n) / SR; return np.sin(2 * np.pi * (48 * x + 9 * (1 - np.exp(-x * 28)) / 2.2)) * np.exp(-x * 11)
def snare(): n = int(.2 * SR); return (rng.uniform(-1, 1, n) * env(n, 26) * .75 + np.sin(2 * np.pi * 190 * np.arange(n) / SR) * env(n, 30) * .6)
def hat(d=.05): n = int(d * SR); return np.diff(rng.uniform(-1, 1, n + 1)) * env(n, 70) * .5
def crash(): n = int(.9 * SR); return np.diff(rng.uniform(-1, 1, n + 1)) * env(n, 5) * .4
def whoosh(d=.3): n = int(d * SR); a = np.convolve(rng.uniform(-1, 1, n), np.ones(14) / 14, "same"); return a * np.sin(np.linspace(0, np.pi, n)) ** 2 * 1.9
def beep(): return np.concatenate([np.r_[np.sign(np.sin(2 * np.pi * 1000 * np.arange(int(.07 * SR)) / SR)) * .3, np.zeros(int(.05 * SR))] for _ in range(4)])
def hz(m): return 440 * 2 ** ((m - 69) / 12)
class Mix:
    def __init__(s, dur): s.a = np.zeros(int(dur * SR) + SR * 2); s.n = int(dur * SR)
    def add(s, t, x, g=1.0):
        i = int(t * SR)
        if i < 0 or i >= len(s.a): return
        x = x[:len(s.a) - i]; s.a[i:i + len(x)] += x * g
    def bed(s, t0, t1, beat, g=.5, drums=True):          # original lo-fi bed: four chords, bass, soft hats (kick/snare when drums)
        ch = [(57, 60, 64, 67), (53, 57, 60, 64), (48, 55, 60, 64), (55, 59, 62, 65)]; t = t0; b = 0
        while t < t1 - .05:
            c = ch[(b // 4) % 4]
            if b % 4 == 0:
                for m in c: s.add(t, tone(hz(m), min(beat * 3.8, t1 - t), 1.1, (1, .3)), .10 * g)
            if b % 2 == 0: s.add(t, tone(hz(c[0] - 24 + (12 if c[0] < 50 else 0)), beat * 1.6, 3, (1, .5, .2)), .5 * g)
            for q in (0, .5): s.add(t + q * beat, hat(), .35 * g)
            if drums: s.add(t, kick() if b % 2 == 0 else snare(), .7 * g)
            t += beat; b += 1
    def save(s, p):
        a = np.tanh(s.a[:s.n] * 1.1); a[-int(.25 * SR):] *= np.linspace(1, 0, int(.25 * SR)); a = a / max(1e-6, np.abs(a).max()) * .85
        with wave.open(p, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype("<i2").tobytes())

# ---------------------------------------------------------------- shared UI
_BAR = None
def put_bar(img):
    """Store bar for the play-along games (Chika, 2026-12-31: "center this and move it down a little. dont make it TOO prominent"):
    same icon, name and badge as pausegame.py, but compact, centred, lower and without the purple outline. Ends above y 1440."""
    global _BAR
    if _BAR is None:
        bw, bh = 618, 216; b = Image.new("RGBA", (bw + 16, bh + 22), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
        d.rounded_rectangle([8, 14, bw + 8, bh + 14], radius=44, fill=(0, 0, 0, 80)); d.rounded_rectangle([8, 0, bw + 8, bh], radius=44, fill=WHITE)
        ic = Image.open(os.path.join(G.HERE, "assets", "icon.png")).convert("RGBA").resize((152, 152), Image.LANCZOS); m = Image.new("L", ic.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 151, 151], radius=36, fill=255)
        b.paste(ic, (40, 32), m); d.text((222, 56), "Unsnooze", font=F(60, True), fill=(34, 26, 84), anchor="lm"); b.alpha_composite(G.badge().resize((372, 110), Image.LANCZOS), (220, 92))
        _BAR = b.resize((round(b.width * .72), round(b.height * .72)), Image.LANCZOS)
    img.alpha_composite(_BAR, ((W - _BAR.width) // 2, 1262))
def top(img, l1, l2, sub="", c2=YEL, band=470):
    return G.header(img, {"text": {"line1": l1, "line2": l2, "sub": sub}}, band - HDY, c2)
def progress(d, k, y, col): d.rounded_rectangle([190, y - 9, 890, y + 9], radius=9, fill=(40, 34, 80), outline=INK, width=4); d.rounded_rectangle([190, y - 9, 190 + max(18, 700 * k), y + 9], radius=9, fill=col, outline=INK, width=4)
def level_at(levels, t): return max([i for i, L in enumerate(levels) if t >= L[0]] or [-1])
def countdown(d, t, t0, beat, y=760):
    n = int(np.ceil((t0 - t) / beat))
    if 1 <= n <= 3: text_c(d, (540, y), str(n), F(230, True), WHITE, 16)

# ---------------------------------------------------------------- games: return (shots, seconds without the end card, draw, mix)
def drums(sp):
    beat = 60 / sp.get("bpm", 104); s16 = beat / 4; t0 = 4 * beat; hits = []; levels = []; t = t0
    for name, bars in sp["levels"]:
        levels.append((t, name))
        for bar in bars:
            for i, c in enumerate(bar):
                for lane in {"L": [0], "R": [1], "B": [0, 1]}.get(c, []): hits.append([round(t + i * s16, 4), lane, 0])
            t += 4 * beat
    end = t + .25; m = Mix(end + END); m.bed(0, end, beat, .42, False)
    for i in range(4): m.add(i * beat, tone(1200 if i else 1600, .06, 60), .3)
    by = {}
    for h in hits: by.setdefault(h[0], []).append(h[1])
    for x, l in by.items():
        if 0 in l: m.add(x, kick(), 1.1)
        if 1 in l: m.add(x, snare(), .75)
        if len(l) > 1: m.add(x, crash(), .35)
    ts = sorted(by)
    def draw(img, t):
        lv = level_at(levels, t)
        if t < t0: d = top(img, "wake up by drumming with", "YOUR FINGERS", "on your phone, your bed, anything")
        else: d = top(img, f"LEVEL {lv + 1} OF {len(levels)}", levels[lv][1], "", HC[lv % 4])
        if t >= t0: progress(d, (t - t0) / (end - t0), 492, HC[lv % 4])
        for x, s in ((174, "LEFT"), (906, "RIGHT")): text_c(d, (x, 1052), s, F(38, True), HC[0 if x < 500 else 1], 8)
        n = sum(1 for x in ts if x <= t)
        if t < t0: countdown(d, t, t0, beat, 640)
        elif n: text_c(d, (540, 585), f"{n}", F(int(84 + 26 * max(0, 1 - (t - ts[n - 1]) / .12)), True), WHITE, 11)
        return img
    return [dict(name="play_drums", t0=0, t1=end, p=dict(hits=hits, lead=1.5, levels=[0.6] + [l[0] for l in levels[1:]] , t0=t0, beat=beat))], end, draw, m

SONG = [(60, 0, 1), (62, 1, 1), (64, 2, 1), (60, 0, 1)] * 2 + [(64, 1, 1), (65, 2, 1), (67, 3, 2)] * 2 + \
       [(67, 2, .5), (69, 3, .5), (67, 2, .5), (65, 1, .5), (64, 2, 1), (60, 0, 1)] * 2 + [(60, 2, 1), (55, 0, 1), (60, 2, 2)] * 2      # "Frere Jacques" (traditional): "are you sleeping ... morning bells are ringing"
# Public-domain tunes only: (midi note, beats); the lane comes from the pitch. All are 32 beats.
def T_(s): return [(int(a), float(b)) for a, b in (x.split(":") for x in s.split())]
SONGS = {"ode_to_joy": T_("64:1 64:1 65:1 67:1 67:1 65:1 64:1 62:1 60:1 60:1 62:1 64:1 64:1.5 62:.5 62:2 64:1 64:1 65:1 67:1 67:1 65:1 64:1 62:1 60:1 60:1 62:1 64:1 62:1.5 60:.5 60:2"),
         "twinkle": T_("60:1 60:1 67:1 67:1 69:1 69:1 67:2 65:1 65:1 64:1 64:1 62:1 62:1 60:2 67:1 67:1 65:1 65:1 64:1 64:1 62:2 67:1 67:1 65:1 65:1 64:1 64:1 62:2"),
         "mary": T_("64:1 62:1 60:1 62:1 64:1 64:1 64:2 62:1 62:1 62:2 64:1 67:1 67:2 64:1 62:1 60:1 62:1 64:1 64:1 64:1 64:1 62:1 62:1 64:1 62:1 60:4"),
         "jingle_bells": T_("64:1 64:1 64:2 64:1 64:1 64:2 64:1 67:1 60:1 62:1 64:4 65:1 65:1 65:1 65:1 65:1 64:1 64:1 64:.5 64:.5 64:1 62:1 62:1 64:1 62:2 67:2")}
def song(name):
    if name == "frere_jacques": return SONG, 14
    s = SONGS[name]; ps = sorted({m for m, _ in s}); out = [(m, round(ps.index(m) / (len(ps) - 1) * 3), b) for m, b in s]; t = k = 0
    while t < 16: t += out[k][2]; k += 1
    return out, k
def piano(sp):
    SONG, cut = song(sp.get("song", "frere_jacques"))
    b0 = 60 / sp["runs"][0][1]; t0 = 4 * b0; t = t0; hits = []; levels = []; notes = []
    parts = {"a": SONG[:cut], "b": SONG[cut:], "all": SONG}
    for name, bpm, part in sp["runs"]:
        b = 60 / bpm; levels.append((t, name))
        for i, (mid, lane, ln) in enumerate(parts[part]):
            hits.append([round(t, 4), lane, round(ln * b * .8, 3) if ln >= 2 else 0]); notes.append((t, mid, ln * b, b)); t += ln * b
    end = t + .3; m = Mix(end + END)
    for i in range(4): m.add(i * b0, tone(1200 if i else 1600, .06, 60), .3)
    for x, mid, ln, b in notes:
        m.add(x, tone(hz(mid + 12), max(ln * 1.5, .6), 3.2, (1, .5, .28, .14, .07)), .5); m.add(x, tone(hz(mid), max(ln * 1.3, .5), 3.5), .25)
    for k, (a, name) in enumerate(levels):
        b = 60 / sp["runs"][k][1]; e = levels[k + 1][0] if k + 1 < len(levels) else end - .3; x = a; i = 0
        while x < e - .02:
            m.add(x, kick() if i % 2 == 0 else snare(), .38 if i % 2 == 0 else .16); m.add(x + b / 2, hat(), .16)
            if i % 2 == 0: m.add(x, tone(hz(36 if i % 4 == 0 else 43), b * 1.6, 3), .3)
            x += b; i += 1
    ts = [h[0] for h in hits]
    def draw(img, t):
        lv = level_at(levels, t)
        if t < t0: d = top(img, "wake him up with", "4 FINGERS", "tap along on your phone or your bed")
        else: d = top(img, f"LEVEL {lv + 1} OF {len(levels)}", levels[lv][1], "", HC[(lv + 1) % 4]); progress(d, (t - t0) / (end - t0), 492, HC[(lv + 1) % 4])
        if t < t0: countdown(d, t, t0, b0)
        return img
    return [dict(name="play_piano", t0=0, t1=end, p=dict(hits=hits, lead=1.5, levels=[l[0] for l in levels] ))], end, draw, m

def dodge(sp):
    t = 1.75; walls = []; levels = []
    for name, step, seq, mv in sp["levels"]:
        levels.append((t - step if levels else 0, name, step))
        for i, c in enumerate(seq): walls.append([round(t, 3), c, mv]); t += step
        t += .0
    end = walls[-1][0] + .55; m = Mix(end + END); x = 0
    for k, (a, n, step) in enumerate(levels):
        e = levels[k + 1][0] if k + 1 < len(levels) else end; b = [.45, .42, .375, .34][min(k, 3)]; m.bed(a, e, b, .62)
    for w in walls: m.add(w[0] - .16, whoosh(), .9)
    m.add(end, beep(), .6)
    WORD = {"L": "LEAN LEFT", "R": "LEAN RIGHT", "D": "DUCK!"}
    def draw(img, t):
        lv = level_at(levels, t); col = [YEL, HC[1], HC[2], (255, 120, 70)][min(lv, 3)]
        if lv == 0: d = top(img, "dodge SNOOZE with your", "REAL HEAD", "", col, 440)
        else: d = top(img, "LAST LEVEL" if lv == len(levels) - 1 else f"LEVEL {lv + 1}", levels[lv][1], "", col, 440)
        n = next((i for i, w in enumerate(walls) if w[0] > t), len(walls)); progress(d, n / len(walls), 492, col)
        n = next((i for i, w in enumerate(walls) if w[0] - .32 > t), len(walls))      # the arrow moves on just before the wall reaches you
        if lv == 0 and n < len(walls):
            c = walls[n][1]; x, y = 540, 1000; a = 60 + 8 * np.sin(t * 14)
            P = {"L": [(-a, 0), (0, -a), (0, -26), (a, -26), (a, 26), (0, 26), (0, a)], "D": [(0, a), (-a, 0), (-26, 0), (-26, -a), (26, -a), (26, 0), (a, 0)]}; pts = P["D"] if c == "D" else [((-q if c == "R" else q), r) for q, r in P["L"]]
            d.polygon([(x + q, y + r) for q, r in pts], fill=YEL); d.line([(x + q, y + r) for q, r in pts + pts[:1]], fill=INK, width=9, joint="curve")
            text_c(d, (540, 1118), WORD[c], F(68, True), WHITE, 12)
        return img
    return [dict(name="play_dodge", t0=0, t1=end, p=dict(walls=walls))], end, draw, m

def shuffle(sp):
    r = np.random.RandomState(sp["seed"]); alarm = sp["alarm"]; down = 1.9; t = down + .75; sw = []; spd = sp["speeds"]; last = None; where = alarm; levels = [(0, 1)]
    for j, (n, du) in enumerate(spd):
        levels.append((t, j + 1))
        for i in range(n):
            o = [p for p in [(0, 1), (1, 2), (0, 2)] if p != last]; p = o[r.randint(len(o))]; last = p; a, b = p if r.rand() < .5 else p[::-1]
            sw.append([round(t, 3), du, a, b]); where = b if where == a else a if where == b else where; t += du + .05
    ask = t + .25; up = ask + 3.2; end = up + 2.3; m = Mix(end + END); m.bed(down, ask, .5, .5)
    for q in np.arange(.1, down - .2, .55): m.add(q, beep(), .45)
    for s in sw: m.add(s[0], whoosh(min(.3, s[1] + .05)), .55)
    for i in range(4): m.add(ask + i * .8, tone(900, .08, 40), .4)
    for q in np.arange(up + .1, end - .4, .55): m.add(q, beep(), .6)
    print("answer: phone", where + 1)
    lab = ["", "KEEP WATCHING", "FASTER!", "DON'T BLINK!"]
    def draw(img, t):
        if t < down + .4: d = top(img, "one phone has the alarm", "DON'T LOSE IT")
        elif t < ask: k = level_at(levels, t); d = top(img, "which phone has the alarm?", lab[min(max(k, 1), 3)], "", [YEL, YEL, HC[1], HC[2]][min(max(k, 1), 3)])
        elif t < up: d = top(img, "which phone has the alarm?", "1, 2 OR 3?"); progress(d, 1 - (t - ask) / (up - ask), 492, ORANGE)
        else: d = top(img, "it was", f"PHONE {where + 1}", "", GREEN)
        if t >= ask:
            for i, x in enumerate((234, 540, 846)):
                on = t >= up and i == where; q = 48; d.ellipse([x - q, 1084 - q, x + q, 1084 + q], fill=GREEN if on else WHITE, outline=INK, width=7); d.text((x, 1085), str(i + 1), font=F(58, True), fill=INK, anchor="mm")
        return img
    return [dict(name="play_shuffle", t0=0, t1=end, p=dict(alarm=alarm, down=down, swaps=sw, up=up))], end, draw, m

SPOTS = {"lamp": [58, 335, 46], "plant": [200, 250, 46], "mug": [86, 347, 36], "poster": [210, 293, 58], "books": [163, 253, 70], "curtain": [231, 280, 60], "quilt": [166, 341, 60], "clock": [65, 349, 44]}
def spot(sp):
    keys = sp["diffs"]; sp = dict(sp, diffs=[SPOTS[k] for k in keys])
    look, each = sp.get("seconds", 11), 1.15; diffs = sp["diffs"]; end = look + .7 + each * len(diffs) + .8; m = Mix(end + END)
    for i in range(look): m.add(i, tone(700 if i < look - 3 else 1000, .05, 60), .35); m.add(i + .5, tone(520, .05, 60), .2)
    m.bed(0, look, .5, .38, False)
    m.add(look, beep(), .8); 
    for i in range(len(diffs)): m.add(look + .7 + i * each, tone(hz(72 + [0, 4, 7, 12][i % 4]), .5, 6), .5)
    PW, PH, X0, Y1, Y2 = 1020, 354, 30, 460, 828; cy = sp.get("crop_y", 238)
    box = (10, cy, 350, cy + 118); st = {}
    def draw(img, t, get):
        z = min(t, 2.9); A, B = get(int(z * FPS)), get(int((3 + z) * FPS)); bg = Image.new("RGBA", (W, H), (44, 34, 96, 255)); d = ImageDraw.Draw(bg)
        for i in range(-10, 30): d.line([(i * 90, 0), (i * 90 + 900, H)], fill=(50, 40, 108), width=34)
        for im, y in ((A, Y1), (B, Y2)): bg.alpha_composite(im.crop((box[0] * 3, box[1] * 3, box[2] * 3, box[3] * 3)), (X0, y)); d.rounded_rectangle([X0 - 6, y - 6, X0 + PW + 6, y + PH + 6], radius=16, outline=WHITE, width=10)
        f = max(0, int((t - look - .7) // each) + 1) if t >= look + .7 else 0; f = min(f, len(diffs))
        if t < look: d = top(bg, f"find {len(diffs)} differences before", "THE ALARM RINGS", "", YEL, 440)
        else: d = top(bg, "time's up!", f"{f} OF {len(diffs)}", "", GREEN, 440)
        if t < look:
            s = int(np.ceil(look - t)); d.ellipse([880, 748, 1012, 880], fill=RED if s <= 3 else ORANGE, outline=INK, width=9); d.text((946, 815), str(s), font=F(68, True), fill=WHITE, anchor="mm")
        for i in range(f):
            x, y, r = diffs[i]
            for oy in (Y1, Y2): q = r + 16 * max(0, 1 - (t - look - .7 - i * each) / .2); c = (X0 + (x - box[0]) * 3, oy + (y - box[1]) * 3); d.ellipse([c[0] - q, c[1] - q, c[0] + q, c[1] + q], outline=INK, width=20); d.ellipse([c[0] - q + 5, c[1] - q + 5, c[0] + q - 5, c[1] + q - 5], outline=GREEN, width=10)
        return bg
    return [dict(name="play_spot", t0=0, t1=3, p=dict(v=0)), dict(name="play_spot", t0=3, t1=6, p=dict(v=1, d=keys))], end, draw, m

GAMES = dict(drums=drums, piano=piano, dodge=dodge, shuffle=shuffle, spot=spot)
def main():
    sp_path = Path(sys.argv[1]).resolve(); sp = json.loads(sp_path.read_text()); work = str(sp_path.parent); name = sp["id"]
    if not sp.get("look"):
        import build; build.pick_look(sp, sp_path, name); sp_path.write_text(json.dumps(sp, indent=1, ensure_ascii=False))
    sp.update(music=sp.get("music", "builtin"), voice_name="none", cta_style="store_bar", cta_line="", theme="play_along", hook_shape="challenge", subject="play_" + sp["game"], style="low_poly"); sp_path.write_text(json.dumps(sp, indent=1, ensure_ascii=False))
    shots, end, draw, mix = GAMES[sp["game"]](sp); isspot = sp["game"] == "spot"; total = end + END
    if "--snap" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--snap") + 1].split(",")]; ims = []
        if isspot:
            fs = G.render3d(work, shots, sp["look"], [1.0, 4.0]); g = lambda i: Image.open(fs[0 if i < 90 else 1]).convert("RGB").resize((W, H), 0).convert("RGBA"); ims = [draw(None, t, g) for t in ts]
        else:
            fs = G.render3d(work, shots, sp["look"], sorted(ts)); ims = [draw(Image.open(f).convert("RGB").resize((W, H), 0).convert("RGBA"), t) for f, t in zip(fs, sorted(ts))]
        sh = Image.new("RGB", (432 * len(ims), 768))
        for i, im in enumerate(ims): put_bar(im); sh.paste(im.convert("RGB").resize((432, 768)), (432 * i, 0))
        sh.save(f"{work}/{name}.snaps.jpg", quality=88); return
    get = G.render3d(work, shots, sp["look"]); out = f"{work}/{name}.mp4"; tmp = f"{work}/{name}.part.mp4"; wav = f"{work}/a.wav"
    for i, mm in enumerate((72, 76, 79, 84)): mix.add(end + i * .09, tone(hz(mm), .9, 4), .35)
    mix.save(wav); n = int(total * FPS); ne = int(end * FPS); card = None; idx = [int(ne * k / 9) for k in range(9)] + [n - 5]; sheet = Image.new("RGB", (216 * 10, 384))
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-crf", str(sp.get("crf", 19)), "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS
        if i < ne: im = draw(None, t, get) if isspot else draw(get(i), t); lastf = im.copy(); put_bar(im)
        else:
            if card is None: card = win_cta(lastf, sp["end"])
            im = card
        im = im.convert("RGB"); p.stdin.write(im.tobytes())
        if i in idx: sheet.paste(im.resize((216, 384)), (216 * idx.index(i), 0))
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)
    os.remove(wav); shutil.rmtree(f"{work}/render", ignore_errors=True); sheet.save(f"{work}/{name}.sheet.jpg", quality=88); print(out, round(total, 1), "s")
if __name__ == "__main__": main()
