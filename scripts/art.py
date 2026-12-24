"""Tiny isometric SVG toolkit used to draw the profile README.

No dependencies: text is turned into paths from glyphs.json, so every visitor
sees the same typography (GitHub cannot load web fonts inside an <img> SVG).
"""
import json
import math
import os

C30 = math.cos(math.radians(30))
S30 = 0.5
_FONTS = json.load(open(os.path.join(os.path.dirname(__file__), "glyphs.json"), encoding="utf-8"))

THEMES = {
    "light": dict(
        ink="#1C1917", sub="#57534E", muted="#8A837B", accent="#C2470A", accent_soft="#FBE6D8",
        card="#FBF9F5", card_edge="#E6DFD3", chip="#FFFFFF",
        top="#EFE7D8", left="#D8CCB7", right="#C4B59C", rock_l="#B3A189", rock_r="#9D8B73",
        grass="#E4DAC6", water="#7FB3C2", water_fill="#DCEEF2",
        stone_t="#FFFDF8", stone_l="#E9E1D2", stone_r="#D3C8B4",
        dev_t="#4A443E", dev_l="#35302B", dev_r="#26221E", screen="#15130F",
        slab_t="#D9D6D1", slab_l="#BEBAB3", slab_r="#A8A39B",
        shadow="#000000", shadow_o="0.10", boat="#FFFFFF",
        levels=["#E9E2D4", "#F6C7A2", "#EF9A63", "#DD6B2A", "#A9420C"],
    ),
    "dark": dict(
        ink="#F5F1EA", sub="#B6AFA6", muted="#847E76", accent="#FB8A3C", accent_soft="#3A2416",
        card="#11151C", card_edge="#2A303B", chip="#1A2029",
        top="#2A2F39", left="#1F232C", right="#191C24", rock_l="#15181F", rock_r="#111319",
        grass="#323844", water="#2F6F86", water_fill="#0F2430",
        stone_t="#E9E2D6", stone_l="#BDB5A7", stone_r="#9C9486",
        dev_t="#5A6070", dev_l="#424856", dev_r="#333845", screen="#0B0D11",
        slab_t="#59606D", slab_l="#444A55", slab_r="#363B45",
        shadow="#000000", shadow_o="0.35", boat="#E9E2D6",
        levels=["#1C212B", "#5A2E14", "#94430F", "#D9631B", "#FFA05A"],
    ),
}

AMBER, GREEN, RED, BLUE, ORANGE = "#F5A524", "#5BC27A", "#F0605A", "#5AA9E6", "#F26B21"


def n(v):
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


class Canvas:
    def __init__(self, w, h, theme, title):
        self.w, self.h, self.t, self.title = w, h, THEMES[theme], title
        self.body, self.defs, self.css = [], {}, []

    def add(self, s):
        self.body.append(s)

    # ---------- text ----------
    def width(self, s, size, font="medium", track=0):
        f = _FONTS[font]
        adv = sum(f["g"].get(c, f["g"][" "])[0] for c in s)
        return adv * size / f["upm"] + track * max(len(s) - 1, 0)

    def text(self, x, y, s, size, font="medium", fill=None, anchor="start", track=0, attrs=""):
        """Return SVG for a line of text with its baseline at (x, y)."""
        f = _FONTS[font]
        fill = fill or self.t["ink"]
        if anchor != "start":
            w = self.width(s, size, font, track)
            x -= w if anchor == "end" else w / 2
        k = size / f["upm"]
        out, pen = [], 0.0
        for c in s:
            ch = c if c in f["g"] else " "
            adv, d = f["g"][ch]
            if d:
                gid = f"{font[0]}{font[-1]}{ord(ch):x}"
                self.defs[gid] = f'<path id="{gid}" d="{d}"/>'
                out.append(f'<use href="#{gid}" x="{round(pen)}"/>')
            pen += adv + track / k
        return (f'<g fill="{fill}" transform="translate({n(x)} {n(y)}) scale({k:.5f} {-k:.5f})" {attrs}>'
                + "".join(out) + "</g>")

    def label(self, *a, **kw):
        self.add(self.text(*a, **kw))

    def render(self):
        css = "".join(self.css) + "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
                f'width="{self.w}" height="{self.h}" role="img" aria-label="{esc(self.title)}">'
                f"<title>{esc(self.title)}</title><style>{css}</style>"
                f'<defs>{"".join(self.defs.values())}</defs>{"".join(self.body)}</svg>\n')


class Iso:
    """Isometric projection: +x runs down-right, +y down-left, +z up."""

    def __init__(self, c, ox, oy, s=1.0):
        self.c, self.ox, self.oy, self.s = c, ox, oy, s

    def p(self, x, y, z=0):
        return (self.ox + (x - y) * C30 * self.s, self.oy + ((x + y) * S30 - z) * self.s)

    def pts(self, coords):
        return " ".join(f"{n(a)},{n(b)}" for a, b in (self.p(*q) for q in coords))

    def poly(self, coords, fill, extra=""):
        return f'<polygon points="{self.pts(coords)}" fill="{fill}" {extra}/>'

    def box(self, x, y, z, w, d, h, top, left, right, extra=""):
        x2, y2, z2 = x + w, y + d, z + h
        return (f"<g {extra}>"
                + self.poly([(x, y2, z), (x2, y2, z), (x2, y2, z2), (x, y2, z2)], left)
                + self.poly([(x2, y, z), (x2, y2, z), (x2, y2, z2), (x2, y, z2)], right)
                + self.poly([(x, y, z2), (x2, y, z2), (x2, y2, z2), (x, y2, z2)], top)
                + "</g>")

    # Local 2D planes, so flat drawings (text, screens) sit on a face.
    def face_left(self, x, y, z):
        """Plane facing +y. u runs along +x, v runs down."""
        sx, sy = self.p(x, y, z)
        s = self.s
        return f"matrix({C30 * s:.4f} {S30 * s:.4f} 0 {s:.4f} {n(sx)} {n(sy)})"

    def face_right(self, x, y, z):
        """Plane facing +x. u runs along -y, v runs down."""
        sx, sy = self.p(x, y, z)
        s = self.s
        return f"matrix({C30 * s:.4f} {-S30 * s:.4f} 0 {s:.4f} {n(sx)} {n(sy)})"

    def face_top(self, x, y, z):
        """Ground plane. u runs along +x, v along +y."""
        sx, sy = self.p(x, y, z)
        s = self.s
        return f"matrix({C30 * s:.4f} {S30 * s:.4f} {-C30 * s:.4f} {S30 * s:.4f} {n(sx)} {n(sy)})"


# ---------------------------------------------------------------- scenery ----

def base_css(c):
    c.css.append(
        "@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-7px)}}"
        ".float{animation:float 7s ease-in-out infinite}"
        "@keyframes hop{0%,70%,100%{transform:translateY(0)}78%{transform:translateY(-12px)}86%{transform:translateY(0)}92%{transform:translateY(-4px)}}"
        ".hop{animation:hop 2.6s ease-in-out infinite}"
        "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}.blink{animation:blink 1.1s steps(1) infinite}"
        "@keyframes type{0%{transform:scaleX(0)}18%,88%{transform:scaleX(1)}96%,100%{transform:scaleX(0)}}"
        ".type{transform-box:fill-box;transform-origin:left center;animation:type 9s steps(14) infinite both}"
        "@keyframes bar{0%,100%{transform:scaleY(.35)}50%{transform:scaleY(1)}}"
        ".bar{transform-box:fill-box;transform-origin:bottom;animation:bar 2.4s ease-in-out infinite}"
        "@keyframes scan{0%,100%{transform:translateY(0)}50%{transform:translateY(-var(--d))}}"
        "@keyframes pop{0%,35%{opacity:0;transform:translateY(8px)}45%,92%{opacity:1;transform:translateY(0)}100%{opacity:0}}"
        ".pop{animation:pop 6s ease-out infinite both}"
        "@keyframes drop{0%{opacity:0;transform:translateY(-40px)}12%{opacity:1;transform:translateY(0)}16%{transform:translateY(-6px)}20%,88%{opacity:1;transform:translateY(0)}100%{opacity:0;transform:translateY(0)}}"
        ".drop{animation:drop 7s ease-in infinite both}"
        "@keyframes flag{0%,100%{transform:skewY(0)}50%{transform:skewY(5deg)}}"
        ".flag{transform-box:fill-box;transform-origin:left center;animation:flag 2.8s ease-in-out infinite}"
        "@keyframes tide{to{stroke-dashoffset:-200}}.tide{animation:tide 14s linear infinite}"
        "@keyframes restyle{0%,30%{opacity:0;transform:translateY(0)}45%,90%{opacity:1;transform:translateY(var(--lift))}100%{opacity:0;transform:translateY(0)}}"
        ".restyle{animation:restyle 8s ease-in-out infinite both}"
    )


def island(iso, c, size, depth=46, rocks=True):
    t = c.t
    s = [iso.box(0, 0, -depth, size, size, depth, t["top"], t["left"], t["right"])]
    if rocks:
        a, b = size * 0.12, size * 0.30
        s.insert(0, iso.box(b, b, -depth - 58, size - 2 * b, size - 2 * b, 20, t["rock_r"], t["rock_l"], t["rock_r"]))
        s.insert(1, iso.box(a, a, -depth - 34, size - 2 * a, size - 2 * a, 34, t["rock_r"], t["rock_l"], t["rock_r"]))
    # paving lines
    for i in range(1, 5):
        q = size * i / 5
        for a_, b_ in (((q, 0), (q, size)), ((0, q), (size, q))):
            (x1, y1), (x2, y2) = iso.p(*a_), iso.p(*b_)
            s.append(f'<path d="M{n(x1)} {n(y1)}L{n(x2)} {n(y2)}" stroke="{t["grass"]}" stroke-width="1.5"/>')
    return "".join(s)


def waves(iso, c, size, z=-92, rings=3, gap=34):
    out = []
    for i in range(rings):
        g = gap * (i + 1)
        pts = iso.pts([(-g, -g, z), (size + g, -g, z), (size + g, size + g, z), (-g, size + g, z)])
        out.append(f'<polygon class="tide" points="{pts}" fill="none" stroke="{c.t["water"]}" '
                   f'stroke-width="2.4" stroke-linecap="round" stroke-dasharray="{26 - i * 6} {34 + i * 8} {8} {32}" '
                   f'opacity="{0.75 - i * 0.2:.2f}" style="animation-duration:{14 + i * 5}s"/>')
    return "".join(out)


def shadow(iso, c, x, y, w, d, grow=10):
    return iso.poly([(x + grow, y + grow), (x + w + grow, y + grow), (x + w + grow, y + d + grow), (x + grow, y + d + grow)],
                    c.t["shadow"], f'opacity="{c.t["shadow_o"]}"')


# ---------------------------------------------------------------- objects ----

def clock_tower(iso, c, x, y):
    """A small nod to the İzmir clock tower."""
    t = c.t
    s = [shadow(iso, c, x, y, 58, 58)]
    s.append(iso.box(x, y, 0, 58, 58, 16, t["stone_t"], t["stone_l"], t["stone_r"]))
    s.append(iso.box(x + 10, y + 10, 16, 38, 38, 96, t["stone_t"], t["stone_l"], t["stone_r"]))
    s.append(iso.box(x + 6, y + 6, 112, 46, 46, 8, t["stone_t"], t["stone_l"], t["stone_r"]))
    s.append(iso.box(x + 13, y + 13, 120, 32, 32, 40, t["stone_t"], t["stone_l"], t["stone_r"]))
    for m in (iso.face_left(x + 29, y + 45, 141), iso.face_right(x + 45, y + 29, 141)):
        s.append(f'<g transform="{m}"><circle r="12" fill="#FFFDF8" stroke="{ORANGE}" stroke-width="3"/>'
                 f'<path d="M0 0V-7M0 0L5 3" stroke="#1C1917" stroke-width="2" fill="none" stroke-linecap="round"/></g>')
    for m in (iso.face_left(x + 29, y + 48, 66), iso.face_right(x + 48, y + 29, 66)):
        s.append(f'<g transform="{m}"><path d="M-7 14V-4a7 7 0 0 1 14 0V14Z" fill="{t["right"]}"/></g>')
    apex = (x + 29, y + 29, 196)
    a, b, d = (x + 9, y + 49, 160), (x + 49, y + 49, 160), (x + 49, y + 9, 160)
    s.append(iso.poly([a, b, apex], ORANGE))
    s.append(iso.poly([b, d, apex], "#C2470A"))
    return "".join(s)


def monitor(iso, c, x, y, w=200, h=128, lift=30):
    """NOBLE: a terminal workspace with typing panes and sensor bars."""
    t = c.t
    s = [shadow(iso, c, x + w * .3, y - 14, w * .4, 40)]
    s.append(iso.box(x + w / 2 - 34, y - 14, 0, 68, 40, 5, t["dev_t"], t["dev_l"], t["dev_r"]))
    s.append(iso.box(x + w / 2 - 9, y, 5, 18, 8, lift, t["dev_t"], t["dev_l"], t["dev_r"]))
    s.append(iso.box(x, y, lift, w, 13, h, t["dev_t"], t["dev_l"], t["dev_r"]))
    m = iso.face_left(x + 7, y + 13, lift + h - 7)
    sw, sh = w - 14, h - 14
    g = [f'<g transform="{m}"><rect width="{sw}" height="{sh}" rx="3" fill="#15130F"/>',
         f'<rect x="6" y="6" width="34" height="9" rx="2" fill="{AMBER}"/>',
         c.text(9.5, 13, "NOBLE", 7.5, "monob", "#15130F"),
         f'<rect x="46" y="9" width="20" height="3" fill="#6B645A"/><rect x="72" y="9" width="20" height="3" fill="#6B645A"/>']
    split = sw * 0.60
    g.append(f'<rect x="6" y="20" width="{n(split - 6)}" height="{n(sh - 26)}" rx="3" fill="none" stroke="#4A4238"/>')
    g.append(f'<rect x="{n(split + 4)}" y="20" width="{n(sw - split - 10)}" height="{n(sh - 26)}" rx="3" fill="none" stroke="#4A4238"/>')
    rows = [(AMBER, .80), ("#8E877C", .55), (GREEN, .68), ("#8E877C", .86), ("#8E877C", .42), (BLUE, .62), ("#8E877C", .74)]
    step = (sh - 40) / len(rows)
    for i, (col, frac) in enumerate(rows):
        g.append(f'<rect class="type" x="13" y="{n(27 + i * step)}" width="{n((split - 24) * frac)}" height="4" rx="2" '
                 f'fill="{col}" style="animation-delay:{i * .45:.2f}s"/>')
    g.append(f'<rect class="blink" x="13" y="{n(sh - 16)}" width="6" height="8" fill="{AMBER}"/>')
    rx, rw = split + 11, sw - split - 24
    for i, (col, frac) in enumerate(((ORANGE, .72), (GREEN, .42))):
        g.append(f'<rect x="{n(rx)}" y="{28 + i * 11}" width="{n(rw)}" height="4" rx="2" fill="#342F28"/>'
                 f'<rect x="{n(rx)}" y="{28 + i * 11}" width="{n(rw * frac)}" height="4" rx="2" fill="{col}"/>')
    bars = 9
    bw = rw / bars
    base = sh - 13
    for i in range(bars):
        hh = 14 + (i * 37) % 30
        g.append(f'<rect class="bar" x="{n(rx + i * bw)}" y="{n(base - hh)}" width="{n(bw - 2)}" height="{hh}" '
                 f'fill="{AMBER}" opacity=".85" style="animation-delay:-{(i * 7 % 10) / 4:.2f}s"/>')
    g.append("</g>")
    return "".join(s) + "".join(g)


CAT = [
    "..o.....o..",
    ".ooo...ooo.",
    ".ooooooooo.",
    ".okoooooko.",
    ".ooowpwooo.",
    "..ooooooo..",
    "...ooooo...",
    "..oowwwoo.o",
    "..oowwwooo.",
    "..ww...ww..",
]


def cat(px, col="#F59E42"):
    cols = {"o": col, "k": "#1C1917", "w": "#FFF7ED", "p": "#F472B6"}
    return "".join(f'<rect x="{i * px}" y="{j * px}" width="{px + .3}" height="{px + .3}" fill="{cols[ch]}"/>'
                   for j, row in enumerate(CAT) for i, ch in enumerate(row) if ch in cols)


def phone(iso, c, x, y, w=76, h=140):
    """WalkKittie: a pixel cat that lives on your steps."""
    t = c.t
    s = [shadow(iso, c, x, y, w, 14, 14), iso.box(x, y, 0, w, 14, h, t["dev_t"], t["dev_l"], t["dev_r"])]
    m = iso.face_left(x + 5, y + 14, h - 6)
    sw, sh = w - 10, h - 12
    px = (sw - 14) / 11
    g = [f'<g transform="{m}"><rect width="{sw}" height="{sh}" rx="6" fill="#2A2142"/>',
         f'<rect x="{n(sw / 2 - 10)}" y="4" width="20" height="4" rx="2" fill="#0B0912"/>',
         c.text(sw / 2, 24, "7 482", sw * .17, "monob", "#FFF7ED", "middle"),
         c.text(sw / 2, 34, "steps", sw * .10, "mono", "#B9AEDB", "middle"),
         f'<g transform="translate(7 {n(sh * .40)})"><g class="hop">{cat(px)}</g></g>',
         f'<rect x="8" y="{n(sh - 18)}" width="{sw - 16}" height="6" rx="3" fill="#453A66"/>',
         f'<rect class="type" x="8" y="{n(sh - 18)}" width="{n((sw - 16) * .75)}" height="6" rx="3" fill="{GREEN}"/>',
         "</g>"]
    return "".join(s) + "".join(g)


def scanner(iso, c, x, y, size=70, h=84):
    """msscan: a target under a scan plane; only proven findings get a tick."""
    t = c.t
    s = [shadow(iso, c, x, y, size, size)]
    s.append(iso.box(x, y, 0, size, size, h, t["dev_t"], t["dev_l"], t["dev_r"]))
    for k in range(3):
        zz = h - 18 - k * 24
        m = iso.face_left(x + 8, y + size, zz + 8)
        col = [GREEN, RED, GREEN][k]
        s.append(f'<g transform="{m}"><rect width="{size - 16}" height="13" rx="2" fill="#14161B"/>'
                 f'<circle cx="8" cy="6.5" r="3" fill="{col}"/><rect x="17" y="5" width="{size - 40}" height="3" fill="#6B7280"/></g>')
    pad = 12
    plane = [(x - pad, y - pad, 8), (x + size + pad, y - pad, 8), (x + size + pad, y + size + pad, 8), (x - pad, y + size + pad, 8)]
    s.append(f'<g class="scanline" style="--d:{n((h + 4) * iso.s)}px">'
             + iso.poly(plane, GREEN, 'fill-opacity=".16" stroke="#5BC27A" stroke-width="2.2"') + "</g>")
    # scan keyframes need the travel distance baked in, so declare per object
    name = f"scan{int(x)}{int(y)}{int(h)}"
    c.css.append(f"@keyframes {name}{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY({n(-(h + 4) * iso.s)}px)}}}}")
    s[-1] = s[-1].replace('class="scanline"', f'style="animation:{name} 3.6s ease-in-out infinite"').replace(f' style="--d:{n((h + 4) * iso.s)}px"', "")
    fx, fy = iso.p(x + size + 4, y + size / 2, h + 34)
    s.append(f'<g transform="translate({n(fx)} {n(fy)})"><g class="pop">'
             f'<rect x="-6" y="-15" width="96" height="27" rx="13.5" fill="{t["chip"]}" stroke="{GREEN}" stroke-width="1.6"/>'
             f'<path d="M5 -2l5 5 8-9" fill="none" stroke="{GREEN}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
             + c.text(25, 3, "proven", 13, "monob", t["ink"]) + "</g></g>")
    return "".join(s)


def slop_cards(iso, c, x, y, w=54, d=72, gap=12):
    """aislopfixer: three identical template cards become three decisions."""
    t = c.t
    s = []
    styles = [(ORANGE, "#C2470A", "#9A3608", 30), ("#3B8C7E", "#2E6F64", "#23564E", 14), ("#4F5DAA", "#404B8C", "#323B6E", 48)]
    for i, (top, left, right, lift) in enumerate(styles):
        cx = x + i * (w + gap)
        s.append(shadow(iso, c, cx, y, w, d, 6))
        plain = [iso.box(cx, y, 0, w, d, 8, t["slab_t"], t["slab_l"], t["slab_r"])]
        m = iso.face_top(cx, y, 8)
        plain.append(f'<g transform="{m}" fill="{t["slab_r"]}"><rect x="12" y="12" width="{w - 24}" height="6" rx="3"/>'
                     f'<rect x="8" y="26" width="{w - 16}" height="4" rx="2"/><rect x="14" y="36" width="{w - 28}" height="4" rx="2"/>'
                     f'<rect x="16" y="{d - 18}" width="{w - 32}" height="9" rx="4.5"/></g>')
        s.append("".join(plain))
        new = [iso.box(cx, y, 0, w, d, 8, top, left, right)]
        marks = [
            f'<rect x="8" y="9" width="{w - 16}" height="24" rx="2"/><rect x="8" y="40" width="{w - 24}" height="5"/><rect x="8" y="50" width="{w - 34}" height="5"/>',
            f'<circle cx="{w / 2}" cy="26" r="15"/><rect x="8" y="50" width="{w - 16}" height="4"/><rect x="8" y="59" width="{w - 26}" height="4"/>',
            f'<rect x="8" y="9" width="6" height="{d - 18}"/><rect x="20" y="12" width="{w - 28}" height="10"/><rect x="20" y="30" width="{w - 32}" height="4"/><rect x="20" y="39" width="{w - 36}" height="4"/>',
        ][i]
        new.append(f'<g transform="{m}" fill="#FFF7ED">{marks}</g>')
        s.append(f'<g class="restyle" style="--lift:-{n(lift * iso.s)}px;animation-delay:{i * .35:.2f}s">' + "".join(new) + "</g>")
    return "".join(s)


def city_map(iso, c, x, y, w=110, d=84):
    """Biz city map: reports dropping onto a map."""
    t = c.t
    s = [shadow(iso, c, x, y, w, d, 6), iso.box(x, y, 0, w, d, 10, t["stone_t"], t["stone_l"], t["stone_r"])]
    m = iso.face_top(x, y, 10)
    land = [(8, 30), (20, 16), (38, 22), (58, 12), (80, 20), (101, 16), (104, 40), (96, 62), (74, 58), (60, 70), (40, 62), (26, 68), (10, 54)]
    pts = " ".join(f"{n(px * w / 110)},{n(py * d / 84)}" for px, py in land)
    s.append(f'<g transform="{m}"><rect x="3" y="3" width="{w - 6}" height="{d - 6}" fill="{t["water_fill"]}"/>'
             f'<polygon points="{pts}" fill="{t["top"]}" stroke="{t["water"]}" stroke-width="1.5"/>'
             f'<path d="M{n(w * .2)} {n(d * .3)}L{n(w * .45)} {n(d * .55)}L{n(w * .75)} {n(d * .4)}" fill="none" stroke="{t["muted"]}" stroke-dasharray="3 4"/></g>')
    for i, (fx, fy, col) in enumerate(((.24, .34, RED), (.52, .62, AMBER), (.78, .38, BLUE))):
        px, py = iso.p(x + w * fx, y + d * fy, 10)
        k = iso.s
        s.append(f'<g transform="translate({n(px)} {n(py)}) scale({n(k)})"><ellipse rx="7" ry="3.5" fill="#000" opacity=".2"/>'
                 f'<g class="drop" style="animation-delay:{i * .9:.1f}s"><path d="M0 0C-4 -9-11 -15-11 -23a11 11 0 1 1 22 0C11 -15 4 -9 0 0Z" fill="{col}"/>'
                 f'<circle cy="-23" r="4" fill="#fff"/></g></g>')
    return "".join(s)


def tree(iso, c, x, y, h=44, shade=0):
    cols = [("#5FAF6E", "#478A55", "#366B42"), ("#86B85A", "#6A9444", "#527433"), ("#E58A45", "#C26C2C", "#9B5320")][shade]
    s = [shadow(iso, c, x - 4, y - 4, 26, 26, 4), iso.box(x + 6, y + 6, 0, 8, 8, h * .35, "#8B6B4A", "#77593C", "#61482F")]
    s.append(iso.box(x, y, h * .35, 20, 20, h * .4, *cols))
    s.append(iso.box(x + 4, y + 4, h * .75, 12, 12, h * .3, *cols))
    return "".join(s)


def flag(iso, c, x, y, lines=("open to", "intern"), h=96):
    px, py = iso.p(x, y, 0)
    k = iso.s
    w = max(c.width(s, 15, "bold") for s in lines) + 22
    s = [f'<g transform="translate({n(px)} {n(py)}) scale({n(k)})">',
         '<ellipse rx="11" ry="5" fill="#000" opacity=".18"/>',
         f'<rect x="-2" y="{-h}" width="4" height="{h}" rx="2" fill="{c.t["muted"]}"/>',
         f'<circle cy="{-h}" r="5" fill="{ORANGE}"/>',
         f'<g class="flag"><path d="M2 {-h + 3}H{n(w)}L{n(w - 10)} {-h + 23}L{n(w)} {-h + 43}H2Z" fill="{ORANGE}"/>',
         c.text(9, -h + 20, lines[0], 15, "bold", "#FFF7ED"),
         c.text(9, -h + 37, lines[1], 15, "bold", "#FFF7ED"),
         "</g></g>"]
    return "".join(s)


def forest(iso, c, x, y):
    spots = [(0, 0, 66, 0), (52, -6, 46, 1), (104, 4, 56, 0), (6, 50, 40, 2), (56, 46, 74, 0), (108, 56, 44, 1),
             (-2, 104, 52, 1), (50, 102, 42, 0), (102, 108, 62, 2)]
    out = []
    for i, (dx, dy, h, sh) in enumerate(sorted(spots, key=lambda s: s[0] + s[1])):
        out.append(f'<g class="sway" style="animation-delay:-{i * .6:.1f}s">' + tree(iso, c, x + dx, y + dy, h, sh) + "</g>")
    c.css.append("@keyframes sway{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}.sway{animation:sway 4.8s ease-in-out infinite}")
    return "".join(out)


def ferry(c, path, dur=34):
    """A little İzmir ferry following a screen-space path."""
    t = c.t
    boat = (f'<path d="M-30 0L30 0L20 13H-22Z" fill="{t["boat"]}" stroke="{t["muted"]}" stroke-width="1"/>'
            f'<rect x="-30" y="0" width="60" height="4" fill="{ORANGE}"/>'
            f'<rect x="-17" y="-12" width="32" height="12" rx="2" fill="{t["boat"]}" stroke="{t["muted"]}" stroke-width="1"/>'
            + "".join(f'<rect x="{-13 + i * 7}" y="-9" width="4" height="5" fill="{BLUE}"/>' for i in range(4))
            + f'<rect x="-2" y="-22" width="8" height="10" fill="{ORANGE}"/>')
    return (f'<g><animateMotion dur="{dur}s" repeatCount="indefinite" path="{path}" keyPoints="0;1;0" keyTimes="0;0.5;1" calcMode="linear"/>'
            f"<g>{boat}</g></g>")
