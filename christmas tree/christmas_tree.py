"""Snow-dust Christmas tree.   pip install pygame numpy   ->   python christmas.py

Click the gift to open it.
Keys: SPACE pause | R replay | C colour | T topper | B background
      A photo album | H code panel | M music | U colour dots | ESC quit
Optional, next to this file: photos/ (your own jpg/png) and music.mp3
"""
import math, os, sys
import numpy as np
import pygame as pg

W, H, FPS = 1280, 720, 30
CX, TOP, BASE, RADIUS = 640, 132, 615, 225
HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(7)

# ---------- text you can change ----------
TO = "To: Penelope and Alexander"
WISH = ["Wishing you peace, love, and joy", "May all your wishes come true,",
        "May each day be warm and bright.", "Merry Christmas"]
CODE = [(0.0, "# Christmas Eve"), (0.2, 'tree = Pine(color="{c}")'), (0.4, ""),
        (0.6, "light = gift.open()"), (1.2, "await light.spiral()"),
        (3.0, "dust = light.scatter()"), (4.2, "await dust.gather()"), (4.4, ""),
        (5.5, "tree.form_from(dust)"), (7.0, ""), (7.6, "await tree.wrap(ribbon)"),
        (10.4, "tree.top = {top}(dust)"), (11.4, 'write("Merry Christmas")')]

# bottom -> top colour stops
THEMES = {"mix": [(190, 235, 255), (185, 150, 240), (255, 180, 215)],
          "pink": [(255, 190, 220), (255, 150, 200), (255, 220, 235)],
          "ice": [(150, 220, 255), (110, 190, 255), (225, 245, 255)],
          "gold": [(255, 205, 120), (255, 180, 80), (255, 235, 185)],
          "mint": [(140, 240, 200), (90, 210, 170), (215, 255, 235)],
          "violet": [(190, 160, 255), (160, 120, 240), (230, 215, 255)]}
TOPPERS = ["moon", "heart", "star", "snow", "crown"]


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def ease(v):
    v = np.clip(v, 0, 1)
    return v * v * (3 - 2 * v)


def radius_at(h):
    """Cone radius, h = 0 at the top and 1 at the bottom."""
    return 8 + RADIUS * np.power(h, 0.92)


def plot(surf, x, y, col):
    """Additively draw thousands of single-pixel particles."""
    x, y = x.astype(int), y.astype(int)
    ok = (x >= 0) & (x < W - 1) & (y >= 0) & (y < H - 1)
    x, y, col = x[ok], y[ok], col[ok].astype(np.int16)
    px = pg.surfarray.pixels3d(surf)
    px[x, y] = np.minimum(px[x, y] + col, 255)
    del px


_glows = {}


def glow(surf, pos, r, color, k=1.0):
    r = max(2, int(r))
    key = (r, tuple(int(c) for c in color), int(k * 20))
    if key not in _glows:
        ax = np.linspace(-1, 1, r * 2)
        a = np.clip(1 - np.hypot(ax[:, None], ax[None, :]), 0, 1) ** 2 * key[2] / 20
        _glows[key] = pg.surfarray.make_surface((a[..., None] * key[1]).clip(0, 255).astype(np.uint8))
    surf.blit(_glows[key], (pos[0] - r, pos[1] - r), special_flags=pg.BLEND_RGB_ADD)


# ---------- backgrounds ----------
def noise(w, h, cell):
    g = rng.random((w // cell + 2, h // cell + 2))
    xs, ys = np.arange(w) / cell, np.arange(h) / cell
    xs, ys = (np.floor(v) + ease(v % 1) for v in (xs, ys))  # smooth blobs
    tmp = np.array([np.interp(ys, np.arange(g.shape[1]), col) for col in g])
    return np.array([np.interp(xs, np.arange(g.shape[0]), row) for row in tmp.T]).T


def background(kind):
    w, h = 640, 360
    x, y = np.mgrid[0:w, 0:h].astype(float)
    img = np.zeros((w, h, 3)) + (6, 6, 16)
    fbm = noise(w, h, 64) * .5 + noise(w, h, 24) * .3 + noise(w, h, 8) * .2
    if kind == 1:  # galaxy
        d = y - (310 - x * .38) + (noise(w, h, 40) - .5) * 70
        band = np.exp(-(d / 55) ** 2) * np.clip((fbm - .25) * 2.2, 0, 1)
        img += band[..., None] * (125, 82, 150)
        img += (np.exp(-(d / 110) ** 2) * fbm)[..., None] * (24, 14, 40)
    elif kind == 2:  # winter night
        img += (y / h)[..., None] * (12, 40, 75)
    elif kind == 3:  # aurora
        img += (y / h)[..., None] * (8, 24, 55)
        rays = noise(w, 2, 7)[:, :1] * .7 + .3
        for base, off, col in ((150, 0, (20, 150, 110)), (105, 2.4, (105, 45, 140))):
            d = y - (base + 38 * np.sin(x / 85 + off))
            a = np.where(d < 0, np.exp(d / 75), np.exp(-(d / 12) ** 2))
            img += (a * rays)[..., None] * col
    surf = pg.surfarray.make_surface(img.clip(0, 255).astype(np.uint8))
    surf = pg.transform.smoothscale(pg.transform.smoothscale(surf, (160, 90)), (W, H))
    for _ in range(650):
        v = int(rng.integers(50, 190))
        surf.set_at((int(rng.integers(W)), int(rng.integers(H))), (v, v, min(255, v + 30)))
    if kind == 2:
        for i in range(90):
            px, ph = i * 15 + int(rng.integers(-6, 6)), int(rng.integers(40, 110))
            pg.draw.polygon(surf, (8, 18, 34), [(px - 20, H), (px, H - ph), (px + 20, H)])
            if i % 3 == 0:
                glow(surf, (px, H - int(rng.integers(8, 35))), 6, (255, 190, 90))
    if kind == 3:
        pts = [(i, 600 - int(rng.integers(0, 70)) - (i % 160 == 0) * 25) for i in range(0, W + 40, 40)]
        pg.draw.polygon(surf, (22, 30, 55), [(0, H)] + pts + [(W, H)])
        pg.draw.lines(surf, (120, 140, 180), False, pts, 2)
        pg.draw.rect(surf, (9, 16, 34), (0, 630, W, 90))
    return surf


# ---------- shapes ----------
def topper_points(kind, n=1100):
    a = rng.random(n) * math.tau
    s = np.sqrt(rng.random(n))
    if kind == "heart":
        x = 16 * np.sin(a) ** 3
        y = -(13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a))
        return x * s * 2, y * s * 2
    if kind == "star":
        k = (a / math.tau * 10) % 2
        r = (14 + 20 * np.abs(k - 1)) * s
        return r * np.sin(a), -r * np.cos(a)
    if kind == "snow":
        arm = rng.integers(0, 6, n) * math.pi / 3
        r = rng.random(n) * 34
        side = np.where((r > 14) & (r < 22), rng.uniform(-9, 9, n), rng.uniform(-1, 1, n))
        return r * np.cos(arm) - side * np.sin(arm), r * np.sin(arm) + side * np.cos(arm)
    if kind == "crown":
        x = rng.uniform(-32, 32, n)
        peak = np.abs(((x + 32) / 16) % 2 - 1)
        return x, rng.uniform(-24 * peak - 2, 18)
    x, y = 32 * s * np.cos(a), 32 * s * np.sin(a)  # crescent moon
    keep = np.hypot(x - 14, y + 5) > 27
    return x[keep], y[keep]


class App:
    def __init__(self):
        pg.init()
        self.screen = pg.display.set_mode((W, H))
        pg.display.set_caption("Merry Christmas")
        self.layer = pg.Surface((W, H))
        script = "greatvibes,segoescript,snellroundhand,brushscriptmt,zapfchancery"
        cjk = ("kaiti,stkaiti,kaitisc,microsoftyahei,pingfangsc,simhei,"
               "notosanscjksc,notosanscjk,wenquanyizenhei,arialunicodems")
        self.f_big = pg.font.SysFont(script, 76, italic=True)
        self.f_mid = pg.font.SysFont(script, 50, italic=True)
        self.f_cn = pg.font.SysFont(cjk, 20)
        self.f_code = pg.font.SysFont("consolas,menlo,dejavusansmono,couriernew", 13)
        self.bgs = [background(i) for i in range(4)]
        self.scene, self.theme, self.top = 1, 0, 0
        self.album = False
        self.code_on = self.bar = True
        self.photos = self.load_photos()
        self.build_particles()
        self.music = os.path.join(HERE, "music.mp3")
        self.playing = False
        self.buttons = []
        self.clock = 0.0          # total time, drives rotation and snow
        self.opened = None        # time since the gift was opened
        self.paused = False

    def load_photos(self):
        folder, out = os.path.join(HERE, "photos"), []
        if os.path.isdir(folder):
            for name in sorted(os.listdir(folder))[:12]:
                if name.lower().endswith((".jpg", ".jpeg", ".png")):
                    img = pg.image.load(os.path.join(folder, name)).convert()
                    side = min(img.get_size())
                    img = img.subsurface(((img.get_width() - side) // 2,
                                          (img.get_height() - side) // 2, side, side))
                    out.append(pg.transform.smoothscale(img, (140, 140)))
        return out

    def build_particles(self):
        pts = []
        for i in range(330):  # branches, denser towards the bottom
            h = .03 + .97 * ((i + rng.random()) / 330) ** .75
            ang = i * 2.399963
            n = int(35 + 100 * h)
            s = rng.random(n) ** .6
            r = s * radius_at(h) * rng.uniform(.8, 1.08)
            y = TOP + h * (BASE - TOP) + s ** 2 * 22 * h - 14 * h + rng.normal(0, 2.2, n)
            a = ang + rng.normal(0, .045, n)
            pts.append(np.c_[r * np.cos(a), y, r * np.sin(a), np.full(n, h), s])
        p = np.vstack(pts)
        self.p = p
        n = len(p)
        self.start = np.c_[rng.uniform(0, W, n), rng.uniform(-500, H * .9, n)]
        self.delay = rng.random(n) * .9 + (1 - p[:, 3]) * .7
        self.phase = rng.random(n) * math.tau
        self.floor = np.c_[rng.uniform(0, math.tau, 5000), 130 + np.abs(rng.normal(0, 95, 5000))]
        self.snow = rng.random((130, 3))
        self.rain = rng.random((320, 3))
        self.toppers = {k: topper_points(k) for k in TOPPERS}

    def colours(self, h):
        stops = np.array(THEMES[list(THEMES)[self.theme]], float)
        v = 1 - h
        return np.stack([np.interp(v, [0, .5, 1], stops[:, i]) for i in range(3)], -1)

    def accent(self, h=.8):
        return tuple(int(v) for v in self.colours(np.array(h)))

    def spin(self, x, z):
        a = self.clock * .25
        return x * math.cos(a) - z * np.sin(a), x * np.sin(a) + z * math.cos(a)

    def text(self, font, s, pos, color, center=False, alpha=255, halo=False):
        img = font.render(s, True, color)
        rect = img.get_rect(center=pos) if center else img.get_rect(topleft=pos)
        if halo:
            soft = pg.transform.smoothscale(img, (rect.w // 3 + 1, rect.h // 3 + 1))
            soft = pg.transform.smoothscale(soft, (rect.w + 6, rect.h + 6))
            soft.set_alpha(alpha // 4)
            self.screen.blit(soft, rect.move(-3, -3))
        img.set_alpha(alpha)
        self.screen.blit(img, rect)
        return rect

    # ---------- scene pieces ----------
    def gift(self, t):
        """Gift box; t < 0 means still closed."""
        s, col = self.screen, self.accent()
        cy = 375 + (math.sin(self.clock * 2) * 5 if t < 0 else 0)
        fade = 1 - clamp((t - .9) / .5)
        if fade <= 0:
            return
        glow(s, (CX, cy + 45), 110, col, .35 * fade)
        if t >= 0:  # light beam
            self.layer.fill((0, 0, 0))
            k = clamp(t * 2) * fade
            for i in range(9, 0, -1):
                pg.draw.polygon(self.layer, (int(18 * k), int(15 * k), int(22 * k)),
                                [(CX - 3 * i, cy), (CX - 11 * i, 80), (CX + 11 * i, 80), (CX + 3 * i, cy)])
            s.blit(self.layer, (0, 0), special_flags=pg.BLEND_RGB_ADD)
        box = pg.Surface((160, 170), pg.SRCALPHA)
        pg.draw.polygon(box, (190, 175, 225), [(30, 70), (80, 88), (80, 155), (30, 135)])
        pg.draw.polygon(box, (225, 212, 245), [(80, 88), (130, 70), (130, 135), (80, 155)])
        for a, b in (((55, 79), (55, 145)), ((105, 79), (105, 145))):
            pg.draw.line(box, (240, 140, 200), a, b, 9)
        box.set_alpha(int(255 * fade))
        s.blit(box, (CX - 80, cy - 70))
        lid = pg.Surface((160, 110), pg.SRCALPHA)
        pg.draw.polygon(lid, (245, 238, 255), [(22, 60), (80, 40), (138, 60), (80, 80)])
        pg.draw.polygon(lid, (210, 195, 240), [(22, 60), (80, 80), (80, 95), (22, 75)])
        pg.draw.polygon(lid, (232, 220, 250), [(80, 80), (138, 60), (138, 75), (80, 95)])
        pg.draw.line(lid, (240, 140, 200), (50, 50), (110, 70), 8)
        pg.draw.line(lid, (240, 140, 200), (110, 50), (50, 70), 8)
        for x in (48, 80):
            pg.draw.ellipse(lid, (248, 150, 205), (x, 24, 34, 26), 6)
        lift = max(t, 0)
        lid = pg.transform.rotate(lid, -lift * 45)
        lid.set_alpha(int(255 * fade))
        s.blit(lid, lid.get_rect(center=(CX + lift * 60, cy - 30 - lift * 130)))
        for i in range(2):  # orbiting sparkles
            for j in range(40):
                a = self.clock * 1.4 + i * math.pi - j * .06
                p = (CX + 140 * math.cos(a), cy + 20 + 38 * math.sin(a) * (1 if i else -1))
                glow(s, p, 9 if j == 0 else 3, col, (1 - j / 40) * fade)

    def spiral(self, t):
        fade = 1 - clamp((t - 3.0) / .4)
        if t < 1.0 or fade <= 0:
            return
        prog = clamp((t - 1.0) / 1.7)
        for i in range(int(prog * 260)):
            u = i / 260
            a = u * math.tau * 2.5
            r = 130 * (1 - u) + 15
            pos = (CX + r * math.cos(a), 560 - 450 * u + r * .2 * math.sin(a))
            glow(self.screen, pos, 7, self.accent(u), .6 * fade)
        glow(self.screen, pos if prog > .004 else (CX, 560), 34, (255, 240, 250), fade)

    def meteor_rain(self, t):
        if not 2.9 < t < 5.2:
            return
        self.layer.fill((0, 0, 0))
        for rx, ry, rs in self.rain:
            x = rx * W
            depth = 1 - min(abs(x - CX) / 500, .65)
            y = -250 * ry + (t - 2.9) * (300 + 450 * rs) * depth
            c = np.array(self.accent(rs)) * (1 - clamp((t - 4.4) / .8))
            for k, m in ((90, .18), (45, .4), (15, .8)):
                pg.draw.line(self.layer, [int(v) for v in c * m], (x, y - k), (x, y), 1)
            pg.draw.circle(self.layer, [int(v) for v in c], (int(x), int(y)), 2)
        self.screen.blit(self.layer, (0, 0), special_flags=pg.BLEND_RGB_ADD)

    def tree(self, t):
        if t < 4.0:
            return
        p = self.p
        x, z = self.spin(p[:, 0], p[:, 2])
        tx, ty = CX + x, p[:, 1] + z * .14
        k = ease((t - 4.2 - self.delay) / 1.8)
        sx = self.start[:, 0] * (1 - k) + tx * k
        sy = self.start[:, 1] * (1 - k) + ty * k
        twinkle = .65 + .35 * np.sin(self.clock * 3 + self.phase)
        bright = (.55 + .4 * p[:, 4] + .12 * z / RADIUS) * twinkle * clamp((t - 4.0) / 1.5)
        col = self.colours(p[:, 3]) * bright[:, None]
        plot(self.screen, sx, sy, col)
        plot(self.screen, sx[::4] + 1, sy[::4], col[::4])
        for i in range(0, len(p), 700):  # bright sparkles
            glow(self.screen, (sx[i], sy[i]), 6, (255, 245, 255), float(twinkle[i]) * float(k[i]))

    def ground(self, t):
        k = clamp((t - 5.0) / 2)
        if k <= 0:
            return
        a = self.floor[:, 0] + self.clock * .15
        r = self.floor[:, 1]
        col = np.array(self.accent(0.0)) * (np.clip(1 - r / 420, .08, 1) * .55 * k)[:, None]
        plot(self.screen, CX + r * np.cos(a) * 1.25, BASE + 18 + r * np.sin(a) * .23, col)
        glow(self.screen, (CX, BASE + 15), 150, self.accent(0.0), .22 * k)

    def ribbon(self, t, front):
        prog = clamp((t - 7.6) / 2.8)
        if prog <= 0:
            return
        u = np.linspace(0, prog, 420)
        h = 1 - u * .97
        a = u * math.tau * 5.5
        x, z = self.spin(radius_at(h) * 1.09 * np.cos(a), radius_at(h) * 1.09 * np.sin(a))
        px, py = CX + x, TOP + h * (BASE - TOP) + z * .2
        col = np.array(self.accent(.2))
        self.layer.fill((0, 0, 0))
        for width, c in ((11, col * .12), (6, col * .3), (2, col * .5 + 125)):
            c = [int(v) for v in (c if front else c * .4)]
            for i in range(len(u) - 1):
                if (z[i] >= 0) == front:
                    pg.draw.line(self.layer, c, (px[i], py[i]), (px[i + 1], py[i + 1]), width)
        self.screen.blit(self.layer, (0, 0), special_flags=pg.BLEND_RGB_ADD)
        if front:
            glow(self.screen, (px[-1], py[-1]), 22, (255, 245, 255))

    def bauble(self, pos, r, i, depth):
        col = [(255, 185, 90), (255, 130, 170), (150, 200, 255), (200, 160, 255)][i % 4]
        glow(self.screen, pos, r * 2.2, col, .45 * depth)
        if self.photos:
            d = r * 2
            img = pg.transform.smoothscale(self.photos[i % len(self.photos)], (d, d)).convert_alpha()
            mask = pg.Surface((d, d), pg.SRCALPHA)
            pg.draw.circle(mask, (255, 255, 255, int(255 * depth)), (r, r), r)
            img.blit(mask, (0, 0), special_flags=pg.BLEND_RGBA_MULT)
            self.screen.blit(img, (pos[0] - r, pos[1] - r))
        else:
            pg.draw.circle(self.screen, [int(c * depth) for c in col], pos, r)
            pg.draw.circle(self.screen, (255, 250, 240), (pos[0] - r // 3, pos[1] - r // 3), max(2, r // 3))
        pg.draw.circle(self.screen, (255, 235, 245), pos, r, 1)

    def ornaments(self, t, front):
        k = clamp((t - 6.5) / 1.5)
        if k <= 0 or self.album:
            return
        for i in range(14):
            h = .2 + .72 * i / 13
            a = i * 2.399963
            x, z = self.spin(radius_at(h) * .8 * math.cos(a), radius_at(h) * .8 * math.sin(a))
            if (z >= 0) != front:
                continue
            depth = .75 + .25 * z / RADIUS
            pos = (int(CX + x), int(TOP + h * (BASE - TOP) + z * .14))
            self.bauble(pos, max(3, int(14 * depth * k)), i, depth)

    def orbit_album(self, front):
        for i in range(10):
            a = self.clock * .5 + i * math.tau / 10
            z = math.sin(a)
            if (z >= 0) != front:
                continue
            size = int(68 + 32 * z)
            card = pg.Surface((size, int(size * 1.2)), pg.SRCALPHA)
            card.fill((250, 245, 250))
            inner = size - 10
            if self.photos:
                card.blit(pg.transform.smoothscale(self.photos[i % len(self.photos)], (inner, inner)), (5, 5))
            else:
                card.fill(self.accent(i / 10), (5, 5, inner, inner))
                glow(card, (size // 2, size // 2), size // 3, (255, 255, 255))
            card = pg.transform.rotate(card, math.sin(i * 7) * 8)
            card.set_alpha(int(185 + 70 * z))
            y = 300 + (i % 4) * 55 + 30 * z
            self.screen.blit(card, card.get_rect(center=(CX + 255 * math.cos(a), y)))

    def topper(self, t):
        k = float(ease((t - 10.4) / 1.0))
        if k <= 0:
            return
        x, y = self.toppers[TOPPERS[self.top]]
        col = self.accent(1.0)
        glow(self.screen, (CX, TOP - 40), 80, col, .55 * k)
        jitter = (1 - k) * 90
        tw = .5 + .5 * np.sin(self.clock * 4 + np.arange(len(x)))
        px = CX + x * 1.05 + rng.normal(0, jitter + .3, len(x))
        py = TOP - 42 + y * 1.05 + rng.normal(0, jitter + .3, len(x))
        plot(self.screen, px, py, np.array(col) * (.35 + .5 * tw)[:, None] * k)
        glow(self.screen, (CX + 8, TOP - 46), 14 + 3 * math.sin(self.clock * 3), (255, 255, 255), k)

    def reindeer(self, t):
        k = float(ease((t - 10.6) / 2.2))
        if k <= 0:
            return
        ox = -200 + (1060 + 200) * k
        oy = 190 - 100 * k + math.sin(self.clock * 2) * 5
        lines = [  # body and neck, head, legs, tail, antlers
            [(-35, 8), (-10, 22), (32, 18), (48, -12), (58, -20), (76, -12), (72, -4), (60, -6),
             (50, 34), (20, 40), (-20, 34), (-35, 8)],
            [(46, 30), (72, 34), (68, 54)], [(30, 37), (52, 48), (78, 42)],
            [(-20, 32), (-48, 48), (-66, 70)], [(-8, 36), (-26, 58), (-24, 76)],
            [(-35, 8), (-46, 2)], [(57, -20), (45, -48), (30, -66)], [(48, -40), (62, -58), (60, -72)],
            [(40, -53), (46, -70)], [(62, -20), (76, -40), (92, -48)], [(74, -38), (74, -54)]]
        col = self.accent(.9)
        for line in lines:
            pts = [(ox + a, oy + b) for a, b in line]
            pg.draw.lines(self.screen, col, False, pts, 4)
            pg.draw.aalines(self.screen, (255, 250, 255), False, pts)
            for q in pts:
                glow(self.screen, q, 8, col, .45)
        for off in (-6, 10, 24):  # trailing streamers
            trail = [(ox - 36 - i * 5, oy + 14 + off * i / 22 + 7 * math.sin(i * .4 - self.clock * 5 + off))
                     for i in range(22)]
            pg.draw.aalines(self.screen, col, False, trail)
            glow(self.screen, trail[-1], 7, col)

    def greeting(self, t):
        if t < 11.4:
            return
        x = 912
        title = self.f_mid.render("Merry Christmas", True, self.accent(.9))
        shown = int(title.get_width() * clamp((t - 11.4) / 1.6))
        glow(self.screen, (x + shown, 198), 20, (255, 235, 250), float(shown < title.get_width()))
        self.screen.blit(title, (x, 168), (0, 0, shown, title.get_height()))
        chars = int((t - 13.0) * 9)
        for i, line in enumerate([TO] + WISH):
            if chars > 0:
                y = 250 if i == 0 else 262 + i * 36
                self.text(self.f_cn, line[:chars], (x, y), self.accent(.9 if i else .6), halo=True)
            chars -= len(line)

    def code_panel(self, t):
        if t < 0 or not self.code_on:
            return
        s = self.screen
        self.text(self.f_code, "christmas.py", (30, 30), (220, 215, 230))
        pg.draw.line(s, (70, 60, 90), (30, 56), (368, 56))
        pg.draw.line(s, (240, 130, 190), (30, 56), (145, 56))
        lines = [(start, src) for start, src in CODE if t >= start]
        for i, (start, src) in enumerate(lines):
            src = src.replace("{c}", list(THEMES)[self.theme]).replace("{top}", TOPPERS[self.top])
            src = src[:int((t - start) * 40)]
            y = 72 + i * 26
            self.text(self.f_code, f"{i + 1:>2}", (38, y), (90, 85, 110))
            x = 62
            for j, part in enumerate(src.split('"')):
                part = part if j % 2 == 0 else f'"{part}"'
                color = (110, 105, 125) if src.startswith("#") else (245, 140, 190) if j % 2 else (220, 215, 232)
                x = self.text(self.f_code, part, (x, y), color).right
            if i == len(lines) - 1:
                pg.draw.rect(s, (245, 120, 180), (29, y, 3, 16))
                if int(self.clock * 2) % 2:
                    pg.draw.rect(s, (255, 255, 255), (x + 2, y, 2, 15))

    def toolbar(self):
        """Colour-theme dots only."""
        self.buttons = []
        if self.opened is None or not self.bar:
            return
        for i, stops in enumerate(THEMES.values()):
            rect = pg.Rect(30 + i * 34, 670, 30, 30)
            self.buttons.append((rect, ("theme", i)))
            pg.draw.circle(self.screen, stops[1], rect.center, 11)
            if i == self.theme:
                pg.draw.circle(self.screen, (255, 255, 255), rect.center, 14, 2)

    # ---------- control ----------
    def do(self, action):
        if isinstance(action, tuple):
            self.theme = action[1]
        elif action == "replay":
            self.opened, self.paused = 0.0, False
        elif action == "pause":
            self.paused = not self.paused
        elif action == "music" and os.path.exists(self.music):
            self.playing = not self.playing
            if self.playing:
                pg.mixer.music.load(self.music)
                pg.mixer.music.play(-1)
            else:
                pg.mixer.music.stop()
        elif action == "code":
            self.code_on = not self.code_on
        elif action == "top":
            self.top = (self.top + 1) % len(TOPPERS)
        elif action == "scene":
            self.scene = (self.scene + 1) % 4
        elif action == "album":
            self.album = not self.album
        elif action == "bar":
            self.bar = not self.bar

    def open_gift(self):
        if self.opened is None:
            self.opened = 0.0
            if not self.playing:
                self.do("music")

    def draw(self):
        s = self.screen
        t = -1.0 if self.opened is None else self.opened
        s.blit(self.bgs[self.scene], (0, 0))
        if t < 0:
            glow(s, (CX, 118), 210, self.accent(), .15)
            self.text(self.f_big, "Merry Christmas", (CX, 130), (255, 225, 232), center=True, halo=True)
            self.text(self.f_cn, TO, (CX, 210), (205, 170, 250), center=True)
        self.meteor_rain(t)
        self.ground(t)
        self.ribbon(t, front=False)
        if self.album and t > 8:
            self.orbit_album(front=False)
        self.ornaments(t, front=False)
        self.tree(t)
        self.ornaments(t, front=True)
        self.ribbon(t, front=True)
        if self.album and t > 8:
            self.orbit_album(front=True)
        self.topper(t)
        if t < 1.5:
            self.gift(t)
        self.spiral(t)
        self.reindeer(t)
        self.greeting(t)
        self.code_panel(t)
        sx = (self.snow[:, 0] * W + np.sin(self.clock + self.snow[:, 2] * 20) * 18) % W
        sy = (self.snow[:, 1] * H + self.clock * (15 + 30 * self.snow[:, 2])) % H
        for x, y, z in zip(sx, sy, self.snow[:, 2]):
            pg.draw.circle(s, (200, 200, 225), (int(x), int(y)), 2 if z > .85 else 1)
        self.toolbar()

    def run(self):
        clock = pg.time.Clock()
        keys = {pg.K_SPACE: "pause", pg.K_r: "replay", pg.K_t: "top", pg.K_b: "scene",
                pg.K_a: "album", pg.K_h: "code", pg.K_m: "music", pg.K_u: "bar"}
        while True:
            dt = min(clock.tick(FPS) / 1000, .1)
            for e in pg.event.get():
                if e.type == pg.QUIT or (e.type == pg.KEYDOWN and e.key == pg.K_ESCAPE):
                    pg.quit()
                    sys.exit()
                if e.type == pg.KEYDOWN:
                    if e.key == pg.K_c:
                        self.theme = (self.theme + 1) % len(THEMES)
                    elif e.key in keys:
                        self.do(keys[e.key])
                if e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
                    if self.opened is None:
                        self.open_gift()
                    else:
                        for rect, action in self.buttons:
                            if rect.collidepoint(e.pos):
                                self.do(action)
                                break
            if not self.paused:
                self.clock += dt
                if self.opened is not None:
                    self.opened += dt
            self.draw()
            pg.display.flip()


if __name__ == "__main__":
    App().run()