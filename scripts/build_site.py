"""Builds the portfolio-style profile: site/*.svg + README.md.
Text is drawn as vector paths, so it looks identical on every device."""
import base64, io, json, datetime as dt
from pathlib import Path
from xml.sax.saxutils import escape
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site"; OUT.mkdir(exist_ok=True)
BG, PANEL, LINE, INK, MUTE, BLUE = "#08090C", "#0E1015", "#22252E", "#F2EFE8", "#8D919E", "#4C7DFF"
PORTFOLIO = "https://portfolio-samirhusayns-projects.vercel.app/"
GH = "https://github.com/samirhusayn28-dev"

FILES = {"d": "inter-tight-latin-900-normal", "s": "inter-tight-latin-500-normal",
         "i": "instrument-serif-latin-400-italic", "m": "jetbrains-mono-latin-500-normal"}
FONTS = {}
for k, f in FILES.items():
    t = TTFont(ROOT / "assets/fonts" / f"{f}.woff")
    FONTS[k] = (t.getGlyphSet(), t.getBestCmap(), t["head"].unitsPerEm)

class Svg:
    def __init__(s, w, h):
        s.w, s.h, s.body, s.defs, s.glyphs = w, h, [], [], {}
    def add(s, x): s.body.append(x)
    def width(s, txt, f, size, track=0):
        gs, cm, em = FONTS[f]
        return sum(gs[cm.get(ord(c), cm[32])].width * size / em + track for c in txt) - track
    def text(s, x, y, txt, f="s", size=20, fill=INK, track=0, anchor="start", cls="", delay=None, extra=""):
        gs, cm, em = FONTS[f]; k = size / em
        w = s.width(txt, f, size, track)
        x -= w if anchor == "end" else w / 2 if anchor == "middle" else 0
        uses, pen_x = [], 0.0
        for c in txt:
            name = cm.get(ord(c), cm[32]); gid = f"{f}{ord(c):x}"
            if gid not in s.glyphs:
                p = SVGPathPen(gs); gs[name].draw(p); s.glyphs[gid] = p.getCommands()
            if s.glyphs[gid]:
                uses.append(f'<use href="#{gid}" x="{pen_x:.0f}"/>')
            pen_x += gs[name].width + track / k
        g = f'<g fill="{fill}" transform="translate({x:.1f} {y}) scale({k:.5f} {-k:.5f})" {extra}>{"".join(uses)}</g>'
        if cls:
            st = f' style="animation-delay:{delay}s"' if delay is not None else ""
            g = f'<g class="{cls}"{st}>{g}</g>'
        s.add(g); return w
    def save(s, name, title, frame=True):
        css = ("<style>.up{animation:up .9s cubic-bezier(.2,.7,.2,1) both}"
               "@keyframes up{from{opacity:0;transform:translateY(24px)}}"
               ".in{animation:in 1.1s ease both}@keyframes in{from{opacity:0}}"
               ".pulse{animation:pl 2s ease-in-out infinite}@keyframes pl{50%{opacity:.25}}"
               ".spin{animation:sp 24s linear infinite;transform-box:fill-box;transform-origin:center}"
               "@keyframes sp{to{transform:rotate(360deg)}}"
               ".mq{animation:mq 40s linear infinite}"
               ".float{animation:fl 6s ease-in-out infinite}@keyframes fl{50%{transform:translateY(-9px)}}"
               ".grow{animation:gr 1.4s cubic-bezier(.2,.7,.2,1) both;transform-box:fill-box;transform-origin:left}"
               "@keyframes gr{from{transform:scaleX(0)}}"
               "@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>")
        glyphs = "".join(f'<path id="{i}" d="{d}"/>' for i, d in s.glyphs.items() if d)
        clip = f'<clipPath id="frame"><rect width="{s.w}" height="{s.h}" rx="24"/></clipPath>'
        bg = (f'<rect width="{s.w}" height="{s.h}" fill="{BG}"/>' if frame else "")
        edge = (f'<rect x=".75" y=".75" width="{s.w-1.5}" height="{s.h-1.5}" rx="23" fill="none" stroke="{LINE}" stroke-width="1.5"/>' if frame else "")
        (OUT / f"{name}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{s.h}" viewBox="0 0 {s.w} {s.h}" role="img" aria-label="{escape(title)}">'
            f'{css}<defs>{clip}{glyphs}{"".join(s.defs)}</defs><g clip-path="url(#frame)">{bg}{"".join(s.body)}</g>{edge}</svg>')

def glow(s, gid, cx, cy, r, color, op):
    s.defs.append(f'<radialGradient id="{gid}"><stop stop-color="{color}" stop-opacity="{op}"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>')
    s.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{gid})"/>')

def label(s, y, num, name, right=""):
    s.text(56, y, num, "m", 17, BLUE)
    s.add(f'<rect x="96" y="{y-7}" width="44" height="1.5" fill="{LINE}"/>')
    s.text(156, y, name.upper(), "m", 17, MUTE, 4)
    if right: s.text(1144, y, right.upper(), "m", 15, MUTE, 3, "end")

def hero():
    s = Svg(1200, 760)
    glow(s, "g1", 900, 300, 520, BLUE, .34); glow(s, "g2", 60, 720, 460, "#7A3CFF", .16)
    for x in range(56, 1200, 136):
        s.add(f'<path d="M{x} 90V690" stroke="#fff" stroke-opacity=".035"/>')
    # nav
    s.add(f'<path d="M58 34l22 26M80 34L58 60" stroke="{BLUE}" stroke-width="7" stroke-linecap="round"/>')
    s.text(96, 54, "STUDIOXENOS", "m", 17, INK, 4)
    w = s.width("AVAILABLE FOR PROJECTS", "m", 15, 3)
    s.add(f'<circle class="pulse" cx="{1144-w-20}" cy="47" r="6" fill="#3DDC84"/>')
    s.text(1144, 53, "AVAILABLE FOR PROJECTS", "m", 15, INK, 3, "end")
    s.add(f'<path d="M0 90H1200" stroke="{LINE}"/>')
    # ring + portrait
    s.add(f'<circle cx="950" cy="380" r="220" fill="none" stroke="{BLUE}" stroke-opacity=".55" stroke-width="1.5"/>')
    s.add(f'<circle class="spin" cx="950" cy="380" r="248" fill="none" stroke="{INK}" stroke-opacity=".22" stroke-dasharray="2 14" stroke-width="3"/>')
    im = Image.open(ROOT / "source-photo.png").convert("RGBA")
    a = im.getchannel("A"); im = im.crop(a.point(lambda v: 255 if v > 20 else 0).getbbox())
    a = im.getchannel("A")
    g = ImageEnhance.Contrast(im.convert("L")).enhance(1.18).convert("RGBA"); g.putalpha(a)
    g = g.resize((g.width * 3, g.height * 3), Image.LANCZOS)
    buf = io.BytesIO(); g.save(buf, "PNG", optimize=True)
    ph = 596; pw = ph * g.width / g.height
    s.defs.append('<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset=".68" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
                  f'<mask id="pm"><rect x="{950-pw/2:.0f}" y="{690-ph}" width="{pw:.0f}" height="{ph}" fill="url(#fade)"/></mask>')
    s.add(f'<g class="in"><image mask="url(#pm)" x="{950-pw/2:.0f}" y="{690-ph}" width="{pw:.0f}" height="{ph}" href="data:image/png;base64,{base64.b64encode(buf.getvalue()).decode()}"/></g>')
    # headline
    s.text(58, 190, "SOFTWARE ENGINEERING STUDENT", "m", 16, BLUE, 4, cls="up", delay=.1)
    s.text(50, 345, "SAMIR", "d", 164, INK, -5, cls="up", delay=.2)
    s.text(50, 500, "HUSAYN", "d", 164, INK, -5, cls="up", delay=.35)
    s.text(58, 578, "I build software that feels alive.", "i", 50, INK, cls="up", delay=.55)
    s.text(58, 632, "Full-stack web  /  mobile  /  desktop  /  applied AI", "s", 22, MUTE, cls="up", delay=.7)
    # marquee
    s.add(f'<rect y="690" width="1200" height="70" fill="{BLUE}"/>')
    words = ["REACT", "NEXT.JS", "TYPESCRIPT", "REACT NATIVE", "NODE.JS", "PYTHON", "OPENCV", "THREE.JS", "ELECTRON", "C++"]
    unit = "".join(f"{w}   /   " for w in words)
    uw = s.width(unit, "m", 20, 2) + 2
    s.defs.append(f"<style>@keyframes mq{{to{{transform:translateX(-{uw:.0f}px)}}}}</style>")
    s.add('<g class="mq">'); s.text(30, 732, unit, "m", 20, "#fff", 2); s.text(30 + uw, 732, unit, "m", 20, "#fff", 2); s.add("</g>")
    s.save("hero", "Samir Husayn, software engineering student and full-stack developer")

def button(name, txt, primary=False):
    probe = Svg(1, 1)
    w = int(probe.width(txt, "m", 17, 2) + 84); s = Svg(w, 60)
    s.add(f'<rect x="1" y="1" width="{w-2}" height="58" rx="29" fill="{BLUE if primary else PANEL}" stroke="{BLUE if primary else "#343845"}" stroke-width="1.5"/>')
    s.text(30, 36, txt, "m", 17, "#fff", 2)
    s.add(f'<path d="M{w-42} 36l12-12M{w-41} 24h11v11" stroke="#fff" stroke-width="2.2" fill="none"/>')
    s.save(name, txt, frame=False)

def about(stats, con):
    s = Svg(1200, 520); label(s, 70, "01", "About", "Islamabad, Pakistan")
    for n, (t, f, c) in enumerate([("I like products you can", "i", INK), ("feel: fast interfaces,", "i", INK),
                                   ("tools that run on real", "i", INK), ("laptops, and AI that helps.", "i", BLUE)]):
        s.text(54, 165 + n * 66, t, f, 62, c, cls="up", delay=.15 * n)
    for n, t in enumerate(["From React and Next.js sites to Electron, PyQt and Expo apps,",
                           "I take an idea from the first screen to a working build."]):
        s.text(58, 444 + n * 32, t, "s", 21, MUTE)
    rows = [(stats["public_repos"], "PUBLIC REPOSITORIES"), (con["total"], "CONTRIBUTIONS / 12 MONTHS"),
            (con["longest_streak"], "DAY LONGEST STREAK")]
    for n, (v, t) in enumerate(rows):
        y = 112 + n * 130
        s.add(f'<path d="M790 {y}H1144" stroke="{LINE}"/>')
        s.text(786, y + 86, str(v), "d", 80, INK, -2, cls="up", delay=.3 + .15 * n)
        s.text(1144, y + 112, t, "m", 13, MUTE, 2, "end")
    s.save("about", f"About Samir: {rows[0][0]} repositories, {rows[1][0]} contributions")

def work_head():
    s = Svg(1200, 250); glow(s, "g", 1080, 40, 360, BLUE, .25)
    label(s, 70, "02", "Selected work", "Click a project to open it")
    w = s.text(52, 190, "THINGS I", "d", 96, INK, -1, cls="up")
    s.text(52 + w + 26, 190, "shipped.", "i", 108, BLUE, cls="up", delay=.2)
    s.save("work", "Selected work")

def art(s, kind, c):
    """Original cover illustration inside the 552x290 window at (24,24)."""
    S = f'stroke="{c}" fill="none" stroke-width="3"'
    if kind == "eye":
        s.add(f'<path d="M140 169Q300 40 460 169Q300 298 140 169Z" {S}/><circle cx="300" cy="169" r="54" {S}/><circle class="pulse" cx="300" cy="169" r="22" fill="{c}"/>')
        s.add(f'<circle class="spin" cx="300" cy="169" r="112" {S} stroke-dasharray="4 18" opacity=".6"/>')
        s.add(f'<path d="M300 44v40M300 254v40M108 169h40M452 169h40" {S}/>')
    elif kind == "phone":
        s.add(f'<g class="float"><rect x="226" y="56" width="148" height="290" rx="28" fill="{BG}" stroke="{c}" stroke-width="3"/><rect x="272" y="68" width="56" height="10" rx="5" fill="{c}"/>')
        for i in range(9):
            s.add(f'<rect x="{247+(i%3)*40}" y="{108+(i//3)*46}" width="28" height="28" rx="8" fill="{c}" opacity="{.25+(i%4)*.22:.2f}"/>')
        s.add('</g>'); s.text(92, 180, ".apk", "m", 34, c); s.add(f'<path d="M180 170h34m-12-10l12 10-12 10" {S}/>')
    elif kind == "pet":
        s.add(f'<g class="float"><path d="M210 250Q190 84 300 92Q410 84 390 250Q300 284 210 250Z" fill="#000" stroke="{c}" stroke-width="3"/>'
              f'<g class="pulse"><rect x="255" y="150" width="20" height="38" rx="10" fill="{c}"/><rect x="325" y="150" width="20" height="38" rx="10" fill="{c}"/></g>'
              f'<path d="M278 213q22 20 44 0" {S}/></g><rect x="412" y="76" width="112" height="52" rx="18" {S}/>')
        s.text(468, 110, "hi :)", "m", 22, c, anchor="middle")
    elif kind == "cards":
        for i, (rot, op) in enumerate([(-12, .35), (-3, .65), (7, 1)]):
            s.add(f'<g transform="rotate({rot} 300 200)" opacity="{op}"><rect x="{196+i*8}" y="{74+i*8}" width="200" height="240" rx="20" fill="{BG}" stroke="{c}" stroke-width="3"/></g>')
        s.add(f'<g transform="rotate(7 300 200)" class="float">' + "".join(f'<rect x="240" y="{y}" width="{w}" height="12" rx="6" fill="{c}" opacity=".8"/>' for y, w in [(128, 96), (164, 140), (192, 118), (220, 132)]) + '</g>')
    elif kind == "x":
        s.add(f'<circle class="spin" cx="300" cy="169" r="120" {S} stroke-dasharray="60 24" opacity=".5"/><g class="float"><path d="M236 105l128 128M364 105L236 233" stroke="{c}" stroke-width="38" stroke-linecap="round"/></g>')
    else:
        pts = [(90, 240), (180, 110), (270, 205), (370, 90), (500, 140), (440, 260)]
        for a, b in [(0, 1), (0, 2), (1, 3), (2, 3), (2, 5), (3, 4), (4, 5), (1, 2)]:
            s.add(f'<path d="M{pts[a][0]} {pts[a][1]}L{pts[b][0]} {pts[b][1]}" stroke="{c}" stroke-opacity=".3" stroke-width="3"/>')
        route = "M90 240L180 110L370 90L500 140"
        s.add(f'<path d="{route}" stroke="{c}" fill="none" stroke-width="6"/><circle r="10" fill="#fff"><animateMotion dur="4s" repeatCount="indefinite" path="{route}"/></circle>')
        s.add("".join(f'<circle cx="{x}" cy="{y}" r="13" fill="{BG}" stroke="{c}" stroke-width="3"/>' for x, y in pts))

# name, repo, kind, colour, tech, two description lines
PROJECTS = [
    ("EyeSpeaks", "EyeSpeaks", "eye", "#FF6B8B", "PYTHON / OPENCV / VOICE", ("Hands-free computer control with eye", "tracking, blinks and voice commands.")),
    ("AppStation", "AppStation", "phone", "#3DDC84", "PYTHON / PYQT6 / ADB", ("Test Android APKs on desktop,", "no Android Studio required.")),
    ("CampusMind", "CampusMind", "cards", "#FFB02E", "EXPO / TYPESCRIPT / VERCEL", ("An AI study companion that turns", "material into daily learning.")),
    ("Pixie", "Desktop_Pet", "pet", "#6EA8FF", "ELECTRON / NODE.JS", ("A lightweight AI desktop companion", "for macOS and Windows.")),
    ("StudioXenos", "StudioXenos", "x", "#4C7DFF", "NEXT.JS / THREE.JS", ("My creative studio: an immersive,", "3D-flavoured portfolio experience.")),
    ("Route Sim", "Traffic-Route-Simulator", "graph", "#C084FC", "C++ / DATA STRUCTURES", ("Road networks, congestion and", "rerouting, built on graphs.")),
]

def card(n, p):
    name, repo, kind, c, tech, desc = p; s = Svg(600, 540)
    glow(s, "g", 300, 150, 340, c, .30)
    s.add(f'<rect x="24" y="24" width="552" height="290" rx="16" fill="{c}" fill-opacity=".05" stroke="{c}" stroke-opacity=".18"/>')
    s.defs.append('<clipPath id="win"><rect x="24" y="24" width="552" height="290" rx="16"/></clipPath>')
    s.add('<g clip-path="url(#win)">'); art(s, kind, c); s.add("</g>")
    s.text(36, 362, tech, "m", 17, c, 2)
    s.text(33, 424, name, "d", 52, INK, -1.5)
    for i, line in enumerate(desc):
        s.text(36, 468 + i * 34, line, "s", 23, MUTE)
    s.add(f'<circle cx="540" cy="402" r="28" fill="none" stroke="{INK}" stroke-opacity=".3"/><path d="M531 411l18-18M533 393h16v16" stroke="{INK}" stroke-width="2.5" fill="none"/>')
    s.save(f"project-{n}", f"{name}: {' '.join(desc)}")

def stack(stats):
    s = Svg(1200, 620); label(s, 70, "03", "Toolkit")
    cols = [("Frontend", ["React", "Next.js", "TypeScript", "Tailwind CSS", "Three.js", "Vite"]),
            ("Backend", ["Node.js", "Express", "Flask", "MongoDB", "MySQL", "Firebase"]),
            ("Apps", ["React Native", "Expo", "Electron", "PyQt6", "C++", "Arduino"]),
            ("AI / Vision", ["Python", "TensorFlow", "PyTorch", "OpenCV", "NumPy", "Pandas"])]
    for i, (h, items) in enumerate(cols):
        x = 56 + i * 276
        s.add(f'<rect x="{x}" y="112" width="260" height="338" rx="18" fill="{PANEL}" stroke="{LINE}"/>')
        s.text(x + 24, 168, h, "i", 40, BLUE, cls="up", delay=.1 * i)
        for j, t in enumerate(items):
            s.text(x + 24, 224 + j * 40, t, "s", 22, INK, cls="up", delay=.1 * i + .07 * j)
    s.text(56, 505, "WHAT MY REPOSITORIES ARE MADE OF", "m", 14, MUTE, 3)
    total = sum(stats["langs"].values()); top = list(stats["langs"].items())[:5]
    top.append(("Other", total - sum(v for _, v in top)))
    cols_ = ["#4C7DFF", "#FFD84D", "#3DDC84", "#2EC4D6", "#C084FC", "#555A68"]
    x = 56.0
    for (n, v), c in zip(top, cols_):
        w = 1088 * v / total
        s.add(f'<rect class="grow" x="{x:.1f}" y="524" width="{max(w-3,1):.1f}" height="14" rx="4" fill="{c}"/>'); x += w
    x = 56
    for (n, v), c in zip(top, cols_):
        s.add(f'<circle cx="{x+6}" cy="575" r="6" fill="{c}"/>')
        x += 22 + s.text(x + 22, 581, f"{n} {100*v/total:.0f}%", "s", 19, INK) + 34
    s.save("stack", "Toolkit: " + ", ".join(t for _, i in cols for t in i))

def activity(con):
    s = Svg(1200, 330); label(s, 70, "04", "Activity", f"{con['total']} contributions in the last year")
    days = con["days"]; first = dt.date.fromisoformat(days[0]["date"]); off = (first.weekday() + 1) % 7
    weeks = (len(days) + off + 6) // 7; step = 1088 / weeks; cell = step - 4
    shades = ["#161922", "#1B2C5C", "#27459A", "#3A66E0", "#86A9FF"]
    last = None
    for i, d in enumerate(days):
        w, r = divmod(i + off, 7); x = 56 + w * step; y = 140 + r * step
        date = dt.date.fromisoformat(d["date"])
        if r == 0 and date.month != last and date.day <= 7:
            s.text(x, 122, date.strftime("%b").upper(), "m", 13, MUTE, 1); last = date.month
        s.add(f'<rect class="in" style="animation-delay:{w*.025:.2f}s" x="{x:.1f}" y="{y:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="4" fill="{shades[d["level"]]}"/>')
    s.save("activity", f"{con['total']} contributions in the last year")

def contact():
    s = Svg(1200, 440); glow(s, "g", 600, 470, 640, BLUE, .55)
    label(s, 70, "05", "Contact", "Open to React and Python collaborations")
    s.text(600, 210, "HAVE AN IDEA?", "d", 94, INK, -1, "middle", cls="up")
    s.text(600, 312, "Let's build it together.", "i", 80, INK, anchor="middle", cls="up", delay=.2)
    s.text(600, 390, "sameerhussainsoomro22@gmail.com", "m", 20, "#C9D6FF", 1, "middle")
    s.save("contact", "Have an idea? Let's build it together")

def readme():
    def link(href, name, alt, width=None, height=None):
        size = f' width="{width}"' if width else f' height="{height}"' if height else ""
        return f'<a href="{href}"><img src="./site/{name}.svg"{size} alt="{alt}" /></a>'
    def img(name, alt): return f'<img src="./site/{name}.svg" width="100%" alt="{alt}" />'
    L = ['<div align="center">', "", link(PORTFOLIO, "hero", "Samir Husayn, full-stack developer", "100%"), "",
         "<p>",
         link(PORTFOLIO, "btn-portfolio", "View portfolio", height=44),
         link("mailto:sameerhussainsoomro22@gmail.com", "btn-email", "Email", height=44),
         link("https://linkedin.com/in/sameer-hussain-122304374", "btn-linkedin", "LinkedIn", height=44),
         "</p>", "", img("about", "About me"), "<br><br>", img("work", "Selected work"), ""]
    for i in range(0, len(PROJECTS), 2):
        L.append("<p>")
        L.append(" ".join(link(f"{GH}/{PROJECTS[j][1]}", f"project-{j+1}", PROJECTS[j][0], "49%") for j in (i, i + 1)))
        L.append("</p>")
    L += [link(f"{GH}?tab=repositories", "btn-all", "All repositories", height=44), "<br><br>", "",
          img("stack", "Toolkit"), "<br><br>", img("activity", "Contribution activity"), "<br><br>",
          link("mailto:sameerhussainsoomro22@gmail.com", "contact", "Contact me", "100%"), "", "<p>",
          link("https://leetcode.com/samirhusayn28-dev", "btn-leetcode", "LeetCode", height=44),
          link("https://dev.to/samirhusayn28dev", "btn-devto", "dev.to", height=44),
          link("https://medium.com/@Sameerhussainsoomro", "btn-medium", "Medium", height=44),
          link("https://kaggle.com/sameerhussainsoomro", "btn-kaggle", "Kaggle", height=44),
          "</p>", "", "</div>", ""]
    (ROOT / "README.md").write_text("\n".join(L))

if __name__ == "__main__":
    stats = json.loads((ROOT / "data/stats.json").read_text())
    con = json.loads((ROOT / "data/contributions.json").read_text())
    hero(); about(stats, con); work_head(); stack(stats); activity(con); contact()
    for n, p in enumerate(PROJECTS, 1): card(n, p)
    button("btn-portfolio", "VIEW PORTFOLIO", True); button("btn-email", "EMAIL ME"); button("btn-linkedin", "LINKEDIN")
    button("btn-all", "ALL REPOSITORIES"); button("btn-leetcode", "LEETCODE"); button("btn-devto", "DEV.TO")
    button("btn-medium", "MEDIUM"); button("btn-kaggle", "KAGGLE")
    readme()
