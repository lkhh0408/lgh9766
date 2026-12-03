"""PLAY LIST 05 world (--world diary): "하루(Haru)와의 겨울 다이어리".
Every song is one day in Haru's winter diary, with its own place, way of moving and outfit.
Between songs Haru taps the headphones, the play bubble pops, then a diary page slides over the screen
(DAY number + place) and lifts on the next day. Opening: headphones go on; ending: they come off.
Same interface as xmas_world.XRide: frame(t) -> (PIL RGB, night 0..1 for the UI, name-tag y offset, bubble alpha)."""
import json, math, os, random
import cairo, numpy as np
from PIL import Image, ImageDraw, ImageFont
import character as ch
from mobility import mob
import xmas_rides as R

W, H = 1920, 1080
HEAD_Y0 = 658            # head centre of the standard walking Haru (render_video puts the name tag relative to it)
HX = 826                 # head x of Haru in every scene (the name tag is drawn there)
hx, lerp = ch.hexc, ch.lerp
L = hx('#2B2541')
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'fonts')

def sm(u):
    u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
def C(v): return hx(v) if isinstance(v, str) else v
def shp(c, fill, lw=4, a=1.0):
    c.set_line_width(lw); c.set_source_rgba(*C(fill), a); c.fill_preserve(); c.set_source_rgba(*L, a); c.stroke()
def rr(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()
def box(c, x, y, w, h, fill, lw=4, r=0):
    if r: rr(c, x, y, w, h, r)
    else: c.rectangle(x, y, w, h)
    shp(c, fill, lw)
def line(c, pts, lw=4, col=None, a=1.0):
    c.set_line_width(lw); c.set_source_rgba(*(C(col) if col else L), a); c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.stroke()
def text(c, s, x, y, size, col=L, bold=True, a=1.0, center=False):
    c.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size); c.set_source_rgba(*C(col), a)
    if center: x -= c.text_extents(s).x_advance / 2
    c.move_to(x, y); c.show_text(s); c.new_path()
def glow(c, x, y, r, col=(1, .86, .5), a=.55):
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *C(col), a); g.add_color_stop_rgba(1, *C(col), 0)
    c.set_source(g); c.arc(x, y, r, 0, 6.3); c.fill()
def vgrad(c, y0, y1, stops, x0=0, x1=W):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for k, col in enumerate(stops): g.add_color_stop_rgb(k / max(1, len(stops) - 1), *C(col))
    c.rectangle(x0, y0, x1 - x0, y1 - y0); c.set_source(g); c.fill()
def mix(a, b, u): return lerp(C(a), C(b), max(0.0, min(1.0, u)))

# ---------------------------------------------------------------- soft pastel effects
def snow(c, t, n=160, speed=1.0, seed=3, scroll=0.0, a=1.0, y1=H):
    r = random.Random(seed)
    for _ in range(n):
        x0, y0, sp, sz, ph = r.uniform(0, W + 200), r.uniform(0, y1), r.uniform(35, 90), r.uniform(2, 6), r.uniform(0, 6.3)
        y = (y0 + t * sp * speed) % (y1 + 40) - 20; x = (x0 - scroll * .4 * (sz / 6) + 16 * math.sin(t * .7 * speed + ph)) % (W + 200) - 100
        c.arc(x, y, sz, 0, 6.3); c.set_source_rgba(1, 1, 1, (.5 + .08 * sz) * a); c.fill()
def bokeh(c, t, n=26, cols=('#FFC2D6', '#FFE6A8', '#CFE0FF', '#E5D4FF'), seed=5, y0=60, y1=700, a=.35, scroll=0.0, f=.15, rmax=46):
    r = random.Random(seed)
    for k in range(n):
        x = (r.uniform(0, W + 300) - scroll * f) % (W + 300) - 150; y = r.uniform(y0, y1); rad = r.uniform(14, rmax)
        al = a * (.6 + .4 * math.sin(t * .9 + k))
        c.arc(x, y, rad, 0, 6.3); c.set_source_rgba(*C(cols[k % len(cols)]), al); c.fill()
        c.arc(x, y, rad, 0, 6.3); c.set_source_rgba(1, 1, 1, al * .5); c.set_line_width(2); c.stroke()
def heart(c, x, y, s, col='#FF7AA8', a=1.0, outline=True):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(0, 12); c.curve_to(-24, -4, -12, -22, 0, -9); c.curve_to(12, -22, 24, -4, 0, 12); c.close_path(); c.restore()
    c.set_source_rgba(*C(col), a); c.fill_preserve()
    if outline: c.set_source_rgba(*L, a); c.set_line_width(2.5); c.stroke()
    else: c.new_path()
def sparkle(c, x, y, s, a=1.0, col=(1, 1, 1)):
    c.save(); c.translate(x, y); c.scale(s, s); c.move_to(0, -12)
    for k in range(4):
        ang = k * math.pi / 2; c.curve_to(2 * math.sin(ang + .8), -2 * math.cos(ang + .8), 2 * math.sin(ang + .8), -2 * math.cos(ang + .8), 12 * math.sin(ang + math.pi / 2), -12 * math.cos(ang + math.pi / 2))
    c.close_path(); c.restore(); c.set_source_rgba(*C(col), a); c.fill()
def floaters(c, t, x, y, a, kind='heart', n=5, spread=170, cols=('#FF7AA8', '#FFB3CF', '#FF9EC4')):
    """hearts / sparkles drifting up around Haru (chorus)"""
    if a < .02: return
    for j in range(n):
        ph = (t * .45 + j / n) % 1; px = x - spread / 2 + spread * ((j * .37) % 1) + 14 * math.sin(t * 2 + j); py = y - 220 * ph
        al = a * math.sin(math.pi * ph)
        if kind == 'heart': heart(c, px, py, .8 + .3 * (j % 3) * .5, cols[j % len(cols)], al)
        else: sparkle(c, px, py, 1 + .4 * (j % 2), al, (1, .97, .85))
def string_lights(c, x0, x1, y, sag, t, cols=('#FFD36E', '#FFB3CF', '#BFE3FF', '#FFF1C9'), n=12, lit=1.0):
    c.set_line_width(2.5); c.set_source_rgb(*L); c.move_to(x0, y); c.curve_to(x0 + (x1 - x0) / 3, y + sag, x0 + 2 * (x1 - x0) / 3, y + sag, x1, y); c.stroke()
    for k in range(1, n):
        u = k / n; px = x0 + (x1 - x0) * u; py = y + sag * 4 * u * (1 - u) * .75 + 6
        col = C(cols[k % len(cols)])
        if lit > 0: glow(c, px, py, 20, col, .45 * lit * (.8 + .2 * math.sin(t * 3 + k)))
        c.arc(px, py, 5.5, 0, 6.3); c.set_source_rgb(*mix(col, (1, 1, 1), .2)); c.fill_preserve(); c.set_source_rgb(*L); c.set_line_width(2); c.stroke()
def puff(c, x, y, t, every=3.2, a=.8):
    """breath in the cold"""
    u = (t % every) / 1.4
    if u < 1:
        for k in range(3):
            c.arc(x + 18 * u + k * 9 * u, y - 10 * u - k * 4, 6 + 10 * u, 0, 6.3); c.set_source_rgba(1, 1, 1, a * (1 - u) * .7); c.fill()
def steam(c, x, y, t, n=2, h=40, a=.85):
    c.save(); c.set_source_rgba(1, 1, 1, a); c.set_line_width(3.5)
    for i in range(n):
        dx = (i - (n - 1) / 2) * 12; s = math.sin(t * 3 + i)
        c.move_to(x + dx, y); c.curve_to(x + dx + 6 * s, y - h * .3, x + dx - 6 * s, y - h * .6, x + dx, y - h); c.stroke()
    c.restore()

# ---------------------------------------------------------------- city pieces
def building(c, x, base, w, h, col, win='#FFF4D6', lit=0.0, seed=0, roof=None, rows=None):
    box(c, x, base - h, w, h, col)
    if roof: box(c, x - 6, base - h - 14, w + 12, 14, roof)
    r = random.Random(seed); cols = max(1, int((w - 20) / 34)); nr = rows or max(1, int((h - 30) / 46))
    for i in range(cols):
        for j in range(nr):
            wx, wy = x + 14 + i * ((w - 28) / cols), base - h + 18 + j * 46
            on = lit > 0 and r.random() < .7
            col_w = mix(mix(col, '#FFFFFF', .55), win, lit) if on else mix(col, '#FFFFFF', .55)
            box(c, wx, wy, (w - 28) / cols - 10, 26, col_w, 2.5)
            if on and lit > .4: glow(c, wx + 10, wy + 13, 22, C(win), .25 * lit)
def skyline(c, scroll, f, base, cols, lit=0.0, seed=1, hmin=160, hmax=380, wmin=110, wmax=200, period=2600):
    r = random.Random(seed); x = 0; items = []
    while x < period:
        w = r.uniform(wmin, wmax); items.append((x, w, r.uniform(hmin, hmax), cols[r.randrange(len(cols))], r.randrange(999))); x += w + r.uniform(0, 30)
    off = (scroll * f) % period
    for rep in (0, 1):
        for x0, w, h, col, sd in items:
            sx = x0 - off + rep * period
            if -w < sx < W + w: building(c, sx, base, w, h, col, lit=lit, seed=sd)
def tree(c, x, base, s=1.0, col='#9ED9B5', snow_cap=True, lights=0.0, t=0.0):
    box(c, x - 8 * s, base - 60 * s, 16 * s, 60 * s, '#B98A64', 3)
    for k, (yy, rw) in enumerate(((150, 52), (110, 66), (70, 78))):
        c.move_to(x, base - (yy + 60) * s); c.line_to(x + rw * s, base - (yy - 30) * s); c.line_to(x - rw * s, base - (yy - 30) * s); c.close_path(); shp(c, col, 3.5)
    if snow_cap:
        c.move_to(x, base - 210 * s); c.line_to(x + 22 * s, base - 178 * s); c.line_to(x - 22 * s, base - 178 * s); c.close_path(); shp(c, '#FFFFFF', 3)
    if lights:
        for k in range(9):
            glow(c, x + (k % 3 - 1) * 34 * s, base - (90 + 40 * (k // 3)) * s, 14, ('#FFD36E', '#FFB3CF', '#BFE3FF')[k % 3], .7 * lights * (.7 + .3 * math.sin(t * 3 + k)))
def lamp(c, x, base, on=1.0, h=300, col='#3E3A5E'):
    line(c, [(x, base), (x, base - h)], 8, col); line(c, [(x, base - h), (x + 30, base - h - 10)], 6, col)
    if on > 0: glow(c, x + 34, base - h + 10, 90, (1, .88, .6), .5 * on)
    box(c, x + 18, base - h - 14, 34, 24, mix('#FFF4D6', '#FFE08A', on), 3, 8)
def npc(c, x, gy, t, look, pose='stand', face=-1, s=.92, walk=False, nf=lambda v: v):
    import props
    if walk: gy -= 3 * abs(math.sin(t * 5 + x * .01))
    props.npc(c, x, gy, t, L, look, pose, face, s, 0.0, nf)
LOOKS = [dict(skin=0, hair=1, top='#F7A8B8', style='long'), dict(skin=1, hair=0, top='#9DB8F5', style='short'),
         dict(skin=2, hair=2, top='#F5D48A', style='bun'), dict(skin=0, hair=3, top='#B9E4C9', style='short'),
         dict(skin=1, hair=1, top='#D7C2F5', style='long'), dict(skin=2, hair=0, top='#F2B9A0', style='short')]
def ground(c, gy, col, scroll=0.0, dash=True, period=140, dcol=None):
    c.rectangle(0, gy, W, H - gy); c.set_source_rgb(*C(col)); c.fill()
    line(c, [(0, gy), (W, gy)], 4)
    if dash:
        for k in range(-1, W // period + 2):
            x = k * period - scroll % period; line(c, [(x, gy + 44), (x + 60, gy + 44)], 3, dcol)

# ---------------------------------------------------------------- props in Haru's hand
_orig_prop = ch._prop
def _prop(ctx, kind, ex, ey, t, Lc, sleeve):
    hxp, hyp = ex - 2, ey - 8           # hand position used by the original props
    if kind == 'none': pass
    elif kind == 'bouquet':
        for k, (dx, dy, col) in enumerate(((-4, -40, '#FF9EC4'), (12, -48, '#FFFFFF'), (-18, -50, '#FFD36E'), (4, -62, '#FF7AA8'), (-12, -66, '#E5D4FF'))):
            ctx.arc(hxp + dx, hyp + dy, 11, 0, 6.3); shp(ctx, col, 3)
            ctx.arc(hxp + dx, hyp + dy, 4, 0, 6.3); ctx.set_source_rgb(*hx('#FFD36E')); ctx.fill()
        ctx.move_to(hxp - 24, hyp - 40); ctx.line_to(hxp + 22, hyp - 40); ctx.line_to(hxp + 6, hyp + 14); ctx.line_to(hxp - 8, hyp + 14); ctx.close_path(); shp(ctx, '#F6E7D2', 3)
        ctx.move_to(hxp - 10, hyp - 6); ctx.line_to(hxp + 8, hyp - 6); ctx.set_line_width(4); ctx.set_source_rgb(*hx('#FF7AA8')); ctx.stroke()
    elif kind == 'bags':
        for dx, col in ((-14, '#E8C9A0'), (8, '#F3DDBA')):
            box(ctx, hxp + dx - 12, hyp + 4, 26, 34, col, 3)
            ctx.arc(hxp + dx + 1, hyp + 4, 8, math.pi, 0); ctx.set_line_width(3); ctx.set_source_rgb(*L); ctx.stroke()
        ctx.arc(hxp - 14, hyp - 2, 6, 0, 6.3); shp(ctx, '#E9A96B', 2.5)      # baguette tip
    elif kind == 'box':
        box(ctx, hxp - 30, hyp - 46, 60, 48, '#E3B98A', 3.5); line(ctx, [(hxp - 30, hyp - 30), (hxp + 30, hyp - 30)], 3)
        box(ctx, hxp - 8, hyp - 46, 16, 16, '#F6E7D2', 2.5)
    elif kind == 'tteok':
        ctx.move_to(hxp - 12, hyp - 30); ctx.line_to(hxp + 12, hyp - 30); ctx.line_to(hxp + 9, hyp + 2); ctx.line_to(hxp - 9, hyp + 2); ctx.close_path(); shp(ctx, '#FFFFFF', 3)
        for k in range(3): ctx.arc(hxp - 6 + k * 6, hyp - 32, 5, 0, 6.3); shp(ctx, '#F0554A', 2)
        line(ctx, [(hxp + 2, hyp - 30), (hxp + 10, hyp - 56)], 3, '#C89B6D')
    elif kind == 'phone':
        box(ctx, hxp - 6, hyp - 34, 18, 30, '#E5D4FF', 3, 4)
    elif kind == 'luggage_handle':
        pass
    else:
        return _orig_prop(ctx, kind, ex, ey, t, Lc, sleeve)
    ctx.arc(hxp, hyp, 8, 0, 2 * math.pi); shp(ctx, hx(ch.MITTEN[0]) if ch.MITTEN[0] else ch.SKIN, 3.2)
ch._prop = _prop

# ---------------------------------------------------------------- Haru
def haru_walk(c, x, gy, t, o, walk=1.0, phase=None, s=1.2, g=None):
    g = g or {}
    c.save(); c.translate(x, gy); c.scale(s, s)
    ch.draw(c, 0, 0, t, outfit=o, walk=walk, phase=phase if phase is not None else t * 2 * math.pi * .85, reach=g.get('reach', 0), press=g.get('press', 0), don=g.get('don', 1))
    c.restore()
    bob = 4 * abs(math.cos(phase if phase is not None else t * 2 * math.pi * .85)) * walk
    return gy - (202 + bob) * s
def haru_pose(c, hip, t, o, feet, hands, s=1.0, g=None, lean=0.0, head_dy=0.0):
    """posed Haru (sitting, holding on): hip, feet and hands relative to hip, in unscaled units"""
    g = g or {}
    c.save(); c.translate(*hip); c.scale(s, s)
    R.pose(c, (0, 0), t, o, feet, hands, lean=lean, don=g.get('don', 1), reach=g.get('reach', 0), press=g.get('press', 0), head_dy=head_dy)
    c.restore()
    return hip[1] - (116 - head_dy) * s
def sit_x(s): return HX - 6 * s      # hip x so that the head lands on HX
SIT_FEET = ((34, 84), (48, 86)); LAP = ((34, -10), (44, -6))
def blush(c, hy, s=1.0, a=.6):
    c.arc(HX + 28 * s, hy + 24 * s, 10 * s, 0, 6.3); c.set_source_rgba(1, .45, .6, a); c.fill()

OUT = {}
def outfit(name, **kw):
    kw.setdefault('phones_style', 'retro'); kw.setdefault('prop', 'none'); ch.OUTFITS[name] = kw; OUT[name] = kw; return name

def ktext(c, s, x, y, size, col=L, a=1.0, center=False):
    c.select_font_face('NanumSquareRound', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size); c.set_source_rgba(*C(col), a)
    if center: x -= c.text_extents(s).x_advance / 2
    c.move_to(x, y); c.show_text(s); c.new_path()

HAND = [None]   # device position of Haru's front hand, captured while the prop is drawn
_p2 = ch._prop
def _prop_capture(ctx, kind, ex, ey, t, Lc, sleeve):
    HAND[0] = ctx.user_to_device(ex - 2, ey - 8); return _p2(ctx, kind, ex, ey, t, Lc, sleeve)
ch._prop = _prop_capture

class K:
    """per-frame context for a scene"""
    def __init__(self, **kw): self.__dict__.update(kw)

def move_amount(ts, dur, ramp=.8):
    return min(sm(ts / ramp), 1 - sm((ts - (dur - ramp)) / ramp)) if 0 <= ts <= dur else 0.0
def travel(ts, dur, ramp=.8):
    """distance (in seconds of full speed) covered with a soft start and a soft stop"""
    def S(x):
        if x <= 0: return 0.0
        v = min(1.0, x / ramp); return ramp * (v ** 3 - v ** 4 / 2) + max(0.0, x - ramp)
    ts = max(0.0, min(dur, ts)); return S(ts) - S(ts - (dur - ramp))

# ================================================================ the twenty days
# each scene: fn(c, k) -> (head_y, night). k.ts seconds into the song (negative in the pre-roll, > dur in the gap),
# k.dur, k.u (0..1), k.t (absolute time), k.g (reach/press/don), k.cha (chorus 0..1), k.o (outfit), k.sec (section starts)

def s81(c, k):   # Slow mo: snowy crosswalk, the world slows down in the chorus
    slow = 1 - .7 * k.cha; ts = k.ts; wait = 3.0
    mv = move_amount(ts - wait, k.dur - wait); pos = 150 * travel(ts - wait, k.dur - wait)
    vgrad(c, 0, 860, ('#BFD9F7', '#F9DCE8', '#FFF1EA'))
    glow(c, 1500, 220, 260, (1, .95, .85), .5)
    skyline(c, pos, .18, 700, ('#D8E2F5', '#E9DDF5', '#F5E1EA'), seed=81, hmin=200, hmax=420)
    skyline(c, pos, .55, 860, ('#F7C9D6', '#CFE0FF', '#FFE6B8', '#D9F0E2'), seed=82, hmin=180, hmax=300, wmin=170, wmax=260)
    ground(c, 860, '#F3EEF7', pos, dash=False)
    c.rectangle(0, 900, W, 180); c.set_source_rgb(*hx('#DCD8E8')); c.fill(); line(c, [(0, 900), (W, 900)], 4)
    for j in range(-1, 20):                       # zebra stripes of the long crosswalk
        x = j * 120 - pos % 120; c.rectangle(x, 912, 70, 168); c.set_source_rgb(*hx('#F4F1F9')); c.fill()
    sx = 1180 - pos                                # pedestrian signal by the kerb where Haru waits
    if sx > -200:
        line(c, [(sx, 860), (sx, 560)], 10, '#5B5876'); box(c, sx - 34, 520, 68, 96, '#3E3A5E', 4, 10)
        green = ts > wait - .3
        c.arc(sx, 548, 16, 0, 6.3); c.set_source_rgb(*(hx('#FF6B7A') if not green else hx('#57524F'))); c.fill()
        c.arc(sx, 590, 16, 0, 6.3); c.set_source_rgb(*(hx('#6FE3A8') if green else hx('#57524F'))); c.fill()
        if green: glow(c, sx, 590, 60, hx('#6FE3A8'), .5)
    for j, lk in enumerate(LOOKS[:4]):            # people crossing the other way, in slow motion in the chorus
        x = (1900 + j * 520 - pos * 1.0 - k.t * 50 * slow) % 2400 - 200
        npc(c, x, 880, k.t * slow, lk, face=-1, s=.9, walk=True)
    hy = haru_walk(c, 820, 880, k.t, k.o, walk=mv * (1 - .5 * k.cha), g=k.g, phase=2 * math.pi * .85 * (pos / 150 + 0.0))
    snow(c, k.t * slow, 180, 1.0, scroll=pos)
    if k.cha > .02:   # soft white slow-motion glow at the edges + sparkles
        g = cairo.RadialGradient(W / 2, H / 2, 300, W / 2, H / 2, 1100); g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(1, 1, .9, .95, .55 * k.cha)
        c.set_source(g); c.paint()
        floaters(c, k.t, HX, hy - 40, k.cha, 'sparkle', 6, 260)
    return hy, 0.0

def s82(c, k):   # Crush on Me: glass elevator in a mall atrium
    up = 380 * (1.5 - 1.5 * math.cos(2 * math.pi * max(0, k.ts) / 46.0))
    vgrad(c, 0, H, ('#FFF3F7', '#FDE6EE'))
    shops = (('FLOWERS', '#FFB3CF'), ('CAFE', '#CFE0FF'), ('GIFTS', '#FFE6A8'), ('BOOKS', '#D9F0E2'), ('BAKERY', '#E5D4FF'))
    for fl in range(-2, 7):
        y = 900 - fl * 380 + up
        if y < -400 or y > H + 400: continue
        c.rectangle(0, y, W, 26); c.set_source_rgb(*hx('#F4E9EF')); c.fill(); line(c, [(0, y), (W, y)], 4)
        for j in range(4):
            x = 80 + j * 470 + (fl % 2) * 120; nm, col = shops[(fl + j) % 5]
            if 560 < x + 300 and x < 1100: continue           # behind the elevator shaft
            box(c, x, y - 300, 330, 270, '#FFFFFF', 4, 6); box(c, x, y - 300, 330, 60, col, 4, 6)
            text(c, nm, x + 165, y - 258, 30, L, center=True)
            box(c, x + 30, y - 220, 120, 180, mix(col, '#FFFFFF', .6), 3); box(c, x + 180, y - 220, 120, 190, mix(col, '#FFFFFF', .7), 3)
        string_lights(c, 0, W, y - 360, 40, k.t, n=18)
        text(c, f'{fl + 1}F', 1500, y - 320, 26, '#B98AA8')
    line(c, [(600, 0), (600, H)], 6, '#E9D8E4'); line(c, [(1060, 0), (1060, H)], 6, '#E9D8E4')
    # cab
    box(c, 600, 330, 460, 600, mix('#E8F4FF', '#FFFFFF', .3), 5, 18)
    c.rectangle(604, 334, 452, 592); c.set_source_rgba(.85, .93, 1, .25); c.fill()
    box(c, 600, 900, 460, 34, '#D9C7E8', 4, 6)
    npc(c, 960, 900, k.t, LOOKS[4], face=-1, s=1.0)
    hy = haru_walk(c, 820 - 6 * .1, 900, k.t, k.o, walk=0.0, s=1.1, g=k.g)
    blush(c, hy, 1.1, .35 + .5 * k.cha)
    floor_now = 1 + int(round(up / 380))
    box(c, 770, 270, 120, 50, '#2B2541', 4, 10); text(c, f'{floor_now}F', 830, 306, 30, '#FFB3CF', center=True)
    c.set_source_rgba(1, 1, 1, .35); c.set_line_width(10)
    for dx in (40, 90): c.move_to(620 + dx, 360); c.line_to(620 + dx - 60, 900); c.stroke()
    floaters(c, k.t, HX, hy - 60, k.cha, 'heart', 6, 220)
    return hy, 0.0

def s83(c, k):   # 급행 (Express): standing by the door of an express train crossing the river bridge
    sp = 900; pos = sp * max(0, k.ts)
    vgrad(c, 0, H, ('#EAF6F2', '#DCEFEA'))
    c.save(); rr(c, 300, 200, 1320, 420, 30); c.clip()
    vgrad(c, 200, 620, ('#9CC7F2', '#FBE3EC'))
    skyline(c, pos, .05, 470, ('#C9D6EE', '#E2D6EE', '#D3E6F2'), seed=83, hmin=60, hmax=180, wmin=60, wmax=120)
    c.rectangle(300, 470, 1320, 150); c.set_source_rgb(*hx('#7DB5E6')); c.fill()
    for j in range(16):
        x = (j * 140 - pos * .3) % 1500 + 260; line(c, [(x, 520 + j % 3 * 25), (x + 60, 520 + j % 3 * 25)], 3, '#FFFFFF', .7)
    for j in range(-1, 12):                        # bridge truss rushing past
        x = (j * 220 - pos) % 2640 - 300
        line(c, [(x, 200), (x + 110, 620)], 14, '#5B6FA8'); line(c, [(x + 220, 200), (x + 110, 620)], 14, '#5B6FA8')
    line(c, [(300, 230), (1620, 230)], 16, '#5B6FA8')
    c.restore()
    for x in (300, 960 - 4, 1620): pass
    rr(c, 300, 200, 1320, 420, 30); c.set_line_width(10); c.set_source_rgb(*L); c.stroke()
    line(c, [(960, 200), (960, 620)], 10)
    c.rectangle(0, 860, W, 220); c.set_source_rgb(*hx('#C8C3D9')); c.fill(); line(c, [(0, 860), (W, 860)], 4)
    line(c, [(0, 150), (W, 150)], 8, '#B8C0CC')
    for j in range(9):                             # swinging hand straps
        x = 80 + j * 230; sw = 10 * math.sin(k.t * 2.4 + j)
        line(c, [(x, 150), (x + sw, 230)], 4); c.arc(x + sw, 246, 16, 0, 6.3); c.set_line_width(5); c.set_source_rgb(*hx('#F2C230')); c.stroke()
    box(c, 40, 640, 220, 160, '#7FC8B3', 4, 14); box(c, 1660, 640, 220, 160, '#7FC8B3', 4, 14)
    npc(c, 150, 760, k.t, LOOKS[1], 'sit', face=1, s=.95); npc(c, 1770, 760, k.t, LOOKS[2], 'sit', face=-1, s=.95)
    line(c, [(700, 150), (700, 860)], 12, '#D9DEE6'); line(c, [(700, 150), (700, 860)], 4)
    c.save(); c.translate(820, 860); c.rotate(.03 * math.sin(k.t * 1.7)); c.translate(-820, -860)
    hy = haru_walk(c, 820, 860, k.t, k.o, walk=0.0, g=k.g)
    c.restore()
    floaters(c, k.t, HX, hy - 40, k.cha, 'sparkle', 5, 240)
    return hy, 0.0

def tower(c, x, base, s=1.0, lit=0.0):
    line(c, [(x - 30 * s, base), (x - 6 * s, base - 300 * s)], 8); line(c, [(x + 30 * s, base), (x + 6 * s, base - 300 * s)], 8)
    box(c, x - 34 * s, base - 360 * s, 68 * s, 60 * s, '#F4F0FA', 4, 10)
    line(c, [(x, base - 360 * s), (x, base - 470 * s)], 6)
    if lit: glow(c, x, base - 330 * s, 110 * s, (1, .8, .9), .5 * lit); c.arc(x, base - 470 * s, 6, 0, 6.3); c.set_source_rgb(1, .4, .5); c.fill()

def s84(c, k):   # Blue Hour: rooftop at blue hour, then the cable car up the hill
    sw = .48; u = k.u; blue = sm(u / .45)
    night = .55 * blue
    def roof(c):
        vgrad(c, 0, 900, (mix('#F7B8A8', '#3F4FA8', blue), mix('#FAD6C8', '#7C88D6', blue), mix('#FFE9D6', '#B7B4E8', blue)))
        skyline(c, 0, 0, 760, (mix('#E0C8D8', '#5E6AB4', blue), mix('#D8D0EA', '#6A72BC', blue)), lit=sm((u - .15) / .25), seed=84, hmin=120, hmax=300)
        tower(c, 1520, 760, 1.0, sm((u - .2) / .2))
        c.rectangle(0, 760, W, 320); c.set_source_rgb(*mix('#E9E2EE', '#8E8FC4', blue)); c.fill(); line(c, [(0, 760), (W, 760)], 4)
        hy = haru_walk(c, 820, 880, k.t, k.o, walk=0.0, g=k.g, s=1.05)
        line(c, [(0, 800), (W, 800)], 8, '#F4F0FA'); line(c, [(0, 800), (W, 800)], 3)
        for x in range(20, W, 90): line(c, [(x, 800), (x, 900)], 6, '#F4F0FA')
        line(c, [(0, 900), (W, 900)], 8, '#F4F0FA')
        string_lights(c, 0, W, 120, 60, k.t, n=16, lit=sm((u - .1) / .2))
        return hy
    def cable(c):
        rise = max(0, k.ts - sw * k.dur) * 22
        vgrad(c, 0, H, ('#2E3A86', '#5E6CC4', '#A99BE0'))
        for j in range(60):
            r_ = random.Random(j); c.arc(r_.uniform(0, W), r_.uniform(0, 500), r_.uniform(1, 2.4), 0, 6.3); c.set_source_rgba(1, 1, 1, .5 + .4 * math.sin(k.t + j)); c.fill()
        c.save(); c.translate(-rise * .9, rise * .5)
        skyline(c, 0, 0, 1180, ('#3B4791', '#45509C', '#353F86'), lit=1.0, seed=85, hmin=100, hmax=260)
        tower(c, 2100, 1100, 1.4, 1.0)
        c.restore()
        line(c, [(-100, 760), (W + 100, -60)], 4, '#E6E6F2')
        c.save(); c.translate(820, 470); c.rotate(.03 * math.sin(k.t * 1.3))
        line(c, [(0, -150), (0, -60)], 6)
        box(c, -170, -60, 340, 300, '#FFD9E4', 5, 34)
        rr(c, -140, -30, 280, 150, 18); c.set_source_rgb(*hx('#2C3576')); c.fill()
        c.restore()
        c.save(); rr(c, 820 - 140, 440, 280, 150, 18); c.clip()
        hy = haru_pose(c, (sit_x(1.0), 590 + 50), k.t, k.o, SIT_FEET, LAP, 1.0, k.g)
        c.restore()
        c.save(); c.translate(820, 470); rr(c, -140, -30, 280, 150, 18); c.set_line_width(5); c.set_source_rgb(*L); c.stroke(); c.restore()
        return hy
    if u < sw - .02: hy = roof(c)
    elif u > sw + .02: hy = cable(c); night = .7
    else:
        a = (u - (sw - .02)) / .04
        hy0 = roof(c); c.push_group(); hy1 = cable(c); c.pop_group_to_source(); c.paint_with_alpha(a); hy = hy0 + (hy1 - hy0) * a; night = .7 * a + night * (1 - a)
    floaters(c, k.t, HX, hy - 50, k.cha * .7, 'sparkle', 5, 240)
    return hy, night

def s85(c, k):   # Take Your Time: Haru is the one running late, flowers in hand, through a brick neighbourhood at night
    pos = 140 * travel(k.ts, k.dur); mv = move_amount(k.ts, k.dur)
    vgrad(c, 0, 860, ('#232A5C', '#4A3F7E', '#8C6FA8'))
    for j in range(80):
        r_ = random.Random(j); c.arc(r_.uniform(0, W), r_.uniform(0, 400), r_.uniform(1, 2.2), 0, 6.3); c.set_source_rgba(1, 1, 1, .5 + .4 * math.sin(k.t + j)); c.fill()
    skyline(c, pos, .2, 700, ('#3B3870', '#463F7C'), lit=1.0, seed=851, hmin=200, hmax=380)
    skyline(c, pos, .6, 860, ('#C98A7A', '#B87A6E', '#D49A86'), lit=1.0, seed=852, hmin=230, hmax=330, wmin=200, wmax=300)
    for j in range(5):
        x = (j * 620 - pos * .6) % 3100 - 300; string_lights(c, x, x + 520, 560, 50, k.t, n=10)
    ground(c, 860, '#5C4F7A', pos, dcol='#8C7FB0')
    bokeh(c, k.t, 22, seed=85, scroll=pos, f=.3, a=.3)
    hy = haru_walk(c, 820, 880, k.t, k.o, walk=mv, phase=2 * math.pi * .85 * pos / 140, g=k.g)
    floaters(c, k.t, HX, hy - 50, k.cha, 'heart', 5, 220)
    return hy, .85

def taxi(c, x, gy, t, k, fog):
    """side view of a cream-and-peach taxi with Haru in the back seat; returns head y"""
    bnc = 1.5 * math.sin(t * 9)
    hy = haru_pose(c, (x - 6, gy - 120 + bnc), t, k.o, ((30, 60), (44, 62)), LAP, 1.0, k.g)
    c.save(); c.translate(x, gy + bnc)
    c.new_path(); c.set_line_width(5)
    c.move_to(-380, -40); c.line_to(-390, -150); c.curve_to(-380, -180, -330, -190, -270, -195); c.line_to(-160, -290); c.curve_to(-140, -305, 140, -305, 170, -290)
    c.line_to(260, -195); c.curve_to(350, -190, 400, -175, 405, -140); c.line_to(400, -40); c.close_path()
    win = [(-140, -280, 130, 95), (10, -280, 140, 95)]
    for wx, wy, ww, wh in win: rr(c, wx, wy, ww, wh, 10)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.set_source_rgb(*hx('#FFD2B5')); c.fill_preserve(); c.set_source_rgb(*L); c.stroke(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
    for wx, wy, ww, wh in win:                     # foggy glass, wiped clear around Haru's face
        c.save(); rr(c, wx, wy, ww, wh, 10); c.clip(); c.set_source_rgba(.9, .94, 1, .35); c.paint()
        if wx < 0:
            c.push_group(); c.set_source_rgba(1, 1, 1, .55 * fog); c.paint(); c.set_operator(cairo.OPERATOR_CLEAR); c.arc(-80, -235, 60 * (1 - fog) + 30, 0, 6.3); c.fill(); c.pop_group_to_source(); c.paint()
        c.restore()
    box(c, -60, -240, 4, 0, '#FFFFFF', 1)
    box(c, -60, -330, 120, 34, '#FFF4C2', 4, 8); text(c, 'TAXI', 0, -304, 24, '#E36A4A', center=True)
    line(c, [(-390, -120), (400, -120)], 4)
    c.arc(395, -120, 12, 0, 6.3); shp(c, '#FFF4C2', 3)
    c.restore()
    for wx_ in (x - 250, x + 260): mob.wheel(c, wx_, gy - 36 + bnc, 44, t * 10, L)
    return hy

def s86(c, k):   # Off Beat: a taxi over the river bridge at dawn, a foggy window
    pos = 520 * max(0, k.ts)
    dawn = k.u
    vgrad(c, 0, 760, (mix('#2A2E6E', '#6F7BC8', dawn), mix('#6C5A9E', '#F6B8C8', dawn), mix('#E8A8B8', '#FFE2C8', dawn)))
    skyline(c, pos, .04, 700, (mix('#3A3D78', '#9C9ACB', dawn), mix('#46487F', '#A8A2CF', dawn)), lit=1 - dawn, seed=86, hmin=80, hmax=240)
    c.rectangle(0, 700, W, 380); c.set_source_rgb(*mix('#3E4A8E', '#9BB6E6', dawn)); c.fill()
    for j in range(20):
        x = (j * 130 - pos * .1) % 2000 - 40; line(c, [(x, 740 + (j * 37) % 120), (x + 70, 740 + (j * 37) % 120)], 3, '#FFE2C8', .5)
    for j in range(-1, 16):                        # lamps and railing of the bridge
        x = (j * 300 - pos) % 4500 - 300
        line(c, [(x, 860), (x, 600)], 6, '#E8E2F2'); glow(c, x + 20, 600, 60, (1, .88, .6), .5 * (1 - dawn) + .1); c.arc(x + 20, 600, 9, 0, 6.3); c.set_source_rgb(1, .95, .8); c.fill()
    c.rectangle(0, 860, W, 220); c.set_source_rgb(*hx('#5B5876')); c.fill(); line(c, [(0, 860), (W, 860)], 4)
    for j in range(-1, W // 160 + 2):
        x = j * 160 - pos % 160; line(c, [(x, 960), (x + 80, 960)], 5, '#FFE9A8')
    fog = 1 - sm(k.ts / 25.0)
    hy = taxi(c, 820, 940, k.t, k, fog)
    line(c, [(0, 800), (W, 800)], 6, '#E8E2F2')
    for j in range(-1, 40):
        x = j * 60 - pos % 60; line(c, [(x, 800), (x, 860)], 4, '#E8E2F2')
    floaters(c, k.t, HX, hy - 40, k.cha * .8, 'sparkle', 5, 220)
    return hy, .6 * (1 - dawn)

def s87(c, k):   # Two of Everything: Saturday morning, a bakery round the corner, two of everything
    pos = 130 * travel(k.ts, k.dur); mv = move_amount(k.ts, k.dur)
    vgrad(c, 0, 860, ('#BFE3FF', '#FFF2E0'))
    glow(c, 1500, 200, 220, (1, .95, .7), .6); c.arc(1500, 200, 56, 0, 6.3); c.set_source_rgb(1, .93, .62); c.fill()
    for j in range(4):
        r_ = random.Random(j); cx = (r_.uniform(0, 2600) - k.t * 8 - pos * .05) % 2600 - 300; cy = r_.uniform(80, 260)
        for dx, dy, rad in ((0, 0, 34), (40, -16, 44), (86, 0, 32)): c.new_sub_path(); c.arc(cx + dx, cy + dy, rad, 0, 6.3)
        shp(c, '#FFFFFF', 3)
    period = 1500
    for j in range(-1, 4):
        x0 = j * period - pos % period
        building(c, x0 + 40, 860, 300, 300, '#FFE3D3', seed=j, roof='#E9A9A0')
        building(c, x0 + 1000, 860, 260, 340, '#E3EEFF', seed=j + 9, roof='#9DB8F5')
        bx = x0 + 420                                 # the bakery
        box(c, bx, 520, 480, 340, '#FFF4E3'); box(c, bx - 20, 500, 520, 70, '#F7A8B8', 4, 12)
        for s_ in range(6): box(c, bx - 20 + s_ * 86.6, 520, 43, 50, '#FFFFFF', 3)
        text(c, 'BAKERY', bx + 240, 470, 40, '#B5677A', center=True); box(c, bx + 150, 430, 180, 0, '#FFFFFF', 1)
        box(c, bx + 40, 620, 230, 170, '#FFF9EE', 4, 8)
        for q in range(5): c.arc(bx + 80 + q * 38, 760, 18, math.pi, 0); shp(c, '#E9B27A', 3)
        box(c, bx + 320, 610, 110, 250, '#C98B6E', 4, 6); c.arc(bx + 340, 740, 6, 0, 6.3); c.set_source_rgb(*L); c.fill()
        tree(c, x0 + 960, 860, .8, '#B9E4C9', snow_cap=False)
    ground(c, 860, '#F3E9F7', pos)
    hy = haru_walk(c, 820, 880, k.t, k.o, walk=mv, phase=2 * math.pi * .85 * pos / 130, g=k.g)
    floaters(c, k.t, HX, hy - 50, k.cha, 'heart', 5, 200)
    return hy, 0.0

def mini_head(c, x, y, t, o, tilt, s=.55, ears=False):
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s); ch.draw_head(c, 0, 0, t, ch.OUTFITS[o], L)
    if ears:
        for dx in (-18, 12): c.save(); c.translate(dx, -50); c.rotate(dx * .01); rr(c, -9, -50, 18, 54, 9); shp(c, '#FFFFFF', 3); rr(c, -4, -42, 8, 38, 4); c.set_source_rgb(*hx('#FFB3CF')); c.fill(); c.restore()
    c.restore()

def s88(c, k):   # 모르는 척 (Play Dumb): a four-cut photo booth, a different pose every flash
    every = 7.0; n = int(max(0, k.ts) // every); ph = (max(0, k.ts) % every) / every
    vgrad(c, 0, H, ('#FFE8F0', '#FFD3E2'))
    for j in range(14): box(c, j * 140 - 20, 0, 70, H, '#FFDDE8', 0)
    c.rectangle(0, 0, 330, H); c.set_source_rgb(*hx('#F7A8C4')); c.fill()
    for j in range(7): line(c, [(30 + j * 46, 0), (30 + j * 46 + 10 * math.sin(k.t + j), H)], 3, '#E58AAE')
    line(c, [(330, 0), (330, H)], 5)
    glow(c, 1450, 420, 300, (1, 1, 1), .5); c.arc(1450, 420, 160, 0, 6.3); c.set_line_width(26); c.set_source_rgb(1, .98, 1); c.stroke()
    c.arc(1450, 420, 160, 0, 6.3); c.set_line_width(4); c.set_source_rgb(*L); c.stroke()
    box(c, 1370, 340, 160, 160, '#2B2541', 4, 20); c.arc(1450, 420, 46, 0, 6.3); shp(c, '#5B6FA8', 4)
    cd = 3 - int(ph * 4) if ph < .75 else 0
    if cd > 0 and k.ts > 0: text(c, str(cd), 1450, 640, 80, '#FF7AA8', center=True)
    box(c, 620, 780, 420, 300, '#E5D4FF', 4, 10)
    pose_k = n % 4; tilt = (-.12, .1, 0, -.05)[pose_k]
    hy = haru_pose(c, (sit_x(1.3), 790), k.t, k.o, ((34, 84), (52, 86)), (((20, -60), (44, -8)), ((36, -10), (60, -90)), ((34, -10), (44, -6)), ((-10, -80), (60, -84)))[pose_k] if not k.g.get('reach') else LAP, 1.3, k.g, lean=tilt * .5)
    if pose_k in (1, 3):
        hyy = hy; mini = None
        for dx in (-22, 14):
            c.save(); c.translate(HX + dx * 1.3, hyy - 36 * 1.3); rr(c, -11, -64, 22, 66, 11); shp(c, '#FFFFFF', 3); rr(c, -5, -54, 10, 46, 5); c.set_source_rgb(*hx('#FFB3CF')); c.fill(); c.restore()
    blush(c, hy, 1.3, .5)
    box(c, 40, 120, 250, 760, '#FFFFFF', 4, 10)        # the photo strip fills up
    for q in range(4):
        fy = 140 + q * 180; box(c, 60, fy, 210, 165, '#FFE3EE' if q % 2 else '#E3EEFF', 3, 6)
        if q < min(4, n + (1 if ph > .8 else 0)):
            mini_head(c, 165, fy + 95, k.t, k.o, (-.12, .1, 0, -.05)[(n - (min(4, n + 1) - 1 - q)) % 4] if False else (-.12, .1, 0, -.05)[q], .62, ears=q in (1, 3))
    text(c, 'HARU', 165, 868, 26, '#FF7AA8', center=True)
    if k.ts > 0 and .75 < ph < .9:
        c.set_source_rgba(1, 1, 1, .85 * (1 - (ph - .75) / .15)); c.paint()
    floaters(c, k.t, HX, hy - 60, k.cha, 'heart', 6, 260)
    return hy, 0.0

def s89(c, k):   # Morning Person: running to the stop before sunrise, then the morning bus
    sw = .5; u = k.u; sun = sm(u / .6)
    pos = 300 * travel(k.ts, k.dur)
    vgrad(c, 0, 860, (mix('#2B2F6E', '#9FD0FF', sun), mix('#7A64A8', '#FFE3C8', sun), mix('#E8A0A8', '#FFF3D6', sun)))
    gl = sm((u - .2) / .4); glow(c, 1500, 760 - 400 * gl, 300, (1, .85, .6), .6 * gl); c.arc(1500, 760 - 400 * gl, 60, 0, 6.3); c.set_source_rgba(1, .9, .6, gl); c.fill()
    skyline(c, pos, .25, 760, (mix('#4A4A86', '#C9D6EE', sun), mix('#5A4E8E', '#E2D6EE', sun)), lit=1 - sun, seed=89, hmin=120, hmax=300)
    period = 900
    for j in range(-1, 4):
        x0 = j * period - (pos * .9) % period
        building(c, x0 + 60, 860, 280, 250, mix('#8E86B8', '#FFE3D3', sun), lit=1 - sun, seed=j, roof=mix('#6E64A0', '#E9A9A0', sun))
        building(c, x0 + 420, 860, 300, 300, mix('#7E8EB8', '#E3EEFF', sun), lit=1 - sun, seed=j + 3, roof=mix('#5E6EA0', '#9DB8F5', sun))
        lamp(c, x0 + 360, 860, 1 - sun)
    ground(c, 860, mix('#6E6A92', '#F3E9F7', sun), pos * .9, dcol='#FFFFFF')
    mob.O = ch.OUTFITS[k.o]
    if u < sw:
        c.save(); c.translate(820, 880); mob.run(c, k.t, ch.OUTFITS[k.o], L); c.restore()
        hy = 880 - 86 - 116 - 9 * abs(math.cos(k.t * 2 * math.pi * 1.45))
    else:
        c.save(); c.translate(820 - 6, 900); mob.bus(c, k.t, ch.OUTFITS[k.o], L); c.restore()
        hy = 900 - 102 - 116
    floaters(c, k.t, HX, hy - 40, k.cha, 'sparkle', 5, 240)
    return hy, .6 * (1 - sun)

def s90(c, k):   # Unbothered: a slow runway walk down a neon street at night, camera flashes in the chorus
    pos = 95 * travel(k.ts, k.dur); mv = move_amount(k.ts, k.dur)
    vgrad(c, 0, 860, ('#141838', '#2A2458', '#4A2E6E'))
    skyline(c, pos, .15, 760, ('#22264E', '#2A2C5C'), lit=1.0, seed=90, hmin=260, hmax=520)
    period = 1300
    for j in range(-1, 4):
        x0 = j * period - (pos * .7) % period
        building(c, x0, 860, 380, 420, '#2E2F62', lit=1.0, seed=j + 20, win='#FFC2E0')
        building(c, x0 + 700, 860, 420, 380, '#35306A', lit=1.0, seed=j + 30, win='#CFE0FF')
        for q, (nm, col) in enumerate((('MOOD', '#FF9EC4'), ('NOIR', '#BFA8FF'))):
            nx = x0 + 190 + q * 700; glow(c, nx, 470, 120, C(col), .35)
            text(c, nm, nx, 490, 52, col, center=True)
    ground(c, 860, '#24214A', pos * .7, dcol='#5A5490')
    bokeh(c, k.t, 26, cols=('#FF9EC4', '#BFA8FF', '#9ED0FF', '#FFE6A8'), seed=90, scroll=pos, f=.4, a=.35)
    g = cairo.RadialGradient(HX, 860, 20, HX, 860, 300); g.add_color_stop_rgba(0, 1, .9, .95, .35); g.add_color_stop_rgba(1, 1, .9, .95, 0)
    c.set_source(g); c.arc(HX, 860, 300, 0, 6.3); c.fill()
    hy = haru_walk(c, 820, 880, k.t, k.o, walk=mv * .8, phase=2 * math.pi * .6 * pos / 95, g=k.g)
    if k.cha > .05:
        for j in range(5):
            u_ = (k.t * 1.3 + j * .37) % 1
            if u_ < .18:
                px, py = 200 + (j * 397) % 1500, 300 + (j * 211) % 400; a = k.cha * (1 - u_ / .18)
                glow(c, px, py, 140, (1, 1, 1), .7 * a); sparkle(c, px, py, 3, a)
    return hy, .9

def ferris(c, cx, cy, Rw, t, ang, lit=1.0):
    c.arc(cx, cy, Rw, 0, 6.3); c.set_line_width(8); c.set_source_rgb(*hx('#F4F0FA')); c.stroke()
    c.arc(cx, cy, Rw, 0, 6.3); c.set_line_width(3); c.set_source_rgb(*L); c.stroke()
    for j in range(12):
        a = ang + j * math.pi / 6; px, py = cx + Rw * math.cos(a), cy + Rw * math.sin(a)
        line(c, [(cx, cy), (px, py)], 3, '#E8E2F2')
        if lit: glow(c, px, py, 26, ('#FFB3CF', '#FFE6A8', '#BFE3FF')[j % 3], .7)
    c.arc(cx, cy, 30, 0, 6.3); shp(c, '#FFD36E', 4)

def s91(c, k):   # TMI: bumper cars, then the dreamy part two on the Ferris wheel at night
    p2 = k.sec.get('Part Two', .62 * k.dur); x2 = k.ts >= p2 - .6
    def bumper(c):
        vgrad(c, 0, H, ('#FFE3EE', '#E5D4FF'))
        for j in range(10): line(c, [(j * 200, 0), (j * 200 + 100, 380)], 3, '#D7C2F5')
        string_lights(c, 0, W, 60, 80, k.t, n=20); string_lights(c, 0, W, 200, 60, k.t, n=20)
        c.rectangle(0, 620, W, 460); c.set_source_rgb(*hx('#CFC2EA')); c.fill(); line(c, [(0, 620), (W, 620)], 4)
        for j in range(12):
            for q in range(4):
                if (j + q) % 2: c.rectangle(j * 170 - 40 + q * 20, 640 + q * 110, 170, 110); c.set_source_rgba(1, 1, 1, .25); c.fill()
        for j, (col, lk) in enumerate((('#7FD3F7', LOOKS[0]), ('#FFD36E', LOOKS[3]), ('#B9E4C9', LOOKS[5]))):
            bx = 300 + j * 640 + 160 * math.sin(k.t * .7 + j * 2); by = 760 + 60 * math.sin(k.t * .9 + j)
            if abs(bx - 820) < 220: bx += 440
            npc(c, bx - 10, by + 10, k.t, lk, 'sit', face=-1 if j % 2 else 1, s=.8)
            box(c, bx - 110, by - 20, 220, 80, col, 4, 36); box(c, bx - 120, by + 40, 240, 26, '#2B2541', 3, 13)
        jx = 16 * math.sin(k.t * 2.3); jy = 6 * math.sin(k.t * 5)
        hy = haru_pose(c, (sit_x(1.0) + jx, 760 + jy), k.t, k.o, SIT_FEET, ((44, -24), (60, -30)), 1.0, k.g)
        box(c, 820 - 130 + jx, 760 + jy, 260, 90, '#FF9EC4', 4, 40); box(c, 820 - 140 + jx, 830 + jy, 280, 30, '#2B2541', 3, 15)
        line(c, [(820 - 90 + jx, 760 + jy), (820 - 90 + jx, 560 + jy)], 4); glow(c, 820 - 90 + jx, 560 + jy, 30, (1, 1, .7), .6 + .4 * math.sin(k.t * 20))
        return hy
    def wheel(c):
        vgrad(c, 0, H, ('#1E2058', '#4A3C8E', '#B08AD0'))
        for j in range(90):
            r_ = random.Random(j); c.arc(r_.uniform(0, W), r_.uniform(0, 700), r_.uniform(1, 2.4), 0, 6.3); c.set_source_rgba(1, 1, 1, .5 + .4 * math.sin(k.t + j)); c.fill()
        ang = -1.25 - .015 * (k.ts - p2)
        Rw = 560; cx, cy = 820 - Rw * math.cos(ang), 560 - Rw * math.sin(ang)
        skyline(c, 0, 0, 1080 + 60 * math.sin(ang), ('#2E2C6E', '#3A3480'), lit=1.0, seed=91, hmin=80, hmax=220)
        ferris(c, cx, cy, Rw, k.t, ang)
        for j in range(1, 12):
            a = ang + j * math.pi / 6; px, py = cx + Rw * math.cos(a), cy + Rw * math.sin(a)
            line(c, [(px, py), (px, py + 40)], 3); box(c, px - 40, py + 40, 80, 70, ('#FFB3CF', '#FFE6A8', '#BFE3FF')[j % 3], 3, 16)
        line(c, [(820, 560), (820, 610)], 5)
        box(c, 820 - 160, 610, 320, 260, '#FFC2D6', 5, 40)
        rr(c, 820 - 130, 640, 260, 140, 20); c.set_source_rgb(*hx('#2C2A6A')); c.fill()
        c.save(); rr(c, 820 - 130, 640, 260, 140, 20); c.clip()
        hy = haru_pose(c, (sit_x(1.0), 830), k.t, k.o, SIT_FEET, LAP, 1.0, k.g); c.restore()
        rr(c, 820 - 130, 640, 260, 140, 20); c.set_line_width(5); c.set_source_rgb(*L); c.stroke()
        snow(c, k.t, 60, .5, seed=9, a=.6)
        return hy
    if not x2: hy = bumper(c); night = 0.0
    else:
        a = sm((k.ts - (p2 - .6)) / 1.2)
        hy0 = bumper(c) if a < 1 else 0
        c.push_group(); hy1 = wheel(c); c.pop_group_to_source(); c.paint_with_alpha(a); hy = hy1 if a >= 1 else hy0 + (hy1 - hy0) * a; night = .8 * a
    floaters(c, k.t, HX, hy - 50, k.cha, 'heart', 5, 220, ('#7FE3C8', '#B07A4F', '#FFB3CF'))
    return hy, night

def s92(c, k):   # 8282: hurrying by kick scooter through a café alley at dusk
    pos = 380 * travel(k.ts, k.dur)
    vgrad(c, 0, 860, ('#7C7BD0', '#F2A6C0', '#FFD7B0'))
    skyline(c, pos, .15, 700, ('#B09CD8', '#C8A8D8'), lit=.6, seed=92, hmin=140, hmax=300)
    period = 1100
    for j in range(-1, 5):
        x0 = j * period - (pos * .8) % period
        building(c, x0 + 20, 860, 340, 300, '#FFE0D0', lit=.8, seed=j, roof='#C98B9E')
        box(c, x0 + 60, 660, 260, 200, '#FFF6EA', 4, 8); box(c, x0 + 40, 620, 300, 50, '#9ED0C4', 4, 10)
        text(c, ('CAFE', 'VINYL', 'DESSERT', 'FLOWER')[j % 4], x0 + 190, 606, 32, '#FFFFFF', center=True)
        building(c, x0 + 420, 860, 300, 360, '#DCD2F5', lit=.8, seed=j + 7, roof='#9B8AD0')
        tree(c, x0 + 860, 860, .9, '#B9E4C9', snow_cap=False, lights=1.0, t=k.t)
        string_lights(c, x0 + 20, x0 + 720, 500, 60, k.t, n=12)
    ground(c, 860, '#E9D8EE', pos * .8)
    for j in range(7):
        y = 560 + j * 40; x = (W - (k.t * 1800 + j * 400) % (W + 600)); line(c, [(x, y), (x + 140, y)], 4, '#FFFFFF', .6)
    mob.O = ch.OUTFITS[k.o]
    c.save(); c.translate(820 + 4, 880); mob.kick(c, k.t, ch.OUTFITS[k.o], L); c.restore()
    hy = 880 - 16 - 6 - 86 - 116
    floaters(c, k.t, HX, hy - 40, k.cha, 'heart', 5, 220)
    return hy, .3

def bookshelf(c, x, y, w, h, seed):
    box(c, x, y, w, h, '#E8C9A8', 4)
    r_ = random.Random(seed); cols = ('#F7A8B8', '#9DB8F5', '#F5D48A', '#B9E4C9', '#D7C2F5', '#F2B9A0')
    for row in range(int(h // 110)):
        yy = y + 10 + row * 110; line(c, [(x, yy + 100), (x + w, yy + 100)], 4); bx = x + 10
        while bx < x + w - 30:
            bw = r_.uniform(16, 30); bh = r_.uniform(60, 92); box(c, bx, yy + 100 - bh, bw, bh, cols[r_.randrange(6)], 2.5); bx += bw + 2

def s93(c, k):   # Same Place: the second seat by the library window
    vgrad(c, 0, H, ('#FFF7EC', '#FBEBDA'))
    bookshelf(c, 0, 80, 420, 700, 93); bookshelf(c, 1500, 80, 420, 700, 94)
    box(c, 520, 120, 880, 520, '#FFFFFF', 6, 12)
    c.save(); rr(c, 532, 132, 856, 496, 8); c.clip(); vgrad(c, 132, 628, ('#CFE0FF', '#F5ECFA'))
    for j in range(5): tree(c, 600 + j * 190, 640, .9, '#CFE7DA')
    snow(c, k.t, 90, .6, seed=93, a=.9); c.restore()
    line(c, [(960, 120), (960, 640)], 6); line(c, [(520, 380), (1400, 380)], 6)
    glow(c, 1260, 520, 200, (1, .9, .7), .35)
    hy = haru_pose(c, (sit_x(1.3), 780), k.t, k.o, SIT_FEET, ((40, -14), (56, -20)), 1.3, k.g)
    box(c, 300, 780, 1320, 40, '#D9A982', 4, 8); box(c, 340, 820, 30, 260, '#C08A64', 4); box(c, 1550, 820, 30, 260, '#C08A64', 4)
    box(c, 860, 750, 140, 30, '#FFFFFF', 3, 3); line(c, [(930, 750), (930, 780)], 3)       # open book
    box(c, 1030, 712, 44, 68, '#FFE6A8', 3, 6); steam(c, 1052, 706, k.t)
    box(c, 1180, 560, 170, 220, '#F2D6BE', 4, 16)                                          # the empty chair next to Haru
    a2 = sm((k.u - .7) / .05)
    if a2 > 0:
        c.push_group(); box(c, 1240, 712, 44, 68, '#FFC2D6', 3, 6); steam(c, 1262, 706, k.t); c.pop_group_to_source(); c.paint_with_alpha(a2)
        heart(c, 1262, 640 - 10 * math.sin(k.t * 3), 1.0, '#FF7AA8', a2)
    floaters(c, k.t, HX, hy - 60, k.cha * .8, 'heart', 4, 200)
    return hy, 0.0

def s94(c, k):   # 어떡해 (Oh No): Haru walks into the snack bar and comes your way
    walk_end = 9.0; pos = 150 * travel(k.ts, walk_end, .6); mv = move_amount(k.ts, walk_end, .6) if k.ts < walk_end else 0.0
    sit = k.ts > walk_end + 1.0
    off = pos - 150 * travel(walk_end, walk_end, .6)
    vgrad(c, 0, H, ('#E3F5EE', '#D3EEE4'))
    for j in range(30):
        for q in range(4): c.rectangle(j * 80 - off % 80, 640 + q * 40, 78, 38); c.set_source_rgba(1, 1, 1, .5 if (j + q) % 2 else .2); c.fill()
    x0 = -off
    box(c, x0 - 1300, 200, 300, 560, '#FFFFFF', 5, 8); box(c, x0 - 1280, 220, 260, 520, '#CFE7F5', 3, 6); text(c, 'OPEN', x0 - 1150, 300, 40, '#FF7AA8', center=True)
    box(c, x0 + 160, 120, 640, 300, '#FFF6E0', 5, 14); text(c, 'MENU', x0 + 480, 180, 44, '#E36A4A', center=True)
    for q, col in enumerate(('#F0554A', '#F5D48A', '#B9E4C9', '#8E6B4E')): c.arc(x0 + 260 + q * 145, 280, 40, 0, 6.3); shp(c, col, 3); line(c, [(x0 + 220 + q * 145, 360), (x0 + 300 + q * 145, 360)], 4)
    string_lights(c, x0 - 1400, x0 + 1900, 60, 60, k.t, n=30)
    box(c, x0 + 1100, 520, 500, 240, '#F7D9C4', 5, 10)                                     # counter with the pot
    c.arc(x0 + 1300, 500, 90, 0, math.pi); shp(c, '#B5B5C8', 4); c.rectangle(x0 + 1220, 470, 160, 30); c.set_source_rgb(*hx('#F0554A')); c.fill()
    steam(c, x0 + 1300, 450, k.t, 3, 70)
    for q in range(3): box(c, x0 - 900 + q * 260, 170, 200, 120, ('#FFE3EE', '#E3EEFF', '#FFF6D6')[q], 3, 8)
    npc(c, x0 + 1120 + 0, 900, k.t, LOOKS[2], 'sit', face=-1, s=1.0)
    if not sit:
        hy = haru_walk(c, 820, 900, k.t, k.o, walk=mv, phase=2 * math.pi * .85 * pos / 150, g=k.g)
    else:
        hy = haru_pose(c, (sit_x(1.0), 820), k.t, k.o, SIT_FEET, ((44, -14), (60, -18)), 1.0, k.g)
    box(c, x0 + 640, 830, 440, 30, '#FFFFFF', 4, 8); box(c, x0 + 680, 860, 20, 220, '#D3D3E0', 3); box(c, x0 + 1020, 860, 20, 220, '#D3D3E0', 3)
    c.arc(x0 + 940, 820, 40, math.pi, 0); shp(c, '#FFFFFF', 3); c.arc(x0 + 940, 812, 30, math.pi, 0); c.set_source_rgb(*hx('#F0554A')); c.fill()
    if sit: steam(c, x0 + 940, 780, k.t)
    blush(c, hy, 1.0, .3 + .4 * k.cha)
    floaters(c, k.t, HX, hy - 60, k.cha, 'heart', 5, 220)
    return hy, 0.0

def s95(c, k):   # Swing By: inside the house with the yellow gate, cocoa on, porch light left on
    vgrad(c, 0, H, ('#FFE9D6', '#F7D9C4'))
    box(c, 1080, 140, 720, 520, '#FFFFFF', 6, 14)
    c.save(); rr(c, 1092, 152, 696, 496, 8); c.clip()
    vgrad(c, 152, 648, ('#2A2E6E', '#5E5AA0'))
    building(c, 1120, 648, 260, 260, '#8C86C0', lit=1.0, seed=95, roof='#6E64A0')
    box(c, 1450, 430, 260, 218, '#F2C94C', 4, 6); line(c, [(1580, 430), (1580, 648)], 4)                 # yellow gate
    glow(c, 1440, 420, 140, (1, .88, .6), .7); box(c, 1420, 400, 40, 40, '#FFF4C2', 3, 8)
    snow(c, k.t, 90, .7, seed=95); c.restore()
    line(c, [(1440, 140), (1440, 660)], 6); line(c, [(1080, 400), (1800, 400)], 6)
    string_lights(c, 1080, 1800, 120, 40, k.t, n=12)
    box(c, 120, 520, 360, 340, '#F4F0FA', 5, 10); box(c, 140, 480, 320, 40, '#B5B5C8', 4, 6)              # stove
    box(c, 200, 400, 160, 90, '#FF9EC4', 4, 20); steam(c, 280, 396, k.t, 3, 70)
    box(c, 1100, 700, 640, 160, '#C7B8E8', 5, 30); box(c, 1080, 640, 680, 90, '#D9CCF2', 5, 30)          # sofa with the cat
    c.arc(1450, 690, 46, math.pi, 0); shp(c, '#F2C49B', 3); c.arc(1500, 660, 24, 0, 6.3); shp(c, '#F2C49B', 3)
    line(c, [(1490, 640), (1495, 625), (1503, 638)], 3); line(c, [(1508, 640), (1515, 626), (1520, 642)], 3)
    c.rectangle(0, 860, W, 220); c.set_source_rgb(*hx('#E3C3A8')); c.fill(); line(c, [(0, 860), (W, 860)], 4)
    sway = 6 * math.sin(k.t * 1.2)
    hy = haru_walk(c, 820 + sway * 0, 880, k.t, k.o, walk=0.0, g=k.g, s=1.1)
    floaters(c, k.t, HX, hy - 60, k.cha, 'heart', 5, 200)
    return hy, .2

def s96(c, k):   # Mood Ring: stop-and-go through a vintage flea market; the ring turns pink
    stops = lambda ts: 1 - .85 * sm((math.sin(ts * 2 * math.pi / 14) - .55) / .3)
    dt = 1 / 24; n = int(max(0, k.ts) / dt); key = (round(k.dur, 2), n)
    if not hasattr(s96, 'cache') or s96.cache[0] != round(k.dur, 2):
        acc = [0.0]
        for i in range(int(k.dur / dt) + 400): ts = i * dt; acc.append(acc[-1] + 110 * dt * stops(ts) * move_amount(ts, k.dur))
        s96.cache = (round(k.dur, 2), acc)
    acc = s96.cache[1]; pos = acc[min(n, len(acc) - 1)]; mv = stops(k.ts) * move_amount(k.ts, k.dur)
    vgrad(c, 0, 860, ('#FFD9A8', '#FFE9D2', '#FFF4E6'))
    glow(c, 1400, 300, 400, (1, .85, .6), .4)
    skyline(c, pos, .2, 720, ('#F2D2C2', '#EBD3E3'), seed=96, hmin=150, hmax=300)
    period = 1000
    for j in range(-1, 4):
        x0 = j * period - pos % period
        for q, col in enumerate(('#F7A8B8', '#9ED0C4', '#F5D48A')):
            sx = x0 + q * 330
            for s_ in range(5): box(c, sx + s_ * 60, 560, 60, 60, col if s_ % 2 == 0 else '#FFFFFF', 3)
            line(c, [(sx, 560), (sx, 860)], 6); line(c, [(sx + 300, 560), (sx + 300, 860)], 6)
            box(c, sx + 10, 730, 280, 40, '#C99A78', 4, 4)
            for it in range(3):
                ix = sx + 50 + it * 90; kind = (j + q + it) % 4
                if kind == 0: c.arc(ix, 708, 22, 0, 6.3); shp(c, '#2B2541', 3); c.arc(ix, 708, 7, 0, 6.3); shp(c, '#FF9EC4', 2)
                elif kind == 1: box(c, ix - 14, 690, 28, 40, '#FFF4C2', 3, 4); c.move_to(ix - 24, 690); c.line_to(ix + 24, 690); c.line_to(ix + 10, 660); c.line_to(ix - 10, 660); c.close_path(); shp(c, '#F2B9A0', 3)
                elif kind == 2: c.arc(ix, 712, 20, 0, 6.3); shp(c, '#B9E4C9', 3); line(c, [(ix + 18, 706), (ix + 30, 698)], 4)
                else: c.arc(ix, 714, 14, 0, 6.3); c.set_line_width(6); c.set_source_rgb(*hx('#F2C94C')); c.stroke()
        string_lights(c, x0, x0 + 990, 520, 40, k.t, n=14)
    ground(c, 860, '#F3E2D6', pos)
    hy = haru_walk(c, 820, 880, k.t, k.o, walk=mv, phase=2 * math.pi * .85 * pos / 110, g=k.g)
    if HAND[0]:
        hx_, hy_ = HAND[0]; pk = sm(k.cha * 1.2) if k.u > .1 else 0
        col = mix(mix('#7FE3A8', '#B48AF0', .5 + .5 * math.sin(k.t * .7)), '#FF7AA8', pk)
        glow(c, hx_ + 2, hy_ - 4, 40, col, .8); c.arc(hx_ + 2, hy_ - 4, 7, 0, 6.3); c.set_line_width(4); c.set_source_rgb(*col); c.stroke()
    floaters(c, k.t, HX, hy - 50, k.cha, 'heart', 5, 200)
    return hy, 0.0

def s97(c, k):   # Not That Cold: a park bench on the coldest day, dusk into night
    u = k.u; dk = sm((u - .15) / .6)
    vgrad(c, 0, 860, (mix('#F6B8A0', '#1E2058', dk), mix('#F9D2C0', '#4A3C8E', dk), mix('#FFE8D6', '#8C7FC8', dk)))
    if dk > .4:
        for j in range(70):
            r_ = random.Random(j); c.arc(r_.uniform(0, W), r_.uniform(0, 500), r_.uniform(1, 2.2), 0, 6.3); c.set_source_rgba(1, 1, 1, (dk - .4) * 1.5 * (.5 + .4 * math.sin(k.t + j))); c.fill()
    for j in range(7): tree(c, 80 + j * 300, 760, 1.1 + .1 * (j % 2), mix('#B9E4C9', '#5E7AA0', dk), lights=sm((u - .25) / .1), t=k.t)
    c.rectangle(0, 760, W, 320); c.set_source_rgb(*mix('#F3EEF7', '#6E6A9E', dk)); c.fill(); line(c, [(0, 760), (W, 760)], 4)
    lamp(c, 1300, 900, sm((u - .25) / .08), 420)
    box(c, 560, 640, 760, 40, '#C98B6E', 4, 8); box(c, 560, 700, 760, 40, '#C98B6E', 4, 8)       # bench back
    hy = haru_pose(c, (sit_x(1.3), 800), k.t, k.o, ((34, 84), (48, 86)), ((26, -14), (34, -10)), 1.3, k.g)
    box(c, 540, 790, 800, 36, '#D9A982', 4, 8); box(c, 600, 826, 24, 90, '#5B5876', 3); box(c, 1260, 826, 24, 90, '#5B5876', 3)
    box(c, 1080, 744, 42, 50, '#FFFFFF', 3, 6); steam(c, 1101, 738, k.t)                          # a cup in the empty place
    blush(c, hy, 1.3, .55)
    puff(c, HX + 60, hy + 30, k.t)
    snow(c, k.t, int(140 * sm((u - .35) / .1)), .6, seed=97)
    floaters(c, k.t, HX, hy - 60, k.cha * .7, 'sparkle', 4, 200)
    return hy, .75 * dk

def s98(c, k):   # 아무거나 (Whatever): a night food alley, Haru picks for you
    pos = 120 * travel(k.ts, k.dur); mv = move_amount(k.ts, k.dur)
    vgrad(c, 0, 860, ('#2A2A62', '#5A3F7E', '#C27A8A'))
    skyline(c, pos, .15, 640, ('#3E3A78', '#4A3F80'), lit=1.0, seed=98, hmin=160, hmax=300)
    period = 900
    for j in range(-1, 5):
        x0 = j * period - pos % period
        for q, col in enumerate(('#F0554A', '#F5A85B')):
            sx = x0 + q * 450
            box(c, sx, 520, 400, 70, col, 4, 10)
            for s_ in range(5): box(c, sx + s_ * 80, 590, 40, 30, '#FFFFFF' if s_ % 2 else col, 3)
            box(c, sx + 30, 680, 340, 180, '#E8D2B8', 4, 6); glow(c, sx + 200, 620, 160, (1, .8, .5), .4)
            c.arc(sx + 120, 680, 60, math.pi, 0); shp(c, '#B5B5C8', 3); c.rectangle(sx + 70, 660, 100, 20); c.set_source_rgb(*hx('#F0554A')); c.fill()
            steam(c, sx + 120, 630, k.t, 3, 60)
            npc(c, sx + 300, 860, k.t, LOOKS[(j + q) % 6], face=-1, s=.85)
        for q in range(6):
            lx = x0 + 70 + q * 150; glow(c, lx, 470, 60, (1, .6, .5), .5); c.arc(lx, 470, 22, 0, 6.3); shp(c, '#FF8A7A', 3)
        line(c, [(x0, 446), (x0 + 900, 446)], 3)
    ground(c, 860, '#4A3F6E', pos, dcol='#8C7FB0')
    hy = haru_walk(c, 820, 880, k.t, k.o, walk=mv, phase=2 * math.pi * .85 * pos / 120, g=k.g)
    floaters(c, k.t, HX, hy - 50, k.cha, 'heart', 5, 220)
    return hy, .8

def s99(c, k):   # New Address: up four flights with a box, then ramyeon on the floor of the empty room
    sw = k.sec.get('Chorus', .3 * k.dur)
    if k.ts < sw:
        pos = 95 * travel(k.ts, sw + 2); mv = move_amount(k.ts, sw + 2)
        vgrad(c, 0, H, ('#F6EFE6', '#EDE2D6'))
        c.save(); c.translate(-pos * .9 % 900, pos * .5 % 500)
        for j in range(-1, 4):
            for q in range(-2, 3):
                bx, by = j * 900 + 200, q * 500 + 260
                box(c, bx, by, 160, 200, '#FFFFFF', 4, 8); box(c, bx + 10, by + 10, 140, 180, '#CFE0FF', 3, 6)
                text(c, f'{2 + (j - q) % 3}F', bx + 300, by + 60, 40, '#C9A88E')
        c.restore()
        c.save(); c.translate(820, 880); c.translate(-(pos * 1.6) % 80, (pos * .8) % 40)
        for j in range(-14, 16):                      # steps rising to the right
            x = j * 80; y = -j * 40
            c.rectangle(x, y, 80, 1200); c.set_source_rgb(*hx('#D9C2B0')); c.fill()
            line(c, [(x, y), (x + 80, y), (x + 80, y - 40)], 4)
        c.restore()
        line(c, [(-100, 660 + 80), (W, 660 - (W + 100) * .5 + 80)], 6, '#B98A64')
        hy = haru_walk(c, 820, 880, k.t, k.o, walk=mv, phase=2 * math.pi * .85 * pos / 95, g=k.g)
        night = 0.0
    else:
        vgrad(c, 0, H, ('#FFF6EA', '#F7E6D2'))
        box(c, 1000, 160, 640, 440, '#FFFFFF', 6, 10)
        c.save(); rr(c, 1012, 172, 616, 416, 6); c.clip(); vgrad(c, 172, 588, ('#BFE3FF', '#FFF1E0'))
        for j in range(6): c.move_to(1000 + j * 120, 588); c.line_to(1060 + j * 120, 500 - (j % 3) * 30); c.line_to(1120 + j * 120, 588); c.close_path(); shp(c, ('#E9A9A0', '#9DB8F5', '#F5D48A')[j % 3], 3)
        c.restore(); line(c, [(1320, 160), (1320, 600)], 6)
        glow(c, 1200, 760, 400, (1, .9, .7), .3)
        c.rectangle(0, 760, W, 320); c.set_source_rgb(*hx('#E0BC98')); c.fill(); line(c, [(0, 760), (W, 760)], 4)
        for j in range(12): line(c, [(j * 180, 760), (j * 180 - 120, 1080)], 3, '#C99A78')
        for (bx, by, bw, bh) in ((160, 560, 220, 200), (190, 400, 170, 160), (1640, 600, 220, 160), (440, 640, 160, 120)):
            box(c, bx, by, bw, bh, '#E3B98A', 4); line(c, [(bx, by + 30), (bx + bw, by + 30)], 3)
        hy = haru_pose(c, (sit_x(1.25), 860), k.t, k.o, ((70, 40), (86, 44)), ((44, -10), (60, -16)), 1.25, k.g)
        c.arc(1060, 900, 60, 0, math.pi); shp(c, '#F2C94C', 4); line(c, [(1000, 900), (1120, 900)], 4); steam(c, 1060, 870, k.t, 3, 60)
        line(c, [(1100, 880), (1150, 820)], 4); line(c, [(1110, 884), (1162, 826)], 4)
        night = 0.0
        if 'Bridge' in k.sec and 0 < k.ts - k.sec['Bridge'] < 1.0:
            c.set_source_rgba(1, 1, 1, .85 * (1 - (k.ts - k.sec['Bridge']))); c.paint()
    floaters(c, k.t, HX, hy - 50, k.cha, 'heart', 5, 200)
    return hy, night

def s100(c, k):   # Arrivals: through the doors of the arrivals hall, back in the signature look
    pos = 100 * travel(k.ts, k.dur); mv = move_amount(k.ts, k.dur)
    vgrad(c, 0, H, ('#EEF2FA', '#F7EEF5'))
    for j in range(-1, 8):                         # tall windows with a night apron and a plane
        x = j * 320 - (pos * .3) % 320
        box(c, x, 60, 300, 460, '#2A2E6E', 5, 4)
        for q in range(12):
            r_ = random.Random(j * 31 + q); c.arc(x + r_.uniform(10, 290), 60 + r_.uniform(10, 300), 1.6, 0, 6.3); c.set_source_rgba(1, 1, 1, .7); c.fill()
    px = 1500 - (pos * .3 + k.t * 20) % 2400
    c.save(); c.translate(px, 360); c.move_to(-160, 0); c.curve_to(-160, -24, 140, -24, 170, 0); c.curve_to(140, 20, -160, 20, -160, 0); shp(c, '#FFFFFF', 3)
    c.move_to(-20, 0); c.line_to(40, 60); c.line_to(70, 60); c.line_to(30, 0); c.close_path(); shp(c, '#FFFFFF', 3)
    c.move_to(-140, -6); c.line_to(-170, -60); c.line_to(-140, -60); c.line_to(-110, -6); c.close_path(); shp(c, '#FFB3CF', 3); c.restore()
    box(c, 0, 520, W, 40, '#DCD6EA', 4)
    period = 1600
    for j in range(-1, 3):
        x0 = j * period - pos % period
        box(c, x0 + 200, 580, 520, 150, '#2B2541', 4, 10); text(c, 'ARRIVALS', x0 + 460, 630, 38, '#FFD36E', center=True)
        for q in range(2): text(c, ('KE 0702   LANDED', 'OZ 1128   ON TIME')[q], x0 + 240, 674 + q * 34, 22, '#E8E2F2')
        box(c, x0 + 900, 560, 420, 300, '#E3EEF8', 4, 6); line(c, [(x0 + 1110, 560), (x0 + 1110, 860)], 4)
        npc(c, x0 + 1450, 860, k.t, LOOKS[(j) % 6], 'wave', face=-1, s=.95); line(c, [(x0 + 1500, 760), (x0 + 1500, 640)], 3); c.arc(x0 + 1500, 620, 26, 0, 6.3); shp(c, '#FFB3CF', 3)
    ground(c, 860, '#F1ECF7', pos)
    bx = 820 - 70
    hy = haru_walk(c, 820, 880, k.t, k.o, walk=mv, phase=2 * math.pi * .85 * pos / 100, g=k.g)
    box(c, bx - 64, 770, 70, 104, '#FFB3CF', 4, 12); line(c, [(bx - 30, 770), (bx - 20, 740)], 5); mob.wheel(c, bx - 50, 880, 8, 0, L); mob.wheel(c, bx - 6, 880, 8, 0, L)
    floaters(c, k.t, HX, hy - 50, k.cha, 'heart', 5, 220)
    return hy, 0.0

# ================================================================ outfits (gender-free) and the diary
outfit('d81', top='#FBF6EC', bottom='#B9C4DA', phones='#FFB3CF', hat='beanie', hat_color='#FFC9DA', coat=True)
outfit('d82', top='#FFF1DC', bottom='#7C9CC8', phones='#FFFFFF', knit=True, prop='phone')
outfit('d83', top='#5A5470', bottom='#2B2B3A', phones='#B9A4FF', coat=True, scarf='#C9B6F2')
outfit('d84', top='#3E4A7A', bottom='#E8E0D0', phones='#C9CED8', coat=True, scarf='#A8D8F5', prop='hot', sleeve='#E9C29B')
outfit('d85', top='#2E2B3A', bottom='#2E2B3A', phones='#F2C94C', scarf='#F4F0FA', prop='bouquet')
outfit('d86', top='#B8B8C8', bottom='#4A4F66', phones='#8FA6C8', coat=True)
outfit('d87', top='#EADCC4', bottom='#6B7A99', phones='#FFE08A', knit=True, scarf='#D98A8A', prop='bags')
outfit('d88', top='#FFFFFF', bottom='#B9A4D8', phones='#E0457B')
outfit('d89', top='#FF9E7A', bottom='#3E4A6B', phones='#FF8A3D', shoe='#FFFFFF', detail='reflect')
outfit('d90', top='#1E1E28', bottom='#1E1E28', phones='#4A4A5E', coat=True)
outfit('d91', top='#9FE3D0', bottom='#7A5A48', phones='#7FE3C8', hat='beanie', hat_color='#8B5E4A')
outfit('d92', top='#7FA6D8', bottom='#6E92C8', phones='#C9B6FF', shoe='#FFFFFF', detail='collar')
outfit('d93', top='#D9C2A8', bottom='#5B5876', phones='#9B6B4E', knit=True, detail='buttons')
outfit('d94', top='#3E4A7A', bottom='#B9B4C8', phones='#8FD0FF', scarf='#F4F0FA')
outfit('d95', top='#FFC9B0', bottom='#FFC9B0', phones='#FF8A7A', prop='cocoa')
outfit('d96', top='#C99A6E', bottom='#3E3A5E', phones='#E0B23C')
outfit('d97', top='#C9A27A', bottom='#4A4F66', phones='#E8D8C0', coat=True, scarf='#FFFFFF', prop='hot', sleeve='#D9B48A')
outfit('d98', top='#7FBF8F', bottom='#3E4A6B', phones='#5FBF7A', prop='tteok')
outfit('d99', top='#7FA6D8', bottom='#7FA6D8', phones='#D9825B', prop='box')
outfit('d100', **dict(ch.OUTFITS['signature'], prop='none'))

DAYS = [  # scene, outfit, place (Korean), place (English)
    (s81, 'd81', '눈 오는 횡단보도', 'SNOWY CROSSWALK'), (s82, 'd82', '쇼핑몰 유리 엘리베이터', 'GLASS ELEVATOR'),
    (s83, 'd83', '급행열차, 한강 철교', 'EXPRESS TRAIN'), (s84, 'd84', '옥상, 그리고 케이블카', 'ROOFTOP & CABLE CAR'),
    (s85, 'd85', '꽃 들고 가는 밤', 'RUNNING LATE'), (s86, 'd86', '새벽 택시, 다리 위', 'DAWN TAXI'),
    (s87, 'd87', '토요일 아침 빵집', 'SATURDAY BAKERY'), (s88, 'd88', '네컷 포토부스', 'PHOTO BOOTH'),
    (s89, 'd89', '해 뜨기 전, 아침 버스', 'MORNING BUS'), (s90, 'd90', '밤의 거리', 'NEON STREET'),
    (s91, 'd91', '놀이공원 관람차', 'AMUSEMENT PARK'), (s92, 'd92', '킥보드로 달려가는 골목', 'CAFE ALLEY'),
    (s93, 'd93', '도서관 창가 자리', 'LIBRARY WINDOW'), (s94, 'd94', '학교 앞 분식집', 'SNACK BAR'),
    (s95, 'd95', '노란 대문 집', 'THE YELLOW GATE'), (s96, 'd96', '빈티지 벼룩시장', 'FLEA MARKET'),
    (s97, 'd97', '공원 벤치', 'PARK BENCH'), (s98, 'd98', '시장 먹자골목', 'NIGHT MARKET'),
    (s99, 'd99', '새 집으로 이사', 'MOVING DAY'), (s100, 'd100', '공항 입국장', 'ARRIVALS'),
]

def page_image(i, title):
    """one diary page: ruled cream paper, DAY number, place, a washi tape and a heart"""
    im = Image.new('RGBA', (W, H), (255, 250, 240, 255)); d = ImageDraw.Draw(im)
    for y in range(180, H, 64): d.line((0, y, W, y), fill=(222, 214, 236), width=3)
    d.line((260, 0, 260, H), fill=(255, 170, 190), width=4)
    for y in range(80, H, 120): d.ellipse((60, y, 120, y + 60), fill=(240, 232, 248), outline=(43, 37, 65), width=5)
    d.rotated = None
    tape = Image.new('RGBA', (360, 90), (255, 179, 207, 200)); td = ImageDraw.Draw(tape)
    for x in range(0, 360, 40): td.line((x, 0, x + 30, 90), fill=(255, 255, 255, 90), width=10)
    im.alpha_composite(tape.rotate(-8, expand=True), (1440, 60))
    f_day = ImageFont.truetype(os.path.join(FONTS, 'Outfit-800.ttf'), 190); f_sm = ImageFont.truetype(os.path.join(FONTS, 'Outfit-800.ttf'), 44)
    f_ko = ImageFont.truetype(os.path.join(FONTS, 'NanumSquareRoundB.ttf'), 84); f_en = ImageFont.truetype(os.path.join(FONTS, 'Outfit-500.ttf'), 40)
    d.text((360, 170), "HARU'S WINTER DIARY", font=f_sm, fill=(255, 122, 168))
    d.text((350, 240), f'DAY {i + 1:02d}', font=f_day, fill=(43, 37, 65))
    d.text((360, 500), DAYS[i][2], font=f_ko, fill=(43, 37, 65))
    d.text((362, 620), DAYS[i][3] + '  ·  ' + title, font=f_en, fill=(140, 130, 170))
    for k_, (x, y, s) in enumerate(((1560, 640, 1.0), (1680, 560, .6), (1460, 520, .45))):
        r = 60 * s; d.ellipse((x - r, y - r, x, y), fill=(255, 122, 168)); d.ellipse((x, y - r, x + r, y), fill=(255, 122, 168))
        d.polygon([(x - r, y - r / 2), (x + r, y - r / 2), (x, y + r)], fill=(255, 122, 168))
    a = np.array(im); bgra = np.dstack([a[..., 2], a[..., 1], a[..., 0], a[..., 3]]).copy()
    return cairo.ImageSurface.create_for_data(bgra, cairo.FORMAT_ARGB32, W, H), bgra

def grain_surfaces():
    r = np.random.default_rng(5); out = []
    for _ in range(3):
        n = r.integers(0, 255, (H // 2, W // 2), dtype=np.uint8)
        a = np.zeros((H // 2, W // 2, 4), np.uint8); a[..., 0] = a[..., 1] = a[..., 2] = n; a[..., 3] = 255
        out.append((cairo.ImageSurface.create_for_data(a, cairo.FORMAT_ARGB32, W // 2, H // 2), a))
    return out

def norm_section(s):
    s = s.split(':')[0].split(' - ')[0].strip(); return s

class DRide:
    def __init__(self, starts, ends, total, fps, timing_dir, titles):
        self.s, self.e, self.total, self.fps, self.n = starts, ends, total, fps, len(starts)
        self.titles = titles; self.pages = {}; self.grain = grain_surfaces(); self.cover = 0.0
        self.chorus, self.sec = [], []
        for i in range(self.n):
            ivs, sec = [], {}
            p = os.path.join(timing_dir, f'{81 + i}.json')
            lines = json.load(open(p)) if os.path.exists(p) else []
            for l in lines:
                nm = norm_section(l.get('section', ''))
                if l.get('start') is not None: sec.setdefault(nm, l['start'])
                if l.get('start') is not None and ('Chorus' in nm or nm in ('Part Two', 'Final')):
                    a, b = l['start'] - .3, l['end'] + .6
                    if ivs and a - ivs[-1][1] < 2.5: ivs[-1][1] = max(ivs[-1][1], b)
                    else: ivs.append([a, b])
            self.chorus.append(ivs); self.sec.append(sec)

    def track_at(self, t):
        if t < self.s[0]: return 'pre', 0
        for i in range(self.n):
            if t < self.e[i]: return 'song', i
            if i + 1 < self.n and t < self.s[i + 1]: return 'gap', i
        return 'post', self.n - 1

    def cover_at(self, t):
        """(amount 0..1, phase): the page rises over the old day, then slides off to the left on the new one"""
        k, i = self.track_at(t)
        if k != 'gap': return 0.0, 0, i
        e, nx = self.e[i], self.s[i + 1]; mid = e + .9 + .45
        if t < mid: return sm((t - (e + .9)) / .45), 0, i
        return 1 - sm((t - (nx - .75)) / .7), 1, i

    def gestures(self, t):
        k, i = self.track_at(t); reach = press = ba = 0.0; don = 1.0
        if k == 'pre':
            don = sm((t - .9) / .9)
            reach = sm((t - .6) / .3) * (1 - sm((t - (self.s[0] - .9)) / .3))
            u = t - (self.s[0] - 1.6); press = max(0, math.sin(u / .5 * math.pi)) if 0 < u < .5 else 0
            ba = sm((t - (self.s[0] - 1.3)) / .2) * (1 - sm((t - self.s[0] - .3) / .3))
        elif k == 'post':
            u = t - self.e[-1]; don = 1 - sm((u - .5) / 1.2)
            reach = sm((u - .3) / .3) * (1 - sm((u - 2.0) / .3))
        elif k == 'gap':
            u = t - self.e[i]
            reach = sm((u - .05) / .25) * (1 - sm((u - .8) / .2))
            press = max(0, math.sin((u - .3) / .4 * math.pi)) if .3 < u < .7 else 0
            ba = sm((u - .4) / .15) * (1 - sm((u - .85) / .15))
        return dict(reach=reach, press=press, don=don), ba

    def chorus_at(self, i, ts):
        a = 0.0
        for x, y in self.chorus[i]: a = max(a, min(sm((ts - x) / .6), 1 - sm((ts - y) / .8)))
        return a

    def frame(self, t):
        kind, i = self.track_at(t)
        cov, ph, gi = self.cover_at(t)
        j = i if not (kind == 'gap' and ph == 1) else i + 1
        g, ba = self.gestures(t)
        if kind == 'gap' and ph == 1: g = dict(reach=0, press=0, don=1); ba = 0.0
        fn, o = DAYS[j][0], DAYS[j][1]
        dur = self.e[j] - self.s[j]; ts = t - self.s[j]
        tt = t if t < self.e[-1] + 1.0 else self.e[-1] + 1.0
        k = K(ts=ts, dur=dur, u=max(0.0, min(1.0, ts / dur)), t=tt, g=g, cha=self.chorus_at(j, ts), o=o, sec=self.sec[j])
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        HAND[0] = None
        hy, night = fn(c, k)
        if ba > .02:      # play bubble above the head
            c.save(); c.translate(HX + 60, hy - 100); c.scale(.6 + .4 * ba, .6 + .4 * ba); c.push_group(); rr(c, -44, -32, 88, 64, 18); shp(c, '#FFFFFF')
            c.move_to(-12, -16); c.line_to(18, 0); c.line_to(-12, 16); c.close_path(); c.set_source_rgb(*hx('#FF2D87')); c.fill()
            c.pop_group_to_source(); c.paint_with_alpha(ba); c.restore()
        # film look: soft pink vignette + grain
        g_ = cairo.RadialGradient(W / 2, H / 2, 500, W / 2, H / 2, 1150); g_.add_color_stop_rgba(0, 1, .8, .88, 0); g_.add_color_stop_rgba(1, 1, .78, .86, .22)
        c.set_source(g_); c.paint()
        gs = self.grain[int(t * 12) % 3][0]
        c.save(); c.scale(2, 2); c.set_source_surface(gs, 0, 0); c.paint_with_alpha(.045); c.restore()
        self.cover = cov
        if cov > 0:
            if gi not in self.pages: self.pages[gi] = page_image(gi + 1, self.titles[gi + 1])
            ps = self.pages[gi][0]
            c.save()
            if ph == 0: c.translate(0, H * (1 - cov))
            else: c.translate(-W * (1 - cov) * 1.05, 0); c.rotate(-.05 * (1 - cov))
            c.rectangle(0, 0, W, H); c.set_source_rgba(0, 0, 0, .18); c.translate(10, 14); c.fill(); c.translate(-10, -14)
            c.set_source_surface(ps, 0, 0); c.paint(); c.restore()
        s.flush()
        rgb = np.ndarray((H, W, 4), np.uint8, s.get_data())[..., [2, 1, 0]].copy()
        night = night * (1 - cov)
        return Image.fromarray(rgb, 'RGB'), night, hy - HEAD_Y0, ba
