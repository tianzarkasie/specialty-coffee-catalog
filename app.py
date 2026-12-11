"""Koffee Craft - aplikasi katalog specialty coffee berbasis 5 materi PSDA."""
import re

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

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

# Paksa tema terang dari kode, agar tetap terbaca walau browser memakai mode gelap.
try:
    for _opt, _val in {
        "theme.base": "light",
        "theme.primaryColor": "#C4773B",
        "theme.backgroundColor": "#F8F2EA",
        "theme.secondaryBackgroundColor": "#EFE4D6",
        "theme.textColor": "#2A1810",
    }.items():
        st._config.set_option(_opt, _val)
except Exception:
    pass

st.set_page_config(page_title="Koffee Craft", page_icon="☕", layout="wide")

DATA_PATH = "data/processed/coffees_clean_full.csv"
SERVING = ["Semua", "Black / Filter", "With Milk / Espresso"]
SORTS = {
    "Rating tertinggi": ("rating", True),
    "Rating terendah": ("rating", False),
    "Harga termurah": ("100g_USD", False),
    "Harga termahal": ("100g_USD", True),
    "Nama A - Z": ("name", False),
    "Review terbaru": ("review_year", True),
    "Paling asam": ("asam", True),
    "Paling pahit": ("pahit", True),
    "Paling manis": ("manis", True),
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
def esc(text):
    """Cegah '$' dan simbol markdown pada data merusak tampilan."""
    return re.sub(r"([\\`*_\[\]$#<>~|])", r"\\\1", str(text))


def money(value):
    return f"\\${float(value):,.2f}"


def agtron(value):
    value = float(value)
    return str(int(value)) if 0 < value <= 150 else "tidak valid"


def dots(value):
    return "●" * int(value) + "○" * (5 - int(value))


def taste_line(c):
    bagian = []
    for key, label in TASTES:
        bagian.append(f"{label} {dots(c[key])}")
    return "   ".join(bagian)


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
            st.toast(f"Slot penuh. '{old_name}' diganti.")
        items.append(cid)
    st.session_state.compare_ids = items


def inspector(text):
    if st.session_state.get("inspector", True):
        st.info(f"Algorithm Inspector: {text}")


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
        notes.append(f"Harga di luar data, disesuaikan ke rentang {money(P_MIN)} sampai {money(P_MAX)}.")
    if new_low > new_high:
        new_low, new_high = new_high, new_low
        notes.append("Harga minimum lebih besar dari maksimum, jadi keduanya ditukar.")
    st.session_state.f_pmin, st.session_state.f_pmax = new_low, new_high
    st.session_state.price_note = " ".join(notes)


def fix_target():
    value = st.session_state.target_rating
    fixed = int(potong_nilai(int(value), R_MIN, R_MAX))
    st.session_state.target_note = (
        f"Rating {value} tidak ada di data, dipakai {fixed}." if fixed != value else ""
    )
    st.session_state.target_rating = fixed


def paginate(items, key, signature, per_page=PER_PAGE):
    """Pagination dengan tombol, sehingga nomor halaman tidak bisa salah diisi."""
    total_items = panjang(items)
    total_pages = nilai_maks(1, bulatkan_atas(total_items / per_page))
    if st.session_state.get(f"{key}_sig") != signature:
        st.session_state[f"{key}_sig"] = signature
        st.session_state[f"{key}_page"] = 1
    page = nilai_min(st.session_state.get(f"{key}_page", 1), total_pages)

    def go_to(n):
        st.session_state[f"{key}_page"] = n

    left, mid, right = st.columns([1, 3, 1])
    left.button("Sebelumnya", key=f"{key}_prev", disabled=page <= 1, on_click=go_to, args=(page - 1,))
    mid.write(f"{total_items:,} data, halaman {page} dari {total_pages}")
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
                name=c["name"],
            )
        )
    fig.update_layout(
        polar=dict(radialaxis=dict(range=[0, 10])),
        height=360,
        showlegend=panjang(coffees) > 1,
        legend=dict(orientation="h"),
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

    st.subheader(esc(c["name"]))
    st.caption(esc(f"{c['roaster']} | {c['location']}, {c['loc_country']} | {c['review_date']}"))
    a, b, d = st.columns(3)
    a.metric("Rating", f"{c['rating']}/100")
    b.metric("Harga / 100g", f"${c['100g_USD']:.2f}")
    d.metric("Roast", c["roast"])

    st.caption(
        f"Persentil ECDF: Rating >= {pct_rating:.1f}% koleksi | "
        f"Harga lebih hemat dari {100.0 - pct_price:.1f}% koleksi"
    )
    inspector(
        f"Hash O(1) lookup ID #{cid}. ECDF Binary Search: {meta_ecdf_r['steps']} + "
        f"{meta_ecdf_p['steps']} langkah pada {meta_ecdf_r['total_items']:,} data"
    )

    left, right = st.columns(2)
    with left:
        ui.photo(ui.coffee_image(c["roast"], cid))
        st.plotly_chart(radar([c], radar_axes([c])))
    with right:
        st.write(f"**Asal biji:** {esc(c['origin_1'])}, {esc(c['origin_2'])}")
        st.write(f"**Sajian:** {c['serving_type']}")
        st.write(f"**Cocok dengan susu:** {'Ya' if c['is_milk_friendly'] else 'Tidak'}")
        st.write(f"**Rekomendasi seduh:** {c['brew_method']}")
        st.write(f"**Rasa:** {esc(c['flavor_tags'])}")
        for key, label in TASTES:
            st.write(f"**{label}:** {dots(c[key])} {TASTE_LEVELS[c[key]]}")
        st.caption("Asam dari skor juri; pahit dan manis estimasi dari sangrai, Agtron, dan catatan rasa.")
        st.write(f"**Agtron (biji / bubuk):** {agtron(c['agtron_whole'])} / {agtron(c['agtron_ground'])}")

    st.write(f"**Ringkasan:** {esc(c['desc_3'])}")
    with st.expander("Catatan rasa", expanded=True):
        st.write(esc(c["desc_1"]))
    with st.expander("Cerita kebun dan roaster"):
        st.write(esc(c["desc_2"]))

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


def card(c, prefix):
    cid = int(c["coffee_id"])
    with st.container(border=True, key=f"card_{prefix}_{cid}"):
        ui.photo(ui.coffee_image(c["roast"], cid))
        st.markdown(f"**{esc(c['name'])}**")
        st.caption(esc(f"{c['roaster']} | {c['origin_2']}"))
        st.write(f"Rating {c['rating']} | {money(c['100g_USD'])} / 100g")
        st.caption(esc(f"{c['roast']} | {c['serving_type']} | {c['flavor_tags']}"))
        st.markdown(f"<div class='taste'>{taste_line(c)}</div>", unsafe_allow_html=True)
        st.write(esc(c["desc_3"]))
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


def grid(items, prefix):
    n = panjang(items)
    i = 0
    while i < n:
        cols = st.columns(3)
        j = 0
        while j < 3 and (i + j) < n:
            with cols[j]:
                card(items[i + j], prefix)
            j += 1
        i += 3


# ============================ HALAMAN ============================
FEATURES = [
    (
        "Cari Kopi",
        "Cari Kopi",
        ui.CUP,
        "Ketik nama, roaster, asal, atau rasa secara eksak, dilengkapi quick-filter instan berbasis Hash Index.",
    ),
    (
        "Katalog",
        "Katalog",
        ui.TOOLS,
        "Saring berdasarkan roast, rasa, harga, rating, dan tahun memakai AVL Tree, Binary Search, dan Hash Index.",
    ),
    (
        "Jelajah",
        "Jelajah",
        ui.BREWING,
        "Telusuri pohon negara roaster, ikuti rantai rasa rekursif, atau cari rating terdekat di AVL Tree.",
    ),
    (
        "Rak Saya",
        "Rak Saya",
        ui.LATTES,
        "Kumpulkan kopi favorit dengan lookup O(1), urutkan cepat dengan Insertion Sort, lalu unduh sebagai CSV.",
    ),
    (
        "Bandingkan",
        "Bandingkan",
        ui.CHEERS,
        "Pilih dua kopi berdampingan dan cek grafik radar, persentil ECDF, harga, rating, serta asalnya.",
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
    st.session_state.f_sort = f"Paling {huruf_kecil(label)}"
    ui.go("Katalog")


def dashboard():
    audit = ENGINE.audit
    agg = ENGINE.aggregates

    a, b, c, d = st.columns(4)
    a.metric("Total kopi", f"{audit['total_records']:,}")
    b.metric("Roaster / Negara", f"{audit['unique_roasters']} / {audit['unique_countries']}")
    c.metric("Rata-rata rating", f"{audit['rating']['mean']:.2f}")
    d.metric("Rata-rata harga / 100g", f"${audit['price']['mean']:.2f}")
    st.caption(
        f"Rentang data: rating {R_MIN} sampai {R_MAX} (median {audit['rating']['median']:.0f}), "
        f"harga {money(P_MIN)} sampai {money(P_MAX)} per 100g (median {money(audit['price']['median'])}), "
        f"tahun {Y_MIN} sampai {Y_MAX}."
    )
    inspector(
        f"{ENGINE.agg_meta['algorithm']}: agregasi {ENGINE.agg_meta['total_items']:,} kopi "
        f"dalam {ENGINE.agg_meta['time_ms']:.2f} ms"
    )

    t1, t2, t3 = st.tabs(["Ringkasan", "Harga vs Kualitas", "Profil Rasa"])
    with t1:
        left, right = st.columns(2)
        roast_df = pd.DataFrame(agg["roast_distribution"])
        roast_df.columns = ["Roast", "Jumlah"]
        left.plotly_chart(px.bar(roast_df, x="Roast", y="Jumlah", text="Jumlah", title="Distribusi roast"))

        serving_df = pd.DataFrame(agg["serving_distribution"])
        serving_df.columns = ["Sajian", "Jumlah"]
        right.plotly_chart(px.pie(serving_df, names="Sajian", values="Jumlah", hole=0.55, title="Jenis sajian"))

        trend_df = pd.DataFrame(agg["yearly_trend"])
        trend_df.columns = ["review_year", "rating", "jumlah"]
        left, right = st.columns(2)
        left.plotly_chart(px.line(trend_df, x="review_year", y="rating", markers=True, title="Rata-rata rating per tahun"))
        right.plotly_chart(px.bar(trend_df, x="review_year", y="jumlah", title="Jumlah ulasan per tahun"))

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
        st.plotly_chart(
            px.scatter(
                scatter_df,
                x="100g_USD",
                y="rating",
                color="roast",
                log_x=True,
                hover_data=["name", "roaster"],
                title="Harga per 100g (skala log) vs rating",
            )
        )
        corr_rows = []
        for row in agg["price_correlations"]:
            corr_rows.append({"skor": row["metric"], "korelasi": round(row["correlation"], 2)})
        st.write("Korelasi Pearson manual harga dengan skor (0 = tidak berhubungan, 1 = sangat searah):")
        st.dataframe(pd.DataFrame(corr_rows), hide_index=True)

    with t3:
        def _round_sensory_table(rows, label_col):
            formatted = []
            for r in rows:
                out = {label_col: r[label_col]}
                for col in SENSORY_COLS:
                    out[col] = round(r[col], 2) if r[col] is not None else None
                formatted.append(out)
            return pd.DataFrame(formatted)

        st.write("**Per tingkat sangrai**")
        st.dataframe(_round_sensory_table(agg["sensory_by_roast"], "roast"), hide_index=True)
        st.write("**Per jenis sajian**")
        st.dataframe(_round_sensory_table(agg["sensory_by_serving"], "serving_type"), hide_index=True)
        st.caption("Sel kosong berarti atribut tersebut tidak dinilai (nilai mentah = 0 diabaikan secara eksplisit).")

        taste_rows = []
        for r in agg["taste_by_roast"]:
            taste_rows.append({
                "roast": r["roast"],
                "Asam": round(r["asam"], 2),
                "Pahit": round(r["pahit"], 2),
                "Manis": round(r["manis"], 2),
            })
        st.write("**Rata-rata skor asam, pahit, manis per tingkat sangrai (1 sampai 5)**")
        st.dataframe(pd.DataFrame(taste_rows), hide_index=True)


def transparency_section():
    audit = ENGINE.audit
    comp = audit["completeness"]
    id_stats = ENGINE.id_table.stats()
    tag_stats = ENGINE.tag_index.stats()
    avl_stats = ENGINE.rating_avl.stats()

    t1, t2, t3 = st.tabs(["Audit Kualitas Data", "Formula Profil Rasa", "Peta & Metrik 5 Algoritma PSDA"])
    with t1:
        st.write(
            "Sumber dataset: **Coffee Review Specialty Coffee Archive** "
            f"(`data/processed/coffees_clean_full.csv`, {audit['total_records']:,} ulasan tahun {Y_MIN}–{Y_MAX}). "
            "Seluruh statistik di bawah dihitung dalam 1 pass manual memakai **Welford Running Mean/Std** dan **Quickselect**."
        )
        stat_rows = [
            {
                "Metrik": "Rating (0-100)",
                "Min": f"{audit['rating']['min']:.0f}",
                "Q1": f"{audit['rating']['q1']:.2f}",
                "Median": f"{audit['rating']['median']:.2f}",
                "Q3": f"{audit['rating']['q3']:.2f}",
                "P90": f"{audit['rating']['p90']:.2f}",
                "Max": f"{audit['rating']['max']:.0f}",
                "Mean ± Std (Welford)": f"{audit['rating']['mean']:.2f} ± {audit['rating']['std']:.2f}",
            },
            {
                "Metrik": "Harga / 100g (USD)",
                "Min": f"${audit['price']['min']:.2f}",
                "Q1": f"${audit['price']['q1']:.2f}",
                "Median": f"${audit['price']['median']:.2f}",
                "Q3": f"${audit['price']['q3']:.2f}",
                "P90": f"${audit['price']['p90']:.2f}",
                "Max": f"${audit['price']['max']:.2f}",
                "Mean ± Std (Welford)": f"${audit['price']['mean']:.2f} ± ${audit['price']['std']:.2f}",
            },
        ]
        st.dataframe(pd.DataFrame(stat_rows), hide_index=True)

        audit_rows = [
            {
                "Pemeriksaan": "Skor Acid Juri (Black / Filter)",
                "Terisi / Valid": f"{comp['black_with_acid']:,} / {comp['black_total']:,}",
                "Catatan": "Sajian With Milk / Espresso umumnya tidak dinilai acidity (nilai 0).",
            },
            {
                "Pemeriksaan": "Skor With Milk Juri (Espresso / Susu)",
                "Terisi / Valid": f"{comp['milk_with_score']:,} / {comp['milk_total']:,}",
                "Catatan": "Nilai 0 dikeluarkan dari rata-rata agar skor tidak terdistorsi.",
            },
            {
                "Pemeriksaan": "Agtron Whole Bean (0 < x <= 150)",
                "Terisi / Valid": f"{comp['agtron_whole_valid']:,} / {audit['total_records']:,}",
                "Catatan": f"{comp['agtron_whole_invalid']} entri di luar rentang valid ditandai 'tidak valid'.",
            },
            {
                "Pemeriksaan": "Agtron Ground (30 <= x <= 110)",
                "Terisi / Valid": f"{comp['agtron_ground_in_formula_range']:,} / {audit['total_records']:,}",
                "Catatan": "Dipakai sebagai sinyal objektif warna sangrai pada estimasi pahit.",
            },
            {
                "Pemeriksaan": "Kelengkapan Catatan Rasa (desc_1)",
                "Terisi / Valid": f"{audit['total_records'] - comp['missing_desc_count']:,} / {audit['total_records']:,}",
                "Catatan": f"{comp['missing_desc_count']} ulasan tanpa deskripsi.",
            },
        ]
        st.dataframe(pd.DataFrame(audit_rows), hide_index=True)
        inspector(f"{ENGINE.audit_meta['algorithm']}: {ENGINE.audit_meta['time_ms']:.2f} ms")

    with t2:
        st.write(
            "Kolom **Asam** memadukan skor juri, tingkat sangrai, dan catatan rasa; sedangkan **Pahit** dan **Manis** "
            "adalah **estimasi transparan** (bukan skor juri langsung) yang diubah ke skala 1–5 melalui "
            "*average percentile rank* manual berbasis **Merge Sort**."
        )
        formula_rows = []
        for doc in audit["taste_formula_docs"]:
            formula_rows.append({
                "Dimensi": doc["dimensi"],
                "Sumber Data": doc["sumber"],
                "Rumus": doc["rumus"],
                "Catatan": doc["catatan"],
            })
        st.dataframe(pd.DataFrame(formula_rows), hide_index=True)

    with t3:
        psda_rows = [
            {
                "Materi PSDA": "1. Recursion",
                "Struktur / Algoritma": "GeneralTree Traversal & Rantai Rasa Rekursif",
                "Pemakaian di Website": "Jelajah -> Pohon Roaster & Rantai Rasa; Merge Sort & AVL",
                "Metrik Aktual": f"{ENGINE.origin_leaf_count:,} daun di {panjang(ENGINE.country_summaries)} negara",
            },
            {
                "Materi PSDA": "2. Sorting",
                "Struktur / Algoritma": "Merge Sort (stabil), Insertion Sort, Quickselect (LCG)",
                "Pemakaian di Website": "Urut Katalog, urut Rak Saya, median/Q1/Q3/P90",
                "Metrik Aktual": f"Taste rank + sort stabil O(n log n); Quickselect O(n)",
            },
            {
                "Materi PSDA": "3. Searching",
                "Struktur / Algoritma": "Linear Search, Binary Range Search, ECDF Percentile",
                "Pemakaian di Website": "Cari Kopi, filter harga/tahun Katalog, badge persentil Detail",
                "Metrik Aktual": f"O(log n) pada {ENGINE.audit['total_records']:,} data terurut (~11 langkah)",
            },
            {
                "Materi PSDA": "4. Hashing",
                "Struktur / Algoritma": "HashTable (Separate Chaining + Horner) & InvertedHashIndex",
                "Pemakaian di Website": "Lookup ID O(1), quick-filter Cari, filter Katalog, Dashboard",
                "Metrik Aktual": (
                    f"ID table m={id_stats['capacity']}, α={id_stats['load_factor']:.2f}, "
                    f"collision={id_stats['collisions']}; Tag index {tag_stats['size']} tag"
                ),
            },
            {
                "Materi PSDA": "5. Trees",
                "Struktur / Algoritma": "RatingAVLTree (LL/RR/LR/RL), BinaryHeap Top-K, GeneralTreeNode",
                "Pemakaian di Website": "Range/closest rating AVL, Top-3 & Best Value Heap, Pohon Roaster",
                "Metrik Aktual": (
                    f"AVL height={avl_stats['height']} ({avl_stats['total_nodes']} node, "
                    f"{avl_stats['total_rotations']} rotasi); Heap Top-3 {ENGINE.top_rated_meta['sifts']} sifts"
                ),
            },
        ]
        st.dataframe(pd.DataFrame(psda_rows), hide_index=True)


def page_home():
    audit = ENGINE.audit
    with st.container(key="hero"):
        st.markdown(
            "<div class='hero-ghost'>SPECIALTY</div>"
            f"<div class='hero-kicker'>Arsip ulasan kopi spesialti {Y_MIN} - {Y_MAX}</div>"
            "<div class='hero-title'>Temukan kopi<br>yang pas di lidahmu.</div>"
            f"<div class='hero-sub'>{audit['total_records']:,} ulasan dengan profil rasa, harga, dan cerita asalnya. "
            "Cari, saring, dan bandingkan dalam satu tempat.</div>",
            unsafe_allow_html=True,
        )
        with st.container(horizontal=True):
            st.button("Cari kopi sekarang", type="primary", on_click=ui.go, args=("Cari Kopi",), key="hero_search")
            st.button("Lihat katalog", on_click=ui.go, args=("Katalog",), key="hero_catalog")
        st.markdown(
            "<div class='hero-stats'>"
            f"<div><b>{audit['total_records']:,}</b>kopi</div>"
            f"<div><b>{audit['unique_roasters']}</b>roaster</div>"
            f"<div><b>{audit['unique_countries']}</b>negara roaster</div>"
            f"<div><b>{audit['rating']['mean']:.2f}</b>rata-rata rating</div></div>"
            "<a class='scroll-cue' href='#fitur' target='_self'>Scroll ke bawah ↓</a>",
            unsafe_allow_html=True,
        )

    ui.section("Apa yang bisa kamu lakukan", "Lima fitur, pilih sesuai kebutuhanmu.", "fitur")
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
                        f"<div class='feat-title'>{title}</div><div class='feat-text'>{text}</div>",
                        unsafe_allow_html=True,
                    )
                    st.button(f"Buka {title}", key=f"go_{page}", on_click=ui.go, args=(page,))
            i += 1

    ui.section("Pilih tingkat sangrai", "Klik untuk langsung membuka katalog dengan roast tersebut.")
    roast_cols = st.columns(5)
    idx = 0
    while idx < panjang(ROAST_ORDER):
        roast = ROAST_ORDER[idx]
        with roast_cols[idx]:
            ui.photo(ui.img(ROAST_NOTES[roast], 400))
            total = panjang(ENGINE.roast_index.get(roast, []))
            st.button(f"{roast} ({total})", key=f"roast_{roast}", on_click=open_roast, args=(roast,))
        idx += 1

    ui.section("Pilih selera", "Langsung tampilkan kopi yang rasa ini paling menonjol.")
    taste_cards = [
        ("asam", "Asam", "Segar dan cerah, seperti buah dan citrus."),
        ("pahit", "Pahit", "Tegas dan pekat, seperti cokelat hitam."),
        ("manis", "Manis", "Lembut, seperti madu dan karamel."),
    ]
    taste_cols = st.columns(3)
    idx = 0
    while idx < panjang(taste_cards):
        key, label, text = taste_cards[idx]
        with taste_cols[idx], st.container(border=True, key=f"feat_taste_{key}"):
            st.markdown(
                f"<div class='feat-title'>Suka {huruf_kecil(label)}</div><div class='taste-text'>{text}</div>",
                unsafe_allow_html=True,
            )
            st.button(
                f"Kopi paling {huruf_kecil(label)} ({ENGINE.taste_high_counts.get(key, 0)})",
                key=f"taste_{key}",
                on_click=open_taste,
                args=(label,),
            )
        idx += 1

    ui.section("Dashboard data", "Gambaran seluruh koleksi: sebaran, harga vs kualitas, dan profil rasa.", "data")
    dashboard()

    ui.section("Pilihan teratas", "Tiga kopi dengan rating tertinggi (diambil dengan Binary Heap Top-K).")
    inspector(
        f"{ENGINE.top_rated_meta['algorithm']}: k={ENGINE.top_rated_meta['k']} dari "
        f"{ENGINE.top_rated_meta['total_items']:,} data ({ENGINE.top_rated_meta['sifts']} sifts, "
        f"{ENGINE.top_rated_meta['time_ms']:.2f} ms)"
    )
    grid(ENGINE.top_rated, "top")

    ui.section("Best value", "Tiga kopi dengan rasio rating per USD tertinggi (Binary Heap Top-K).")
    inspector(
        f"{ENGINE.best_value_meta['algorithm']} (Rating/USD): k={ENGINE.best_value_meta['k']} dari "
        f"{ENGINE.best_value_meta['total_items']:,} data ({ENGINE.best_value_meta['sifts']} sifts, "
        f"{ENGINE.best_value_meta['time_ms']:.2f} ms)"
    )
    grid(ENGINE.best_value, "val")

    ui.section(
        "Transparansi data & metodologi",
        "Sumber data, audit kelengkapan, rumus estimasi rasa, dan peta 5 algoritma PSDA.",
        "transparansi",
    )
    transparency_section()


def page_search():
    ui.banner(
        "Cari Kopi",
        "Cari berdasarkan nama, roaster, asal, atau rasa.",
        ui.CUP,
        [
            "Ketik kata kunci dan/atau pilih quick-filter Hash Index di bawah.",
            "Semua kata kunci harus ada pada kopi (Linear Search), lalu diurutkan Merge Sort.",
            "Tekan Detail, Simpan, atau Banding pada kartu.",
        ],
    )
    query = st.text_input(
        "Nama, roaster, asal, atau rasa",
        key="q",
        max_chars=60,
        placeholder="contoh: ethiopia, geisha, chocolate berry",
    )
    a, b, c = st.columns([2, 2, 1])
    q_roast = a.multiselect("Quick-filter Roast (Hash Index)", ROAST_ORDER, key="q_roast")
    q_tags = b.multiselect("Quick-filter Rasa (Hash Index)", ENGINE.all_tags, key="q_tags")
    limit = c.selectbox("Hasil per halaman", [12, 24, 48], key="q_limit")

    clean_q = rapikan(query)
    has_quick = panjang(q_roast) > 0 or panjang(q_tags) > 0

    if clean_q == "" and not has_quick:
        st.info("Ketik kata kunci atau pilih quick-filter di atas. Rasa yang tersedia: " + ", ".join(ENGINE.all_tags))
        return
    if clean_q != "" and panjang(clean_q) < 2:
        st.warning("Kata kunci terlalu pendek. Ketik minimal 2 huruf.")
        return

    pool = ENGINE.records
    hash_notes = []
    if has_quick:
        hash_lists = []
        if panjang(q_roast) > 0:
            hash_lists.append(_union_index_buckets(ENGINE.roast_index, q_roast))
        for tag in q_tags:
            hash_lists.append(ENGINE.tag_index.get(tag, []))
        pool, meta_hash = hash_intersect(hash_lists)
        hash_notes.append(f"Hash Quick-Filter: {meta_hash['matched']:,} kandidat ({meta_hash['time_ms']:.2f} ms)")

    if clean_q != "":
        found, meta_lin = linear_search(pool, clean_q)
        hash_notes.append(
            f"{meta_lin['algorithm']}: pindai {meta_lin['total_scanned']:,}, cocok {meta_lin['total_matched']:,} "
            f"({meta_lin['time_ms']:.2f} ms)"
        )
    else:
        found = pool

    results, meta_sort = merge_sort(found, key="rating", descending=True)
    hash_notes.append(f"{meta_sort['algorithm']}: {meta_sort['total_items']:,} data ({meta_sort['time_ms']:.2f} ms)")
    inspector(" | ".join(hash_notes))

    if panjang(results) == 0:
        st.warning(
            "Tidak ditemukan. Periksa ejaan (pencarian harus persis, misalnya 'chocolate'), "
            "atau kurangi kata kunci/quick-filter."
        )
        return
    grid(paginate(results, "search", (clean_q, str(q_roast), str(q_tags), limit), limit), "search")


def page_catalog():
    ui.banner(
        "Katalog",
        "Saring seluruh koleksi sesuai selera dan anggaran.",
        ui.TOOLS,
        [
            "Isi filter yang kamu perlukan, termasuk selera asam, pahit, atau manis.",
            "Pilih urutan: rating, harga, nama, atau tahun.",
            "Tekan Reset filter untuk mulai dari awal.",
        ],
    )
    s = st.session_state
    taste_labels = [label for _, label in TASTES]

    with st.expander("Filter", expanded=True):
        st.caption("Pilihan yang dikosongkan berarti semua.")
        a, b, c = st.columns(3)
        a.multiselect("Roast", ROAST_ORDER, key="f_roast")
        b.multiselect("Metode seduh", ENGINE.brews, key="f_brew")
        c.multiselect("Negara roaster", ENGINE.countries, key="f_country")
        a, b, c = st.columns(3)
        a.multiselect("Rasa (harus punya semua)", ENGINE.all_tags, key="f_tags")
        b.multiselect("Suka rasa (skor 4-5)", taste_labels, key="f_like", help="Hanya kopi yang rasa ini tinggi.")
        c.radio("Jenis sajian", SERVING, key="f_serving")
        a, _, _ = st.columns(3)
        a.multiselect("Hindari rasa (skor 1-2)", taste_labels, key="f_avoid", help="Hanya kopi yang rasa ini rendah.")
        a, b = st.columns(2)
        a.slider(f"Rating ({R_MIN} sampai {R_MAX})", R_MIN, R_MAX, key="f_rating")
        b.slider(f"Tahun review ({Y_MIN} sampai {Y_MAX})", Y_MIN, Y_MAX, key="f_year")
        a, b, c = st.columns(3)
        a.number_input("Harga minimum (USD / 100g)", step=1.0, format="%.2f", key="f_pmin", on_change=fix_price)
        b.number_input("Harga maksimum (USD / 100g)", step=1.0, format="%.2f", key="f_pmax", on_change=fix_price)
        c.selectbox("Urutkan", list(SORTS), key="f_sort")
        st.caption(
            f"Harga yang tersedia: {money(P_MIN)} sampai {money(P_MAX)}. "
            f"90% kopi berada di bawah {money(ENGINE.audit['price']['p90'])}."
        )
        if s.get("price_note"):
            st.warning(s.price_note)
        st.button("Reset filter", on_click=reset_filters)

    # 1. Trees (AVL Range Query untuk Rating)
    rating_pool, meta_avl = ENGINE.rating_avl.range_query(*s.f_rating)
    # 2. Searching (Binary Range Search untuk Tahun & Harga)
    year_pool, meta_year = binary_range_search(ENGINE.year_pairs, s.f_year[0], s.f_year[1])
    price_pool, meta_price = binary_range_search(ENGINE.price_pairs, s.f_pmin, s.f_pmax)

    # 3. Hashing (InvertedHashIndex untuk kategori & multi-tag)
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

    # Cek konflik Suka vs Hindari secara manual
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

    # 4. Sorting (Merge Sort stabil)
    sort_key, descending = SORTS[s.f_sort]
    is_taste_sort = sort_key == "asam" or sort_key == "pahit" or sort_key == "manis"
    if is_taste_sort:
        filtered, _ = merge_sort(filtered, key="rating", descending=True)
    items, meta_sort = merge_sort(filtered, key=sort_key, descending=descending)

    inspector(
        f"AVL range {meta_avl['range']} ({meta_avl['nodes_visited']}/{meta_avl['total_nodes']} node, h={meta_avl['tree_height']}, {meta_avl['time_ms']:.2f} ms) | "
        f"Binary Search tahun & harga ({meta_year['steps']}+{meta_price['steps']} langkah) | "
        f"Hash Intersection ({meta_hash['matched']:,} -> {meta_price_join['matched']:,}) | "
        f"Merge Sort ({meta_sort['total_items']:,} data, {meta_sort['time_ms']:.2f} ms)"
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
                f"Tidak ada di rentang harga itu. Dengan filter lain, harga yang tersedia "
                f"{money(p_low)} sampai {money(p_high)}."
            )
        else:
            st.warning("Kombinasi filter ini tidak punya data. Kurangi salah satu filter atau tekan Reset.")
        return

    signature = tuple(str(s[k]) for k in FILTER_DEFAULTS)
    grid(paginate(items, "catalog", signature), "catalog")


def page_explore():
    ui.banner(
        "Jelajah",
        "Tiga cara menemukan kopi tanpa tahu namanya.",
        ui.BREWING,
        [
            "Pohon Roaster: pilih negara, lalu buka nama roaster.",
            "Rantai Rasa: pilih satu kopi, dapatkan yang mirip secara berantai.",
            "Rating Terdekat: masukkan angka rating yang kamu cari di AVL Tree.",
        ],
    )
    t1, t2, t3 = st.tabs(["Pohon Roaster", "Rantai Rasa", "Cari Rating Terdekat"])

    with t1:
        inspector(
            f"Rekursif (GeneralTreeNode ter-cache): {panjang(ENGINE.country_summaries)} negara, "
            f"{ENGINE.origin_leaf_count:,} kopi daun"
        )
        country_names = [s["name"] for s in ENGINE.country_summaries]
        country = st.selectbox(
            "Negara roaster (bukan asal biji)",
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
        a, b = st.columns([3, 1])
        start = a.selectbox("Kopi awal (bisa diketik untuk mencari)", ENGINE.all_ids, format_func=label_of, key="chain_id")
        depth = b.slider("Panjang rantai (1 sampai 4)", 1, 4, key="chain_depth")
        chain, meta = find_similar_flavor_chain(
            ENGINE.records,
            start,
            depth,
            id_table=ENGINE.id_table,
            tag_index=ENGINE.tag_index,
        )
        inspector(
            f"{meta['algorithm']}: level {meta['depth_reached']}, {meta['nodes_visited']} node, "
            f"{meta['candidates_checked']} kandidat via Hash Index ({meta['time_ms']:.2f} ms)"
        )
        if meta["depth_reached"] < depth:
            st.warning(f"Rantai hanya mencapai level {meta['depth_reached']}.")
        for step in chain:
            st.caption("Kopi awal" if step["level"] == 0 else f"Level {step['level']}")
            card(step["coffee"], f"chain{step['level']}")

    with t3:
        st.number_input(f"Target rating ({R_MIN} sampai {R_MAX})", step=1, key="target_rating", on_change=fix_target)
        if st.session_state.get("target_note"):
            st.warning(st.session_state.target_note)
        found, coffees, meta = ENGINE.rating_avl.find_closest_rating(st.session_state.target_rating)
        inspector(
            f"{meta['algorithm']}: {meta['nodes_visited']}/{meta['total_nodes']} node "
            f"(tinggi AVL={meta['tree_height']}, rotasi={meta['total_rotations']}), {meta['time_ms']:.2f} ms"
        )
        st.write(f"Rating terdekat: **{found}**")
        grid(paginate(coffees, "bst", found), "bst")


def page_shelf():
    ui.banner(
        "Rak Saya",
        "Daftar kopi favoritmu.",
        ui.LATTES,
        [
            "Tekan Simpan pada kartu kopi mana pun.",
            "Urutkan koleksi rak dengan Insertion Sort atau ekspor ke CSV.",
            "Tekan Tersimpan untuk mengeluarkannya.",
        ],
    )
    ids = st.session_state.wishlist
    if panjang(ids) == 0:
        st.info("Rak masih kosong. Tekan Simpan pada kartu kopi.")
        st.button("Buka Katalog", type="primary", on_click=ui.go, args=("Katalog",))
        return

    coffees = []
    for cid in ids:
        c = get_coffee(cid)
        if c is not None:
            coffees.append(c)

    a, b = st.columns([2, 1])
    a.caption("Rak tersimpan selama sesi ini saja (lookup ID O(1) via HashTable).")
    shelf_sort = b.selectbox("Urutkan Rak (Insertion Sort)", list(SHELF_SORTS), key="shelf_sort")

    sort_spec = SHELF_SORTS[shelf_sort]
    if sort_spec is not None:
        coffees, meta_ins = insertion_sort(coffees, key=sort_spec[0], descending=sort_spec[1])
        inspector(
            f"{meta_ins['algorithm']}: {meta_ins['total_items']} data, "
            f"{meta_ins['shifts']} geseran, {meta_ins['time_ms']:.3f} ms"
        )
    else:
        inspector(f"HashTable ID Lookup O(1): memuat {panjang(coffees)} kopi tersimpan")

    table = pd.DataFrame(_clean_export_records(coffees))
    st.download_button("Unduh CSV", table.to_csv(index=False), "rak_kopi.csv", "text/csv")
    grid(paginate(coffees, "shelf", (panjang(coffees), shelf_sort)), "shelf")


def page_compare():
    ui.banner(
        "Bandingkan",
        "Dua kopi, berdampingan.",
        ui.CHEERS,
        [
            "Pilih di kotak bawah, atau tekan Banding pada kartu.",
            "Bandingkan bentuk grafik profil rasanya.",
            "Cek tabel harga, rating, persentil ECDF, asal, dan seduhan.",
        ],
    )
    ids = st.multiselect(
        "Pilih 2 kopi (bisa diketik untuk mencari)",
        ENGINE.all_ids,
        format_func=label_of,
        key="compare_ids",
        max_selections=2,
    )
    if panjang(ids) < 2:
        st.info(f"Terpilih {panjang(ids)} dari 2.")
        return
    c1 = get_coffee(ids[0])
    c2 = get_coffee(ids[1])
    if c1 is None or c2 is None:
        st.error("Salah satu kopi tidak ditemukan.")
        return

    axes = radar_axes([c1, c2])
    st.plotly_chart(radar([c1, c2], axes))
    if panjang(axes) == 4:
        st.caption("Jenis sajian berbeda, jadi Acidity dan With Milk tidak dibandingkan di grafik.")

    r1_pct, m1 = ecdf_percentile(ENGINE.sorted_ratings, float(c1["rating"]))
    r2_pct, m2 = ecdf_percentile(ENGINE.sorted_ratings, float(c2["rating"]))
    p1_pct, _ = ecdf_percentile(ENGINE.sorted_prices, float(c1["100g_USD"]))
    p2_pct, _ = ecdf_percentile(ENGINE.sorted_prices, float(c2["100g_USD"]))
    inspector(
        f"Hash O(1) lookup 2 kopi | ECDF Binary Search: {m1['steps'] + m2['steps']} langkah "
        f"pada {m1['total_items']:,} data"
    )

    def column(c, r_pct, p_pct):
        taste_cols = []
        for k, _ in TASTES:
            taste_cols.append(f"{c[k]}/5 ({huruf_kecil(TASTE_LEVELS[c[k]])})")
        return [
            c["name"],
            c["roaster"],
            c["roast"],
            c["serving_type"],
            c["brew_method"],
            f"{c['origin_1']}, {c['origin_2']}",
            f"{c['rating']} (persentil {r_pct:.1f}%)",
            f"${c['100g_USD']:.2f} (lebih hemat dari {100.0 - p_pct:.1f}%)",
            f"{agtron(c['agtron_whole'])} / {agtron(c['agtron_ground'])}",
            c["flavor_tags"],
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
try:
    ui.scroll_top_on_change()
except TypeError:
    pass

{
    "Beranda": page_home,
    "Cari Kopi": page_search,
    "Katalog": page_catalog,
    "Jelajah": page_explore,
    "Rak Saya": page_shelf,
    "Bandingkan": page_compare,
}[st.session_state.page]()

st.markdown(
    "<div class='footer'>Koffee Craft · Final Project PSDA · Foto dari Unsplash</div>",
    unsafe_allow_html=True,
)
st.toggle("Algorithm Inspector (mode presentasi)", key="inspector")

reopen = st.session_state.pop("reopen", None)
if reopen is not None:
    show_detail(reopen)
