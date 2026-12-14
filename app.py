"""
Baires - Buenos Aires real estate atlas
Run with:  streamlit run app.py
"""
import io
from pathlib import Path

import pandas as pd
import streamlit as st

import insights
import ui
import views
from pipeline import TARGET, build_dataset, find_csvs, train_models

DATA_DIR = Path(__file__).parent / "data"
NAV = ["◈  Atlas", "▦  Barrios", "◔  Market", "⚗  Lab", "◎  Appraiser"]

st.set_page_config(page_title="Baires · Real estate atlas", page_icon="🌞",
                   layout="wide", initial_sidebar_state="expanded")
st.markdown(f"<style>{ui.CSS}</style>", unsafe_allow_html=True)


# --------------------------------------------------------------------------
# Data + model (cached so the heavy work happens once)
# --------------------------------------------------------------------------
@st.cache_resource(show_spinner="Reading and cleaning the data...")
def load_from_folder(folder: str) -> dict:
    return build_dataset([pd.read_csv(p) for p in find_csvs(folder)])


@st.cache_resource(show_spinner="Reading and cleaning the data...")
def load_from_uploads(blobs: tuple) -> dict:
    return build_dataset([pd.read_csv(io.BytesIO(b)) for b in blobs])


@st.cache_resource(show_spinner="Training the price models (about a minute the first time)...")
def get_models(_df: pd.DataFrame, token: tuple) -> dict:
    return train_models(_df)


def models_for(full: pd.DataFrame) -> dict:
    return get_models(full, (len(full), round(float(full[TARGET].sum()))))


def get_data() -> dict:
    if find_csvs(str(DATA_DIR)):
        return load_from_folder(str(DATA_DIR))
    st.markdown(ui.brand(), unsafe_allow_html=True)
    st.markdown(ui.page(ui.card("No data found",
                                "Put your buenos-aires-real-estate-*.csv files in the data folder next to app.py, or upload them below.",
                                '<div style="height:4px"></div>', kicker="Getting started")), unsafe_allow_html=True)
    uploads = st.file_uploader("Upload the CSV files", type="csv", accept_multiple_files=True)
    if not uploads:
        st.stop()
    return load_from_uploads(tuple(u.getvalue() for u in uploads))


# --------------------------------------------------------------------------
# Sidebar: navigation, filters, "Ask the data"
# --------------------------------------------------------------------------
def _ask(idx=None):
    """Callback for the question buttons and the text box (runs before the rerun)."""
    df, data = st.session_state["_ctx"]
    if idx is None:
        text = st.session_state.get("askbox", "").strip()
        if not text:
            return
        q, idx = text, insights.route(text)
        idx = -1 if idx is None else idx
    else:
        q = insights.QUESTIONS[idx]
    st.session_state["note"] = (q, insights.answer(idx, df, data, lambda: models_for(data["real_estate"])))


def _clear_note():
    st.session_state.pop("note", None)


def sidebar(full: pd.DataFrame) -> tuple:
    with st.sidebar:
        st.markdown(ui.brand(), unsafe_allow_html=True)
        choice = st.radio("Navigate", NAV, key="nav", label_visibility="collapsed")
        page = choice.split()[-1]

        st.markdown(ui.side_h("FILTERS"), unsafe_allow_html=True)
        off = page in ("Lab", "Appraiser")
        prov = st.selectbox("Province", ["All", *sorted(full["province"].unique())], key="f_prov",
                            format_func=lambda x: ui.short_name(x, 26), disabled=off)
        ptype = st.selectbox("Property type", ["All", *sorted(full["property_type"].unique())], key="f_type", disabled=off)
        tier = st.selectbox("Price tier", ["All", *views.TIERS], key="f_tier", disabled=off)
        if off:
            st.caption("Filters apply to Atlas, Barrios and Market.")
    return page, prov, ptype, tier


def ask_panel(df: pd.DataFrame, data: dict):
    st.session_state["_ctx"] = (df, data)
    with st.sidebar:
        st.markdown(ui.side_h("ASK THE DATA"), unsafe_allow_html=True)
        with st.container(key="askside"):
            for i, q in enumerate(insights.QUESTIONS):
                st.button(q, key=f"q{i}", on_click=_ask, args=(i,), use_container_width=True)
            with st.form("askform", clear_on_submit=True, border=False):
                st.text_input("Ask", key="askbox", placeholder="Ask about prices, barrios, the model...",
                              label_visibility="collapsed")
                st.form_submit_button("Ask", on_click=_ask, use_container_width=True)
            if "note" in st.session_state:
                st.button("Clear answer", key="clear_note", on_click=_clear_note, use_container_width=True)
        st.markdown('<div class="fine">Answers are calculated from your listings.<br>Nothing leaves this app.</div>', unsafe_allow_html=True)


def apply_filters(full: pd.DataFrame, ctx: dict, prov: str, ptype: str, tier: str) -> pd.DataFrame:
    df = full
    if prov != "All":
        df = df[df["province"] == prov]
    if ptype != "All":
        df = df[df["property_type"] == ptype]
    if tier != "All":
        df = views.add_tiers(df, ctx)
        df = df[df["tier"] == tier]
    return df


# --------------------------------------------------------------------------
# Page-specific controls
# --------------------------------------------------------------------------
def barrio_controls(df: pd.DataFrame) -> tuple:
    stats = views.hood_stats(df)
    big = views._busy(stats).sort_values("ppsqm")
    names = sorted(stats.index)
    with st.container(border=True, key="console"):
        c1, c2, c3 = st.columns([1, 1, 1])
        a = c1.selectbox("Barrio A", names, index=names.index(big.index[-1]), key="bar_a")
        b = c2.selectbox("Barrio B", names, index=names.index(big.index[0]), key="bar_b")
        k = c3.selectbox("Rank barrios by", views.RANK_KEYS, key="bar_k")
    return a, b, k


def appraiser_controls(apts: pd.DataFrame) -> tuple:
    info = apts.groupby("neighborhood").agg(
        province=("province", lambda s: s.value_counts().index[0]),
        lat=("lat", "median"), lon=("lon", "median"), n=("province", "size"),
    )
    with st.container(border=True, key="console"):
        c1, c2, c3 = st.columns([1.2, 1.6, 1])
        hoods = sorted(info.index)
        hood = c1.selectbox("Barrio", hoods, index=hoods.index(info["n"].idxmax()))
        size = apts["surface_covered_in_m2"]
        surface = c2.slider("Surface covered (m²)", int(size.min()), int(size.max()), int(size.median()))
        ptype = c3.selectbox("Property type", sorted(apts["property_type"].unique()))
        row = info.loc[hood]
        with st.expander("Location details (filled in automatically)"):
            d1, d2, d3 = st.columns(3)
            province = d1.text_input("Province", row["province"], key=f"prov_{hood}")
            lat = d2.number_input("Latitude", value=float(row["lat"]), format="%.5f", key=f"lat_{hood}")
            lon = d3.number_input("Longitude", value=float(row["lon"]), format="%.5f", key=f"lon_{hood}")
    return hood, float(surface), ptype, province, lat, lon


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------
def main():
    data = get_data()
    full = data["real_estate"]
    ctx = views.prepare(full)
    page, prov, ptype, tier = sidebar(full)
    df = apply_filters(full, ctx, prov, ptype, tier) if page not in ("Lab", "Appraiser") else full
    if len(df):
        ask_panel(df, data)

    if "note" in st.session_state:
        st.markdown(ui.note_card(*st.session_state["note"]), unsafe_allow_html=True)

    if df.empty:
        st.markdown(ui.empty_state("No listings match these filters. Try widening them."), unsafe_allow_html=True)
    elif page == "Atlas":
        st.markdown(views.atlas(df, full, ctx), unsafe_allow_html=True)
    elif page == "Barrios":
        a, b, k = barrio_controls(df)
        st.markdown(views.barrios(df, ctx, a, b, k), unsafe_allow_html=True)
    elif page == "Market":
        st.markdown(views.market(df, full, ctx), unsafe_allow_html=True)
    elif page == "Lab":
        st.markdown(views.lab(models_for(full)), unsafe_allow_html=True)
    else:  # Appraiser
        res = models_for(full)
        apts = full[full["property_type"].str.contains("apartment")]
        hood, surface, pt, province, lat, lon = appraiser_controls(apts)
        st.markdown(views.appraiser(res, apts, ctx, hood, surface, pt, province, lat, lon), unsafe_allow_html=True)


main()
