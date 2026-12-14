"""
Builds the HTML for each page from the data. No Streamlit in here.
Pages: Atlas, Barrios, Market, Lab, Appraiser.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import ui
from pipeline import TARGET, predict_price

SIZE = "surface_covered_in_m2"
PPM = "price_per_sqm"
TIERS = list(ui.TIER_COLORS)
RANK_KEYS = ["Price per m²", "Median price", "Listings", "Typical size"]


# ------------------------------------------------------------------ helpers
def prepare(full: pd.DataFrame) -> dict:
    """Numbers that stay fixed while the user plays with the filters."""
    order = full["province"].value_counts().index.tolist()
    lo, hi = full[PPM].quantile([0.05, 0.95])
    return {
        "colors": {p: ui.PROV_COLORS[i % len(ui.PROV_COLORS)] for i, p in enumerate(order)},
        "tier_cuts": full[TARGET].quantile([0.25, 0.5, 0.75]).tolist(),
        "size_cuts": full[SIZE].quantile([1 / 3, 2 / 3]).tolist(),
        "city_ppm": float(full[PPM].median()),
        "ppm_lo": float(lo), "ppm_hi": float(hi),
    }


def heat_t(ctx: dict, v: float) -> float:
    return min(max((v - ctx["ppm_lo"]) / max(ctx["ppm_hi"] - ctx["ppm_lo"], 1e-9), 0), 1)


def add_tiers(df: pd.DataFrame, ctx: dict) -> pd.DataFrame:
    df = df.copy()
    df["tier"] = pd.cut(df[TARGET], bins=[-np.inf, *ctx["tier_cuts"], np.inf], labels=TIERS)
    return df


def hood_stats(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby("neighborhood")
    return pd.DataFrame({
        "n": g.size(), "price": g[TARGET].median(), "ppsqm": g[PPM].median(), "size": g[SIZE].median(),
        "lat": g["lat"].median(), "lon": g["lon"].median(),
        "province": g["province"].agg(lambda s: s.value_counts().index[0]),
    })


def _busy(stats: pd.DataFrame, min_n: int = 10, floor: int = 5) -> pd.DataFrame:
    big = stats[stats["n"] >= min_n]
    return big if len(big) >= floor else stats


# -------------------------------------------------------------------- atlas
def atlas(df: pd.DataFrame, full: pd.DataFrame, ctx: dict) -> str:
    n = len(df)
    stats = hood_stats(df)
    big = _busy(stats).sort_values("ppsqm")
    top, cheap = big.iloc[-1], big.iloc[0]
    ppm, price = df[PPM].median(), df[TARGET].median()
    ratio = top["ppsqm"] / ppm

    headline = (f"The typical home asks <em>{ui.usd(price)}</em>. In <em>{ui.esc(big.index[-1])}</em> "
                f"every m² costs <em>{ratio:.1f}×</em> the city median.")
    sub = (f"Price per m² runs from {ui.usd(cheap['ppsqm'])} in {ui.esc(big.index[0])} to {ui.usd(top['ppsqm'])} in "
           f"{ui.esc(big.index[-1])}. Hover the map, the skyline and the charts to explore.")
    hero = ui.hero(f"Buenos Aires · {n:,} listings · {len(stats)} barrios", headline, sub)

    busy = stats.sort_values("n", ascending=False).head(18)
    tick = ui.ticker([{"name": k, "ppsqm": r["ppsqm"], "delta": r["ppsqm"] / ppm - 1} for k, r in busy.iterrows()])

    svg, lo, hi = ui.city_map(df, stats)
    map_card = ui.card("The city, listing by listing",
                       "Glowing circles are barrios (bigger = more listings). Pulsing rings mark the five priciest.",
                       f'<div class="mapw">{svg}</div>' + ui.gradient_legend(lo, hi),
                       right=f"<b>{ui.usd(ppm)}</b><span>median per m²</span>", kicker="01 · Atlas")

    q1, q3 = df[TARGET].quantile([0.25, 0.75])
    s1, s3 = df[SIZE].quantile([0.25, 0.75])
    tiles = [
        ui.stat("Median price", ui.usd(price), f"Middle half: {ui.usd(q1)} – {ui.usd(q3)}",
                ui.spark(ui.density(df[TARGET]), color=ui.CEL, scrub=tuple(df[TARGET].quantile([0.01, 0.99])))),
        ui.stat("Price per m²", ui.usd(ppm), ui.delta_html(ppm / ctx["city_ppm"] - 1, "vs all listings")
                if abs(ppm / ctx["city_ppm"] - 1) >= 0.005 else "Median of all listings",
                ui.spark(ui.density(df[PPM]), color=ui.GOLD, scrub=tuple(df[PPM].quantile([0.01, 0.99])))),
        ui.stat("Typical size", f"{df[SIZE].median():.0f} m²", f"Middle half: {s1:.0f} – {s3:.0f} m²",
                ui.spark(ui.density(df[SIZE]), color=ui.MINT)),
    ]
    busiest = stats["n"].idxmax()
    hl = ui.card("", "", ui.highlights([
        {"icon": "▲", "color": ui.CORAL, "kicker": "Priciest barrio", "name": big.index[-1],
         "value": f"{ui.usd(top['ppsqm'])}/m²", "sub": f"{int(top['n']):,} listings"},
        {"icon": "▼", "color": ui.MINT, "kicker": "Best value", "name": big.index[0],
         "value": f"{ui.usd(cheap['ppsqm'])}/m²", "sub": f"{int(cheap['n']):,} listings"},
        {"icon": "●", "color": ui.CEL, "kicker": "Busiest barrio", "name": busiest,
         "value": f"{int(stats.loc[busiest, 'n']):,}", "sub": f"{stats.loc[busiest, 'n'] / n:.0%} of listings"},
    ]), style="padding:10px 18px")

    sky = ui.card("The skyline of prices",
                  "Every building is a barrio. Height = median price per m², sorted from cheapest to priciest. Only the busiest barrios are shown.",
                  ui.skyline(stats), right=f"<b>{min(len(stats), 15)}</b><span>barrios</span>", kicker="02 · Skyline")

    lo_p, hi_p = df[TARGET].quantile([0.01, 0.99])
    rows = []
    for name in stats.sort_values("n", ascending=False).head(8).index:
        sub_df = df[df["neighborhood"] == name]
        rows.append({"name": name, "med": float(sub_df[TARGET].median()), "t": heat_t(ctx, stats.loc[name, "ppsqm"]),
                     "curve": ui.density(sub_df[TARGET], rng=(lo_p, hi_p)), "ppsqm": stats.loc[name, "ppsqm"]})
    rows.sort(key=lambda r: r["med"])
    ridge = ui.card("How prices are spread",
                    "Price distribution of the 8 busiest barrios. The white tick is the median. Hover a ridge to isolate it.",
                    ui.ridgeline(rows, float(lo_p), float(hi_p)), kicker="03 · Distributions")
    hg = ui.card("Size meets price",
                 "Hotter squares hold more listings. The white line is the median price at each size.",
                 ui.heat2d(df[SIZE], df[TARGET], xlab="Surface (m²)", ylab="Asking price", medline=True), kicker="04 · Density")

    return ui.page(hero, tick, ui.grid(map_card, ui.stack(*tiles, hl), cols="1.75fr 1fr"), sky, ui.grid(ridge, hg))


# ------------------------------------------------------------------ barrios
def barrios(df: pd.DataFrame, ctx: dict, a: str, b: str, rank_key: str) -> str:
    stats = hood_stats(df)
    if a not in stats.index or b not in stats.index:
        return ui.empty_state("Pick two barrios that exist in the current filters.")
    sa, sb = stats.loc[a], stats.loc[b]
    lo, hi = df[TARGET].quantile([0.01, 0.99])
    ca = ui.density(df[df["neighborhood"] == a][TARGET], rng=(lo, hi))
    cb = ui.density(df[df["neighborhood"] == b][TARGET], rng=(lo, hi))

    def row(label, va, vb, fmt):
        m = max(va, vb) or 1
        return {"label": label, "a_txt": fmt(va), "b_txt": fmt(vb), "a_frac": va / m, "b_frac": vb / m,
                "win": "a" if va > vb else ("b" if vb > va else "")}

    bf = ui.butterfly([
        row("Median price", sa["price"], sb["price"], ui.usd),
        row("Price per m²", sa["ppsqm"], sb["ppsqm"], lambda v: ui.usd(v) + "/m²"),
        row("Typical size", sa["size"], sb["size"], lambda v: f"{v:.0f} m²"),
        row("Listings", sa["n"], sb["n"], lambda v: f"{int(v):,}"),
    ])
    hi_n, lo_n = (a, b) if sa["ppsqm"] >= sb["ppsqm"] else (b, a)
    hi_s, lo_s = (sa, sb) if sa["ppsqm"] >= sb["ppsqm"] else (sb, sa)
    verdict = (f'<div class="verdict"><b>{ui.esc(hi_n)}</b> is <b>{hi_s["ppsqm"] / lo_s["ppsqm"] - 1:.0%}</b> pricier per m² than '
               f'<b>{ui.esc(lo_n)}</b>. A typical home is {sa["size"]:.0f} m² in {ui.esc(a)} against {sb["size"]:.0f} m² in {ui.esc(b)}, '
               f'and there are {int(sa["n"]):,} listings against {int(sb["n"]):,}.</div>')
    who = (f'<div class="who"><div><i style="background:{ui.CEL}"></i>{ui.esc(a)}</div><div class="vs">vs</div>'
           f'<div style="flex-direction:row-reverse">{ui.esc(b)}<i style="background:{ui.GOLD}"></i></div></div>')
    h2h = ui.card("Head to head", "Same price scale for both barrios. Dashed lines mark each median.",
                  who + '<div class="two">' + ui.overlay_curves(ca, cb, float(lo), float(hi), float(sa["price"]), float(sb["price"])) + bf + '</div>' + verdict,
                  kicker="Compare")

    col = {"Price per m²": "ppsqm", "Median price": "price", "Listings": "n", "Typical size": "size"}[rank_key]
    pool = _busy(stats, 5, 8).sort_values(col, ascending=False).head(15)
    vmax = pool[col].max() or 1
    fmt = {"ppsqm": lambda v: ui.usd(v) + "/m²", "price": ui.usd, "n": lambda v: f"{int(v):,}", "size": lambda v: f"{v:.0f} m²"}[col]
    rows = [{"name": k, "province": r["province"], "color": ui.heat(heat_t(ctx, r["ppsqm"])), "frac": r[col] / vmax,
             "value": fmt(r[col]), "n": int(r["n"]), "size": r["size"]} for k, r in pool.iterrows()]
    rank = ui.card(f"Barrios ranked by {rank_key.lower()}", "Bar colour always shows price per m²: blue is cool, coral is hot.",
                   ui.rank_rows(rows), kicker="Leaderboard")
    return ui.page(h2h, rank)


# ------------------------------------------------------------------- market
def market(df: pd.DataFrame, full: pd.DataFrame, ctx: dict) -> str:
    d = add_tiers(df, ctx)
    hg = ui.card("Does size buy a discount?",
                 "Each square counts listings by size and price per m². If the white line slopes down, bigger homes cost less per m².",
                 ui.heat2d(d[SIZE], d[PPM], w=700, h=380, bins=(15, 11), xlab="Surface (m²)", ylab="Price per m²", medline=True),
                 kicker="01 · Size effect")

    counts = d["province"].value_counts()
    top = counts.head(5).index
    rows = []
    for p in top:
        rows.append({"name": p, "color": ctx["colors"].get(p, "#94A3B8"), "share": counts[p] / len(d), "n": int(counts[p])})
    rest = counts[~counts.index.isin(top)].sum()
    if rest:
        rows.append({"name": "Other", "color": "#64748b", "share": rest / len(d), "n": int(rest)})
    pm = d.groupby("province")[PPM].median()
    facts = ui.mini_tiles([("Priciest", ui.short_name(pm.idxmax(), 14), ui.usd(pm.max()) + "/m²", ui.CORAL),
                           ("Most listings", ui.short_name(counts.idxmax(), 14), f"{counts.max():,}", ui.CEL),
                           ("Best value", ui.short_name(pm.idxmin(), 14), ui.usd(pm.min()) + "/m²", ui.MINT)])
    donut = ui.card("Where the listings are", "Share of listings by province", ui.donut(rows, f"{len(d):,}", "listings") + '<div style="height:18px"></div>' + facts, kicker="02 · Provinces")

    edges = d[SIZE].quantile([0, .2, .4, .6, .8, 1]).to_numpy()
    d["band"] = pd.cut(d[SIZE], bins=np.unique(edges), include_lowest=True)
    med = d.groupby("band", observed=True)[PPM].median()
    vmax = med.max() or 1
    cols = [{"label": f"{iv.left:.0f}–{iv.right:.0f} m²", "value": ui.usd(v), "frac": v / vmax,
             "color": ui.heat(heat_t(ctx, v))} for iv, v in med.items()]
    size_card = ui.card("Price per m² by size band", "Median price per m² in five equal-sized groups of listings", ui.columns(cols), kicker="03 · Bands")

    mix_rows = []
    for p in counts.head(6).index:
        sub = d[d["province"] == p]
        mix = sub["tier"].value_counts(normalize=True).reindex(TIERS).fillna(0)
        mix_rows.append({"name": p, "n": len(sub), "mix": mix.to_dict()})
    tier = ui.card("Price tier mix", "How each province splits across the four price tiers (quartiles of all asking prices)",
                   ui.tier_mix(mix_rows), kicker="04 · Tiers")
    return ui.page(ui.grid(hg, donut, cols="1.55fr 1fr"), ui.grid(size_card, tier))


# ---------------------------------------------------------------------- lab
def lab(res: dict) -> str:
    m, best = res["metrics"], res["best_name"]
    base, b = m.loc["Baseline", "Test RMSE"], m.loc[best]
    tiles = ui.grid(
        ui.stat("Test R²", f"{b['Test R2']:.2f}", f"Train R² {b['Train R2']:.2f}"),
        ui.stat("Test RMSE", ui.usd(b["Test RMSE"]), f"Guessing the mean: {ui.usd(base)}"),
        ui.stat("Test MAE", ui.usd(b["Test MAE"]), "Typical miss on unseen homes"),
        ui.stat("Beats baseline by", f"{1 - b['Test RMSE'] / base:.0%}", "Lower RMSE than the average price"),
        ui.stat("Trained on", f"{res['n_rows']:,}", "apartments · 80/20 split"),
        cols="repeat(5,1fr)", gap=14,
    )
    y = res["y_test"].to_numpy()
    pred = res["models"][best].predict(res["X_test"])
    resid = y - pred

    pva = ui.card("Prediction vs reality", f"{best} on unseen listings. Squares on the dashed line are perfect predictions.",
                  ui.heat2d(y, np.maximum(pred, 0), bins=(14, 12), xfmt=ui.usd, yfmt=ui.usd, xlab="Actual price", ylab="Predicted", diag=True),
                  kicker="01 · Accuracy")

    q = pd.qcut(pd.Series(pred), 10, labels=False, duplicates="drop")
    rows = []
    for k in sorted(q.unique()):
        sel = (q == k).to_numpy()
        rows.append({"label": f"{ui.usd(pred[sel].min())}–{ui.usd(pred[sel].max())}", "pred": pred[sel].mean(), "act": y[sel].mean()})
    calib = ui.card("Calibration by price decile", "Sorted into ten groups by predicted price: does the model's average match reality?",
                    ui.calibration(rows), kicker="02 · Calibration")

    gap = abs(b["Train R2"] - b["Test R2"])
    check = ui.mini_tiles([("Train R²", f"{b['Train R2']:.2f}", "data it learned from", ui.VIO),
                           ("Test R²", f"{b['Test R2']:.2f}", "unseen data", ui.MINT),
                           ("Overfitting", "Low" if gap < 0.05 else "Some", f"gap of {gap:.2f}", ui.GOLD if gap >= 0.05 else ui.CEL)])
    race = ui.card("Model race", "Test-set RMSE (shorter is better)", ui.compare_bars(m, best) + '<div style="height:26px"></div>' + check, kicker="03 · Models")
    drivers = ui.card("What drives the price", f"Lasso coefficients, in dollars per standard deviation. Kept {(res['coefs'] != 0).sum()} of {len(res['coefs'])} features.",
                      ui.drivers(res["coefs"]), kicker="04 · Drivers")
    stats = ui.mini_tiles([("Mean residual", ui.usd(resid.mean()), "average over/under", ui.MINT),
                           ("Std of residuals", ui.usd(resid.std()), "typical spread", ui.CEL),
                           ("Worst miss", ui.usd(np.abs(resid).max()), "single listing", ui.CORAL)])
    resid_card = ui.card("Residuals", "Actual minus predicted. A tall green bar at zero means errors are balanced.",
                         ui.resid_hist(resid) + stats, kicker="05 · Errors")
    return ui.page(tiles, ui.grid(pva, calib, cols="1.15fr 1fr"), ui.grid(race, drivers, resid_card, cols="1fr 1.1fr 1.1fr"))


# ---------------------------------------------------------------- appraiser
def appraiser(res: dict, apts: pd.DataFrame, ctx: dict, hood: str, surface: float, ptype: str,
              province: str, lat: float, lon: float) -> str:
    best = res["best_name"]
    model = res["models"][best]
    if not hasattr(model, "contributions"):
        model = res["models"]["RidgeCV"]
    mae = float(res["metrics"].loc[best, "Test MAE"])
    row = pd.DataFrame([{"surface_covered_in_m2": surface, "lat": lat, "lon": lon, "neighborhood": hood,
                         "province": province, "property_type": ptype}])
    est = max(float(model.predict(row)[0]), 0.0)
    sub = apts[apts["neighborhood"] == hood]
    p25, med, p75 = sub[TARGET].quantile([0.25, 0.5, 0.75]) if len(sub) else (est * .8, est, est * 1.2)
    hood_ppm = sub[PPM].median() if len(sub) else est / max(surface, 1)
    est_ppm = est / max(surface, 1)
    pct = float((apts[TARGET] < est).mean())

    hero = ui.grid(
        ui.estimate_card(est, mae, p25, med, p75, hood, surface),
        ui.card("Where it sits", "Rank of this estimate among all apartment listings", ui.gauge(pct), kicker="Percentile"),
        cols="1.7fr 1fr",
    )
    minis = ui.grid(
        ui.stat("Estimated per m²", ui.usd(est_ppm), ui.delta_html(est_ppm / hood_ppm - 1, "vs this barrio") if hood_ppm else ""),
        ui.stat("Barrio median", ui.usd(med), f"{len(sub):,} apartment listings"),
        ui.stat("Barrio price / m²", ui.usd(hood_ppm), "median of listings"),
        ui.stat("Typical model miss", "± " + ui.usd(mae), f"{best} on unseen homes"),
        cols="repeat(4,1fr)", gap=14,
    )

    base, groups = model.contributions(row)
    wf = ui.card("Where the number comes from",
                 "Start at the average listing, then see how size, barrio and location push the price up or down.",
                 ui.waterfall(base, list(groups.items()), est), kicker="Breakdown")

    hs = apts.groupby("neighborhood").agg(n=(TARGET, "size"), ppsqm=(PPM, "median"))
    hs = hs[hs["n"] >= 5] if (hs["n"] >= 5).sum() >= 6 else hs
    hs = hs.sort_values("ppsqm")
    if hood in hs.index:
        pos = list(hs.index).index(hood)
        near = hs.iloc[max(0, min(pos - 3, len(hs) - 7)): max(0, min(pos - 3, len(hs) - 7)) + 7]
    else:
        near = hs.head(7)
    vals = near["ppsqm"] * surface
    cols = [{"label": ui.esc(ui.short_name(k, 12)), "value": ui.usd(val), "frac": val / vals.max(),
             "color": ui.GOLD if k == hood else "#4b5a82"} for k, val in vals.items()]
    around = ui.card(f"The same {surface:.0f} m² elsewhere", "Typical price in similar barrios, at each barrio's median price per m². Gold is your selection.",
                     ui.columns(cols), kicker="Neighbours")

    lo_s, hi_s = max(float(apts[SIZE].min()), 20.0), min(float(apts[SIZE].max()), 220.0)
    pts = [(s_, max(predict_price(model, s_, hood, province, ptype, lat, lon), 0.0)) for s_ in np.linspace(lo_s, hi_s, 26)]
    curve = ui.card(f"Price vs size in {ui.esc(hood)}", "Model estimate as the home gets bigger. Hover the line. The gold dot is your selection.",
                    ui.size_curve(pts, float(np.clip(surface, lo_s, hi_s))), kicker="Sensitivity")
    return ui.page(hero, minis, ui.grid(wf, curve, cols="1.15fr 1fr"), around)
