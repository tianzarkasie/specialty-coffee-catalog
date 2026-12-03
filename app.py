import os
import math
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from algorithms import (
    fuzzy_search,
    merge_sort,
    build_origin_tree,
    count_tree_leaves_recursive,
    find_similar_flavor_chain,
    build_rating_bst,
)

# ==============================================================================
# KONFIGURASI HALAMAN & EDITORIAL COFFEE SHOP THEME
# ==============================================================================
st.set_page_config(
    page_title="Koffee Craft — Specialty Coffee Catalog",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
    color: #2C2420;
}
.stApp {
    background-color: #FAF8F5;
}
h1, h2, h3, .hero-title, .section-heading {
    font-family: 'Playfair Display', serif !important;
    color: #1F1612;
    letter-spacing: -0.3px;
}

/* Sidebar Styling */
[data-testid="stSidebar"] {
    background-color: #1C1410;
    color: #F5EFE6;
}
[data-testid="stSidebar"] * {
    color: #F5EFE6;
}
[data-testid="stSidebar"] .stButton > button {
    background-color: #6F4E37;
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
}
[data-testid="stSidebar"] .stButton > button:hover {
    background-color: #8B6246;
}

/* Hero Banner (Inspired by Koffee & Khadyo) */
.hero-banner {
    background: linear-gradient(95deg, rgba(20, 14, 11, 0.92) 45%, rgba(20, 14, 11, 0.45) 100%),
                url('https://images.unsplash.com/photo-1447933601403-0c6688de566e?auto=format&fit=crop&w=1400&q=80');
    background-size: cover;
    background-position: center;
    border-radius: 16px;
    padding: 46px 42px;
    margin-bottom: 24px;
    color: #FFFFFF;
}
.hero-kicker {
    font-size: 0.78rem;
    text-transform: uppercase;
    letter-spacing: 2px;
    color: #D4A373;
    font-weight: 600;
    margin-bottom: 8px;
}
.hero-title {
    font-size: 2.5rem;
    line-height: 1.15;
    color: #FFFFFF !important;
    margin: 0 0 12px 0;
}
.hero-sub {
    font-size: 0.98rem;
    color: #E6DDD3;
    max-width: 620px;
    line-height: 1.6;
    margin: 0;
}

/* KPI Metric Cards */
.kpi-box {
    background: #FFFFFF;
    border: 1px solid #EAE2D7;
    border-radius: 12px;
    padding: 18px 20px;
    box-shadow: 0 2px 10px rgba(31, 22, 18, 0.03);
}
.kpi-label {
    font-size: 0.78rem;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    color: #8C7A6B;
    margin-bottom: 6px;
}
.kpi-value {
    font-family: 'Playfair Display', serif;
    font-size: 1.75rem;
    font-weight: 700;
    color: #1F1612;
}

/* Product Coffee Card (Inspired by Kaffee Akademie) */
.coffee-card {
    background: #FFFFFF;
    border: 1px solid #EAE2D7;
    border-radius: 14px;
    overflow: hidden;
    margin-bottom: 10px;
    box-shadow: 0 4px 14px rgba(31, 22, 18, 0.05);
}
.coffee-img-wrap {
    position: relative;
    height: 155px;
    width: 100%;
    overflow: hidden;
}
.coffee-img-wrap img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
}
.rating-chip {
    position: absolute;
    top: 10px;
    right: 10px;
    background: rgba(28, 20, 16, 0.88);
    color: #F5EFE6;
    padding: 4px 10px;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
}
.match-chip {
    position: absolute;
    top: 10px;
    left: 10px;
    background: #2E7D32;
    color: #FFFFFF;
    padding: 4px 10px;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 600;
}
.coffee-body {
    padding: 14px 16px 16px 16px;
}
.coffee-roast {
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: #9C6644;
    font-weight: 600;
    margin-bottom: 4px;
}
.coffee-name {
    font-family: 'Playfair Display', serif;
    font-size: 1.08rem;
    font-weight: 700;
    color: #1F1612;
    line-height: 1.3;
    min-height: 44px;
    margin-bottom: 4px;
}
.coffee-roaster {
    font-size: 0.82rem;
    color: #7F6D5F;
    margin-bottom: 10px;
}
.coffee-meta-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: 8px;
    border-top: 1px solid #F0E9E0;
    margin-bottom: 8px;
}
.coffee-price {
    font-size: 1rem;
    font-weight: 700;
    color: #3E2723;
}
.coffee-serving {
    font-size: 0.75rem;
    color: #6F4E37;
    background: #F5EFE6;
    padding: 2px 8px;
    border-radius: 6px;
}
.coffee-desc {
    font-size: 0.81rem;
    color: #5C524B;
    line-height: 1.45;
    min-height: 54px;
    margin-bottom: 8px;
}
.coffee-tags {
    font-size: 0.75rem;
    color: #8C7A6B;
}

/* Algorithm Inspector Bar */
.inspector-bar {
    background: #F4EFEA;
    border-left: 4px solid #6F4E37;
    border-radius: 8px;
    padding: 12px 16px;
    margin: 10px 0 18px 0;
    font-size: 0.86rem;
    color: #3E2723;
}

/* Clean Main Buttons */
.stButton > button {
    border-radius: 8px;
    font-size: 0.82rem;
    font-weight: 600;
    border: 1px solid #DDD2C5;
    background-color: #FFFFFF;
    color: #3E2723;
}
.stButton > button:hover {
    border-color: #6F4E37;
    color: #6F4E37;
}
</style>
""",
    unsafe_allow_html=True,
)

# ==============================================================================
# GAMBAR BIJI KOPI PER TINGKAT ROAST (UNSPLASH HIGH-RES)
# ==============================================================================
ROAST_IMAGES = {
    "Light": [
        "https://images.unsplash.com/photo-1514432324607-a09d9b4aefdd?auto=format&fit=crop&w=700&q=80",
        "https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?auto=format&fit=crop&w=700&q=80",
    ],
    "Medium-Light": [
        "https://images.unsplash.com/photo-1559056199-641a0ac8b55e?auto=format&fit=crop&w=700&q=80",
        "https://images.unsplash.com/photo-1509042239860-f550ce710b93?auto=format&fit=crop&w=700&q=80",
        "https://images.unsplash.com/photo-1442512595331-e89e73853f31?auto=format&fit=crop&w=700&q=80",
    ],
    "Medium": [
        "https://images.unsplash.com/photo-1511920170033-f8396924c348?auto=format&fit=crop&w=700&q=80",
        "https://images.unsplash.com/photo-1501339847302-ac426a4a7cbb?auto=format&fit=crop&w=700&q=80",
    ],
    "Medium-Dark": [
        "https://images.unsplash.com/photo-1510591509098-f4fdc6d0ff04?auto=format&fit=crop&w=700&q=80",
        "https://images.unsplash.com/photo-1517701604599-bb29b565090c?auto=format&fit=crop&w=700&q=80",
    ],
    "Dark": [
        "https://images.unsplash.com/photo-1521302080334-4bebac2763a6?auto=format&fit=crop&w=700&q=80",
    ],
}


def get_coffee_image(roast: str, coffee_id: int) -> str:
    imgs = ROAST_IMAGES.get(roast, ROAST_IMAGES["Medium-Light"])
    return imgs[int(coffee_id) % len(imgs)]


# ==============================================================================
# LOAD DATA & BUILD BST (CACHED)
# ==============================================================================
LOCAL_CSV_PATH = "data/processed/coffees_clean_full.csv"
GITHUB_RAW_URL = (
    "https://raw.githubusercontent.com/tianzarkasie/"
    "specialty-coffee-catalog/main/data/processed/coffees_clean_full.csv"
)


@st.cache_data
def load_data():
    if os.path.exists(LOCAL_CSV_PATH):
        df = pd.read_csv(LOCAL_CSV_PATH)
    else:
        df = pd.read_csv(GITHUB_RAW_URL)
    records = df.to_dict(orient="records")
    by_id = {int(r["coffee_id"]): r for r in records}
    return df, records, by_id


@st.cache_resource
def get_rating_bst(records):
    return build_rating_bst(records)


df, records, coffee_by_id = load_data()
rating_bst = get_rating_bst(records)

# ==============================================================================
# SESSION STATE
# ==============================================================================
if "wishlist" not in st.session_state:
    st.session_state.wishlist = []
if "compare_ids" not in st.session_state:
    st.session_state.compare_ids = []
if "explore_page" not in st.session_state:
    st.session_state.explore_page = 1


def toggle_wishlist(cid: int):
    if cid in st.session_state.wishlist:
        st.session_state.wishlist.remove(cid)
    else:
        st.session_state.wishlist.append(cid)


def toggle_compare(cid: int):
    if cid in st.session_state.compare_ids:
        st.session_state.compare_ids.remove(cid)
    else:
        if len(st.session_state.compare_ids) >= 2:
            st.session_state.compare_ids.pop(0)
        st.session_state.compare_ids.append(cid)


# ==============================================================================
# KOMPONEN VISUAL: RADAR CHART, DIALOG, & KARTU PRODUK
# ==============================================================================
def make_adaptive_radar(coffee: dict):
    is_milk = bool(coffee.get("is_milk_friendly", False))
    fifth_label = "With Milk" if is_milk else "Acidity"
    fifth_val = float(coffee["with_milk"]) if is_milk else float(coffee["acid"])

    cats = ["Aroma", "Body", "Flavor", "Aftertaste", fifth_label]
    vals = [float(coffee["aroma"]), float(coffee["body"]), float(coffee["flavor"]), float(coffee["aftertaste"]), fifth_val]

    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=vals + [vals[0]],
            theta=cats + [cats[0]],
            fill="toself",
            line_color="#6F4E37",
            fillcolor="rgba(111, 78, 55, 0.25)",
        )
    )
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[5, 10])),
        showlegend=False,
        height=300,
        margin=dict(l=35, r=35, t=20, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
    )
    return fig


def make_compare_radar(c1: dict, c2: dict):
    cats = ["Aroma", "Acidity", "Body", "Flavor", "Aftertaste", "With Milk"]
    v1 = [float(c1["aroma"]), float(c1["acid"]), float(c1["body"]), float(c1["flavor"]), float(c1["aftertaste"]), float(c1["with_milk"])]
    v2 = [float(c2["aroma"]), float(c2["acid"]), float(c2["body"]), float(c2["flavor"]), float(c2["aftertaste"]), float(c2["with_milk"])]

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(r=v1 + [v1[0]], theta=cats + [cats[0]], fill="toself", name=c1["name"], line_color="#3E2723", fillcolor="rgba(62,39,35,0.22)"))
    fig.add_trace(go.Scatterpolar(r=v2 + [v2[0]], theta=cats + [cats[0]], fill="toself", name=c2["name"], line_color="#C87941", fillcolor="rgba(200,121,65,0.22)"))
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 10])),
        height=350,
        margin=dict(l=40, r=40, t=25, b=35),
        legend=dict(orientation="h", y=-0.18, x=0.5, xanchor="center"),
    )
    return fig


@st.dialog("Coffee Profile", width="large")
def show_coffee_detail(cid: int):
    c = coffee_by_id[cid]
    img_url = get_coffee_image(c["roast"], cid)

    col_img, col_info = st.columns([1, 1.35])
    with col_img:
        st.image(img_url, use_container_width=True)
        st.plotly_chart(make_adaptive_radar(c), use_container_width=True)

    with col_info:
        st.markdown(f"### {c['name']}")
        st.caption(f"{c['roaster']}  •  {c['location']}, {c['loc_country']}  •  {c['review_date']}")

        m1, m2, m3 = st.columns(3)
        m1.metric("Rating", f"{c['rating']}/100")
        m2.metric("Price / 100g", f"${c['100g_USD']:.2f}")
        m3.metric("Roast", c["roast"])

        st.write(f"Serving Type: {c['serving_type']}")
        st.write(f"Recommended Brew: {c['brew_method']}")
        st.write(f"Origin: {c['origin_1']}, {c['origin_2']}")
        st.write(f"Agtron (Whole / Ground): {int(c['agtron_whole'])} / {int(c['agtron_ground'])}")
        st.write(f"Flavor Notes: {c['flavor_tags']}")

    st.divider()
    st.write("Summary:", c["desc_3"])
    with st.expander("Tasting Notes (Blind Assessment)", expanded=True):
        st.write(c["desc_1"])
    with st.expander("Origin & Roaster Story"):
        st.write(c["desc_2"])

    b1, b2 = st.columns(2)
    in_wish = cid in st.session_state.wishlist
    in_comp = cid in st.session_state.compare_ids
    if b1.button("Remove from Shelf" if in_wish else "Save to Shelf", key=f"dlg_w_{cid}", use_container_width=True):
        toggle_wishlist(cid)
        st.rerun()
    if b2.button("Remove Compare" if in_comp else "Add to Compare", key=f"dlg_c_{cid}", use_container_width=True):
        toggle_compare(cid)
        st.rerun()


@st.dialog("Compare 2 Coffees", width="large")
def show_compare_dialog():
    ids = st.session_state.compare_ids
    if len(ids) < 2:
        st.warning("Pilih 2 kopi terlebih dahulu untuk dibandingkan.")
        return
    c1, c2 = coffee_by_id[ids[0]], coffee_by_id[ids[1]]
    st.plotly_chart(make_compare_radar(c1, c2), use_container_width=True)

    comp_df = pd.DataFrame({
        "Attribute": ["Name", "Roaster", "Roast", "Serving Type", "Brew Method", "Origin", "Rating", "Price (100g)", "Agtron", "Flavor Tags"],
        "Coffee 1": [c1["name"], c1["roaster"], c1["roast"], c1["serving_type"], c1["brew_method"], f"{c1['origin_1']}, {c1['origin_2']}", c1["rating"], f"${c1['100g_USD']:.2f}", f"{int(c1['agtron_whole'])}/{int(c1['agtron_ground'])}", c1["flavor_tags"]],
        "Coffee 2": [c2["name"], c2["roaster"], c2["roast"], c2["serving_type"], c2["brew_method"], f"{c2['origin_1']}, {c2['origin_2']}", c2["rating"], f"${c2['100g_USD']:.2f}", f"{int(c2['agtron_whole'])}/{int(c2['agtron_ground'])}", c2["flavor_tags"]],
    })
    st.dataframe(comp_df, use_container_width=True, hide_index=True)
    if st.button("Clear Compare", use_container_width=True):
        st.session_state.compare_ids = []
        st.rerun()


@st.dialog("My Coffee Shelf", width="large")
def show_wishlist_dialog():
    if not st.session_state.wishlist:
        st.info("Shelf masih kosong. Klik tombol Save pada kartu kopi untuk menyimpan.")
        return
    for cid in list(st.session_state.wishlist):
        c = coffee_by_id[cid]
        col1, col2, col3 = st.columns([3.2, 1, 1])
        col1.write(f"{c['name']} — {c['roaster']} (Rating {c['rating']} | ${c['100g_USD']:.2f})")
        if col2.button("Detail", key=f"wl_d_{cid}", use_container_width=True):
            show_coffee_detail(cid)
        if col3.button("Remove", key=f"wl_r_{cid}", use_container_width=True):
            toggle_wishlist(cid)
            st.rerun()


def render_coffee_card(c: dict, key_prefix: str, show_match: bool = False):
    cid = int(c["coffee_id"])
    img_url = get_coffee_image(c["roast"], cid)
    match_badge = f"<span class='match-chip'>{c['match_score']}% Match</span>" if show_match and "match_score" in c else ""
    snippet = str(c.get("desc_3", ""))
    if len(snippet) > 105:
        snippet = snippet[:102] + "..."

    # Zero-indent HTML string agar TIDAK pernah dirender sebagai code block oleh Streamlit
    card_html = (
        f"<div class='coffee-card'>"
        f"<div class='coffee-img-wrap'>"
        f"<img src='{img_url}' alt='Coffee Beans'>"
        f"{match_badge}"
        f"<span class='rating-chip'>★ {c['rating']}</span>"
        f"</div>"
        f"<div class='coffee-body'>"
        f"<div class='coffee-roast'>{c['roast']} Roast</div>"
        f"<div class='coffee-name'>{c['name']}</div>"
        f"<div class='coffee-roaster'>{c['roaster']} • {c['origin_2']}</div>"
        f"<div class='coffee-meta-row'>"
        f"<span class='coffee-price'>${c['100g_USD']:.2f} / 100g</span>"
        f"<span class='coffee-serving'>{c['serving_type']}</span>"
        f"</div>"
        f"<div class='coffee-desc'>{snippet}</div>"
        f"<div class='coffee-tags'>Notes: {c['flavor_tags']}</div>"
        f"</div>"
        f"</div>"
    )
    st.markdown(card_html, unsafe_allow_html=True)

    b1, b2, b3 = st.columns(3)
    if b1.button("Detail", key=f"{key_prefix}_d_{cid}", use_container_width=True):
        show_coffee_detail(cid)
    in_wish = cid in st.session_state.wishlist
    if b2.button("Saved" if in_wish else "Save", key=f"{key_prefix}_w_{cid}", use_container_width=True):
        toggle_wishlist(cid)
        st.rerun()
    in_comp = cid in st.session_state.compare_ids
    if b3.button("Added" if in_comp else "Compare", key=f"{key_prefix}_c_{cid}", use_container_width=True):
        toggle_compare(cid)
        st.rerun()


# ==============================================================================
# SIDEBAR NAVIGATION
# ==============================================================================
with st.sidebar:
    st.markdown("<h2 style='color:#FFFFFF; margin-bottom:0;'>Koffee Craft</h2>", unsafe_allow_html=True)
    st.caption("Specialty Coffee Catalog & Analytics")
    st.divider()

    page = st.radio(
        "Menu",
        [
            "Home & Dashboard",
            "Smart Search",
            "Explore & Filter",
            "Origin Tree & Flavor Chain",
        ],
    )

    st.divider()
    inspector_on = st.toggle("Algorithm Inspector", value=True)

    st.write(f"My Coffee Shelf: {len(st.session_state.wishlist)} items")
    if st.button("Open Shelf", use_container_width=True):
        show_wishlist_dialog()

    st.write(f"Compare Slot: {len(st.session_state.compare_ids)} / 2")
    if st.button("Compare Coffees", use_container_width=True, disabled=len(st.session_state.compare_ids) < 2):
        show_compare_dialog()

    st.divider()
    st.caption(f"Dataset: {len(df):,} verified reviews")


# ==============================================================================
# PAGE 1: HOME & DASHBOARD
# ==============================================================================
if page == "Home & Dashboard":
    st.markdown(
        "<div class='hero-banner'>"
        "<div class='hero-kicker'>Specialty Coffee Review Archive • 2017–2022</div>"
        "<h1 class='hero-title'>Enjoy Your Specialty Coffee Discovery</h1>"
        "<p class='hero-sub'>Jelajahi 2.032 ulasan kopi spesialti dunia lengkap dengan profil sensorik juri, "
        "analisis harga vs kualitas, pencarian cerdas toleran typo, serta rekomendasi rasa berantai.</p>"
        "</div>",
        unsafe_allow_html=True,
    )

    # 4 Clean KPI Cards
    k1, k2, k3, k4 = st.columns(4)
    kpis = [
        ("Total Coffees", f"{len(df):,}"),
        ("Roasters & Countries", f"{df['roaster'].nunique()} / {df['loc_country'].nunique()}"),
        ("Average Rating", f"{df['rating'].mean():.2f}"),
        ("Avg Price / 100g", f"${df['100g_USD'].mean():.2f}"),
    ]
    for col, (lbl, val) in zip([k1, k2, k3, k4], kpis):
        col.markdown(
            f"<div class='kpi-box'><div class='kpi-label'>{lbl}</div><div class='kpi-value'>{val}</div></div>",
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # Row 1 Charts
    g1, g2 = st.columns([1.25, 1])
    with g1:
        roast_order = ["Light", "Medium-Light", "Medium", "Medium-Dark", "Dark"]
        roast_df = df["roast"].value_counts().reindex(roast_order).fillna(0).reset_index()
        roast_df.columns = ["Roast", "Count"]
        fig_roast = px.bar(
            roast_df, x="Roast", y="Count", text="Count", color="Roast",
            color_discrete_sequence=["#D4A373", "#B08968", "#7F5539", "#583101", "#2C1810"],
            title="Coffee Distribution by Roast Level",
        )
        fig_roast.update_layout(showlegend=False, height=340, paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF")
        st.plotly_chart(fig_roast, use_container_width=True)

    with g2:
        serv_df = df["serving_type"].value_counts().reset_index()
        serv_df.columns = ["Serving Type", "Count"]
        fig_serv = px.pie(
            serv_df, names="Serving Type", values="Count", hole=0.55,
            color_discrete_sequence=["#3E2723", "#C87941"],
            title="Black / Filter vs With Milk / Espresso",
        )
        fig_serv.update_layout(height=340, paper_bgcolor="#FFFFFF")
        st.plotly_chart(fig_serv, use_container_width=True)

    # Row 2 Charts
    g3, g4 = st.columns([1.25, 1])
    with g3:
        fig_scatter = px.scatter(
            df, x="100g_USD", y="rating", color="roast", log_x=True,
            hover_data=["name", "roaster", "origin_2"],
            color_discrete_sequence=["#C87941", "#6F4E37", "#3E2723", "#A68A64", "#1F1612"],
            title="Price per 100g (USD) vs Quality Rating",
            labels={"100g_USD": "Price / 100g (USD)", "rating": "Rating"},
        )
        fig_scatter.update_layout(height=350, paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF")
        st.plotly_chart(fig_scatter, use_container_width=True)

    with g4:
        trend_df = df.groupby("review_year").agg(Avg_Rating=("rating", "mean")).reset_index()
        fig_trend = px.line(
            trend_df, x="review_year", y="Avg_Rating", markers=True,
            title="Average Rating Trend (2017–2022)",
            labels={"review_year": "Year", "Avg_Rating": "Average Rating"},
        )
        fig_trend.update_traces(line_color="#6F4E37", marker_size=8)
        fig_trend.update_layout(height=350, paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF")
        st.plotly_chart(fig_trend, use_container_width=True)

    st.markdown("<h3 class='section-heading'>Barista's Top Picks</h3>", unsafe_allow_html=True)
    top_coffees, _ = merge_sort(records, key="rating", descending=True)
    cols_top = st.columns(3)
    for idx, c in enumerate(top_coffees[:3]):
        with cols_top[idx]:
            render_coffee_card(c, key_prefix="dash_top")


# ==============================================================================
# PAGE 2: SMART SEARCH (FUZZY SEARCH)
# ==============================================================================
elif page == "Smart Search":
    st.markdown("<h2>Smart Coffee Search</h2>", unsafe_allow_html=True)
    st.write("Cari berdasarkan nama kopi, roaster, negara asal, atau rasa. Mendukung pencarian mendekati dan typo (misal: ethiop, choco, geisa).")

    sc1, sc2 = st.columns([3, 1])
    query = sc1.text_input("Search coffee", placeholder="Ketik nama kopi, roaster, negara, atau rasa...", label_visibility="collapsed")
    threshold = sc2.slider("Min Match (%)", 50, 95, 65, 5)

    if query.strip():
        results, meta = fuzzy_search(records, query, threshold=float(threshold))

        if inspector_on:
            st.markdown(
                f"<div class='inspector-bar'>Algorithm Inspector — {meta['algorithm']}: "
                f"Scanned {meta['total_scanned']:,} coffees, matched {meta['total_matched']:,} items in {meta['time_ms']} ms.</div>",
                unsafe_allow_html=True,
            )

        if not results:
            st.warning("Tidak ada kopi yang cocok. Coba turunkan batas kemiripan atau gunakan kata kunci lain.")
        else:
            max_show = st.selectbox("Show results", [12, 24, 48], index=0)
            shown = results[:max_show]
            for i in range(0, len(shown), 3):
                row_cols = st.columns(3)
                for j, item in enumerate(shown[i : i + 3]):
                    with row_cols[j]:
                        render_coffee_card(item, key_prefix="search", show_match=True)


# ==============================================================================
# PAGE 3: EXPLORE & MULTI-FILTER (BST + MERGE SORT)
# ==============================================================================
elif page == "Explore & Filter":
    st.markdown("<h2>Explore & Multi-Filter Catalog</h2>", unsafe_allow_html=True)
    st.write("Filter berdasarkan tingkat sangrai, jenis sajian, metode seduh, rentang rating (BST), dan harga, lalu urutkan dengan Recursive Merge Sort.")

    with st.container(border=True):
        f1, f2, f3 = st.columns(3)
        roast_options = ["Light", "Medium-Light", "Medium", "Medium-Dark", "Dark"]
        selected_roasts = f1.multiselect("Roast Level", roast_options, default=roast_options)
        selected_serving = f2.radio("Serving Type", ["All", "Black / Filter", "With Milk / Espresso"], horizontal=True)
        brew_options = sorted(df["brew_method"].unique().tolist())
        selected_brews = f3.multiselect("Brew Method", brew_options, default=brew_options)

        f4, f5, f6 = st.columns(3)
        min_r, max_r = f4.slider("Rating Range (BST Query)", 84, 98, (92, 98))
        min_p, max_p = f5.slider("Price Range (USD / 100g)", 0.0, 135.0, (0.0, 50.0), step=1.0)
        sort_choice = f6.selectbox(
            "Sort By (Merge Sort)",
            ["Highest Rating", "Lowest Rating", "Lowest Price", "Highest Price", "Name A - Z"],
        )

    bst_candidates, meta_bst = rating_bst.range_query(min_r, max_r)
    filtered = [
        c for c in bst_candidates
        if c["roast"] in selected_roasts
        and (selected_serving == "All" or c["serving_type"] == selected_serving)
        and c["brew_method"] in selected_brews
        and (min_p <= float(c["100g_USD"]) <= max_p)
    ]

    sort_map = {
        "Highest Rating": ("rating", True),
        "Lowest Rating": ("rating", False),
        "Lowest Price": ("100g_USD", False),
        "Highest Price": ("100g_USD", True),
        "Name A - Z": ("name", False),
    }
    sort_key, sort_desc = sort_map[sort_choice]
    sorted_items, meta_sort = merge_sort(filtered, key=sort_key, descending=sort_desc)

    if inspector_on:
        st.markdown(
            f"<div class='inspector-bar'>Algorithm Inspector — "
            f"BST Range ({meta_bst['range']}): visited {meta_bst['nodes_visited']}/{meta_bst['total_nodes']} nodes ({meta_bst['time_ms']} ms) | "
            f"Merge Sort ({meta_sort['sort_key']}): sorted {meta_sort['total_items']:,} items ({meta_sort['time_ms']} ms).</div>",
            unsafe_allow_html=True,
        )

    total_res = len(sorted_items)
    if total_res == 0:
        st.warning("Tidak ada kopi yang memenuhi kombinasi filter tersebut.")
    else:
        per_page = 12
        total_pages = max(1, math.ceil(total_res / per_page))
        if st.session_state.explore_page > total_pages:
            st.session_state.explore_page = 1

        p_left, p_right = st.columns([3, 1])
        p_left.write(f"Showing {total_res:,} coffees — Page {st.session_state.explore_page} of {total_pages}")
        page_num = p_right.number_input("Page", min_value=1, max_value=total_pages, value=st.session_state.explore_page, label_visibility="collapsed")
        st.session_state.explore_page = int(page_num)

        start_idx = (st.session_state.explore_page - 1) * per_page
        page_items = sorted_items[start_idx : start_idx + per_page]

        for i in range(0, len(page_items), 3):
            row_cols = st.columns(3)
            for j, item in enumerate(page_items[i : i + 3]):
                with row_cols[j]:
                    render_coffee_card(item, key_prefix="explore")


# ==============================================================================
# PAGE 4: ORIGIN TREE & FLAVOR CHAIN
# ==============================================================================
elif page == "Origin Tree & Flavor Chain":
    st.markdown("<h2>Origin Tree, Flavor Chain & BST Finder</h2>", unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs([
        "Origin Hierarchy Tree (Recursive)",
        "Similar Flavor Chain (DFS)",
        "BST Closest Rating Finder",
    ])

    with tab1:
        origin_tree = build_origin_tree(records)
        total_leaves = count_tree_leaves_recursive(origin_tree)
        if inspector_on:
            st.markdown(
                f"<div class='inspector-bar'>Algorithm Inspector — Recursive Tree: "
                f"{len(origin_tree)} countries, {total_leaves:,} coffee leaves counted recursively.</div>",
                unsafe_allow_html=True,
            )

        country_list = sorted(origin_tree.keys(), key=lambda x: count_tree_leaves_recursive(origin_tree[x]), reverse=True)
        selected_country = st.selectbox("Select Roaster Country", country_list)

        def render_tree_recursive(node):
            if isinstance(node, list):
                for item in node[:12]:
                    ca, cb = st.columns([4.5, 1])
                    ca.write(f"{item['name']} — Rating {item['rating']} | ${item['100g_USD']:.2f} | {item['roast']} | {item['flavor_tags']}")
                    if cb.button("Detail", key=f"tr_{item['coffee_id']}", use_container_width=True):
                        show_coffee_detail(int(item["coffee_id"]))
                return
            if isinstance(node, dict):
                sorted_keys = sorted(node.keys(), key=lambda k: count_tree_leaves_recursive(node[k]), reverse=True)
                for k in sorted_keys[:20]:
                    with st.expander(f"{k} ({count_tree_leaves_recursive(node[k])} coffees)"):
                        render_tree_recursive(node[k])

        render_tree_recursive(origin_tree[selected_country])

    with tab2:
        coffee_labels = {f"#{r['coffee_id']} — {r['name']} ({r['roaster']})": int(r["coffee_id"]) for r in records[:300]}
        fc1, fc2 = st.columns([3, 1])
        picked_label = fc1.selectbox("Starting Coffee", list(coffee_labels.keys()))
        depth = fc2.slider("Chain Depth", 1, 4, 3)

        chain, meta_chain = find_similar_flavor_chain(records, coffee_labels[picked_label], max_depth=depth)
        if inspector_on:
            st.markdown(
                f"<div class='inspector-bar'>Algorithm Inspector — {meta_chain['algorithm']}: "
                f"Reached Depth {meta_chain['depth_reached']} ({len(chain)} linked coffees) in {meta_chain['time_ms']} ms.</div>",
                unsafe_allow_html=True,
            )

        cols_chain = st.columns(min(len(chain), 4))
        for idx, step in enumerate(chain):
            with cols_chain[idx % len(cols_chain)]:
                st.caption("Starting Coffee (Level 0)" if step["level"] == 0 else f"Similar Match — Level {step['level']}")
                render_coffee_card(step["coffee"], key_prefix=f"ch_{step['level']}")

    with tab3:
        target_rating = st.number_input("Target Rating (80 – 100)", min_value=80, max_value=100, value=95, step=1)
        found_rating, found_coffees, meta_find = rating_bst.find_closest_rating(int(target_rating))

        if inspector_on:
            st.markdown(
                f"<div class='inspector-bar'>Algorithm Inspector — {meta_find['algorithm']}: "
                f"Target {meta_find['target']} → found node {meta_find['found_rating']} "
                f"(visited {meta_find['nodes_visited']}/{meta_find['total_nodes']} nodes in {meta_find['time_ms']} ms).</div>",
                unsafe_allow_html=True,
            )

        st.write(f"Found {len(found_coffees)} coffees at BST node rating {found_rating}:")
        for i in range(0, min(len(found_coffees), 12), 3):
            row_cols = st.columns(3)
            for j, item in enumerate(found_coffees[i : i + 3]):
                with row_cols[j]:
                    render_coffee_card(item, key_prefix="bst_f")
