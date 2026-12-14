"""
Building blocks of the dashboard: small functions that return HTML / SVG strings.
No Streamlit in here. The look (CSS) lives in theme.py.
"""
from __future__ import annotations

import html
import itertools
import math

import numpy as np
import pandas as pd

from theme import CSS  # noqa: F401  (re-exported for app.py)

CEL, GOLD, CORAL, MINT, VIO, ROSE = "#7CC4FF", "#FFC145", "#F97362", "#5EEAD4", "#A78BFA", "#F472B6"
PROV_COLORS = [CEL, GOLD, MINT, ROSE, VIO, CORAL, "#94A3B8"]
TIER_COLORS = {"Entry": CEL, "Mid": MINT, "Upper": GOLD, "Premium": CORAL}
_HEAT = [(0.0, (59, 91, 219)), (0.38, (124, 196, 255)), (0.70, (255, 193, 69)), (1.0, (249, 115, 98))]
D = "&#36;"  # a $ sign that can never be mistaken for LaTeX

_ids = itertools.count()


def uid(prefix: str = "g") -> str:
    return f"{prefix}{next(_ids)}"


def flat(s: str) -> str:
    """Remove line breaks/indentation so Streamlit's markdown never treats HTML as code."""
    return "".join(line.strip() for line in s.splitlines())


def esc(s) -> str:
    return html.escape(str(s))


def heat(t: float) -> str:
    """0 -> cool blue, 1 -> hot coral (through celeste and gold)."""
    t = min(max(float(t), 0.0), 1.0)
    for (a, ca), (b, cb) in zip(_HEAT, _HEAT[1:]):
        if t <= b:
            f = (t - a) / (b - a)
            return "#%02x%02x%02x" % tuple(int(ca[i] + (cb[i] - ca[i]) * f) for i in range(3))
    return "#f97362"


def mix(c1: str, c2: str, f: float) -> str:
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(a[i] + (b[i] - a[i]) * f) for i in range(3))


# ---------------------------------------------------------------- formatting
def usd(n, short: bool = True) -> str:
    n = float(n)
    a = abs(n)
    if short and a >= 1e6:
        s = f"{a / 1e6:.2f}M"
    elif short and a >= 1e4:
        s = f"{a / 1e3:.0f}K"
    else:
        s = f"{a:,.0f}"
    return ("-" if n < 0 and round(a) != 0 else "") + D + s


def short_name(s: str, n: int = 22) -> str:
    s = str(s).replace("Bs.As. G.B.A. Zona ", "GBA ").replace("G.B.A. Zona ", "GBA ")
    return s if len(s) <= n else s[: n - 1] + "…"


def ordinal(n: int) -> str:
    n = int(n)
    suf = "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suf}"


def delta_html(value: float, label: str = "vs city") -> str:
    if value is None or not np.isfinite(value):
        return ""
    if abs(value) < 0.005:
        return '<b class="d-fl">≈ same</b>'
    cls, arrow = ("d-up", "▲") if value > 0 else ("d-dn", "▼")
    return f'<b class="{cls}">{arrow} {abs(value):.0%}</b> {label}'.strip()


# --------------------------------------------------------------- chrome
def card(title: str, sub: str = "", body: str = "", right: str = "", cls: str = "", style: str = "", kicker: str = "") -> str:
    k = f'<div class="c-k">{kicker}</div>' if kicker else ""
    head = ""
    if title or right:
        head = f'<div class="c-h"><div>{k}<div class="c-t">{title}</div><div class="c-s">{sub}</div></div><div class="c-r">{right}</div></div>'
    return f'<section class="card {cls}" style="{style}">{head}{body}</section>'


def grid(*children: str, cols: str = "1fr 1fr", gap: int = 16) -> str:
    return f'<div class="grid" style="grid-template-columns:{cols};gap:{gap}px">{"".join(children)}</div>'


def stack(*children: str) -> str:
    return f'<div class="stack">{"".join(children)}</div>'


def page(*children: str) -> str:
    return flat(f'<div class="bz">{"".join(children)}</div>')


def empty_state(msg: str) -> str:
    return page(card("Nothing to show", msg, '<div style="height:80px"></div>', kicker="No results"))


def _sun(size: int, rays: int, r1: float, r_long: float, r_short: float, stroke: str, sw: float, disc: bool = True) -> str:
    c = size / 2
    out = [f'<svg viewBox="0 0 {size} {size}" width="100%" height="100%" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round">']
    for i in range(rays):
        a = 2 * math.pi * i / rays
        long = i % 2 == 0
        r2 = r_long if long else r_short
        if long:
            out.append(f'<path d="M{c + r1 * math.cos(a):.1f},{c + r1 * math.sin(a):.1f} L{c + r2 * math.cos(a):.1f},{c + r2 * math.sin(a):.1f}"/>')
        else:  # wavy ray, like the Sol de Mayo
            pts = []
            for k in range(11):
                t = k / 10
                r = r1 + (r2 - r1) * t
                off = (size * 0.017) * math.sin(t * math.pi * 4)
                pts.append(f"{c + r * math.cos(a) - off * math.sin(a):.1f},{c + r * math.sin(a) + off * math.cos(a):.1f}")
            out.append(f'<path d="M{" L".join(pts)}"/>')
    if disc:
        out.append(f'<circle cx="{c}" cy="{c}" r="{r1 - size * 0.04:.1f}" fill="rgba(255,193,69,.14)"/>')
    out.append("</svg>")
    return "".join(out)


def brand() -> str:
    return flat(f'<div class="brand"><div class="brand-mark">{_sun(40, 16, 10, 18, 15, GOLD, 1.6)}</div>'
                '<div><div class="brand-t">Baires<span>.</span></div><div class="brand-s">REAL ESTATE ATLAS</div></div></div>')


def side_h(text: str) -> str:
    return f'<div class="side-h">{esc(text)}</div>'


def hero(eyebrow: str, headline: str, sub: str) -> str:
    return flat(f'<section class="hero"><div class="hero-art">{_sun(400, 32, 96, 196, 160, GOLD, 1.4)}</div>'
                f'<div class="eyebrow"><i></i>{eyebrow}</div><h1>{headline}</h1><p>{sub}</p></section>')


def ticker(items: list[dict]) -> str:
    cell = "".join(
        f'<span class="tk"><b>{esc(short_name(i["name"], 22)).upper()}</b>{usd(i["ppsqm"])}/m²'
        f'<em class="{"up" if i["delta"] >= 0 else "dn"}">{"▲" if i["delta"] >= 0 else "▼"}{abs(i["delta"]):.0%}</em></span>'
        for i in items
    )
    return f'<div class="ticker"><div class="tk-track">{cell}{cell}</div></div>'


def note_card(question: str, answer: str) -> str:
    return flat(f'<div class="note"><div class="note-q">Analyst note · {esc(question)}</div><div class="note-a">{answer}</div></div>')


# ---------------------------------------------------------------- sparkline
def spark(values, w: int = 170, h: int = 42, color: str = CEL, dot: bool = True, scrub=None) -> str:
    v = np.asarray(values, float)
    if len(v) < 2 or not np.isfinite(v).all():
        return ""
    lo, hi = v.min(), v.max()
    span = (hi - lo) or 1.0
    xs = np.linspace(3, w - 7, len(v))
    ys = (h - 5) - (v - lo) / span * (h - 13)
    pts = " L".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
    length = float(np.hypot(np.diff(xs), np.diff(ys)).sum()) + 2
    g = uid("sp")
    end = f'<circle class="sp-d" cx="{xs[-1]:.1f}" cy="{ys[-1]:.1f}" r="3" fill="#0A1020" stroke="{color}" stroke-width="2"/>' if dot else ""
    slices = ""
    if scrub:
        a, b = scrub
        step = (w - 10) / (len(v) - 1)
        for i, (x, y) in enumerate(zip(xs, ys)):
            val = a + (b - a) * (i + 0.5) / len(v)
            left = x > w * 0.62
            slices += (
                f'<g class="sl"><rect x="{x - step / 2:.1f}" y="0" width="{step:.1f}" height="{h}" fill="transparent"/>'
                f'<line class="sl-l" x1="{x:.1f}" x2="{x:.1f}" y1="0" y2="{h}"/>'
                f'<circle class="sl-d" cx="{x:.1f}" cy="{y:.1f}" r="3.4" fill="#0A1020" stroke="{color}" stroke-width="2"/>'
                f'<text class="sl-t" x="{x - 7 if left else x + 7:.1f}" y="11" text-anchor="{"end" if left else "start"}">{usd(val)}</text></g>'
            )
    return (
        f'<svg viewBox="0 0 {w} {h}" style="width:100%;height:auto;display:block;overflow:visible">'
        f'<defs><linearGradient id="{g}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{color}" stop-opacity=".35"/>'
        f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient></defs>'
        f'<path class="sp-a" d="M{xs[0]:.1f},{h} L{pts} L{xs[-1]:.1f},{h} Z" fill="url(#{g})"/>'
        f'<path class="sp-l" d="M{pts}" fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" '
        f'style="stroke-dasharray:{length:.0f};stroke-dashoffset:{length:.0f}"/>{end}{slices}</svg>'
    )


def density(values, n: int = 44, bw: float = 2.2, rng=None) -> np.ndarray:
    v = pd.Series(values).dropna()
    lo, hi = (v.quantile([0.01, 0.99]) if rng is None else rng)
    if hi <= lo:
        hi = lo + 1
    h, _ = np.histogram(v, bins=n, range=(lo, hi))
    k = np.exp(-0.5 * (np.arange(-int(3 * bw), int(3 * bw) + 1) / bw) ** 2)
    return np.convolve(h, k / k.sum(), mode="same").astype(float)


def stat(label: str, value: str, sub: str, spark_html: str = "") -> str:
    return f'<section class="card stat"><div class="c-k">{esc(label)}</div><div class="stat-v">{value}</div><div class="stat-d">{sub}</div><div class="stat-s">{spark_html}</div></section>'


def highlights(rows: list[dict]) -> str:
    return '<div class="hl">' + "".join(
        f'<div class="hl-r"><div class="hl-i" style="--c:{r["color"]}">{r["icon"]}</div>'
        f'<div><div class="hl-k">{esc(r["kicker"])}</div><div class="hl-n">{esc(short_name(r["name"], 22))}</div></div>'
        f'<div class="hl-v">{r["value"]}<small>{r["sub"]}</small></div></div>' for r in rows
    ) + "</div>"


def legend(colors: dict) -> str:
    return '<div class="legend">' + "".join(f'<span><i style="background:{c}"></i>{esc(short_name(k, 26))}</span>' for k, c in colors.items()) + "</div>"


def gradient_legend(lo: float, hi: float) -> str:
    return f'<div class="gl"><span>{usd(lo)}/m²</span><i></i><span>{usd(hi)}/m²</span></div>'


# ---------------------------------------------------------------- city map
def city_map(df: pd.DataFrame, stats: pd.DataFrame, w: int = 780, h: int = 640) -> tuple[str, float, float]:
    s = df.sample(min(len(df), 2600), random_state=3)
    lat0 = s["lat"].median()
    k = math.cos(math.radians(lat0))
    X, Y = s["lon"] * k, -s["lat"]
    xl, xh = X.quantile([0.005, 0.995])
    yl, yh = Y.quantile([0.005, 0.995])
    pad = 30
    sc = min((w - 2 * pad) / max(xh - xl, 1e-9), (h - 2 * pad) / max(yh - yl, 1e-9))
    ox, oy = (w - (xh - xl) * sc) / 2, (h - (yh - yl) * sc) / 2
    P = lambda lon, lat: (ox + (lon * k - xl) * sc, oy + (-lat - yl) * sc)
    lo, hi = df["price_per_sqm"].quantile([0.05, 0.95])
    T = lambda v: min(max((v - lo) / max(hi - lo, 1e-9), 0), 1)

    key = uid("map")
    out = [f'<svg viewBox="0 0 {w} {h}"><defs>']
    for i in range(13):
        c = heat(i / 12)
        out.append(f'<radialGradient id="{key}g{i}"><stop offset="0" stop-color="{c}" stop-opacity=".8"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>')
    out.append(f'<linearGradient id="{key}s" x1="0" x2="1"><stop offset="0" stop-color="{CEL}" stop-opacity="0"/><stop offset=".85" stop-color="{CEL}" stop-opacity=".07"/>'
               f'<stop offset="1" stop-color="{CEL}" stop-opacity=".28"/></linearGradient><clipPath id="{key}c"><rect width="{w}" height="{h}" rx="16"/></clipPath></defs>')
    out.append(f'<rect width="{w}" height="{h}" rx="16" fill="#080E1E" stroke="rgba(255,255,255,.08)"/><g clip-path="url(#{key}c)">')
    for gx in range(0, w, 39):
        out.append(f'<line x1="{gx}" x2="{gx}" y1="0" y2="{h}" stroke="rgba(255,255,255,.035)"/>')
    for gy in range(0, h, 39):
        out.append(f'<line x1="0" x2="{w}" y1="{gy}" y2="{gy}" stroke="rgba(255,255,255,.035)"/>')
    buckets: dict = {}
    for a, b, p in zip(X.to_numpy(), Y.to_numpy(), s["price_per_sqm"].to_numpy()):
        buckets.setdefault(round(T(p) * 12), []).append(f"M{ox + (a - xl) * sc:.0f} {oy + (b - yl) * sc:.0f}h0")
    for lvl, segs in buckets.items():          # one path per colour: each zero-length round-capped segment is a dot
        out.append(f'<path d="{"".join(segs)}" stroke="{heat(lvl / 12)}" stroke-width="3" stroke-linecap="round" stroke-opacity=".5" fill="none"/>')

    m = stats[stats["lat"].notna()].sort_values("n", ascending=False).head(40)
    nmax = m["n"].max() or 1
    hot = set(m.nlargest(5, "ppsqm").index)
    labelled = set(m.head(5).index) | set(m.nlargest(2, "ppsqm").index)
    marks = []
    for j, (name, r) in enumerate(m.iterrows()):
        x, y = P(r["lon"], r["lat"])
        rad = 3.5 + 8 * math.sqrt(r["n"] / nmax)
        t = T(r["ppsqm"])
        col = heat(t)
        left = x > w * 0.72
        tx = x - rad - 7 if left else x + rad + 7
        anc = "end" if left else "start"
        on = " on" if name in labelled else ""
        ripple = (f'<circle class="ripple" cx="{x:.1f}" cy="{y:.1f}" r="{rad * 1.3:.1f}" fill="none" stroke="{col}" stroke-width="1.6" '
                  f'style="animation-delay:{(j % 5) * 0.65:.2f}s"/>') if name in hot else ""
        marks.append((rad, (
            f'<g class="mk"><title>{esc(name)} · {usd(r["ppsqm"])}/m² · {int(r["n"]):,} listings</title>{ripple}'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rad * 3.4:.1f}" fill="url(#{key}g{round(t * 12)})" opacity=".55"/>'
            f'<circle class="mk-core" cx="{x:.1f}" cy="{y:.1f}" r="{rad:.1f}" fill="{col}" stroke="#fff" stroke-opacity=".85" stroke-width="1.2"/>'
            f'<g class="mk-lb{on}"><text class="mk-t" x="{tx:.1f}" y="{y - 1:.1f}" text-anchor="{anc}">{esc(short_name(name, 20))}</text>'
            f'<text class="mk-s" x="{tx:.1f}" y="{y + 10:.1f}" text-anchor="{anc}">{usd(r["ppsqm"])}/m² · {int(r["n"]):,}</text></g></g>'
        )))
    out.extend(g for _, g in sorted(marks, key=lambda t: -t[0]))
    out.append(f'<g class="scan"><rect x="0" y="0" width="120" height="{h}" fill="url(#{key}s)"/></g>')
    out.append(f'<text x="{w - 18}" y="26" text-anchor="end" class="ax-b">N ↑</text><text x="18" y="{h - 16}" class="ax-b">EACH DOT = ONE LISTING</text></g></svg>')
    return "".join(out), float(lo), float(hi)


# ---------------------------------------------------------------- skyline
def skyline(stats: pd.DataFrame, w: int = 1000, h: int = 410, n: int = 15) -> str:
    s = stats.sort_values("n", ascending=False).head(n).sort_values("ppsqm")
    k = len(s)
    left, right, gap = 36, 30, 12
    bw = (w - left - right - gap * (k - 1)) / max(k, 1)
    base, top_pad = h - 92, 58
    vmax = s["ppsqm"].max() * 1.03
    u = uid("sky")
    out = [f'<svg viewBox="0 0 {w} {h}" style="width:100%;height:auto;display:block;overflow:visible"><defs>'
           f'<linearGradient id="{u}sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0E1A3A"/><stop offset="1" stop-color="#0A1226" stop-opacity="0"/></linearGradient>'
           f'<radialGradient id="{u}moon"><stop offset="0" stop-color="#FFE29A" stop-opacity=".9"/><stop offset=".4" stop-color="{GOLD}" stop-opacity=".25"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>'
           f'<pattern id="{u}w" width="10" height="14" patternUnits="userSpaceOnUse"><rect x="2" y="3" width="5" height="6" rx="1" fill="#FFE9A8" opacity=".55"/></pattern>'
           f'<pattern id="{u}w2" width="10" height="14" patternUnits="userSpaceOnUse" patternTransform="translate(5 7)"><rect x="2" y="3" width="5" height="6" rx="1" fill="#FFF3C9"/></pattern>']
    for i, (_, r) in enumerate(s.iterrows()):
        c = heat(0.12 + 0.88 * (i / max(k - 1, 1)))
        out.append(f'<linearGradient id="{u}b{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c}"/><stop offset="1" stop-color="{mix(c, "#0B1226", .78)}"/></linearGradient>')
    out.append("</defs>")
    out.append(f'<rect x="0" y="0" width="{w}" height="{base}" rx="14" fill="url(#{u}sky)"/>')
    out.append(f'<circle class="moon" cx="{w - 110}" cy="78" r="86" fill="url(#{u}moon)"/><circle cx="{w - 110}" cy="78" r="17" fill="#FFE9A8"/>')
    rng = np.random.default_rng(7)
    for x in range(0, w, 26):                                      # far skyline
        hh = int(rng.integers(40, 150))
        out.append(f'<rect x="{x}" y="{base - hh}" width="20" height="{hh}" fill="rgba(255,255,255,.03)"/>')
    out.append(f'<rect x="0" y="{base}" width="{w}" height="2" fill="rgba(255,255,255,.16)"/>')

    tallest = set(s.nlargest(3, "ppsqm").index)
    for i, (name, r) in enumerate(s.iterrows()):
        hgt = r["ppsqm"] / vmax * (base - top_pad)
        x0 = left + i * (bw + gap)
        y0 = base - hgt
        cxm = x0 + bw / 2
        c = heat(0.12 + 0.88 * (i / max(k - 1, 1)))
        roof = f'<rect x="{x0 + bw * .28:.1f}" y="{y0 - 9:.1f}" width="{bw * .44:.1f}" height="9" rx="2" fill="{c}" opacity=".8"/>'
        ant = ""
        top_label = y0 - 14
        if name in tallest:
            ant = (f'<line x1="{cxm:.1f}" x2="{cxm:.1f}" y1="{y0 - 9:.1f}" y2="{y0 - 30:.1f}" stroke="{c}" stroke-width="1.6"/>'
                   f'<circle class="blink" cx="{cxm:.1f}" cy="{y0 - 31:.1f}" r="3" fill="#ff5252"/>')
            top_label = y0 - 40
        out.append(
            f'<g class="bld" style="animation-delay:{i * 70}ms"><title>{esc(name)} · {usd(r["ppsqm"])}/m² · {int(r["n"]):,} listings</title>'
            f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{bw:.1f}" height="{hgt:.1f}" rx="5" fill="url(#{u}b{i})" stroke="{c}" stroke-opacity=".55"/>'
            f'<rect x="{x0 + 2:.1f}" y="{y0 + 4:.1f}" width="{bw - 4:.1f}" height="{max(hgt - 8, 0):.1f}" fill="url(#{u}w)"/>'
            f'<rect class="tw" x="{x0 + 2:.1f}" y="{y0 + 4:.1f}" width="{bw - 4:.1f}" height="{max(hgt - 8, 0):.1f}" fill="url(#{u}w2)"/>'
            f'{roof}{ant}</g>'
            f'<text class="sky-v" x="{cxm:.1f}" y="{top_label:.1f}" text-anchor="middle">{usd(r["ppsqm"])}</text>'
            f'<text class="sky-n" transform="translate({cxm + 4:.1f} {base + 16}) rotate(-42)" text-anchor="end">{esc(short_name(name, 17))}</text>'
        )
    out.append("</svg>")
    return "".join(out)


# --------------------------------------------------------------- ridgeline
def ridgeline(rows: list[dict], lo: float, hi: float, w: int = 640) -> str:
    """rows: name, med, ppsqm_t (0-1 heat), curve (density array)."""
    ml, mr, amp, step = 124, 16, 58, 40
    n = len(rows)
    h = 18 + amp + step * (n - 1) + 36
    norm = [np.asarray(r["curve"], float) / max(np.sum(r["curve"]), 1e-9) for r in rows]
    top = max(c.max() for c in norm) or 1
    u = uid("rl")
    out = [f'<svg viewBox="0 0 {w} {h}" class="rl" style="width:100%;height:auto;display:block;overflow:visible"><defs>']
    for i, r in enumerate(rows):
        c = heat(r["t"])
        out.append(f'<linearGradient id="{u}{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c}" stop-opacity=".8"/><stop offset="1" stop-color="{c}" stop-opacity=".06"/></linearGradient>')
    out.append("</defs>")
    px = lambda v: ml + (v - lo) / max(hi - lo, 1e-9) * (w - ml - mr)
    for i in range(5):
        v = lo + (hi - lo) * i / 4
        out.append(f'<line x1="{px(v):.1f}" x2="{px(v):.1f}" y1="10" y2="{h - 30}" stroke="rgba(255,255,255,.05)"/>')
        out.append(f'<text class="ax" x="{px(v):.1f}" y="{h - 12}" text-anchor="middle">{usd(v)}</text>')
    for i, (r, c) in enumerate(zip(rows, norm)):
        y0 = 18 + amp + i * step
        xs = np.linspace(ml, w - mr, len(c))
        ys = y0 - c / top * amp
        pts = " L".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
        length = float(np.hypot(np.diff(xs), np.diff(ys)).sum()) + 2
        col = heat(r["t"])
        out.append(
            f'<g class="ridge"><title>{esc(r["name"])} · median {usd(r["med"])}</title>'
            f'<path d="M{xs[0]:.1f},{y0} L{pts} L{xs[-1]:.1f},{y0} Z" fill="url(#{u}{i})"/>'
            f'<path class="rl-l" d="M{pts}" fill="none" stroke="{mix(col, "#ffffff", .25)}" stroke-width="1.8" stroke-linejoin="round" style="--len:{length:.0f};animation-delay:{i * .12:.2f}s"/>'
            f'<line x1="{px(r["med"]):.1f}" x2="{px(r["med"]):.1f}" y1="{y0 - 8}" y2="{y0 + 3}" stroke="#fff" stroke-width="2"/>'
            f'<text class="rl-n" x="{ml - 12}" y="{y0 - 5}" text-anchor="end">{esc(short_name(r["name"], 16))}</text>'
            f'<text class="rl-v" x="{ml - 12}" y="{y0 + 7}" text-anchor="end">median {usd(r["med"])}</text></g>'
        )
    out.append("</svg>")
    return "".join(out)


# --------------------------------------------------------------- heat grid
def heat2d(x, y, w: int = 640, h: int = 340, bins=(14, 10), xfmt=None, yfmt=None, xlab: str = "", ylab: str = "",
           diag: bool = False, medline: bool = False) -> str:
    xfmt = xfmt or (lambda v: f"{v:.0f}")
    yfmt = yfmt or usd
    x, y = np.asarray(x, float), np.asarray(y, float)
    xr, yr = np.quantile(x, [0.01, 0.99]), np.quantile(y, [0.01, 0.99])
    if diag:
        lo, hi = min(xr[0], yr[0]), max(xr[1], yr[1])
        xr = yr = np.array([lo, hi])
    H, xe, ye = np.histogram2d(x, y, bins=bins, range=[xr, yr])
    ml, mr, mt, mb = 66, 16, 22, 42
    cw, ch = (w - ml - mr) / bins[0], (h - mt - mb) / bins[1]
    tmax = math.log1p(H.max()) or 1
    out = [f'<svg viewBox="0 0 {w} {h}" style="width:100%;height:auto;display:block;overflow:visible">']
    for i in range(bins[0]):
        for j in range(bins[1]):
            c = H[i, j]
            if c == 0:
                continue
            t = math.log1p(c) / tmax
            out.append(
                f'<rect class="hc" x="{ml + i * cw + 1:.1f}" y="{mt + (bins[1] - 1 - j) * ch + 1:.1f}" width="{cw - 2:.1f}" height="{ch - 2:.1f}" rx="3" '
                f'fill="{heat(0.04 + 0.96 * t)}" fill-opacity="{0.42 + 0.58 * t:.2f}" style="animation-delay:{(i + j) * 28}ms">'
                f'<title>{int(c):,} listings · {xfmt(xe[i])} to {xfmt(xe[i + 1])} · {yfmt(ye[j])} to {yfmt(ye[j + 1])}</title></rect>'
            )
    for i in range(5):
        fx, fy = i / 4, i / 4
        out.append(f'<text class="ax" x="{ml + fx * (w - ml - mr):.1f}" y="{h - mb + 16}" text-anchor="middle">{xfmt(xr[0] + (xr[1] - xr[0]) * fx)}</text>')
        out.append(f'<text class="ax" x="{ml - 8}" y="{mt + (1 - fy) * (h - mt - mb) + 3:.1f}" text-anchor="end">{yfmt(yr[0] + (yr[1] - yr[0]) * fy)}</text>')
    if diag:
        out.append(f'<line x1="{ml}" y1="{h - mb}" x2="{w - mr}" y2="{mt}" stroke="{CORAL}" stroke-width="1.6" stroke-dasharray="6 5"/>')
    if medline:
        pts = []
        for i in range(bins[0]):
            sel = (x >= xe[i]) & (x < xe[i + 1])
            if sel.sum() >= 5:
                ym = np.median(y[sel])
                pts.append((ml + (i + .5) * cw, mt + (1 - (ym - yr[0]) / (yr[1] - yr[0])) * (h - mt - mb)))
        if len(pts) > 2:
            d = " L".join(f"{a:.1f},{b:.1f}" for a, b in pts)
            out.append(f'<path d="M{d}" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" opacity=".9"/>')
            out.extend(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="3" fill="#0A1020" stroke="#fff" stroke-width="1.6"/>' for a, b in pts)
    out.append(f'<text class="ax-b" x="{ml + (w - ml - mr) / 2:.1f}" y="{h - 2}" text-anchor="middle">{esc(xlab).upper()}</text>')
    out.append(f'<text class="ax-b" x="{ml - 8}" y="12" text-anchor="end">{esc(ylab).upper()}</text></svg>')
    return "".join(out)


# ----------------------------------------------------- head to head + ranking
def overlay_curves(ca, cb, lo, hi, med_a, med_b, w: int = 640, h: int = 230) -> str:
    ml, mr, mt, mb = 14, 14, 24, 30
    na, nb = np.asarray(ca, float) / max(np.sum(ca), 1e-9), np.asarray(cb, float) / max(np.sum(cb), 1e-9)
    top = max(na.max(), nb.max()) or 1
    px = lambda v: ml + (v - lo) / max(hi - lo, 1e-9) * (w - ml - mr)
    u = uid("ov")
    out = [f'<svg viewBox="0 0 {w} {h}" style="width:100%;height:auto;display:block;overflow:visible"><defs>']
    for nm, c in (("a", CEL), ("b", GOLD)):
        out.append(f'<linearGradient id="{u}{nm}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c}" stop-opacity=".6"/><stop offset="1" stop-color="{c}" stop-opacity=".02"/></linearGradient>')
    out.append("</defs>")
    for i in range(5):
        v = lo + (hi - lo) * i / 4
        out.append(f'<text class="ax" x="{px(v):.1f}" y="{h - 8}" text-anchor="middle">{usd(v)}</text>')
    out.append(f'<line x1="{ml}" x2="{w - mr}" y1="{h - mb}" y2="{h - mb}" stroke="rgba(255,255,255,.12)"/>')
    for cur, nm, col, med in ((na, "a", CEL, med_a), (nb, "b", GOLD, med_b)):
        xs = np.linspace(ml, w - mr, len(cur))
        ys = (h - mb) - cur / top * (h - mb - mt)
        pts = " L".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
        length = float(np.hypot(np.diff(xs), np.diff(ys)).sum()) + 2
        out.append(f'<path d="M{xs[0]:.1f},{h - mb} L{pts} L{xs[-1]:.1f},{h - mb} Z" fill="url(#{u}{nm})" style="animation:fadein 1.2s .4s backwards"/>')
        out.append(f'<path class="rl-l" d="M{pts}" fill="none" stroke="{col}" stroke-width="2.4" stroke-linejoin="round" style="--len:{length:.0f}"/>')
        out.append(f'<line x1="{px(med):.1f}" x2="{px(med):.1f}" y1="{mt}" y2="{h - mb}" stroke="{col}" stroke-dasharray="4 4" opacity=".8"/>')
        out.append(f'<text class="rl-v" x="{px(med) + (6 if nm == "a" else -6):.1f}" y="{mt - 8}" text-anchor="{"start" if nm == "a" else "end"}" fill="{col}" style="fill:{col}">{usd(med)}</text>')
    out.append("</svg>")
    return "".join(out)


def butterfly(rows: list[dict]) -> str:
    out = []
    for r in rows:
        wa, wb = r["a_frac"] * 100, r["b_frac"] * 100
        out.append(
            f'<div><div class="bf-l">{esc(r["label"])}</div><div class="bf">'
            f'<div class="bf-a {"bf-w" if r["win"] == "a" else ""}"><i style="width:{wa:.0f}%"></i><span>{r["a_txt"]}</span></div>'
            f'<div class="bf-b {"bf-w" if r["win"] == "b" else ""}"><i style="width:{wb:.0f}%"></i><span>{r["b_txt"]}</span></div></div></div>'
        )
    return '<div class="bfs">' + "".join(out) + "</div>"


def rank_rows(rows: list[dict]) -> str:
    head = '<div class="rk rk-h"><span>#</span><span>Barrio</span><span>Metric</span><span style="text-align:right">Listings</span><span style="text-align:right">Size</span></div>'
    body = "".join(
        f'<div class="rk"><span class="rk-i">{i}</span><span class="rk-n"><i style="width:8px;height:8px;border-radius:50%;background:{r["color"]};flex:none"></i>'
        f'{esc(short_name(r["name"], 22))} <small>{esc(short_name(r["province"], 17))}</small></span>'
        f'<span class="rk-b"><em><i style="width:{max(r["frac"] * 100, 3):.0f}%;background:linear-gradient(90deg,{mix(r["color"], "#0B1226", .45)},{r["color"]})"></i></em><b>{r["value"]}</b></span>'
        f'<span class="rk-m">{r["n"]:,}</span><span class="rk-m">{r["size"]:.0f} m²</span></div>'
        for i, r in enumerate(rows, 1)
    )
    return head + body


# ---------------------------------------------------- market-page components
def donut(rows: list[dict], center: str, sub: str) -> str:
    r, cx, sw = 68, 95, 20
    C = 2 * math.pi * r
    segs, start = [], 0.0
    for row in rows:
        L = max(row["share"] * C - 3, 0)
        segs.append(
            f'<circle class="seg" cx="{cx}" cy="{cx}" r="{r}" fill="none" stroke="{row["color"]}" stroke-width="{sw}" '
            f'transform="rotate(-90 {cx} {cx})" style="--c:{C:.1f};stroke-dasharray:{L:.1f} {C - L:.1f};stroke-dashoffset:{-start:.1f}"><title>{esc(row["name"])} · {row["share"]:.0%}</title></circle>'
        )
        start += row["share"] * C
    svg = (f'<svg viewBox="0 0 190 190" style="width:100%;height:auto"><circle cx="{cx}" cy="{cx}" r="{r}" fill="none" stroke="rgba(255,255,255,.05)" stroke-width="{sw}"/>'
           f'{"".join(segs)}<text x="{cx}" y="{cx + 4}" text-anchor="middle" style="font-family:var(--serif);font-size:26px;font-weight:700;fill:#fff">{center}</text>'
           f'<text x="{cx}" y="{cx + 20}" text-anchor="middle" class="ax-b">{esc(sub).upper()}</text></svg>')
    leg = '<div class="dl">' + "".join(f'<div><i style="background:{r["color"]}"></i>{esc(short_name(r["name"], 22))}<span>{r["share"]:.0%} · {r["n"]:,}</span></div>' for r in rows) + "</div>"
    return f'<div class="donut">{svg}{leg}</div>'


def columns(rows: list[dict]) -> str:
    return '<div class="cols">' + "".join(
        f'<div class="col"><div class="col-v">{r["value"]}</div><div class="col-b" style="height:{max(r["frac"] * 78, 4):.0f}%;'
        f'background:linear-gradient(180deg,{r["color"]},{mix(r["color"], "#0B1226", .65)});animation-delay:{i * .1:.1f}s"></div><div class="col-l">{r["label"]}</div></div>'
        for i, r in enumerate(rows)
    ) + "</div>"


def tier_mix(rows: list[dict]) -> str:
    out = []
    for r in rows:
        segs = "".join(f'<div class="tm-s" style="width:{v * 100:.1f}%;background:{TIER_COLORS[k]}" title="{k}: {v:.0%}">{f"{v:.0%}" if v > 0.09 else ""}</div>' for k, v in r["mix"].items() if v > 0)
        out.append(f'<div class="tm"><div class="tm-n">{esc(short_name(r["name"], 24))}<span>{r["n"]:,} listings</span></div><div class="tm-b">{segs}</div></div>')
    return "".join(out) + '<div class="legend">' + "".join(f'<span><i style="background:{c}"></i>{k}</span>' for k, c in TIER_COLORS.items()) + "</div>"


# ---------------------------------------------------------- lab components
def compare_bars(metrics: pd.DataFrame, best: str) -> str:
    vmax = metrics["Test RMSE"].max()
    out = []
    for name, r in metrics.iterrows():
        c = MINT if name == best else ("#4b5a82" if name == "Baseline" else CEL)
        out.append(
            f'<div class="cb"><div class="cb-n">{name}{" <em>BEST</em>" if name == best else ""}</div>'
            f'<div class="cb-t"><i style="width:{r["Test RMSE"] / vmax * 100:.0f}%;background:linear-gradient(90deg,{mix(c, "#0B1226", .5)},{c})"></i></div>'
            f'<div class="cb-v">{usd(r["Test RMSE"])}<span>R² {r["Test R2"]:.2f}</span></div></div>'
        )
    return '<div class="cbs">' + "".join(out) + "</div>"


def calibration(rows: list[dict]) -> str:
    vals = [r["pred"] for r in rows] + [r["act"] for r in rows]
    lo, hi = min(vals) * 0.96, max(vals) * 1.02
    pos = lambda v: (v - lo) / (hi - lo) * 100
    out = []
    for i, r in enumerate(rows):
        a, b = sorted((pos(r["pred"]), pos(r["act"])))
        out.append(
            f'<div class="db"><div class="db-n">{r["label"]}</div><div class="db-t"><u></u>'
            f'<div class="db-l" style="left:{a:.1f}%;width:{max(b - a, .4):.1f}%;animation-delay:{i * .06:.2f}s"></div>'
            f'<div class="db-p" style="left:{pos(r["pred"]):.1f}%;animation-delay:{i * .06:.2f}s"></div>'
            f'<div class="db-a" style="left:{pos(r["act"]):.1f}%;animation-delay:{i * .06:.2f}s"></div></div>'
            f'<div class="db-v">{usd(r["act"] - r["pred"])}</div></div>'
        )
    leg = f'<div class="legend"><span><i style="background:{CEL}"></i>Model says</span><span><i style="background:{GOLD}"></i>Actual average</span></div>'
    return "".join(out) + leg


def drivers(coefs: pd.Series, n: int = 10) -> str:
    nice = {"surface_covered_in_m2": "Surface covered (m²)", "lat": "Latitude", "lon": "Longitude"}

    def label(k: str) -> str:
        for pre in ("neighborhood_", "province_", "property_type_"):
            if k.startswith(pre):
                return k[len(pre):]
        return nice.get(k, k)

    top = coefs.reindex(coefs.abs().sort_values(ascending=False).index).head(n)
    vmax = top.abs().max() or 1
    rows = []
    for k, v in top.items():
        wpc = abs(v) / vmax * 50
        bar = f'<i class="pos" style="left:50%;width:{wpc:.1f}%"></i>' if v >= 0 else f'<i class="neg" style="right:50%;width:{wpc:.1f}%"></i>'
        rows.append(f'<div class="dr"><div class="dr-n">{esc(short_name(label(k), 24))}</div><div class="dr-t"><u></u>{bar}</div>'
                    f'<div class="dr-v">{"+" if v >= 0 else "−"}{usd(abs(v))}</div></div>')
    return '<div class="drs">' + "".join(rows) + "</div>"


def resid_hist(resid, w: int = 520, h: int = 280) -> str:
    r = np.asarray(resid, float)
    lo, hi = np.quantile(r, [0.01, 0.99])
    hist, edges = np.histogram(r, bins=38, range=(lo, hi))
    ml, mb, mt, mr = 14, 34, 16, 14
    bw = (w - ml - mr) / len(hist)
    top = hist.max() or 1
    px = lambda v: ml + (v - lo) / (hi - lo) * (w - ml - mr)
    out = [f'<svg viewBox="0 0 {w} {h}" style="width:100%;height:auto;display:block">']
    for i, c in enumerate(hist):
        bh = c / top * (h - mb - mt)
        mid = (edges[i] + edges[i + 1]) / 2
        col = MINT if abs(mid) < (hi - lo) * 0.14 else CEL
        out.append(f'<rect class="hc" x="{ml + i * bw + 1:.1f}" y="{h - mb - bh:.1f}" width="{bw - 2:.1f}" height="{bh:.1f}" rx="3" fill="{col}" fill-opacity=".8" style="animation-delay:{i * 18}ms"/>')
    out.append(f'<line x1="{px(0):.1f}" x2="{px(0):.1f}" y1="{mt}" y2="{h - mb}" stroke="{GOLD}" stroke-width="1.8" stroke-dasharray="5 4"/>')
    for v in np.linspace(lo, hi, 5):
        out.append(f'<text class="ax" x="{px(v):.1f}" y="{h - mb + 16}" text-anchor="middle">{usd(v)}</text>')
    out.append("</svg>")
    return "".join(out)


def mini_tiles(items: list[tuple]) -> str:
    return '<div class="tiles">' + "".join(
        f'<div class="tile" style="--c:{c}"><div class="tile-t">{esc(t)}</div><div class="tile-v">{v}</div><div class="tile-s">{s}</div></div>' for t, v, s, c in items
    ) + "</div>"


# ------------------------------------------------------- appraiser components
def estimate_card(est: float, mae: float, p25: float, med: float, p75: float, hood: str, surface: float) -> str:
    low, high = max(est - mae, 0), est + mae
    lo, hi = min(low, p25) * 0.85, max(high, p75) * 1.08
    pos = lambda v: (v - lo) / (hi - lo) * 100
    scale = "".join(f'<span style="left:{pos(lo + (hi - lo) * i / 4):.0f}%">{usd(lo + (hi - lo) * i / 4)}</span>' for i in range(5))
    body = (
        f'<div class="est"><div class="est-v">{usd(est, short=False)}</div>'
        f'<div class="est-s">Estimated asking price · {surface:.0f} m² in {esc(hood)}</div>'
        f'<div class="est-track"><div class="est-band" style="left:{pos(p25):.1f}%;width:{pos(p75) - pos(p25):.1f}%"></div>'
        f'<div class="est-err" style="left:{pos(low):.1f}%;width:{pos(high) - pos(low):.1f}%"></div>'
        f'<div class="est-med" style="left:{pos(med):.1f}%"></div><div class="est-mark" style="left:{pos(est):.1f}%"></div></div>'
        f'<div class="est-scale">{scale}</div>'
        f'<div class="est-key"><span><i style="background:{CEL}"></i>Likely range {usd(low)} – {usd(high)}</span>'
        f'<span><i style="background:rgba(255,255,255,.3)"></i>Middle half of {esc(short_name(hood, 22))}</span>'
        f'<span><i style="background:{GOLD};width:3px"></i>Barrio median</span></div></div>'
    )
    return card("The appraisal", "From the best-performing model", body, kicker="Estimate")


def gauge(pct: float, w: int = 300, h: int = 176) -> str:
    cx, cy, r = 150, 150, 112
    L = math.pi * r
    pct = min(max(pct, 0.0), 1.0)
    ang = math.pi * (1 - pct)
    mx, my = cx + r * math.cos(ang), cy - r * math.sin(ang)
    d = f"M{cx - r},{cy} A{r},{r} 0 0 1 {cx + r},{cy}"
    u = uid("gg")
    return (
        f'<div class="gauge-w"><svg viewBox="0 0 {w} {h}"><defs><linearGradient id="{u}" x1="0" x2="1"><stop offset="0" stop-color="#3B5BDB"/><stop offset=".4" stop-color="{CEL}"/>'
        f'<stop offset=".72" stop-color="{GOLD}"/><stop offset="1" stop-color="{CORAL}"/></linearGradient></defs>'
        f'<path d="{d}" fill="none" stroke="rgba(255,255,255,.08)" stroke-width="16" stroke-linecap="round"/>'
        f'<path class="g-arc" d="{d}" fill="none" stroke="url(#{u})" stroke-width="16" stroke-linecap="round" style="--L:{L:.1f};stroke-dasharray:{L:.1f};stroke-dashoffset:{L * (1 - pct):.1f}"/>'
        f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="9" fill="#fff" style="filter:drop-shadow(0 0 8px rgba(255,255,255,.8))"/>'
        f'<text x="{cx}" y="{cy - 22}" text-anchor="middle" style="font-family:var(--serif);font-size:38px;font-weight:700;fill:#fff">{ordinal(round(pct * 100))}</text>'
        f'<text x="{cx}" y="{cy - 2}" text-anchor="middle" class="ax-b">PERCENTILE OF LISTINGS</text>'
        f'<text x="{cx - r}" y="{cy + 20}" text-anchor="middle" class="ax">cheapest</text><text x="{cx + r}" y="{cy + 20}" text-anchor="middle" class="ax">priciest</text></svg></div>'
    )


def waterfall(base: float, parts: list[tuple], final: float, w: int = 640, h: int = 310) -> str:
    items = [("Average listing", base, "tot")] + [(k, v, "d") for k, v in parts if abs(v) >= 50] + [("Estimate", final, "fin")]
    run, levels = base, []
    for _, v, kind in items:
        if kind == "d":
            levels.append((run, run + v))
            run += v
        else:
            levels.append((v, v))
    allv = [base, final] + [a for a, _ in levels] + [b for _, b in levels]
    vlo, vhi = min(allv), max(allv)
    span = (vhi - vlo) or max(vhi * 0.1, 1)
    ymin, ymax = vlo - span * 0.7, vhi + span * 0.3
    ml, mr, mt, mb = 12, 12, 34, 46
    py = lambda v: mt + (1 - (v - ymin) / (ymax - ymin)) * (h - mt - mb)
    m = len(items)
    colw = (w - ml - mr) / m
    bw = colw * 0.58
    u = uid("wf")
    out = [f'<svg viewBox="0 0 {w} {h}" style="width:100%;height:auto;display:block;overflow:visible"><defs>'
           f'<linearGradient id="{u}t" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5b6c99"/><stop offset="1" stop-color="#1c2744"/></linearGradient>'
           f'<linearGradient id="{u}f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GOLD}"/><stop offset="1" stop-color="#8a5a00"/></linearGradient>'
           f'<linearGradient id="{u}p" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{MINT}"/><stop offset="1" stop-color="#1b6b60"/></linearGradient>'
           f'<linearGradient id="{u}n" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CORAL}"/><stop offset="1" stop-color="#8a2f23"/></linearGradient></defs>']
    prev_level = None
    for i, ((name, v, kind), (a, b)) in enumerate(zip(items, levels)):
        x = ml + i * colw + (colw - bw) / 2
        if kind == "d":
            top, bot = py(max(a, b)), py(min(a, b))
            fill = f"url(#{u}p)" if v >= 0 else f"url(#{u}n)"
            label, col = (f'{"+" if v >= 0 else "−"}{usd(abs(v))}', MINT if v >= 0 else CORAL)
        else:
            top, bot = py(v), py(ymin)
            fill = f"url(#{u}f)" if kind == "fin" else f"url(#{u}t)"
            label, col = usd(v), "#fff"
        if prev_level is not None:
            out.append(f'<line x1="{x - (colw - bw):.1f}" x2="{x:.1f}" y1="{py(prev_level):.1f}" y2="{py(prev_level):.1f}" stroke="rgba(255,255,255,.28)" stroke-dasharray="3 3"/>')
        out.append(f'<rect class="wf-b" x="{x:.1f}" y="{top:.1f}" width="{bw:.1f}" height="{max(bot - top, 3):.1f}" rx="6" fill="{fill}" style="animation-delay:{i * .13:.2f}s"><title>{esc(name)}: {label}</title></rect>')
        out.append(f'<text class="wf-v" x="{x + bw / 2:.1f}" y="{top - 8:.1f}" text-anchor="middle" style="fill:{col}">{label}</text>')
        out.append(f'<text class="wf-n" x="{x + bw / 2:.1f}" y="{h - 24}" text-anchor="middle">{esc(name)}</text>')
        prev_level = b if kind == "d" else v
    out.append(f'<text class="ax" x="{w - mr}" y="{h - 4}" text-anchor="end">axis starts at {usd(ymin)}</text></svg>')
    return "".join(out)


def simple_bars(rows: list[dict]) -> str:
    vmax = max(r["value"] for r in rows) or 1
    return '<div class="cbs" style="gap:11px">' + "".join(
        f'<div class="cb"><div class="cb-n" style="font-weight:{800 if r.get("highlight") else 600};color:{GOLD if r.get("highlight") else "inherit"}">{esc(short_name(r["name"], 16))}</div>'
        f'<div class="cb-t"><i style="width:{r["value"] / vmax * 100:.0f}%;background:{r["color"]}"></i></div><div class="cb-v">{usd(r["value"])}</div></div>'
        for r in rows
    ) + "</div>"


def size_curve(points: list, current: float, w: int = 640, h: int = 250) -> str:
    xs = np.array([p[0] for p in points], float)
    ys = np.array([p[1] for p in points], float)
    ml, mr, mt, mb = 60, 18, 14, 32
    px = lambda v: ml + (v - xs.min()) / max(xs.max() - xs.min(), 1e-9) * (w - ml - mr)
    top = ys.max() * 1.08
    py = lambda v: h - mb - v / top * (h - mb - mt)
    g = uid("sc")
    pts = " L".join(f"{px(x):.1f},{py(y):.1f}" for x, y in zip(xs, ys))
    out = [f'<svg viewBox="0 0 {w} {h}" style="width:100%;height:auto;display:block;overflow:visible"><defs><linearGradient id="{g}" x1="0" y1="0" x2="0" y2="1">'
           f'<stop offset="0" stop-color="{CEL}" stop-opacity=".4"/><stop offset="1" stop-color="{CEL}" stop-opacity="0"/></linearGradient></defs>']
    for i in range(5):
        v = top * i / 4
        out.append(f'<line x1="{ml}" x2="{w - mr}" y1="{py(v):.1f}" y2="{py(v):.1f}" stroke="rgba(255,255,255,.06)"/>')
        out.append(f'<text class="ax" x="{ml - 8}" y="{py(v) + 3:.1f}" text-anchor="end">{usd(v)}</text>')
    for x in np.linspace(xs.min(), xs.max(), 6):
        out.append(f'<text class="ax" x="{px(x):.1f}" y="{h - mb + 18}" text-anchor="middle">{x:.0f} m²</text>')
    length = float(np.hypot(np.diff([px(x) for x in xs]), np.diff([py(y) for y in ys])).sum()) + 2
    out.append(f'<path d="M{px(xs[0]):.1f},{py(0):.1f} L{pts} L{px(xs[-1]):.1f},{py(0):.1f} Z" fill="url(#{g})" style="animation:fadein 1.2s .4s backwards"/>')
    out.append(f'<path class="rl-l" d="M{pts}" fill="none" stroke="{CEL}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round" style="--len:{length:.0f}"/>')
    cur = float(np.interp(current, xs, ys))
    out.append(f'<line x1="{px(current):.1f}" x2="{px(current):.1f}" y1="{mt}" y2="{h - mb}" stroke="{GOLD}" stroke-dasharray="4 4" opacity=".8"/>')
    step = (w - ml - mr) / max(len(xs) - 1, 1)
    for x_, y_ in zip(xs, ys):
        left = px(x_) > w * 0.7
        out.append(
            f'<g class="sl"><rect x="{px(x_) - step / 2:.1f}" y="{mt}" width="{step:.1f}" height="{h - mb - mt}" fill="transparent"/>'
            f'<line class="sl-l" x1="{px(x_):.1f}" x2="{px(x_):.1f}" y1="{mt}" y2="{h - mb}"/>'
            f'<circle class="sl-d" cx="{px(x_):.1f}" cy="{py(y_):.1f}" r="5" fill="#0A1020" stroke="{CEL}" stroke-width="2.4"/>'
            f'<text class="sl-t" x="{px(x_) - 9 if left else px(x_) + 9:.1f}" y="{mt + 12}" text-anchor="{"end" if left else "start"}">{x_:.0f} m² · {usd(y_)}</text></g>'
        )
    out.append(f'<circle class="sp-d" cx="{px(current):.1f}" cy="{py(cur):.1f}" r="6.5" fill="{GOLD}" stroke="#fff" stroke-width="2"/></svg>')
    return "".join(out)


# ------------------------------------------------------------------ chat
def chat_html(messages: list[tuple[str, str]], n_rows: int, n_hoods: int) -> str:
    head = (f'<div style="display:flex;gap:12px;align-items:center;padding:4px 0 12px"><div class="ap-orb"></div><div>'
            f'<div style="font-family:var(--serif);font-weight:700;font-size:1.05rem">Ask the data</div>'
            f'<div style="font-family:var(--mono);font-size:.58rem;letter-spacing:.1em;color:var(--mut)">{n_rows:,} LISTINGS · {n_hoods} BARRIOS</div></div></div>')
    body = "".join(f'<div class="msg q">{esc(q)}</div><div class="msg a">{a}</div>' for q, a in messages)
    return flat(f'<div class="ap">{head}{body}</div>')
