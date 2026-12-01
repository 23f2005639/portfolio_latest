"""Explainer films for the portfolio, rendered with ManimGX.

    manimgx inspect explainers/scenes.py ContainerSentinel
    manimgx render explainers/scenes.py ContainerSentinel -r 960x540 --fps 30

Dark, colour with meaning (see the palette below), silent, each ends on black so it loops.
"""

import math

import manimgx as m

m.config.background_color = m.BLACK
INK, SOFT, DIM, FAINT = m.WHITE, m.GREY_A, m.GREY_C, m.GREY_E
FONT = "Liberation Sans"  # metric twin of Arial, the site's font
# Container Sentinel: red = attack, Docker blue = the socket, green = detection agents, yellow = the report
ATTACK, DOCKER, AGENT, REPORT = "#FF5A4E", "#2496ED", "#3DDC97", "#FFD166"
# BPIP: the dashboard's own marker colours (README: red critical, orange high, yellow moderate, blue low)
CRITICAL, HIGH, MODERATE, LOW = "#FF4D4D", "#FF9F1C", "#FFD60A", "#3A6FD8"
EMBED, TIME, PATROL = "#4CC9F0", "#FFB703", "#5B9BFF"


def T(text, **kw):
    return m.Text(text, font=FONT, **kw)


def box(label, w, h=0.7, size=20, color=INK):
    frame = m.RoundedRectangle(width=w, height=h, corner_radius=0.08, stroke_color=color, stroke_width=2)
    text = T(label, font_size=size, color=color).move_to(frame)
    return m.VGroup(frame, text)


def heading(title, sub):
    t = T(title, font_size=30, color=INK)
    s = T(sub, font_size=17, color=DIM)
    group = m.VGroup(t, s).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.14)
    return group.to_corner(m.UL, buff=0.45)


def caption(text, size=20):
    return T(text, font_size=size, color=SOFT).to_corner(m.UR, buff=0.5)


def path(*points):
    line = m.VMobject(stroke_color=DIM, stroke_width=2)
    line.set_points_as_corners([[x, y, 0] for x, y in points])
    return line


class ContainerSentinel(m.Scene):
    """Five real attacks on a sandbox, then four AI agents explain them (github.com/23f2005639/Docker_Security_Agent)."""

    def construct(self) -> None:
        title = heading("Container Sentinel", "real attacks on a sandbox, then AI agents explain them")

        attacker = box("attacker", 2.0, 0.9, color=ATTACK).move_to([-5.4, 0.6, 0])
        sandbox = m.Rectangle(width=3.6, height=3.0, stroke_color=FAINT, stroke_width=2).move_to([0.6, 0.6, 0])
        sandbox_label = T("sandbox", font_size=18, color=DIM).next_to(sandbox.get_corner(m.DL), m.UR, buff=0.06)
        targets = {
            "nginx": box("nginx-target", 2.9).move_to([0.6, 1.45, 0]),
            "flask": box("flask-target · privileged", 2.9, size=17).move_to([0.6, 0.6, 0]),
            "redis": box("redis-target", 2.9).move_to([0.6, -0.25, 0]),
        }
        host = box("host", 1.8, 0.9).move_to([5.6, 0.6, 0])
        top_route = path((-5.4, 1.05), (-5.4, 2.45), (5.6, 2.45), (5.6, 1.05))
        sock = box("docker.sock", 1.9, 0.45, size=16, color=DOCKER).move_to([0.6, 2.45, 0])
        sock[0].set_fill(m.BLACK, opacity=1)

        self.play(m.FadeIn(title, shift=m.DOWN * 0.2), run_time=0.8)
        self.play(
            m.LaggedStart(
                m.FadeIn(attacker),
                m.Create(sandbox), m.FadeIn(sandbox_label),
                *[m.FadeIn(t) for t in targets.values()],
                m.FadeIn(host), m.Create(top_route), m.FadeIn(sock),
                lag_ratio=0.12,
            ),
            run_time=2.2,
        )

        # the five attacks in src/attacks, each on its real path
        to_target = lambda key: path((-4.4, 0.6), (-2.2, 0.6), (-2.2, targets[key].get_center()[1]), (-0.85, targets[key].get_center()[1]))
        attacks = [
            ("nsenter escape", "flask-target", to_target("flask"), targets["flask"]),
            ("Redis lateral movement", "redis-target", to_target("redis"), targets["redis"]),
            ("Docker socket escape", "the host", top_route, host),
            ("AuthZ bypass", "the host", top_route, host),
            ("runc CVE-2025-31133", "the host", top_route, host),
        ]
        label = None
        for i, (name, hits, route, target) in enumerate(attacks, 1):
            new = caption(f"{i}/5  {name} → {hits}")
            dot = m.Dot(radius=0.1, color=ATTACK).move_to(route.get_start())
            trail = route.copy().set_stroke(ATTACK, width=3)
            self.add(trail, dot)
            self.bring_to_front(sock)
            self.play(
                m.FadeIn(new) if label is None else m.ReplacementTransform(label, new),
                m.Create(trail), m.MoveAlongPath(dot, route),
                run_time=1.0, rate_func=m.smooth,
            )
            label = new
            self.play(
                m.Flash(target, color=ATTACK, line_length=0.25, num_lines=10, flash_radius=0.7),
                target[0].animate.set_fill(ATTACK, opacity=0.28),
                m.FadeOut(dot), run_time=0.55,
            )
            self.play(m.FadeOut(trail), target[0].animate.set_fill(INK, opacity=0), run_time=0.3)

        # detection: events go down to the agents; three run together, then the reporter
        bus = path((0.6, -0.9), (0.6, -1.65))
        rail = path((-4.8, -1.65), (0.6, -1.65))
        names = ["scanner", "monitor", "network", "reporter"]
        agents = [box(n, 1.9, 0.8, size=24, color=AGENT if n != "reporter" else REPORT).move_to([x, -2.65, 0]) for x, n in zip([-4.8, -2.6, -0.4, 2.6], names)]
        drops = [path((x, -1.65), (x, -2.25)) for x in (-4.8, -2.6, -0.4)]
        handoff = m.Arrow(agents[2].get_right(), agents[3].get_left(), buff=0.08, stroke_width=2, color=DIM, max_tip_length_to_length_ratio=0.25)
        report = m.VGroup(
            m.Rectangle(width=0.8, height=1.0, stroke_color=REPORT, stroke_width=2),
            *[m.Line([-0.25, y, 0], [0.25 - (0.12 if k == 2 else 0), y, 0], stroke_width=2, color=REPORT) for k, y in enumerate([0.22, 0.02, -0.18])],
        ).move_to([5.4, -2.65, 0])
        deliver = m.Arrow(agents[3].get_right(), report.get_left(), buff=0.08, stroke_width=2, color=DIM, max_tip_length_to_length_ratio=0.25)

        self.play(
            m.ReplacementTransform(label, cap := caption("events go to the agents")),
            m.Create(bus), m.Create(rail), *[m.Create(d) for d in drops],
            m.LaggedStart(*[m.FadeIn(a, shift=m.UP * 0.15) for a in agents], lag_ratio=0.15),
            run_time=1.4,
        )

        def bar(agent):
            inner = agent[0]
            return m.Rectangle(width=inner.width - 0.2, height=0.09, stroke_width=0, fill_color=inner.get_stroke_color(), fill_opacity=1).next_to(inner.get_bottom(), m.UP, buff=0.09)

        bars = [bar(a) for a in agents]
        self.play(
            m.ReplacementTransform(cap, cap := caption("scanner, monitor and network run together")),
            m.AnimationGroup(*[m.GrowFromEdge(b, m.LEFT, run_time=t) for b, t in zip(bars[:3], [1.5, 1.8, 2.1])]),
            *[a[0].animate.set_stroke(AGENT, width=3) for a in agents[:3]],
        )
        self.play(m.ReplacementTransform(cap, cap := caption("then the reporter writes it up")), m.Create(handoff), run_time=0.6)
        self.play(m.GrowFromEdge(bars[3], m.LEFT), agents[3][0].animate.set_stroke(REPORT, width=3), run_time=1.2)
        self.play(m.Create(deliver), m.FadeIn(report, shift=m.RIGHT * 0.2), run_time=0.8)

        summary = T("5 real attacks  ·  4 agents  ·  1 report", font_size=24, color=INK, t2c={"5 real attacks": ATTACK, "4 agents": AGENT, "1 report": REPORT}).to_edge(m.DOWN, buff=0.25)
        self.play(m.FadeOut(cap), m.FadeIn(summary, shift=m.UP * 0.15), run_time=0.8)
        self.wait(2.2)
        self.play(*[m.FadeOut(mob) for mob in self.mobjects], run_time=0.8)
        self.wait(0.3)


# ---- BPIP ----
COLS, ROWS, CELL = 10, 7, 0.46
HOTS = [(2.0, 1.6, 1.0), (6.8, 4.2, 0.85), (4.0, 5.4, 0.55)]


def spatial(c, r):
    return 0.12 + sum(w * math.exp(-((c - hc) ** 2 + (r - hr) ** 2) / 3.2) for hc, hr, w in HOTS)


def daily(h):
    return 0.18 + 0.95 * math.exp(-(((h - 9.5) / 1.7) ** 2)) + 1.0 * math.exp(-(((h - 18.5) / 1.8) ** 2)) + 0.35 * math.exp(-(((h - 13.5) / 2.2) ** 2))


def multiplier(h):
    return 3.0 if 8 <= h < 11 or 17 <= h < 20 else 1.0  # peak windows from the repo


def impact(c, r, h):
    return 6.6 * spatial(c, r) * daily(h) * multiplier(h)  # shortcut: illustrative cell rates, not the trained model's output


BANDS = [(15, CRITICAL, "critical  > 15"), (8, HIGH, "high  8–15"), (3, MODERATE, "moderate  3–8"), (-1, LOW, "low  < 3")]


def shade(v):
    return next(color for limit, color, _ in BANDS if v > limit)


class ParkingHotspots(m.Scene):
    """BPIP: a spatio-temporal model of illegal parking across Bengaluru (github.com/23f2005639/parking_violation_system)."""

    def construct(self) -> None:
        title = heading("BPIP  ·  Bengaluru parking hotspots", "predicts where illegal parking piles up, hour by hour")
        self.play(m.FadeIn(title, shift=m.DOWN * 0.2), run_time=0.8)

        cells = m.VGroup(*[
            m.Square(side_length=CELL - 0.06, stroke_color=FAINT, stroke_width=1.5, fill_color="#2a2a2a", fill_opacity=0)
            for _ in range(COLS * ROWS)
        ]).arrange_in_grid(rows=ROWS, cols=COLS, buff=0.06).move_to([-3.55, -0.55, 0])
        at = lambda c, r: cells[r * COLS + c]
        cap = caption("the city as a grid: 7,814 cells")
        self.play(m.LaggedStart(*[m.FadeIn(s, scale=0.6) for s in cells], lag_ratio=0.01), m.FadeIn(cap), run_time=1.8)

        # how one cell is predicted
        pick = at(2, 0)
        self.play(pick.animate.set_stroke(INK, width=3), run_time=0.5)
        heights = [0.15 + 0.55 * abs(math.sin(i * 1.7) * math.cos(i * 0.6)) for i in range(32)]
        embed = m.VGroup(*[m.Rectangle(width=0.06, height=h, stroke_width=0, fill_color=EMBED, fill_opacity=1) for h in heights]).arrange(m.RIGHT, buff=0.035, aligned_edge=m.DOWN).move_to([2.2, 1.45, 0])
        embed_label = T("32-number cell embedding", font_size=15, color=EMBED).next_to(embed, m.UP, buff=0.12)
        time_in = m.VGroup(*[m.Square(side_length=0.26, stroke_color=TIME, stroke_width=2) for _ in range(7)]).arrange(m.RIGHT, buff=0.08).move_to([2.2, 0.15, 0])
        time_label = T("hour sin/cos · weekday · weekend · history", font_size=14, color=TIME).next_to(time_in, m.DOWN, buff=0.12)
        mlp = box("fusion MLP", 2.0, 0.7).move_to([5.45, 0.8, 0])
        mlp_sub = T("GELU · batch norm · dropout", font_size=12, color=DIM).next_to(mlp, m.DOWN, buff=0.08)
        soft = box("softplus", 1.6, 0.55, size=17).move_to([5.45, -0.55, 0])
        out = T(f"{6.6 * spatial(2, 0) * daily(18):.1f} violations / hour", font_size=20, color=INK).move_to([5.45, -1.45, 0])  # same pattern as the grid, 18:00
        feed = path((pick.get_center()[0], pick.get_top()[1] + 0.03), (pick.get_center()[0], 1.38), (embed.get_left()[0] - 0.08, 1.38))
        a1 = m.Arrow(embed.get_right(), mlp.get_left() + m.UP * 0.12, buff=0.1, stroke_width=2, color=DIM, max_tip_length_to_length_ratio=0.15)
        a2 = m.Arrow(time_in.get_right(), mlp.get_left() + m.DOWN * 0.12, buff=0.1, stroke_width=2, color=DIM, max_tip_length_to_length_ratio=0.15)
        a3 = m.Arrow(mlp_sub.get_bottom(), soft.get_top(), buff=0.06, stroke_width=2, color=DIM, max_tip_length_to_length_ratio=0.3)
        a4 = m.Arrow(soft.get_bottom(), out.get_top(), buff=0.06, stroke_width=2, color=DIM, max_tip_length_to_length_ratio=0.3)
        self.play(m.ReplacementTransform(cap, cap := caption("each cell learns its own 32 numbers")), m.Create(feed), m.LaggedStart(*[m.GrowFromEdge(b, m.DOWN) for b in embed], lag_ratio=0.03), m.FadeIn(embed_label), run_time=1.4)
        self.play(m.ReplacementTransform(cap, cap := caption("plus 7 inputs about the time")), m.LaggedStart(*[m.FadeIn(s, scale=0.5) for s in time_in], lag_ratio=0.1), m.FadeIn(time_label), run_time=1.1)
        self.play(m.ReplacementTransform(cap, cap := caption("fused, then a count per hour")), m.GrowArrow(a1), m.GrowArrow(a2), m.FadeIn(mlp), m.FadeIn(mlp_sub), run_time=1.0)
        self.play(m.GrowArrow(a3), m.FadeIn(soft), run_time=0.6)
        self.play(m.GrowArrow(a4), m.Write(out), run_time=0.8)
        loss = T("trained with Poisson loss  ·  RMSE 2.83  ·  MAE 1.59", font_size=17, color=SOFT).move_to([3.5, -2.35, 0])
        self.play(m.ReplacementTransform(cap, cap := caption("validated on held-out data")), m.FadeIn(loss, shift=m.UP * 0.1), run_time=0.8)
        self.wait(1.4)
        model = m.VGroup(embed, embed_label, time_in, time_label, mlp, mlp_sub, soft, out, feed, a1, a2, a3, a4, loss)
        self.play(m.FadeOut(model), pick.animate.set_stroke(FAINT, width=1.5), run_time=0.7)

        # run the day: every cell, every hour
        hour = m.ValueTracker(6)
        clock = m.always_redraw(lambda: T(f"{int(hour.get_value()) % 24:02d}:00 IST", font_size=40, color=INK).move_to([3.6, 1.3, 0]))
        mult = m.always_redraw(lambda: T(
            f"×{multiplier(int(hour.get_value()) % 24):.1f}" + ("  peak" if multiplier(int(hour.get_value()) % 24) > 1 else ""),
            font_size=24, color=CRITICAL if multiplier(int(hour.get_value()) % 24) > 1 else DIM).move_to([3.6, 0.55, 0]))
        legend = m.VGroup(*[
            m.VGroup(m.Square(side_length=0.26, stroke_width=1, stroke_color=FAINT, fill_color=color, fill_opacity=1), T(text, font_size=15, color=DIM)).arrange(m.RIGHT, buff=0.18)
            for _, color, text in BANDS
        ]).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.14).move_to([3.6, -1.1, 0])
        for i, sq in enumerate(cells):
            c, r = i % COLS, i // COLS
            sq.add_updater(lambda s, c=c, r=r: s.set_fill(shade(impact(c, r, int(hour.get_value()) % 24)), opacity=1))
        note = T("illustrative patch", font_size=15, color=DIM).next_to(cells, m.DOWN, aligned_edge=m.LEFT, buff=0.12)
        self.play(m.ReplacementTransform(cap, cap := caption("impact = predicted count × the hour's multiplier")), m.FadeIn(clock), m.FadeIn(mult), m.FadeIn(legend), m.FadeIn(note), run_time=0.9)
        self.play(hour.animate.set_value(18.99), run_time=7.5, rate_func=m.linear)
        for sq in cells:
            sq.clear_updaters()

        # 18:00: send patrols to the worst five cells
        values = sorted(((impact(i % COLS, i // COLS, 18), i) for i in range(COLS * ROWS)), reverse=True)[:5]
        rings = [m.Square(side_length=CELL + 0.04, stroke_color=INK, stroke_width=4).move_to(cells[i]) for _, i in values]
        units = [m.Triangle(color=PATROL, fill_color=PATROL, fill_opacity=1).scale(0.14).move_to([6.6, -2.9, 0]) for _ in range(5)]
        self.play(m.ReplacementTransform(cap, cap := caption("top hotspots get patrols first")), m.LaggedStart(*[m.Create(r) for r in rings], lag_ratio=0.15), run_time=1.0)
        self.play(m.LaggedStart(*[u.animate.move_to(cells[i]) for u, (_, i) in zip(units, values)], lag_ratio=0.15), run_time=1.8)
        self.wait(2.0)
        self.play(*[m.FadeOut(mob) for mob in self.mobjects], run_time=0.8)
        self.wait(0.3)


# ---- GUPTCHARA ----
# orange = what it finds (the clip's redaction boxes), red = a leak, green = safe to send, blue = the GPU
FOUND, LEAK, SAFE, GPU = "#F5A623", "#FF5A4E", "#3DDC97", "#5B9BFF"


class Guptchara(m.Scene):
    """On-device privacy agent: masks faces and private data before a browser agent sees the screen (github.com/23f2005639/LWB-Exv2)."""

    def construct(self) -> None:
        title = heading("GUPTCHARA", "an on-device agent that hides private info before an AI sees the screen")
        self.play(m.FadeIn(title, shift=m.DOWN * 0.2), run_time=0.8)

        # a demo account page; every value is a well-known dummy (test card 4111…, sample PAN)
        win = m.RoundedRectangle(width=7.2, height=4.6, corner_radius=0.12, stroke_color=SOFT, stroke_width=2).move_to([-2.6, -0.65, 0])
        bar = m.Line(win.get_corner(m.UL) + [0, -0.45, 0], win.get_corner(m.UR) + [0, -0.45, 0], stroke_color=FAINT, stroke_width=2)
        dots = m.VGroup(*[m.Dot(radius=0.05, color=DIM) for _ in range(3)]).arrange(m.RIGHT, buff=0.1).move_to(win.get_corner(m.UL) + [0.4, -0.22, 0])
        url = T("shop.example/account", font_size=14, color=DIM).next_to(dots, m.RIGHT, buff=0.3)
        head = m.Circle(radius=0.28, stroke_color=INK, stroke_width=2)
        body = m.Arc(radius=0.5, start_angle=0, angle=m.PI, stroke_color=INK, stroke_width=2).next_to(head, m.DOWN, buff=0.05)
        face = m.VGroup(head, body).move_to([-5.15, 0.55, 0])
        rows = [
            ("card", "4111 1111 1111 1111", [-1.6, 0.85, 0]),
            ("password", "••••••••", [-1.6, 0.2, 0]),
            ("PAN", "ABCDE1234F", [-1.6, -0.45, 0]),
        ]
        fields = []
        for label, value, at in rows:
            k = T(label, font_size=16, color=DIM)
            v = T(value, font_size=30 if label == "password" else 19, color=INK)
            fields.append(m.VGroup(k, v).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.18).move_to(at, aligned_edge=m.LEFT).shift(m.LEFT * 1.6))
        buttons = [box("Add to cart", 1.7, 0.5, size=15).move_to([-4.9, -1.85, 0]), box("Pay", 1.0, 0.5, size=15).move_to([-3.35, -1.85, 0])]
        canvas_el = m.DashedVMobject(m.Rectangle(width=2.3, height=1.0, stroke_color=DIM, stroke_width=2), num_dashes=30).move_to([-0.6, -1.85, 0])
        canvas_tag = T("<canvas>", font_size=18, color=DIM).next_to(canvas_el, m.DOWN, buff=0.06).align_to(canvas_el, m.LEFT)
        canvas_btn = box("Checkout", 1.3, 0.5, size=15).move_to(canvas_el)  # drawn pixels, no DOM node behind it
        page = m.VGroup(face, *fields, *buttons, canvas_el, canvas_tag, canvas_btn)
        self.play(m.Create(win), m.Create(bar), m.FadeIn(dots), m.FadeIn(url), run_time=0.8)
        self.play(m.LaggedStart(*[m.FadeIn(p, shift=m.UP * 0.1) for p in page], lag_ratio=0.08), run_time=1.4)

        # the problem: the raw frame goes to a cloud model
        cloud = box("cloud VLM", 2.2, 0.8, size=20, color=LEAK).move_to([4.6, 0.9, 0])
        # the flying "screenshot" is a thumbnail: shapes only, its text would be unreadable at that size
        def shapes(mob):
            if isinstance(mob, m.Text):
                return []
            own = []
            if mob.has_points():
                leaf = mob.copy()
                leaf.submobjects = []
                own = [leaf]
            return own + [x for sub in mob.submobjects for x in shapes(sub)]
        thumb = lambda *mobs: m.VGroup(*[x for mob in mobs for x in shapes(mob)])
        shot = thumb(win, page).set_stroke(LEAK, width=1.5)
        cap = caption("most browser agents send raw screenshots out")
        self.play(m.FadeIn(cap), m.FadeIn(cloud), run_time=0.6)
        shot.scale(0.22).move_to(cloud.get_left() + m.LEFT * 1.6)
        self.play(m.FadeIn(shot, shift=m.RIGHT * 1.2), run_time=1.0, rate_func=m.smooth)
        leak = T("faces, cards, passwords: all of it", font_size=16, color=LEAK).next_to(cloud, m.DOWN, buff=0.2)
        self.play(m.FadeIn(leak), m.Flash(cloud, color=LEAK, flash_radius=1.2, num_lines=10), run_time=0.8)
        self.wait(0.6)
        self.play(m.FadeOut(shot), m.FadeOut(leak), m.FadeOut(cloud), run_time=0.5)

        # GUPTCHARA runs inside the browser
        gpu = box("YOLO + OmniParser  ·  WebGPU", 3.4, 0.5, size=15, color=GPU)
        gpu.next_to(win, m.DOWN, buff=0.12).align_to(win, m.RIGHT)
        scan = m.Line(win.get_corner(m.UL) + [0, -0.5, 0], win.get_corner(m.UR) + [0, -0.5, 0], stroke_color=GPU, stroke_width=4)
        self.play(m.ReplacementTransform(cap, cap := caption("GUPTCHARA looks first, inside the browser")), m.FadeIn(gpu, shift=m.UP * 0.1), run_time=0.7)
        self.play(scan.animate.move_to(win.get_bottom() + [0, 0.05, 0]), run_time=1.0, rate_func=m.linear)
        self.play(m.FadeOut(scan), run_time=0.2)

        # what it finds, then masks it
        found = [face, fields[0][1], fields[1][1], fields[2][1]]
        frames = [m.SurroundingRectangle(f, color=FOUND, buff=0.05, stroke_width=3) for f in found]
        self.play(m.ReplacementTransform(cap, cap := caption("faces by YOLO · card numbers by a Luhn check")), m.LaggedStart(*[m.Create(r) for r in frames], lag_ratio=0.2), run_time=1.2)
        names = ["[REDACTED_FACE]", "[REDACTED_CARD]", "[REDACTED]", "[REDACTED]"]
        masks = []
        for r, name in zip(frames, names):
            tag = T(name, font_size=14, color=FOUND)
            block = m.Rectangle(width=max(r.width, tag.width + 0.3), height=max(r.height, tag.height + 0.12), stroke_color=FOUND, stroke_width=3, fill_color="#111111", fill_opacity=1).move_to(r)
            tag.move_to(block)
            masks.append(m.VGroup(block, tag))
        self.play(m.ReplacementTransform(cap, cap := caption("masked before any model sees the frame")), m.LaggedStart(*[m.FadeIn(k, scale=0.9) for k in masks], lag_ratio=0.15), *[m.FadeOut(r) for r in frames], *[m.FadeOut(f) for f in found], run_time=1.2)

        # set-of-mark numbers on what can be clicked, including the button drawn inside a canvas
        targets = [buttons[0], buttons[1], canvas_btn]
        marks = [m.VGroup(c := m.Circle(radius=0.21, fill_color=SAFE, fill_opacity=1, stroke_width=0), T(str(i), font_size=19, color=m.BLACK).move_to(c)).move_to(t.get_corner(m.UL) + [-0.05, 0.08, 0]) for i, t in enumerate(targets, 1)]
        self.play(m.ReplacementTransform(cap, cap := caption("buttons get numbers, even inside a <canvas>")), m.LaggedStart(*[m.FadeIn(k, scale=0.5) for k in marks], lag_ratio=0.2), run_time=1.0)

        # only the sanitized frame leaves
        agent = box("agent", 1.8, 0.8, size=22, color=SAFE).move_to([4.6, 0.6, 0])
        agent_sub = T("Gemini Nano · Qwen3-VL · cloud", font_size=14, color=DIM).next_to(agent, m.DOWN, buff=0.12)
        clean = thumb(win, bar, page, *[k[0] for k in masks], *[k[0] for k in marks]).set_stroke(SAFE, width=1.2)
        self.play(m.ReplacementTransform(cap, cap := caption("only the sanitized frame goes to the agent")), m.FadeIn(agent), m.FadeIn(agent_sub), run_time=0.7)
        clean.scale(0.22).move_to(agent.get_left() + m.LEFT * 1.6)
        self.play(m.FadeIn(clean, shift=m.RIGHT * 1.2), run_time=1.0, rate_func=m.smooth)
        self.play(m.Indicate(agent, color=SAFE, scale_factor=1.08), run_time=0.6)

        summary = T("~25 ms a frame  ·  under 40 MB of RAM  ·  0 private pixels out", font_size=22, color=INK,
                    t2c={"~25 ms a frame": GPU, "under 40 MB of RAM": GPU, "0 private pixels out": SAFE}).to_edge(m.DOWN, buff=0.22)
        self.play(m.FadeOut(cap), m.FadeOut(gpu), m.FadeIn(summary, shift=m.UP * 0.15), run_time=0.8)
        self.wait(2.2)
        self.play(*[m.FadeOut(mob) for mob in self.mobjects], run_time=0.8)
        self.wait(0.3)


# ---- PlanTo3D ----
# wood = walls (the walkthrough's wood), yellow = doors, cyan = glass, floor colours by room type
WALL, DOOR, GLASS = "#E3A869", "#FFD166", "#4CC9F0"
FLOORS = {"BED": "#6b4f3a", "DRG": "#5c4a3d", "KIT": "#4b5157", "TOI": "#3d5560"}
W = 0.12  # wall thickness
# a made-up one-storey plan: outer box x -3.8..3.2, y -2.7..1.5; walls as split segments, openings in between
WALLS = [
    (-3.8, 1.5, -2.6, 1.5), (-1.4, 1.5, 3.2, 1.5),            # top, BED window at -2.6..-1.4
    (-3.8, -2.7, -2.4, -2.7), (-1.6, -2.7, 3.2, -2.7),        # bottom, front door at -2.4..-1.6
    (-3.8, -2.7, -3.8, 1.5),                                  # left
    (3.2, -2.7, 3.2, 0.5), (3.2, 1.2, 3.2, 1.5),              # right, KIT window at 0.5..1.2
    (-3.8, -0.4, -1.2, -0.4), (-0.4, -0.4, 0.2, -0.4),        # BED | DRG, door at -1.2..-0.4
    (0.2, -2.7, 0.2, -1.6), (0.2, -0.9, 0.2, 1.5),            # left | right, DRG→TOI door at -1.6..-0.9
    (0.2, 0.2, 2.2, 0.2), (2.9, 0.2, 3.2, 0.2),               # KIT | below, door at 2.2..2.9
    (1.6, -2.7, 1.6, 0.2),                                    # TOI | BED
]
WINDOWS = [(-2.6, 1.5, -1.4, 1.5), (3.2, 0.5, 3.2, 1.2)]
# (hinge x, hinge y, start angle, width): a quarter swing arc in each door gap
DOORS = [(-2.4, -2.7, 0, 0.8), (-1.2, -0.4, 0, 0.8), (0.2, -1.6, m.PI / 2, 0.7), (2.2, 0.2, -m.PI / 2, 0.7)]
ROOMS = [("BED", 14, "14'x12'8\"", (-3.8, -0.4, 0.2, 1.5)), ("DRG", 0, "", (-3.8, -2.7, 0.2, -0.4)), ("KIT", 0, "", (0.2, 0.2, 3.2, 1.5)),
         ("TOI", 0, "", (0.2, -2.7, 1.6, 0.2)), ("BED", 0, "", (1.6, -2.7, 3.2, 0.2))]


def wall(x1, y1, x2, y2):
    horizontal = y1 == y2
    w, h = (abs(x2 - x1) + W, W) if horizontal else (W, abs(y2 - y1) + W)
    return m.Rectangle(width=w, height=h, stroke_color=DIM, stroke_width=1.2).move_to([(x1 + x2) / 2, (y1 + y2) / 2, 0])


class PlanTo3D(m.Scene):
    """Floor plan PDF in, furnished walkable house out, with no AI model (github.com/23f2005639/planTo3D)."""

    def construct(self) -> None:
        title = heading("PlanTo3D", "floor plan PDF in, walkable house out, no AI model")
        self.play(m.FadeIn(title, shift=m.DOWN * 0.2), run_time=0.8)

        plan = m.VGroup().shift([-0.3, -0.25, 0])
        walls = m.VGroup(*[wall(*s) for s in WALLS])
        glass = m.VGroup(*[m.VGroup(m.Line([x1, y1, 0], [x2, y2, 0], stroke_color=DIM, stroke_width=1),
                                     m.Line([x1, y1, 0], [x2, y2, 0], stroke_color=DIM, stroke_width=1).shift([0.05, 0, 0] if x1 == x2 else [0, 0.05, 0])) for x1, y1, x2, y2 in WINDOWS])
        arcs = m.VGroup(*[m.VGroup(m.Arc(radius=w, start_angle=a, angle=m.PI / 2, arc_center=[x, y, 0], stroke_color=DIM, stroke_width=1),
                                    m.Line([x, y, 0], [x + w * math.cos(a + m.PI / 2), y + w * math.sin(a + m.PI / 2), 0], stroke_color=DIM, stroke_width=1)) for x, y, a, w in DOORS])
        labels = m.VGroup(*[T(name + (f"\n{size}" if size else ""), font_size=17, color=DIM, line_spacing=0.8).move_to([(x0 + x1) / 2, (y0 + y1) / 2, 0])
                            for name, _, size, (x0, y0, x1, y1) in ROOMS])
        pdf = T("plan.pdf", font_size=14, color=DIM).move_to([-3.6, 1.85, 0])
        plan.add(walls, glass, arcs, labels, pdf)
        cap = caption("a CAD floor plan exported as PDF")
        self.play(m.FadeIn(cap), m.FadeIn(pdf), m.LaggedStart(*[m.Create(x) for x in walls], lag_ratio=0.04), m.FadeIn(glass), m.FadeIn(arcs), m.FadeIn(labels), run_time=1.8)

        # read it: walls, openings, scale
        self.play(m.ReplacementTransform(cap, cap := caption("walls: pairs of parallel lines in the heaviest pen")),
                  walls.animate.set_fill(WALL, opacity=1).set_stroke(WALL, width=1.2), run_time=1.0)
        self.play(m.ReplacementTransform(cap, cap := caption("a gap with a swing arc is a door · glass in a wall, a window")),
                  arcs.animate.set_stroke(DOOR, width=2.5), glass.animate.set_stroke(GLASS, width=2.5), run_time=1.0)
        bed_w = m.Line([-3.8 + W / 2, 1.75, 0], [0.2 - W / 2, 1.75, 0], stroke_color=INK, stroke_width=2)
        ticks = m.VGroup(*[m.Line([x, 1.65, 0], [x, 1.85, 0], stroke_color=INK, stroke_width=2) for x in (-3.8 + W / 2, 0.2 - W / 2)])
        self.play(m.FadeOut(pdf), m.ReplacementTransform(cap, cap := caption("scale: the wall gap against the size written in the room")),
                  m.Create(bed_w), m.FadeIn(ticks), m.Indicate(labels[0], color=INK), run_time=1.2)
        self.wait(0.4)
        self.play(m.FadeOut(bed_w), m.FadeOut(ticks), run_time=0.3)

        # rooms by flood fill, named from their labels
        floors = m.VGroup(*[m.Rectangle(width=x1 - x0, height=y1 - y0, stroke_width=0, fill_color=FLOORS[name], fill_opacity=1).move_to([(x0 + x1) / 2, (y0 + y1) / 2, 0])
                            for name, _, _, (x0, y0, x1, y1) in ROOMS])
        self.add(floors)
        self.bring_to_front(walls, glass, arcs, labels)
        floors.set_opacity(0)
        self.play(m.ReplacementTransform(cap, cap := caption("rooms: flood fill, named from the labels")),
                  m.LaggedStart(*[f.animate.set_fill(opacity=1) for f in floors], lag_ratio=0.2), labels.animate.set_color(SOFT), run_time=1.3)

        # furniture by rules
        def piece(w, h, x, y):
            return m.Rectangle(width=w, height=h, stroke_color=INK, stroke_width=1.5, fill_color="#d8d2c8", fill_opacity=0.9).move_to([x, y, 0])
        # every item clear of the door swings, as the rules require
        bed = m.VGroup(piece(1.9, 1.4, -2.79, 0.55), piece(0.35, 1.4, -3.56, 0.55).set_fill("#ffffff"))
        sofa = piece(1.6, 0.5, -2.7, -1.45)
        tv = m.Line([-3.4, -0.55, 0], [-2.0, -0.55, 0], stroke_color=INK, stroke_width=4)
        kitchen = m.VGroup(piece(2.0, 0.42, 1.3, 1.22), piece(0.42, 1.0, 2.92, 0.85))
        sink = m.Circle(radius=0.13, stroke_color=GLASS, stroke_width=2).move_to([2.92, 0.85, 0])
        wc = m.VGroup(piece(0.45, 0.6, 1.25, -2.3), m.Ellipse(width=0.3, height=0.38, stroke_color=INK, stroke_width=1.5).move_to([1.25, -2.35, 0]))
        bed2 = m.VGroup(piece(1.1, 1.6, 2.5, -1.8), piece(1.1, 0.3, 2.5, -1.15).set_fill("#ffffff"))
        furniture = [bed, m.VGroup(sofa, tv), kitchen, sink, wc, bed2]
        self.play(m.ReplacementTransform(cap, cap := caption("furniture by rules: bed on the longest free wall, sink under the window")),
                  m.FadeOut(labels), m.LaggedStart(*[m.FadeIn(f, scale=0.85) for f in furniture], lag_ratio=0.18), run_time=1.6)

        # Blender builds it and bakes the light; then you walk it in the browser
        self.play(m.ReplacementTransform(cap, cap := caption("Blender builds it and bakes the light")),
                  *[f.animate.set_fill(m.interpolate_color(m.ManimColor(FLOORS[n]), m.ManimColor("#f0d8b0"), 0.35)) for f, (n, *_) in zip(floors, ROOMS)], run_time=1.0)
        route = m.VMobject().set_points_smoothly([[-2.0, -3.05, 0], [-1.8, -2.2, 0], [-1.2, -1.4, 0], [-0.8, -0.6, 0], [-0.8, 0.1, 0], [-1.5, 0.9, 0]])
        walk = m.ValueTracker(0.0)

        def viewer():
            t = walk.get_value()
            p, q = route.point_from_proportion(t), route.point_from_proportion(min(1.0, t + 0.02))
            heading_angle = math.atan2(q[1] - p[1], q[0] - p[0]) if t < 0.98 else math.atan2(0.3, -1)
            cone = m.AnnularSector(inner_radius=0, outer_radius=0.9, angle=1.0, start_angle=heading_angle - 0.5, fill_color=INK, fill_opacity=0.18, stroke_width=0).move_arc_center_to(p)
            return m.VGroup(cone, m.Dot(p, radius=0.09, color=INK))
        you = m.always_redraw(viewer)
        self.play(m.ReplacementTransform(cap, cap := caption("then you walk through it in the browser")), m.FadeIn(you), run_time=0.5)
        self.play(walk.animate.set_value(1.0), run_time=3.2, rate_func=m.smooth)

        summary = T("about 1.5 min a storey  ·  walls found: 0.97–0.99 recall  ·  0 AI models", font_size=21, color=INK,
                    t2c={"about 1.5 min a storey": WALL, "0.97–0.99 recall": GLASS, "0 AI models": DOOR}).to_edge(m.DOWN, buff=0.22)
        self.play(m.FadeOut(cap), m.FadeIn(summary, shift=m.UP * 0.15), run_time=0.8)
        self.wait(2.2)
        self.play(*[m.FadeOut(mob) for mob in self.mobjects], run_time=0.8)
        self.wait(0.3)
