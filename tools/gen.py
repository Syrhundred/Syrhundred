import math, os
from global_land_mask import globe

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
os.makedirs(OUT, exist_ok=True)

FONT = "'JetBrains Mono','IBM Plex Mono',ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace"
W = 840

THEMES = {
    "dark":  dict(bg="#111111", fg="#e6e6e6", mid="#bdbdbd", dim="#777777", line="#2a2a2a", land="#d9d9d9", sea="#d9d9d9", red="#e5484d", btn="#e6e6e6"),
    "light": dict(bg="#f6f6f4", fg="#141414", mid="#3a3a3a", dim="#8a8a8a", line="#dcdcdc", land="#1a1a1a", sea="#1a1a1a", red="#d93036", btn="#141414"),
}

def svg(w, h, t, body, extra_style=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<style>text{{font-family:{FONT};letter-spacing:1px}}{extra_style}</style>
<rect width="{w}" height="{h}" rx="10" fill="{t['bg']}"/>
{body}
</svg>'''

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

# ---------- header: dotted globe ----------
LON0, LAT0 = 62.0, 22.0
ALMATY = (43.24, 76.89)

def project(lat, lon, cx, cy, R):
    la, lo = math.radians(lat), math.radians(lon - LON0)
    la0 = math.radians(LAT0)
    cosc = math.sin(la0)*math.sin(la) + math.cos(la0)*math.cos(la)*math.cos(lo)
    x = R*math.cos(la)*math.sin(lo)
    y = R*(math.cos(la0)*math.sin(la) - math.sin(la0)*math.cos(la)*math.cos(lo))
    return cx + x, cy - y, cosc

def inverse(px, py, cx, cy, R):
    x, y = (px-cx)/R, -(py-cy)/R
    rho = math.hypot(x, y)
    if rho > 1: return None
    c = math.asin(rho)
    la0 = math.radians(LAT0)
    if rho == 0: return LAT0, LON0, 1.0
    lat = math.asin(math.cos(c)*math.sin(la0) + y*math.sin(c)*math.cos(la0)/rho)
    lon = math.radians(LON0) + math.atan2(x*math.sin(c), rho*math.cos(la0)*math.cos(c) - y*math.sin(la0)*math.sin(c))
    lond = (math.degrees(lon)+540) % 360 - 180
    return math.degrees(lat), lond, math.cos(c)

def header(t, name):
    H = 430
    cx, cy, R, step = W/2, 175, 140, 4.6
    buckets = {}
    step = 5
    y0 = int(cy - R)
    for y in range(y0, int(cy + R) + 1, step):
        for x in range(int(cx - R), int(cx + R) + 1, step):
            r = inverse(x, y, cx, cy, R)
            if not r: continue
            lat, lon, cosc = r
            nx, ny = (x-cx)/R, (y-cy)/R
            nz = math.sqrt(max(0, 1-nx*nx-ny*ny))
            light = max(0.0, (-0.45*nx - 0.35*ny + 0.82*nz))
            if globe.is_land(lat, lon):
                k = ("L", min(5, int(light*6)))
            else:
                k = ("S", min(2, int(light*3)))
            buckets.setdefault(k, []).append(f"M{x} {y}h0")
    paths = []
    for (kind, lv), segs in sorted(buckets.items()):
        if kind == "L":
            l = (lv + 0.5) / 6
            op, w = 0.18 + 0.75*l, 2*(1.05 + 0.55*l)
        else:
            l = (lv + 0.5) / 3
            op, w = 0.05 + 0.06*l, 1.2
        paths.append(f'<path stroke-width="{w:.1f}" opacity="{op:.2f}" d="{"".join(segs)}"/>')
    dots = paths
    ax, ay, _ = project(*ALMATY, cx, cy, R)
    body = f'''<g fill="none" stroke="{t['land']}" stroke-linecap="round">{"".join(dots)}</g>
<g>
  <circle cx="{ax:.1f}" cy="{ay:.1f}" r="3" fill="{t['red']}"/>
  <circle cx="{ax:.1f}" cy="{ay:.1f}" r="3" fill="none" stroke="{t['red']}" stroke-width="1.2">
    <animate attributeName="r" values="3;14" dur="2.2s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0.9;0" dur="2.2s" repeatCount="indefinite"/>
  </circle>
  <polyline points="{ax+5:.1f},{ay-4:.1f} {cx+R-10:.1f},{cy-R+38:.1f} {cx+R+40:.1f},{cy-R+38:.1f}" fill="none" stroke="{t['red']}" stroke-width="0.8" opacity="0.8"/>
  <text x="{cx+R+46:.1f}" y="{cy-R+41:.1f}" font-size="10" fill="{t['red']}">ALMATY, KZ</text>
  <text x="{cx+R+46:.1f}" y="{cy-R+55:.1f}" font-size="9" fill="{t['dim']}">43.24°N 76.89°E</text>
</g>
<text x="{W/2}" y="358" text-anchor="middle" font-size="15" fill="{t['fg']}" letter-spacing="2">SYRKHAN MADIYEV</text>
<text x="{W/2}" y="384" text-anchor="middle" font-size="13" fill="{t['mid']}" letter-spacing="2">FRONTEND DEVELOPER <tspan fill="{t['red']}">▍<animate attributeName="fill-opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1.1s" repeatCount="indefinite"/></tspan></text>
<text x="{W/2}" y="410" text-anchor="middle" font-size="10" fill="{t['dim']}" letter-spacing="1.5">REACT · NEXT.JS · VUE · NUXT · TAURI · RUST</text>'''
    return svg(W, H, t, body)

# ---------- tab bar ----------
TABS = ["WORK EXPERIENCE", "PROJECTS", "ABOUT"]
def tabs(t, active):
    seg = W/3
    parts = []
    for i, name in enumerate(TABS):
        on = name == active
        parts.append(f'<text x="{seg*i+seg/2:.0f}" y="30" text-anchor="middle" font-size="12.5" fill="{t["fg"] if on else t["dim"]}" letter-spacing="1.5">{name}</text>')
        if on:
            parts.append(f'<rect x="{seg*i+20:.0f}" y="46" width="{seg-40:.0f}" height="2" fill="{t["fg"]}"/>')
    parts.append(f'<rect x="20" y="47" width="{W-40}" height="1" fill="{t["line"]}"/>')
    return svg(W, 52, t, "".join(parts))

# ---------- row ----------
def row(t, logo, title, sub, line1, line2, btn="VIEW"):
    H = 104
    body = f'''{logo}
<text x="96" y="28" font-size="13.5" fill="{t['fg']}" letter-spacing="1.5">{esc(title)}</text>
<text x="96" y="47" font-size="10" fill="{t['dim']}">{esc(sub)}</text>
<text x="96" y="68" font-size="12.5" fill="{t['mid']}">{esc(line1)}</text>
<text x="96" y="88" font-size="12.5" fill="{t['mid']}">{esc(line2)}</text>
<rect x="{W-110}" y="33" width="70" height="36" fill="none" stroke="{t['btn']}" stroke-width="1"/>
<text x="{W-75}" y="56" text-anchor="middle" font-size="12" fill="{t['fg']}">{btn}</text>'''
    return svg(W, H, t, body)

def logo_ring(t):
    return '''<rect x="40" y="12" width="40" height="40" rx="8" fill="#c8453f"/>
<circle cx="60" cy="32" r="10" fill="none" stroke="#fff" stroke-width="1.6" opacity="0.9"/>
<circle cx="52" cy="26" r="2" fill="#fff"/>'''

def logo_star(t):
    arms = "".join(f'<rect x="58" y="21" width="4" height="22" rx="2" fill="#f59e0b" transform="rotate({a} 60 32)"/>' for a in (0, 60, 120))
    return f'<rect x="40" y="12" width="40" height="40" rx="8" fill="#fafafa" stroke="#e2e2e2"/>{arms}'

def logo_mono(t, ch, bg, fg):
    return f'''<rect x="40" y="12" width="40" height="40" rx="8" fill="{bg}" stroke="{t['line']}"/>
<text x="60" y="38" text-anchor="middle" font-size="17" font-weight="bold" fill="{fg}" letter-spacing="0">{ch}</text>'''

def logo_feet(t):
    return '''<rect x="40" y="12" width="40" height="40" rx="8" fill="#d9f26b"/>
<ellipse cx="54" cy="36" rx="4" ry="6.5" fill="#4b47c9" transform="rotate(-12 54 36)"/>
<ellipse cx="66" cy="28" rx="4" ry="6.5" fill="#4b47c9" transform="rotate(18 66 28)"/>'''

def logo_book(t):
    return '''<rect x="40" y="12" width="40" height="40" rx="8" fill="#eaf4f3" stroke="#d5e6e4"/>
<path d="M60 24 L48 21 L48 41 L60 44 Z M60 24 L72 21 L72 41 L60 44 Z" fill="none" stroke="#1f9e95" stroke-width="1.6" stroke-linejoin="round"/>'''

def logo_sync(t):
    return '''<rect x="40" y="12" width="40" height="40" rx="8" fill="#ebeafd"/>
<rect x="47" y="19" width="26" height="26" rx="7" fill="#3d5cf5"/>
<rect x="52" y="25" width="12" height="9" rx="2" fill="none" stroke="#fff" stroke-width="1.4"/>
<rect x="56" y="29" width="12" height="9" rx="2" fill="#3d5cf5" stroke="#fff" stroke-width="1.4"/>'''

# ---------- about ----------
ABOUT = [
    ("LOCATION",  "ALMATY, KAZAKHSTAN  (UTC+5)"),
    ("ROLE",      "MIDDLE FRONTEND DEVELOPER @ GLOBERCE CAPITAL"),
    ("BUILDING",  "CARDKIOSK — SELF-SERVICE CARD ISSUANCE TERMINAL"),
    ("FRONTEND",  "REACT · NEXT.JS · VUE · NUXT · TYPESCRIPT · TAILWIND"),
    ("DESKTOP",   "TAURI · RUST"),
    ("MOBILE",    "EXPO · REACT NATIVE · NATIVEWIND"),
    ("BACKEND",   "NESTJS · PRISMA · POSTGRES · SUPABASE"),
    ("TOOLING",   "ZUSTAND · STORYBOOK · VITE · GIT · FIGMA"),
    ("EDUCATION", "SDU — BACHELOR OF INFORMATION SYSTEMS, 2025"),
    ("SPEAKS",    "EN · RU · KK"),
]
def about(t):
    lh = 27
    H = 30 + lh*len(ABOUT) + 10
    parts = []
    for i, (k, v) in enumerate(ABOUT):
        y = 38 + i*lh
        parts.append(f'<text x="40" y="{y}" font-size="11" fill="{t["red"]}">&gt;</text>')
        parts.append(f'<text x="60" y="{y}" font-size="11" fill="{t["dim"]}">{k}</text>')
        parts.append(f'<text x="200" y="{y}" font-size="12.5" fill="{t["fg"] if i < 3 else t["mid"]}">{esc(v)}</text>')
    return svg(W, H, t, "".join(parts))

# ---------- footer ----------
def footer(t):
    body = f'''<text x="{W/2}" y="34" text-anchor="middle" font-size="11" fill="{t['dim']}">FOR ALL INQUIRIES PLEASE EMAIL</text>
<text x="{W/2}" y="58" text-anchor="middle" font-size="14" fill="{t['fg']}" letter-spacing="1.5">MADIEV.INC@GMAIL.COM</text>'''
    return svg(W, 80, t, body)

ROWS = {
    "exp-globerce": (logo_ring, "GLOBERCE CAPITAL", "OUTSOURCING COMPANY FOR FREEDOM BANK", "CARDKIOSK — TAURI, RUST, REACT", "JAN 2026 — PRESENT"),
    "exp-jaryq":    (logo_star, "JARYQ LAB", "OUTSOURCING COMPANY", "NEXT.JS, ZUSTAND, STORYBOOK", "AUG 2025 — JAN 2026"),
    "exp-mindwave": (lambda t: logo_mono(t, "M", "#151515", "#f2f2f2"), "MINDWAVE", "EDUCATIONAL PLATFORM", "NUXT.JS, TYPESCRIPT, TAILWINDCSS", "AUG 2024 — AUG 2025"),
    "proj-ecosystem": (logo_sync, "ECOSYSTEM", "01 — OPEN SOURCE — 2026", "CLIPBOARD + FILE SYNC ACROSS ALL YOUR DEVICES OVER LAN", "RUST CORE · TAURI · EXPO · NOISE XX PAIRING"),
    "proj-seruen":    (logo_feet, "SERUEN", "02 — iOS APP — 2026", "A PRIVATE ACTIVITY CIRCLE: STEPS, STREAKS, CHEERS", "EXPO · SUPABASE · APPLE HEALTH"),
    "proj-edukey":    (logo_book, "EDUKEY", "03 — WEBSITE — 2026", "ONLINE UNT PREP: GRANT CALCULATOR, PRACTICE TEST", "KAZAKH + RUSSIAN"),
}

for name, t in THEMES.items():
    files = {
        f"header-{name}.svg": header(t, name),
        f"tabs-work-{name}.svg": tabs(t, "WORK EXPERIENCE"),
        f"tabs-projects-{name}.svg": tabs(t, "PROJECTS"),
        f"tabs-about-{name}.svg": tabs(t, "ABOUT"),
        f"about-{name}.svg": about(t),
        f"footer-{name}.svg": footer(t),
    }
    for key, (lg, a, b, c, d) in ROWS.items():
        btn = "REPO" if key == "proj-ecosystem" else "VIEW"
        files[f"{key}-{name}.svg"] = row(t, lg(t), a, b, c, d, btn)
    for fn, s in files.items():
        open(os.path.join(OUT, fn), "w").write(s)
print("ok", len(os.listdir(OUT)))
