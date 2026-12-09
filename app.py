"""Koffee Craft - base model (fokus fungsi, desain menyusul)."""
import math
import html
import re

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import ui
from algorithms import (
    build_origin_tree,
    build_rating_bst,
    count_tree_leaves_recursive,
    find_similar_flavor_chain,
    fuzzy_search,
    merge_sort,
)

from theme import show, inject_dashboard_css, ROAST_COLORS_DARK, ACCENT, CREAM, DARK_BG

# Paksa tema terang dari kode, agar tetap terbaca walau browser memakai mode gelap
# dan walau .streamlit/config.toml tidak ikut ter-upload.
try:
    for _opt, _val in {"theme.base": "light", "theme.primaryColor": "#C4773B",
                       "theme.backgroundColor": "#F8F2EA", "theme.secondaryBackgroundColor": "#EFE4D6",
                       "theme.textColor": "#2A1810"}.items():
        st._config.set_option(_opt, _val)
except Exception:  # versi Streamlit lain: andalkan .streamlit/config.toml
    pass

st.set_page_config(page_title="Koffee Craft", page_icon="☕", layout="wide")

DATA_PATH = "data/processed/coffees_clean_full.csv"
ROAST_ORDER = ["Light", "Medium-Light", "Medium", "Medium-Dark", "Dark"]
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
PAGES = ["Beranda", "Cari Kopi", "Katalog", "Jelajah", "Rak Saya", "Bandingkan"]
PER_PAGE = 12


# ============================ PROFIL RASA ============================
TASTES = {"asam": "Asam", "pahit": "Pahit", "manis": "Manis"}
LEVELS = {1: "Sangat rendah", 2: "Rendah", 3: "Sedang", 4: "Tinggi", 5: "Sangat tinggi"}

# Bobot kata kunci pada catatan rasa (desc_1) dan tag rasa
ACID_WORDS = {"tart": 1, "bright": 1, "juicy": 1, "citrus": 1, "lemon": 1, "crisp": 0.5,
              "tangy": 1, "winy": 1, "lively": 1, "high-toned": 1}
ACID_TAGS = {"Citrus": 1, "Berry": 0.5, "Apple": 0.5, "Cherry": 0.5, "Bergamot": 0.5,
             "Peach": 0.5, "Tropical": 0.5, "Stone Fruit": 0.5}
BITTER_WORDS = {"bittersweet": 1, "bitter": 1.5, "smoky": 1, "roasty": 1, "char": 1,
                "pungent": 1, "dark chocolate": 1, "cocoa nib": 1, "scorched": 1.5}
BITTER_TAGS = {"Cocoa": 0.5, "Spice": 0.3}
SWEET_WORDS = {"sweet": 1, "richly sweet": 1, "deeply sweet": 1, "intensely sweet": 1,
               "syrupy": 1, "honey": 1, "caramel": 1, "molasses": 1, "brown sugar": 1,
               "toffee": 1, "candied": 0.5, "maple": 1, "vanilla": 0.5, "ripe": 0.5}
SWEET_TAGS = {"Honey": 1, "Caramel": 1, "Vanilla": 1, "Chocolate": 0.5, "Tropical": 0.3,
              "Peach": 0.3, "Stone Fruit": 0.3}
ROAST_ACID = {"Light": 2, "Medium-Light": 1.5, "Medium": 0.5, "Medium-Dark": 0, "Dark": -1}
ROAST_BITTER = {"Light": 0, "Medium-Light": 0.5, "Medium": 1.5, "Medium-Dark": 3, "Dark": 4}


def _keyword_score(text, tags, words, tag_weights):
    text = str(text).lower()
    score = sum(w for k, w in words.items() if k in text)
    return score + sum(tag_weights.get(t.strip(), 0) for t in str(tags).split(","))


def add_taste_profile(df):
    """
    Skor 1-5 untuk asam, pahit, dan manis.
    - Asam: skor acid juri (jika dinilai) + tingkat sangrai + kata kunci.
    - Pahit & manis: tidak ada di data asli, diestimasi dari sangrai, Agtron, dan kata kunci.
    Skor mentah lalu diubah ke 1-5 berdasarkan peringkat (persentil) di seluruh koleksi.
    """
    df = df.copy()
    acid = df["acid"].where(df["acid"] > 0)
    agtron = df["agtron_ground"].where(df["agtron_ground"].between(30, 110))
    raw = pd.DataFrame(index=df.index)
    raw["asam"] = ((acid - 7) * 2).fillna(0) + df["roast"].map(ROAST_ACID) + [
        _keyword_score(t, g, ACID_WORDS, ACID_TAGS) for t, g in zip(df["desc_1"], df["flavor_tags"])]
    raw["pahit"] = df["roast"].map(ROAST_BITTER) + ((80 - agtron) / 10).fillna(0) + [
        _keyword_score(t, g, BITTER_WORDS, BITTER_TAGS) for t, g in zip(df["desc_1"], df["flavor_tags"])]
    raw["manis"] = [_keyword_score(t, g, SWEET_WORDS, SWEET_TAGS)
                    for t, g in zip(df["desc_1"], df["flavor_tags"])]
    for key in TASTES:
        df[key] = (raw[key].rank(pct=True) * 5).apply(math.ceil).clip(1, 5).astype(int)
    return df


def dots(value):
    return "●" * int(value) + "○" * (5 - int(value))


def taste_line(c):
    return "   ".join(f"{label} {dots(c[key])}" for key, label in TASTES.items())

def h(text):
    """Aman untuk HTML, dan '$' tidak dibaca sebagai rumus."""
    return html.escape(str(text)).replace("$", "&#36;")


def stat_block(c):
    flavors = ", ".join(split_tags(c["flavor_tags"])[:2])
    filled = max(0, min(5, int(float(c["rating"]) / 20 + 0.5)))  # 80 -> 4, 98 -> 5
    rating_html = (f"<div class='star-rate'><span class='on'>{'★' * filled}</span>"
                   f"<span class='off'>{'★' * (5 - filled)}</span></div>"
                   f"<div>{h(c['rating'])}</div>")
    items = [("Asal biji", h(c["origin_1"])), ("Rating", rating_html), ("Rasa", h(flavors))]
    cells = "".join(
        f"<div class='stat-item'><div class='stat-val'>{value}</div>"
        f"<div class='stat-label'>{label}</div></div>"
        for label, value in items
    )
    return f"<div class='stat-row'>{cells}</div>"
    

def taste_bars(c):
    rows = "".join(
        f"<div class='tb-row'><span class='tb-label'>{label}</span>"
        f"<div class='tb-track'><div class='tb-fill' style='width:{int(c[key]) * 20}%'></div></div>"
        f"<span class='tb-pct'>{int(c[key]) * 20}%</span></div>"
        for key, label in TASTES.items()
    )
    return f"<div class='taste-bars'>{rows}</div>"


# ============================ DATA ============================
@st.cache_data
def load_data():
    df = add_taste_profile(pd.read_csv(DATA_PATH))
    return df, df.to_dict(orient="records")


@st.cache_resource
def get_bst(_records, columns):
    # 'columns' ikut jadi kunci cache: jika kolom data berubah, BST dibangun ulang
    return build_rating_bst(_records)


df, records = load_data()
BY_ID = {int(r["coffee_id"]): r for r in records}
BST = get_bst(records, tuple(df.columns))

# Semua batas input diambil dari data, tidak ditulis manual
R_MIN, R_MAX = int(df["rating"].min()), int(df["rating"].max())
P_MIN, P_MAX = float(df["100g_USD"].min()), float(df["100g_USD"].max())
Y_MIN, Y_MAX = int(df["review_year"].min()), int(df["review_year"].max())


def split_tags(value):
    return [t.strip() for t in str(value).split(",") if t.strip()]


ALL_TAGS = sorted({t for v in df["flavor_tags"] for t in split_tags(v)})
BREWS = sorted(df["brew_method"].unique())
COUNTRIES = sorted(df["loc_country"].unique())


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
    "q_threshold": 70,
    "q_limit": 12,
    "target_rating": 95,
    "chain_id": int(records[0]["coffee_id"]),
    "chain_depth": 3,
    "compare_notice": False,
}
for key, value in DEFAULTS.items():
    # disimpan ulang agar nilai widget tidak hilang saat pindah halaman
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


def label_of(cid):
    c = BY_ID[cid]
    return f"{c['name']} ({c['roaster']}) #{cid}"


def toggle_wishlist(cid):
    items = list(st.session_state.wishlist)
    if cid in items:
        items.remove(cid)
    else:
        items.append(cid)
    st.session_state.wishlist = items


def toggle_compare(cid):
    items = list(st.session_state.compare_ids)
    was = len(items)
    if cid in items:
        items.remove(cid)
        st.session_state.compare_notice = False
    else:
        if len(items) >= 2:
            removed = items.pop(0)
            st.toast(f"Slot penuh. '{BY_ID[removed]['name']}' diganti.")
        items.append(cid)
        if len(items) == 1:
            st.session_state.compare_notice = True
        else:
            st.session_state.compare_notice = False
            if was == 1:  # pilihan kedua: langsung ke halaman Bandingkan
                ui.go("Bandingkan")
    st.session_state.compare_ids = items


def dismiss_notice():
    st.session_state.compare_notice = False


def compare_notice():
    """Notifikasi kanan atas: baru satu kopi yang dipilih untuk dibandingkan."""
    if not st.session_state.get("compare_notice"):
        return
    with st.container(key="notice", horizontal=True, vertical_alignment="center"):
        st.markdown(
            "<div class='nt-wrap'><div class='nt-icon'>⇄</div><div>"
            "<div class='nt-title'>Baru 1 dari 2 kopi terpilih</div>"
            "<div class='nt-sub'>Pilih satu kopi lagi untuk mulai membandingkan.</div>"
            "</div></div>",
            unsafe_allow_html=True,
        )
        st.button("Tutup", key="notice_close", icon=":material/close:", on_click=dismiss_notice)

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
    new_low = min(max(low, P_MIN), P_MAX)
    new_high = min(max(high, P_MIN), P_MAX)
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
    fixed = min(max(int(value), R_MIN), R_MAX)
    st.session_state.target_note = (
        f"Rating {value} tidak ada di data, dipakai {fixed}." if fixed != value else ""
    )
    st.session_state.target_rating = fixed


def paginate(items, key, signature, per_page=PER_PAGE):
    """Pagination dengan tombol, sehingga nomor halaman tidak bisa salah diisi."""
    total_pages = max(1, math.ceil(len(items) / per_page))
    if st.session_state.get(f"{key}_sig") != signature:
        st.session_state[f"{key}_sig"] = signature
        st.session_state[f"{key}_page"] = 1
    page = min(st.session_state.get(f"{key}_page", 1), total_pages)

    def go_to(n):
        st.session_state[f"{key}_page"] = n

    left, mid, right = st.columns([1, 3, 1])
    left.button("Sebelumnya", key=f"{key}_prev", disabled=page <= 1, on_click=go_to, args=(page - 1,))
    mid.write(f"{len(items):,} data, halaman {page} dari {total_pages}")
    right.button("Berikutnya", key=f"{key}_next", disabled=page >= total_pages, on_click=go_to, args=(page + 1,))
    return items[(page - 1) * per_page: page * per_page]


# ============================ KOMPONEN ============================
def radar(coffees, axes):
    labels = [a[0] for a in axes]
    fig = go.Figure()
    for c in coffees:
        values = [float(c[a[1]]) for a in axes]
        fig.add_trace(go.Scatterpolar(r=values + values[:1], theta=labels + labels[:1],
                                      fill="toself", name=c["name"]))
    fig.update_layout(polar=dict(radialaxis=dict(range=[0, 10])), height=360,
                      showlegend=len(coffees) > 1, legend=dict(orientation="h"))
    return fig


def radar_axes(coffees):
    """4 sumbu umum, sumbu ke-5 hanya jika semua kopi satu jenis sajian."""
    axes = [("Aroma", "aroma"), ("Body", "body"), ("Flavor", "flavor"), ("Aftertaste", "aftertaste")]
    kinds = {c["serving_type"] for c in coffees}
    if kinds == {"Black / Filter"}:
        axes.append(("Acidity", "acid"))
    elif kinds == {"With Milk / Espresso"}:
        axes.append(("With Milk", "with_milk"))
    return axes


@st.fragment
def dialog_actions(cid):
    """Bookmark dan Bandingkan. Fragment sendiri, jadi klik tidak merender ulang seluruh dialog."""
    saved = cid in st.session_state.wishlist
    compared = cid in st.session_state.compare_ids
    with st.container(horizontal=True, vertical_alignment="center"):
        with st.container(key=f"dlgbm_{'on' if saved else 'off'}"):
            st.button("Rak", key="dlg_bookmark", help="Simpan / hapus dari Rak",
                      on_click=toggle_wishlist, args=(cid,))
        if st.button("Batal Bandingkan" if compared else "Bandingkan", key="dlg_cmp",
                     on_click=toggle_compare, args=(cid,), width="stretch"):
            if st.session_state.page != "Bandingkan":
                st.session_state.reopen = cid  # buka lagi dialog setelah halaman dimuat ulang
            st.rerun()

try:
    _dialog = st.dialog("Detail Kopi", width="large", on_dismiss="rerun")
except TypeError:
    _dialog = st.dialog("Detail Kopi", width="large")


@_dialog
def show_detail(cid):
    c = BY_ID[cid]
    place = str(c["location"])
    if not place.endswith(str(c["loc_country"])):  # hindari "Taiwan, Taiwan"
        place = f"{place}, {c['loc_country']}"
    st.markdown(
        f"<div class='d-name'>{h(c['name'])}</div>"
        f"<div class='d-meta pin'>{h(c['roaster'])} · {h(place)} · {h(c['review_date'])}</div>"
        f"<div class='d-summary'>{h(c['desc_3'])}</div>",
        unsafe_allow_html=True,
    )
    a, b, d = st.columns(3)
    a.metric("Rating", f"{c['rating']}/100")
    b.metric("Harga / 100g", f"${c['100g_USD']:.2f}")
    d.metric("Roast", c["roast"])

    rows = [
        ("Asal biji", f"{h(c['origin_1'])}, {h(c['origin_2'])}"),
        ("Sajian", h(c["serving_type"])),
        ("Cocok dengan susu", "Ya" if c["is_milk_friendly"] else "Tidak"),
        ("Rekomendasi seduh", h(c["brew_method"])),
        ("Rasa", h(c["flavor_tags"])),
        ("Agtron (biji / bubuk)", f"{agtron(c['agtron_whole'])} / {agtron(c['agtron_ground'])}"),
    ]
    table = (
        "<div class='spec'>"
        + "".join(f"<div class='spec-row'><span class='k'>{k}</span><span class='v'>{v}</span></div>"
                  for k, v in rows)
        + "</div>"
    )

    left, right = st.columns([5, 6])
    with left:
        ui.photo(ui.coffee_image(c["roast"], cid))
        st.plotly_chart(radar([c], radar_axes([c])))
    with right:
        st.markdown(table + taste_bars(c), unsafe_allow_html=True)
        st.caption("Asam dari skor juri; pahit dan manis estimasi dari sangrai, Agtron, dan catatan rasa.")

    with st.expander("Catatan rasa", expanded=True):
        st.write(esc(c["desc_1"]))
    with st.expander("Cerita kebun dan roaster"):
        st.write(esc(c["desc_2"]))

    dialog_actions(cid)
    
                    
def card(c, prefix):
    cid = int(c["coffee_id"])
    where = f"{c['roaster']}, {c['loc_country']}"
    saved = cid in st.session_state.wishlist
    compared = cid in st.session_state.compare_ids
    with st.container(border=True, key=f"card_{prefix}_{cid}"):
        ui.photo(ui.coffee_image(c["roast"], cid))
        # bookmark melayang di pojok kanan atas, tepat di bawah foto (posisinya diatur CSS)
        st.button("Hapus dari Rak" if saved else "Simpan ke Rak",
                  key=f"bm_{'on' if saved else 'off'}_{prefix}_{cid}",
                  help="Hapus dari Rak" if saved else "Simpan ke Rak",
                  on_click=toggle_wishlist, args=(cid,), width="content")
        if "match_score" in c:
            st.caption(f"{c['match_score']}% cocok")
        st.markdown(
            f"<div class='card-name' title='{h(c['name'])}'>{h(c['name'])}</div>"
            f"<div class='card-meta'>{h(where)}</div>"
            + stat_block(c)
            + taste_bars(c),
            unsafe_allow_html=True,
        )
        st.button("Dipilih" if compared else "Banding", key=f"{prefix}_c_{cid}",
                  on_click=toggle_compare, args=(cid,), width="stretch")
        if st.button("Detail", key=f"{prefix}_d_{cid}", width="stretch"):
            show_detail(cid)
            
def grid(items, prefix):
    for i in range(0, len(items), 3):
        for col, item in zip(st.columns(3), items[i:i + 3]):
            with col:
                card(item, prefix)


# ============================ HALAMAN ============================
FEATURES = [
    ("Cari Kopi", "Cari Kopi", ui.CUP,
     "Ketik nama, roaster, asal, atau rasa. Salah ketik tetap ditemukan, lengkap dengan persentase kecocokan."),
    ("Katalog", "Katalog", ui.TOOLS,
     "Saring berdasarkan roast, rasa, harga, rating, dan lainnya, lalu urutkan sesukamu."),
    ("Jelajah", "Jelajah", ui.BREWING,
     "Telusuri kopi per negara roaster, ikuti rantai rasa yang mirip, atau cari rating terdekat."),
    ("Rak Saya", "Rak Saya", ui.LATTES,
     "Kumpulkan kopi favorit dengan tombol Simpan, lalu unduh daftarnya sebagai CSV."),
    ("Bandingkan", "Bandingkan", ui.CHEERS,
     "Pilih dua kopi dan lihat perbedaan profil rasa, harga, rating, dan asalnya."),
]
ROAST_NOTES = {
    "Light": ui.BLACK, "Medium-Light": ui.CUP, "Medium": ui.GRIND,
    "Medium-Dark": ui.ESPRESSO, "Dark": ui.BEANS,
}


def open_roast(roast):
    reset_filters()
    st.session_state.f_roast = [roast]
    ui.go("Katalog")


def open_taste(label):
    reset_filters()
    st.session_state.f_like = [label]
    st.session_state.f_sort = f"Paling {label.lower()}"
    ui.go("Katalog")


def page_home():
    with st.container(key="hero"):
        st.markdown(
            "<div class='hero-ghost'>SPECIALTY</div>"
            f"<div class='hero-kicker'>Arsip ulasan kopi spesialti {Y_MIN} - {Y_MAX}</div>"
            "<div class='hero-title'>Temukan kopi<br>yang pas di lidahmu.</div>"
            f"<div class='hero-sub'>{len(df):,} ulasan dengan profil rasa, harga, dan cerita asalnya. "
            "Cari, saring, dan bandingkan dalam satu tempat.</div>",
            unsafe_allow_html=True,
        )
        with st.container(horizontal=True):
            st.button("Cari kopi sekarang", type="primary", on_click=ui.go, args=("Cari Kopi",), key="hero_search")
            st.button("Lihat katalog", on_click=ui.go, args=("Katalog",), key="hero_catalog")
        st.markdown(
            "<div class='hero-stats'>"
            f"<div><b>{len(df):,}</b>kopi</div><div><b>{df['roaster'].nunique()}</b>roaster</div>"
            f"<div><b>{df['loc_country'].nunique()}</b>negara roaster</div>"
            f"<div><b>{df['rating'].mean():.2f}</b>rata-rata rating</div></div>"
            "<a class='scroll-cue' href='#fitur' target='_self'>Scroll ke bawah ↓</a>",
            unsafe_allow_html=True,
        )

    ui.section("Apa yang bisa kamu lakukan", "Lima fitur, geser ke samping untuk melihat semuanya.", "fitur")
    with st.container(horizontal=True, key="carousel"):
        for i, (title, page, image, text) in enumerate(FEATURES):
            with st.container(border=True, key=f"feat_{i}"):
                st.markdown(
                    "<div class='fc-photo' style=\"background-image:"
                    "linear-gradient(180deg,rgba(25,12,6,0) 40%,rgba(25,12,6,.8)),"
                    f"url('{ui.img(image, 700)}')\"><div class='fc-title'>{title}</div></div>"
                    f"<div class='fc-text'>{text}</div>",
                    unsafe_allow_html=True,
                )
                st.button(f"Buka {title}", key=f"go_{page}", on_click=ui.go, args=(page,))
    ui.section("Pilih tingkat sangrai", "Klik untuk langsung membuka katalog dengan roast tersebut.")
    for i, (col, roast) in enumerate(zip(st.columns(5), ROAST_ORDER)):
        with col, st.container(key=f"rcard_{i}"):
            st.markdown(
                "<div class='rc-photo' style=\"background-image:"
                "linear-gradient(180deg,rgba(20,10,5,0) 55%,rgba(20,10,5,.55)),"
                f"url('{ui.img(ROAST_NOTES[roast], 500)}')\"></div>",
                unsafe_allow_html=True,
            )
            st.button(roast, key=f"roast_{roast}", icon=":material/arrow_forward:",
                      on_click=open_roast, args=(roast,))
            
    ui.section("Pilih selera", "Langsung tampilkan kopi yang rasa ini paling menonjol.")
    for col, (key, label, text) in zip(st.columns(3), [
        ("asam", "Asam", "Segar dan cerah, seperti buah dan citrus."),
        ("pahit", "Pahit", "Tegas dan pekat, seperti cokelat hitam."),
        ("manis", "Manis", "Lembut, seperti madu dan karamel."),
    ]):
        with col, st.container(border=True, key=f"feat_taste_{key}"):
            st.markdown(f"<div class='feat-title'>Suka {label.lower()}</div><div class='taste-text'>{text}</div>",
                        unsafe_allow_html=True)
            st.button(f"Kopi paling {label.lower()} ({int((df[key] >= 4).sum())})", key=f"taste_{key}",
                      on_click=open_taste, args=(label,))

    top_picks()
    with st.container(key="dash"):
        ui.section("Dashboard data", "Gambaran seluruh koleksi: sebaran, harga vs kualitas, dan profil rasa.", "data")
        dashboard()

def top_picks():
    ui.section("Pilihan teratas", "Tiga kopi dengan rating tertinggi.")
    top, meta = merge_sort(records, key="rating", descending=True)
    inspector(f"{meta['algorithm']}: {meta['total_items']:,} data dalam {meta['time_ms']} ms")
    grid(top[:3], "top")


def dashboard():
    inject_dashboard_css()

    a, b, c, d = st.columns(4)
    a.metric("Total kopi", f"{len(df):,}")
    b.metric("Roaster / Negara", f"{df['roaster'].nunique()} / {df['loc_country'].nunique()}")
    c.metric("Rata-rata rating", f"{df['rating'].mean():.2f}")
    d.metric("Rata-rata harga / 100g", f"${df['100g_USD'].mean():.2f}")
    st.caption(f"Rentang data: rating {R_MIN} sampai {R_MAX}, harga {money(P_MIN)} sampai "
               f"{money(P_MAX)} per 100g, tahun {Y_MIN} sampai {Y_MAX}.")

    t1, t2, t3 = st.tabs(["Ringkasan", "Harga vs Kualitas", "Profil Rasa"])
    with t1:
        left, right = st.columns(2)
        roast = df["roast"].value_counts().reindex(ROAST_ORDER).fillna(0).reset_index()
        roast.columns = ["Roast", "Jumlah"]

        fig = px.bar(roast, x="Roast", y="Jumlah", text="Jumlah", title="Distribusi roast",
                     color="Roast", color_discrete_map=ROAST_COLORS_DARK)
        fig.update_layout(showlegend=False)
        fig.update_traces(textposition="outside", cliponaxis=False)
        with left:
            show(fig)

        fig = px.pie(df, names="serving_type", hole=0.55, title="Jenis sajian",
                     color_discrete_sequence=[ACCENT, CREAM, "#9A5A32"])
        fig.update_traces(marker=dict(line=dict(color=DARK_BG, width=2)),
                          textfont=dict(color="#2A1810"))
        with right:
            show(fig)

        trend = df.groupby("review_year").agg(rating=("rating", "mean"), jumlah=("coffee_id", "count")).reset_index()
        left, right = st.columns(2)

        fig = px.line(trend, x="review_year", y="rating", markers=True, title="Rata-rata rating per tahun")
        fig.update_traces(line=dict(color=ACCENT, width=3), marker=dict(color=ACCENT, size=8))
        with left:
            show(fig)

        fig = px.bar(trend, x="review_year", y="jumlah", title="Jumlah ulasan per tahun")
        fig.update_traces(marker_color=ACCENT)
        with right:
            show(fig)

    with t2:
        fig = px.scatter(df, x="100g_USD", y="rating", color="roast", log_x=True,
                         color_discrete_map=ROAST_COLORS_DARK, category_orders={"roast": ROAST_ORDER},
                         hover_data=["name", "roaster"], title="Harga per 100g (skala log) vs rating")
        fig.update_traces(marker=dict(size=7, opacity=0.8))
        show(fig, height=420)
        corr = df[["100g_USD", "rating", "aroma", "body", "flavor", "aftertaste"]].corr()["100g_USD"].drop("100g_USD")
        st.write("Korelasi harga dengan skor (0 = tidak berhubungan, 1 = sangat searah):")
        st.dataframe(corr.round(2).rename("korelasi").reset_index().rename(columns={"index": "skor"}), hide_index=True)

    with t3:
        scores = df[["roast", "serving_type", "aroma", "acid", "body", "flavor", "aftertaste", "with_milk"]].copy()
        # nilai 0 berarti tidak dinilai, bukan skor nol
        scores[["acid", "with_milk"]] = scores[["acid", "with_milk"]].mask(scores[["acid", "with_milk"]] == 0)
        for group, title in [("roast", "Per tingkat sangrai"), ("serving_type", "Per jenis sajian")]:
            table = scores.groupby(group)[["aroma", "acid", "body", "flavor", "aftertaste", "with_milk"]].mean().round(2)
            st.write(f"**{title}**")
            st.dataframe(table)
        st.caption("Sel kosong berarti atribut tersebut tidak dinilai.")
        st.write("**Rata-rata skor asam, pahit, manis per tingkat sangrai (1 sampai 5)**")
        st.dataframe(df.groupby("roast")[list(TASTES)].mean().reindex(ROAST_ORDER).round(2)
                     .rename(columns=TASTES))
    
def page_search():
    ui.banner("Cari Kopi", "Pencarian yang memaafkan salah ketik.", ui.CUP,
              ["Ketik nama, roaster, asal, atau rasa lalu Enter.",
               "Atur minimal kecocokan jika hasil terlalu banyak atau sedikit.",
               "Tekan Detail, Simpan, atau Banding pada kartu."])
    query = st.text_input("Nama, roaster, asal, atau rasa", key="q", max_chars=60,
                          placeholder="contoh: ethiop, geisa, chocolat berry")
    a, b = st.columns([3, 1])
    threshold = a.slider("Minimal kecocokan (%)", 50, 95, key="q_threshold", step=5,
                         help="Makin rendah, makin toleran terhadap salah ketik.")
    limit = b.selectbox("Hasil per halaman", [12, 24, 48], key="q_limit")

    words = [w for w in re.findall(r"\w+", query.lower()) if len(w) >= 2]
    if not query.strip():
        st.info("Ketik minimal 2 huruf lalu tekan Enter. Rasa yang tersedia: " + ", ".join(ALL_TAGS))
        return
    if not words:
        st.warning("Kata kunci terlalu pendek atau hanya simbol. Ketik minimal 2 huruf.")
        return

    results, meta = fuzzy_search(records, query, threshold)
    inspector(f"{meta['algorithm']}: memeriksa {meta['total_scanned']:,}, cocok "
              f"{meta['total_matched']:,}, {meta['time_ms']} ms")
    if not results:
        st.warning("Tidak ditemukan. Turunkan minimal kecocokan atau kurangi jumlah kata.")
        return
    grid(paginate(results, "search", (query, threshold, limit), limit), "search")


def page_catalog():
    ui.banner("Katalog", "Saring seluruh koleksi sesuai selera dan anggaran.", ui.TOOLS,
              ["Isi filter yang kamu perlukan, termasuk selera asam, pahit, atau manis.",
               "Pilih urutan: rating, harga, nama, atau tahun.",
               "Tekan Reset filter untuk mulai dari awal."])
    s = st.session_state
    with st.expander("Filter", expanded=True):
        st.caption("Pilihan yang dikosongkan berarti semua.")
        a, b, c = st.columns(3)
        a.multiselect("Roast", ROAST_ORDER, key="f_roast")
        b.multiselect("Metode seduh", BREWS, key="f_brew")
        c.multiselect("Negara roaster", COUNTRIES, key="f_country")
        a, b, c = st.columns(3)
        a.multiselect("Rasa (harus punya semua)", ALL_TAGS, key="f_tags")
        b.multiselect("Suka rasa (skor 4-5)", list(TASTES.values()), key="f_like",
                      help="Hanya kopi yang rasa ini tinggi.")
        c.radio("Jenis sajian", SERVING, key="f_serving")
        a, _, _ = st.columns(3)
        a.multiselect("Hindari rasa (skor 1-2)", list(TASTES.values()), key="f_avoid",
                      help="Hanya kopi yang rasa ini rendah.")
        a, b = st.columns(2)
        a.slider(f"Rating ({R_MIN} sampai {R_MAX})", R_MIN, R_MAX, key="f_rating")
        b.slider(f"Tahun review ({Y_MIN} sampai {Y_MAX})", Y_MIN, Y_MAX, key="f_year")
        a, b, c = st.columns(3)
        a.number_input("Harga minimum (USD / 100g)", step=1.0, format="%.2f", key="f_pmin", on_change=fix_price)
        b.number_input("Harga maksimum (USD / 100g)", step=1.0, format="%.2f", key="f_pmax", on_change=fix_price)
        c.selectbox("Urutkan", list(SORTS), key="f_sort")
        st.caption(f"Harga yang tersedia: {money(P_MIN)} sampai {money(P_MAX)}. "
                   f"Sebagian besar kopi di bawah {money(df['100g_USD'].quantile(0.9))}.")
        if s.get("price_note"):
            st.warning(s.price_note)
        st.button("Reset filter", on_click=reset_filters)

    candidates, meta_bst = BST.range_query(*s.f_rating)
    label_key = {v: k for k, v in TASTES.items()}
    clash = set(s.f_like) & set(s.f_avoid)
    if clash:
        st.warning(f"{', '.join(sorted(clash))} dipilih di Suka dan Hindari sekaligus. Hapus salah satunya.")
    without_price = [
        x for x in candidates
        if (not s.f_roast or x["roast"] in s.f_roast)
        and (s.f_serving == "Semua" or x["serving_type"] == s.f_serving)
        and (not s.f_brew or x["brew_method"] in s.f_brew)
        and (not s.f_country or x["loc_country"] in s.f_country)
        and set(s.f_tags) <= set(split_tags(x["flavor_tags"]))
        and all(x[label_key[t]] >= 4 for t in s.f_like)
        and all(x[label_key[t]] <= 2 for t in s.f_avoid)
        and s.f_year[0] <= x["review_year"] <= s.f_year[1]
    ]
    filtered = [x for x in without_price if s.f_pmin <= x["100g_USD"] <= s.f_pmax]
    key, descending = SORTS[s.f_sort]
    if key in TASTES:
        # skor rasa banyak yang sama, jadi urutkan rating dulu (Merge Sort stabil)
        filtered, _ = merge_sort(filtered, key="rating", descending=True)
    items, meta_sort = merge_sort(filtered, key=key, descending=descending)
    inspector(f"BST range {meta_bst['range']}: {meta_bst['nodes_visited']}/{meta_bst['total_nodes']} node, "
              f"{meta_bst['time_ms']} ms. Merge Sort: {meta_sort['total_items']:,} data, {meta_sort['time_ms']} ms")

    if not items:
        if without_price:
            prices = [x["100g_USD"] for x in without_price]
            st.warning(f"Tidak ada di rentang harga itu. Dengan filter lain, harga yang tersedia "
                       f"{money(min(prices))} sampai {money(max(prices))}.")
        else:
            st.warning("Kombinasi filter ini tidak punya data. Kurangi salah satu filter atau tekan Reset.")
        return
    signature = tuple(str(s[k]) for k in FILTER_DEFAULTS)
    grid(paginate(items, "catalog", signature), "catalog")


def page_explore():
    ui.banner("Jelajah", "Tiga cara menemukan kopi tanpa tahu namanya.", ui.BREWING,
              ["Pohon Roaster: pilih negara, lalu buka nama roaster.",
               "Rantai Rasa: pilih satu kopi, dapatkan yang mirip secara berantai.",
               "Rating Terdekat: masukkan angka rating yang kamu cari."])
    t1, t2, t3 = st.tabs(["Pohon Roaster", "Rantai Rasa", "Cari Rating Terdekat"])

    with t1:
        tree = build_origin_tree(records)
        inspector(f"Rekursif: {len(tree)} negara, {count_tree_leaves_recursive(tree):,} kopi")
        ordered, _ = merge_sort(
            [{"name": k, "total": count_tree_leaves_recursive(v)} for k, v in tree.items()], key="total")
        totals = {x["name"]: x["total"] for x in ordered}
        country = st.selectbox("Negara roaster (bukan asal biji)", list(totals),
                               format_func=lambda k: f"{k} ({totals[k]} kopi)")
        roasters, _ = merge_sort(
            [{"name": k, "total": len(v)} for k, v in tree[country].items()], key="total")

        def render(node, name):
            if isinstance(node, list):
                with st.expander(f"{name} ({len(node)} kopi)"):
                    for item in node:
                        a, b = st.columns([5, 1])
                        a.write(f"{esc(item['name'])} | rating {item['rating']} | {money(item['100g_USD'])}")
                        if b.button("Detail", key=f"tree_{item['coffee_id']}"):
                            show_detail(int(item["coffee_id"]))
                return
            for child_name, child in node.items():
                render(child, child_name)

        shown = paginate(roasters, "tree", country, 10)
        render({r["name"]: tree[country][r["name"]] for r in shown}, country)

    with t2:
        a, b = st.columns([3, 1])
        start = a.selectbox("Kopi awal (bisa diketik untuk mencari)", list(BY_ID), format_func=label_of, key="chain_id")
        depth = b.slider("Panjang rantai (1 sampai 4)", 1, 4, key="chain_depth")
        chain, meta = find_similar_flavor_chain(records, start, depth)
        inspector(f"{meta['algorithm']}: level {meta['depth_reached']}, {meta['nodes_visited']} node, {meta['time_ms']} ms")
        if meta["depth_reached"] < depth:
            st.warning(f"Rantai hanya mencapai level {meta['depth_reached']}.")
        for step in chain:
            st.caption("Kopi awal" if step["level"] == 0 else f"Level {step['level']}")
            card(step["coffee"], f"chain{step['level']}")

    with t3:
        st.number_input(f"Target rating ({R_MIN} sampai {R_MAX})", step=1, key="target_rating", on_change=fix_target)
        if st.session_state.get("target_note"):
            st.warning(st.session_state.target_note)
        found, coffees, meta = BST.find_closest_rating(st.session_state.target_rating)
        inspector(f"{meta['algorithm']}: {meta['nodes_visited']}/{meta['total_nodes']} node, {meta['time_ms']} ms")
        st.write(f"Rating terdekat: **{found}**")
        grid(paginate(coffees, "bst", found), "bst")


def page_shelf():
    ui.banner("Rak Saya", "Daftar kopi favoritmu.", ui.LATTES,
              ["Tekan Simpan pada kartu kopi mana pun.",
               "Tekan Tersimpan untuk mengeluarkannya.",
               "Unduh CSV agar daftar tidak hilang saat sesi berakhir."])
    ids = st.session_state.wishlist
    if not ids:
        st.info("Rak masih kosong. Tekan Simpan pada kartu kopi.")
        st.button("Buka Katalog", type="primary", on_click=ui.go, args=("Katalog",))
        return
    st.caption("Rak tersimpan selama sesi ini saja.")
    table = pd.DataFrame([BY_ID[i] for i in ids])
    st.download_button("Unduh CSV", table.to_csv(index=False), "rak_kopi.csv", "text/csv")
    grid(paginate([BY_ID[i] for i in ids], "shelf", len(ids)), "shelf")


def page_compare():
    ui.banner("Bandingkan", "Dua kopi, berdampingan.", ui.CHEERS,
              ["Pilih di kotak bawah, atau tekan Banding pada kartu.",
               "Bandingkan bentuk grafik profil rasanya.",
               "Cek tabel harga, rating, asal, dan seduhan."])
    ids = st.multiselect("Pilih 2 kopi (bisa diketik untuk mencari)", list(BY_ID),
                         format_func=label_of, key="compare_ids", max_selections=2)
    if len(ids) < 2:
        st.info(f"Terpilih {len(ids)} dari 2.")
        return
    c1, c2 = BY_ID[ids[0]], BY_ID[ids[1]]
    axes = radar_axes([c1, c2])
    st.plotly_chart(radar([c1, c2], axes))
    if len(axes) == 4:
        st.caption("Jenis sajian berbeda, jadi Acidity dan With Milk tidak dibandingkan di grafik.")

    def column(c):
        return [c["name"], c["roaster"], c["roast"], c["serving_type"], c["brew_method"],
                f"{c['origin_1']}, {c['origin_2']}", str(c["rating"]), f"${c['100g_USD']:.2f}",
                f"{agtron(c['agtron_whole'])} / {agtron(c['agtron_ground'])}", c["flavor_tags"],
                *[f"{c[k]}/5 ({LEVELS[c[k]].lower()})" for k in TASTES]]

    st.dataframe(pd.DataFrame({
        "Atribut": ["Nama", "Roaster", "Roast", "Sajian", "Seduh", "Asal", "Rating",
                    "Harga / 100g", "Agtron", "Rasa", *TASTES.values()],
        "Kopi 1": column(c1),
        "Kopi 2": column(c2),
    }), hide_index=True)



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

st.markdown("<div class='footer'>Koffee Craft · Final Project PSDA · Foto dari Unsplash</div>",
            unsafe_allow_html=True)
st.toggle("Algorithm Inspector (mode presentasi)", key="inspector")

reopen = st.session_state.pop("reopen", None)
if reopen is not None:
    show_detail(reopen)

st.markdown("<div class='footer'>Koffee Craft · Final Project PSDA · Foto dari Unsplash</div>",
            unsafe_allow_html=True)
st.toggle("Algorithm Inspector (mode presentasi)", key="inspector")

reopen = st.session_state.pop("reopen", None)
if reopen is not None:
    show_detail(reopen)

compare_notice()
