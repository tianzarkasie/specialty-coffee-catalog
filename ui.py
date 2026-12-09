"""Tampilan: gaya, gambar, navbar, hero, dan banner halaman."""
import streamlit as st
import streamlit.components.v1 as components


def img(photo_id, width=900):
    return f"https://images.unsplash.com/photo-{photo_id}?auto=format&fit=crop&w={width}&q=80"


BEANS = "1447933601403-0c6688de566e"
CUP = "1514432324607-a09d9b4aefdd"
CHEERS = "1495474472287-4d71bcdd2085"
LATTES = "1509042239860-f550ce710b93"
BREWING = "1442512595331-e89e73853f31"
GRIND = "1511920170033-f8396924c348"
CAFE = "1501339847302-ac426a4a7cbb"
ESPRESSO = "1510591509098-f4fdc6d0ff04"
ICED = "1517701604599-bb29b565090c"
BLACK = "1521302080334-4bebac2763a6"
TOOLS = "1497935586351-b67a49e012bf"

ROAST_IMAGES = {
    "Light": [BLACK, BREWING],
    "Medium-Light": [CUP, LATTES, CHEERS],
    "Medium": [GRIND, ICED],
    "Medium-Dark": [ESPRESSO, TOOLS],
    "Dark": [BEANS],
}


def coffee_image(roast, coffee_id):
    options = ROAST_IMAGES.get(roast, [BEANS])
    return img(options[int(coffee_id) % len(options)], 600)


CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,600;0,800;1,500&family=Plus+Jakarta+Sans:wght@400;500;700&display=swap');
html, body, .stApp, .stApp p, .stApp button, .stApp input { font-family: 'Plus Jakarta Sans', sans-serif; }
html { scroll-behavior: smooth; }
.stApp { background: #F8F2EA; }
header[data-testid="stHeader"], [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] { display: none; }
[data-testid="stMainBlockContainer"] { max-width: 1200px; padding: 96px 24px 40px; }
.stApp h2, .stApp h3, .display { font-family: 'Playfair Display', serif !important; color: #2A1810; }

/* Navbar */
.st-key-navbar {
  position: fixed; top: 12px; left: 50%; transform: translateX(-50%); z-index: 1000;
  width: min(1160px, calc(100vw - 24px)) !important; padding: 10px 18px;
  background: rgba(36, 20, 12, .93); backdrop-filter: blur(10px);
  border-radius: 999px; box-shadow: 0 10px 30px rgba(30, 15, 5, .28);
}
.brand { font-family: 'Playfair Display', serif; font-size: 1.3rem; font-weight: 800; color: #F6E7D2; white-space: nowrap; margin-right: 12px; }
.brand span { color: #D98E4A; }
.st-key-navbar button { background: transparent; border: 0; border-radius: 999px; color: #EBDCC9; padding: 4px 14px; }
.st-key-navbar button:hover { background: rgba(255,255,255,.1); color: #fff; }
.st-key-navbar button[data-testid="stBaseButton-primary"] { background: #C4773B; color: #fff; }

/* Tombol umum */
[data-testid="stMain"] button[data-testid="stBaseButton-primary"] { background: #C4773B; border-color: #C4773B; color: #fff; border-radius: 999px; }
[data-testid="stMain"] button[data-testid="stBaseButton-secondary"] { border-radius: 999px; }

/* Hero */
.st-key-hero {
  min-height: calc(100vh - 120px); justify-content: center; position: relative; overflow: hidden;
  padding: 56px clamp(24px, 6vw, 72px); border-radius: 28px;
  background: linear-gradient(90deg, rgba(25,12,6,.95) 35%, rgba(25,12,6,.35)), url('__HERO__') center/cover, #2A1810;
}
.hero-ghost { position: absolute; top: 8px; left: 0; font-family: 'Playfair Display', serif; font-size: clamp(5rem, 15vw, 12rem); font-weight: 800; color: rgba(246,231,210,.07); white-space: nowrap; pointer-events: none; }
.hero-kicker { color: #E0A266; letter-spacing: 3px; text-transform: uppercase; font-size: .8rem; font-weight: 700; }
.stApp .hero-title { font-family: 'Playfair Display', serif; font-size: clamp(2.6rem, 6vw, 5rem); line-height: 1.05; font-weight: 800; color: #FFF6EA; margin: 12px 0 18px; }
.stApp .hero-sub { color: #E7D6C2; font-size: 1.08rem; max-width: 520px; line-height: 1.65; }
.st-key-hero button[data-testid="stBaseButton-secondary"] { background: transparent; color: #FFF6EA; border: 1px solid #FFF6EA; }
.hero-stats { display: flex; gap: 40px; flex-wrap: wrap; margin-top: 26px; color: #CDB9A2; font-size: .85rem; }
.hero-stats b { display: block; font-family: 'Playfair Display', serif; font-size: 1.8rem; color: #FFF6EA; }
.stApp a.scroll-cue { color: #E0A266; text-decoration: none; font-weight: 700; margin-top: 18px; display: inline-block; }

/* Judul bagian dan banner halaman */
.section { margin: 48px 0 8px; scroll-margin-top: 100px; }
.section h2 { margin: 0; padding: 0; font-size: 2rem; font-family: 'Playfair Display', serif; color: #2A1810; }
.section p { color: #7A6453; margin: 6px 0 0; }
.banner { border-radius: 22px; padding: 38px 36px; margin-bottom: 14px; background-size: cover; background-position: center; }
.banner .t { font-family: 'Playfair Display', serif; font-size: 2.3rem; font-weight: 800; color: #FFF6EA; }
.banner .d { color: #E7D6C2; max-width: 640px; margin-top: 6px; }
.steps { display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 20px; }
.steps div { flex: 1 1 220px; background: #FFFDF9; border: 1px solid #E9DCCB; border-radius: 14px; padding: 12px 14px; font-size: .88rem; color: #4A372A; }
.steps b { color: #C4773B; margin-right: 6px; }

/* Kartu */
[class*="st-key-card_"], [class*="st-key-feat_"] { background: #FFFDF9; border-radius: 18px; box-shadow: 0 6px 20px rgba(60,35,15,.07); }
.photo { height: 160px; border-radius: 12px; background-size: cover; background-position: center; background-color: #6F4E37; }
.feat-title { font-family: 'Playfair Display', serif; font-size: 1.25rem; font-weight: 800; color: #2A1810; }
.taste { font-size: .82rem; color: #8A5A34; letter-spacing: .5px; margin: 2px 0 8px; }
.taste-text { color: #6E5949; font-size: .9rem; margin-bottom: 8px; }
.feat-text { color: #6E5949; font-size: .88rem; min-height: 88px; }
/* Isi kartu: tinggi teks dibuat seragam supaya semua kartu sama panjang */
.card-name {
  font-weight: 700; color: #2A1810; line-height: 1.35; margin-top: 6px;
  min-height: 2.7em;
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
}
.card-meta {
  color: #7A6453; font-size: .85rem; margin: 2px 0 6px;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.card-rating { color: #2A1810; font-size: .95rem; margin-bottom: 6px; }
.card-tags {
  color: #7A6453; font-size: .82rem; line-height: 1.4;
  min-height: 4.2em;
  display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden;
}

/* Rating asam / pahit / manis, gaya angka + bintang */
.taste-row { display: flex; margin: 10px 0 8px; }
.taste-item { flex: 1; text-align: center; padding: 2px 6px; }
.taste-item + .taste-item { border-left: 1px solid #E9DCCB; }
.taste-num { font-family: 'Playfair Display', serif; font-size: 1.5rem; font-weight: 800; color: #2A1810; line-height: 1.1; }
.taste-stars { font-size: 1rem; letter-spacing: 2px; margin: 2px 0; }
.taste-stars .on  { color: #C4773B; }
.taste-stars .off { color: #E9DCCB; }
.taste-label { font-size: .75rem; color: #7A6453; }

/* Tombol "Show more" (expander deskripsi) */
[class*="st-key-card_"] [data-testid="stExpander"] { border: none; }
[class*="st-key-card_"] [data-testid="stExpander"] summary { color: #C4773B; font-weight: 600; padding-left: 0; }

/* Kartu satu baris ikut sama tinggi, juga saat salah satu "Show more" dibuka */
[data-testid="stHorizontalBlock"]:has([class*="st-key-card_"]) { align-items: stretch; }
[data-testid="stColumn"]:has([class*="st-key-card_"]) > [data-testid="stVerticalBlock"],
[data-testid="stColumn"]:has([class*="st-key-card_"]) > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"],
[data-testid="stColumn"]:has([class*="st-key-card_"]) > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"],
[class*="st-key-card_"] { height: 100%; }
.footer { margin-top: 56px; padding: 28px; border-radius: 22px; background: #2A1810; color: #CDB9A2; text-align: center; }

/* Muncul halus saat di-scroll (browser yang mendukung) */
@supports (animation-timeline: view()) {
  .section, .photo { animation: rise linear both; animation-timeline: view(); animation-range: entry 0% entry 60%; }
  @keyframes rise { from { opacity: 0; transform: translateY(28px); } to { opacity: 1; transform: none; } }
}
@media (max-width: 800px) {
  .st-key-navbar { border-radius: 20px; }
  [data-testid="stMainBlockContainer"] { padding-top: 170px; }
}
</style>
"""


def inject_css():
    st.markdown(CSS.replace("__HERO__", img(BEANS, 1600)), unsafe_allow_html=True)


def go(page):
    st.session_state.page = page


def navbar():
    s = st.session_state
    labels = {
        "Beranda": "Beranda",
        "Cari Kopi": "Cari Kopi",
        "Katalog": "Katalog",
        "Jelajah": "Jelajah",
        "Rak Saya": f"♡ Rak ({len(s.wishlist)})",
        "Bandingkan": f"⇄ Banding ({len(s.compare_ids)}/2)",
    }
    with st.container(key="navbar", horizontal=True, vertical_alignment="center"):
        st.markdown("<div class='brand'>Koffee<span>Craft</span></div>", unsafe_allow_html=True, width="content")
        for page, text in labels.items():
            st.button(text, key=f"nav_{page}", on_click=go, args=(page,),
                      type="primary" if s.page == page else "secondary")


def scroll_top_on_change():
    """Streamlit mempertahankan posisi scroll, jadi naikkan lagi saat ganti halaman."""
    s = st.session_state
    if s.get("last_page") == s.page:
        return
    s.last_page = s.page
    s.nav_count = s.get("nav_count", 0) + 1
    script = (f"<script>/*{s.nav_count}*/(window.parent||window).document"
              ".querySelector('[data-testid=\"stMain\"]')?.scrollTo(0,0)</script>")
    try:
        st.html(script, unsafe_allow_javascript=True)
    except TypeError:  # Streamlit lama
        components.html(script, height=0)


def section(title, text, anchor=""):
    attr = f" id='{anchor}'" if anchor else ""
    st.markdown(f"<div class='section'{attr}><h2>{title}</h2><p>{text}</p></div>", unsafe_allow_html=True)


def banner(title, text, photo, steps):
    st.markdown(
        "<div class='banner' style=\"background-image:linear-gradient(90deg,rgba(25,12,6,.94) 40%,"
        f"rgba(25,12,6,.35)),url('{img(photo, 1400)}')\">"
        f"<div class='t'>{title}</div><div class='d'>{text}</div></div>"
        "<div class='steps'>"
        + "".join(f"<div><b>{i}</b>{step}</div>" for i, step in enumerate(steps, 1))
        + "</div>",
        unsafe_allow_html=True,
    )


def photo(url):
    st.markdown(f"<div class='photo' style=\"background-image:url('{url}')\"></div>", unsafe_allow_html=True)
