#!/usr/bin/env python3
"""Draws every static illustration of the profile README into ../assets.

    python3 scripts/build.py
"""
import os

from art import (ORANGE, Canvas, Iso, base_css, city_map, clock_tower, ferry, flag, forest, island, monitor, phone,
                 scanner, slop_cards, tree, waves)

OUT = os.path.join(os.path.dirname(__file__), "..", "assets")

INTRO = ["Computer Programming student in İzmir.", "I build real things with AI coding agents:",
         "Rust tools, an Android app, live web projects."]


def world(c, cx, cy, s):
    """The island that holds one object per project. (cx, cy) is its back corner."""
    size = 440
    iso = Iso(c, cx, cy, s)
    parts = [waves(iso, c, size, z=-58, rings=2, gap=24), '<g class="float">', island(iso, c, size, rocks=False)]
    # painted back to front
    parts.append(clock_tower(iso, c, 22, 22))
    parts.append(tree(iso, c, 108, 26, 50, 0))
    parts.append(monitor(iso, c, 138, 74, 224, 142, 32))
    parts.append(tree(iso, c, 396, 34, 46, 1))
    parts.append(scanner(iso, c, 38, 188, 74, 88))
    parts.append(city_map(iso, c, 196, 192, 116, 88))
    parts.append(phone(iso, c, 340, 222, 82, 150))
    parts.append(tree(iso, c, 18, 318, 40, 2))
    parts.append(slop_cards(iso, c, 108, 334, 56, 74, 12))
    parts.append(flag(iso, c, 392, 388))
    parts.append(tree(iso, c, 40, 396, 34, 0))
    parts.append("</g>")
    return "".join(parts)


def chip(c, x, y, text, size=21):
    w = c.width(text, size, "bold") + 58
    h = size * 2.1
    c.add(f'<rect x="{x}" y="{y}" width="{w:.0f}" height="{h:.0f}" rx="{h / 2:.0f}" fill="{c.t["accent_soft"]}"/>'
          f'<circle cx="{x + 24}" cy="{y + h / 2:.1f}" r="6" fill="{c.t["accent"]}"/>'
          f'<circle class="ping" cx="{x + 24}" cy="{y + h / 2:.1f}" r="6" fill="none" stroke="{c.t["accent"]}" stroke-width="2"/>')
    c.css.append("@keyframes ping{0%{transform:scale(1);opacity:.9}70%,100%{transform:scale(2.3);opacity:0}}"
                 ".ping{transform-box:fill-box;transform-origin:center;animation:ping 2s ease-out infinite}")
    c.label(x + 42, y + h / 2 + size * .36, text, size, "bold", c.t["accent"])


def hero(theme):
    c = Canvas(1200, 690, theme, "Mert Soylu, developer in İzmir looking for a one-month internship. "
                                 "An isometric island built from his projects.")
    base_css(c)
    c.label(14, 118, "~/mertsoylu", 22, "monob", c.t["accent"])
    c.label(8, 236, "Mert", 124, "display", track=-2)
    c.label(8, 354, "Soylu", 124, "display", track=-2)
    end = 8 + c.width("Soylu", 124, "display", -2) + 8
    c.add(f'<rect x="{end:.0f}" y="332" width="22" height="22" rx="4" fill="{c.t["accent"]}"/>')
    for i, line in enumerate(INTRO):
        c.label(14, 416 + i * 36, line, 23, "medium", c.t["sub"])
    chip(c, 14, 522, "Looking for a 1-month internship")
    c.add(world(c, 824, 214, 0.85))
    c.add(ferry(c, "M410 604 Q560 668 720 668", 26))
    return c.render()


def hero_mobile(theme):
    c = Canvas(600, 1000, theme, "Mert Soylu, developer in İzmir looking for a one-month internship.")
    base_css(c)
    c.label(300, 50, "~/mertsoylu", 24, "monob", c.t["accent"], "middle")
    c.label(300, 152, "Mert Soylu", 102, "display", anchor="middle", track=-2)
    for i, line in enumerate(INTRO):
        c.label(300, 208 + i * 38, line, 25, "medium", c.t["sub"], "middle")
    w = c.width("Looking for a 1-month internship", 24, "bold") + 58
    chip(c, round((600 - w) / 2), 316, "Looking for a 1-month internship", 24)
    c.add(world(c, 300, 570, 0.72))
    return c.render()


def card(theme, title, tag, lines, scene, alt):
    c = Canvas(600, 560, theme, alt)
    base_css(c)
    t = c.t
    c.add(f'<rect x="1.5" y="1.5" width="597" height="557" rx="26" fill="{t["card"]}" stroke="{t["card_edge"]}" stroke-width="2"/>')
    c.label(34, 68, title, 40, "display", track=-.5)
    c.label(34, 106, tag, 20, "monob", t["accent"])
    for i, line in enumerate(lines):
        c.label(34, 144 + i * 32, line, 22, "medium", t["sub"])
    c.add(f'<g transform="translate(532 36)"><circle r="0"/><circle cx="14" cy="14" r="20" fill="{t["chip"]}" stroke="{t["card_edge"]}" stroke-width="1.5"/>'
          f'<path d="M8 20L20 8M10 8h10v10" fill="none" stroke="{t["accent"]}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></g>')
    c.add(scene(c))
    return c.render()


def stage(c, size, s, cy, draw):
    iso = Iso(c, 300, cy + 2, s * 1.15)
    return ('<g class="float">' + island(iso, c, size, depth=26, rocks=False) + draw(iso) + "</g>")


CARDS = {
    "noble": dict(
        title="NOBLE", tag="Rust · ratatui · crates.io",
        lines=["A terminal workspace: real shells, git", "projects, sensors and AI quota on one screen."],
        scene=lambda c: stage(c, 210, 1.0, 282, lambda i: tree(i, c, 14, 14, 44, 0) + monitor(i, c, 16, 96, 190, 118, 24)
                              + tree(i, c, 172, 168, 30, 2)),
    ),
    "msscan": dict(
        title="msscan", tag="Rust · web security scanner",
        lines=["Only reports what it can prove: every", "finding ships with evidence and a curl."],
        scene=lambda c: stage(c, 210, 1.0, 278, lambda i: tree(i, c, 16, 22, 36, 1) + scanner(i, c, 68, 68, 84, 98)
                              + tree(i, c, 20, 170, 30, 0)),
    ),
    "walkkittie": dict(
        title="WalkKittie", tag="Kotlin · Compose · Google Play",
        lines=["An Android pet that lives on your steps.", "No ads, no account, no internet access."],
        scene=lambda c: stage(c, 210, 1.0, 278, lambda i: tree(i, c, 22, 24, 48, 0) + tree(i, c, 164, 26, 34, 1)
                              + phone(i, c, 66, 100, 92, 148) + tree(i, c, 24, 168, 30, 2)),
    ),
    "aislopfixer": dict(
        title="aislopfixer", tag="Python · offline · no LLM",
        lines=["Measures how template-like a web design is,", "then rewrites it onto its own design system."],
        scene=lambda c: stage(c, 210, 1.0, 278, lambda i: tree(i, c, 18, 24, 38, 0) + slop_cards(i, c, 10, 90, 54, 78, 13)),
    ),
    "harita": dict(
        title="City Map", tag="Next.js · Supabase · live",
        lines=["A community map of issue reports", "from all 81 provinces of Türkiye."],
        scene=lambda c: stage(c, 210, 1.0, 278, lambda i: tree(i, c, 8, 8, 44, 1) + city_map(i, c, 30, 50, 156, 118)
                              + tree(i, c, 170, 176, 30, 0)),
    ),
    "forest": dict(
        title="cv-orman", tag="TypeScript · Three.js · live",
        lines=["My public repos as a 3D forest: each repo", "is a tree that grows and dries with its commits."],
        scene=lambda c: stage(c, 210, 1.0, 278, lambda i: forest(i, c, 36, 36)),
    ),
}

BUTTONS = {
    "portfolio": ("mertsoylu.dev", "M3 11a8 8 0 1 0 16 0a8 8 0 1 0-16 0M3 11h16M11 3c-5 5-5 11 0 16M11 3c5 5 5 11 0 16"),
    "linkedin": ("LinkedIn", "M4 3h14v16H4ZM8 10v5M8 7v.1M11.5 15v-5M11.5 12c1-3 4-2.5 4 0v3"),
    "email": ("Email", "M3 5h16v12H3ZM3 6l8 6 8-6"),
    "instagram": ("Instagram", "M7 3h8a4 4 0 0 1 4 4v8a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4V7a4 4 0 0 1 4-4ZM7.5 11a3.5 3.5 0 1 0 7 0a3.5 3.5 0 1 0-7 0M15.5 6.5v.1"),
}


def button(theme, label, icon):
    probe = Canvas(1, 1, theme, label)
    w = round(probe.width(label, 17, "bold") + 66)
    c = Canvas(w, 44, theme, label)
    c.add(f'<rect x="1" y="1" width="{w - 2}" height="42" rx="21" fill="{c.t["chip"]}" stroke="{c.t["card_edge"]}" stroke-width="1.5"/>'
          f'<path transform="translate(18 11)" d="{icon}" fill="none" stroke="{ORANGE}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')
    c.label(48, 28, label, 17, "bold")
    return c.render()


def write(name, svg):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"{name:32s}{len(svg) / 1024:7.1f} KB")


def main():
    os.makedirs(OUT, exist_ok=True)
    for theme in ("light", "dark"):
        write(f"hero-{theme}.svg", hero(theme))
        write(f"hero-mobile-{theme}.svg", hero_mobile(theme))
        for key, spec in CARDS.items():
            alt = f"{spec['title']}: {' '.join(spec['lines'])}"
            write(f"card-{key}-{theme}.svg", card(theme, alt=alt, **spec))
        for key, (label, icon) in BUTTONS.items():
            write(f"btn-{key}-{theme}.svg", button(theme, label, icon))


if __name__ == "__main__":
    main()
