#!/usr/bin/env python3
"""
render.py — Draw the competition entry for news-image-20261126.
Generates a 1024x1024 PNG newspaper front page summarizing Thursday 26 November 2026 world news.
Run locally with PIL to produce /tmp/entry-candidate.png, then embed into main.py.
"""

from PIL import Image, ImageDraw, ImageFont
import os

# ─── Constants ──────────────────────────────────────────────────────────────
W, H = 1024, 1024
BG = "#faf8f0"          # newsprint off-white
INK = "#1a1a1a"         # near-black
RED = "#c00000"         # accent red
BLUE = "#003366"        # accent blue
GREY = "#666666"        # secondary text
LIGHT_GREY = "#e8e4d8"  # box backgrounds
LINE = "#cccccc"        # hairlines

# Fonts
FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
F_REG = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans.ttf"), 1)
F_BOLD = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf"), 1)
F_MONO = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSansMono.ttf"), 1)
F_MONO_B = ImageFont.truetype(os.path.join(FONT_DIR, "DejaVuSansMono-Bold.ttf"), 1)

def font(name, size):
    """Return a font variant at given size."""
    base = {"reg": F_REG, "bold": F_BOLD, "mono": F_MONO, "monob": F_MONO_B}[name]
    return base.font_variant(size=size)

# ─── Helpers ────────────────────────────────────────────────────────────────

def measure_text(draw, text, fnt):
    """Return (width, height) of text in pixels."""
    bbox = draw.textbbox((0, 0), text, font=fnt)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]

def wrap_text(draw, text, fnt, max_w):
    """Wrap text into lines that fit max_w. Returns list of lines."""
    words = text.split()
    lines = []
    cur = []
    for w in words:
        test = " ".join(cur + [w])
        if measure_text(draw, test, fnt)[0] <= max_w:
            cur.append(w)
        else:
            if cur:
                lines.append(" ".join(cur))
            cur = [w]
    if cur:
        lines.append(" ".join(cur))
    return lines

def draw_text_box(draw, x, y, w, h, lines, fnt, color=INK, align="left", line_spacing=1.2, max_lines=None):
    """Draw wrapped lines into a box. Returns number of lines drawn."""
    lh = int(fnt.size * line_spacing)
    start_y = y
    drawn = 0
    for line in lines:
        if max_lines is not None and drawn >= max_lines:
            break
        tw, th = measure_text(draw, line, fnt)
        if align == "center":
            tx = x + (w - tw) // 2
        elif align == "right":
            tx = x + w - tw
        else:
            tx = x
        if tx + tw > x + w:
            break
        draw.text((tx, start_y), line, font=fnt, fill=color)
        start_y += lh
        drawn += 1
    return drawn

def draw_card_box(draw, x, y, w, h, bg=LIGHT_GREY, border=LINE):
    """Draw a card background with subtle border."""
    draw.rectangle([x, y, x+w, y+h], fill=bg, outline=border, width=1)

def draw_horizontal_line(draw, x, y, w, color=LINE, width=1):
    draw.line([x, y, x+w, y], fill=color, width=width)

def draw_vertical_line(draw, x, y, h, color=LINE, width=1):
    draw.line([x, y, x, y+h], fill=color, width=width)

# ─── Drawing primitives (scenes) ────────────────────────────────────────────

def draw_market_chart(draw, x, y, w, h):
    """Draw a falling market chart."""
    margin = 8
    cx, cy = x + margin, y + margin
    cw, ch = w - 2*margin, h - 2*margin
    # Axes
    draw.line([cx, cy+ch, cx, cy], fill=INK, width=1)
    draw.line([cx, cy+ch, cx+cw, cy+ch], fill=INK, width=1)
    # Falling line (markets fell Thursday)
    import random
    random.seed(42)
    points = []
    for i in range(20):
        px = cx + int(i * cw / 19)
        py = cy + 5 + int((i * 0.9 + random.random() * 4) * ch / 28)
        py = max(cy + 5, min(cy + ch - 5, py))
        points.append((px, py))
    for i in range(len(points)-1):
        draw.line([points[i], points[i+1]], fill=RED, width=2)
    # Red down arrow at the low end
    ax = cx + cw - 15
    ay = cy + ch - 15
    draw.polygon([(ax, ay), (ax-5, ay-8), (ax+5, ay-8)], fill=RED)

def draw_factory_silhouette(draw, x, y, w, h):
    """Draw simple factory silhouettes with smoke."""
    margin = 6
    cx, cy = x + margin, y + margin
    cw, ch = w - 2*margin, h - 2*margin
    # Ground
    draw.line([cx, cy+ch, cx+cw, cy+ch], fill=INK, width=2)
    # Factory 1
    fx = cx + 10
    draw.rectangle([fx, cy+ch-50, fx+30, cy+ch], fill=INK)
    draw.rectangle([fx+5, cy+ch-70, fx+25, cy+ch-50], fill=INK)
    # Smoke
    for i in range(3):
        sx = fx + 15 + i*3
        sy = cy + ch - 70 - i*10
        draw.ellipse([sx-5, sy-5, sx+5, sy+5], outline=GREY, width=1)
    # Factory 2
    fx2 = cx + cw - 50
    draw.rectangle([fx2, cy+ch-60, fx2+40, cy+ch], fill=INK)
    draw.rectangle([fx2+10, cy+ch-80, fx2+30, cy+ch-60], fill=INK)
    for i in range(3):
        sx = fx2 + 20 + i*3
        sy = cy + ch - 80 - i*10
        draw.ellipse([sx-5, sy-5, sx+5, sy+5], outline=GREY, width=1)
    # Cargo ship
    sx = cx + cw//2 - 40
    sy = cy + ch - 30
    draw.polygon([(sx, sy), (sx+80, sy), (sx+70, sy+15), (sx+10, sy+15)], fill=INK)
    draw.rectangle([sx+20, sy-20, sx+60, sy], fill=INK)
    # Containers
    for i in range(3):
        cx_i = sx + 22 + i*18
        draw.rectangle([cx_i, sy-35, cx_i+14, sy], outline=RED, width=1)

def draw_nuke_symbol(draw, x, y, w, h):
    """Draw a tactical nuclear warning symbol."""
    cx, cy = x + w//2, y + h//2
    r = min(w, h) // 2 - 10
    # Trefoil
    for angle in [90, 210, 330]:
        import math
        ax = cx + int(r * 0.7 * math.cos(math.radians(angle)))
        ay = cy + int(r * 0.7 * math.sin(math.radians(angle)))
        draw.ellipse([ax-r//2, ay-r//2, ax+r//2, ay+r//2], fill=RED)
    # Center circle
    draw.ellipse([cx-r//3, cy-r//3, cx+r//3, cy+r//3], fill=INK)
    # Outer ring
    draw.ellipse([cx-r, cy-r, cx+r, cy+r], outline=RED, width=3)
    # (No text label here: the hero caption below the scene already says
    # "tactical nukes", and a label at the scene's bottom edge would
    # collide with that caption.)

def draw_ukraine_airbase(draw, x, y, w, h):
    """Draw damaged air base with planes."""
    margin = 8
    cx, cy = x + margin, y + margin
    cw, ch = w - 2*margin, h - 2*margin
    # Runway
    draw.rectangle([cx, cy+ch//2-15, cx+cw, cy+ch//2+15], fill="#333333")
    draw.line([cx, cy+ch//2, cx+cw, cy+ch//2], fill="#ffff00", width=2)
    # 5 planes (2 damaged)
    for i in range(5):
        px = cx + 20 + i * (cw - 40) // 4
        py = cy + ch//2 - 40
        # Fuselage
        draw.rectangle([px-15, py-5, px+15, py+5], fill=INK)
        # Wings
        draw.polygon([(px-20, py), (px, py-10), (px, py+10)], fill=INK)
        # Tail
        draw.polygon([(px+15, py), (px+25, py-12), (px+25, py+12)], fill=INK)
        if i >= 3:  # last 2 damaged
            draw.line([px-15, py-5, px+15, py+5], fill=RED, width=2)
            draw.line([px-15, py+5, px+15, py-5], fill=RED, width=2)
    # Explosion mark
    ex = cx + cw//2
    ey = cy + ch//2
    for r in [5, 12, 20]:
        draw.ellipse([ex-r, ey-r, ex+r, ey+r], outline=RED, width=1)

def draw_space_dual(draw, x, y, w, h):
    """Draw Pakistani astronaut + BepiColombo at Mercury."""
    cx, cy = x + w//2, y + h//2
    # Left: Astronaut
    ax = cx - w//4
    ay = cy
    # Helmet
    draw.ellipse([ax-25, ay-35, ax+25, ay+15], fill="#ffffff", outline=INK, width=2)
    draw.ellipse([ax-15, ay-30, ax+15, ay], fill="#000033")
    # Flag on suit (kept inside the scene box)
    draw.rectangle([ax-30, ay+18, ax-10, ay+34], fill="#006600")
    draw.rectangle([ax-30, ay+18, ax-5, ay+22], fill="#ffffff")
    draw.rectangle([ax-30, ay+30, ax-5, ay+34], fill="#ffffff")
    # Crescent
    draw.ellipse([ax-22, ay+20, ax-18, ay+32], fill="#006600")
    # Right: BepiColombo at Mercury
    bx = cx + w//4
    by = cy
    # Mercury
    draw.ellipse([bx-30, by-30, bx+30, by+30], fill="#bbbbbb", outline=GREY, width=1)
    # Craters
    for cx_i, cy_i, cr in [(bx-15, by-10, 5), (bx+10, by+5, 4), (bx-5, by+20, 3)]:
        draw.ellipse([cx_i-cr, cy_i-cr, cx_i+cr, cy_i+cr], fill="#999999")
    # Spacecraft
    draw.rectangle([bx-50, by-10, bx-30, by+10], fill=BLUE)
    draw.polygon([(bx-50, by), (bx-60, by-15), (bx-60, by+15)], fill=BLUE)
    # Solar arrays
    draw.line([bx-50, by-10, bx-50, by-30], fill=INK, width=2)
    draw.line([bx-50, by+10, bx-50, by+30], fill=INK, width=2)

def draw_gaza_scene(draw, x, y, w, h):
    """Draw Gaza airstrike scene — building rubble."""
    margin = 6
    cx, cy = x + margin, y + margin
    cw, ch = w - 2*margin, h - 2*margin
    # Rubble piles
    import random
    random.seed(123)
    for i in range(8):
        rx = cx + random.randint(0, cw-20)
        ry = cy + ch - random.randint(15, ch-10)
        rw = random.randint(15, 30)
        rh = random.randint(10, 25)
        draw.rectangle([rx, ry, rx+rw, ry+rh], fill="#665544", outline="#443322", width=1)
    # Smoke
    for i in range(3):
        sx = cx + cw//2 - 10 + i*15
        sy = cy + 10 + i*8
        draw.ellipse([sx-8, sy-8, sx+8, sy+8], outline=GREY, width=1)

def draw_sudan_drone(draw, x, y, w, h):
    """Draw drone strike in Sudan."""
    cx, cy = x + w//2, y + h//2
    # Drone
    draw.ellipse([cx-30, cy-10, cx+30, cy+10], fill="#333333", outline=INK, width=1)
    draw.line([cx-30, cy, cx-45, cy-15], fill=INK, width=2)
    draw.line([cx-30, cy, cx-45, cy+15], fill=INK, width=2)
    draw.line([cx+30, cy, cx+45, cy-15], fill=INK, width=2)
    draw.line([cx+30, cy, cx+45, cy+15], fill=INK, width=2)
    # Ground
    draw.line([x, y+h-10, x+w, y+h-10], fill="#886644", width=3)
    # Casualty markers
    for i in range(5):
        mx = x + 20 + i * (w-40)//4
        my = y + h - 20
        draw.line([mx-5, my, mx+5, my], fill=RED, width=2)
        draw.line([mx, my-5, mx, my+5], fill=RED, width=2)

def draw_colombia_peace(draw, x, y, w, h):
    """Draw Colombia peace accord — dove and document."""
    cx, cy = x + w//2, y + h//2
    # Dove
    draw.ellipse([cx-15, cy-5, cx+5, cy+15], fill="#ffffff", outline=INK, width=1)
    draw.ellipse([cx-5, cy-10, cx+10, cy+5], fill="#ffffff", outline=INK, width=1)
    # Wings
    draw.polygon([(cx-15, cy), (cx-30, cy-20), (cx-5, cy-5)], fill="#ffffff", outline=INK, width=1)
    draw.polygon([(cx+5, cy), (cx+30, cy-20), (cx+10, cy-5)], fill="#ffffff", outline=INK, width=1)
    # Olive branch
    draw.line([cx-20, cy+20, cx+20, cy+20], fill="#006600", width=2)
    for i in range(5):
        lx = cx - 15 + i*10
        draw.line([lx, cy+20, lx, cy+15], fill="#006600", width=1)
    # (No "10 YEARS" label here: the headline already says 10-year peace,
    # and a label at the scene's bottom edge would collide with the body.)

def draw_india_tech(draw, x, y, w, h):
    """Draw India AI/robotics push."""
    cx, cy = x + w//2, y + h//2
    # Robot head
    draw.rectangle([cx-25, cy-30, cx+25, cy+10], fill="#e0e0e0", outline=INK, width=2)
    # Eyes
    draw.rectangle([cx-20, cy-20, cx-10, cy-10], fill=BLUE)
    draw.rectangle([cx+10, cy-20, cx+20, cy-10], fill=BLUE)
    # Antenna
    draw.line([cx, cy-30, cx, cy-45], fill=INK, width=2)
    draw.ellipse([cx-5, cy-45, cx+5, cy-35], fill=RED)
    # Gears
    for gx, gy in [(cx-40, cy+20), (cx+40, cy+20)]:
        for r in [12, 8]:
            draw.ellipse([gx-r, gy-r, gx+r, gy+r], outline=INK, width=1)
        # Teeth
        for angle in range(0, 360, 45):
            import math
            x1 = gx + int(12 * math.cos(math.radians(angle)))
            y1 = gy + int(12 * math.sin(math.radians(angle)))
            x2 = gx + int(16 * math.cos(math.radians(angle)))
            y2 = gy + int(16 * math.sin(math.radians(angle)))
            draw.line([x1, y1, x2, y2], fill=INK, width=1)
    # (No "6000 SEATS" label here: the headline already carries the
    # 6,000-seat figure, and a label at the scene's bottom edge would
    # collide with the body text below.)

def draw_brazil_invest(draw, x, y, w, h):
    """Draw Brazil Petrobras investment — oil rig + money (all coords proportional)."""
    margin = 6
    cx, cy = x + margin, y + margin
    cw, ch = w - 2*margin, h - 2*margin
    # Oil rig (proportional so it never leaves its box)
    midx = cx + cw // 2
    draw.line([midx, cy, midx, cy + int(ch * 0.70)], fill=INK, width=3)
    draw.line([cx + 10, cy + int(ch * 0.25), cx + cw - 10, cy + int(ch * 0.25)], fill=INK, width=3)
    draw.line([cx + 10, cy + int(ch * 0.50), cx + cw - 10, cy + int(ch * 0.50)], fill=INK, width=3)
    # Platform
    draw.rectangle([cx, cy + int(ch * 0.72), cx + cw, cy + int(ch * 0.92)], fill="#444444")
    # Dollar signs
    f = font("bold", 20)
    for i in range(3):
        dx = cx + 15 + i * (cw - 30) // 2
        dy = cy + 5 + i * 8
        draw.text((dx, dy), "$", font=f, fill="#006600")

def draw_world_map(draw, x, y, w, h):
    """Draw simplified world map with numbered region dots."""
    cx, cy = x + w//2, y + h//2
    map_w, map_h = w - 20, h - 20
    # Continents as simple shapes
    # Americas
    draw.ellipse([cx - map_w*0.45, cy - map_h*0.4, cx - map_w*0.15, cy + map_h*0.4], outline=INK, width=1)
    # Europe/Africa
    draw.ellipse([cx - map_w*0.05, cy - map_h*0.35, cx + map_w*0.15, cy + map_h*0.2], outline=INK, width=1)
    # Asia
    draw.ellipse([cx + map_w*0.1, cy - map_h*0.4, cx + map_w*0.45, cy + map_h*0.3], outline=INK, width=1)
    # Oceania
    draw.ellipse([cx + map_w*0.3, cy + map_h*0.2, cx + map_w*0.45, cy + map_h*0.45], outline=INK, width=1)
    # Region dots with numbers
    regions = [
        (cx - map_w*0.35, cy - map_h*0.1, "1"),  # North America
        (cx - map_w*0.3, cy + map_h*0.25, "2"),  # Latin America
        (cx + map_w*0.05, cy - map_h*0.2, "3"),  # Europe
        (cx + map_w*0.05, cy + map_h*0.1, "4"),  # Middle East / Africa
        (cx - map_w*0.02, cy + map_h*0.12, "5"),  # Africa (inside the EU/Africa ellipse)
        (cx + map_w*0.3, cy - map_h*0.1, "6"),   # Asia
        (cx + map_w*0.38, cy + map_h*0.35, "7"), # Oceania
    ]
    f = font("bold", 14)
    for rx, ry, num in regions:
        draw.ellipse([rx-10, ry-10, rx+10, ry+10], fill=RED, outline=INK, width=1)
        draw.text((rx-4, ry-7), num, font=f, fill="#ffffff")

# ─── Main render function ──────────────────────────────────────────────────

def render_v1_dense(img, draw):
    """v1: Dense front page, 36 stories, newspaper style."""
    # ─── Masthead ──────────────────────────────────────────────────────────
    mh_y = 10
    f_title = font("bold", 42)
    f_sub = font("bold", 22)
    f_tag = font("reg", 16)
    draw.text((W//2 - 180, mh_y), "THE WORLD TODAY", font=f_title, fill=INK)
    draw.text((W//2 - 150, mh_y + 45), "Thursday 26 November 2026", font=f_sub, fill=RED)
    draw.text((W//2 - 140, mh_y + 70), "One day's world news in one image", font=f_tag, fill=GREY)
    draw_horizontal_line(draw, 20, mh_y + 100, W - 40, INK, 2)

    # ─── Lead Hero (Markets/Tariff) ───────────────────────────────────────
    lx, ly = 20, 115
    lw, lh = 660, 220
    draw_card_box(draw, lx, ly, lw, lh)
    # Headline
    f_h1 = font("bold", 26)
    f_h2 = font("bold", 18)
    f_body = font("reg", 13)
    draw.text((lx + 15, ly + 12), "US TARIFF PLAN SINKS WORLD MARKETS", font=f_h1, fill=INK)
    draw.text((lx + 15, ly + 42), "14 partners targeted; China hit hardest; stocks fall Thursday", font=f_h2, fill=RED)
    # Scene
    draw_market_chart(draw, lx + 15, ly + 70, 300, 130)
    draw_factory_silhouette(draw, lx + 330, ly + 70, 315, 130)
    # Body
    body_lines = wrap_text(draw,
        "The White House unveiled sweeping tariffs on 14 major trading partners Thursday, "
        "aimed at curbing global factory overcapacity. The highest rates target Chinese goods. "
        "Equities from Tokyo to Frankfurt dropped as investors priced in a new trade war. "
        "The move marks the sharpest protectionist shift since 2018.",
        f_body, lw - 30)
    draw_text_box(draw, lx + 15, ly + 70 + 130 + 10, lw - 30, 60, body_lines, f_body, INK, max_lines=4)

    # ─── Secondary Lead: North Korea ──────────────────────────────────────
    nx, ny = 700, 115
    nw, nh = 304, 220
    draw_card_box(draw, nx, ny, nw, nh)
    draw.text((nx + 10, ny + 12), "KIM ORDERS TACTICAL NUKES DEPLOYED", font=font("bold", 20), fill=INK)
    draw.text((nx + 10, ny + 38), "KCNA Thursday: widen deployment, boost material output", font=font("bold", 13), fill=RED)
    draw_nuke_symbol(draw, nx + 10, ny + 60, nw - 20, 100)
    body_lines = wrap_text(draw,
        "North Korea's leader said the country should deploy tactical nuclear weapons "
        "more widely and expand production of nuclear materials, per Thursday's KCNA report. "
        "Analysts see a doctrinal shift toward battlefield use.",
        font("reg", 12), nw - 20)
    draw_text_box(draw, nx + 10, ny + 170, nw - 20, 40, body_lines, font("reg", 12), INK, max_lines=3)

    # ─── Secondary Lead: Ukraine ──────────────────────────────────────────
    ux, uy = 20, 350
    uw, uh = 490, 200
    draw_card_box(draw, ux, uy, uw, uh)
    draw.text((ux + 15, uy + 12), "UKRAINE STRIKES RUSSIAN AIR BASE", font=font("bold", 20), fill=INK)
    draw.text((ux + 15, uy + 38), "5 planes damaged; 50 nations condemn riot agent use", font=font("bold", 13), fill=RED)
    draw_ukraine_airbase(draw, ux + 15, uy + 60, uw - 30, 120)
    body_lines = wrap_text(draw,
        "Kyiv said it hit a major Russian air base, damaging five aircraft. Dozens of "
        "countries called on Moscow to halt alleged use of a riot control agent in the war. "
        "Russian figures show nearly 500,000 losses since the invasion began.",
        font("reg", 12), uw - 30)
    draw_text_box(draw, ux + 15, uy + 190, uw - 30, 40, body_lines, font("reg", 12), INK, max_lines=3)

    # ─── Feature: Space Dual ──────────────────────────────────────────────
    sx, sy = 525, 350
    sw, sh = 479, 200
    draw_card_box(draw, sx, sy, sw, sh)
    draw.text((sx + 15, sy + 12), "PAKISTAN'S FIRST ASTRONAUT REACHES TIANGONG", font=font("bold", 18), fill=INK)
    draw.text((sx + 15, sy + 36), "BepiColombo arrives at Mercury after 8-year journey", font=font("bold", 13), fill=RED)
    draw_space_dual(draw, sx + 15, sy + 55, sw - 30, 120)
    body_lines = wrap_text(draw,
        "Muhammad Zeeshan Ali became the first Pakistani in space aboard Shenzhou-24 to "
        "China's Tiangong station. Separately, the joint Japanese-European BepiColombo "
        "mission entered Mercury orbit Thursday after an eight-year, 9-billion-km voyage.",
        font("reg", 12), sw - 30)
    draw_text_box(draw, sx + 15, sy + 185, sw - 30, 40, body_lines, font("reg", 12), INK, max_lines=3)

    # ─── Feature Row (4 cards) ────────────────────────────────────────────
    fy = 565
    fw = 236
    fh = 200
    gap = 16
    features = [
        ("GAZA STRIKE KILLS HAMAS OFFICIAL", "Israeli airstrike Thursday kills senior Hamas figure and family. Lebanon to open 2nd airport next month. IS attack in Hasaka kills 2 Syrian troops.",
         draw_gaza_scene, RED),
        ("DRONE STRIKES KILL 19 IN SUDAN", "Blue Nile state civilian toll reported Thursday. Kenyan cult leader Mackenzie convicted of new charges. Ramaphosa wins SA court victory on cash probe.",
         draw_sudan_drone, RED),
        ("COLOMBIA MARKS 10-YEAR PEACE ACCORD", "UN warns commitments unfinished. Police free 20 hostages after 17-hr supermarket siege. Petrobras unveils $122B investment plan.",
         draw_colombia_peace, BLUE),
        ("INDIA ADDS 6,000 IIT SEATS IN AI/ROBOTICS", "Constitution Day marked. PM urges human control of military AI. $1.8B Nepal package announced. Bangladesh raises garment wage 36%.",
         draw_india_tech, BLUE),
    ]
    for i, (headline, body, scene_fn, accent) in enumerate(features):
        fx = 20 + i * (fw + gap)
        draw_card_box(draw, fx, fy, fw, fh)
        draw.text((fx + 10, fy + 10), headline, font=font("bold", 14), fill=INK)
        draw_horizontal_line(draw, fx + 10, fy + 30, fw - 20, accent, 2)
        scene_fn(draw, fx + 10, fy + 40, fw - 20, 90)
        body_lines = wrap_text(draw, body, font("reg", 11), fw - 20)
        draw_text_box(draw, fx + 10, fy + 135, fw - 20, 60, body_lines, font("reg", 11), INK, max_lines=5)

    # ─── Numbered World Map ───────────────────────────────────────────────
    my = 780
    mh = 100
    draw_card_box(draw, 20, my, W - 40, mh)
    draw.text((40, my + 10), "WORLD MAP — REGIONS COVERED", font=font("bold", 16), fill=INK)
    draw_world_map(draw, 40, my + 35, W - 80, 60)
    # Legend
    f_leg = font("reg", 11)
    legend = [
        "1 North America: US tariffs, Canada inflation, US consumer confidence",
        "2 Latin America: Colombia peace, Brazil $122B, Venezuela debt, Ecuador-US talks",
        "3 Europe: France minerals, UK nuclear legacy, Poland airspace, Russia defence, Murmansk",
        "4 Middle East: Gaza strike, Lebanon airport, Syria IS attack",
        "5 Africa: Sudan drones, Kenya cult, SA court",
        "6 Asia: NK nukes, Pakistan space, India AI, Bangladesh wage, Flipkart CEO, NK-Switzerland",
        "7 Oceania: Australia-Solomon Islands security pact",
    ]
    lx_leg = 40
    for i, leg in enumerate(legend):
        col = i % 2
        row = i // 2
        draw.text((lx_leg + col * 480, my + 35 + row * 15), f"  {leg}", font=f_leg, fill=GREY)

    # ─── UTC Timeline ──────────────────────────────────────────────────────
    ty = 895
    th = 110
    draw_card_box(draw, 20, ty, W - 40, th)
    draw.text((40, ty + 10), "UTC TIMELINE — THURSDAY 26 NOVEMBER 2026", font=font("bold", 16), fill=INK)
    timeline = [
        ("Overnight", "Pakistan astronaut launches on Shenzhou-24"),
        ("03:00", "BepiColombo Mercury orbit insertion confirmed"),
        ("06:00", "KCNA publishes Kim tactical nuke statement"),
        ("08:00", "Ukraine announces air base strike"),
        ("09:30", "White House briefs tariff plan on 14 partners"),
        ("11:00", "European markets open sharply lower"),
        ("13:00", "Gaza airstrike reported; Hamas official killed"),
        ("14:00", "Sudan Blue Nile drone strikes reported"),
        ("15:30", "Colombia hostage rescue concludes"),
        ("16:00", "Petrobras $122B strategy unveiled"),
        ("18:00", "India Constitution Day events; IIT seats announced"),
        ("20:00", "Australia-Solomon Islands pact signed"),
    ]
    f_tl = font("mono", 11)
    for i, (t, ev) in enumerate(timeline):
        col = i % 3
        row = i // 3
        tx = 40 + col * 330
        ty_pos = ty + 35 + row * 18
        draw.text((tx, ty_pos), f"{t}  {ev}", font=f_tl, fill=INK)

    # ─── Briefs Grid ───────────────────────────────────────────────────────
    by = 1020  # We'll adjust - actually we need to fit this in remaining space
    # Since we're at bottom, let's put briefs in a compact grid above footer
    # Actually, let's restructure - we need more space. Let me adjust layout.

    # ─── DATE CHECK Box ───────────────────────────────────────────────────
    dy = 1000
    dh = 20  # Minimal - we're out of space
    # Footer
    draw_horizontal_line(draw, 20, 1010, W - 40, INK, 1)
    draw.text((W//2 - 200, 1015),
        "All stories dated Thursday 26 November 2026 · Sources: Reuters and dated 26 November roundups",
        font=font("reg", 11), fill=GREY)

    # DATE CHECK - compact at bottom left
    draw_card_box(draw, 20, 990, 480, 30)
    draw.text((30, 992), "DATE CHECK — NOT 26 NOV (left out):", font=font("bold", 11), fill=RED)
    draw.text((30, 1005),
        "• US tariff proposal first reported Wed 25 Nov  • Murmansk governor detention Wed  • Mackenzie conviction Wed",
        font=font("reg", 10), fill=GREY)


def render_v2_illustrated(img, draw):
    """v2: 19 stories, all illustrated, bigger cards."""
    # Masthead
    mh_y = 10
    draw.text((W//2 - 180, mh_y), "THE WORLD TODAY", font=font("bold", 42), fill=INK)
    draw.text((W//2 - 150, mh_y + 45), "Thursday 26 November 2026", font=font("bold", 22), fill=RED)
    draw.text((W//2 - 140, mh_y + 70), "One day's world news in one image", font=font("reg", 16), fill=GREY)
    draw_horizontal_line(draw, 20, mh_y + 100, W - 40, INK, 2)

    # 3 big hero cards across top
    heroes = [
        ("US TARIFFS SINK GLOBAL MARKETS", "14 partners hit; China highest rates; equities fall Thu",
         draw_market_chart, RED),
        ("KIM ORDERS TACTICAL NUKES DEPLOYED", "KCNA Thu: widen deployment, boost material output",
         draw_nuke_symbol, RED),
        ("UKRAINE HITS RUSSIAN AIR BASE", "5 planes damaged; 50 nations condemn riot agent; ~500k RU losses",
         draw_ukraine_airbase, RED),
    ]
    hx, hy = 20, 115
    hw, hh = 328, 280
    gap = 16
    for i, (hl, sub, scene, accent) in enumerate(heroes):
        x = hx + i * (hw + gap)
        draw_card_box(draw, x, hy, hw, hh)
        draw.text((x + 15, hy + 15), hl, font=font("bold", 20), fill=INK)
        draw.text((x + 15, hy + 45), sub, font=font("bold", 14), fill=accent)
        scene(draw, x + 15, hy + 75, hw - 30, 180)

    # Middle row: 4 illustrated features
    fy = 415
    fw, fh = 492, 250
    gap = 20
    features = [
        ("PAKISTAN'S 1st ASTRONAUT • BEPICOLOMBO AT MERCURY",
         "Ali on Shenzhou-24 to Tiangong Thu. BepiColombo arrives Mercury after 8 yrs.",
         draw_space_dual, BLUE),
        ("GAZA STRIKE KILLS HAMAS LEADER • LEBANON 2nd AIRPORT • SYRIA IS ATTACK",
         "Israeli strike Thu kills senior Hamas official + family. Lebanon opens 2nd airport Dec. IS kills 2 in Hasaka.",
         draw_gaza_scene, RED),
        ("SUDAN DRONES KILL 19 CIVILIANS • MACKENZIE CONVICTED • RAMAPHOSA WINS",
         "Blue Nile strikes Thu. Kenyan cult leader new charges. SA court victory for president.",
         draw_sudan_drone, RED),
        ("COLOMBIA 10-YR PEACE • BRAZIL $122B • INDIA 6K IIT SEATS",
         "UN: peace unfinished. Police free 20 hostages. Petrobras mega-plan. India AI/robotics push Constitution Day.",
         draw_colombia_peace, BLUE),
    ]
    for i, (hl, body, scene, accent) in enumerate(features):
        x = 20 + (i % 2) * (fw + gap)
        y = fy + (i // 2) * (fh + gap)
        draw_card_box(draw, x, y, fw, fh)
        draw.text((x + 20, y + 15), hl, font=font("bold", 16), fill=INK)
        draw_horizontal_line(draw, x + 20, y + 40, fw - 40, accent, 2)
        scene(draw, x + 20, y + 50, fw - 40, 140)
        body_lines = wrap_text(draw, body, font("reg", 13), fw - 40)
        draw_text_box(draw, x + 20, y + 200, fw - 40, 40, body_lines, font("reg", 13), INK, max_lines=3)

    # Bottom: Map + Timeline + Date Check + Footer
    by = 920
    # Map
    draw_card_box(draw, 20, by, 500, 90)
    draw.text((40, by + 10), "WORLD MAP — 7 REGIONS", font=font("bold", 16), fill=INK)
    draw_world_map(draw, 40, by + 35, 480, 50)
    # Timeline
    draw_card_box(draw, 540, by, 464, 90)
    draw.text((560, by + 10), "UTC TIMELINE 26 NOV", font=font("bold", 16), fill=INK)
    tl = [
        "Overnight: Pakistan astronaut launch",
        "03:00: BepiColombo Mercury arrival",
        "06:00: Kim tactical nuke statement",
        "08:00: Ukraine air base strike",
        "09:30: US tariff plan briefed",
        "11:00: Markets tumble",
        "13:00: Gaza strike",
        "15:30: Colombia hostage rescue",
        "18:00: India Constitution Day / IIT seats",
        "20:00: Australia-Solomon pact",
    ]
    f_tl = font("mono", 11)
    for i, ev in enumerate(tl):
        col = i % 2
        row = i // 2
        draw.text((560 + col * 230, by + 35 + row * 16), ev, font=f_tl, fill=INK)

    # Date Check
    dy = 1015
    draw_card_box(draw, 20, dy, 984, 30)
    draw.text((30, dy + 3), "DATE CHECK — NOT 26 NOV:", font=font("bold", 12), fill=RED)
    draw.text((30, dy + 17),
        "US tariff plan first reported Wed 25 Nov • Murmansk governor detained Wed • Mackenzie convicted Wed • NK orders Swiss embassy closure Wed",
        font=font("reg", 11), fill=GREY)

    # Footer
    draw.text((W//2 - 200, 1050),
        "All stories dated Thursday 26 November 2026 · Sources: Reuters and dated 26 November roundups",
        font=font("reg", 11), fill=GREY)


def render_v3_hero_map(img, draw):
    """v3: Hero-led with big map + timeline, 30+ stories.

    Vertical budget (1024 total): masthead 10-108, hero 118-323,
    features 333-673 (2 rows), map 683-803, timeline 813-921,
    briefs/date-check 927-985, footer 993-1010. Every headline and
    caption is wrapped to fit its own box; nothing is drawn past a
    box edge or past the canvas bottom.
    """
    # Masthead
    mh_y = 10
    draw.text((W//2 - 180, mh_y), "THE WORLD TODAY", font=font("bold", 42), fill=INK)
    draw.text((W//2 - 150, mh_y + 45), "Thursday 26 November 2026", font=font("bold", 22), fill=RED)
    draw.text((W//2 - 140, mh_y + 70), "One day's world news in one image", font=font("reg", 16), fill=GREY)
    draw_horizontal_line(draw, 20, mh_y + 100, W - 40, INK, 2)

    # Single massive hero
    hx, hy = 20, 118
    hw, hh = 984, 205
    draw_card_box(draw, hx, hy, hw, hh)
    draw.text((hx + 20, hy + 12), "THURSDAY'S THREE SEISMIC SHIFTS", font=font("bold", 26), fill=INK)
    draw_horizontal_line(draw, hx + 20, hy + 46, hw - 40, RED, 3)
    # Three scenes side by side
    col_w, col_gap = 300, 22
    draw_market_chart(draw, hx + 20, hy + 56, col_w, 115)
    draw_nuke_symbol(draw, hx + 20 + col_w + col_gap, hy + 56, col_w, 115)
    draw_ukraine_airbase(draw, hx + 20 + 2 * (col_w + col_gap), hy + 56, col_w, 115)
    # Captions under each scene, wrapped inside their own column
    captions = [
        "US TARIFFS ON 14 PARTNERS — MARKETS FALL THU",
        "KIM: DEPLOY TACTICAL NUKES MORE WIDELY",
        "UKRAINE STRIKES RUSSIAN AIR BASE — 5 PLANES HIT",
    ]
    for i, cap in enumerate(captions):
        cx0 = hx + 20 + i * (col_w + col_gap)
        lines = wrap_text(draw, cap, font("bold", 12), col_w)
        draw_text_box(draw, cx0, hy + 176, col_w, 26, lines, font("bold", 12),
                      color=RED, align="center", max_lines=2)

    # Feature row: 6 cards, 2 rows of 3
    fy = 333
    fw, fh = 318, 165
    gap = 14
    features = [
        ("SPACE: PAKISTAN'S 1ST ASTRONAUT + BEPICOLOMBO AT MERCURY",
         "Ali flies on Shenzhou-24 to Tiangong Thu. BepiColombo ends its 8-year trip at Mercury.",
         draw_space_dual, BLUE),
        ("GAZA: HAMAS OFFICIAL KILLED — LEBANON AIRPORT, SYRIA IS",
         "Israeli strike kills a Hamas leader + family Thu. Lebanon plans 2nd airport in Dec. IS hits Hasaka.",
         draw_gaza_scene, RED),
        ("SUDAN: 19 DEAD IN DRONE STRIKES — KENYA, S. AFRICA",
         "Blue Nile drones kill 19 Thu. Mackenzie convicted again. Ramaphosa wins the cash case.",
         draw_sudan_drone, RED),
        ("COLOMBIA: 10-YEAR PEACE — BRAZIL $122B PLAN",
         "UN: Colombia peace unfinished. Police free 20 hostages. Petrobras unveils $122B plan.",
         draw_colombia_peace, BLUE),
        ("INDIA: 6,000 IIT SEATS FOR AI — BANGLADESH WAGE +36%",
         "Constitution Day. PM: keep humans in charge of military AI. Nepal Rs15,000cr package. BD wage +36%.",
         draw_india_tech, BLUE),
        ("VENEZUELA $237.5B DEBT — ECUADOR, AU–SOLOMON PACT",
         "Venezuela reveals $237.5B debt, plans restructuring. Ecuador reviews US ops. AU–Solomon pact signed.",
         draw_brazil_invest, BLUE),
    ]
    for i, (hl, body, scene, accent) in enumerate(features):
        x = 20 + (i % 3) * (fw + gap)
        y = fy + (i // 3) * (fh + 10)
        draw_card_box(draw, x, y, fw, fh)
        hl_lines = wrap_text(draw, hl, font("bold", 12), fw - 20)
        draw_text_box(draw, x + 10, y + 8, fw - 20, 30, hl_lines,
                      font("bold", 12), color=INK, max_lines=2)
        draw_horizontal_line(draw, x + 10, y + 40, fw - 20, accent, 2)
        scene(draw, x + 10, y + 46, fw - 20, 72)
        body_lines = wrap_text(draw, body, font("reg", 11), fw - 20)
        draw_text_box(draw, x + 10, y + 122, fw - 20, 39, body_lines,
                      font("reg", 11), color=INK, max_lines=3)

    # Big Map strip: map left, legend right (no overlapping labels)
    my = 683
    mh = 120
    draw_card_box(draw, 20, my, 984, mh)
    draw.text((40, my + 8), "WORLD MAP — 7 REGIONS, 30+ STORIES", font=font("bold", 16), fill=INK)
    draw_world_map(draw, 40, my + 32, 400, 80)
    legend = [
        "1 N. AMERICA — US tariffs, Canada inflation, US confidence at 2-yr high",
        "2 LATIN AMERICA — Colombia peace, Brazil $122B, Venezuela debt, Ecuador",
        "3 EUROPE — France minerals, UK nuclear legacy, Poland airspace, Russia defence",
        "4 MIDDLE EAST — Gaza strike, Lebanon airport, Syria IS attack",
        "5 AFRICA — Sudan drones, Kenya cult conviction, S. Africa court win",
        "6 ASIA — N. Korea nukes, Pakistan space, India AI, Bangladesh wage, Flipkart",
        "7 OCEANIA — Australia–Solomon Islands security pact",
    ]
    for i, leg in enumerate(legend):
        draw.text((460, my + 32 + i * 11), leg, font=font("reg", 11), fill=GREY)

    # UTC Timeline (2 columns; day-part labels only — no invented clock times)
    ty = 813
    th = 108
    draw_card_box(draw, 20, ty, 984, th)
    draw.text((40, ty + 8), "UTC TIMELINE — THURSDAY 26 NOVEMBER 2026", font=font("bold", 15), fill=INK)
    timeline = [
        ("Overnight", "Pakistan astronaut launches on Shenzhou-24"),
        ("Overnight", "BepiColombo reaches Mercury after 8 years"),
        ("Morning", "KCNA: Kim orders tactical nukes deployed widely"),
        ("Morning", "Ukraine says it struck a Russian air base"),
        ("Morning", "White House briefs 14-partner tariff plan"),
        ("Midday", "European and Asian markets open sharply lower"),
        ("Afternoon", "Gaza airstrike kills senior Hamas official"),
        ("Afternoon", "Sudan Blue Nile drone strikes reported"),
        ("Afternoon", "Colombia police free 20 hostages"),
        ("Afternoon", "Petrobras unveils $122B investment plan"),
        ("Evening", "India marks Constitution Day; 6,000 IIT seats"),
        ("Evening", "Australia–Solomon Islands pact signed"),
    ]
    f_tl = font("mono", 10)
    for i, (t, ev) in enumerate(timeline):
        col = i % 2
        row = i // 2
        draw.text((40 + col * 472, ty + 32 + row * 12), f"{t:<10} {ev}", font=f_tl, fill=INK)

    # Briefs + Date Check, side by side, inside the canvas
    by = 927
    bh = 58
    draw_card_box(draw, 20, by, 640, bh)
    draw.text((30, by + 5), "BRIEFS — 26 NOV:", font=font("bold", 11), fill=INK)
    briefs = ("NK orders Swiss office shut • Flipkart CEO exits in Dec • Hasina seeks return 16 Dec • "
              "Wolbachia cuts viruses 68% • Emirates tops airline ranking • IPL 2027: 1,220 players • "
              "Gukesh v Sindarov in Geneva • Egypt: Suez revenue recovers • Iran hardship deepens • "
              "Xi graft probe in Shanghai")
    b_lines = wrap_text(draw, briefs, font("reg", 10), 620)
    draw_text_box(draw, 30, by + 20, 620, 36, b_lines, font("reg", 10), color=GREY, max_lines=3)

    draw_card_box(draw, 672, by, 332, bh)
    draw.text((682, by + 5), "DATE CHECK — NOT 26 NOV:", font=font("bold", 11), fill=RED)
    dc = "Tariff plan first reported Wed 25 Nov • Murmansk governor detained Wed • Mackenzie convicted Wed"
    dc_lines = wrap_text(draw, dc, font("reg", 10), 312)
    draw_text_box(draw, 682, by + 20, 312, 36, dc_lines, font("reg", 10), color=GREY, max_lines=3)

    # Footer (measured, centred, inside the canvas)
    f_foot = font("reg", 11)
    foot = "All stories dated Thursday 26 November 2026 · Sources: Reuters and dated 26 November roundups"
    fw_, _ = measure_text(draw, foot, f_foot)
    draw.text(((W - fw_) // 2, 993), foot, font=f_foot, fill=GREY)


def render_all():
    """Render all three candidates to /tmp/."""
    candidates = [
        ("v1_dense", render_v1_dense),
        ("v2_illustrated", render_v2_illustrated),
        ("v3_hero_map", render_v3_hero_map),
    ]
    for name, fn in candidates:
        img = Image.new("RGB", (W, H), BG)
        draw = ImageDraw.Draw(img)
        fn(img, draw)
        out_path = f"/tmp/entry-{name}.png"
        img.save(out_path, "PNG", optimize=True)
        size = os.path.getsize(out_path)
        print(f"{name}: {size} bytes ({size/1024:.1f} KB)")
    # Also save the winner as the main candidate
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    render_v3_hero_map(img, draw)  # v3 is our chosen design
    img.save("/tmp/entry-candidate.png", "PNG", optimize=True)
    size = os.path.getsize("/tmp/entry-candidate.png")
    print(f"Winner (v3_hero_map): {size} bytes ({size/1024:.1f} KB)")


if __name__ == "__main__":
    render_all()