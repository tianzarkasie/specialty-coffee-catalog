"""RoastLedger - aplikasi katalog specialty coffee berbasis 5 materi PSDA."""
import re

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import theme
import ui
from algorithms import (
    HashTable,
    ada_di_list,
    binary_range_search,
    build_id_hash_table,
    build_inverted_index,
    build_origin_tree,
    build_rating_avl,
    bulatkan_atas,
    count_tree_leaves_recursive,
    ecdf_percentile,
    find_similar_flavor_chain,
    hash_intersect,
    heap_top_k,
    huruf_kecil,
    insertion_sort,
    linear_search,
    merge_sort,
    nilai_maks,
    nilai_min,
    panjang,
    pecah,
    potong_nilai,
    rapikan,
    tree_country_summaries_recursive,
)
from analytics import (
    ROAST_ORDER,
    SENSORY_COLS,
    TASTES,
    TASTE_LEVELS,
    build_dashboard_aggregates,
    build_data_transparency_audit,
    compute_taste_profiles,
)

# Paksa tema terang agar tetap terbaca walau browser memakai mode gelap.
try:
    for _opt, _val in {
        "theme.base": "light",
        "theme.primaryColor": "#B36228",
        "theme.backgroundColor": "#F6F1E9",
        "theme.secondaryBackgroundColor": "#EDE5D9",
        "theme.textColor": "#1D140F",
    }.items():
        st._config.set_option(_opt, _val)
except Exception:
    pass

st.set_page_config(page_title="RoastLedger", page_icon="☕", layout="wide")

DATA_PATH = "data/processed/coffees_clean_full.csv"
SERVING = ["Semua", "Black / Filter", "With Milk / Espresso"]
SORTS = {
    "Rating tertinggi": ("rating", True),
    "Rating terendah": ("rating", False),
    "Harga termurah": ("100g_USD", False),
    "Harga termahal": ("100g_USD", True),
    "Nama A - Z": ("name", False),
    "Review terbaru": ("review_year", True),
}
SHELF_SORTS = {
    "Urutan simpan": None,
    "Rating tertinggi": ("rating", True),
    "Harga termurah": ("100g_USD", False),
    "Nama A - Z": ("name", False),
}
PER_PAGE = 12


# ============================ CATALOG ENGINE ============================
class CatalogEngine:
    """Mesin terpusat yang membangun seluruh indeks PSDA sekali saat startup."""

    def __init__(self, data_path):
        raw_df = pd.read_csv(data_path)
        self.columns = tuple(raw_df.columns)
        raw_records = raw_df.to_dict(orient="records")

        self.records, self.taste_meta = compute_taste_profiles(raw_records)
        self.audit, self.audit_meta = build_data_transparency_audit(self.records)
        self.aggregates, self.agg_meta = build_dashboard_aggregates(self.records)

        # 4. Hashing: ID Lookup O(1) & Inverted Hash Indexes
        self.id_table, self.id_meta = build_id_hash_table(self.records)
        self.roast_index, self.roast_idx_meta = build_inverted_index(self.records, "roast")
        self.serving_index, self.serving_idx_meta = build_inverted_index(self.records, "serving_type")
        self.brew_index, self.brew_idx_meta = build_inverted_index(self.records, "brew_method")
        self.country_index, self.country_idx_meta = build_inverted_index(self.records, "loc_country")
        self.tag_index, self.tag_idx_meta = build_inverted_index(self.records, "flavor_tags", is_multi_tag=True)

        # 5. Trees: AVL Tree (Rating), Binary Heap (Top-K & Best Value), General Tree (Origin)
        self.rating_avl = build_rating_avl(self.records)
        self.origin_tree = build_origin_tree(self.records)
        self.origin_leaf_count = count_tree_leaves_recursive(self.origin_tree)
        self.country_summaries, _ = merge_sort(
            tree_country_summaries_recursive(self.origin_tree),
            key="coffee_count",
            descending=True,
        )
        self.country_summary_table = HashTable(initial_capacity=67, max_load_factor=0.75)
        for summary in self.country_summaries:
            self.country_summary_table.put(summary["name"], summary)

        self.top_rated, self.top_rated_meta = heap_top_k(self.records, 3, key="rating")
        self.best_value, self.best_value_meta = heap_top_k(
            self.records,
            3,
            key_fn=lambda c: float(c["rating"]) / float(c["100g_USD"]) if float(c["100g_USD"]) > 0 else 0.0,
        )

        # 2 & 3. Sorting + Searching: Array terurut untuk Binary Range Search & ECDF
        by_price, _ = merge_sort(self.records, key="100g_USD", descending=False)
        self.price_pairs = [[float(c["100g_USD"]), c] for c in by_price]
        self.sorted_prices = [float(c["100g_USD"]) for c in by_price]

        by_year, _ = merge_sort(self.records, key="review_year", descending=False)
        self.year_pairs = [[int(c["review_year"]), c] for c in by_year]

        by_rating, _ = merge_sort(self.records, key="rating", descending=False)
        self.sorted_ratings = [float(c["rating"]) for c in by_rating]

        # Daftar opsi filter terurut (Insertion Sort)
        self.all_tags, _ = insertion_sort(self.tag_index.keys(), descending=False)
        self.brews, _ = insertion_sort(self.brew_index.keys(), descending=False)
        self.countries, _ = insertion_sort(self.country_index.keys(), descending=False)
        self.all_ids = [int(c["coffee_id"]) for c in self.records]

        # Hitung jumlah kopi dengan rasa tinggi (>= 4) dalam 1 pass
        taste_counts = HashTable(initial_capacity=11, max_load_factor=0.75)
        for k, _ in TASTES:
            taste_counts.put(k, 0)
        for c in self.records:
            for k, _ in TASTES:
                if c[k] >= 4:
                    taste_counts.put(k, taste_counts.get(k, 0) + 1)
        self.taste_high_counts = taste_counts


@st.cache_resource
def get_engine(data_path):
    return CatalogEngine(data_path)


ENGINE = get_engine(DATA_PATH)
R_MIN = int(ENGINE.audit["rating"]["min"])
R_MAX = int(ENGINE.audit["rating"]["max"])
P_MIN = float(ENGINE.audit["price"]["min"])
P_MAX = float(ENGINE.audit["price"]["max"])
Y_MIN = int(ENGINE.audit["year"]["min"])
Y_MAX = int(ENGINE.audit["year"]["max"])


# ============================ STATE ============================
FILTER_DEFAULTS = {
    "f_roast": [],
    "f_serving": "Semua",
    "f_brew": [],
    "f_country": [],
    "f_tags": [],
    "f_like": [],
    "f_avoid": [],
    "f_rating": (R_MIN, R_MAX),
    "f_year": (Y_MIN, Y_MAX),
    "f_pmin": P_MIN,
    "f_pmax": P_MAX,
    "f_sort": "Rating tertinggi",
}
DEFAULTS = {
    **FILTER_DEFAULTS,
    "page": "Beranda",
    "inspector": True,
    "wishlist": [],
    "compare_ids": [],
    "q": "",
    "q_roast": [],
    "q_tags": [],
    "q_limit": 12,
    "shelf_sort": "Urutan simpan",
    "target_rating": 95,
    "chain_id": int(ENGINE.records[0]["coffee_id"]),
    "chain_depth": 3,
}
for key, value in DEFAULTS.items():
    st.session_state[key] = st.session_state.get(key, value)


# ============================ HELPER ============================
def _safe_text(val, fallback=""):
    if val is None or val != val:
        return fallback
    bersih = rapikan(str(val))
    if bersih == "":
        return fallback
    return bersih


def esc(text):
    """Cegah '$' dan simbol markdown pada data merusak tampilan."""
    return re.sub(r"([\\`*_\[\]$#<>~|])", r"\\\1", _safe_text(text))


def money(value):
    return f"\\${float(value):,.2f}"


def agtron(value):
    if value is None or value != value:
        return "tidak valid"
    val = float(value)
    return str(int(val)) if 0 < val <= 150 else "tidak valid"


def get_coffee(cid):
    return ENGINE.id_table.get(int(cid))


def label_of(cid):
    c = get_coffee(cid)
    if c is None:
        return f"Kopi #{cid}"
    return f"{c['name']} ({c['roaster']}) #{cid}"


def toggle_wishlist(cid):
    items = list(st.session_state.wishlist)
    if ada_di_list(items, cid):
        items.remove(cid)
    else:
        items.append(cid)
    st.session_state.wishlist = items


def toggle_compare(cid):
    items = list(st.session_state.compare_ids)
    if ada_di_list(items, cid):
        items.remove(cid)
    else:
        if panjang(items) >= 2:
            removed = items.pop(0)
            old_c = get_coffee(removed)
            old_name = old_c["name"] if old_c is not None else f"#{removed}"
            st.toast(f"Slot banding penuh. '{old_name}' diganti.")
        items.append(cid)
    st.session_state.compare_ids = items


def inspector(text):
    if st.session_state.get("inspector", True):
        ui.inspector_strip(text)


def reset_filters():
    for key, value in FILTER_DEFAULTS.items():
        st.session_state[key] = value
    st.session_state.pop("price_note", None)


def fix_price():
    """Koreksi input harga di luar batas atau terbalik, lalu beri tahu pengguna."""
    low, high = float(st.session_state.f_pmin), float(st.session_state.f_pmax)
    new_low = potong_nilai(low, P_MIN, P_MAX)
    new_high = potong_nilai(high, P_MIN, P_MAX)
    notes = []
    if (new_low, new_high) != (low, high):
        notes.append(f"Harga di luar batas data disesuaikan ke rentang {money(P_MIN)} sampai {money(P_MAX)}.")
    if new_low > new_high:
        new_low, new_high = new_high, new_low
        notes.append("Harga minimum lebih besar dari maksimum, jadi nilainya ditukar.")
    st.session_state.f_pmin, st.session_state.f_pmax = new_low, new_high
    st.session_state.price_note = " ".join(notes)


def fix_target():
    value = st.session_state.target_rating
    fixed = int(potong_nilai(int(value), R_MIN, R_MAX))
    st.session_state.target_note = (
        f"Rating {value} di luar rentang data, disesuaikan ke {fixed}." if fixed != value else ""
    )
    st.session_state.target_rating = fixed


def paginate(items, key, signature, per_page=PER_PAGE):
    """Pagination dengan tombol agar nomor halaman tidak bisa salah diisi."""
    total_items = panjang(items)
    total_pages = nilai_maks(1, bulatkan_atas(total_items / per_page))
    if st.session_state.get(f"{key}_sig") != signature:
        st.session_state[f"{key}_sig"] = signature
        st.session_state[f"{key}_page"] = 1
    page = nilai_min(st.session_state.get(f"{key}_page", 1), total_pages)

    def go_to(n):
        st.session_state[f"{key}_page"] = n

    with st.container(key=f"pager_{key}"):
        left, mid, right = st.columns([1, 3, 1])
        left.button("Sebelumnya", key=f"{key}_prev", disabled=page <= 1, on_click=go_to, args=(page - 1,))
        mid.write(f"{total_items:,} kopi, halaman {page} dari {total_pages}")
        right.button("Berikutnya", key=f"{key}_next", disabled=page >= total_pages, on_click=go_to, args=(page + 1,))
    return items[(page - 1) * per_page : page * per_page]


def _union_index_buckets(index, keys):
    """Gabungkan bucket dari beberapa nilai pilihan (OR) tanpa duplikasi via HashTable."""
    seen = HashTable(initial_capacity=257, max_load_factor=0.75)
    out = []
    for k in keys:
        bucket = index.get(k)
        if bucket is None:
            continue
        for coffee in bucket:
            cid = int(coffee["coffee_id"])
            if not seen.contains(cid):
                seen.put(cid, True)
                out.append(coffee)
    return out


def _clean_export_records(coffees):
    cleaned = []
    for c in coffees:
        row = {}
        for k in c:
            if k != "_tags_list" and k != "_search_blob":
                row[k] = c[k]
        cleaned.append(row)
    return cleaned


# ============================ KOMPONEN ============================
def radar(coffees, axes):
    labels = [a[0] for a in axes]
    fig = go.Figure()
    for c in coffees:
        values = [float(c[a[1]]) for a in axes]
        fig.add_trace(
            go.Scatterpolar(
                r=values + values[:1],
                theta=labels + labels[:1],
                fill="toself",
                name=_safe_text(c.get("name"), "Kopi"),
            )
        )
    fig = theme.apply_light_theme(fig, height=340)
    fig.update_layout(
        showlegend=panjang(coffees) > 1,
        legend=dict(orientation="h", y=-0.12),
    )
    return fig


def radar_axes(coffees):
    """4 sumbu umum, sumbu ke-5 hanya jika semua kopi satu jenis sajian."""
    axes = [("Aroma", "aroma"), ("Body", "body"), ("Flavor", "flavor"), ("Aftertaste", "aftertaste")]
    kinds = []
    for c in coffees:
        st_type = c["serving_type"]
        if not ada_di_list(kinds, st_type):
            kinds.append(st_type)
    if panjang(kinds) == 1:
        if kinds[0] == "Black / Filter":
            axes.append(("Acidity", "acid"))
        elif kinds[0] == "With Milk / Espresso":
            axes.append(("With Milk", "with_milk"))
    return axes


@st.dialog("Detail Kopi", width="large")
def show_detail(cid):
    c = get_coffee(cid)
    if c is None:
        st.error("Data kopi tidak ditemukan.")
        return

    pct_rating, meta_ecdf_r = ecdf_percentile(ENGINE.sorted_ratings, float(c["rating"]))
    pct_price, meta_ecdf_p = ecdf_percentile(ENGINE.sorted_prices, float(c["100g_USD"]))

    st.subheader(esc(_safe_text(c.get("name"), "Kopi tanpa nama")))
    st.caption(
        esc(
            f"{_safe_text(c.get('roaster'), '-')} · "
            f"{_safe_text(c.get('location'), '-')}, {_safe_text(c.get('loc_country'), '-')} · "
            f"{_safe_text(c.get('review_date'), '-')}"
        )
    )

    a, b, d = st.columns(3)
    a.metric("Rating", f"{c['rating']}/100")
    b.metric("Harga / 100g", f"${c['100g_USD']:.2f}")
    d.metric("Roast", _safe_text(c.get("roast"), "-"))

    ui.ecdf_banner(pct_rating, pct_price)
    inspector(
        f"Hash Table ambil detail kopi #{cid} langsung dalam 1 langkah O(1). "
        f"Binary Search (ECDF) hitung posisi persentilnya dalam {meta_ecdf_r['steps']} + {meta_ecdf_p['steps']} langkah dari {meta_ecdf_r['total_items']:,} data."
    )

    left, right = st.columns(2)
    with left:
        ui.photo(ui.coffee_image(_safe_text(c.get("roast"), "Medium"), cid))
        st.plotly_chart(radar([c], radar_axes([c])))
    with right:
        o1 = _safe_text(c.get("origin_1"))
        o2 = _safe_text(c.get("origin_2"))
        origin_joined = f"{o1}, {o2}" if (o1 != "" and o2 != "") else (o1 or o2 or "Tidak tercatat")
        ui.spec_table([
            ("Asal biji", origin_joined),
            ("Jenis sajian", _safe_text(c.get("serving_type"), "-")),
            ("Cocok dengan susu", "Ya" if c.get("is_milk_friendly") else "Tidak"),
            ("Rekomendasi seduh", _safe_text(c.get("brew_method"), "-")),
            ("Tag rasa", _safe_text(c.get("flavor_tags"), "Tidak tercatat")),
            ("Agtron (biji / bubuk)", f"{agtron(c.get('agtron_whole'))} / {agtron(c.get('agtron_ground'))}"),
        ])
        st.markdown("**Profil rasa (skala 1 sampai 5)**")
        st.markdown(ui.taste_bars_html(c), unsafe_allow_html=True)
        st.caption("Asam memakai skor juri (jika tersedia), sangrai, dan catatan rasa; pahit dan manis adalah estimasi.")

    st.write(f"**Ringkasan:** {esc(_safe_text(c.get('desc_3'), 'Ringkasan ulasan belum tersedia.'))}")
    with st.expander("Catatan rasa", expanded=True):
        st.write(esc(_safe_text(c.get("desc_1"), "Catatan rasa tidak tersedia.")))
    with st.expander("Cerita kebun dan roaster"):
        st.write(esc(_safe_text(c.get("desc_2"), "Cerita kebun tidak tersedia.")))

    x, y = st.columns(2)
    saved = ada_di_list(st.session_state.wishlist, cid)
    compared = ada_di_list(st.session_state.compare_ids, cid)
    if x.button(
        "Hapus dari Rak" if saved else "Simpan ke Rak",
        key="dlg_save",
        on_click=toggle_wishlist,
        args=(cid,),
    ):
        st.session_state.reopen = cid
        st.rerun()
    if y.button(
        "Batal Bandingkan" if compared else "Bandingkan",
        key="dlg_cmp",
        on_click=toggle_compare,
        args=(cid,),
    ):
        st.session_state.reopen = cid
        st.rerun()


def card(c, prefix, highlight_terms=None):
    cid = int(c["coffee_id"])
    with st.container(border=True, key=f"card_{prefix}_{cid}"):
        st.markdown(ui.cupping_card_html(c, highlight_terms=highlight_terms), unsafe_allow_html=True)
        a, b, d = st.columns(3)
        if a.button("Detail", key=f"{prefix}_d_{cid}"):
            show_detail(cid)
        b.button(
            "Tersimpan" if ada_di_list(st.session_state.wishlist, cid) else "Simpan",
            key=f"{prefix}_w_{cid}",
            on_click=toggle_wishlist,
            args=(cid,),
        )
        d.button(
            "Dipilih" if ada_di_list(st.session_state.compare_ids, cid) else "Banding",
            key=f"{prefix}_c_{cid}",
            on_click=toggle_compare,
            args=(cid,),
        )


def grid(items, prefix, highlight_terms=None):
    n = panjang(items)
    i = 0
    while i < n:
        cols = st.columns(3)
        j = 0
        while j < 3 and (i + j) < n:
            with cols[j]:
                card(items[i + j], prefix, highlight_terms=highlight_terms)
            j += 1
        i += 3


# ============================ HALAMAN ============================
FEATURES = [
    (
        "Cari Kopi",
        "Cari Kopi",
        ui.CUP,
        "Cari nama kopi, roaster, asal biji, atau tag rasa dengan Linear Search dan quick-filter Hash Index.",
    ),
    (
        "Katalog",
        "Katalog",
        ui.TOOLS,
        "Saring koleksi berdasarkan tingkat sangrai, rasa, harga, rating, dan tahun memakai AVL Tree dan Binary Search.",
    ),
    (
        "Jelajah",
        "Jelajah",
        ui.BREWING,
        "Telusuri pohon negara roaster, ikuti rantai rasa rekursif, atau cari kopi dengan rating terdekat.",
    ),
    (
        "Rak Saya",
        "Rak Saya",
        ui.LATTES,
        "Simpan kopi pilihan, urutkan dengan Insertion Sort, lalu ekspor daftar sebagai file CSV.",
    ),
    (
        "Bandingkan",
        "Bandingkan",
        ui.CHEERS,
        "Letakkan dua kopi berdampingan untuk membandingkan radar sensorik, persentil ECDF, harga, dan asalnya.",
    ),
]
ROAST_NOTES = {
    "Light": ui.BLACK,
    "Medium-Light": ui.CUP,
    "Medium": ui.GRIND,
    "Medium-Dark": ui.ESPRESSO,
    "Dark": ui.BEANS,
}


def open_roast(roast):
    reset_filters()
    st.session_state.f_roast = [roast]
    ui.go("Katalog")


def open_taste(label):
    reset_filters()
    st.session_state.f_like = [label]
    st.session_state.f_sort = "Rating tertinggi"
    ui.go("Katalog")


def dashboard():
    audit = ENGINE.audit
    agg = ENGINE.aggregates

    ui.section(
        "Dashboard koleksi",
        "Ringkasan 2.032 ulasan kopi spesialti: sebaran sangrai, hubungan harga dan skor, serta profil rasa per kategori.",
        "data",
    )

    a, b, c, d = st.columns(4)
    a.metric("Total kopi", f"{audit['total_records']:,}")
    b.metric("Roaster / Negara", f"{audit['unique_roasters']} / {audit['unique_countries']}")
    c.metric("Rata-rata rating", f"{audit['rating']['mean']:.2f}")
    d.metric("Rata-rata harga / 100g", f"${audit['price']['mean']:.2f}")
    st.caption(
        f"Rentang rating {R_MIN} sampai {R_MAX} (median {audit['rating']['median']:.0f}), "
        f"harga {money(P_MIN)} sampai {money(P_MAX)} per 100g (median {money(audit['price']['median'])}), "
        f"tahun ulasan {Y_MIN} sampai {Y_MAX}."
    )
    inspector(
        f"Dashboard dihitung manual dari {ENGINE.agg_meta['total_items']:,} kopi memakai Hash Table (pengelompokan), "
        f"Merge Sort (urut tahun), dan Korelasi Pearson ({ENGINE.agg_meta['time_ms']:.2f} ms)."
    )

    t1, t2, t3 = st.tabs(["Ringkasan", "Harga dan Kualitas", "Profil Rasa"])
    with t1:
        left, right = st.columns(2)
        roast_df = pd.DataFrame(agg["roast_distribution"])
        roast_df.columns = ["Roast", "Jumlah"]
        fig_roast = px.bar(
            roast_df,
            x="Roast",
            y="Jumlah",
            text="Jumlah",
            color="Roast",
            color_discrete_map=theme.ROAST_COLORS_DARK,
            title="Distribusi tingkat sangrai",
        )
        fig_roast.update_layout(showlegend=False)
        left.plotly_chart(theme.apply_dark_theme(fig_roast, height=300))

        serving_df = pd.DataFrame(agg["serving_distribution"])
        serving_df.columns = ["Sajian", "Jumlah"]
        fig_serv = px.pie(
            serving_df,
            names="Sajian",
            values="Jumlah",
            hole=0.58,
            title="Komposisi jenis sajian",
        )
        right.plotly_chart(theme.apply_dark_theme(fig_serv, height=300))

        trend_df = pd.DataFrame(agg["yearly_trend"])
        trend_df.columns = ["Tahun", "Rata-rata rating", "Jumlah ulasan"]
        left, right = st.columns(2)
        fig_rate = px.line(
            trend_df,
            x="Tahun",
            y="Rata-rata rating",
            markers=True,
            title="Rata-rata rating per tahun",
        )
        left.plotly_chart(theme.apply_dark_theme(fig_rate, height=285))

        fig_vol = px.bar(
            trend_df,
            x="Tahun",
            y="Jumlah ulasan",
            title="Jumlah ulasan per tahun",
        )
        right.plotly_chart(theme.apply_dark_theme(fig_vol, height=285))

    with t2:
        scatter_rows = []
        for item in ENGINE.records:
            scatter_rows.append({
                "100g_USD": item["100g_USD"],
                "rating": item["rating"],
                "roast": item["roast"],
                "name": item["name"],
                "roaster": item["roaster"],
            })
        scatter_df = pd.DataFrame(scatter_rows)
        fig_scatter = px.scatter(
            scatter_df,
            x="100g_USD",
            y="rating",
            color="roast",
            category_orders={"roast": ROAST_ORDER},
            color_discrete_map=theme.ROAST_COLORS_DARK,
            log_x=True,
            hover_data=["name", "roaster"],
            title="Harga per 100g (skala log) terhadap rating",
        )
        st.plotly_chart(theme.apply_dark_theme(fig_scatter, height=340))

        corr_rows = []
        for row in agg["price_correlations"]:
            corr_rows.append({"Atribut": row["metric"], "Korelasi Pearson": round(row["correlation"], 2)})
        st.write("Korelasi Pearson manual antara harga dan skor sensorik (0 berarti tidak berkorelasi, 1 berarti searah):")
        st.dataframe(pd.DataFrame(corr_rows), hide_index=True)

    with t3:
        def _round_sensory_table(rows, label_col, header_name):
            formatted = []
            for r in rows:
                out = {header_name: r[label_col]}
                for col in SENSORY_COLS:
                    out[col] = round(r[col], 2) if r[col] is not None else None
                formatted.append(out)
            return pd.DataFrame(formatted)

        st.write("**Rata-rata skor sensorik per tingkat sangrai**")
        st.dataframe(_round_sensory_table(agg["sensory_by_roast"], "roast", "Roast"), hide_index=True)
        st.write("**Rata-rata skor sensorik per jenis sajian**")
        st.dataframe(_round_sensory_table(agg["sensory_by_serving"], "serving_type", "Sajian"), hide_index=True)
        st.caption("Sel kosong menandakan atribut tersebut tidak dinilai juri pada kategori itu (nilai mentah 0 dikeluarkan dari rata-rata).")

        taste_rows = []
        for r in agg["taste_by_roast"]:
            taste_rows.append({
                "Roast": r["roast"],
                "Asam": round(r["asam"], 2),
                "Pahit": round(r["pahit"], 2),
                "Manis": round(r["manis"], 2),
            })
        st.write("**Rata-rata profil asam, pahit, manis per tingkat sangrai (1 sampai 5)**")
        st.dataframe(pd.DataFrame(taste_rows), hide_index=True)


def transparency_section():
    audit = ENGINE.audit
    comp = audit["completeness"]
    id_stats = ENGINE.id_table.stats()
    tag_stats = ENGINE.tag_index.stats()
    avl_stats = ENGINE.rating_avl.stats()

    with st.container(key="transparency_panel"):
        st.markdown(
            "<div class='transparency-head'>"
            "<span class='transparency-badge'>TRANSPARANSI DATA</span>"
            f"<span class='transparency-note'>Sumber: arsip Coffee Review ({Y_MIN} sampai {Y_MAX}, {audit['total_records']:,} ulasan asli)</span>"
            "</div>",
            unsafe_allow_html=True,
        )

        ui.trust_summary_cards([
            (
                "100% Data Asli",
                f"Semua angka berasal dari {audit['total_records']:,} ulasan Coffee Review ({Y_MIN} sampai {Y_MAX}), tanpa ulasan buatan.",
            ),
            (
                "Jujur Soal Estimasi",
                "Skor asam memakai nilai juri jika ada. Skor pahit dan manis diestimasi secara terbuka dari sangrai dan catatan rasa.",
            ),
            (
                "5 Materi PSDA Manual",
                "Recursion, Sorting, Searching, Hashing, dan Trees ditulis manual dari nol tanpa fungsi bawaan pengolah list.",
            ),
        ])

        t1, t2, t3 = st.tabs([
            "(01) Sumber dan Kualitas Data",
            "(02) Cara Hitung Asam, Pahit, dan Manis",
            "(03) Pemakaian 5 Materi PSDA",
        ])
        with t1:
            st.write(
                f"Tabel di bawah merangkum kondisi asli {audit['total_records']:,} data kopi. "
                "Nilai tengah (median) dan sebaran dihitung sekali jalan memakai Quickselect dan rumus rata-rata bertahap (Welford)."
            )
            stat_rows = [
                (
                    "Rating Juri (skala 0 sampai 100)",
                    f"Terendah {audit['rating']['min']:.0f} | Tengah {audit['rating']['median']:.0f} | Tertinggi {audit['rating']['max']:.0f}",
                    f"Rata-rata {audit['rating']['mean']:.2f} (simpangan baku {audit['rating']['std']:.2f}; 90% kopi di bawah {audit['rating']['p90']:.0f})",
                ),
                (
                    "Harga per 100g (USD)",
                    f"Termurah ${audit['price']['min']:.2f} | Tengah ${audit['price']['median']:.2f} | Termahal ${audit['price']['max']:.2f}",
                    f"Rata-rata ${audit['price']['mean']:.2f} (90% kopi di bawah ${audit['price']['p90']:.2f})",
                ),
            ]
            ui.editorial_list(stat_rows)

            audit_rows = [
                (
                    "Skor Acid (Kopi Hitam / Filter)",
                    f"{comp['black_with_acid']:,} dari {comp['black_total']:,} lengkap",
                    "Kopi susu / espresso tidak dinilai keasamannya oleh juri sehingga tertulis 0.",
                ),
                (
                    "Skor With Milk (Espresso / Susu)",
                    f"{comp['milk_with_score']:,} dari {comp['milk_total']:,} lengkap",
                    "Nilai 0 dikeluarkan saat menghitung rata-rata supaya angka tidak turun palsu.",
                ),
                (
                    "Warna Sangrai Agtron (Biji Utuh)",
                    f"{comp['agtron_whole_valid']:,} dari {audit['total_records']:,} valid",
                    f"{comp['agtron_whole_invalid']} data di luar batas 1 sampai 150 ditandai tidak valid.",
                ),
                (
                    "Catatan Rasa Tertulis (desc_1)",
                    f"{audit['total_records'] - comp['missing_desc_count']:,} dari {audit['total_records']:,} terisi",
                    "Dipakai untuk mencocokkan kata kunci aroma dan rasa.",
                ),
            ]
            ui.editorial_list(audit_rows)
            inspector(
                f"Audit 1-pass (Welford + Quickselect + Hash Table) memeriksa {ENGINE.audit_meta['total_items']:,} data "
                f"dalam {ENGINE.audit_meta['time_ms']:.2f} ms."
            )

        with t2:
            st.write(
                "Dataset asli hanya menyediakan skor Acid, belum ada kolom Pahit dan Manis. "
                "Supaya profil rasa tetap bisa dibandingkan, ketiga skor dihitung dengan aturan sederhana di bawah, "
                "lalu diurutkan dengan Merge Sort untuk dibagi rata ke skala 1 sampai 5."
            )
            formula_rows = [
                (
                    "Asam (skor 1 sampai 5)",
                    "Skor juri + tingkat sangrai + kata kunci",
                    "Skor Acid juri (jika dinilai) ditambah bobot roast terang dan kata seperti citrus, bright, atau berry.",
                ),
                (
                    "Pahit (estimasi 1 sampai 5)",
                    "Tingkat sangrai + Agtron bubuk + kata kunci",
                    "Roast lebih gelap (Agtron rendah) dan kata seperti bitter, smoky, atau dark chocolate menaikkan skor.",
                ),
                (
                    "Manis (estimasi 1 sampai 5)",
                    "Kata kunci rasa + tag rasa",
                    "Dihitung dari kemunculan kata manis seperti honey, caramel, syrupy, atau brown sugar pada ulasan.",
                ),
            ]
            ui.editorial_list(formula_rows)

        with t3:
            psda_rows = [
                (
                    "1. Recursion (Rekursi)",
                    f"Pohon {ENGINE.origin_leaf_count:,} kopi di {panjang(ENGINE.country_summaries)} negara",
                    "Menghitung jumlah kopi di Pohon Roaster dan mencari Rantai Rasa mirip secara berantai di halaman Jelajah.",
                ),
                (
                    "2. Sorting (Pengurutan)",
                    "Merge Sort, Insertion Sort, Quickselect",
                    "Merge Sort mengurutkan ribuan data Katalog dengan stabil; Insertion Sort mengurutkan Rak Saya yang kecil; Quickselect mencari nilai tengah.",
                ),
                (
                    "3. Searching (Pencarian)",
                    f"Linear Search + Binary Search (~11 langkah)",
                    "Linear Search mencocokkan teks di Cari Kopi; Binary Search menyaring rentang harga/tahun Katalog dan menghitung persentil ECDF.",
                ),
                (
                    "4. Hashing (Tabel Hash)",
                    f"Hash Table (m={id_stats['capacity']}, load={id_stats['load_factor']:.2f}, tabrakan={id_stats['collisions']})",
                    f"Mengambil detail kopi via ID dalam O(1), mempercepat filter {tag_stats['size']} tag rasa lewat Inverted Hash Index, dan mengelompokkan chart.",
                ),
                (
                    "5. Trees (Pohon & Heap)",
                    f"AVL tinggi={avl_stats['height']} ({avl_stats['rotations'] if 'rotations' in avl_stats else avl_stats['total_rotations']} rotasi) | Heap Top-3",
                    "AVL Tree menyaring rentang dan mencari rating terdekat; Binary Heap mengambil Top-3 tanpa mengurutkan semua data.",
                ),
            ]
            ui.editorial_list(psda_rows)


def page_home():
    audit = ENGINE.audit
    with st.container(key="hero"):
        st.markdown(
            "<div class='hero-title'>Temukan kopi yang pas di lidahmu.</div>"
            f"<div class='hero-sub'>Arsip {audit['total_records']:,} ulasan kopi spesialti ({Y_MIN} sampai {Y_MAX}) "
            "lengkap dengan profil rasa, harga per 100g, cerita asal biji, dan mesin algoritma PSDA manual tanpa pustaka analitik.</div>",
            unsafe_allow_html=True,
        )
        with st.container(horizontal=True):
            st.button("Cari kopi sekarang", type="primary", on_click=ui.go, args=("Cari Kopi",), key="hero_search")
            st.button("Buka katalog", on_click=ui.go, args=("Katalog",), key="hero_catalog")
        st.markdown(
            "<div class='hero-stats'>"
            f"<div class='hero-stat-item'><span class='hero-stat-val'>{audit['total_records']:,}</span>"
            "<span class='hero-stat-label'>ulasan kopi terverifikasi</span></div>"
            f"<div class='hero-stat-item'><span class='hero-stat-val'>{audit['unique_roasters']}</span>"
            "<span class='hero-stat-label'>roaster tercatat</span></div>"
            f"<div class='hero-stat-item'><span class='hero-stat-val'>{audit['unique_countries']}</span>"
            "<span class='hero-stat-label'>negara roaster</span></div>"
            f"<div class='hero-stat-item'><span class='hero-stat-val'>{audit['rating']['mean']:.2f}</span>"
            "<span class='hero-stat-label'>rata-rata rating</span></div>"
            "</div>",
            unsafe_allow_html=True,
        )

    ui.section("Apa yang bisa kamu lakukan", "Lima alat untuk mencari, menyaring, dan membandingkan kopi.")
    for start in (0, 3):
        cols = st.columns(3)
        i = 0
        while i < 3:
            idx = start + i
            if idx < panjang(FEATURES):
                title, page, image, text = FEATURES[idx]
                with cols[i], st.container(border=True, key=f"feat_{idx}"):
                    ui.photo(ui.img(image, 600))
                    st.markdown(
                        f"<div class='feat-title'>{ui.html_esc(title)}</div>"
                        f"<div class='feat-text'>{ui.html_esc(text)}</div>",
                        unsafe_allow_html=True,
                    )
                    st.button(f"Buka {title}", key=f"go_{page}", on_click=ui.go, args=(page,))
            i += 1

    ui.section("Pilih tingkat sangrai", "Klik salah satu untuk membuka katalog dengan filter roast tersebut.")
    roast_cols = st.columns(5)
    idx = 0
    while idx < panjang(ROAST_ORDER):
        roast = ROAST_ORDER[idx]
        with roast_cols[idx]:
            ui.roast_preview_photo(ui.img(ROAST_NOTES[roast], 400))
            total = panjang(ENGINE.roast_index.get(roast, []))
            st.button(f"{roast} ({total})", key=f"roast_{roast}", on_click=open_roast, args=(roast,))
        idx += 1

    ui.section("Pilih karakter rasa", "Tampilkan kopi dengan karakter rasa berikut paling menonjol (skor 4 sampai 5).")
    taste_cards = [
        ("asam", "Asam", "Cerah dan segar seperti buah atau citrus."),
        ("pahit", "Pahit", "Tegas dan pekat seperti cokelat hitam."),
        ("manis", "Manis", "Lembut seperti madu, karamel, atau gula merah."),
    ]
    taste_cols = st.columns(3)
    idx = 0
    while idx < panjang(taste_cards):
        key, label, text = taste_cards[idx]
        with taste_cols[idx], st.container(border=True, key=f"feat_taste_{key}"):
            st.markdown(
                f"<div class='feat-title'>Suka {huruf_kecil(label)}</div>"
                f"<div class='taste-text'>{ui.html_esc(text)}</div>",
                unsafe_allow_html=True,
            )
            st.button(
                f"Lihat kopi {huruf_kecil(label)} ({ENGINE.taste_high_counts.get(key, 0)})",
                key=f"taste_{key}",
                on_click=open_taste,
                args=(label,),
            )
        idx += 1

    with st.container(key="dash"):
        dashboard()

    ui.section("Pilihan teratas", "Tiga kopi dengan rating tertinggi yang diambil langsung memakai Binary Heap Top-K (tanpa mengurutkan semua data).")
    inspector(
        f"Binary Heap Top-K memilih {ENGINE.top_rated_meta['k']} rating tertinggi dari {ENGINE.top_rated_meta['total_items']:,} kopi "
        f"({ENGINE.top_rated_meta['sifts']} kali geser heap, {ENGINE.top_rated_meta['time_ms']:.2f} ms), jauh lebih hemat dari sort penuh."
    )
    grid(ENGINE.top_rated, "top")

    ui.section("Nilai terbaik per harga", "Tiga kopi dengan skor rating per dolar tertinggi (Binary Heap Top-K).")
    inspector(
        f"Binary Heap Top-K memilih {ENGINE.best_value_meta['k']} rasio Rating/USD tertinggi dari {ENGINE.best_value_meta['total_items']:,} kopi "
        f"({ENGINE.best_value_meta['sifts']} kali geser heap, {ENGINE.best_value_meta['time_ms']:.2f} ms)."
    )
    grid(ENGINE.best_value, "val")

    ui.section(
        "Transparansi data dan metodologi",
        "Penjelasan sederhana sumber dataset, kejujuran estimasi rasa, dan cara kerja 5 materi PSDA di RoastLedger.",
        "transparansi",
    )
    transparency_section()


def page_search():
    ui.banner(
        "Cari Kopi",
        "Cari berdasarkan nama, roaster, asal biji, atau tag rasa.",
        ui.CUP,
        [
            "Ketik kata kunci dan atau pilih quick-filter Hash Index di kotak pencarian.",
            "Linear Search memeriksa teks nama, roaster, asal, dan seluruh tag rasa (termasuk tag di dalam +1).",
            "Hasil diurutkan dari rating tertinggi memakai Merge Sort, dan tag yang dicari langsung ditampilkan.",
        ],
    )
    with st.container(border=True, key="search_box"):
        r1a, r1b = st.columns([4, 1])
        query = r1a.text_input(
            "Nama, roaster, asal, atau rasa",
            key="q",
            max_chars=60,
            placeholder="contoh: ethiopia, geisha, bergamot, chocolate berry",
        )
        limit = r1b.selectbox("Hasil per halaman", [12, 24, 48], key="q_limit")
        r2a, r2b = st.columns(2)
        q_roast = r2a.multiselect("Quick-filter Roast (Hash Index)", ROAST_ORDER, key="q_roast")
        q_tags = r2b.multiselect("Quick-filter Rasa (Hash Index)", ENGINE.all_tags, key="q_tags")

    clean_q = rapikan(query)
    has_quick = panjang(q_roast) > 0 or panjang(q_tags) > 0

    if clean_q == "" and not has_quick:
        st.info("Ketik kata kunci atau pilih quick-filter di atas. Tag rasa yang tersedia: " + ", ".join(ENGINE.all_tags))
        return
    if clean_q != "" and panjang(clean_q) < 2:
        st.warning("Kata kunci terlalu pendek. Ketik minimal 2 huruf.")
        return

    pool = ENGINE.records
    notes = []
    if has_quick:
        hash_lists = []
        if panjang(q_roast) > 0:
            hash_lists.append(_union_index_buckets(ENGINE.roast_index, q_roast))
        for tag in q_tags:
            hash_lists.append(ENGINE.tag_index.get(tag, []))
        pool, meta_hash = hash_intersect(hash_lists)
        notes.append(f"Hash Index saring cepat menjadi {meta_hash['matched']:,} kandidat ({meta_hash['time_ms']:.2f} ms)")

    if clean_q != "":
        found, meta_lin = linear_search(pool, clean_q)
        notes.append(
            f"Linear Search pindai {meta_lin['total_scanned']:,} kopi -> {meta_lin['total_matched']:,} cocok "
            f"({meta_lin['time_ms']:.2f} ms)"
        )
    else:
        found = pool

    results, meta_sort = merge_sort(found, key="rating", descending=True)
    notes.append(f"Merge Sort urutkan {meta_sort['total_items']:,} hasil berdasarkan rating ({meta_sort['time_ms']:.2f} ms)")
    inspector(" | ".join(notes))

    if panjang(results) == 0:
        st.warning(
            "Tidak ada kopi yang cocok. Periksa ejaan kata kunci (pencarian bersifat eksak, misal 'chocolate') "
            "atau kurangi kombinasi filter."
        )
        return

    highlight_terms = pecah(huruf_kecil(clean_q), " ") if clean_q != "" else []
    for tag in q_tags:
        highlight_terms.append(tag)

    grid(
        paginate(results, "search", (clean_q, str(q_roast), str(q_tags), limit), limit),
        "search",
        highlight_terms=highlight_terms,
    )


def page_catalog():
    ui.banner(
        "Katalog",
        "Saring seluruh koleksi kopi sesuai selera dan anggaran.",
        ui.TOOLS,
        [
            "Atur filter roast, tag rasa, rating, tahun, atau rentang harga.",
            "Pilih urutan berdasarkan rating, harga, nama, tahun, atau karakter rasa.",
            "Tekan Reset filter kapan saja untuk mengembalikan semua pilihan.",
        ],
    )
    s = st.session_state
    taste_labels = [label for _, label in TASTES]

    with st.expander("Filter katalog", expanded=True):
        st.caption("Kolom yang dibiarkan kosong berarti semua nilai diikutkan.")
        a, b, c = st.columns(3)
        a.multiselect("Roast", ROAST_ORDER, key="f_roast")
        b.multiselect("Metode seduh", ENGINE.brews, key="f_brew")
        c.multiselect("Negara roaster", ENGINE.countries, key="f_country")
        a, b, c = st.columns(3)
        a.multiselect("Rasa (harus punya semua)", ENGINE.all_tags, key="f_tags")
        b.multiselect("Suka rasa (skor 4 sampai 5)", taste_labels, key="f_like", help="Menampilkan kopi dengan skor rasa tinggi.")
        c.radio("Jenis sajian", SERVING, key="f_serving")
        a, _, _ = st.columns(3)
        a.multiselect("Hindari rasa (skor 1 sampai 2)", taste_labels, key="f_avoid", help="Menampilkan kopi dengan skor rasa rendah.")
        a, b = st.columns(2)
        a.slider(f"Rating ({R_MIN} sampai {R_MAX})", R_MIN, R_MAX, key="f_rating")
        b.slider(f"Tahun review ({Y_MIN} sampai {Y_MAX})", Y_MIN, Y_MAX, key="f_year")
        a, b, c = st.columns(3)
        a.number_input("Harga minimum (USD / 100g)", step=1.0, format="%.2f", key="f_pmin", on_change=fix_price)
        b.number_input("Harga maksimum (USD / 100g)", step=1.0, format="%.2f", key="f_pmax", on_change=fix_price)
        c.selectbox("Urutkan", list(SORTS), key="f_sort")
        st.caption(
            f"Rentang harga di data: {money(P_MIN)} sampai {money(P_MAX)}. "
            f"90% kopi berada di bawah {money(ENGINE.audit['price']['p90'])}."
        )
        if s.get("price_note"):
            st.warning(s.price_note)
        st.button("Reset filter", on_click=reset_filters)

    rating_pool, meta_avl = ENGINE.rating_avl.range_query(*s.f_rating)
    year_pool, meta_year = binary_range_search(ENGINE.year_pairs, s.f_year[0], s.f_year[1])
    price_pool, meta_price = binary_range_search(ENGINE.price_pairs, s.f_pmin, s.f_pmax)

    pools = [rating_pool, year_pool]
    if panjang(s.f_roast) > 0:
        pools.append(_union_index_buckets(ENGINE.roast_index, s.f_roast))
    if s.f_serving != "Semua":
        pools.append(ENGINE.serving_index.get(s.f_serving, []))
    if panjang(s.f_brew) > 0:
        pools.append(_union_index_buckets(ENGINE.brew_index, s.f_brew))
    if panjang(s.f_country) > 0:
        pools.append(_union_index_buckets(ENGINE.country_index, s.f_country))
    for tag in s.f_tags:
        pools.append(ENGINE.tag_index.get(tag, []))

    base_candidates, meta_hash = hash_intersect(pools)

    clash = []
    for item in s.f_like:
        if ada_di_list(s.f_avoid, item):
            clash.append(item)
    if panjang(clash) > 0:
        clash_sorted, _ = insertion_sort(clash, descending=False)
        st.warning(f"{', '.join(clash_sorted)} dipilih di Suka dan Hindari sekaligus. Hapus salah satunya.")

    label_key = HashTable(initial_capacity=11, max_load_factor=0.75)
    for k, label in TASTES:
        label_key.put(label, k)

    if panjang(s.f_like) == 0 and panjang(s.f_avoid) == 0:
        without_price = base_candidates
    else:
        without_price = []
        for x in base_candidates:
            ok = True
            for t in s.f_like:
                if x[label_key.get(t)] < 4:
                    ok = False
                    break
            if ok:
                for t in s.f_avoid:
                    if x[label_key.get(t)] > 2:
                        ok = False
                        break
            if ok:
                without_price.append(x)

    filtered, meta_price_join = hash_intersect([without_price, price_pool])

    sort_key, descending = SORTS[s.f_sort]
    items, meta_sort = merge_sort(filtered, key=sort_key, descending=descending)

    inspector(
        f"AVL Tree saring rentang rating {meta_avl['range']} ({meta_avl['nodes_visited']}/{meta_avl['total_nodes']} node, tinggi={meta_avl['tree_height']}) | "
        f"Binary Search saring tahun & harga ({meta_year['steps']}+{meta_price['steps']} langkah) | "
        f"Hash Intersection gabung irisan filter ({meta_hash['matched']:,} menjadi {meta_price_join['matched']:,} kopi) | "
        f"Merge Sort urutkan {meta_sort['total_items']:,} hasil ({meta_sort['time_ms']:.2f} ms)"
    )

    if panjang(items) == 0:
        if panjang(without_price) > 0:
            p_low = float(without_price[0]["100g_USD"])
            p_high = p_low
            for x in without_price:
                val = float(x["100g_USD"])
                p_low = nilai_min(p_low, val)
                p_high = nilai_maks(p_high, val)
            st.warning(
                f"Tidak ada kopi pada rentang harga ini. Untuk kombinasi filter lain yang aktif, "
                f"harga yang tersedia berkisar {money(p_low)} sampai {money(p_high)}."
            )
        else:
            st.warning("Kombinasi filter saat ini tidak memiliki data. Kurangi salah satu filter atau tekan Reset filter.")
        return

    signature = tuple(str(s[k]) for k in FILTER_DEFAULTS)
    grid(paginate(items, "catalog", signature), "catalog", highlight_terms=list(s.f_tags))


def page_explore():
    ui.banner(
        "Jelajah",
        "Tiga cara menelusuri koleksi tanpa harus hafal nama kopinya.",
        ui.BREWING,
        [
            "Pohon Roaster: pilih negara roaster lalu buka daftar kopinya secara bertingkat.",
            "Rantai Rasa: pilih satu kopi awal untuk melihat rekomendasi berantai yang mirip.",
            "Rating Terdekat: masukkan angka rating sasaran pada AVL Tree.",
        ],
    )
    t1, t2, t3 = st.tabs(["Pohon Roaster", "Rantai Rasa", "Cari Rating Terdekat"])

    with t1:
        st.caption("General Tree menyusun data menjadi 3 tingkat (Negara ke Roaster ke Kopi) dan menghitung jumlah kopi secara rekursif.")
        inspector(
            f"Rekursi pada General Tree: {panjang(ENGINE.country_summaries)} negara cabang dan "
            f"{ENGINE.origin_leaf_count:,} kopi daun, lalu roaster diurutkan memakai Merge Sort."
        )
        country_names = [s["name"] for s in ENGINE.country_summaries]
        country = st.selectbox(
            "Negara roaster (lokasi roaster, bukan negara asal biji)",
            country_names,
            format_func=lambda k: f"{k} ({ENGINE.country_summary_table.get(k)['coffee_count']} kopi)",
        )
        country_node = ENGINE.country_summary_table.get(country)["node"]
        roaster_nodes, _ = merge_sort(
            country_node.children,
            key=lambda n: panjang(n.payload),
            descending=True,
        )

        def render_origin_node(node):
            if panjang(node.children) == 0:
                with st.expander(f"{node.name} ({panjang(node.payload)} kopi)"):
                    for item in node.payload:
                        a, b = st.columns([5, 1])
                        a.write(f"{esc(item['name'])} | rating {item['rating']} | {money(item['100g_USD'])}")
                        if b.button("Detail", key=f"tree_{item['coffee_id']}"):
                            show_detail(int(item["coffee_id"]))
                return
            for child in node.children:
                render_origin_node(child)

        shown = paginate(roaster_nodes, "tree", country, 10)
        for roaster_node in shown:
            render_origin_node(roaster_node)

    with t2:
        st.caption("Fungsi rekursif mencari kopi berikutnya yang punya tag rasa terbanyak yang sama, dibantu Hash Index agar tidak memindai ulang semua data.")
        a, b = st.columns([3, 1])
        start = a.selectbox("Kopi awal (ketik untuk mencari)", ENGINE.all_ids, format_func=label_of, key="chain_id")
        depth = b.slider("Panjang rantai (1 sampai 4)", 1, 4, key="chain_depth")
        chain, meta = find_similar_flavor_chain(
            ENGINE.records,
            start,
            depth,
            id_table=ENGINE.id_table,
            tag_index=ENGINE.tag_index,
        )
        inspector(
            f"Rekursi Rantai Rasa + Inverted Hash Index: kedalaman {meta['depth_reached']}, "
            f"hanya memeriksa {meta['candidates_checked']} kandidat bertag sama ({meta['time_ms']:.2f} ms)."
        )
        if meta["depth_reached"] < depth:
            st.warning(f"Tidak ada lagi kopi bertag serupa di luar yang sudah dipilih; rantai berhenti di level {meta['depth_reached']}.")
        for step in chain:
            st.caption("Kopi awal" if step["level"] == 0 else f"Level {step['level']}")
            card(step["coffee"], f"chain{step['level']}")

    with t3:
        st.caption("AVL Tree menyeimbangkan cabang otomatis agar pencarian rating terdekat selalu berjalan dalam O(log n).")
        st.number_input(f"Target rating ({R_MIN} sampai {R_MAX})", step=1, key="target_rating", on_change=fix_target)
        if st.session_state.get("target_note"):
            st.warning(st.session_state.target_note)
        found, coffees, meta = ENGINE.rating_avl.find_closest_rating(st.session_state.target_rating)
        inspector(
            f"AVL Tree memeriksa {meta['nodes_visited']} dari {meta['total_nodes']} node rating "
            f"(tinggi pohon={meta['tree_height']}, total rotasi={meta['total_rotations']}, {meta['time_ms']:.2f} ms)."
        )
        st.write(f"Rating terdekat yang ditemukan: **{found}** ({panjang(coffees)} kopi)")
        grid(paginate(coffees, "bst", found), "bst")


def page_shelf():
    ui.banner(
        "Rak Saya",
        "Daftar kopi favorit yang kamu simpan selama sesi ini.",
        ui.LATTES,
        [
            "Tekan Simpan pada kartu kopi mana pun untuk menambahkannya.",
            "Urutkan isi rak dengan Insertion Sort atau unduh sebagai file CSV.",
            "Tekan Tersimpan untuk mengeluarkan kopi dari rak.",
        ],
    )
    ids = st.session_state.wishlist
    if panjang(ids) == 0:
        st.info("Rak masih kosong. Simpan kopi dari halaman Beranda, Cari Kopi, atau Katalog agar muncul di sini.")
        st.button("Buka Katalog", type="primary", on_click=ui.go, args=("Katalog",))
        return

    coffees = []
    for cid in ids:
        c = get_coffee(cid)
        if c is not None:
            coffees.append(c)

    a, b = st.columns([2, 1])
    a.caption("Daftar ID di sesi ini mengambil detail kopi dalam O(1) via Hash Table, lalu diurutkan dengan Insertion Sort.")
    shelf_sort = b.selectbox("Urutkan Rak (Insertion Sort)", list(SHELF_SORTS), key="shelf_sort")

    sort_spec = SHELF_SORTS[shelf_sort]
    if sort_spec is not None:
        coffees, meta_ins = insertion_sort(coffees, key=sort_spec[0], descending=sort_spec[1])
        inspector(
            f"Hash Table ambil {meta_ins['total_items']} kopi dalam O(1), lalu Insertion Sort mengurutkan "
            f"({meta_ins['shifts']} pergeseran, {meta_ins['time_ms']:.3f} ms)."
        )
    else:
        inspector(
            f"Hash Table ambil {panjang(coffees)} kopi tersimpan langsung lewat coffee_id dalam O(1) "
            "(pilih urutan di kanan untuk mengaktifkan Insertion Sort)."
        )

    table = pd.DataFrame(_clean_export_records(coffees))
    st.download_button("Unduh CSV", table.to_csv(index=False), "rak_kopi.csv", "text/csv")
    grid(paginate(coffees, "shelf", (panjang(coffees), shelf_sort)), "shelf")


def page_compare():
    ui.banner(
        "Bandingkan",
        "Lihat dua kopi berdampingan dari sisi skor sensorik, harga, dan asalnya.",
        ui.CHEERS,
        [
            "Pilih 2 kopi di kotak pencarian bawah, atau tekan Banding pada kartu.",
            "Amati bentuk grafik radar untuk melihat perbedaan karakter sajiannya.",
            "Cek tabel spesifikasi untuk membandingkan rating ECDF, harga, dan profil rasa.",
        ],
    )
    ids = st.multiselect(
        "Pilih 2 kopi (ketik untuk mencari)",
        ENGINE.all_ids,
        format_func=label_of,
        key="compare_ids",
        max_selections=2,
    )
    if panjang(ids) < 2:
        st.info(f"Terpilih {panjang(ids)} dari 2 kopi. Pilih satu lagi untuk melihat perbandingan lengkap.")
        return
    c1 = get_coffee(ids[0])
    c2 = get_coffee(ids[1])
    if c1 is None or c2 is None:
        st.error("Salah satu kopi tidak ditemukan.")
        return

    axes = radar_axes([c1, c2])
    st.plotly_chart(radar([c1, c2], axes))
    if panjang(axes) == 4:
        st.caption("Jenis sajian berbeda, jadi sumbu Acidity dan With Milk tidak ditampilkan di radar.")

    r1_pct, m1 = ecdf_percentile(ENGINE.sorted_ratings, float(c1["rating"]))
    r2_pct, m2 = ecdf_percentile(ENGINE.sorted_ratings, float(c2["rating"]))
    p1_pct, _ = ecdf_percentile(ENGINE.sorted_prices, float(c1["100g_USD"]))
    p2_pct, _ = ecdf_percentile(ENGINE.sorted_prices, float(c2["100g_USD"]))
    inspector(
        f"Hash Table ambil 2 kopi dalam O(1) | Binary Search (ECDF) hitung persentil rating dan harga "
        f"dalam {m1['steps'] + m2['steps']} langkah dari {m1['total_items']:,} data."
    )

    def column(c, r_pct, p_pct):
        taste_cols = []
        for k, _ in TASTES:
            taste_cols.append(f"{c[k]}/5 ({huruf_kecil(TASTE_LEVELS[c[k]])})")
        o1 = _safe_text(c.get("origin_1"))
        o2 = _safe_text(c.get("origin_2"))
        origin_text = f"{o1}, {o2}" if (o1 != "" and o2 != "") else (o1 or o2 or "Tidak tercatat")
        return [
            _safe_text(c.get("name"), "-"),
            _safe_text(c.get("roaster"), "-"),
            _safe_text(c.get("roast"), "-"),
            _safe_text(c.get("serving_type"), "-"),
            _safe_text(c.get("brew_method"), "-"),
            origin_text,
            f"{c['rating']} (persentil {r_pct:.1f}%)",
            f"${c['100g_USD']:.2f} (lebih hemat dari {100.0 - p_pct:.1f}%)",
            f"{agtron(c.get('agtron_whole'))} / {agtron(c.get('agtron_ground'))}",
            _safe_text(c.get("flavor_tags"), "Tidak tercatat"),
            *taste_cols,
        ]

    taste_headers = [label for _, label in TASTES]
    st.dataframe(
        pd.DataFrame({
            "Atribut": [
                "Nama",
                "Roaster",
                "Roast",
                "Sajian",
                "Seduh",
                "Asal",
                "Rating (ECDF)",
                "Harga / 100g (ECDF)",
                "Agtron",
                "Rasa",
                *taste_headers,
            ],
            "Kopi 1": column(c1, r1_pct, p1_pct),
            "Kopi 2": column(c2, r2_pct, p2_pct),
        }),
        hide_index=True,
    )


# ============================ NAVIGASI ============================
ui.inject_css()
ui.navbar()
ui.scroll_top_on_change()

{
    "Beranda": page_home,
    "Cari Kopi": page_search,
    "Katalog": page_catalog,
    "Jelajah": page_explore,
    "Rak Saya": page_shelf,
    "Bandingkan": page_compare,
}[st.session_state.page]()

st.markdown(
    "<div class='footer'><span><b>RoastLedger</b> · Katalog kopi spesialti dengan 5 algoritma PSDA manual</span>"
    "<span>Data: Coffee Review Archive · Foto: Unsplash</span></div>",
    unsafe_allow_html=True,
)
st.toggle("Algorithm Inspector (mode presentasi)", key="inspector")

reopen = st.session_state.pop("reopen", None)
if reopen is not None:
    show_detail(reopen)
