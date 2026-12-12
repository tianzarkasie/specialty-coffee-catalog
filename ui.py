"""Tampilan: tema gelap ala kedai kopi (gaya, gambar, navbar, hero, dan komponen)."""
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


# Ikon garis sederhana (SVG), warnanya mengikuti teks
_SVG = ("<svg viewBox='0 0 24 24' width='30' height='30' fill='none' stroke='currentColor' "
        "stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'>{}</svg>")
ICONS = {
    "search": _SVG.format("<circle cx='11' cy='11' r='7'/><path d='M20 20l-4-4'/>"),
    "filter": _SVG.format("<path d='M4 5h16l-6 8v5l-4 2v-7z'/>"),
    "compass": _SVG.format("<circle cx='12' cy='12' r='9'/><path d='M15.5 8.5l-2 5-5 2 2-5z'/>"),
    "compare": _SVG.format("<path d='M7 4v16M17 4v16M4 8h6M14 16h6'/><circle cx='7' cy='8' r='0'/>"),
    "bean": _SVG.format("<ellipse cx='12' cy='12' rx='6' ry='9' transform='rotate(35 12 12)'/>"
                        "<path d='M9 6c3 3 3 9 6 12'/>"),
    "chart": _SVG.format("<path d='M4 20V10M10 20V4M16 20v-7M22 20H2'/>"),
    "heart": _SVG.format("<path d='M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z'/>"),
}

# Palet
INK = "#0F0B08"       # latar paling gelap (navbar, footer)
BG = "#15100C"        # latar halaman
CARD = "#1F1813"      # kartu
LINE = "#3A2E24"      # garis tipis
TEXT = "#EFE6DA"      # teks utama
MUTED = "#B3A492"     # teks sekunder
GOLD = "#C9A26B"      # aksen
CREAM = "#EFE6DA"     # pita krem
CREAM_TEXT = "#2A1E15"

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,500;0,700;1,500;1,600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');
html, body, .stApp, .stApp p, .stApp button, .stApp input, .stApp label { font-family: 'Plus Jakarta Sans', sans-serif; }
html { scroll-behavior: smooth; }
.stApp { background: __BG__; }
[data-testid="stMain"] { overflow-x: hidden; }
.bleed, .st-key-hero, .st-key-strip, .st-key-about { width: 100vw !important; max-width: 100vw !important;
  margin-left: calc(50% - 50vw) !important; }
header[data-testid="stHeader"], [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] { display: none; }
[data-testid="stMainBlockContainer"] { max-width: 1240px; padding: 92px 28px 40px; }
.stApp h1, .stApp h2, .stApp h3 { font-family: 'Playfair Display', serif !important; color: __TEXT__; font-weight: 600; }
.serif { font-family: 'Playfair Display', serif; }
.gold { color: __GOLD__; }
.kicker { color: __GOLD__; letter-spacing: 2.5px; text-transform: uppercase; font-size: .72rem; font-weight: 700; }

/* ---------- Navbar ---------- */
.st-key-navbar {
  position: fixed; top: 0; left: 0; right: 0; z-index: 1000; width: 100vw !important;
  padding: 12px max(28px, calc((100vw - 1240px) / 2 + 28px));
  background: rgba(15, 11, 8, .94); backdrop-filter: blur(10px);
  border-bottom: 1px solid __LINE__; justify-content: space-between;
}
.brand { display: flex; align-items: center; gap: 10px; white-space: nowrap; }
.brand .logo { color: __GOLD__; }
.brand b { font-family: 'Playfair Display', serif; font-size: 1.25rem; color: __TEXT__; letter-spacing: .5px; }
.brand small { display: block; font-size: .58rem; letter-spacing: 3px; color: __MUTED__; text-transform: uppercase; }
.st-key-nav_links button, .st-key-nav_actions button { min-height: 34px; }
.st-key-nav_links button p { font-size: .78rem; letter-spacing: 1.6px; text-transform: uppercase; font-weight: 600; }
.st-key-nav_links button { background: transparent !important; border: 0 !important; color: __MUTED__ !important;
  border-radius: 0 !important; border-bottom: 2px solid transparent !important; padding: 4px 10px !important; }
.st-key-nav_links button:hover { color: __TEXT__ !important; }
.st-key-nav_links button[data-testid="stBaseButton-primary"] { color: __TEXT__ !important; border-bottom-color: __GOLD__ !important; }
.st-key-nav_actions button { border-radius: 6px !important; font-size: .8rem; }
.st-key-nav_links button p { color: inherit !important; }
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) {
  background: rgba(201,162,107,.08) !important; border: 1px solid rgba(201,162,107,.3); }
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) * { color: #D9C4A3 !important; }
.inspector { border-left: 2px solid __GOLD__; padding: 4px 12px; margin: 12px 0; color: #B9A487; font-size: .82rem; }
.inspector b { color: __GOLD__; }

/* ---------- Tombol ---------- */
[data-testid="stMain"] button[data-testid="stBaseButton-primary"] {
  background: __GOLD__; border: 1px solid __GOLD__; color: __INK__; border-radius: 6px; font-weight: 600; }
[data-testid="stMain"] button[data-testid="stBaseButton-primary"] p { color: __INK__; font-weight: 600; }
[data-testid="stMain"] button[data-testid="stBaseButton-primary"]:hover { background: #D8B47F; border-color: #D8B47F; }
[data-testid="stMain"] button[data-testid="stBaseButton-secondary"] {
  background: transparent; border: 1px solid __LINE__; color: __TEXT__; border-radius: 6px; }
[data-testid="stMain"] button[data-testid="stBaseButton-secondary"]:hover { border-color: __GOLD__; color: __GOLD__; }

/* ---------- Hero ---------- */
.st-key-hero {
  min-height: min(720px, calc(100vh - 70px)); justify-content: center; overflow: hidden; margin-top: -32px;
  padding: 64px max(28px, calc((100vw - 1240px) / 2 + 28px));
  background: linear-gradient(90deg, __BG__ 28%, rgba(21,16,12,.72) 52%, rgba(21,16,12,.1)),
              linear-gradient(0deg, __BG__ 0%, rgba(21,16,12,0) 22%),
              url('__HERO__') center right/cover, __CARD__;
}
.stApp .hero-title { font-family: 'Playfair Display', serif; font-size: clamp(2.6rem, 5.5vw, 4.6rem);
  line-height: 1.06; color: __TEXT__; margin: 16px 0 18px; font-weight: 600; }
.stApp .hero-title i { color: __GOLD__; font-weight: 500; }
.stApp .hero-sub { color: __MUTED__; font-size: 1.02rem; max-width: 460px; line-height: 1.7; margin-bottom: 8px; }
.hero-proof { display: flex; align-items: center; gap: 12px; margin-top: 22px; color: __MUTED__; font-size: .85rem; }
.hero-proof .stars { color: __GOLD__; letter-spacing: 2px; }
.hero-proof b { color: __TEXT__; }

/* ---------- Pita fitur krem ---------- */
.st-key-strip { background: __CREAM__; padding: 30px max(28px, calc((100vw - 1240px) / 2 + 28px)); margin-top: 0; }
.st-key-strip * { color: __CREAM_TEXT__; }
.strip-item { display: flex; gap: 14px; align-items: flex-start; }
.strip-item .ic { color: #8A6235; flex: none; margin-top: 2px; }
.strip-item b { display: block; font-size: .8rem; letter-spacing: 1.4px; text-transform: uppercase; }
.strip-item span { font-size: .82rem; color: #5E4B3B !important; line-height: 1.5; }
.st-key-strip button { background: transparent !important; border: 0 !important; padding: 0 0 0 44px !important; min-height: 0 !important; }
.st-key-strip button p { color: #8A6235 !important; font-weight: 700; font-size: .8rem; }
.st-key-strip button:hover p { text-decoration: underline; }

/* ---------- Judul bagian ---------- */
.section { margin: 64px 0 16px; scroll-margin-top: 100px; }
.section h2 { margin: 6px 0 0; padding: 0; font-size: clamp(1.8rem, 3vw, 2.4rem); line-height: 1.15; }
.section p { color: __MUTED__; margin: 10px 0 0; max-width: 620px; line-height: 1.65; }
.rule { width: 46px; height: 2px; background: __GOLD__; margin: 16px 0 18px; }

/* ---------- Kartu ---------- */
[class*="st-key-card_"], [class*="st-key-mini_"] { gap: .35rem; padding-bottom: 18px; }
.photo { height: 190px; border-radius: 12px; background-size: cover; background-position: center; margin-bottom: 10px;
  background-color: #3A2B20; transition: transform .35s ease, filter .35s ease; }
[class*="st-key-card_"]:hover .photo, [class*="st-key-mini_"]:hover .photo { transform: scale(1.02); filter: brightness(1.08); }
/* tombol di kartu jadi tautan teks */
[class*="st-key-card_"] button, [class*="st-key-mini_"] button {
  background: transparent !important; border: 0 !important; padding: 0 !important; min-height: 0 !important;
  justify-content: flex-start !important; }
[class*="st-key-card_"] button p, [class*="st-key-mini_"] button p { color: __GOLD__ !important; font-size: .8rem;
  font-weight: 600; letter-spacing: 1px; text-transform: uppercase; }
[class*="st-key-card_"] button:hover p, [class*="st-key-mini_"] button:hover p { text-decoration: underline; }
/* pilihan selera: dipisah garis, bukan kotak */
[class*="st-key-feat_"] { border-top: 1px solid __LINE__; padding-top: 18px; }
[class*="st-key-feat_"] button, .st-key-roastrow button {
  background: transparent !important; border: 0 !important; padding: 0 !important; min-height: 0 !important;
  justify-content: flex-start !important; }
[class*="st-key-feat_"] button p, .st-key-roastrow button p { color: __GOLD__ !important; font-weight: 600; font-size: .85rem; }
[class*="st-key-feat_"] button:hover p, .st-key-roastrow button:hover p { text-decoration: underline; }
.st-key-roastrow { margin-top: 28px; }
.photo.tall { height: 100%; min-height: 440px; border-radius: 14px; }
.photo.small { height: 150px; }
.c-name { font-family: 'Playfair Display', serif; font-size: 1.12rem; color: __TEXT__; line-height: 1.3; margin-top: 4px; }
.c-meta { color: __MUTED__; font-size: .8rem; margin-top: 2px; }
.c-desc { color: #CFC2B2; font-size: .86rem; line-height: 1.55; margin: 8px 0 4px; }
.c-price { display: flex; justify-content: space-between; align-items: baseline; margin-top: 8px;
  padding-top: 8px; border-top: 1px solid __LINE__; margin-bottom: 8px; }
.c-price b { color: __GOLD__; font-size: 1.05rem; }
.c-price span { color: __MUTED__; font-size: .8rem; }
.taste { font-size: .78rem; color: __GOLD__; letter-spacing: .4px; margin: 6px 0 2px; }
.feat-title { font-family: 'Playfair Display', serif; font-size: 1.2rem; color: __TEXT__; }
.taste-text, .feat-text { color: __MUTED__; font-size: .88rem; margin: 4px 0 10px; line-height: 1.55; }

/* ---------- Tentang ---------- */
.st-key-about { gap: 0 !important; margin-top: 72px; }
.st-key-about [data-testid="stColumn"] { padding: 0 !important; }
.st-key-about .photo.tall { border-radius: 0; min-height: 480px; }
.st-key-about_text { min-height: 480px; background: __CREAM__; padding: 56px max(28px, calc((100vw - 1240px) / 2 + 28px)) 56px 56px;
  height: 100%; justify-content: center; }
.st-key-about_text * { color: __CREAM_TEXT__; }
.st-key-about_text .kicker { color: #8A6235 !important; }
.st-key-about_text h2 { font-family: 'Playfair Display', serif; font-size: 2.1rem; margin: 8px 0 0; line-height: 1.15; }
.st-key-about_text p { color: #5E4B3B !important; line-height: 1.7; }
.about-points { display: flex; gap: 18px; flex-wrap: wrap; margin-top: 18px; }
.about-points div { flex: 1 1 140px; display: flex; gap: 10px; }
.about-points .ic { color: #8A6235 !important; flex: none; }
.about-points b { display: block; font-size: .85rem; }
.about-points span { font-size: .78rem; color: #6E5949 !important; }

/* ---------- Banner halaman ---------- */
.banner { width: 100vw; margin-left: calc(50% - 50vw); margin-top: -32px; margin-bottom: 22px;
  padding: 72px max(28px, calc((100vw - 1240px) / 2 + 28px)) 48px; background-size: cover; background-position: center; }
.banner .t { font-family: 'Playfair Display', serif; font-size: 2.4rem; color: __TEXT__; }
.banner .d { color: __MUTED__; max-width: 640px; margin-top: 6px; }
.steps { display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 22px; }
.steps div { flex: 1 1 220px; border-left: 1px solid __LINE__; padding: 2px 16px; font-size: .86rem; color: #CFC2B2; }
.steps b { color: __GOLD__; margin-right: 8px; font-family: 'Playfair Display', serif; }

/* ---------- Lain-lain ---------- */
[data-testid="stExpander"] details { border: 0 !important; border-bottom: 1px solid __LINE__ !important; border-radius: 0 !important; }
[data-testid="stExpander"] summary { padding-left: 0 !important; }
[data-testid="stMetric"] { border-left: 1px solid __LINE__; padding: 4px 18px; }
[data-testid="stMetricValue"] { font-family: 'Playfair Display', serif; color: __GOLD__; }
.footer { margin-top: 64px; padding: 34px 28px; border-top: 1px solid __LINE__; color: __MUTED__;
  display: flex; justify-content: space-between; flex-wrap: wrap; gap: 12px; font-size: .85rem; }
.footer b { font-family: 'Playfair Display', serif; color: __TEXT__; font-size: 1.1rem; }

@supports (animation-timeline: view()) {
  .section, .photo { animation: rise linear both; animation-timeline: view(); animation-range: entry 0% entry 55%; }
  @keyframes rise { from { opacity: 0; transform: translateY(24px); } to { opacity: 1; transform: none; } }
}
@media (max-width: 900px) {
  .st-key-navbar { flex-wrap: wrap !important; gap: 6px !important; }
  [data-testid="stMainBlockContainer"] { padding-top: 190px; }
  .photo.tall { min-height: 260px; }
  .st-key-about_text { padding: 36px 28px; }
}
</style>
"""


def inject_css():
    css = CSS.replace("__HERO__", img(CAFE, 1800))
    for name, value in {"__BG__": BG, "__INK__": INK, "__CARD__": CARD, "__LINE__": LINE, "__TEXT__": TEXT,
                        "__MUTED__": MUTED, "__GOLD__": GOLD, "__CREAM_TEXT__": CREAM_TEXT,
                        "__CREAM__": CREAM}.items():
        css = css.replace(name, value)
    st.markdown(css, unsafe_allow_html=True)


def go(page):
    st.session_state.page = page


def navbar():
    s = st.session_state
    links = ["Beranda", "Cari Kopi", "Katalog", "Jelajah"]
    with st.container(key="navbar", horizontal=True, vertical_alignment="center"):
        st.markdown(
            f"<div class='brand'><span class='logo'>{ICONS['bean']}</span>"
            "<div><b>Koffee Craft</b><small>Specialty Coffee Catalog</small></div></div>",
            unsafe_allow_html=True, width="content",
        )
        with st.container(key="nav_links", horizontal=True, width="content", gap="small"):
            for page in links:
                st.button(page, key=f"nav_{page}", on_click=go, args=(page,),
                          type="primary" if s.page == page else "secondary")
        with st.container(key="nav_actions", horizontal=True, width="content", gap="small"):
            st.button(f"♡ Rak ({len(s.wishlist)})", key="nav_Rak Saya", on_click=go, args=("Rak Saya",),
                      type="primary" if s.page == "Rak Saya" else "secondary")
            st.button(f"⇄ Banding ({len(s.compare_ids)}/2)", key="nav_Bandingkan", on_click=go,
                      args=("Bandingkan",), type="primary" if s.page == "Bandingkan" else "secondary")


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


def section(title, text="", anchor="", kicker=""):
    attr = f" id='{anchor}'" if anchor else ""
    top = f"<div class='kicker'>{kicker}</div>" if kicker else ""
    body = f"<p>{text}</p>" if text else ""
    st.markdown(f"<div class='section'{attr}>{top}<h2>{title}</h2>{body}</div>", unsafe_allow_html=True)


def banner(title, text, photo_id, steps):
    st.markdown(
        "<div class='banner' style=\"background-image:linear-gradient(90deg,rgba(21,16,12,.97) 38%,"
        f"rgba(21,16,12,.45)),url('{img(photo_id, 1400)}')\">"
        f"<div class='kicker'>Koffee Craft</div><div class='t'>{title}</div><div class='d'>{text}</div></div>"
        "<div class='steps'>"
        + "".join(f"<div><b>0{i}</b>{step}</div>" for i, step in enumerate(steps, 1))
        + "</div>",
        unsafe_allow_html=True,
    )


def photo(url, size=""):
    st.markdown(f"<div class='photo {size}' style=\"background-image:url('{url}')\"></div>",
                unsafe_allow_html=True)
