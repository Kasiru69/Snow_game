"""Barfbaari Gully - a snowball street game written in Python (runs in the browser with Brython)."""
from browser import window, document

M = window.Math
canvas = document["game"]
ctx = canvas.getContext("2d")

# (text shown, Hindi text for the voice)
LINES = [
    ("Arre bhai bhai bhai! Nayi jacket thi!", "अरे भाई भाई भाई! नई जैकेट थी!"),
    ("Kya gunda banega re tu?", "क्या गुंडा बनेगा रे तू?"),
    ("Mummy ko bataunga, ruk tu!", "मम्मी को बताऊँगा, रुक तू!"),
    ("Thand mein bhi chain nahi hai!", "ठंड में भी चैन नहीं है!"),
    ("Bhai tu sniper hai kya?", "भाई तू स्नाइपर है क्या?"),
    ("Dimaag ki dahi mat kar!", "दिमाग की दही मत कर!"),
    ("Itni dushmani? Udhaar bhi nahi liya maine!", "इतनी दुश्मनी? उधार भी नहीं लिया मैंने!"),
    ("System hang ho gaya mera!", "सिस्टम हैंग हो गया मेरा!"),
    ("Sharma ji ka beta aisa nahi karta!", "शर्मा जी का बेटा ऐसा नहीं करता!"),
    ("Arre meri garam chai thandi kar di!", "अरे मेरी गरम चाय ठंडी कर दी!"),
    ("Aaj hi nahaya tha yaar... hafte baad!", "आज ही नहाया था यार, हफ्ते बाद!"),
    ("Ye toh sarasar na-insaafi hai!", "ये तो सरासर नाइंसाफ़ी है!"),
    ("Paisa barbaad, izzat barbaad!", "पैसा बर्बाद, इज़्ज़त बर्बाद!"),
    ("Beta, tumse na ho payega... arre lag gaya!", "बेटा तुमसे ना हो पाएगा, अरे लग गया!"),
]

ROUND = 60
W = H = 0
U = 1            # size unit
state = "start"  # start, play, over
score = 0
combo = 0
time_left = ROUND
charge = 0.0     # 0..1 snowball size
ready = False
aiming = False
finger = None
aim = (0, 0)
balls, people, puffs, flakes, deck = [], [], [], [], []
bubble_id = 0
sound = True
last = None


def rnd(a, b):
    return a + M.random() * (b - a)


def pick(seq):
    return seq[int(M.random() * len(seq))]


def resize(*_):
    global W, H, U
    dpr = min(window.devicePixelRatio or 1, 2)
    W, H = window.innerWidth, window.innerHeight
    canvas.setAttribute("width", int(W * dpr))  # Brython treats canvas.width as CSS width
    canvas.setAttribute("height", int(H * dpr))
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
    U = min(W / 400, H / 700)
    flakes.clear()
    for _i in range(130):
        flakes.append([rnd(0, W), rnd(0, H), rnd(1, 3.2), rnd(0, 6.28)])


def new_person(x=None):
    lane = int(rnd(0, 3))
    d = 1 if M.random() < 0.5 else -1
    if x is None:
        x = -60 * U if d == 1 else W + 60 * U
    return {
        "x": x, "lane": lane, "dir": d, "speed": rnd(30, 70), "step": rnd(0, 6),
        "kind": pick(["uncle", "aunty", "student", "office"]),
        "coat": pick(["#c0392b", "#2e86ab", "#e09f3e", "#6a4c93", "#2a9d8f", "#d1495b"]),
        "hit": 0.0, "text": "", "splat": (0, 0),
    }


def lane_y(lane):
    return H * (0.575 + lane * 0.072)


def lane_scale(lane):
    return U * (0.82 + lane * 0.17)


def rect(x, y, w, h, color):
    ctx.fillStyle = color
    ctx.fillRect(x, y, w, h)


def circle(x, y, r, color):
    ctx.fillStyle = color
    ctx.beginPath()
    ctx.arc(x, y, max(0, r), 0, 6.2832)
    ctx.fill()


def line(x1, y1, x2, y2, width, color):
    ctx.strokeStyle = color
    ctx.lineWidth = width
    ctx.lineCap = "round"
    ctx.beginPath()
    ctx.moveTo(x1, y1)
    ctx.lineTo(x2, y2)
    ctx.stroke()


def text(s, x, y, size, color="#fff", align="center", bold=800):
    ctx.font = "%d %dpx 'Baloo 2', 'Noto Sans Devanagari', sans-serif" % (bold, int(size))
    ctx.textAlign = align
    ctx.textBaseline = "middle"
    ctx.fillStyle = color
    ctx.fillText(s, x, y)


def wrap(s, width):
    words, lines, cur = s.split(" "), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if ctx.measureText(trial).width > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    lines.append(cur)
    return lines


def draw_background():
    g = ctx.createLinearGradient(0, 0, 0, H * 0.55)
    g.addColorStop(0, "#0b1030")
    g.addColorStop(1, "#4a4478")
    rect(0, 0, W, H, g)
    circle(W * 0.82, H * 0.16, 26 * U, "#f6f1d5")
    circle(W * 0.82 - 10 * U, H * 0.16 - 6 * U, 22 * U, "#1c2048")

    # shops
    shops = [("चाय टपरी", "#7b3f55"), ("किराना", "#2f5d73"), ("मिठाई", "#8a5a2b"), ("दर्ज़ी", "#3f5f45")]
    n = max(3, int(W / (135 * U)) + 1)
    sw = W / n
    base = H * 0.55
    for i in range(n):
        name, color = shops[i % len(shops)]
        sh = (170 + (i * 53) % 70) * U
        x = i * sw
        rect(x + 2, base - sh, sw - 4, sh, color)
        rect(x, base - sh - 9 * U, sw, 12 * U, "#eef4ff")
        for k in range(2):
            wx = x + sw * (0.16 + k * 0.42)
            rect(wx, base - sh + 24 * U, sw * 0.26, 34 * U, "#ffd97a")
            rect(wx + sw * 0.125, base - sh + 24 * U, 2, 34 * U, color)
        rect(x + 8, base - 88 * U, sw - 16, 27 * U, "#fdf0c9")
        text(name, x + sw / 2, base - 74 * U, 16 * U, "#5a1f1f")
        rect(x + sw * 0.2, base - 55 * U, sw * 0.6, 55 * U, "#241a2e")
        rect(x + sw * 0.24, base - 51 * U, sw * 0.52, 51 * U, "rgba(255,190,90,0.45)")

    # string lights
    for i in range(int(W / (26 * U)) + 1):
        x = i * 26 * U
        y = base - 118 * U + M.sin(i * 0.8) * 7 * U
        circle(x, y, 3.2 * U, ["#ff6b6b", "#ffe66d", "#4ecdc4"][i % 3])

    # footpath and snowy road
    rect(0, base, W, H * 0.03, "#8d93b5")
    g = ctx.createLinearGradient(0, base, 0, H)
    g.addColorStop(0, "#b9c6e6")
    g.addColorStop(1, "#f4f8ff")
    rect(0, base + H * 0.03, W, H, g)

    # lamp post
    lx = W * 0.09
    line(lx, lane_y(0), lx, H * 0.3, 6 * U, "#1a1a2b")
    circle(lx, H * 0.3, 30 * U, "rgba(255,220,130,0.22)")
    circle(lx, H * 0.3, 10 * U, "#ffe29a")


def draw_person(p):
    s = lane_scale(p["lane"])
    x, y = p["x"], lane_y(p["lane"])
    hit = p["hit"] > 0
    if hit:
        y -= abs(M.sin(p["hit"] * 9)) * 9 * s if p["hit"] > 1.6 else 0
    swing = 0 if hit else M.sin(p["step"]) * 11 * s
    ctx.fillStyle = "rgba(40,50,100,0.22)"
    ctx.beginPath()
    ctx.ellipse(p["x"], lane_y(p["lane"]) + 2, 24 * s, 6 * s, 0, 0, 6.2832)
    ctx.fill()
    # legs
    line(x - 5 * s, y - 30 * s, x - 5 * s + swing, y - 3 * s, 8 * s, "#2d2a3e")
    line(x + 5 * s, y - 30 * s, x + 5 * s - swing, y - 3 * s, 8 * s, "#2d2a3e")
    # body
    wide = 21 if p["kind"] == "uncle" else 16
    ctx.fillStyle = p["coat"]
    ctx.beginPath()
    ctx.moveTo(x - 11 * s, y - 68 * s)
    ctx.lineTo(x + 11 * s, y - 68 * s)
    ctx.lineTo(x + wide * s, y - 26 * s)
    ctx.lineTo(x - wide * s, y - 26 * s)
    ctx.fill()
    # arms
    if hit:
        line(x - 10 * s, y - 62 * s, x - 25 * s, y - 86 * s, 6 * s, p["coat"])
        line(x + 10 * s, y - 62 * s, x + 25 * s, y - 86 * s, 6 * s, p["coat"])
    else:
        line(x - 11 * s, y - 62 * s, x - 15 * s - swing * 0.6, y - 40 * s, 6 * s, p["coat"])
        line(x + 11 * s, y - 62 * s, x + 15 * s + swing * 0.6, y - 40 * s, 6 * s, p["coat"])
    if p["kind"] == "office":
        rect(x + (13 + 0) * s + swing * 0.6, y - 42 * s, 15 * s, 12 * s, "#4a2c17")
    # head
    hy = y - 81 * s
    circle(x, hy, 13 * s, "#c98d63")
    if p["kind"] == "aunty":
        circle(x - p["dir"] * 11 * s, hy - 4 * s, 7 * s, "#1d1420")
        ctx.fillStyle = "#1d1420"
        ctx.beginPath()
        ctx.arc(x, hy - 2 * s, 14 * s, 3.14, 6.2832)
        ctx.fill()
        circle(x, hy - 6 * s, 2 * s, "#e63946")
        line(x - 10 * s, y - 67 * s, x + 13 * s, y - 32 * s, 6 * s, "#ffd166")
    elif p["kind"] == "uncle":
        ctx.fillStyle = "#8d2f2f"  # monkey cap
        ctx.beginPath()
        ctx.arc(x, hy - 3 * s, 14 * s, 3.14, 6.2832)
        ctx.fill()
        circle(x, hy - 18 * s, 4 * s, "#eee")
        line(x - 6 * s, hy + 5 * s, x + 6 * s, hy + 5 * s, 3.5 * s, "#2b2b2b")
    elif p["kind"] == "student":
        rect(x - 13 * s, hy - 13 * s, 26 * s, 7 * s, "#1d3557")
        rect(x + (2 if p["dir"] > 0 else -18) * s, hy - 8 * s, 16 * s, 3 * s, "#1d3557")
        line(x - 9 * s, y - 67 * s, x + 9 * s, y - 67 * s, 7 * s, "#f1faee")
    else:
        ctx.fillStyle = "#1d1420"
        ctx.beginPath()
        ctx.arc(x, hy - 3 * s, 13.5 * s, 3.14, 6.2832)
        ctx.fill()
    # face
    if hit:
        line(x - 7 * s, hy - 5 * s, x - 2 * s, hy - 2 * s, 2 * s, "#111")
        line(x + 7 * s, hy - 5 * s, x + 2 * s, hy - 2 * s, 2 * s, "#111")
        circle(x, hy + 7 * s, 3.5 * s, "#5a1a1a")
        sx, sy = p["splat"]
        for dx, dy, r in ((0, 0, 10), (9, 4, 6), (-8, 6, 5), (3, -9, 4), (-6, -6, 3)):
            circle(x + sx + dx * s, y + sy + dy * s, r * s, "#fff")
    else:
        e = p["dir"] * 3 * s
        circle(x - 4 * s + e, hy - 1 * s, 1.8 * s, "#111")
        circle(x + 4 * s + e, hy - 1 * s, 1.8 * s, "#111")


def draw_bubble(p):
    size = max(13, 15 * U)
    ctx.font = "800 %dpx 'Baloo 2', sans-serif" % int(size)
    rows = wrap(p["text"], min(200 * U, W * 0.55))
    bw = max([ctx.measureText(r).width for r in rows]) + 22
    bh = len(rows) * size * 1.25 + 14
    s = lane_scale(p["lane"])
    cx = min(max(p["x"], bw / 2 + 8), W - bw / 2 - 8)
    bottom = lane_y(p["lane"]) - 112 * s
    ctx.fillStyle = "#fff"
    ctx.strokeStyle = "#23183a"
    ctx.lineWidth = 2.5
    ctx.beginPath()
    ctx.roundRect(cx - bw / 2, bottom - bh, bw, bh, 12)
    ctx.fill()
    ctx.stroke()
    ctx.beginPath()
    ctx.moveTo(p["x"] - 7, bottom - 1)
    ctx.lineTo(p["x"], bottom + 11)
    ctx.lineTo(p["x"] + 7, bottom - 1)
    ctx.fill()
    for i, r in enumerate(rows):
        text(r, cx, bottom - bh + 7 + size * 1.25 * (i + 0.5), size, "#23183a")


def speak(hindi):
    if not sound:
        return
    try:
        synth = window.speechSynthesis
        synth.cancel()
        u = window.SpeechSynthesisUtterance.new(hindi)
        u.lang = "hi-IN"
        u.rate = 1.1
        u.pitch = rnd(0.8, 1.4)
        synth.speak(u)
    except Exception:
        pass


def next_line():
    if not deck:
        deck.extend(LINES)
    return deck.pop(int(M.random() * len(deck)))


def start():
    global state, score, combo, time_left, charge, ready, aiming, finger
    state, score, combo, time_left = "play", 0, 0, ROUND
    charge, ready, aiming, finger = 0.0, False, False, None
    balls.clear()
    puffs.clear()
    people.clear()
    for i in range(4):
        people.append(new_person(W * (0.15 + 0.23 * i)))


def land(b):
    """Snowball reaches its target: did it hit someone?"""
    global score, combo
    tx, ty = b["to"]
    # nearest lane is drawn last, so check it first
    for p in sorted(people, key=lambda q: -q["lane"]):
        s = lane_scale(p["lane"])
        y = lane_y(p["lane"])
        pad = 8 + 10 * b["size"]
        if p["hit"] <= 0 and abs(tx - p["x"]) < 20 * s + pad and y - 100 * s - pad < ty < y + pad:
            shown, hindi = next_line()
            p["hit"], p["text"] = 3.0, shown
            p["splat"] = (tx - p["x"], max(-92 * s, min(-10 * s, ty - y)))
            combo += 1
            score += 10 * combo
            puffs.append({"x": tx, "y": ty, "t": 0.0, "label": "+%d" % (10 * combo)})
            speak(hindi)
            return
    combo = 0
    puffs.append({"x": tx, "y": ty, "t": 0.0, "label": "Miss!"})


def hand_pos():
    return (W / 2, H - 80 * U)


def update(dt):
    global time_left, state
    for f in flakes:
        f[1] += f[2] * 26 * dt
        f[0] += M.sin(f[3] + f[1] * 0.02) * 14 * dt
        if f[1] > H:
            f[0], f[1] = rnd(0, W), -5
    if state != "play":
        return
    time_left -= dt
    if time_left <= 0:
        time_left, state = 0, "over"
        return
    for p in people[:]:
        if p["hit"] > 0:
            p["hit"] -= dt
            if p["hit"] <= 0:
                p["speed"] = 130  # runs away
        else:
            p["x"] += p["dir"] * p["speed"] * U * dt
            p["step"] += dt * p["speed"] * 0.14
        if p["x"] < -80 * U or p["x"] > W + 80 * U:
            people.remove(p)
    want = 4 if W < 700 else 7
    if len(people) < want and M.random() < dt * 1.6:
        people.append(new_person())
    for b in balls[:]:
        b["t"] += dt / 0.45
        if b["t"] >= 1:
            balls.remove(b)
            land(b)
    for q in puffs[:]:
        q["t"] += dt
        if q["t"] > 0.8:
            puffs.remove(q)


def draw_hud():
    pad = max(14, 16 * U)
    text("Score %d" % score, pad, 34 * U, 24 * U, "#fff", "left")
    text("%ds" % int(M.ceil(time_left)), W / 2, 34 * U, 24 * U, "#ffe29a")
    if combo > 1:
        text("Combo x%d" % combo, pad, 62 * U, 18 * U, "#7ff0d0", "left")
    text("🔊" if sound else "🔇", W - 30 * U, 34 * U, 26 * U)

    hx, hy = hand_pos()
    # snow pile and glove
    ctx.fillStyle = "#fff"
    ctx.beginPath()
    ctx.ellipse(hx, H, 170 * U, 46 * U, 0, 0, 6.2832)
    ctx.fill()
    if not aiming:
        bx, by = finger if (finger and not ready) else (hx, hy)
        r = (10 + 30 * charge) * U
        if charge > 0 or ready:
            circle(bx, by, r, "#ffffff")
            ctx.strokeStyle = "#8fa3d6"
            ctx.lineWidth = 3
            ctx.stroke()
            circle(bx - r * 0.3, by - r * 0.3, r * 0.3, "#e3ecff")
    if not ready:
        msg = "Ungli ghumao, barf ka gola banao!"
        rect(hx - 70 * U, H - 24 * U, 140 * U, 9 * U, "#c3cde8")
        rect(hx - 70 * U, H - 24 * U, 140 * U * charge, 9 * U, "#3a6df0")
    else:
        msg = "Kheencho nishana, chhodo to phenko!" if aiming else "Gola ready! Touch karke nishana lagao"
    ctx.font = "800 %dpx 'Baloo 2', sans-serif" % int(17 * U)
    w = ctx.measureText(msg).width + 24
    rect(hx - w / 2, H - 154 * U, w, 30 * U, "rgba(20,18,55,0.82)")
    text(msg, hx, H - 139 * U, 17 * U)

    if aiming:
        ax, ay = aim
        for i in range(1, 12):
            t = i / 12
            x, y = flight(hx, hy, ax, ay, t)
            circle(x, y, 3.5 * U, "rgba(40,40,110,0.6)")
        ctx.strokeStyle = "#e63946"
        ctx.lineWidth = 3
        ctx.beginPath()
        ctx.arc(ax, ay, 18 * U, 0, 6.2832)
        ctx.stroke()
        line(ax - 26 * U, ay, ax + 26 * U, ay, 2, "#e63946")
        line(ax, ay - 26 * U, ax, ay + 26 * U, 2, "#e63946")
        circle(hx, hy, (10 + 30 * charge) * U, "#fff")


def flight(x0, y0, x1, y1, t):
    return (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t - 4 * t * (1 - t) * 90 * U)


def panel(title, sub, button, extra):
    rect(0, 0, W, H, "rgba(10,12,40,0.66)")
    text(title, W / 2, H * 0.27, 40 * U, "#ffe29a")
    text(sub, W / 2, H * 0.36, 20 * U)
    for i, s in enumerate(extra):
        text(s, W / 2, H * 0.45 + i * 32 * U, 17 * U, "#dfe6ff", bold=500)
    ctx.fillStyle = "#e63946"
    ctx.beginPath()
    ctx.roundRect(W / 2 - 100 * U, H * 0.66, 200 * U, 58 * U, 29 * U)
    ctx.fill()
    text(button, W / 2, H * 0.66 + 30 * U, 24 * U)


def draw():
    draw_background()
    for p in sorted(people, key=lambda q: q["lane"]):
        draw_person(p)
    for p in people:
        if p["hit"] > 0:
            draw_bubble(p)
    for b in balls:
        x, y = flight(*(b["from"] + b["to"] + (b["t"],)))
        circle(x, y, (8 + 22 * b["size"]) * U * (1 - 0.55 * b["t"]), "#fff")
    for q in puffs:
        for i in range(8):
            a = i * 0.785
            circle(q["x"] + M.cos(a) * q["t"] * 60 * U, q["y"] + M.sin(a) * q["t"] * 60 * U,
                   (6 - q["t"] * 7) * U, "#fff")
        text(q["label"], q["x"], q["y"] - q["t"] * 50 * U, 22 * U, "#d62839")
    for f in flakes:
        circle(f[0], f[1], f[2], "rgba(255,255,255,0.85)")
    if state == "play":
        draw_hud()
    elif state == "start":
        panel("Barfbaari Gully", "बर्फ़बारी गली", "Khelo!",
              ["1. Ungli ghumake gola banao", "2. Touch + drag se nishana lagao",
               "3. Ungli chhodo aur dhishoom!", "60 second, lagataar hit = zyada points"])
    else:
        panel("Time khatam!", "Score: %d" % score, "Phir se!",
              ["Gully wale ab ghar bhaag gaye."])


def pos(ev):
    r = canvas.getBoundingClientRect()
    return (ev.clientX - r.left, ev.clientY - r.top)


def aim_from(pt):
    # crosshair sits above the finger so the finger does not hide it
    return (pt[0], max(H * 0.2, pt[1] - 90 * U))


def down(ev):
    global finger, aiming, aim, sound
    ev.preventDefault()
    pt = pos(ev)
    try:
        canvas.setPointerCapture(ev.pointerId)
    except Exception:
        pass
    if state != "play":
        if H * 0.66 - 10 <= pt[1] <= H * 0.66 + 58 * U + 10 and abs(pt[0] - W / 2) < 120 * U:
            start()
        return
    if pt[0] > W - 60 * U and pt[1] < 66 * U:
        sound = not sound
        return
    finger = pt
    if ready:
        aiming, aim = True, aim_from(pt)


def move(ev):
    global finger, charge, ready, aim
    ev.preventDefault()
    if state != "play" or finger is None:
        return
    pt = pos(ev)
    if aiming:
        aim = aim_from(pt)
    elif not ready:
        dist = M.hypot(pt[0] - finger[0], pt[1] - finger[1])
        charge = min(1.0, charge + dist / (520 * U))
        if charge >= 1:
            ready = True
            finger = None  # lift and touch again to aim
            return
    finger = pt


def up(ev):
    global finger, aiming, ready, charge
    ev.preventDefault()
    if state == "play" and aiming:
        balls.append({"from": hand_pos(), "to": aim, "t": 0.0, "size": charge})
        aiming, ready, charge = False, False, 0.0
    finger = None


def cancel(ev):
    global finger, aiming
    finger, aiming = None, False


def frame(ts):
    global last
    dt = 0 if last is None else min(0.05, (ts - last) / 1000)
    last = ts
    update(dt)
    draw()
    window.requestAnimationFrame(frame)


canvas.bind("pointerdown", down)
canvas.bind("pointermove", move)
canvas.bind("pointerup", up)
canvas.bind("pointercancel", cancel)
window.bind("resize", resize)
resize()
for i in range(4):
    people.append(new_person(W * (0.15 + 0.23 * i)))
if "loading" in document:
    del document["loading"]
window.requestAnimationFrame(frame)