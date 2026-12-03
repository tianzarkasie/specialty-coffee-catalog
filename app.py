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
# KONFIGURASI HALAMAN & CUSTOM CSS
# ==============================================================================
st.set_page_config(
    page_title="Specialty Coffee Catalog & Analytics",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .coffee-card {
        background-color: #FAF7F2;
        border: 1px solid #E5D9CE;
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
        box-shadow: 0 2px 6px rgba(62, 39, 35, 0.06);
    }
    .coffee-title {
        font-size: 1.05rem;
        font-weight: 700;
        color: #3E2723;
        margin-bottom: 2px;
    }
    .coffee-sub {
        font-size: 0.85rem;
        color: #6D4C41;
        margin-bottom: 8px;
    }
    .badge {
        display: inline-block;
        padding: 2px 9px;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 600;
        margin-right: 5px;
        margin-bottom: 4px;
    }
    .badge-rating { background-color: #3E2723; color: #FFFFFF; }
    .badge-price  { background-color: #EFE5DC; color: #4E342E; }
    .badge-roast  { background-color: #D7CCC8; color: #3E2723; }
    .badge-milk   { background-color: #FFF3E0; color: #E65100; }
    .badge-match  { background-color: #E8F5E9; color: #1B5E20; }
    .tag-pill {
        display: inline-block;
        background-color: #FFFFFF;
        border: 1px solid #D7CCC8;
        color: #5D4037;
        padding: 1px 8px;
        border-radius: 6px;
        font-size: 0.73rem;
        margin-right: 4px;
        margin-top: 4px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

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
# SESSION STATE (WISHLIST, COMPARE, PAGINATION)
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
# KOMPONEN VISUAL: RADAR CHART ADAPTIF & DIALOG POP-UP
# ==============================================================================
def make_adaptive_radar(coffee: dict, title: str = ""):
    """Radar Chart 5 sumbu adaptif: pakai With Milk untuk Espresso, Acidity untuk Black/Filter."""
    is_milk = bool(coffee.get("is_milk_friendly", False))
    fifth_label = "With Milk" if is_milk else "Acidity"
    fifth_val = float(coffee["with_milk"]) if is_milk else float(coffee["acid"])

    categories = ["Aroma", "Body", "Flavor", "Aftertaste", fifth_label]
    values = [
        float(coffee["aroma"]),
        float(coffee["body"]),
        float(coffee["flavor"]),
        float(coffee["aftertaste"]),
        fifth_val,
    ]
    # Tutup poligon radar
    categories_closed = categories + [categories[0]]
    values_closed = values + [values[0]]

    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=values_closed,
            theta=categories_closed,
            fill="toself",
            name=coffee["name"],
            line_color="#6D4C41",
            fillcolor="rgba(109, 76, 65, 0.28)",
        )
    )
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[5, 10])),
        showlegend=False,
        title=title,
        height=310,
        margin=dict(l=35, r=35, t=40, b=25),
    )
    return fig


def make_compare_radar(c1: dict, c2: dict):
    """Overlay Radar Chart untuk membandingkan 2 kopi berdampingan."""
    categories = ["Aroma", "Acidity", "Body", "Flavor", "Aftertaste", "With Milk"]
    v1 = [float(c1["aroma"]), float(c1["acid"]), float(c1["body"]), float(c1["flavor"]), float(c1["aftertaste"]), float(c1["with_milk"])]
    v2 = [float(c2["aroma"]), float(c2["acid"]), float(c2["body"]), float(c2["flavor"]), float(c2["aftertaste"]), float(c2["with_milk"])]

    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=v1 + [v1[0]],
            theta=categories + [categories[0]],
            fill="toself",
            name=c1["name"],
            line_color="#3E2723",
            fillcolor="rgba(62, 39, 35, 0.25)",
        )
    )
    fig.add_trace(
        go.Scatterpolar(
            r=v2 + [v2[0]],
            theta=categories + [categories[0]],
            fill="toself",
            name=c2["name"],
            line_color="#D84315",
            fillcolor="rgba(216, 67, 21, 0.22)",
        )
    )
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 10])),
        height=360,
        margin=dict(l=40, r=40, t=30, b=30),
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
    )
    return fig


@st.dialog("Detail Kopi Spesialti", width="large")
def show_coffee_detail(cid: int):
    c = coffee_by_id[cid]
    st.subheader(c["name"])
    st.caption(f"Roaster: **{c['roaster']}** ({c['location']}, {c['loc_country']})  •  Review: {c['review_date']}")

    col_left, col_right = st.columns([1.1, 1])
    with col_left:
        m1, m2, m3 = st.columns(3)
        m1.metric("Rating", f"{c['rating']} / 100")
        m2.metric("Harga / 100g", f"${c['100g_USD']:.2f}")
        m3.metric("Roast", c["roast"])

        st.markdown(f"**Serving Type:** {c['serving_type']}")
        st.markdown(f"**Rekomendasi Seduh:** {c['brew_method']}")
        st.markdown(f"**Origin:** {c['origin_1']}, {c['origin_2']}")
        st.markdown(f"**Agtron (Whole / Ground):** `{int(c['agtron_whole'])} / {int(c['agtron_ground'])}`")
        st.markdown(f"**Flavor Tags:** `{c['flavor_tags']}`")

    with col_right:
        st.plotly_chart(make_adaptive_radar(c, "Profil Sensorik Juri"), use_container_width=True)

    st.divider()
    st.markdown("**Bottom Line (Ringkasan):**")
    st.info(c["desc_3"])
    with st.expander("Blind Assessment (Catatan Rasa Lengkap)", expanded=True):
        st.write(c["desc_1"])
    with st.expander("Origin & Process Story"):
        st.write(c["desc_2"])

    b1, b2 = st.columns(2)
    in_wish = cid in st.session_state.wishlist
    in_comp = cid in st.session_state.compare_ids
    if b1.button("Hapus dari Wishlist" if in_wish else "Simpan ke Wishlist", key=f"dlg_w_{cid}", use_container_width=True):
        toggle_wishlist(cid)
        st.rerun()
    if b2.button("Hapus dari Compare" if in_comp else "Tambah ke Compare", key=f"dlg_c_{cid}", use_container_width=True):
        toggle_compare(cid)
        st.rerun()


@st.dialog("Compare 2 Coffees (Side-by-Side)", width="large")
def show_compare_dialog():
    ids = st.session_state.compare_ids
    if len(ids) < 2:
        st.warning("Pilih 2 kopi terlebih dahulu dari halaman Dashboard, Search, atau Explore.")
        return

    c1, c2 = coffee_by_id[ids[0]], coffee_by_id[ids[1]]
    st.plotly_chart(make_compare_radar(c1, c2), use_container_width=True)

    comp_df = pd.DataFrame(
        {
            "Atribut": [
                "Nama Kopi", "Roaster", "Roast", "Serving Type", "Brew Method",
                "Origin", "Rating", "Harga (100g USD)", "Agtron (Whole/Ground)", "Flavor Tags"
            ],
            "Kopi 1": [
                c1["name"], c1["roaster"], c1["roast"], c1["serving_type"], c1["brew_method"],
                f"{c1['origin_1']}, {c1['origin_2']}", c1["rating"], f"${c1['100g_USD']:.2f}",
                f"{int(c1['agtron_whole'])} / {int(c1['agtron_ground'])}", c1["flavor_tags"]
            ],
            "Kopi 2": [
                c2["name"], c2["roaster"], c2["roast"], c2["serving_type"], c2["brew_method"],
                f"{c2['origin_1']}, {c2['origin_2']}", c2["rating"], f"${c2['100g_USD']:.2f}",
                f"{int(c2['agtron_whole'])} / {int(c2['agtron_ground'])}", c2["flavor_tags"]
            ],
        }
    )
    st.dataframe(comp_df, use_container_width=True, hide_index=True)

    if st.button("Reset Compare", use_container_width=True):
        st.session_state.compare_ids = []
        st.rerun()


@st.dialog("My Coffee Shelf (Wishlist)", width="large")
def show_wishlist_dialog():
    if not st.session_state.wishlist:
        st.info("Wishlist kamu masih kosong. Klik tombol 'Wishlist' pada kartu kopi untuk menyimpan.")
        return

    for cid in list(st.session_state.wishlist):
        c = coffee_by_id[cid]
        col1, col2, col3 = st.columns([3, 1, 1])
        col1.markdown(f"**{c['name']}** — {c['roaster']}  \nRating: `{c['rating']}` | `${c['100g_USD']:.2f}/100g` | {c['roast']}")
        if col2.button("Detail", key=f"wl_det_{cid}", use_container_width=True):
            show_coffee_detail(cid)
        if col3.button("Hapus", key=f"wl_rem_{cid}", use_container_width=True):
            toggle_wishlist(cid)
            st.rerun()


def render_coffee_card(c: dict, key_prefix: str, show_match: bool = False):
    cid = int(c["coffee_id"])
    match_html = (
        f"<span class='badge badge-match'>{c['match_score']}% Match</span>"
        if show_match and "match_score" in c
        else ""
    )
    milk_html = (
        "<span class='badge badge-milk'>With Milk</span>"
        if bool(c.get("is_milk_friendly", False))
        else ""
    )
    tags_html = "".join(
        f"<span class='tag-pill'>{t.strip()}</span>"
        for t in str(c.get("flavor_tags", "")).split(",")
        if t.strip()
    )
    snippet = str(c.get("desc_3", ""))
    if len(snippet) > 125:
        snippet = snippet[:122] + "..."

    st.markdown(
        f"""
        <div class="coffee-card">
            <div class="coffee-title">{c['name']}</div>
            <div class="coffee-sub">{c['roaster']} • {c['origin_2']}</div>
            <div>
                {match_html}
                <span class="badge badge-rating">★ {c['rating']}</span>
                <span class="badge badge-price">${c['100g_USD']:.2f}/100g</span>
                <span class="badge badge-roast">{c['roast']}</span>
                {milk_html}
            </div>
            <div style="margin-top:6px;">{tags_html}</div>
            <p style="font-size:0.83rem; color:#4A4A4A; margin-top:8px; margin-bottom:0;">{snippet}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    b1, b2, b3 = st.columns(3)
    if b1.button("Detail", key=f"{key_prefix}_det_{cid}", use_container_width=True):
        show_coffee_detail(cid)
    in_wish = cid in st.session_state.wishlist
    if b2.button("✓ Saved" if in_wish else "Wishlist", key=f"{key_prefix}_w_{cid}", use_container_width=True):
        toggle_wishlist(cid)
        st.rerun()
    in_comp = cid in st.session_state.compare_ids
    if b3.button("✓ Comp" if in_comp else "Compare", key=f"{key_prefix}_c_{cid}", use_container_width=True):
        toggle_compare(cid)
        st.rerun()


# ==============================================================================
# SIDEBAR: NAVIGASI & FITUR GLOBAL
# ==============================================================================
with st.sidebar:
    st.title("☕ Specialty Coffee")
    st.caption("Catalog & Analytics Dashboard")
    st.divider()

    page = st.radio(
        "Navigasi Halaman",
        [
            "1. Dashboard Overview",
            "2. Smart Search (Fuzzy)",
            "3. Explore & Multi-Filter",
            "4. Origin Tree & Flavor Chain",
        ],
    )

    st.divider()
    st.subheader("Fitur Global")
    inspector_on = st.toggle("Algorithm Inspector (Mode Demo)", value=True)

    st.markdown(f"**My Coffee Shelf:** `{len(st.session_state.wishlist)}` kopi")
    if st.button("Buka Wishlist", use_container_width=True):
        show_wishlist_dialog()

    st.markdown(f"**Compare Slot:** `{len(st.session_state.compare_ids)} / 2` kopi")
    if st.button("Bandingkan 2 Kopi", use_container_width=True, disabled=len(st.session_state.compare_ids) < 2):
        show_compare_dialog()

    st.divider()
    st.caption(f"Dataset aktif: {len(df):,} kopi bersih (0 missing)")


# ==============================================================================
# HALAMAN 1: DASHBOARD OVERVIEW
# ==============================================================================
if page == "1. Dashboard Overview":
    st.title("☕ Specialty Coffee Analytics Dashboard")
    st.markdown(
        "Ringkasan analitik dari **2.032 ulasan kopi spesialti** (Coffee Review 2017–2022) "
        "yang menjawab hubungan harga vs kualitas, profil penyajian, dan peta geografis kopi."
    )

    # 4 KPI Cards
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Varian Kopi", f"{len(df):,}")
    k2.metric("Roasters / Negara", f"{df['roaster'].nunique()} / {df['loc_country'].nunique()}")
    k3.metric("Rata-rata Rating", f"{df['rating'].mean():.2f} / 100")
    k4.metric("Rata-rata Harga / 100g", f"${df['100g_USD'].mean():.2f}")

    st.divider()

    # Baris Grafik 1: Distribusi Roast & Proporsi Serving Type
    g1, g2 = st.columns([1.2, 1])
    with g1:
        roast_order = ["Light", "Medium-Light", "Medium", "Medium-Dark", "Dark"]
        roast_df = (
            df["roast"].value_counts().reindex(roast_order).fillna(0).reset_index()
        )
        roast_df.columns = ["Roast", "Jumlah"]
        fig_roast = px.bar(
            roast_df,
            x="Roast",
            y="Jumlah",
            text="Jumlah",
            color="Roast",
            color_discrete_sequence=["#D7CCC8", "#A1887F", "#8D6E63", "#5D4037", "#3E2723"],
            title="Distribusi Kopi per Tingkat Sangrai (Roast)",
        )
        fig_roast.update_layout(showlegend=False, height=340)
        st.plotly_chart(fig_roast, use_container_width=True)

    with g2:
        serv_df = df["serving_type"].value_counts().reset_index()
        serv_df.columns = ["Serving Type", "Jumlah"]
        fig_serv = px.pie(
            serv_df,
            names="Serving Type",
            values="Jumlah",
            hole=0.52,
            color_discrete_sequence=["#4E342E", "#D84315"],
            title="Proporsi Black/Filter vs With Milk/Espresso",
        )
        fig_serv.update_layout(height=340)
        st.plotly_chart(fig_serv, use_container_width=True)

    # Baris Grafik 2: Harga vs Kualitas (Scatter) & Tren Tahunan (Line)
    g3, g4 = st.columns([1.2, 1])
    with g3:
        fig_scatter = px.scatter(
            df,
            x="100g_USD",
            y="rating",
            color="roast",
            hover_data=["name", "roaster", "origin_2", "serving_type"],
            log_x=True,
            title="Harga (100g USD, Skala Log) vs Rating Kopi",
            labels={"100g_USD": "Harga per 100g (USD)", "rating": "Rating"},
        )
        fig_scatter.update_layout(height=360)
        st.plotly_chart(fig_scatter, use_container_width=True)

    with g4:
        trend_df = (
            df.groupby("review_year")
            .agg(Jumlah=("coffee_id", "count"), Rata2_Rating=("rating", "mean"))
            .reset_index()
        )
        fig_trend = px.line(
            trend_df,
            x="review_year",
            y="Rata2_Rating",
            markers=True,
            title="Tren Rata-rata Rating Ulasan per Tahun (2017–2022)",
            labels={"review_year": "Tahun", "Rata2_Rating": "Rata-rata Rating"},
        )
        fig_trend.update_traces(line_color="#6D4C41", marker_size=8)
        fig_trend.update_layout(height=360)
        st.plotly_chart(fig_trend, use_container_width=True)

    # Top Origins & Barista's Top Picks
    st.divider()
    st.subheader("Barista's Top Picks (Rating Tertinggi)")
    top_coffees, _ = merge_sort(records, key="rating", descending=True)
    top3 = top_coffees[:3]
    cols_top = st.columns(3)
    for idx, c in enumerate(top3):
        with cols_top[idx]:
            render_coffee_card(c, key_prefix="dash_top")


# ==============================================================================
# HALAMAN 2: SMART SEARCH (FUZZY SEARCH)
# ==============================================================================
elif page == "2. Smart Search (Fuzzy)":
    st.title("🔍 Smart Search (Fuzzy / Approximate Search)")
    st.markdown(
        "Cari kopi berdasarkan **nama**, **roaster**, **negara asal**, atau **flavor tags** — "
        "tetap akurat meski diketik tidak lengkap atau sedikit *typo* (contoh: `ethiop`, `choco`, `geisa`, `berri`)."
    )

    sc1, sc2 = st.columns([3, 1])
    query = sc1.text_input("Kata kunci pencarian", placeholder="Ketik nama kopi, roaster, negara, atau rasa...")
    threshold = sc2.slider("Minimal Kemiripan (%)", min_value=50, max_value=95, value=65, step=5)

    if query.strip():
        results, meta = fuzzy_search(records, query, threshold=float(threshold))

        if inspector_on:
            st.info(
                f"🧪 **Algorithm Inspector — {meta['algorithm']}**  \n"
                f"Memindai `{meta['total_scanned']:,}` kopi → menemukan **`{meta['total_matched']:,}` hasil relevan** "
                f"dalam **`{meta['time_ms']} ms`** (diurutkan dengan Recursive Merge Sort)."
            )

        if not results:
            st.warning("Tidak ada kopi yang cocok dengan kata kunci tersebut. Coba turunkan batas kemiripan atau gunakan kata lain.")
        else:
            max_show = st.selectbox("Tampilkan maksimal hasil", [12, 24, 48, 100], index=0)
            st.caption(f"Menampilkan {min(len(results), max_show)} dari {len(results)} kopi terdekat:")

            shown = results[:max_show]
            for i in range(0, len(shown), 3):
                row_cols = st.columns(3)
                for j, item in enumerate(shown[i : i + 3]):
                    with row_cols[j]:
                        render_coffee_card(item, key_prefix="search", show_match=True)
    else:
        st.caption("Mulai ketik kata kunci di atas untuk menjalankan Fuzzy Search.")


# ==============================================================================
# HALAMAN 3: EXPLORE ROAST & MULTI-FILTER (BST + MERGE SORT)
# ==============================================================================
elif page == "3. Explore & Multi-Filter":
    st.title("🧭 Explore Roast & Multi-Filter")
    st.markdown(
        "Gabungkan filter kategori, sajian, metode seduh, rentang rating (**BST Range Query**), "
        "dan rentang harga, lalu urutkan hasilnya secara manual menggunakan **Recursive Merge Sort**."
    )

    with st.container(border=True):
        f1, f2, f3 = st.columns(3)
        roast_options = ["Light", "Medium-Light", "Medium", "Medium-Dark", "Dark"]
        selected_roasts = f1.multiselect("Tingkat Sangrai (Roast / Genre)", roast_options, default=roast_options)
        selected_serving = f2.radio("Serving Type", ["All", "Black / Filter", "With Milk / Espresso"], horizontal=True)
        brew_options = sorted(df["brew_method"].unique().tolist())
        selected_brews = f3.multiselect("Rekomendasi Seduh (Brew Method)", brew_options, default=brew_options)

        f4, f5, f6 = st.columns(3)
        min_r, max_r = f4.slider("Rentang Rating (Dieksekusi via BST)", 84, 98, (92, 98))
        min_p, max_p = f5.slider("Rentang Harga (USD / 100g)", 0.0, 135.0, (0.0, 50.0), step=1.0)
        sort_choice = f6.selectbox(
            "Urutkan (Recursive Merge Sort)",
            [
                "Rating Tertinggi",
                "Rating Terendah",
                "Harga Termurah",
                "Harga Termahal",
                "Nama A - Z",
            ],
        )

    # 1. Eksekusi Filter Rating via BST Range Query
    bst_candidates, meta_bst = rating_bst.range_query(min_r, max_r)

    # 2. Terapkan filter gabungan lainnya
    filtered = [
        c for c in bst_candidates
        if c["roast"] in selected_roasts
        and (selected_serving == "All" or c["serving_type"] == selected_serving)
        and c["brew_method"] in selected_brews
        and (min_p <= float(c["100g_USD"]) <= max_p)
    ]

    # 3. Urutkan hasil dengan Recursive Merge Sort manual
    sort_map = {
        "Rating Tertinggi": ("rating", True),
        "Rating Terendah": ("rating", False),
        "Harga Termurah": ("100g_USD", False),
        "Harga Termahal": ("100g_USD", True),
        "Nama A - Z": ("name", False),
    }
    sort_key, sort_desc = sort_map[sort_choice]
    sorted_items, meta_sort = merge_sort(filtered, key=sort_key, descending=sort_desc)

    if inspector_on:
        st.info(
            f"🧪 **Algorithm Inspector**  \n"
            f"• **{meta_bst['algorithm']}** (Rating `{meta_bst['range']}`): Mengunjungi **`{meta_bst['nodes_visited']} / {meta_bst['total_nodes']}` node** "
            f"→ `{meta_bst['total_matched']:,}` kandidat dalam **`{meta_bst['time_ms']} ms`**.  \n"
            f"• **{meta_sort['algorithm']}** (`{meta_sort['sort_key']}`, {meta_sort['order']}): Mengurutkan **`{meta_sort['total_items']:,}` kopi terfilter** "
            f"dalam **`{meta_sort['time_ms']} ms`**."
        )

    total_res = len(sorted_items)
    if total_res == 0:
        st.warning("Tidak ada kopi yang memenuhi seluruh kombinasi filter tersebut.")
    else:
        per_page = 12
        total_pages = max(1, math.ceil(total_res / per_page))
        if st.session_state.explore_page > total_pages:
            st.session_state.explore_page = 1

        p_left, p_mid, p_right = st.columns([2, 1, 1])
        p_left.markdown(f"Ditemukan **`{total_res:,}` kopi** sesuai filter (Halaman `{st.session_state.explore_page}` dari `{total_pages}`).")
        page_num = p_right.number_input("Pindah Halaman", min_value=1, max_value=total_pages, value=st.session_state.explore_page)
        st.session_state.explore_page = int(page_num)

        start_idx = (st.session_state.explore_page - 1) * per_page
        page_items = sorted_items[start_idx : start_idx + per_page]

        for i in range(0, len(page_items), 3):
            row_cols = st.columns(3)
            for j, item in enumerate(page_items[i : i + 3]):
                with row_cols[j]:
                    render_coffee_card(item, key_prefix="explore")


# ==============================================================================
# HALAMAN 4: ORIGIN TREE & FLAVOR CHAIN (ETALASE REKURSIF & BST)
# ==============================================================================
elif page == "4. Origin Tree & Flavor Chain":
    st.title("🌳 Origin Tree, Flavor Chain, & BST Rating Finder")
    st.markdown("Etalase khusus untuk demonstrasi algoritma **Rekursif (Tree & DFS)** dan **Binary Search Tree (BST)**.")

    tab1, tab2, tab3 = st.tabs([
        "1. Origin Hierarchy Tree (Rekursif)",
        "2. Similar Flavor Chain (DFS Rekursif)",
        "3. BST Closest Rating Finder",
    ])

    # --- TAB 1: ORIGIN HIERARCHY EXPLORER (REKURSIF) ---
    with tab1:
        st.subheader("Hierarki Negara Roaster → Roaster → Daftar Kopi")
        origin_tree = build_origin_tree(records)
        total_leaves = count_tree_leaves_recursive(origin_tree)

        if inspector_on:
            st.info(
                f"🧪 **Algorithm Inspector — Recursive Tree Traversal**: "
                f"Struktur pohon 3 level dibangun dengan `{len(origin_tree)}` negara dan total **`{total_leaves:,}` daun (kopi)** dihitung secara rekursif."
            )

        country_list = sorted(origin_tree.keys(), key=lambda x: count_tree_leaves_recursive(origin_tree[x]), reverse=True)
        selected_country = st.selectbox("Pilih Negara Roaster untuk dijelajahi:", country_list)

        def render_tree_recursive(node, level: int = 0):
            """Fungsi rekursif untuk merender nested dictionary (Roaster -> Coffees)."""
            if isinstance(node, list):
                for item in node[:15]:
                    col_a, col_b = st.columns([4, 1])
                    col_a.markdown(
                        f"• **{item['name']}** — Rating `{item['rating']}` | `${item['100g_USD']:.2f}` | *{item['roast']}* | `{item['flavor_tags']}`"
                    )
                    if col_b.button("Detail", key=f"tree_det_{item['coffee_id']}", use_container_width=True):
                        show_coffee_detail(int(item["coffee_id"]))
                if len(node) > 15:
                    st.caption(f"...dan {len(node) - 15} kopi lainnya dari roaster ini.")
                return

            if isinstance(node, dict):
                sorted_keys = sorted(node.keys(), key=lambda k: count_tree_leaves_recursive(node[k]), reverse=True)
                for k in sorted_keys[:25]:
                    leaf_cnt = count_tree_leaves_recursive(node[k])
                    with st.expander(f"{k} ({leaf_cnt} kopi)"):
                        render_tree_recursive(node[k], level + 1)
                if len(sorted_keys) > 25:
                    st.caption(f"Menampilkan 25 roaster teratas dari total {len(sorted_keys)} roaster di {selected_country}.")

        render_tree_recursive(origin_tree[selected_country])

    # --- TAB 2: SIMILAR FLAVOR CHAIN (DFS REKURSIF) ---
    with tab2:
        st.subheader("Rekomendasi Rantai Rasa Serupa (Recursive DFS)")
        st.caption("Pilih satu kopi awal, lalu algoritma DFS Rekursif akan menelusuri kopi paling mirip hingga kedalaman yang dipilih.")

        coffee_labels = {
            f"#{r['coffee_id']} — {r['name']} ({r['roaster']} | ★{r['rating']})": int(r["coffee_id"])
            for r in records[:300]
        }
        fc1, fc2 = st.columns([3, 1])
        picked_label = fc1.selectbox("Pilih Kopi Awal:", list(coffee_labels.keys()))
        depth = fc2.slider("Kedalaman Rantai (Depth)", 1, 4, 3)

        chain, meta_chain = find_similar_flavor_chain(records, coffee_labels[picked_label], max_depth=depth)

        if inspector_on:
            st.info(
                f"🧪 **Algorithm Inspector — {meta_chain['algorithm']}**: "
                f"Mencapai kedalaman **`Level {meta_chain['depth_reached']}`** ({len(chain)} kopi berantai) dalam **`{meta_chain['time_ms']} ms`**."
            )

        for step in chain:
            lvl = step["level"]
            c = step["coffee"]
            prefix = "🎯 Kopi Awal (Level 0)" if lvl == 0 else f"↳ Rekomendasi Level {lvl}"
            st.markdown(f"#### {prefix}")
            render_coffee_card(c, key_prefix=f"chain_l{lvl}")

    # --- TAB 3: BST EXACT / CLOSEST RATING FINDER ---
    with tab3:
        st.subheader("Pencarian Rating Tepat / Terdekat via Binary Search Tree")
        target_rating = st.number_input("Masukkan Rating Target (80 – 100):", min_value=80, max_value=100, value=95, step=1)
        found_rating, found_coffees, meta_find = rating_bst.find_closest_rating(int(target_rating))

        if inspector_on:
            st.info(
                f"🧪 **Algorithm Inspector — {meta_find['algorithm']}**: "
                f"Target `{meta_find['target']}` → ditemukan node rating **`{meta_find['found_rating']}`** "
                f"dengan mengunjungi **`{meta_find['nodes_visited']} / {meta_find['total_nodes']}` node** dalam **`{meta_find['time_ms']} ms`**."
            )

        st.success(f"Ditemukan **{len(found_coffees)} kopi** pada node BST dengan rating **{found_rating}**.")
        for i in range(0, min(len(found_coffees), 12), 3):
            row_cols = st.columns(3)
            for j, item in enumerate(found_coffees[i : i + 3]):
                with row_cols[j]:
                    render_coffee_card(item, key_prefix="bst_find")
