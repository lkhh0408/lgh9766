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

# ---------------------------------------------------------------- v2 helpers (scenes that move Haru across the screen set k.hx)
import front as FR

def glide(ts, T, D, ramp=.6):
    """distance covered after ts seconds of a move of length D that takes T seconds, soft start and stop"""
    if ts <= 0: return 0.0
    if ts >= T: return float(D)
    return D * travel(ts, T, ramp) / max(1e-6, travel(T, T, ramp))

def stars(c, t, n=70, y1=500, a=1.0, seed=0, dy=0.0):
    for j in range(n):
        r_ = random.Random(j + seed * 1000); y = r_.uniform(0, y1) + dy
        if y < -5 or y > H: continue
        c.arc(r_.uniform(0, W), y, r_.uniform(1, 2.4), 0, 6.3); c.set_source_rgba(1, 1, 1, a * (.5 + .4 * math.sin(t + j))); c.fill()

def run_pose(c, t, o, prop='bottle', rate=1.45):
    """runner at the origin (feet on y=0), like mob.run, with a choice of what is in the front hand.
    Returns the head centre in local units."""
    ph = t * 2 * math.pi * rate
    pants, top = hx(o['bottom']), hx(o['top'])
    bob = 9 * abs(math.cos(ph))
    c.save(); c.rotate(math.radians(6))
    hip = (0, -86 - bob)
    def leg(p, back):
        a = math.radians(40) * math.sin(p); bend = math.radians(80) * max(0, math.cos(p)) + math.radians(12)
        x1, y1 = hip[0] + 44 * math.sin(a), hip[1] + 44 * math.cos(a)
        x2, y2 = x1 + 42 * math.sin(a - bend), y1 + 42 * math.cos(a - bend)
        mob.paint_leg(c, hip, (x1, y1), (x2, y2), pants, L, back)
    sh = (2, hip[1] - 62)
    def arm(p, back):
        a = -math.radians(40) * math.sin(p)
        c.set_line_width(12); c.set_source_rgb(*lerp(top, (.3, .2, .1), .3 if back else 0))
        x1, y1 = sh[0] + 32 * math.sin(a), sh[1] + 32 * math.cos(a)
        x2, y2 = x1 + 28 * math.sin(a + math.radians(95)), y1 + 28 * math.cos(a + math.radians(95))
        mob.poly(c, [sh, (x1, y1), (x2, y2)]); return x2, y2
    leg(ph + math.pi, True); arm(ph, True)
    mob.torso(c, hip, o, L, top)
    leg(ph, False)
    mob.head(c, 6, hip[1] - 116, t, o, L)
    hx_, hy_ = arm(ph + math.pi, False)
    if prop == 'bottle':
        c.set_line_width(3); c.rectangle(hx_ - 8, hy_ - 30, 16, 34); shp(c, '#7FD3F7', 3)
        c.rectangle(hx_ - 5, hy_ - 38, 10, 8); shp(c, o['phones'], 3)
        c.arc(hx_, hy_ - 6, 8, 0, 2 * math.pi); shp(c, ch.SKIN, 3)
    else:
        ch._prop(c, prop, hx_ + 2, hy_ + 8, t, L, o.get('sleeve', '#C68B59'))
    c.restore()
    a = math.radians(6); x, y = 6, hip[1] - 116
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)

# ---------------------------------------------------------------- 84 Blue Hour: rooftop walk, then into the cable car for real
def cable_car(c, fx, fy, open_, draw_haru, door_clip_haru=True, col='#FFD9E4'):
    """side view of a cable-car cabin with its floor centre at (fx, fy). The door is the left end of the side facing us.
    draw_haru() is called between the inside and the shell, then again clipped to the outside of the door."""
    line(c, [(fx, fy - 330), (fx, fy - 420)], 7); box(c, fx - 26, fy - 436, 52, 24, '#5B5876', 4, 8)
    rr(c, fx - 180, fy - 330, 360, 340, 34); c.set_source_rgb(*hx('#36407E')); c.fill()
    box(c, fx - 150, fy - 120, 300, 40, '#4C5698', 3, 8)                                    # bench along the back wall
    hy = draw_haru()
    c.new_path(); rr(c, fx - 180, fy - 330, 360, 340, 34)
    rr(c, fx - 60, fy - 300, 210, 140, 18); rr(c, fx - 165, fy - 300, 95, 294, 14)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.set_source_rgb(*C(col)); c.fill_preserve(); c.set_source_rgb(*L); c.set_line_width(5); c.stroke(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
    rr(c, fx - 60, fy - 300, 210, 140, 18); c.set_source_rgba(.85, .92, 1, .16); c.fill()
    line(c, [(fx - 180, fy - 40), (fx + 180, fy - 40)], 3)
    box(c, fx - 90, fy - 352, 180, 28, '#FFF4C2', 4, 10); text(c, 'BLUE HOUR', fx, fy - 331, 18, '#5B6FA8', center=True)
    off = 100 * open_                                                                         # sliding door
    c.new_path(); rr(c, fx - 165 + off, fy - 300, 95, 294, 14); rr(c, fx - 155 + off, fy - 288, 75, 120, 10)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.set_source_rgb(*mix(col, '#FFFFFF', .25)); c.fill_preserve(); c.set_source_rgb(*L); c.set_line_width(4); c.stroke(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
    rr(c, fx - 155 + off, fy - 288, 75, 120, 10); c.set_source_rgba(.85, .92, 1, .25); c.fill()
    if door_clip_haru:
        c.save(); c.rectangle(-4000, -4000, fx - 165 + 4000, 9000); c.clip(); draw_haru(); c.restore()
    return hy

def s84(c, k):
    dur, ts = k.dur, k.ts; s_ = 1.05
    Tw = .40 * dur; spd = 105.0
    XS = spd * travel(Tw, Tw, 2.0); wpos = spd * travel(ts, Tw, 2.0)
    blue = sm(k.u / .45)
    a = math.radians(21); dx_, dy_ = math.cos(a), -math.sin(a)
    FX0, FY0 = XS + 1090, 880.0
    Ta, Td = Tw - 7.0, Tw + 8.0; Tin0, Tin = Tw + 3.0, 2.6
    if ts < Td:
        u = max(0.0, min(1.0, (ts - Ta) / (Tw + 1 - Ta))); sc = 1500 * (1 - u) ** 2.2
    else: sc = -38 * travel(ts - Td, 1e5, 4.0) * 0 + 38 * travel(ts - Td, 1e5, 4.0)
    fx, fy = FX0 + sc * dx_, FY0 + sc * dy_
    open_ = sm((ts - (Tw + 1.4)) / 1.0) * (1 - sm((ts - (Tw + 6.0)) / 1.0))
    din = glide(ts - Tin0, Tin, FX0 - (820 + XS), .5)
    if ts < Tw: hxw, hgy, walk, dist = 820 + wpos, 880.0, move_amount(ts, Tw, 2.0), wpos
    else:
        hxw, hgy = 820 + XS + din + (fx - FX0), fy
        walk = move_amount(ts - Tin0, Tin, .5) if Tin0 <= ts <= Tin0 + Tin else 0.0; dist = XS + din
    if ts < Td: camx, camy = min(wpos, XS), 0.0
    else:
        e = sm((ts - Td) / 8.0); camx, camy = fx - (1090 + (1000 - 1090) * e), fy - (880 + (700 - 880) * e)
    sway = .02 * math.sin(k.t * 1.3) * sm((ts - Td) / 2.0)
    # sky, far city, tower
    vgrad(c, 0, H, (mix('#F7B8A8', '#2E3A86', blue), mix('#FAD6C8', '#5E6CC4', blue), mix('#FFE9D6', '#A99BE0', blue)))
    stars(c, k.t, 70, 520, a=sm((blue - .5) / .4), seed=84, dy=-camy * .05)
    c.save(); c.translate(0, -camy * .22)
    skyline(c, camx, .12, 820, (mix('#E0C8D8', '#3B4791', blue), mix('#D8D0EA', '#45509C', blue)), lit=sm((k.u - .15) / .25), seed=84, hmin=120, hmax=300)
    tower(c, 1520 - (camx * .12) % 2600, 820, 1.0, sm((k.u - .2) / .2))
    c.restore()
    c.save(); c.translate(0, -camy * .45)
    skyline(c, camx, .4, 1000, (mix('#D8C2D8', '#353F86', blue), mix('#CFC6E8', '#3E4A92', blue)), lit=sm((k.u - .15) / .25), seed=841, hmin=140, hmax=320, wmin=150, wmax=240)
    c.restore()
    if k.u > .1 and camy > -40: string_lights(c, -40, W + 40, 110 - camy * 3, 60, k.t, n=16, lit=sm((k.u - .1) / .2))
    # the rooftop and the building below it (world)
    c.save(); c.translate(-camx, -camy)
    x0, x1 = camx - 100, camx + W + 100
    c.rectangle(x0, 790, x1 - x0, 300); c.set_source_rgb(*mix('#E9E2EE', '#7E80B8', blue)); c.fill(); line(c, [(x0, 790), (x1, 790)], 4)
    c.rectangle(x0, 1090, x1 - x0, 3000); c.set_source_rgb(*mix('#D9C7DD', '#4A4F8E', blue)); c.fill(); line(c, [(x0, 1090), (x1, 1090)], 5)
    for yy in range(1130, 1090 + 3000, 130):
        if yy - camy > H + 20 or yy - camy < -100: continue
        for xx in range(int(x0 // 150) * 150, int(x1), 150):
            box(c, xx + 30, yy, 80, 80, mix('#FFF4D6', '#FFE08A', blue) if (xx // 150 + yy // 130) % 3 else mix('#E8E0F0', '#5E64A0', blue), 3, 6)
    rail_end = FX0 - 300
    for xx in range(int(x0 // 90) * 90, int(min(x1, rail_end)), 90): line(c, [(xx, 790), (xx, 705)], 6, '#F4F0FA'); line(c, [(xx, 790), (xx, 705)], 2)
    if x0 < rail_end:
        for yy in (705, 748): line(c, [(x0, yy), (min(x1, rail_end), yy)], 8, '#F4F0FA'); line(c, [(x0, yy), (min(x1, rail_end), yy)], 3)
    # station: platform, gantry, sign
    c.rectangle(FX0 - 300, 880, 700, 210); c.set_source_rgb(*mix('#F4EEF7', '#9C9ED0', blue)); c.fill()
    line(c, [(FX0 - 300, 900), (FX0 + 400, 900)], 8, '#FFD36E')
    for px in (FX0 - 300, FX0 + 300):
        line(c, [(px, 880), (px, 400)], 16, '#E8E2F2'); line(c, [(px, 880), (px, 400)], 4)
    box(c, FX0 - 330, 372, 660, 40, '#E8E2F2', 4, 8)
    box(c, FX0 - 400, 560, 150, 60, '#2B2541', 4, 10); text(c, 'CABLE', FX0 - 325, 600, 24, '#FFD36E', center=True)
    gx, gy = FX0, FY0 - 428
    line(c, [(gx - 3000 * dx_, gy - 3000 * dy_), (gx + 6000 * dx_, gy + 6000 * dy_)], 4, '#E6E6F2'); line(c, [(gx - 3000 * dx_, gy - 3000 * dy_), (gx + 6000 * dx_, gy + 6000 * dy_)], 1.5)
    def draw_haru():
        return haru_walk(c, hxw, hgy, k.t, k.o, walk=walk, phase=2 * math.pi * dist / 170, g=k.g, s=s_)
    c.save(); c.translate(fx, fy - 428); c.rotate(sway); c.translate(-fx, -(fy - 428))
    if ts > Ta - 1: hy = cable_car(c, fx, fy, open_, draw_haru)
    else: hy = draw_haru()
    c.restore()
    c.restore()
    hy -= camy; k.hx = hxw - camx + 6 * s_
    floaters(c, k.t, k.hx, hy - 50, k.cha * .7, 'sparkle', 5, 240)
    return hy, (.55 * blue if ts < Td else .7)

# ---------------------------------------------------------------- 85 Take Your Time: running with the flowers
def s85(c, k):
    pos = 400 * travel(k.ts, k.dur, 1.5)
    vgrad(c, 0, 860, ('#232A5C', '#4A3F7E', '#8C6FA8'))
    stars(c, k.t, 80, 400, seed=85)
    skyline(c, pos, .2, 700, ('#3B3870', '#463F7C'), lit=1.0, seed=851, hmin=200, hmax=380)
    skyline(c, pos, .6, 860, ('#C98A7A', '#B87A6E', '#D49A86'), lit=1.0, seed=852, hmin=230, hmax=330, wmin=200, wmax=300)
    for j in range(5):
        x = (j * 620 - pos * .6) % 3100 - 300; string_lights(c, x, x + 520, 560, 50, k.t, n=10)
    ground(c, 860, '#5C4F7A', pos, dcol='#8C7FB0')
    for j in range(-1, 4): lamp(c, j * 900 - pos % 900 + 300, 860, 1.0, 320)
    bokeh(c, k.t, 22, seed=85, scroll=pos, f=.3, a=.3)
    o = ch.OUTFITS[k.o]; mob.O = o
    c.save(); c.translate(800, 880); hx_, hy_ = run_pose(c, k.t, o, 'bouquet', 1.35); c.restore()
    for j in range(3):                                   # petals flying off behind
        u_ = (k.t * .9 + j * .33) % 1
        c.arc(780 - 260 * u_, 700 + 60 * math.sin(u_ * 7 + j), 6, 0, 6.3); c.set_source_rgba(*hx(('#FF9EC4', '#FFFFFF', '#FFD36E')[j]), 1 - u_); c.fill()
    hy = 880 + hy_; k.hx = 800 + hx_
    floaters(c, k.t, k.hx, hy - 50, k.cha, 'heart', 5, 220)
    return hy, .85

# ---------------------------------------------------------------- 88 모르는 척: what the photo-booth camera sees
BOOTH_POSES = [  # (left hand, right hand) relative to the head centre, head tilt
    (((-14, 112), (44, -8)), -.10),      # V by the face
    (((-30, -74), (30, -74)), .0),       # heart over the head
    (((-38, 26), (38, 26)), .08),        # cheeks
    (((-34, -60), (34, -60)), -.05),     # bunny ears
]
def _booth_extra(c, x, hy, s, pose, a=1.0):
    if pose == 1: heart(c, x, hy - 92 * s, 1.3 * s, '#FF7AA8', a)
    if pose == 3:
        for sx in (-1, 1):
            c.save(); c.translate(x + sx * 34 * s, hy - 70 * s); c.rotate(sx * .15); c.scale(s, s)
            for d in (-5, 5): rr(c, d - 4, -30, 8, 28, 4); shp(c, ch.SKIN, 3)
            c.restore()
    if pose == 0:
        c.save(); c.translate(x + 44 * s, hy - 18 * s); c.rotate(.2); c.scale(s, s)
        for d in (-5, 5): rr(c, d - 4, -30, 8, 28, 4); shp(c, ch.SKIN, 3)
        c.restore()

def s88(c, k):
    every = 7.0; ts = max(0.0, k.ts); n = int(ts // every); ph = (ts % every) / every
    pose = n % 4; prev = (n - 1) % 4 if n > 0 else 0
    blend = sm((ph - .02) / .1)
    hands = tuple(tuple(BOOTH_POSES[prev][0][q][j] + (BOOTH_POSES[pose][0][q][j] - BOOTH_POSES[prev][0][q][j]) * blend for j in (0, 1)) for q in (0, 1))
    tilt = BOOTH_POSES[prev][1] + (BOOTH_POSES[pose][1] - BOOTH_POSES[prev][1]) * blend
    # backdrop: a soft pink curtain with pleats, the booth light from the front
    vgrad(c, 0, H, ('#FFE3EC', '#FFD0DF'))
    for j in range(24):
        x = j * 84 + 10 * math.sin(k.t * .5 + j)
        g = cairo.LinearGradient(x, 0, x + 84, 0); g.add_color_stop_rgba(0, 1, 1, 1, .0); g.add_color_stop_rgba(.5, 1, 1, 1, .22); g.add_color_stop_rgba(1, .85, .5, .62, .12)
        c.rectangle(x, 0, 84, H); c.set_source(g); c.fill()
    glow(c, 900, 420, 520, (1, 1, 1), .35)
    s_ = 2.5; X, HY = 880, 400
    box(c, X - 150, HY + 116 * s_ + 6, 300, 40, '#E5D4FF', 4, 14)                               # stool
    g = k.g
    FR.front(c, X, HY, k.t, k.o, s=s_, legs='sit', hands=hands if not g.get('reach') else None, don=g.get('don', 1), reach=g.get('reach', 0), press=g.get('press', 0), tilt=tilt)
    _booth_extra(c, X, HY, s_, pose, blend)
    # viewfinder corners + countdown on the booth screen
    for (cx_, cy_, sx, sy) in ((300, 120, 1, 1), (1500, 120, -1, 1), (300, 960, 1, -1), (1500, 960, -1, -1)):
        line(c, [(cx_, cy_ + 60 * sy), (cx_, cy_), (cx_ + 60 * sx, cy_)], 7, '#FFFFFF')
    cd = 3 - int((ph - .4) / .12) if .4 <= ph < .76 else 0
    if cd > 0 and k.ts > 0:
        c.arc(1400, 230, 64, 0, 6.3); c.set_source_rgba(1, 1, 1, .85); c.fill(); text(c, str(cd), 1400, 262, 88, '#FF7AA8', center=True)
    # the printed strip, one photo per flash
    sx0 = 1600; box(c, sx0, 110, 230, 820, '#FFFFFF', 4, 10)
    shots = n % 4 + (1 if ph > .8 else 0) if k.ts > 0 else 0
    for q in range(4):
        fy = 130 + q * 190; box(c, sx0 + 18, fy, 194, 170, ('#FFE3EE', '#E3EEFF', '#FFF6D6', '#E8FFF2')[q], 3, 6)
        if q < shots:
            c.save(); rr(c, sx0 + 18, fy, 194, 170, 6); c.clip()
            FR.front(c, sx0 + 115, fy + 72, k.t, k.o, s=.62, legs='none', hands=BOOTH_POSES[q][0], tilt=BOOTH_POSES[q][1])
            _booth_extra(c, sx0 + 115, fy + 72, .62, q)
            c.restore()
    text(c, 'HARU', sx0 + 115, 900, 26, '#FF7AA8', center=True)
    if k.ts > 0 and .76 < ph < .92:
        c.set_source_rgba(1, 1, 1, .9 * (1 - (ph - .76) / .16)); c.paint()
    k.hx = X; k.bub = (190, -170)
    hy = HY
    floaters(c, k.t, X, hy - 60, k.cha, 'heart', 6, 300)
    return hy, 0.0

# ---------------------------------------------------------------- 89 Morning Person: run to the stop, the bus pulls in, step up, doors close, off we go
def city_bus(c, bx, gy, t, open_, draw_inside, draw_outside_haru=None):
    """side view of a city bus heading right; bx = centre of the front door, gy = road. Floor inside at gy - 60."""
    col, stripe = '#8ED9C8', '#FF9EC4'
    x0, x1, yt, yb = bx - 700, bx + 110, gy - 390, gy - 30
    c.new_path(); rr(c, x0, yt, x1 - x0, yb - yt, 30); c.set_source_rgb(*hx('#3F4C80')); c.fill()        # inside
    for j in range(5):
        npc(c, bx - 620 + j * 115, gy - 60, t, LOOKS[(j + 2) % 6], face=1, s=.85)
    hy = draw_inside()
    c.new_path(); rr(c, x0, yt, x1 - x0, yb - yt, 30)
    wins = [(bx - 670 + j * 115, yt + 50, 100, 130) for j in range(5)]
    for (wx, wy, ww, wh) in wins: rr(c, wx, wy, ww, wh, 10)
    rr(c, bx - 58, yt + 40, 116, yb - yt - 46, 10)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.set_source_rgb(*hx(col)); c.fill_preserve(); c.set_source_rgb(*L); c.set_line_width(5); c.stroke(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
    for (wx, wy, ww, wh) in wins: rr(c, wx, wy, ww, wh, 10); c.set_source_rgba(.85, .93, 1, .2); c.fill()
    c.rectangle(x0 + 4, yb - 110, bx - 62 - x0, 26); c.set_source_rgb(*hx(stripe)); c.fill()
    c.move_to(bx + 66, yt + 40); c.line_to(x1 - 6, yt + 60); c.line_to(x1 - 2, yt + 200); c.line_to(bx + 66, yt + 200); c.close_path(); shp(c, '#CFE8FF', 4)   # windscreen
    box(c, x0 + 40, yt + 8, 150, 34, '#2B2541', 3, 8); text(c, '07  RIVERSIDE', x0 + 115, yt + 33, 16, '#FFD36E', center=True)
    c.arc(x1 - 6, yb - 70, 10, 0, 6.3); shp(c, '#FFF4C2', 3)
    w = 54 * (1 - .82 * open_)                                                                    # folding doors
    for side in (-1, 1):
        dx0 = bx + side * (58 - w) if side > 0 else bx - 58
        c.new_path(); rr(c, dx0, yt + 40, w, yb - yt - 46, 6); rr(c, dx0 + 8, yt + 56, max(1, w - 16), 170, 4)
        c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.set_source_rgb(*mix(col, '#FFFFFF', .3)); c.fill_preserve(); c.set_source_rgb(*L); c.set_line_width(3.5); c.stroke(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
        rr(c, dx0 + 8, yt + 56, max(1, w - 16), 170, 4); c.set_source_rgba(.85, .93, 1, .25); c.fill()
    for wx_ in (bx - 560, bx - 150): mob.wheel(c, wx_, gy - 36, 46, -bx / 46, L)
    if draw_outside_haru: hy = draw_outside_haru()
    return hy

def s89(c, k):
    dur, ts = k.dur, k.ts; u = k.u; sun = sm(u / .6)
    T1 = .46 * dur; vr = 420.0; vw = 140.0
    # Haru's distance: run, slow to a walk, stop at the bus stop; after the bus leaves he rides with it
    def haru_x(t_):
        if t_ < T1 - 3.0: return vr * travel(t_, 1e5, 1.5)
        tau = max(0.0, min(3.0, t_ - (T1 - 3.0)))
        return vr * travel(T1 - 3.0, 1e5, 1.5) + vr * (1 - (1 - tau / 3) ** 3)
    XH = haru_x(T1)
    Td = T1 + 4.6
    bus_d = 520 * travel(ts - Td, 1e5, 4.0) if ts > Td else 0.0
    hxw = haru_x(ts) + bus_d
    ub = max(0.0, min(1.0, (ts - (T1 - 7.0)) / 7.0)); bxw = XH - 3000 * (1 - ub) ** 2 + bus_d
    pos = hxw
    vgrad(c, 0, 860, (mix('#2B2F6E', '#9FD0FF', sun), mix('#7A64A8', '#FFE3C8', sun), mix('#E8A0A8', '#FFF3D6', sun)))
    gl = sm((u - .2) / .4); glow(c, 1500, 760 - 400 * gl, 300, (1, .85, .6), .6 * gl); c.arc(1500, 760 - 400 * gl, 60, 0, 6.3); c.set_source_rgba(1, .9, .6, gl); c.fill()
    skyline(c, pos, .25, 760, (mix('#4A4A86', '#C9D6EE', sun), mix('#5A4E8E', '#E2D6EE', sun)), lit=1 - sun, seed=89, hmin=120, hmax=300)
    period = 900
    for j in range(-1, 4):
        x0 = j * period - (pos * .9) % period
        building(c, x0 + 60, 860, 280, 250, mix('#8E86B8', '#FFE3D3', sun), lit=1 - sun, seed=j, roof=mix('#6E64A0', '#E9A9A0', sun))
        building(c, x0 + 420, 860, 300, 300, mix('#7E8EB8', '#E3EEFF', sun), lit=1 - sun, seed=j + 3, roof=mix('#5E6EA0', '#9DB8F5', sun))
    ground(c, 860, mix('#6E6A92', '#F3E9F7', sun), pos, dcol='#FFFFFF')
    c.rectangle(0, 940, W, 140); c.set_source_rgb(*mix('#5C587E', '#DCD6EA', sun)); c.fill(); line(c, [(0, 940), (W, 940)], 4)
    stop_x = XH - pos + 800 - 190                                                                    # bus stop sign by the kerb
    if -200 < stop_x < W + 200:
        line(c, [(stop_x, 880), (stop_x, 600)], 8, '#5B5876'); c.arc(stop_x, 590, 44, 0, 6.3); shp(c, '#FFFFFF', 5); text(c, 'BUS', stop_x, 600, 24, '#3FBF8F', center=True)
        box(c, stop_x - 160, 640, 120, 160, '#E8F4FF', 4, 8)
    o = ch.OUTFITS[k.o]; mob.O = o
    open_ = sm((ts - (T1 + .2)) / .7) * (1 - sm((ts - (T1 + 3.0)) / .7))
    step = sm((ts - (T1 + 1.1)) / 1.0); inside = ts >= T1 + 1.1
    gyb = 880; bsx = bxw - pos + 800
    tau = max(0.0, min(3.0, ts - (T1 - 3.0))); spd_now = vr * (1 - tau / 3) ** 2
    if ts < T1 - 1.8:
        def runner():
            c.save(); c.translate(800, 880); hx_, hy_ = run_pose(c, k.t, o, 'bottle', 1.45); c.restore(); return 880 + hy_
        draw = runner; k.hx = 827
    else:
        wv = min(1.0, spd_now / 150) if ts < T1 else (sm((ts - (T1 + 1.1)) / .3) * (1 - sm((ts - (T1 + 1.8)) / .3)) * .6)
        gy_h = 880 - 60 * step
        def draw():
            return haru_walk(c, 800, gy_h, k.t, k.o, walk=wv, phase=2 * math.pi * (haru_x(min(ts, T1)) + 120 * step) / 170, g=k.g, s=1.0)
        k.hx = 806
    if ts > T1 - 8.0 and bsx < W + 900:
        hy = city_bus(c, bsx, gyb, k.t, open_, draw if inside else (lambda: 0), None if inside else draw)
    else: hy = draw()
    floaters(c, k.t, k.hx, hy - 40, k.cha, 'sparkle', 5, 240)
    return hy, .6 * (1 - sun)

# ---------------------------------------------------------------- 91 TMI: bumper cars, climb out, walk to the wheel, step into a gondola, the wheel turns
def gondola(c, px, py, col, open_=0.0, inner=None, glow_a=0.0):
    """gondola hanging from (px, py); cabin floor at py + 255. inner() draws whoever is inside."""
    line(c, [(px, py), (px, py + 30)], 5)
    rr(c, px - 110, py + 30, 220, 240, 30); c.set_source_rgb(*hx('#2C2A6A')); c.fill()
    hy = inner() if inner else None
    c.new_path(); rr(c, px - 110, py + 30, 220, 240, 30); rr(c, px - 95, py + 56, 190, 109, 16)
    if open_ > 0: rr(c, px - 50, py + 165, 100, 90, 4)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.set_source_rgb(*C(col)); c.fill_preserve(); c.set_source_rgb(*L); c.set_line_width(4); c.stroke(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
    rr(c, px - 95, py + 56, 190, 109, 16); c.set_source_rgba(.85, .9, 1, .14 + .25 * glow_a); c.fill()
    off = 100 * open_
    box(c, px - 50 + off, py + 165, 100, 90, mix(col, '#FFFFFF', .3), 3, 4)
    return hy

def s91(c, k):
    dur, ts = k.dur, k.ts
    p2 = k.sec.get('Part Two', .62 * dur); Tx = max(20.0, p2 - 20.0)
    Rw = 900.0; n_g = 16; om = 2 * math.pi / 80
    Hx_, Hy_ = 2420.0 + 820, 945 - 255 - Rw
    Tb = Tx + 16.0
    ang0 = lambda t_: math.pi / 2 - om * (t_ - Tb)          # angle of Haru's gondola (counter-clockwise)
    # Haru through the sequence (world coordinates; the bumper arena is the screen at camera 0)
    jx_amp = 1 - sm((ts - Tx) / 1.5)
    jx = 16 * math.sin(k.t * 2.3) * jx_amp; jy = 6 * math.sin(k.t * 5) * jx_amp
    stand = sm((ts - (Tx + 1.5)) / 1.5); climb = (ts - (Tx + 3.0)) / 1.2
    wstart = Tx + 4.2; xc = sit_x(1.0) + 6 + 110
    walk_T = 10.0; walk_d = Hx_ - xc
    a_h = ang0(ts); gpx, gpy = Hx_ + Rw * math.cos(a_h), Hy_ + Rw * math.sin(a_h)
    seat = sm((ts - (Tb + 1.0)) / 1.2)
    # camera
    if ts < wstart: cx_, cy_, z = 960.0, 540.0, 1.0
    elif ts < Tb + 2.5:
        hxw = xc + glide(ts - wstart, walk_T, walk_d, .8) if ts < Tb else gpx
        cx_, cy_, z = hxw + 140, 540.0, 1.0
    else:
        e = sm((ts - (Tb + 2.5)) / 7.0)
        fcx, fcy = gpx + 140, 540 + (gpy + 255 - 945)
        cx_, cy_, z = fcx + (Hx_ - fcx) * e, fcy + (Hy_ + 60 - fcy) * e, 1 - .55 * e
    nt = sm((ts - wstart) / 12.0)
    night = .8 * nt
    vgrad(c, 0, H, (mix('#FFE3EE', '#1E2058', nt), mix('#F3DDF0', '#4A3C8E', nt), mix('#E5D4FF', '#B08AD0', nt)))
    stars(c, k.t, 90, 700, a=nt, seed=91)
    skyline(c, cx_ * .1, 1.0, 1000 - (1 - z) * 260, (mix('#D7C2F5', '#2E2C6E', nt), mix('#CDBAE8', '#3A3480', nt)), lit=nt, seed=91, hmin=80, hmax=220)
    c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-cx_, -cy_)
    # amusement-park ground
    c.rectangle(-600, 945, Hx_ + 2400, 1600); c.set_source_rgb(*mix('#CFC2EA', '#3A3470', nt)); c.fill(); line(c, [(-600, 945), (Hx_ + 1800, 945)], 4)
    # bumper arena (left)
    c.rectangle(-200, 620, 2120, 325); c.set_source_rgb(*hx('#CFC2EA')); c.fill(); line(c, [(-200, 620), (1920, 620)], 4)
    for j in range(13):
        for q in range(3):
            if (j + q) % 2: c.rectangle(j * 170 - 140 + q * 20, 640 + q * 100, 170, 100); c.set_source_rgba(1, 1, 1, .25); c.fill()
    for xx in range(-200, 1921, 160): line(c, [(xx, 620), (xx, 300)], 4, '#E8E2F2')
    string_lights(c, -200, 1920, 300, 60, k.t, n=20)
    for j, (col, lk) in enumerate((('#7FD3F7', LOOKS[0]), ('#FFD36E', LOOKS[3]), ('#B9E4C9', LOOKS[5]))):
        bx = 300 + j * 640 + 160 * math.sin(k.t * .7 + j * 2); by = 760 + 60 * math.sin(k.t * .9 + j)
        if abs(bx - 820) < 220: bx += 440
        npc(c, bx - 10, by + 10, k.t, lk, 'sit', face=-1 if j % 2 else 1, s=.8)
        box(c, bx - 110, by - 20, 220, 80, col, 4, 36); box(c, bx - 120, by + 40, 240, 26, '#2B2541', 3, 13)
    hcx, hcy = 820 + jx, 760 + jy                          # Haru's car
    def car():
        box(c, hcx - 130, hcy, 260, 90, '#FF9EC4', 4, 40); box(c, hcx - 140, hcy + 70, 280, 30, '#2B2541', 3, 15)
        line(c, [(hcx - 90, hcy), (hcx - 90, hcy - 200)], 4); glow(c, hcx - 90, hcy - 200, 30, (1, 1, .7), (.6 + .4 * math.sin(k.t * 20)) * jx_amp)
    # path to the wheel: lamps and trees
    for xx in range(2100, int(Hx_ + 1800), 420):
        lamp(c, xx, 945, nt, 300); tree(c, xx + 200, 945, 1.0, mix('#B9E4C9', '#4A6A8E', nt), snow_cap=False, lights=nt, t=k.t)
    # the wheel: legs, rim, spokes, gondolas
    for sx in (-1, 1): line(c, [(Hx_, Hy_), (Hx_ + sx * 520, 945)], 18, '#E8E2F2'); line(c, [(Hx_, Hy_), (Hx_ + sx * 520, 945)], 4)
    ang_all = ang0(ts)
    for rr_ in (Rw, Rw - 40):
        c.arc(Hx_, Hy_, rr_, 0, 6.3); c.set_line_width(10); c.set_source_rgb(*hx('#F4F0FA')); c.stroke(); c.arc(Hx_, Hy_, rr_, 0, 6.3); c.set_line_width(3); c.set_source_rgb(*L); c.stroke()
    for j in range(n_g):
        a_ = ang_all + j * 2 * math.pi / n_g; px_, py_ = Hx_ + Rw * math.cos(a_), Hy_ + Rw * math.sin(a_)
        line(c, [(Hx_, Hy_), (px_, py_)], 3, '#E8E2F2')
        if nt > .1: glow(c, px_, py_, 30, C(('#FFB3CF', '#FFE6A8', '#BFE3FF')[j % 3]), .7 * nt)
    c.arc(Hx_, Hy_, 46, 0, 6.3); shp(c, '#FFD36E', 4)
    box(c, Hx_ - 200, 945 - 20, 400, 24, '#E8E2F2', 4, 6)                        # boarding platform
    cols = ('#FFB3CF', '#FFE6A8', '#BFE3FF', '#D9F0E2')
    def haru_now():
        if ts < Tx + 1.5:
            return haru_pose(c, (sit_x(1.0) + jx, 760 + jy), k.t, k.o, SIT_FEET, ((44, -24), (60, -30)), 1.0, k.g)
        if ts < Tx + 3.0:
            ft = tuple(tuple(SIT_FEET[q][j_] + (((-4, 86), (8, 86))[q][j_] - SIT_FEET[q][j_]) * stand for j_ in (0, 1)) for q in (0, 1))
            hd = tuple(tuple(((44, -24), (60, -30))[q][j_] + (((-14, 8), (16, 10))[q][j_] - ((44, -24), (60, -30))[q][j_]) * stand for j_ in (0, 1)) for q in (0, 1))
            return haru_pose(c, (sit_x(1.0), 760 - 4 * stand), k.t, k.o, ft, hd, 1.0, k.g)
        if ts < wstart:
            v = max(0.0, min(1.0, climb)); x_ = 820 + 110 * sm(v); y_ = 844 + (945 - 844) * sm(v) - 60 * math.sin(math.pi * v)
            return haru_walk(c, x_, y_, k.t, k.o, walk=.8 * math.sin(math.pi * v), g=k.g, s=1.0)
        if ts < Tb:
            d_ = glide(ts - wstart, walk_T, walk_d, .8)
            return haru_walk(c, xc + d_, 945, k.t, k.o, walk=move_amount(ts - wstart, walk_T, .8), phase=2 * math.pi * d_ / 170, g=k.g, s=1.0)
        if seat <= 0:
            return haru_walk(c, gpx, gpy + 255, k.t, k.o, walk=0.0, g=k.g, s=.8)
        ft = tuple(tuple(((-4, 86), (8, 86))[q][j_] + (SIT_FEET[q][j_] - ((-4, 86), (8, 86))[q][j_]) * seat for j_ in (0, 1)) for q in (0, 1))
        return haru_pose(c, (gpx - 6 * .8, gpy + 255 - 86 * .8), k.t, k.o, ft, LAP, .8, k.g)
    hy_w = None
    out_first = ts < Tx + 3.0 + .6                     # still in the car: car drawn over the legs
    if ts < wstart and out_first:
        hy_w = haru_now(); car()
    elif ts < wstart:
        car(); hy_w = haru_now()
    else: car()
    for j in range(n_g):
        a_ = ang_all + j * 2 * math.pi / n_g; px_, py_ = Hx_ + Rw * math.cos(a_), Hy_ + Rw * math.sin(a_)
        if j == 0:
            inside = ts >= Tb
            op = sm((ts - (Tb - 2.0)) / .8) * (1 - sm((ts - (Tb + .6)) / .6))
            r_ = gondola(c, px_, py_, cols[j % 4], op, haru_now if (inside and ts >= wstart) else None, nt)
            if inside and ts >= wstart: hy_w = r_
        else: gondola(c, px_, py_, cols[j % 4], 0.0, None, nt)
    if ts >= wstart and ts < Tb: hy_w = haru_now()
    # Haru's head on screen
    if ts < wstart and ts < Tx + 3.0: hxw_ = sit_x(1.0) + 6 + jx
    elif ts < wstart: hxw_ = 820 + 110 * sm(max(0.0, min(1.0, climb))) + 6
    elif ts < Tb: hxw_ = xc + glide(ts - wstart, walk_T, walk_d, .8) + 6
    else: hxw_ = gpx + 6 * .8
    c.restore()
    hy = (hy_w - cy_) * z + H / 2; k.hx = (hxw_ - cx_) * z + W / 2
    snow(c, k.t, int(60 * nt), .5, seed=9, a=.6)
    floaters(c, k.t, k.hx, hy - 50 * z, k.cha, 'heart', 5, 220 * z, ('#7FE3C8', '#B07A4F', '#FFB3CF'))
    return hy, night

# ---------------------------------------------------------------- 93 Same Place: seen from the street through the cafe window, people walk past
def s93(c, k):
    u = k.u; ev = sm(u / .6)
    vgrad(c, 0, H, (mix('#C9D8F2', '#3A3F7E', ev), mix('#F2DCE6', '#7A6AAE', ev)))
    # facade around the big window
    c.rectangle(0, 0, W, 900); c.set_source_rgb(*mix('#EAD7C6', '#8C7A9E', ev * .6)); c.fill()
    for yy in range(20, 900, 46):
        for xx in range(-60 + (yy // 46 % 2) * 60, W, 120): c.rectangle(xx, yy, 116, 42); c.set_source_rgba(1, 1, 1, .08); c.fill()
    WX0, WY0, WX1, WY1 = 300, 150, 1620, 840
    c.save(); c.rectangle(WX0, WY0, WX1 - WX0, WY1 - WY0); c.clip()
    vgrad(c, WY0, WY1, ('#FBE7D3', '#F6D6BE'))                                              # inside, warm
    for j in range(5):
        bx_ = 380 + j * 260; line(c, [(bx_, WY0), (bx_, 250)], 3); c.arc(bx_, 270, 22, math.pi, 0); shp(c, '#FFE6A8', 3); glow(c, bx_, 290, 120, (1, .85, .55), .45)
    for q in range(2):
        yy = 380 + q * 120; line(c, [(1150, yy), (1560, yy)], 6, '#C99A78')
        for j in range(6): box(c, 1170 + j * 64, yy - 46, 40, 46, ('#FFFFFF', '#FFC2D6', '#CFE0FF')[(j + q) % 3], 3, 6)
    box(c, 360, 330, 300, 200, '#3E3A5E', 4, 10); ktext(c, 'MENU', 440, 380, 34, '#FFE6A8')
    for q in range(3): line(c, [(390, 420 + q * 34), (620, 420 + q * 34)], 3, '#E8E2F2')
    c.arc(1500, 640, 50, 0, 6.3); shp(c, '#9ED9B5', 3); box(c, 1480, 680, 40, 60, '#C98B6E', 3, 4)   # plant
    g = k.g; s_ = 1.75; X, HY = 826, 410
    FR.front(c, X, HY, k.t, k.o, s=s_, legs='sit', hands=((-12, 166), (12, 166)), prop='hot', don=g.get('don', 1), reach=g.get('reach', 0), press=g.get('press', 0))
    box(c, WX0, 700, WX1 - WX0, 26, '#D9A982', 4, 4); c.rectangle(WX0, 726, WX1 - WX0, 120); c.set_source_rgb(*hx('#C08A64')); c.fill()  # window counter
    a2 = sm((u - .7) / .05)
    if a2 > 0:
        c.push_group(); box(c, 1010, 640, 46, 62, '#FFC2D6', 3, 6); steam(c, 1033, 634, k.t); c.pop_group_to_source(); c.paint_with_alpha(a2)
        heart(c, 1033, 570 - 10 * math.sin(k.t * 3), 1.0, '#FF7AA8', a2)
    snow(c, k.t, 70, .5, seed=931, a=.8)
    c.restore()
    # glass: reflections, lettering, frame
    for j in range(4):
        x = 360 + j * 360 + 40 * math.sin(k.t * .1); c.move_to(x, WY0); c.line_to(x + 120, WY0); c.line_to(x - 60, WY1); c.line_to(x - 180, WY1); c.close_path(); c.set_source_rgba(1, 1, 1, .07); c.fill()
    c.rectangle(WX0, WY0, WX1 - WX0, WY1 - WY0); c.set_line_width(16); c.set_source_rgb(*hx('#F4F0FA')); c.stroke_preserve(); c.set_line_width(4); c.set_source_rgb(*L); c.stroke()
    for xx in (560, 1360): line(c, [(xx, WY0), (xx, WY1)], 12, '#F4F0FA'); line(c, [(xx, WY0), (xx, WY1)], 3)
    text(c, 'CAFE  ·  WINTER', 960, 215, 40, '#FFFFFF', center=True, a=.85)
    for j in range(14):                                                                       # striped awning
        c.move_to(260 + j * 100, 60); c.line_to(360 + j * 100, 60); c.line_to(360 + j * 100, 130); c.curve_to(340 + j * 100, 150, 280 + j * 100, 150, 260 + j * 100, 130); c.close_path()
        shp(c, '#FF9EC4' if j % 2 else '#FFFFFF', 3)
    # pavement and people walking past in front
    c.rectangle(0, 900, W, 180); c.set_source_rgb(*mix('#E6E0EE', '#7C78A8', ev)); c.fill(); line(c, [(0, 900), (W, 900)], 4)
    for j in range(6):
        dirn = 1 if j % 2 else -1; sp = 70 + 18 * j
        x = ((k.t * sp + j * 700) % 3000) - 500
        if dirn < 0: x = W - x
        npc(c, x, 1290, k.t, LOOKS[j % 6], face=dirn, s=2.1, walk=True)
    snow(c, k.t, 60, .7, seed=932, a=.9)
    k.hx = X; k.bub = (130, -150)
    floaters(c, k.t, X, HY - 80, k.cha * .8, 'heart', 4, 260)
    return HY, .35 * ev

# ---------------------------------------------------------------- 94 어떡해: on the deck of a Han river cruise at night
def bridge_lights(c, x, base, t, w=2400):
    line(c, [(x, base), (x + w, base)], 12, '#3A3F7E'); line(c, [(x, base + 14), (x + w, base + 14)], 4, '#2B2541')
    for j in range(int(w // 300) + 1):
        px = x + j * 300; line(c, [(px, base), (px, base + 120)], 10, '#3A3F7E')
    for j in range(int(w // 40)):
        px = x + j * 40; col = C(('#FF9EC4', '#FFE6A8', '#9ED0FF', '#B9A4FF')[(j + int(t * 2)) % 4])
        c.arc(px, base - 4, 5, 0, 6.3); c.set_source_rgb(*col); c.fill()
        c.move_to(px, base + 18); c.line_to(px, base + 90); c.set_source_rgba(*col, .25); c.set_line_width(3); c.stroke()   # fountain curtain

def s94(c, k):
    pos = 70 * k.ts if k.ts > 0 else 0.0; bob = 3 * math.sin(k.t * 1.1)
    vgrad(c, 0, 700, ('#141A4A', '#2E2C6E', '#5A4A8E'))
    stars(c, k.t, 90, 420, seed=94)
    c.arc(1550, 160, 46, 0, 6.3); c.set_source_rgb(1, .97, .88); c.fill(); glow(c, 1550, 160, 160, (1, .95, .8), .35)
    skyline(c, pos, .08, 640, ('#2A2C5C', '#323468'), lit=1.0, seed=941, hmin=140, hmax=340)
    tower(c, (1500 - pos * .08) % 2600 - 300, 640, 1.2, 1.0)
    skyline(c, pos, .18, 690, ('#3A3270', '#40387A'), lit=1.0, seed=942, hmin=60, hmax=160, wmin=160, wmax=260)
    bx = 2600 - (pos * .35) % 4200 - 400; bridge_lights(c, bx, 600, k.t, 2600)
    vgrad(c, 690, H, ('#1E2A60', '#2A2C66', '#1A1E4A'))                                      # the river
    r_ = random.Random(94)
    for j in range(90):
        x = (r_.uniform(0, 2600) - pos * .15) % 2600 - 300; y = r_.uniform(700, 900); w_ = r_.uniform(20, 70)
        col = C(('#FFE6A8', '#FF9EC4', '#9ED0FF')[j % 3]); c.rectangle(x + 6 * math.sin(k.t * 2 + j), y, w_, 3); c.set_source_rgba(*col, .45 + .3 * math.sin(k.t * 3 + j)); c.fill()
    c.save(); c.translate(0, bob)
    c.rectangle(-20, 880, W + 40, 220); c.set_source_rgb(*hx('#F4ECE4')); c.fill(); line(c, [(-20, 880), (W + 20, 880)], 4)   # deck
    for j in range(-1, 14): line(c, [(j * 160 - (k.t * 0) % 160, 880), (j * 160 - 60, 1080)], 2, '#D9C9B8')
    for xx in (120, 1700): line(c, [(xx, 880), (xx, 90)], 10, '#E8E2F2'); line(c, [(xx, 880), (xx, 90)], 3)
    box(c, -20, 40, W + 40, 60, '#FFFFFF', 4, 0); string_lights(c, -20, W + 20, 100, 50, k.t, n=22)
    hy = haru_walk(c, 820, 900, k.t, k.o, walk=0.0, g=k.g, s=1.3)
    for yy in (790, 840): line(c, [(-20, yy), (W + 20, yy)], 8, '#FFFFFF'); line(c, [(-20, yy), (W + 20, yy)], 3)   # railing in front
    for xx in range(0, W + 60, 120): line(c, [(xx, 790), (xx, 900)], 5, '#FFFFFF'); line(c, [(xx, 790), (xx, 900)], 2)
    c.restore()
    hy += bob
    puff(c, HX + 60, hy + 36, k.t, 4.0, .6)
    blush(c, hy, 1.3, .3 + .4 * k.cha)
    floaters(c, k.t, HX, hy - 60, k.cha, 'heart', 5, 220)
    return hy, .9

# ---------------------------------------------------------------- 95 Swing By: a run along the Han river, the tall tower far away
def tall_tower(c, x, base, h=600, lit=0.0):
    c.move_to(x - 46, base); c.curve_to(x - 40, base - h * .5, x - 22, base - h * .85, x - 4, base - h)
    c.line_to(x + 4, base - h); c.curve_to(x + 22, base - h * .85, x + 40, base - h * .5, x + 46, base); c.close_path(); shp(c, '#8E8CC0', 3)
    line(c, [(x, base - h + 30), (x, base - 10)], 2, '#B9B4E0')
    for j in range(16):
        y = base - 20 - j * (h - 60) / 16
        if lit: c.rectangle(x - 30 + j * 1.4, y, 60 - j * 2.8, 3); c.set_source_rgba(1, .92, .7, .6 * lit); c.fill()
    if lit: glow(c, x, base - h, 50, (1, .5, .6), .6 * lit)

def s95(c, k):
    pos = 380 * travel(k.ts, k.dur, 1.5); u = k.u; dk = sm((u - .3) / .6)
    vgrad(c, 0, 760, (mix('#FFB59A', '#3A3F86', dk), mix('#FFD1B0', '#8C6FB8', dk), mix('#FFE7C4', '#E8A6B8', dk)))
    glow(c, 500, 640, 320, (1, .8, .55), .6 * (1 - dk))
    tall_tower(c, 1450, 700, 560, sm((u - .25) / .2))
    skyline(c, pos, .04, 700, (mix('#C98AA0', '#2E3270', dk), mix('#D49AAE', '#363A7A', dk)), lit=dk, seed=951, hmin=60, hmax=180)
    bx = 2600 - (pos * .12) % 4400 - 600
    line(c, [(bx, 690), (bx + 2200, 690)], 10, mix('#B98AA8', '#2E3270', dk))
    for j in range(8): line(c, [(bx + j * 300, 690), (bx + j * 300, 730)], 8, mix('#B98AA8', '#2E3270', dk))
    vgrad(c, 700, 820, (mix('#F2A8A8', '#3A3F86', dk), mix('#E7B0C0', '#2E3270', dk)))         # river
    for j in range(40):
        r_ = random.Random(j); x = (r_.uniform(0, 2400) - pos * .2) % 2400 - 200; y = r_.uniform(710, 810)
        c.rectangle(x, y, r_.uniform(20, 60), 3); c.set_source_rgba(1, .9, .8, .5); c.fill()
    c.rectangle(0, 820, W, 50); c.set_source_rgb(*mix('#B9E4A9', '#4A6A6E', dk)); c.fill(); line(c, [(0, 820), (W, 820)], 4)
    c.rectangle(0, 870, W, 210); c.set_source_rgb(*mix('#E8B9A0', '#6E5A7E', dk)); c.fill(); line(c, [(0, 870), (W, 870)], 4)   # running track
    for j in range(-1, 14):
        x = j * 160 - pos % 160; line(c, [(x, 975), (x + 80, 975)], 4, '#FFFFFF')
    for j in range(-1, 4):
        x0 = j * 700 - pos % 700
        lamp(c, x0 + 100, 870, dk, 300); tree(c, x0 + 420, 840, .8, mix('#9ED9B5', '#3E5A6E', dk), snow_cap=False)
    for j in range(3):                                                                         # other runners coming the other way
        x = W + 300 - ((k.t * 160 + pos + j * 1300) % 2600)
        npc(c, x, 1040, k.t, LOOKS[(j + 3) % 6], face=-1, s=1.0, walk=True)
    o = ch.OUTFITS[k.o]; mob.O = o
    c.save(); c.translate(800, 900); hx_, hy_ = run_pose(c, k.t, o, 'bottle', 1.45); c.restore()
    hy = 900 + hy_; k.hx = 800 + hx_
    floaters(c, k.t, k.hx, hy - 50, k.cha, 'heart', 5, 200)
    return hy, .6 * dk

# ---------------------------------------------------------------- 96 Mood Ring: by bike through the flea market
def s96(c, k):
    pos = 260 * travel(k.ts, k.dur, 1.5)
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
    o = ch.OUTFITS[k.o]; mob.O = o
    c.save(); c.translate(828, 880); mob.bike(c, k.t * (.4 + .6 * move_amount(k.ts, k.dur, 1.5)), o, L); c.restore()
    hy = 880 - 224
    pk = sm(k.cha * 1.2) if k.u > .1 else 0
    col = mix(mix('#7FE3A8', '#B48AF0', .5 + .5 * math.sin(k.t * .7)), '#FF7AA8', pk)
    rx, ry = 828 + 52, 880 - 144
    glow(c, rx, ry, 40, col, .8); c.arc(rx, ry, 7, 0, 6.3); c.set_line_width(4); c.set_source_rgb(*col); c.stroke()
    floaters(c, k.t, HX, hy - 50, k.cha, 'heart', 5, 200)
    return hy, 0.0

# ---------------------------------------------------------------- 97 Not That Cold: sitting straight on the bench, facing us
def s97(c, k):
    u = k.u; dk = sm((u - .15) / .6)
    vgrad(c, 0, 860, (mix('#F6B8A0', '#1E2058', dk), mix('#F9D2C0', '#4A3C8E', dk), mix('#FFE8D6', '#8C7FC8', dk)))
    stars(c, k.t, 70, 500, a=max(0.0, (dk - .4) * 1.5), seed=97)
    for j in range(7): tree(c, 80 + j * 300, 760, 1.1 + .1 * (j % 2), mix('#B9E4C9', '#5E7AA0', dk), lights=sm((u - .25) / .1), t=k.t)
    c.rectangle(0, 760, W, 320); c.set_source_rgb(*mix('#F3EEF7', '#6E6A9E', dk)); c.fill(); line(c, [(0, 760), (W, 760)], 4)
    lamp(c, 1400, 930, sm((u - .25) / .08), 460)
    s_ = 1.3; X = 826; seat = 800; HY = seat - 116 * s_
    for yy in (HY + 40, HY + 100): box(c, 520, yy, 760, 44, '#C98B6E', 4, 8)                  # backrest
    for xx in (560, 1240): line(c, [(xx, HY + 30), (xx, seat)], 10, '#5B5876')
    box(c, 500, seat - 14, 800, 26, '#D9A982', 4, 8); box(c, 510, seat + 12, 780, 20, '#C08A64', 3, 4)   # seat + apron
    for xx in (560, 1240): line(c, [(xx, seat + 32), (xx, 930)], 12, '#5B5876')
    box(c, 1080, seat - 62, 42, 50, '#FFFFFF', 3, 6); steam(c, 1101, seat - 68, k.t)        # a cup in the empty place
    g = k.g
    FR.front(c, X, HY, k.t, k.o, s=s_, legs='sit', hands=((-12, 100), (12, 100)), prop='hot', don=g.get('don', 1), reach=g.get('reach', 0), press=g.get('press', 0))
    puff(c, X + 14, HY + 34 * s_, k.t)
    snow(c, k.t, int(140 * sm((u - .35) / .1)), .6, seed=97)
    k.hx = X; k.bub = (100, -120)
    floaters(c, k.t, X, HY - 60, k.cha * .7, 'sparkle', 4, 200)
    return HY, .75 * dk

# ---------------------------------------------------------------- 98 아무거나: a night food alley with a different stall every few steps
def _food(c, kind, x, y, t):
    if kind == '떡볶이':
        c.arc(x, y, 80, 0, math.pi); shp(c, '#B5B5C8', 4); c.rectangle(x - 76, y, 152, 22); c.set_source_rgb(*hx('#E8402E')); c.fill()
        for j in range(9): rr(c, x - 60 + j * 14, y + 4 + (j % 2) * 6, 22, 9, 4); shp(c, '#FF7A6A', 2)
        steam(c, x, y - 10, t, 3, 60)
    elif kind == '붕어빵':
        for j in range(5):
            fx = x - 90 + j * 45
            c.save(); c.translate(fx, y + 10); c.scale(1, .6); c.arc(0, 0, 20, 0, 6.3); c.restore(); shp(c, '#E9A23B', 3)
            c.move_to(fx + 16, y + 10); c.line_to(fx + 30, y); c.line_to(fx + 30, y + 20); c.close_path(); shp(c, '#E9A23B', 3)
            c.arc(fx - 10, y + 6, 2.5, 0, 6.3); c.set_source_rgb(*L); c.fill()
    elif kind == '어묵':
        box(c, x - 90, y - 10, 180, 40, '#B5B5C8', 4, 4)
        for j in range(7): line(c, [(x - 70 + j * 24, y - 70), (x - 70 + j * 24, y)], 3, '#C89B6D'); rr(c, x - 80 + j * 24, y - 62, 20, 44, 6); shp(c, '#F2C68A', 2.5)
        steam(c, x, y - 70, t, 3, 50)
    elif kind == '호떡':
        box(c, x - 100, y + 6, 200, 18, '#3E3A5E', 3, 4)
        for j in range(3): c.save(); c.translate(x - 60 + j * 60, y + 2); c.scale(1, .45); c.arc(0, 0, 26, 0, 6.3); c.restore(); shp(c, '#D9984A', 3)
        steam(c, x, y - 4, t, 2, 40)
    elif kind == '닭꼬치':
        for j in range(5):
            sx_ = x - 80 + j * 40; line(c, [(sx_, y + 20), (sx_ + 10, y - 70)], 3, '#C89B6D')
            for q in range(3): rr(c, sx_ - 9 + q * 3, y - 10 - q * 20, 22, 18, 6); shp(c, '#C8572E', 2.5)
        glow(c, x, y + 20, 90, (1, .5, .2), .4)
    elif kind == '군고구마':
        rr(c, x - 60, y - 70, 120, 100, 20); shp(c, '#5B5876', 4); line(c, [(x + 30, y - 70), (x + 30, y - 150)], 10, '#5B5876')
        for j in range(3): c.save(); c.translate(x - 30 + j * 30, y + 46); c.rotate(.3 * j); c.scale(1, .5); c.arc(0, 0, 18, 0, 6.3); c.restore(); shp(c, '#9B4A6E', 3)
        puff(c, x + 30, y - 160, t, 2.0, .7)
    elif kind == '탕후루':
        for j in range(6):
            sx_ = x - 75 + j * 30; line(c, [(sx_, y + 20), (sx_, y - 80)], 3, '#C89B6D')
            for q in range(3): c.arc(sx_, y - 10 - q * 22, 10, 0, 6.3); shp(c, ('#FF4A6A', '#9BD84A', '#B07AFF')[(j + q) % 3], 2.5)
            c.arc(sx_ - 3, y - 14, 3, 0, 6.3); c.set_source_rgba(1, 1, 1, .7); c.fill()
    elif kind == '김밥':
        for j in range(6):
            cx2 = x - 80 + j * 32; c.arc(cx2, y + 6, 14, 0, 6.3); shp(c, '#2B3A2E', 3); c.arc(cx2, y + 6, 9, 0, 6.3); c.set_source_rgb(1, 1, 1); c.fill()
            for q, cc in enumerate(('#F2C94C', '#FF7A45', '#7FBF5F')): c.arc(cx2 - 4 + q * 4, y + 6, 2.5, 0, 6.3); c.set_source_rgb(*hx(cc)); c.fill()

STALLS = [('떡볶이', '#F0554A'), ('붕어빵', '#F5A85B'), ('어묵', '#5FA8D8'), ('호떡', '#B07AD8'),
          ('닭꼬치', '#E8762E'), ('군고구마', '#8C6A5A'), ('탕후루', '#FF7AA8'), ('김밥', '#5FB878')]
def s98(c, k):
    pos = 120 * travel(k.ts, k.dur); mv = move_amount(k.ts, k.dur)
    vgrad(c, 0, 860, ('#2A2A62', '#5A3F7E', '#C27A8A'))
    skyline(c, pos, .15, 560, ('#3E3A78', '#4A3F80'), lit=1.0, seed=98, hmin=160, hmax=300)
    sw = 460; period = sw * len(STALLS)
    for j in range(-1, 6):                       # shop fronts behind the stalls, all different
        x0 = j * 700 - (pos * .5) % 700
        building(c, x0, 600, 680, 220, ('#4A3F6E', '#54407A', '#463A6A')[j % 3], lit=1.0, seed=j + 980)
        nm = ('분식', '포차', '카페', '치킨', '빵집')[(j + int((pos * .5) // 700)) % 5]
        box(c, x0 + 220, 400, 240, 70, '#2B2541', 3, 10); ktext(c, nm, x0 + 340, 450, 40, ('#FFD36E', '#FF9EC4', '#9ED0FF', '#FFB07A', '#B9E4A9')[(j + int((pos * .5) // 700)) % 5], center=True)
    first = int((pos - 300) // sw) - 1
    for idx in range(first, first + 7):
        sx = idx * sw - pos + 200; kind, col = STALLS[idx % len(STALLS)]
        if sx < -sw or sx > W + 60: continue
        line(c, [(sx + 20, 860), (sx + 20, 540)], 6); line(c, [(sx + sw - 40, 860), (sx + sw - 40, 540)], 6)
        c.move_to(sx, 560); c.line_to(sx + sw - 20, 560); c.line_to(sx + sw - 40, 500); c.line_to(sx + 20, 500); c.close_path(); shp(c, col, 4)   # awning
        for s_ in range(6): c.rectangle(sx + 10 + s_ * 72, 560, 36, 24); c.set_source_rgb(*mix(col, '#FFFFFF', .7)); c.fill()
        box(c, sx + 110, 450, 220, 58, '#FFF6E0', 4, 12); ktext(c, kind, sx + 220, 492, 34, col, center=True)
        glow(c, sx + 220, 640, 200, (1, .82, .55), .35)
        box(c, sx + 30, 720, sw - 80, 140, '#E8D2B8', 4, 6)
        _food(c, kind, sx + 210, 700, k.t)
        npc(c, sx + sw - 110, 860, k.t, LOOKS[idx % 6], face=-1, s=.8)
        for q in range(4):
            lx = sx + 60 + q * 110; glow(c, lx, 480 - 40, 50, (1, .6, .5), .45); c.arc(lx, 440, 18, 0, 6.3); shp(c, '#FF8A7A', 3)
    ground(c, 860, '#4A3F6E', pos, dcol='#8C7FB0')
    hy = haru_walk(c, 820, 880, k.t, k.o, walk=mv, phase=2 * math.pi * .85 * pos / 120, g=k.g)
    floaters(c, k.t, HX, hy - 50, k.cha, 'heart', 5, 220)
    return hy, .8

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
outfit('d95', top='#B9A4FF', bottom='#2E2B3A', phones='#FF8A7A', shoe='#FFFFFF', detail='reflect')
outfit('d96', top='#C99A6E', bottom='#3E3A5E', phones='#E0B23C')
outfit('d97', top='#C9A27A', bottom='#4A4F66', phones='#E8D8C0', coat=True, scarf='#FFFFFF', prop='hot', sleeve='#D9B48A')
outfit('d98', top='#7FBF8F', bottom='#3E4A6B', phones='#5FBF7A', prop='tteok')
outfit('d99', top='#7FA6D8', bottom='#7FA6D8', phones='#D9825B', prop='box')
outfit('d100', **dict(ch.OUTFITS['signature'], prop='none'))

DAYS = [  # scene, outfit, place (Korean), place (English)
    (s81, 'd81', '눈 오는 횡단보도', 'SNOWY CROSSWALK'), (s82, 'd82', '쇼핑몰 유리 엘리베이터', 'GLASS ELEVATOR'),
    (s83, 'd83', '급행열차, 한강 철교', 'EXPRESS TRAIN'), (s84, 'd84', '옥상, 그리고 케이블카', 'ROOFTOP & CABLE CAR'),
    (s85, 'd85', '꽃 들고 뛰는 밤', 'RUNNING LATE'), (s86, 'd86', '새벽 택시, 다리 위', 'DAWN TAXI'),
    (s87, 'd87', '토요일 아침 빵집', 'SATURDAY BAKERY'), (s88, 'd88', '네컷 포토부스', 'PHOTO BOOTH'),
    (s89, 'd89', '해 뜨기 전, 아침 버스', 'MORNING BUS'), (s90, 'd90', '밤의 거리', 'NEON STREET'),
    (s91, 'd91', '놀이공원 관람차', 'AMUSEMENT PARK'), (s92, 'd92', '킥보드로 달려가는 골목', 'CAFE ALLEY'),
    (s93, 'd93', '카페 창가 자리', 'CAFE WINDOW'), (s94, 'd94', '한강 유람선', 'RIVER CRUISE'),
    (s95, 'd95', '한강 러닝', 'RIVERSIDE RUN'), (s96, 'd96', '자전거로 벼룩시장', 'FLEA MARKET RIDE'),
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
        hxh = getattr(k, 'hx', HX); bdx, bdy = getattr(k, 'bub', (60, -100)); self.tag_dx = hxh - HX
        if ba > .02:      # play bubble above the head
            c.save(); c.translate(hxh + bdx, hy + bdy); c.scale(.6 + .4 * ba, .6 + .4 * ba); c.push_group(); rr(c, -44, -32, 88, 64, 18); shp(c, '#FFFFFF')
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
