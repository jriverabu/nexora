# -*- coding: utf-8 -*-
from lib import *
from lib import _box, _txt, _arrow
import datetime as dt

REPO_COL = {"platform": SLATE, "backend": ACCENT, "frontend": MOSS, "cad-worker": GOLD}


def arch_map(c, w, h):
    """Four repositories, the runtime services they become, and the outside world."""
    # columns: browser | frontend | backend + workers | stores/outside
    pass
    bw, bh = 84, 40
    # browser
    _box(c, 0, h / 2 - 20, 62, 40, PAPER, RULE)
    _txt(c, 31, h / 2 + 3, "Cliente o", "UI-B", 7.8); _txt(c, 31, h / 2 - 9, "administrador", "UI-B", 7.8)
    # frontend
    fx = 78
    _box(c, fx, h / 2 - 22, bw, 44, colors.HexColor("#EBF2EC"), MOSS)
    _txt(c, fx + bw / 2, h / 2 + 5, "Frontend", "UI-B", 9, MOSS); _txt(c, fx + bw / 2, h / 2 - 7, "Next.js, 20 páginas", "UI", 7.6, SOFT)
    _txt(c, fx + bw / 2, h / 2 - 17, "proxy mismo origen", "UI", 7, FAINT)
    # backend group
    gx = 190
    _box(c, gx, 14, 150, h - 44, colors.HexColor("#FAEDE8"), ACCENT)
    _txt(c, gx + 75, h - 40, "Backend (FastAPI)", "UI-B", 9, ACCENT)
    items = [("API REST", "66 operaciones"), ("Quotation worker", "cálculo y trabajos"), ("Email worker", "correo y tokens"), ("Mock CAD worker", "productos sin modelo")]
    iy = h - 62
    for t1, t2 in items:
        _box(c, gx + 10, iy - 22, 130, 26, colors.white, RULE)
        _txt(c, gx + 75, iy - 7, t1, "UI-B", 7.8); _txt(c, gx + 75, iy - 17, t2, "UI", 6.9, SOFT)
        iy -= 31
    # right column
    rx = 352
    rw = w - rx
    right = [("PostgreSQL 16+", "21 tablas y cola de trabajos", SLATE, h - 66),
             ("Bucket S3", "catálogo 3D, planos, PDF temporal", GOLD, h - 120),
             ("Brevo (HTTPS)", "correo transaccional", FAINT, h - 174)]
    for t1, t2, col, y in right:
        _box(c, rx, y, rw, 40, colors.white, col, lw=1.2)
        _txt(c, rx + rw / 2, y + 24, t1, "UI-B", 8.6, col if col != FAINT else INK); _txt(c, rx + rw / 2, y + 12, t2, "UI", 6.8, SOFT, "c")
    # on-demand service
    _box(c, gx, 2, 150, 0.1, colors.white)
    _box(c, rx, 14, rw, 40, colors.HexColor("#F7F1E4"), GOLD, lw=1.2)
    _txt(c, rx + rw / 2, 38, "Servicio on-demand", "UI-B", 8.4, GOLD); _txt(c, rx + rw / 2, 26, "build123d: GLB y plano", "UI", 6.9, SOFT)
    # arrows
    _arrow(c, 62, h / 2, fx, h / 2); _arrow(c, fx, h / 2 - 4, 62, h / 2 - 4)
    _arrow(c, fx + bw, h / 2, gx, h / 2)
    _arrow(c, gx + 150, h - 46, rx, h - 46)
    _arrow(c, gx + 150, h - 100, rx, h - 100)
    _arrow(c, gx + 150, h - 154, rx, h - 154)
    _arrow(c, gx + 150, 50, rx, 34)
    c.setDash(2, 2); c.setStrokeColor(FAINT)
    c.line(rx + rw / 2, 54, rx + rw / 2, h - 126)
    c.setDash()
    # legend of repos
    ly = 74
    for name, col in (("marketplace-frontend", MOSS), ("marketplace-backend", ACCENT), ("marketplace-cad-worker", GOLD), ("marketplace-platform (docs, Compose)", SLATE)):
        c.setFillColor(col); c.rect(0, ly - 2, 7, 7, fill=1, stroke=0)
        _txt(c, 11, ly - 1, name, "UI", 6.6, SOFT, "l")
        ly -= 12


STATIONS = ["Llegada", "Vitrina", "Medida", "Cálculo", "Forma", "Plano", "Carta", "Compromiso", "Taller"]


def journey(c, w, h):
    n = len(STATIONS)
    gap = 5
    cw = (w - gap * (n - 1)) / n
    cols = [MOSS, MOSS, MOSS, ACCENT, GOLD, GOLD, SLATE, ACCENT, FAINT]
    for i, s in enumerate(STATIONS):
        x = i * (cw + gap)
        _box(c, x, 14, cw, 38, cols[i], r=5)
        _txt(c, x + cw / 2, 38, str(i + 1), "Body-B", 13, colors.white)
        _txt(c, x + cw / 2, 21, s, "UI-B", 7.4, colors.white)
    pass
    _txt(c, w, h - 8, "verde: web   terracota: reglas de negocio   dorado: modelo 3D   azul: correo", "UI", 6.8, SOFT, "r")


def state_machine(c, w, h):
    nodes = {"PENDING": (0, 1), "CALCULATING": (1, 1), "GENERATING_CAD": (2, 1), "GENERATING_PDF": (3, 1), "SENDING_EMAIL": (4, 1),
             "SENT": (5, 1), "ACCEPTED": (6, 1),
             "FAILED": (2.5, 0), "REQUIRES_REVIEW": (1, 0), "EXPIRED": (5.0, 0)}
    nw, nh = 70, 24
    step = (w - nw) / 6.0

    def pos(k):
        gx, gy = nodes[k]
        return gx * step, (h - 52) if gy == 1 else 12

    for k in nodes:
        x, y = pos(k)
        col = {"ACCEPTED": MOSS, "FAILED": ACCENT, "EXPIRED": FAINT, "REQUIRES_REVIEW": GOLD, "SENT": SLATE}.get(k, INK)
        _box(c, x, y, nw, nh, colors.white, col, lw=1.2)
        _txt(c, x + nw / 2, y + 8.5, k, "UI-B", 6.3, col)
    main = ["PENDING", "CALCULATING", "GENERATING_CAD", "GENERATING_PDF", "SENDING_EMAIL", "SENT", "ACCEPTED"]
    for a, b in zip(main, main[1:]):
        xa, ya = pos(a); xb, yb = pos(b)
        _arrow(c, xa + nw, ya + nh / 2, xb, yb + nh / 2)
    for a, b in (("CALCULATING", "REQUIRES_REVIEW"), ("GENERATING_CAD", "FAILED"), ("SENT", "EXPIRED")):
        xa, ya = pos(a); xb, yb = pos(b)
        _arrow(c, xa + nw / 2, ya, xb + nw / 2, yb + nh, color=FAINT)
    xa, ya = pos("REQUIRES_REVIEW"); xb, yb = pos("CALCULATING")
    pass
    pass


def gantt(rows, total, title, w_label=108):
    """rows: (label, start, end, color). Returns a Diagram."""
    n = len(rows)
    h = 30 + n * 19 + 20

    def fn(c, w, h):
        pass
        x0 = w_label
        pw = w - x0 - 6
        unit = pw / total
        for d in range(total + 1):
            x = x0 + d * unit
            c.setStrokeColor(RULE); c.setLineWidth(0.4); c.line(x, 14, x, h - 20)
            _txt(c, x, 4, str(d), "UI", 6.8, SOFT)
        y = h - 38
        for label, s, e, col in rows:
            _txt(c, w_label - 6, y + 4, label, "UI", 7.4, INK, "r")
            _box(c, x0 + s * unit, y, (e - s) * unit, 13, col, r=2.5)
            _txt(c, x0 + s * unit + (e - s) * unit / 2, y + 3.6, f"{s}-{e}", "UI-B", 6.6, colors.white)
            y -= 19
    return Diagram(h, fn)


def timeline(data):
    """data: {repo: {iso_date: n}}"""
    start, end = dt.date(2026, 11, 25), dt.date(2026, 12, 15)
    days = (end - start).days + 1
    repos = list(data.keys())
    h = 40 + len(repos) * 34

    def fn(c, w, h):
        pass
        x0 = 82
        unit = (w - x0 - 4) / days
        mx = max(max(v.values()) for v in data.values())
        for i in range(days):
            d = start + dt.timedelta(days=i)
            x = x0 + i * unit
            if d.weekday() >= 5:
                c.setFillColor(colors.HexColor("#F1EEE8")); c.rect(x, 18, unit, h - 40, fill=1, stroke=0)
            if i % 2 == 0 or d == end:
                _txt(c, x + unit / 2, 6, f"{d.day}", "UI", 6.4, SOFT)
        _txt(c, x0, h - 20, "nov", "UI-I", 6.8, FAINT, "l"); _txt(c, x0 + 6 * unit, h - 20, "dic", "UI-I", 6.8, FAINT, "l")
        y = h - 52
        for r in repos:
            _txt(c, x0 - 6, y + 8, r, "UI-B", 7.6, REPO_COL[r], "r")
            c.setStrokeColor(RULE); c.setLineWidth(0.4); c.line(x0, y, w, y)
            for iso, n in data[r].items():
                d = dt.date.fromisoformat(iso)
                i = (d - start).days
                bh = 4 + 20 * n / mx
                c.setFillColor(REPO_COL[r]); c.rect(x0 + i * unit + 1, y + 0.5, unit - 2, bh, fill=1, stroke=0)
                if n >= 6:
                    _txt(c, x0 + i * unit + unit / 2, y + bh + 2, str(n), "UI-B", 6.4, INK)
            y -= 34
    return Diagram(h, fn)


def hbars(items, title, unit="", maxv=None, color=ACCENT, w_label=130):
    h = 26 + len(items) * 17

    def fn(c, w, h):
        pass
        mv = maxv or max(v for _, v, _ in items)
        pw = w - w_label - 40
        y = h - 30
        for label, v, col in items:
            _txt(c, w_label - 6, y + 2.5, label, "UI", 7.6, INK, "r")
            _box(c, w_label, y, max(2, pw * v / mv), 11, col or color, r=2)
            _txt(c, w_label + pw * v / mv + 4, y + 2.5, f"{v:,}".replace(",", ".") + unit, "UI-B", 7.4, INK, "l")
            y -= 17
    return Diagram(h, fn)


def team_map(c, w, h):
    """Areas and teams as given in the team tables."""
    pass
    colw = (w - 12) / 2
    # Design block
    _box(c, 0, 8, colw, h - 28, colors.HexColor("#F7F1E4"), GOLD, lw=1)
    _txt(c, colw / 2, h - 36, "ÁREA DE DISEÑO (modelos y planos)", "UI-B", 8.4, GOLD)
    teams = [("Chasis de drones", "Sergio Herrera, Willian Jula, Ivan Molina", "Líder: Niuman Fontecha"),
             ("Muebles de estudio, interior", "Julian Osorio, Juan Cristiano, Jason Ruiz", "Apoyo: Guillermo Ruiz"),
             ("Muebles de estudio, exterior", "Juan Casas, Jason Ruiz", "Líder: Alejandro Vargas"),
             ("Cajas de música", "Gabriel Gonzalez, Andrés Pinilla, Jose Robles", "Apoyo: Guillermo Ruiz")]
    y = h - 62
    for t, m, l in teams:
        _box(c, 8, y - 14, colw - 16, 36, colors.white, RULE)
        _txt(c, 14, y + 12, t, "UI-B", 7.8, INK, "l"); _txt(c, 14, y + 1, m, "UI", 6.9, SOFT, "l"); _txt(c, 14, y - 9, l, "UI-I", 6.8, FAINT, "l")
        y -= 42
    # Dev block
    x = colw + 12
    _box(c, x, 8, colw, h - 28, colors.HexColor("#EBF2EC"), MOSS, lw=1)
    _txt(c, x + colw / 2, h - 36, "ÁREA DE DESARROLLO (plataforma)", "UI-B", 7.7, MOSS)
    _box(c, x + 8, h - 120, colw - 16, 66, colors.white, RULE)
    _txt(c, x + 14, h - 70, "Equipo de desarrollo", "UI-B", 7.8, INK, "l")
    for i, n in enumerate(["Julian Osorio", "Juan Esteban Muñoz", "Juan Cristiano", "Luis Rivera"]):
        _txt(c, x + 14, h - 82 - i * 10, n, "UI", 7.2, SOFT, "l")
    _box(c, x + 8, h - 176, colw - 16, 44, colors.white, RULE)
    _txt(c, x + 14, h - 142, "Apoyo de desarrollo", "UI-B", 7.8, INK, "l")
    for i, n in enumerate(["Willian Jula", "Ivan Molina"]):
        _txt(c, x + 14, h - 154 - i * 10, n, "UI", 7.2, SOFT, "l")
    _txt(c, x + colw / 2, 20, "Producen la plataforma que une los cuatro modelos", "UI-I", 7, MOSS)
