"""Open to Close mascot: fixed body (face, glasses, bob hair, proportions) + swappable outfit."""
import math
import cairo

def hexc(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def lerp(a, b, u): return tuple(x + (y - x) * u for x, y in zip(a, b))

# fixed identity
SKIN, HAIR = (1, 0.93, 0.86), hexc('#5A3B2E')
BROW = hexc('#4A2E22')

OUTFITS = {
    'morning': dict(top='#FFC53D', bottom='#3D5BFF', phones='#7B3BFF', prop='coffee'),
    'street': dict(top='#1E1E24', bottom='#6B6F7A', phones='#F2C230', prop='coffee'),
    # channel signature look (profile and banner): sky-blue hoodie, retro headphones, hot coffee in a kraft sleeve
    'signature': dict(top='#8FD0FF', bottom='#3E4A6B', phones='#2EC4A6', phones_style='retro', prop='hot'),
    # per-video looks: change colours and props every volume
    'vol01': dict(top='#8FD0FF', bottom='#3E4A6B', phones='#E0457B', phones_style='retro', prop='hot'),
    # VOL.02 (draft A): cream top, cobalt retro headphones, mustard backpack
    'vol02': dict(top='#F3E9D2', bottom='#3E4A6B', phones='#2F5BEA', phones_style='retro', prop='hot', bag='backpack', bag_color='#E9A23B', strap='#B97A1F'),
}

def _shape(ctx, fill, L):
    ctx.set_source_rgb(*fill); ctx.fill_preserve(); ctx.set_source_rgb(*L); ctx.stroke()

def _smooth(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)

def phones_pose(hx, hy, R, don):
    """Headphone pose: don=1 on the head (normal), don=0 resting around the neck (opening/ending ritual).
    Returns band centre, band radius, band start/end angles (deg) and the cup centre."""
    u = max(0.0, min(1.0, don))
    head = (hx - 2, hy - 2, R + 8, 198, 325, hx - 28, hy + 6)
    neck = (hx, hy + 44, 22, 15, 172, hx - 24, hy + 50)
    return tuple(n + (h - n) * u for n, h in zip(neck, head))

def _phones(ctx, style, hx, hy, R, col, L, don=1.0):
    if don < 1.0:          # ritual: same headphones, moved between neck and head
        bx, by, br, a0, a1, cx_, cy_ = phones_pose(hx, hy, R, don)
        for w_, c in ((7, L), (3.5, (0.86, 0.88, 0.92))):
            ctx.set_line_width(w_); ctx.set_source_rgb(*c); ctx.arc(bx, by, br, math.radians(a0), math.radians(a1)); ctx.stroke()
        ctx.arc(cx_ + 4, cy_, 20, 0, 2 * math.pi); ctx.set_source_rgb(*lerp(col, (0.12, 0.1, 0.15), 0.55)); ctx.fill_preserve()
        ctx.set_source_rgb(*L); ctx.set_line_width(3); ctx.stroke()
        ctx.arc(cx_, cy_, 18, 0, 2 * math.pi); ctx.set_source_rgb(*col); ctx.fill_preserve(); ctx.set_source_rgb(*L); ctx.stroke()
        ctx.arc(cx_, cy_, 9, 0, 2 * math.pi); ctx.set_source_rgb(1, .96, .88); ctx.fill_preserve(); ctx.set_source_rgb(*L); ctx.set_line_width(2.5); ctx.stroke()
        return
    if style == 'retro':   # slim silver band, big round cups with a cream plate
        for w_, c in ((7, L), (3.5, (0.86, 0.88, 0.92))):
            ctx.set_line_width(w_); ctx.set_source_rgb(*c); ctx.arc(hx - 2, hy - 2, R + 8, math.radians(198), math.radians(325)); ctx.stroke()
        ctx.arc(hx - 24, hy + 6, 20, 0, 2 * math.pi); ctx.set_source_rgb(*lerp(col, (0.12, 0.1, 0.15), 0.55)); ctx.fill_preserve()
        ctx.set_source_rgb(*L); ctx.set_line_width(3); ctx.stroke()
        ctx.arc(hx - 28, hy + 6, 18, 0, 2 * math.pi); ctx.set_source_rgb(*col); ctx.fill_preserve(); ctx.set_source_rgb(*L); ctx.stroke()
        ctx.arc(hx - 28, hy + 6, 9, 0, 2 * math.pi); ctx.set_source_rgb(1, .96, .88); ctx.fill_preserve(); ctx.set_source_rgb(*L); ctx.set_line_width(2.5); ctx.stroke()
    elif style == 'fluffy':  # earmuff headphones: slim band, big fur cups
        for w_, c in ((7, L), (3.5, (0.86, 0.88, 0.92))):
            ctx.set_line_width(w_); ctx.set_source_rgb(*c); ctx.arc(hx - 2, hy - 2, R + 8, math.radians(198), math.radians(325)); ctx.stroke()
        _fur_ring(ctx, hx - 28, hy + 6, 19, col, L, 12)
        ctx.arc(hx - 28, hy + 6, 8, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, .55); ctx.fill()
    else:                  # classic thin band
        ctx.set_line_width(8); ctx.set_source_rgb(*col); ctx.arc(hx - 4, hy, R + 6, math.radians(195), math.radians(320)); ctx.stroke()
        ctx.arc(hx - 24, hy + 4, 11, 0, 2 * math.pi); ctx.fill_preserve(); ctx.set_source_rgb(*L); ctx.set_line_width(3); ctx.stroke()

MITTEN = [None]
def _prop(ctx, kind, ex, ey, t, L, sleeve):
    sleeve = hexc(sleeve)
    skin = SKIN
    if kind == 'coffee':      # original
        ctx.set_line_width(3.5)
        ctx.move_to(ex - 4, ey - 24); ctx.line_to(ex + 16, ey - 24); ctx.line_to(ex + 13, ey + 4); ctx.line_to(ex - 1, ey + 4); ctx.close_path(); _shape(ctx, (1, 1, 1), L)
        ctx.rectangle(ex - 2, ey - 16, 16, 8); _shape(ctx, hexc('#FF5C8A'), L)
        return
    cx, by = ex + 7, ey + 8          # cup centre x, bottom y
    ctx.set_line_width(3.2); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if kind in ('hot', 'hot_brand'):
        top, bot, h = 15, 11, 36
        ctx.move_to(cx - top, by - h); ctx.line_to(cx + top, by - h); ctx.line_to(cx + bot, by); ctx.line_to(cx - bot, by); ctx.close_path(); _shape(ctx, (1, 1, 1), L)
        # sleeve
        y0, y1 = by - h + 11, by - 9
        f = lambda y: top + (bot - top) * (y - (by - h)) / h
        ctx.move_to(cx - f(y0), y0); ctx.line_to(cx + f(y0), y0); ctx.line_to(cx + f(y1), y1); ctx.line_to(cx - f(y1), y1); ctx.close_path()
        _shape(ctx, hexc('#E0457B') if kind == 'hot_brand' else sleeve, L)
        if kind == 'hot_brand':
            ctx.arc(cx, (y0 + y1) / 2, 4.5, 0, 2 * math.pi); ctx.set_source_rgb(1, 1, 1); ctx.fill(); ctx.set_source_rgb(*L)
        # dome lid
        ctx.rectangle(cx - top - 3, by - h - 6, 2 * top + 6, 7); _shape(ctx, (0.96, 0.96, 0.98), L)
        ctx.move_to(cx - top + 2, by - h - 6); ctx.curve_to(cx - top + 4, by - h - 14, cx + top - 4, by - h - 14, cx + top - 2, by - h - 6); ctx.close_path(); _shape(ctx, (0.96, 0.96, 0.98), L)
        ctx.arc(cx + 6, by - h - 11, 2, 0, 2 * math.pi); ctx.fill()
        ctx.save(); ctx.set_source_rgba(1, 1, 1, .9); ctx.set_line_width(3.5)
        for i, dx in enumerate((-5, 5)):          # soft white steam
            s = math.sin(t * 3 + i)
            ctx.move_to(cx + dx, by - h - 17); ctx.curve_to(cx + dx + 5 * s, by - h - 23, cx + dx - 5 * s, by - h - 29, cx + dx, by - h - 35); ctx.stroke()
        ctx.restore()
    elif kind == 'cocoa':        # mug of hot chocolate with marshmallows
        ctx.rectangle(cx - 14, by - 34, 28, 34); _shape(ctx, hexc('#D94040'), L)
        ctx.arc(cx + 17, by - 18, 8, -math.pi / 2, math.pi / 2); ctx.set_line_width(4); ctx.set_source_rgb(*L); ctx.stroke()
        ctx.set_line_width(3.2); ctx.rectangle(cx - 14, by - 38, 28, 6); _shape(ctx, hexc('#7A4A2E'), L)
        for dx in (-8, 0, 8):
            ctx.rectangle(cx + dx - 4, by - 44, 8, 7); _shape(ctx, (1, 1, 1), L)
        ctx.save(); ctx.set_source_rgba(1, 1, 1, .9); ctx.set_line_width(3.5)
        s_ = math.sin(t * 3); ctx.move_to(cx, by - 48); ctx.curve_to(cx + 5 * s_, by - 54, cx - 5 * s_, by - 60, cx, by - 66); ctx.stroke(); ctx.restore()
    elif kind == 'gift':         # small present with a ribbon
        ctx.rectangle(cx - 16, by - 30, 32, 30); _shape(ctx, hexc('#2E8B57'), L)
        ctx.rectangle(cx - 4, by - 30, 8, 30); _shape(ctx, hexc('#F2C230'), L)
        ctx.move_to(cx, by - 30); ctx.curve_to(cx - 18, by - 46, cx - 18, by - 26, cx, by - 30); _shape(ctx, hexc('#F2C230'), L)
        ctx.move_to(cx, by - 30); ctx.curve_to(cx + 18, by - 46, cx + 18, by - 26, cx, by - 30); _shape(ctx, hexc('#F2C230'), L)
    elif kind == 'iced':
        top, bot, h = 15, 11, 40
        ctx.move_to(cx - top, by - h); ctx.line_to(cx + top, by - h); ctx.line_to(cx + bot, by); ctx.line_to(cx - bot, by); ctx.close_path()
        ctx.set_source_rgb(0.9, 0.96, 1); ctx.fill_preserve(); ctx.set_source_rgb(*L); ctx.stroke()
        lv = by - h + 12
        f = lambda y: top + (bot - top) * (y - (by - h)) / h
        ctx.move_to(cx - f(lv) + 2, lv); ctx.line_to(cx + f(lv) - 2, lv); ctx.line_to(cx + bot - 2, by - 2); ctx.line_to(cx - bot + 2, by - 2); ctx.close_path()
        ctx.set_source_rgb(*hexc('#B07A4F')); ctx.fill()
        for (dx, dy) in ((-6, 6), (4, 10), (-2, 18)):
            ctx.rectangle(cx + dx - 4, lv + dy - 4, 8, 8); ctx.set_source_rgba(1, 1, 1, .85); ctx.fill_preserve(); ctx.set_source_rgb(*L); ctx.set_line_width(1.5); ctx.stroke()
        ctx.set_line_width(3.2)
        ctx.rectangle(cx - top - 3, by - h - 6, 2 * top + 6, 7); _shape(ctx, (0.96, 0.96, 0.98), L)
        ctx.set_line_width(5); ctx.set_source_rgb(*L); ctx.move_to(cx + 3, by - h - 4); ctx.line_to(cx + 9, by - h - 30); ctx.stroke()
        ctx.set_line_width(3); ctx.set_source_rgb(*hexc('#E0457B')); ctx.move_to(cx + 3, by - h - 4); ctx.line_to(cx + 9, by - h - 30); ctx.stroke()
        ctx.set_source_rgb(*L); ctx.set_line_width(3.2)
    # hand wrapped round the cup
    ctx.arc(cx - 9, by - 16, 8, 0, 2 * math.pi); _shape(ctx, hexc(MITTEN[0]) if MITTEN[0] else skin, L)
    ctx.set_line_width(2); ctx.move_to(cx - 6, by - 21); ctx.line_to(cx, by - 21); ctx.move_to(cx - 6, by - 16); ctx.line_to(cx, by - 16); ctx.move_to(cx - 6, by - 11); ctx.line_to(cx, by - 11); ctx.stroke()

def _fur_ring(ctx, x, y, r, col, L, n=12):
    """scalloped fluffy ring (earmuff cups, pompoms, hat trims)"""
    ctx.new_path()
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        ctx.arc(x + r * math.cos(a), y + r * math.sin(a), r * 0.32, a - 1.2, a + 1.2)
    ctx.close_path(); _shape(ctx, col, L)

def _hat(ctx, kind, hx, hy, R, col, L, t=0.0):
    """winter hats over the (unchanged) bob hair: beanie, santa, antlers (reindeer headband)"""
    col = hexc(col); ctx.set_line_width(4)
    if kind in ('beanie', 'santa'):
        ctx.move_to(hx - R - 2, hy - 14)
        ctx.curve_to(hx - R + 2, hy - R - 26, hx + R - 2, hy - R - 26, hx + R + 2, hy - 18)
        if kind == 'santa':   # floppy tip falling back
            ctx.curve_to(hx + 10, hy - R - 34, hx - 30, hy - R - 46, hx - R - 22, hy - 30)
        ctx.close_path(); _shape(ctx, col, L)
        if kind == 'beanie':
            ctx.set_line_width(2.5)
            for dx in (-24, -10, 4, 18):
                ctx.move_to(hx + dx, hy - R - 8); ctx.line_to(hx + dx + 2, hy - 22); ctx.stroke()
            ctx.set_line_width(4)
            ctx.move_to(hx - R - 4, hy - 12); ctx.curve_to(hx - R, hy - 32, hx + R, hy - 34, hx + R + 4, hy - 16)
            ctx.line_to(hx + R + 2, hy - 6); ctx.curve_to(hx + R - 4, hy - 22, hx - R + 4, hy - 20, hx - R - 4, hy - 2); ctx.close_path()
            _shape(ctx, lerp(col, (0.1, 0.1, 0.15), 0.18), L)
            _fur_ring(ctx, hx - 4, hy - R - 22, 11, (1, 1, 1), L, 10)
        else:
            ctx.move_to(hx - R - 4, hy - 10); ctx.curve_to(hx - R, hy - 34, hx + R, hy - 36, hx + R + 4, hy - 14)
            ctx.line_to(hx + R + 2, hy - 2); ctx.curve_to(hx + R - 4, hy - 20, hx - R + 4, hy - 18, hx - R - 4, hy + 2); ctx.close_path()
            _shape(ctx, (1, 1, 1), L)
            _fur_ring(ctx, hx - R - 22, hy - 28, 10, (1, 1, 1), L, 10)
    elif kind == 'antlers':
        brown = (0.62, 0.43, 0.27)
        for bx, lean in ((hx - 14, -1), (hx + 14, 1)):
            for w_, c in ((9, L), (5, brown)):
                ctx.set_line_width(w_); ctx.set_source_rgb(*c)
                ctx.move_to(bx, hy - R + 4); ctx.curve_to(bx + 4 * lean, hy - R - 18, bx + 10 * lean, hy - R - 30, bx + 6 * lean, hy - R - 44); ctx.stroke()
                ctx.move_to(bx + 5 * lean, hy - R - 22); ctx.line_to(bx + 20 * lean, hy - R - 30); ctx.stroke()
                ctx.move_to(bx + 8 * lean, hy - R - 34); ctx.line_to(bx - 6 * lean, hy - R - 46); ctx.stroke()
        ctx.set_line_width(6); ctx.set_source_rgb(*L); ctx.arc(hx, hy - 2, R + 3, math.radians(205), math.radians(335)); ctx.stroke()
        ctx.set_line_width(3); ctx.set_source_rgb(*col); ctx.arc(hx, hy - 2, R + 3, math.radians(205), math.radians(335)); ctx.stroke()

def _knit(ctx, hip, L):
    """cable-knit lines on a sweater"""
    x, y = hip; ctx.save(); ctx.set_source_rgba(*L, .35); ctx.set_line_width(2.2)
    for dx in (-12, 10):
        for k in range(5):
            yy = y - 66 + k * 13
            ctx.move_to(x + dx - 4, yy); ctx.curve_to(x + dx + 4, yy + 3, x + dx + 4, yy + 8, x + dx - 4, yy + 11); ctx.stroke()
    ctx.restore()

def _coat(ctx, hip, col, L):
    """long coat hem below the hips + toggle buttons"""
    x, y = hip; col = hexc(col); ctx.set_line_width(4)
    ctx.move_to(x - 27, y + 2); ctx.line_to(x - 30, y + 34); ctx.line_to(x + 30, y + 34); ctx.line_to(x + 27, y + 2); ctx.close_path(); _shape(ctx, col, L)
    for yy in (y - 50, y - 30, y - 10, y + 12):
        ctx.rectangle(x + 9, yy - 3, 10, 6); _shape(ctx, (0.96, 0.9, 0.78), L)

def shades_on_head(ctx, hx, hy, R, L, lift=0.0):
    """round sunglasses pushed up and resting on top of the head (an outfit prop, the real glasses stay on)"""
    ctx.save(); ctx.translate(hx + 10, hy - R + 6 - lift); ctx.rotate(-.12)
    ctx.arc(0, 0, 12, math.pi, 2 * math.pi); ctx.close_path(); ctx.set_source_rgba(.13, .12, .2, .95); ctx.fill_preserve()
    ctx.set_source_rgb(*L); ctx.set_line_width(3); ctx.stroke(); ctx.restore()

def _bag_back(ctx, kind, hip, col, L):
    """Bag parts drawn behind the torso (character faces right, so the back is to the left)."""
    x, y = hip
    if kind == 'backpack':
        ctx.set_line_width(4)
        ctx.move_to(x - 22, y - 66); ctx.curve_to(x - 50, y - 66, x - 54, y - 56, x - 54, y - 34)
        ctx.line_to(x - 52, y - 6); ctx.curve_to(x - 50, y + 2, x - 30, y + 2, x - 22, y - 2); ctx.close_path(); _shape(ctx, col, L)
        ctx.move_to(x - 52, y - 30); ctx.curve_to(x - 60, y - 30, x - 60, y - 8, x - 50, y - 8); ctx.stroke()
        ctx.set_line_width(3); ctx.move_to(x - 48, y - 46); ctx.line_to(x - 30, y - 46); ctx.stroke()
    elif kind == 'tote':
        ctx.set_line_width(4); ctx.set_source_rgb(*L)
        ctx.move_to(x - 20, y - 68); ctx.curve_to(x - 34, y - 60, x - 38, y - 40, x - 36, y - 30); ctx.stroke()
        ctx.move_to(x - 48, y - 30); ctx.line_to(x - 22, y - 30); ctx.line_to(x - 18, y + 14); ctx.line_to(x - 52, y + 14); ctx.close_path(); _shape(ctx, col, L)

def _bag_front(ctx, kind, hip, col, L, strap):
    """Straps and bags drawn over the torso."""
    x, y = hip
    st = hexc(strap) if strap else L
    if kind == 'backpack':
        ctx.set_line_width(6); ctx.set_source_rgb(*st)
        ctx.move_to(x - 4, y - 72); ctx.curve_to(x + 8, y - 60, x + 10, y - 42, x + 4, y - 26); ctx.stroke()
    elif kind == 'crossbody':
        ctx.set_line_width(5); ctx.set_source_rgb(*st)
        ctx.move_to(x - 12, y - 72); ctx.line_to(x + 22, y - 12); ctx.stroke()
        ctx.set_line_width(4)
        ctx.move_to(x + 12, y - 16); ctx.line_to(x + 38, y - 16); ctx.curve_to(x + 40, y + 4, x + 36, y + 8, x + 25, y + 8)
        ctx.curve_to(x + 14, y + 8, x + 10, y + 4, x + 12, y - 16); ctx.close_path(); _shape(ctx, col, L)
        ctx.set_line_width(3); ctx.move_to(x + 12, y - 8); ctx.line_to(x + 38, y - 8); ctx.stroke()

def draw_head(ctx, hx, hy, t, o, L=hexc('#2B2541'), don=1.0):
    """Haru's head, identical in every pose: face, round glasses, bob hair, then the outfit's hat and headphones."""
    R = 42; phones = hexc(o['phones'])
    ctx.set_line_width(4); ctx.arc(hx, hy, R, 0, 2 * math.pi); _shape(ctx, SKIN, L)
    ctx.save(); ctx.arc(hx, hy, R + 1, 0, 2 * math.pi); ctx.clip()
    ctx.move_to(hx + R + 4, hy - 12); ctx.curve_to(hx + 20, hy - 22, hx - 6, hy - 16, hx - 12, hy - 4)
    ctx.line_to(hx - 14, hy + 30); ctx.line_to(hx - R - 6, hy + 30); ctx.line_to(hx - R - 6, hy - R - 6); ctx.line_to(hx + R + 6, hy - R - 6); ctx.close_path()
    ctx.set_source_rgb(*HAIR); ctx.fill(); ctx.restore()
    ctx.set_source_rgb(*L); ctx.set_line_width(4); ctx.arc(hx, hy, R, 0, 2 * math.pi); ctx.stroke()
    gx, gy2 = hx + 24, hy + 4
    ctx.set_line_width(4); ctx.move_to(gx - 14, gy2 - 2); ctx.line_to(hx - 16, gy2 - 4); ctx.stroke()
    ctx.arc(gx, gy2, 14, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, .45); ctx.fill_preserve(); ctx.set_source_rgb(*L); ctx.stroke()
    ctx.set_line_width(4.2); ctx.set_source_rgb(*BROW); ctx.move_to(gx - 6, gy2 - 17); ctx.curve_to(gx - 2, gy2 - 21, gx + 4, gy2 - 21, gx + 8, gy2 - 18); ctx.stroke(); ctx.set_source_rgb(*L)   # eyebrow
    if (t % 4.0) < 0.12: ctx.move_to(gx - 2, gy2 + 1); ctx.line_to(gx + 6, gy2 + 1); ctx.stroke()
    else: ctx.arc(gx + 2, gy2 + 1, 3.6, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, .45, .55, .45); ctx.arc(gx + 4, gy2 + 22, 7, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(*L); ctx.set_line_width(3); ctx.arc(hx + 30, hy + 26, 6, math.radians(10), math.radians(120)); ctx.stroke()
    if o.get('hat'): _hat(ctx, o['hat'], hx, hy, R, o.get('hat_color', '#D94040'), L, t)
    # outfit: headphones
    _phones(ctx, o.get('phones_style', 'classic'), hx, hy, R, phones, L, don)
    if o.get('shades_up'): shades_on_head(ctx, hx, hy, R, L)


def draw(ctx, cx, gy, t, L=hexc('#2B2541'), outfit='signature', walking=True, phase=None, walk=None, reach=0.0, press=0.0, don=1.0):
    """Draw the mascot standing on ground line gy at x=cx, facing right.
    phase: walk-cycle phase (radians); walk: 0..1 stride amount (0 = standing still);
    reach: 0..1 back hand raised to the headphone; press: 0..1 tap pulse while reaching;
    don: 1 headphones on the head, 0 around the neck (the hand follows the cup while reaching)."""
    o = OUTFITS[outfit]
    if walk is None: walk = 1.0 if walking else 0.0
    walking = walk > 0
    ph = phase if phase is not None else t * 2 * math.pi * 0.85
    bob = 4 * abs(math.cos(ph)) * walk
    hip = (cx, gy - 86 - bob)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    pants, top, phones = hexc(o['bottom']), hexc(o['top']), hexc(o['phones'])

    def limb(x0, y0, a1, l1, a2, l2):
        x1, y1 = x0 + l1 * math.sin(a1), y0 + l1 * math.cos(a1)
        x2, y2 = x1 + l2 * math.sin(a2), y1 + l2 * math.cos(a2)
        ctx.move_to(x0, y0); ctx.line_to(x1, y1); ctx.line_to(x2, y2); ctx.stroke(); return x2, y2

    def leg(p, back):
        a = math.radians(24) * math.sin(p) * walk + (1 - walk) * math.radians(6 if back else -4)
        bend = math.radians(36) * max(0, math.cos(p)) * walk
        ctx.set_line_width(14); ctx.set_source_rgb(*lerp(pants, (.1, .1, .2), .35 if back else 0))
        fx, fy = limb(hip[0], hip[1], a, 44, a - bend, 42)
        ctx.set_line_width(13); ctx.set_source_rgb(*L); ctx.move_to(fx - 5, fy); ctx.line_to(fx + 14, fy); ctx.stroke()
        if o.get('skates'):   # ice skates: white boot cuff + silver blade
            ctx.set_line_width(4); ctx.rectangle(fx - 7, fy - 14, 22, 12); _shape(ctx, (1, 1, 1), L)
            ctx.set_line_width(3); ctx.move_to(fx - 8, fy + 11); ctx.line_to(fx + 20, fy + 11); ctx.curve_to(fx + 26, fy + 11, fx + 26, fy + 4, fx + 22, fy + 4)
            ctx.set_source_rgb(.82, .86, .92); ctx.stroke_preserve(); ctx.set_source_rgb(*L); ctx.set_line_width(1.5); ctx.stroke()
            ctx.set_line_width(3); ctx.set_source_rgb(*L); ctx.move_to(fx - 2, fy + 5); ctx.line_to(fx - 2, fy + 11); ctx.move_to(fx + 12, fy + 5); ctx.line_to(fx + 12, fy + 11); ctx.stroke()

    leg(ph + math.pi, True)
    sh = (cx + 2, hip[1] - 62)
    a_sw = -math.radians(22) * math.sin(ph) * walk
    def back_arm(r):
        # blend the swinging arm into an IK pose touching the headphone cup
        hx_, hy_ = cx + 6, hip[1] - 116
        tx, ty = hx_ - 24 + 6 - 2 * press, hy_ + 10
        if don < 1.0:
            _, _, _, _, _, cx_, cy_ = phones_pose(hx_, hy_, 42, don); tx, ty = cx_ + 4, cy_ + 4
        dx, dy = tx - sh[0], ty - sh[1]; d = min(61.0, math.hypot(dx, dy))
        at = math.atan2(dx, dy); off = math.acos(max(-1, min(1, (32 ** 2 + d ** 2 - 30 ** 2) / (2 * 32 * d))))
        r1 = at + off; ex_, ey_ = sh[0] + 32 * math.sin(r1), sh[1] + 32 * math.cos(r1); r2 = math.atan2(tx - ex_, ty - ey_)
        a1 = a_sw + (r1 - a_sw) * r; a2 = (a_sw + math.radians(18)) + (r2 - a_sw - math.radians(18)) * r
        ctx.set_line_width(12); ctx.set_source_rgb(*lerp(top, (.3, .2, .1), .3 * (1 - r)))
        limb(sh[0], sh[1], a1, 32, a2, 30)
    if reach <= 0: back_arm(0)
    bag = o.get('bag')
    if bag: _bag_back(ctx, bag, hip, hexc(o.get('bag_color', '#E9A23B')), L)
    if o.get('coat'): _coat(ctx, hip, o['top'], L)
    ctx.set_line_width(4)
    ctx.move_to(hip[0] - 26, hip[1] + 8); ctx.curve_to(hip[0] - 30, hip[1] - 40, hip[0] - 24, hip[1] - 72, hip[0] + 2, hip[1] - 74)
    ctx.curve_to(hip[0] + 26, hip[1] - 72, hip[0] + 30, hip[1] - 40, hip[0] + 26, hip[1] + 8); ctx.close_path(); _shape(ctx, top, L)
    ctx.move_to(hip[0] + 4, hip[1] - 30); ctx.line_to(hip[0] + 22, hip[1] - 30); ctx.stroke()
    if o.get('knit'): _knit(ctx, hip, L)
    if bag: _bag_front(ctx, bag, hip, hexc(o.get('bag_color', '#E9A23B')), L, o.get('strap'))
    if o.get('scarf'):   # muffler: wrap round the neck + a tail down the front
        x, y = hip; sc = hexc(o['scarf']); ctx.set_line_width(3)
        ctx.move_to(x + 6, y - 66); ctx.line_to(x + 18, y - 34); ctx.line_to(x + 6, y - 32); ctx.line_to(x - 2, y - 62); ctx.close_path(); _shape(ctx, sc, L)
        ctx.move_to(x - 22, y - 80); ctx.curve_to(x - 10, y - 66, x + 16, y - 64, x + 26, y - 78); ctx.line_to(x + 24, y - 66); ctx.curve_to(x + 12, y - 54, x - 12, y - 56, x - 24, y - 68); ctx.close_path(); _shape(ctx, sc, L)
        ctx.set_line_width(4)
    leg(ph, False)
    # head (fixed identity) + hat + headphones
    hx, hy, R = cx + 6, hip[1] - 116, 42
    draw_head(ctx, hx, hy, t, o, L, don)
    if reach > 0: back_arm(_smooth(reach))
    # outfit: front arm + prop
    ctx.set_line_width(12); ctx.set_source_rgb(*top)
    ex, ey = limb(sh[0], sh[1], math.radians(10), 30, math.radians(-75), 28)
    MITTEN[0] = o.get('mitten'); _prop(ctx, o['prop'], ex, ey, t, L, o.get('sleeve', '#C68B59')); MITTEN[0] = None
    return (hx, hy, R)
