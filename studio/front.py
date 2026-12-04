"""Haru seen from the front (PLAY LIST 05: cafe window, park bench, photo booth).
Same identity as the side view in character.py: round face, round glasses, brown bob, outfit headphones.
front(c, x, hy, t, o, ...) draws Haru with the head centre at (x, hy), unscaled units (head radius 42)."""
import math
import cairo
import character as ch

hx_, lerp = ch.hexc, ch.lerp
L = hx_('#2B2541')
SKIN, HAIR = ch.SKIN, ch.HAIR

def _sh(c, fill, lw=4):
    c.set_line_width(lw); c.set_source_rgb(*fill); c.fill_preserve(); c.set_source_rgb(*L); c.stroke()

def _cup_pos(x, hy, side, don):
    """headphone cup centre: on the ear (don=1) or resting on the collar (don=0)"""
    on = (x + side * 47, hy + 4); off = (x + side * 30, hy + 54)
    return lerp(off, on, don)

def head(c, x, hy, t, o, don=1.0, tilt=0.0, blink=True):
    R = 42; phones = hx_(o['phones'])
    c.save(); c.translate(x, hy); c.rotate(tilt); c.translate(-x, -hy)
    # short cut (same hair as the side view): covers the top and the back, sides cut short above the headphones
    c.set_line_width(4)
    c.move_to(x - R - 2, hy + 2); c.curve_to(x - R - 6, hy - 26, x - R + 4, hy - R - 8, x, hy - R - 8)
    c.curve_to(x + R - 4, hy - R - 8, x + R + 6, hy - 26, x + R + 2, hy + 2)
    c.curve_to(x + R - 4, hy + 6, x + R - 8, hy + 2, x + R - 10, hy - 4); c.line_to(x - R + 10, hy - 4)
    c.curve_to(x - R + 8, hy + 2, x - R + 4, hy + 6, x - R - 2, hy + 2); c.close_path(); _sh(c, HAIR)
    # face
    c.save(); c.translate(x, hy + 2); c.scale(1, 1.02); c.arc(0, 0, R - 4, 0, 2 * math.pi); c.restore(); _sh(c, SKIN)
    # bangs
    c.save(); c.translate(x, hy + 2); c.scale(1, 1.02); c.arc(0, 0, R - 4, 0, 2 * math.pi); c.restore(); c.clip()
    c.move_to(x - R - 4, hy - R); c.line_to(x + R + 4, hy - R); c.line_to(x + R + 4, hy - 12)
    c.curve_to(x + 30, hy - 20, x + 20, hy - 16, x + 12, hy - 22); c.curve_to(x + 2, hy - 15, x - 10, hy - 18, x - 16, hy - 23)
    c.curve_to(x - 24, hy - 15, x - 34, hy - 16, x - R - 4, hy - 10); c.close_path()
    c.set_source_rgb(*HAIR); c.fill(); c.reset_clip()
    c.save(); c.translate(x, hy + 2); c.scale(1, 1.02); c.arc(0, 0, R - 4, 0, 2 * math.pi); c.restore(); c.set_line_width(4); c.set_source_rgb(*L); c.stroke()
    # round glasses + eyes
    for s in (-1, 1):
        gx = x + s * 17
        c.arc(gx, hy + 6, 13, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, .45); c.fill_preserve(); c.set_source_rgb(*L); c.set_line_width(3.6); c.stroke()
        if blink and (t % 4.0) < 0.12: c.move_to(gx - 4, hy + 7); c.line_to(gx + 4, hy + 7); c.set_line_width(3); c.stroke()
        else: c.arc(gx, hy + 7, 3.4, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(1, .45, .55, .45); c.arc(x + s * 25, hy + 25, 6.5, 0, 2 * math.pi); c.fill(); c.set_source_rgb(*L)
    c.set_line_width(5); c.set_source_rgb(*ch.BROW)                # eyebrows
    for s_ in (-1, 1):
        bx, by = x + s_ * 17, hy - 12; c.move_to(bx - s_ * 7, by); c.curve_to(bx - s_ * 3, by - 5, bx + s_ * 3, by - 5, bx + s_ * 8, by - 1); c.stroke()
    c.set_source_rgb(*L)
    c.set_line_width(3); c.move_to(x - 4, hy + 5); c.line_to(x + 4, hy + 5); c.stroke()
    c.move_to(x - 30, hy + 4); c.line_to(x - R + 2, hy + 2); c.move_to(x + 30, hy + 4); c.line_to(x + R - 2, hy + 2); c.stroke()
    c.arc(x, hy + 22, 7, math.radians(25), math.radians(155)); c.stroke()
    if o.get('hat') == 'beanie':
        col = hx_(o.get('hat_color', '#D94040'))
        c.move_to(x - R - 4, hy - 12); c.curve_to(x - R, hy - R - 34, x + R, hy - R - 34, x + R + 4, hy - 12); c.close_path(); _sh(c, col)
        c.set_line_width(2.5)
        for dx in (-24, -8, 8, 24): c.move_to(x + dx, hy - R - 10); c.line_to(x + dx, hy - 24); c.stroke()
        c.move_to(x - R - 6, hy - 6); c.curve_to(x - R, hy - 30, x + R, hy - 30, x + R + 6, hy - 6); c.line_to(x + R + 6, hy + 4)
        c.curve_to(x + R, hy - 16, x - R, hy - 16, x - R - 6, hy + 4); c.close_path(); _sh(c, lerp(col, (.1, .1, .15), .18))
        for k in range(10):
            a = k * 2 * math.pi / 10; c.arc(x + 11 * math.cos(a), hy - R - 28 + 11 * math.sin(a), 6, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill()
        c.arc(x, hy - R - 28, 11, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(*L); c.set_line_width(2.5); c.stroke()
    # headphones: slim silver band over the top, big round cups seen edge-on
    pl, pr = _cup_pos(x, hy, -1, don), _cup_pos(x, hy, 1, don)
    by = hy - 2 - (R + 12) * don + 40 * (1 - don)
    for w_, col in ((7, L), (3.5, (.86, .88, .92))):
        c.set_line_width(w_); c.set_source_rgb(*col)
        if don > .5: c.move_to(pl[0], pl[1] - 18); c.curve_to(pl[0] - 2, by - 20, pr[0] + 2, by - 20, pr[0], pr[1] - 18)
        else: c.move_to(pl[0], pl[1] + 10); c.curve_to(pl[0] + 6, pl[1] + 30, pr[0] - 6, pr[1] + 30, pr[0], pr[1] + 10)
        c.stroke()
    for s, (px, py) in ((-1, pl), (1, pr)):
        c.save(); c.translate(px, py); c.scale(.62, 1)
        c.arc(0, 0, 21, 0, 2 * math.pi); c.restore(); _sh(c, phones, 3)
        c.save(); c.translate(px + s * 3, py); c.scale(.3, .8); c.arc(0, 0, 14, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(1, .96, .88); c.fill_preserve(); c.set_source_rgb(*L); c.set_line_width(2); c.stroke()
    c.restore()

def _limb(c, a, b, d, col, w=12, back=False):
    """two-segment limb from a via d to b, coloured col, with an outline"""
    for lw, cc in ((w + 6, L), (w, col)):
        c.set_line_width(lw); c.set_source_rgb(*cc); c.move_to(*a); c.line_to(*d); c.line_to(*b); c.stroke()

def _elbow(a, b, out, l1=32, l2=30):
    """elbow point between shoulder a and hand b, bent outwards (out = +1 right, -1 left)"""
    dx, dy = b[0] - a[0], b[1] - a[1]; d = max(1e-3, min(l1 + l2 - .5, math.hypot(dx, dy)))
    k = (l1 ** 2 - l2 ** 2 + d ** 2) / (2 * d); h = math.sqrt(max(0.0, l1 ** 2 - k ** 2))
    ux, uy = dx / d, dy / d; mx, my = a[0] + ux * k, a[1] + uy * k
    ex, ey = mx - uy * h, my + ux * h
    if (ex - (a[0] + b[0]) / 2) * out < 0: ex, ey = mx + uy * h, my - ux * h
    return ex, ey

def front(c, x, hy, t, o, s=1.0, legs='sit', hands=None, don=1.0, reach=0.0, press=0.0, prop=None, tilt=0.0, seat_y=None):
    """legs: 'sit' (on a seat at hip height, knees towards us), 'stand', or 'none' (cut off below the waist).
    hands: ((lx, ly), (rx, ry)) relative to the head centre, unscaled; default: both on the lap.
    reach/press: the right hand taps the right headphone cup (song-change ritual). prop: 'hot' cup held in both hands."""
    o = ch.OUTFITS[o] if isinstance(o, str) else o
    top, pants = hx_(o['top']), hx_(o['bottom'])
    c.save(); c.translate(x, hy); c.scale(s, s); c.translate(-x, -hy)
    hip_y = hy + 116; sh_y = hy + 50
    sl, sr = (x - 28, sh_y), (x + 28, sh_y)
    if hands is None: hands = ((-14, 112), (14, 112)) if legs == 'sit' else ((-34, 124), (34, 124))
    hl = (x + hands[0][0], hy + hands[0][1]); hr = (x + hands[1][0], hy + hands[1][1])
    if reach > 0:
        cp = _cup_pos(x, hy, 1, don); tap = (cp[0] + 10 - 2 * press, cp[1] + 6)
        hr = lerp(hr, tap, reach)
    # legs
    if legs == 'sit':
        for sx in (-1, 1):
            kx = x + sx * 16
            c.rectangle(kx - 12, hip_y + 22, 24, 50); _sh(c, pants)
            c.set_line_width(4); c.move_to(kx - 15, hip_y - 6); c.line_to(kx + 15, hip_y - 6); c.line_to(kx + 15, hip_y + 24); c.line_to(kx - 15, hip_y + 24); c.close_path(); _sh(c, lerp(pants, (1, 1, 1), .12))
            c.save(); c.translate(kx + sx * 2, hip_y + 74); c.scale(1.25, .7); c.arc(0, 0, 12, 0, 2 * math.pi); c.restore(); _sh(c, L, 2)
    elif legs == 'stand':
        for sx in (-1, 1):
            kx = x + sx * 13
            c.rectangle(kx - 12, hip_y - 4, 24, 86); _sh(c, pants)
            c.save(); c.translate(kx + sx * 3, hip_y + 86); c.scale(1.3, .7); c.arc(0, 0, 12, 0, 2 * math.pi); c.restore(); _sh(c, L, 2)
    # coat hem / torso
    c.set_line_width(4)
    bot = hip_y + (30 if o.get('coat') else 6)
    c.move_to(x - 30, sh_y - 4); c.curve_to(x - 20, sh_y - 10, x + 20, sh_y - 10, x + 30, sh_y - 4)
    c.curve_to(x + 36, sh_y + 30, x + 36, bot - 30, x + 34, bot); c.line_to(x - 34, bot); c.curve_to(x - 36, bot - 30, x - 36, sh_y + 30, x - 30, sh_y - 4)
    c.close_path(); _sh(c, top)
    d = o.get('detail')
    if o.get('coat'):
        c.set_line_width(3); c.move_to(x, sh_y); c.line_to(x, bot); c.stroke()
        for yy in (sh_y + 26, sh_y + 50, sh_y + 74): c.rectangle(x + 5, yy - 3, 9, 6); _sh(c, (.96, .9, .78), 2.5)
    elif d == 'buttons' or o.get('knit'):
        c.save(); c.set_source_rgba(*L, .3); c.set_line_width(2.2)
        for dx in (-16, 14):
            for k in range(5):
                yy = sh_y + 8 + k * 13; c.move_to(x + dx - 4, yy); c.curve_to(x + dx + 4, yy + 3, x + dx + 4, yy + 8, x + dx - 4, yy + 11); c.stroke()
        c.restore()
    # neckline / scarf
    if o.get('scarf'):
        sc = hx_(o['scarf'])
        c.move_to(x - 26, sh_y - 8); c.curve_to(x - 10, sh_y + 8, x + 10, sh_y + 8, x + 26, sh_y - 8); c.line_to(x + 24, sh_y + 6)
        c.curve_to(x + 10, sh_y + 20, x - 10, sh_y + 20, x - 24, sh_y + 6); c.close_path(); _sh(c, sc, 3)
        c.move_to(x + 6, sh_y + 12); c.line_to(x + 16, sh_y + 52); c.line_to(x + 4, sh_y + 54); c.line_to(x - 2, sh_y + 14); c.close_path(); _sh(c, sc, 3)
    else:
        c.move_to(x - 12, sh_y - 8); c.curve_to(x - 6, sh_y + 6, x + 6, sh_y + 6, x + 12, sh_y - 8); c.set_line_width(3); c.set_source_rgb(*L); c.stroke()
    # arms (shoulder -> elbow -> hand) and mittens
    mit = hx_(ch.MITTEN[0]) if ch.MITTEN[0] else SKIN
    for sp, hp, out in ((sl, hl, -1), (sr, hr, 1)):
        e = _elbow(sp, hp, out); _limb(c, sp, hp, e, top, 12)
    if prop == 'hot':
        cx_, cy_ = (hl[0] + hr[0]) / 2, (hl[1] + hr[1]) / 2 - 10
        c.move_to(cx_ - 13, cy_ - 22); c.line_to(cx_ + 13, cy_ - 22); c.line_to(cx_ + 10, cy_ + 14); c.line_to(cx_ - 10, cy_ + 14); c.close_path(); _sh(c, (1, 1, 1), 3)
        c.rectangle(cx_ - 12, cy_ - 8, 24, 12); _sh(c, hx_(o.get('sleeve', '#C68B59')), 2.5)
        c.rectangle(cx_ - 15, cy_ - 28, 30, 7); _sh(c, hx_('#F4F0FA'), 2.5)
    for hp in (hl, hr):
        c.arc(hp[0], hp[1], 8, 0, 2 * math.pi); _sh(c, mit, 3)
    head(c, x, hy, t, o, don, tilt)
    c.restore()
    return hy
