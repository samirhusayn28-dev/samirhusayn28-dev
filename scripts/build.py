"""Generates README.md + every SVG in assets/ from live GitHub data.
  Actions : GITHUB_TOKEN env (done by .github/workflows/update.yml)
  Preview : python scripts/build.py --demo
Edit profile.json for email / linkedin / phone / portfolio links."""
import json, math, os, sys, random, datetime, urllib.request, re
from xml.sax.saxutils import escape as esc
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, ".."); OUT = os.path.join(ROOT, "assets")
P = json.load(open(os.path.join(ROOT, "profile.json"))); LOGIN = P["login"]
DEMO = "--demo" in sys.argv
if "--preview" in sys.argv: P["email"] = P["email"] or "demo@gmail.com"; P["linkedin"] = P["linkedin"] or "https://linkedin.com/in/demo"
MONO = "'JetBrains Mono','SF Mono',Menlo,Consolas,'DejaVu Sans Mono',monospace"
SANS = "'Inter','Helvetica Neue',Arial,sans-serif"
SERIF = "'Instrument Serif','Playfair Display',Georgia,'Times New Roman',serif"
BG, LINE = "#070707", "#242424"
W = 1000

# ───────────────────────── data ─────────────────────────
def gql(q):
    r = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q}).encode(),
        {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r))["data"]["user"]

def fetch():
    if DEMO:
        random.seed(3); d = datetime.date.today() - datetime.timedelta(days=370)
        days = [{"date": str(d + datetime.timedelta(i)), "contributionCount": max(0, int(random.gauss(2, 3)))} for i in range(371)]
        now = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)
        def rp(n, desc, lang, ago, st): return dict(name=n, url=f"https://github.com/{LOGIN}/{n}", description=desc, stargazerCount=st,
            pushedAt=(now - datetime.timedelta(days=ago)).isoformat() + "Z", primaryLanguage={"name": lang},
            languages={"edges": [{"size": 9000, "node": {"name": lang}}, {"size": 2500, "node": {"name": "CSS"}}]})
        repos = [rp("eyespeaks", "Hands-free computer control", "Python", 2, 4), rp("campusmind", "AI study companion", "TypeScript", 5, 2),
                 rp("desktop-pet", "Electron pet", "JavaScript", 9, 1), rp("news-app", "News aggregator", "TypeScript", 14, 0),
                 rp("chess-web", "Next.js chess", "TypeScript", 20, 3), rp("clinic-site", "Clinic website", "TypeScript", 31, 0)]
        return dict(followers=12, total=sum(x["contributionCount"] for x in days), days=days, repos=repos, nrepos=22)
    u = gql('{user(login:"%s"){followers{totalCount} repositories(ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false,first:100,orderBy:{field:PUSHED_AT,direction:DESC}){totalCount nodes{name url description stargazerCount pushedAt primaryLanguage{name} languages(first:6,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}} contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}' % LOGIN)
    cal = u["contributionsCollection"]["contributionCalendar"]
    return dict(followers=u["followers"]["totalCount"], total=cal["totalContributions"], nrepos=u["repositories"]["totalCount"],
                days=[x for w in cal["weeks"] for x in w["contributionDays"]], repos=u["repositories"]["nodes"])

def ago(iso):
    d = (datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) - datetime.datetime.fromisoformat(iso.rstrip("Z"))).days
    return "today" if d < 1 else f"{d}d ago" if d < 60 else f"{d // 30}mo ago"

def streaks(days):
    run = best = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0; best = max(best, run)
    cur = 0
    for d in reversed(days):
        if d["contributionCount"]: cur += 1
        elif d is days[-1]: continue
        else: break
    return cur, best

# ───────────────────────── svg helpers ─────────────────────────
SANSB = SANS
def svg(w, h, body, defs="", gap=14):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h+gap}" viewBox="0 0 {w} {h+gap}" font-family="{MONO}"><defs><linearGradient id="cg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0e0e0e"/><stop offset="1" stop-color="#080808"/></linearGradient>{defs}</defs>{body}</svg>'
def card(x, y, w, h, r=14): return f'<rect x="{x+.5}" y="{y+.5}" width="{w-1}" height="{h-1}" rx="{r}" fill="url(#cg)" stroke="#232323"/>'
def label(x, y, t, right=None):
    o = f'<rect x="{x}" y="{y-10}" width="3" height="13" rx="1.5" fill="#fff"/><text x="{x+14}" y="{y+1}" fill="#9a9a9a" font-size="12" letter-spacing="3.5">{esc(t.upper())}</text>'
    return o
def T(x, y, t, size=14, fill="#fff", weight=400, font=None, anchor="start", ls=0, extra=""):
    f = f' font-family="{font}"' if font else ""
    return f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{weight}"{f} text-anchor="{anchor}" letter-spacing="{ls}"{extra}>{esc(t)}</text>'
def arrow(cx, cy, s=6, col="#fff", sw=1.8):
    return f'<path d="M{cx-s} {cy+s} L{cx+s} {cy-s} M{cx-s*.2} {cy-s} H{cx+s} V{cy+s*.2}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
def chip(x, y, t):
    w = len(t) * 7.4 + 22
    return f'<rect x="{x}" y="{y}" width="{w:.0f}" height="26" rx="13" fill="#101010" stroke="#2a2a2a"/>' + T(x + w / 2, y + 17.5, t, 12, "#c4c4c4", anchor="middle"), w + 8
def save(name, content): open(os.path.join(OUT, name), "w").write(content)

ICONS = {
 "linkedin": '<path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-4 0v7h-4v-7a6 6 0 0 1 6-6zM2 9h4v12H2zM4 2a2 2 0 1 1 0 4 2 2 0 0 1 0-4z"/>',
 "mail": '<path d="M4 4h16a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z"/><path d="M22 6l-10 7L2 6"/>',
 "whatsapp": '<path d="M21 11.5a8.4 8.4 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.4 8.4 0 0 1-3.8-.9L3 21l1.9-5.7a8.4 8.4 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.4 8.4 0 0 1 3.8-.9h.5a8.5 8.5 0 0 1 8 8z"/>',
 "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/>',
 "globe": '<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15 15 0 0 1 0 20M12 2a15 15 0 0 0 0 20"/>',
}
def tile(kind, title, value, w=240, h=124):
    b = card(0, 0, w, h) + f'<g transform="translate(24 22) scale(1.2)" fill="none" stroke="#fff" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{ICONS[kind]}</g>'
    b += arrow(w - 30, 34, 7, "#8a8a8a", 1.8) + T(24, 88, title.upper(), 11.5, "#777", ls=2.8) + T(24, 108, value, 15.5, "#fff", 600, SANS)
    return svg(w, h, b, gap=0)

def specbar(): 
    b = card(0, 0, W, 44, 10) + T(26, 27, "33.6844° N   73.0479° E", 12, "#bdbdbd", ls=1.5) + T(W / 2, 27, "ISLAMABAD  ·  PAKISTAN  ·  UTC+5", 12, "#777", anchor="middle", ls=3)
    b += T(W - 26, 27, "REV " + datetime.date.today().strftime("%Y.%m.%d"), 12, "#bdbdbd", anchor="end", ls=1.5)
    return svg(W, 44, b)

def idcard_and_quote():
    h = 300; b = card(0, 0, 400, h) + label(28, 38, "Developer ID") + T(372, 38, "SH-2026", 11.5, "#666", anchor="end", ls=2)
    b += '<rect x="28" y="64" width="96" height="124" rx="8" fill="#0b0b0b" stroke="#2c2c2c"/>' + T(76, 140, "SH", 40, "#fff", 800, SANS, "middle", -1)
    b += '<path d="M28 82V64H46M106 64H124V82M28 170V188H46M106 188H124V170" fill="none" stroke="#fff" stroke-width="1.5"/>'
    F = [(146, 80, "SURNAME", "Husayn"), (262, 80, "GIVEN NAME", "Samir"), (146, 126, "ROLE", "Software Engineering Student"), (146, 172, "UNIVERSITY", "Air University Islamabad")]
    for x, y, k, v in F: b += T(x, y, k, 10.5, "#6a6a6a", ls=2.5) + T(x, y + 20, v, 15, "#f2f2f2", 600, SANS)
    b += T(28, 214, "STUDIO", 10.5, "#6a6a6a", ls=2.5) + T(28, 234, "Xenos", 15, "#f2f2f2", 600, SANS) + '<line x1="28" x2="372" y1="248" y2="248" stroke="#1d1d1d"/>'
    m1 = "P<PAK<HUSAYN<<SAMIR".ljust(44, "<"); m2 = "SWE<AIRUNI<ISB<XENOS<2026".ljust(44, "<")
    b += T(28, 270, m1, 11.5, "#5c5c5c", ls=.6) + T(28, 288, m2, 11.5, "#5c5c5c", ls=.6)
    x0 = 420; b += card(x0, 0, 580, h)
    b += T(x0 + 36, 104, "# if it doesn't exist yet:", 20, "#7a7a7a") + T(x0 + 32, 186, "sudo build it.", 80, "#fff", 900, SANS, ls=-4)
    b += T(x0 + 36, 236, "WEB  ·  APPS  ·  DESKTOP  ·  LINUX POWER USER", 12, "#9a9a9a", ls=3)
    b += f'<circle cx="{x0+40}" cy="268" r="4" fill="#fff"><animate attributeName="opacity" values="1;.35;1" dur="3s" repeatCount="indefinite"/></circle>' + T(x0 + 54, 272, "OPEN TO REACT AND PYTHON COLLABORATIONS", 11, "#cfcfcf", ls=2.5)
    return svg(W, h, b)

PROJECTS = [
    ("eyespeaks", "EyeSpeaks", "Hands-free computer control with eye tracking, blinks and voice.", ["Python", "OpenCV", "MediaPipe", "PyQt6"]),
    ("appstation", "AppStation", "Preview and test Android APKs on desktop, no Android Studio.", ["Python", "PyQt6", "ADB"]),
    ("campusmind", "CampusMind", "AI study companion that turns material into daily learning.", ["Expo", "TypeScript", "Vercel"]),
    ("pixie", "Pixie", "Lightweight AI desktop companion for macOS and Windows.", ["Electron", "Node.js"]),
    ("studioxenos", "StudioXenos", "Studio website: an immersive, 3D-flavoured experience.", ["Next.js", "Three.js"]),
    ("routesim", "Route Sim", "Road networks, congestion and rerouting on graphs.", ["C++", "Data Structures"]),
]
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
EXTRA = ["React", "React Native", "Tailwind CSS", "Vite", "Express", "Flask", "MongoDB", "MySQL", "Firebase", "TensorFlow", "PyTorch", "NumPy", "Pandas", "Arduino", "Linux", "Kali", "Git"]

def graph():
    h = 560; cx, cy, rx, ry = 500, 232, 300, 140
    b = card(0, 0, W, h) + label(28, 38, "How the work connects") + T(W - 28, 38, "projects · tech", 11.5, "#555", anchor="end", ls=2)
    for k, dash in ((.55, ""), (1.0, ""), (1.42, ' stroke-dasharray="2 7"')): b += f'<ellipse cx="{cx}" cy="{cy}" rx="{rx*k}" ry="{ry*k}" fill="none" stroke="#1b1b1b"{dash}/>'
    pos = []
    for i, p in enumerate(PROJECTS):
        a = math.radians(-90 + 60 * i); pos.append((cx + rx * math.cos(a), cy + ry * math.sin(a), math.cos(a)))
    for i, (x, y, _) in enumerate(pos): b += f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="#3a3a3a"/>'
    for i in range(6):
        for j in range(i + 1, 6):
            sh = [t for t in PROJECTS[i][3] if t in PROJECTS[j][3]]
            if sh:
                (x1, y1, _), (x2, y2, _) = pos[i], pos[j]
                b += f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#8a8a8a" stroke-dasharray="4 5"/>' + T((x1 + x2) / 2 + 10, (y1 + y2) / 2 - 8, " · ".join(sh), 11, "#8a8a8a")
    b += f'<circle cx="{cx}" cy="{cy}" r="42" fill="#0b0b0b" stroke="#fff"/><circle cx="{cx}" cy="{cy}" r="52" fill="none" stroke="#333" stroke-dasharray="3 6"/>' + T(cx, cy + 8, "SH", 24, "#fff", 800, SANS, "middle", -.5)
    for (x, y, c), p in zip(pos, PROJECTS):
        b += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="14" fill="#070707" stroke="#333"/><circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="#fff"/>'
        tags = "  ·  ".join(p[3])
        if abs(c) < .3:
            top = y < cy; ny = y - 34 if top else y + 36
            b += T(x, ny, p[1], 18, "#fff", 700, SANS, "middle") + T(x, ny + 19, tags, 12, "#8a8a8a", anchor="middle")
        else:
            an, dx = ("start", 26) if c > 0 else ("end", -26)
            b += T(x + dx, y - 2, p[1], 18, "#fff", 700, SANS, an) + T(x + dx, y + 18, tags, 12, "#8a8a8a", anchor=an)
    b += T(28, 478, "ALSO USING", 11, "#666", ls=3)
    x, y = 28, 490
    for t in EXTRA:
        c, w = chip(x, y, t)
        if x + w > W - 28: x = 28; y += 34; c, w = chip(x, y, t)
        b += c; x += w
    return svg(W, h, b)

def header(title, right, link=False):
    b = card(0, 0, W, 52, 12) + label(28, 31, title) + T(W - 28 - (20 if link else 0), 31, right.upper(), 11.5, "#8a8a8a" if link else "#555", anchor="end", ls=2.5)
    if link: b += arrow(W - 36, 27, 5, "#8a8a8a", 1.6)
    return svg(W, 52, b, gap=8)

def project(i, p, repo):
    h = 82; b = card(0, 0, W, h, 12) + T(30, 48, f"{i+1:02d}", 13, "#555") + T(76, 38, p[1], 19, "#fff", 700, SANS, ls=-.3) + T(76, 61, p[2], 13.5, "#8f8f8f", font=SANS)
    if repo:
        lang = (repo.get("primaryLanguage") or {}).get("name", "")
        b += T(W - 92, 38, ("★ %d" % repo["stargazerCount"]) + (f"  ·  {lang}" if lang else ""), 12.5, "#bdbdbd", anchor="end") + T(W - 92, 60, "pushed " + ago(repo["pushedAt"]), 12, "#666", anchor="end")
    b += f'<circle cx="{W-48}" cy="{h/2}" r="18" fill="#0c0c0c" stroke="#2c2c2c"/>' + arrow(W - 48, h / 2, 6)
    return svg(W, h, b, gap=8)

def wedge(cx, cy, r0, r1, a0, a1):
    P_ = lambda r, a: (cx + r * math.sin(a), cy - r * math.cos(a))
    p1, p2, p3, p4 = P_(r1, a0), P_(r1, a1), P_(r0, a1), P_(r0, a0)
    return f"M{p1[0]:.1f} {p1[1]:.1f}A{r1} {r1} 0 0 1 {p2[0]:.1f} {p2[1]:.1f}L{p3[0]:.1f} {p3[1]:.1f}A{r0} {r0} 0 0 0 {p4[0]:.1f} {p4[1]:.1f}Z"

SHADES = ["#ffffff", "#cfcfcf", "#a0a0a0", "#747474", "#4f4f4f", "#303030"]
def activity(s, repos):
    days = s["days"][-371:]; first = datetime.date.fromisoformat(days[0]["date"]); pad = (first.weekday() + 1) % 7
    cells = [None] * pad + days; weeks = math.ceil(len(cells) / 7); mx = max([d["contributionCount"] for d in days] + [1])
    cur, best = streaks(s["days"]); h = 424; cx, cy = 215, 238
    shade = lambda n: "#151515" if n == 0 else "#" + "%02x" % int(72 + 183 * min(1, (n / mx) ** .7)) * 3
    b = card(0, 0, W, h) + label(28, 38, "Activity · last 12 months")
    step = 2 * math.pi / weeks
    for i, d in enumerate(cells):
        if d is None: continue
        w, r = divmod(i, 7); r0 = 64 + r * 15
        b += f'<path d="{wedge(cx, cy, r0, r0 + 13, w * step + .01, (w + 1) * step - .012)}" fill="{shade(d["contributionCount"])}"><title>{d["date"]}: {d["contributionCount"]}</title></path>'
    b += T(cx, cy + 4, str(s["total"]), 30, "#fff", 800, SANS, "middle", -1) + T(cx, cy + 24, "COMMITS", 10.5, "#777", anchor="middle", ls=2.5)
    b += ""
    items = [(str(s["nrepos"]), "Public repos"), (str(sum(r["stargazerCount"] for r in repos)), "Stars"), (f"{cur}d", "Current streak"), (f"{best}d", "Longest streak")]
    for i, (n, l) in enumerate(items):
        x = 470 + (i % 2) * 260; y = 126 + (i // 2) * 96
        b += T(x, y + 30, n, 44, "#fff", 800, SANS, ls=-2) + T(x, y + 54, l.upper(), 11, "#777", ls=2.5)
        if i % 2 == 0: b += f'<line x1="{x+232}" x2="{x+232}" y1="{y}" y2="{y+58}" stroke="#1d1d1d"/>'
    b += '<line x1="470" x2="972" y1="314" y2="314" stroke="#161616"/>' + T(470, 342, "LANGUAGES", 11, "#777", ls=3)
    tot = {}
    for r in repos:
        for e in (r.get("languages") or {}).get("edges", []): tot[e["node"]["name"]] = tot.get(e["node"]["name"], 0) + e["size"]
    top = sorted(tot.items(), key=lambda x: -x[1]); S = sum(tot.values()) or 1
    seg = top[:5] + ([("Other", sum(v for _, v in top[5:]))] if len(top) > 5 else []); x = 470; bw = 502
    for i, (n, v) in enumerate(seg):
        w_ = max(6, bw * v / S - 3); b += f'<rect x="{x:.1f}" y="356" width="{w_:.1f}" height="8" rx="4" fill="{SHADES[i]}"/>'; x += w_ + 3
    x = 470
    for i, (n, v) in enumerate(seg):
        lab = f"{n} {round(100*v/S)}%"; b += f'<circle cx="{x+4}" cy="388" r="4" fill="{SHADES[i]}"/>' + T(x + 14, 393, lab, 12, "#bdbdbd"); x += 36 + len(lab) * 7.2
    return svg(W, h, b)

def timeline(repos):
    rows = repos[:5]; h = 84 + len(rows) * 46; b = card(0, 0, W, h) + label(28, 38, "Latest commits")
    b += f'<line x1="46" x2="46" y1="76" y2="{h-40}" stroke="#262626"/>'
    for i, r in enumerate(rows):
        y = 84 + i * 46
        b += f'<circle cx="46" cy="{y}" r="5" fill="{"#fff" if i == 0 else "#070707"}" stroke="{"#fff" if i == 0 else "#555"}"/>'
        b += T(72, y + 5, r["name"], 15, "#fff", 600, SANS) + T(270, y + 5, (r.get("description") or "")[:54], 13, "#8a8a8a", font=SANS)
        lang = (r.get("primaryLanguage") or {}).get("name", "")
        b += T(W - 130, y + 5, lang, 12.5, "#bdbdbd", anchor="end") + T(W - 28, y + 5, ago(r["pushedAt"]), 12.5, "#666", anchor="end")
    return svg(W, h, b)

def contact_card():
    h = 150; b = card(0, 0, W, h) + label(28, 38, "Contact")
    b += T(28, 92, "Have a project in mind?", 34, "#fff", 800, SANS, ls=-1.2) + T(28, 124, "Reach me on any channel below. Islamabad, PKT (UTC+5).", 14, "#8a8a8a", font=SANS)
    return svg(W, h, b)

def footer():
    return svg(W, 44, T(W / 2, 26, f"© {datetime.date.today().year} {P['name']}  ·  generated with Python + GitHub Actions  ·  {datetime.date.today().isoformat()}", 12, "#555", anchor="middle"))

# ───────────────────────── README ─────────────────────────
def build():
    s = fetch(); os.makedirs(OUT, exist_ok=True); repos = s["repos"]
    for f in os.listdir(OUT):
        if f.endswith(".svg"): os.remove(os.path.join(OUT, f))
    save("specbar.svg", specbar()); save("identity.svg", idcard_and_quote()); save("graph.svg", graph()); save("activity.svg", activity(s, repos))
    save("timeline.svg", timeline(repos)); save("contact.svg", contact_card()); save("footer.svg", footer()); save("hd-index.svg", header("Project index", "all repositories", True))
    ph, tel = P["phone"], P["phone"].lstrip("+"); T_ = []
    if P.get("linkedin"): T_.append(("linkedin", "LinkedIn", "Connect", P["linkedin"]))
    if P.get("email"): T_.append(("mail", "Gmail", P["email"], "mailto:" + P["email"]))
    T_ += [("whatsapp", "WhatsApp", P["phone_display"], f"https://wa.me/{tel}"), ("phone", "Call", P["phone_display"], f"tel:{ph}")]
    if not P.get("linkedin") or not P.get("email"): print("!! fill linkedin / email in profile.json")
    tw = f"{99 / len(T_):.1f}%"; trow = ""
    for k, t, v, href in T_:
        save(f"tile-{k}.svg", tile(k, t, v)); trow += f'<a href="{esc(href)}"><img src="assets/tile-{k}.svg" alt="{t}" width="{tw}"></a>'
    rows = ""
    for i, p in enumerate(PROJECTS):
        repo = next((r for r in repos if norm(r["name"]) == p[0]), None) or next((r for r in repos if p[0] in norm(r["name"])), None)
        save(f"project-{p[0]}.svg", project(i, p, repo)); url = repo["url"] if repo else f"https://github.com/{LOGIN}?tab=repositories"
        rows += f'<a href="{url}"><img src="assets/project-{p[0]}.svg" alt="{p[1]}" width="100%"></a>\n<br>\n'
    im = lambda n, alt: f'<img src="assets/{n}" alt="{alt}" width="100%">'
    md = f"""<div align="center">

<img src="assets/hero.webp" alt="{P["name"]} — Software Engineering Student, Islamabad PK" width="100%">

{im("specbar.svg", "33.6844 N 73.0479 E — Islamabad, Pakistan")}

{trow}

<br>

{im("identity.svg", "Developer ID — sudo build it.")}

{im("graph.svg", "How the work connects")}

<a href="https://github.com/{LOGIN}?tab=repositories"><img src="assets/hd-index.svg" alt="Project index" width="100%"></a>
<br>
{rows}
<br>

{im("activity.svg", "Activity")}

{im("timeline.svg", "Latest commits")}

{im("contact.svg", "Contact")}

{trow}

{im("footer.svg", "footer")}

</div>
"""
    open(os.path.join(ROOT, "README.md"), "w").write(md); print("ok", s["nrepos"], "repos")

if __name__ == "__main__": build()
