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
    min-height: 520px; justify-content: center; position: relative; overflow: hidden;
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

/* Isi kartu */
.card-name {
  font-weight: 700; color: #2A1810; margin-top: 6px;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.card-meta {
  color: #7A6453; font-size: .85rem; margin: 3px 0 4px;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.card-meta::before, .pin::before {
  content: ""; display: inline-block; width: 14px; height: 14px; margin-right: 6px; vertical-align: -2px;
  background: url("data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%23C4773B'%3E%3Cpath d='M12 2C8.1 2 5 5.1 5 9c0 5.2 7 13 7 13s7-7.8 7-13c0-3.9-3.1-7-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z'/%3E%3C/svg%3E") no-repeat center / contain;
}

/* Tiga kolom tengah: Asal biji | Rating | Rasa */
.stat-row { display: flex; margin: 16px 0 26px; }
.stat-item { flex: 1; text-align: center; padding: 2px 6px; min-width: 0; }
.stat-item + .stat-item { border-left: 1px solid #E9DCCB; }
.stat-val {
  font-family: 'Playfair Display', serif; font-weight: 800; color: #2A1810;
  font-size: 1.05rem; line-height: 1.25; height: 2.8em; overflow: hidden;
  display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center;
}
.stat-label { font-size: .75rem; color: #7A6453; margin-top: 4px; }

/* Bintang rating: 5 bintang, yang terisi sesuai rating */
.star-rate { font-size: .95rem; letter-spacing: 2px; line-height: 1; margin-bottom: 3px; }
.star-rate .on  { color: #C4773B; }
.star-rate .off { color: #E9DCCB; }

/* Bar asam / pahit / manis */
.taste-bars { margin-bottom: 26px; }
.tb-row { display: flex; align-items: center; gap: 10px; margin: 9px 0; }
.tb-label { width: 44px; flex-shrink: 0; font-size: .8rem; font-weight: 600; color: #2A1810; }
.tb-track { flex: 1; height: 8px; border-radius: 999px; background: #F1E7DA; overflow: hidden; }
.tb-fill { height: 100%; border-radius: 999px; background: #C4773B; }
.tb-pct { width: 38px; flex-shrink: 0; text-align: right; font-size: .78rem; color: #7A6453; }


/* Dialog detail */
.d-name {
  font-family: 'Playfair Display', serif; font-weight: 800; color: #2A1810;
  font-size: 2.3rem; line-height: 1.15; margin: 4px 0 8px;
}
.d-meta { color: #7A6453; font-size: 1rem; margin-bottom: 16px; }
div[role="dialog"] [data-testid="stMetricLabel"] p { font-size: 1.05rem; }
.d-summary { font-size: 1.2rem; line-height: 1.65; color: #4A372A; margin-bottom: 22px; }

/* Tabel spesifikasi */
.spec { border-top: 1px solid #2A1810; margin-bottom: 28px; }
.spec-row {
  display: flex; justify-content: space-between; align-items: baseline; gap: 24px;
  padding: 14px 0; border-bottom: 1px solid #E1D3C0; font-size: 1.05rem;
}
.spec-row .k { color: #7A6453; }
.spec-row .v { color: #2A1810; font-weight: 600; text-align: right; }
.dots { color: #C4773B; letter-spacing: 2px; margin-right: 8px; }

.spec-row {
  display: flex; justify-content: space-between; align-items: baseline; gap: 24px;
  padding: 14px 0; border-bottom: 1px solid #E1D3C0; font-size: 1.05rem;
}
.spec-row .k { color: #7A6453; }
.spec-row .v { color: #2A1810; font-weight: 600; text-align: right; }
.dots { color: #C4773B; letter-spacing: 2px; margin-right: 8px; }

.card-meta {
  color: #7A6453; font-size: .85rem; margin: 3px 0 4px;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.card-meta::before, .pin::before {
  content: ""; display: inline-block; width: 14px; height: 14px; margin-right: 6px; vertical-align: -2px;
  background: url("data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%23C4773B'%3E%3Cpath d='M12 2C8.1 2 5 5.1 5 9c0 5.2 7 13 7 13s7-7.8 7-13c0-3.9-3.1-7-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z'/%3E%3C/svg%3E") no-repeat center / contain;
}

/* Tombol bookmark: gambar SVG penuh, tanpa bulatan */
[class*="st-key-dlg_save_"] { width: auto !important; flex: 0 0 auto; }
[class*="st-key-dlg_save_"] button {
  background: transparent; border: 0; box-shadow: none;
  padding: 0 2px; min-height: 0; min-width: 0; height: auto; width: auto;
  display: flex; align-items: center; justify-content: center;
}
[class*="st-key-dlg_save_"] button:hover,
[class*="st-key-dlg_save_"] button:focus,
[class*="st-key-dlg_save_"] button:active { background: transparent; box-shadow: none; }
[class*="st-key-dlg_save_"] [data-testid="stMarkdownContainer"],
[class*="st-key-dlg_save_"] [data-testid="stIconMaterial"] { display: none; }
[class*="st-key-dlg_save_"] button::before {
  content: ""; display: block;
  flex: 0 0 auto;
  width: 30px; min-width: 30px;
  height: 42px; min-height: 42px;
  background-repeat: no-repeat; background-position: center; background-size: contain;
}
/* Belum disimpan: putih penuh, garis tepi sangat tipis */
.st-key-dlg_save_off button::before {
  background-image: url("data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M6 3h12a1 1 0 0 1 1 1v17.2a.5.5 0 0 1-.8.4L12 17l-6.2 4.6a.5.5 0 0 1-.8-.4V4a1 1 0 0 1 1-1z' fill='%23FFFFFF' stroke='%23B8A593' stroke-width='0.8'/%3E%3C/svg%3E");
}

/* Sudah disimpan: terisi penuh cokelat tua */
.st-key-dlg_save_on button::before {
  background-image: url("data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M6 3h12a1 1 0 0 1 1 1v17.2a.5.5 0 0 1-.8.4L12 17l-6.2 4.6a.5.5 0 0 1-.8-.4V4a1 1 0 0 1 1-1z' fill='%232A1810'/%3E%3C/svg%3E");
}

/* Tiga kolom tengah: Asal biji | Rating | Rasa */
.stat-row { display: flex; margin: 16px 0 26px; }
.stat-item { flex: 1; text-align: center; padding: 2px 6px; min-width: 0; }
.stat-item + .stat-item { border-left: 1px solid #E9DCCB; }
.stat-val {
  font-family: 'Playfair Display', serif; font-weight: 800; color: #2A1810;
  font-size: 1.05rem; line-height: 1.25; height: 2.8em; overflow: hidden;
  display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center;
}
.stat-label { font-size: .75rem; color: #7A6453; margin-top: 4px; }

/* Bintang rating: 5 bintang, yang terisi sesuai rating */
.star-rate { font-size: .95rem; letter-spacing: 2px; line-height: 1; margin-bottom: 3px; }
.star-rate .on  { color: #C4773B; }
.star-rate .off { color: #E9DCCB; }


/* Kartu satu baris ikut sama tinggi, juga saat salah satu "Show more" dibuka */
[data-testid="stHorizontalBlock"]:has([class*="st-key-card_"]) { align-items: stretch; }
[data-testid="stColumn"]:has([class*="st-key-card_"]) > [data-testid="stVerticalBlock"],
[data-testid="stColumn"]:has([class*="st-key-card_"]) > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"],
[data-testid="stColumn"]:has([class*="st-key-card_"]) > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"],
[class*="st-key-card_"] { height: 100%; }
.footer { margin-top: 56px; padding: 28px; border-radius: 22px; background: #2A1810; color: #CDB9A2; text-align: center; }

/* Carousel fitur: geser ke samping */
.st-key-carousel {
  flex-wrap: nowrap !important; overflow-x: auto; overflow-y: hidden;
  gap: 18px !important; padding: 8px 4px 24px;
  scroll-snap-type: x mandatory; scroll-padding-left: 4px;
  scrollbar-width: thin; scrollbar-color: #C4773B #EFE4D6;
}
.st-key-carousel > * {
  flex: 0 0 min(340px, 82vw) !important; width: min(340px, 82vw) !important;
  scroll-snap-align: start;
}
.st-key-carousel [class*="st-key-feat_"] { height: 100%; }
.fc-photo {
  position: relative; height: 230px; border-radius: 16px;
  background-size: cover; background-position: center; background-color: #6F4E37;
}
.fc-title {
  position: absolute; left: 16px; right: 16px; bottom: 14px;
  font-family: 'Playfair Display', serif; font-weight: 800; font-size: 1.4rem; color: #FFF6EA;
}
.fc-text { color: #6E5949; font-size: .9rem; line-height: 1.55; min-height: 4.6em; margin: 12px 2px 6px; }

/* Dashboard: panel gelap dengan foto kopi */
.st-key-dash {
  margin-top: 56px; padding: 40px clamp(20px, 4vw, 48px) 36px; border-radius: 28px;
  background: linear-gradient(rgba(25,12,6,.90), rgba(25,12,6,.86)), url('__DASH__') center bottom/cover, #1E0F08;
}
.st-key-dash .section { margin-top: 0; }
.st-key-dash .section h2 { color: #FFF6EA; }
.st-key-dash .section p { color: #CDB9A2; }
.st-key-dash [data-testid="stMarkdownContainer"] p,
.st-key-dash [data-testid="stMarkdownContainer"] strong { color: #E7D6C2; }
.st-key-dash [data-testid="stCaptionContainer"] { color: #CDB9A2; }
.st-key-dash [data-testid="stMetric"] { background: rgba(255,255,255,.06); border: 1px solid rgba(246,231,210,.2); }
.st-key-dash [data-testid="stMetric"] [data-testid="stMetricLabel"] p { color: #CDB9A2; }
.st-key-dash [data-testid="stMetric"] [data-testid="stMetricValue"] { color: #FFF6EA; }
.st-key-dash .stTabs [data-baseweb="tab"] { color: #CDB9A2; }
.st-key-dash .stTabs [aria-selected="true"] { color: #E0A266; }
.st-key-dash .stTabs [data-baseweb="tab-highlight"] { background-color: #E0A266; }
.st-key-dash .stTabs [data-baseweb="tab-border"] { background-color: rgba(246,231,210,.2); }
.st-key-dash [data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; }

/* Pilih tingkat sangrai: kartu foto dengan bingkai putih, satu baris */
[class*="st-key-rcard_"] {
  position: relative; padding: 5px; gap: 0 !important; border-radius: 22px;
  background: #FFFFFF; box-shadow: 0 8px 22px rgba(60, 35, 15, .16);
}
.rc-photo {
  height: 200px; border-radius: 18px;
  background-size: cover; background-position: center; background-color: #6F4E37;
}

/* Tombol pil melayang di pojok kanan bawah foto */
[class*="st-key-roast_"] { position: absolute; right: 14px; bottom: 14px; width: auto !important; z-index: 2; }
[class*="st-key-roast_"] button {
  min-height: 0; height: 34px; padding: 0 14px; border-radius: 999px;
  background: rgba(40, 25, 15, .38); backdrop-filter: blur(8px);
  border: 1px solid rgba(255, 255, 255, .45);
}
[class*="st-key-roast_"] button:hover { background: rgba(40, 25, 15, .55); border-color: rgba(255, 255, 255, .75); }
[class*="st-key-roast_"] button p { color: #FFFFFF; font-size: .85rem; font-weight: 600; }
[class*="st-key-roast_"] [data-testid="stIconMaterial"] { color: #FFFFFF; font-size: 1.1rem; }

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

ROAST_CSS = """
<style>
[class*="st-key-rcard_"] {
  position: relative; padding: 5px; gap: 0 !important; border-radius: 22px;
  background: #FFFFFF; box-shadow: 0 8px 22px rgba(60, 35, 15, .16);
}
.rc-photo {
  height: 200px; border-radius: 18px;
  background-size: cover; background-position: center; background-color: #6F4E37;
}
[class*="st-key-roast_"] { position: absolute; right: 14px; bottom: 14px; width: auto !important; z-index: 2; }
[class*="st-key-roast_"] button {
  min-height: 0; height: 34px; padding: 0 14px; border-radius: 999px;
  background: rgba(40, 25, 15, .38); backdrop-filter: blur(8px);
  border: 1px solid rgba(255, 255, 255, .45);
}
[class*="st-key-roast_"] button:hover { background: rgba(40, 25, 15, .55); border-color: rgba(255, 255, 255, .75); }
[class*="st-key-roast_"] button p { color: #FFFFFF; font-size: .85rem; font-weight: 600; }
[class*="st-key-roast_"] [data-testid="stIconMaterial"] { color: #FFFFFF; font-size: 1.1rem; }
</style>
"""

EXTRA_CSS = """
<style>
/* Bookmark di kartu */
[class*="st-key-card_"] { position: relative; }
[class*="st-key-bm_"] {
  position: absolute; top: 178px; right: 14px; z-index: 3;
  width: auto !important;
}
.card-name, .card-meta { padding-right: 38px; }

[class*="st-key-bm_"] button {
  background: transparent; border: 0; box-shadow: none;
  padding: 0 2px; min-height: 0; min-width: 0; height: auto; width: auto;
  display: flex; align-items: center; justify-content: center;
}
[class*="st-key-bm_"] button:hover,
[class*="st-key-bm_"] button:focus,
[class*="st-key-bm_"] button:active { background: transparent; box-shadow: none; }
[class*="st-key-bm_"] [data-testid="stMarkdownContainer"],
[class*="st-key-bm_"] [data-testid="stIconMaterial"] { display: none; }
[class*="st-key-bm_"] button::before {
  content: ""; display: block; flex: 0 0 auto;
  width: 26px; min-width: 26px; height: 34px; min-height: 34px;
  background-repeat: no-repeat; background-position: center; background-size: contain;
}
[class*="st-key-bm_off_"] button::before {
  background-image: url("data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M6 3h12a1 1 0 0 1 1 1v17.2a.5.5 0 0 1-.8.4L12 17l-6.2 4.6a.5.5 0 0 1-.8-.4V4a1 1 0 0 1 1-1z' fill='%23FFFFFF' stroke='%23B8A593' stroke-width='1'/%3E%3C/svg%3E");
}
[class*="st-key-bm_on_"] button::before {
  background-image: url("data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M6 3h12a1 1 0 0 1 1 1v17.2a.5.5 0 0 1-.8.4L12 17l-6.2 4.6a.5.5 0 0 1-.8-.4V4a1 1 0 0 1 1-1z' fill='%232A1810'/%3E%3C/svg%3E");
}

/* Bookmark di dialog detail */
[class*="st-key-dlgbm_"] { width: auto !important; flex: 0 0 auto; }
[class*="st-key-dlgbm_"] button {
  background: transparent; border: 0; box-shadow: none;
  padding: 0 2px; min-height: 0; min-width: 0; height: auto; width: auto;
  display: flex; align-items: center; justify-content: center;
}
[class*="st-key-dlgbm_"] button:hover,
[class*="st-key-dlgbm_"] button:focus,
[class*="st-key-dlgbm_"] button:active { background: transparent; box-shadow: none; }
[class*="st-key-dlgbm_"] [data-testid="stMarkdownContainer"],
[class*="st-key-dlgbm_"] [data-testid="stIconMaterial"] { display: none; }
[class*="st-key-dlgbm_"] button::before {
  content: ""; display: block; flex: 0 0 auto;
  width: 30px; min-width: 30px; height: 42px; min-height: 42px;
  background-repeat: no-repeat; background-position: center; background-size: contain;
}
.st-key-dlgbm_off button::before {
  background-image: url("data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M6 3h12a1 1 0 0 1 1 1v17.2a.5.5 0 0 1-.8.4L12 17l-6.2 4.6a.5.5 0 0 1-.8-.4V4a1 1 0 0 1 1-1z' fill='%23FFFFFF' stroke='%23B8A593' stroke-width='0.8'/%3E%3C/svg%3E");
}
.st-key-dlgbm_on button::before {
  background-image: url("data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M6 3h12a1 1 0 0 1 1 1v17.2a.5.5 0 0 1-.8.4L12 17l-6.2 4.6a.5.5 0 0 1-.8-.4V4a1 1 0 0 1 1-1z' fill='%232A1810'/%3E%3C/svg%3E");
}

/* Notifikasi kanan atas */
.st-key-notice {
  position: fixed; top: 84px; right: 20px; z-index: 1000010;
  width: min(420px, calc(100vw - 24px)) !important;
  padding: 14px 16px; border-radius: 20px; gap: 12px !important;
  background: #F3E4D1; border: 1px solid #E6D2B8; box-shadow: 0 14px 34px rgba(60, 35, 15, .22);
  animation: nt-in .25s ease-out;
}
@keyframes nt-in { from { opacity: 0; transform: translateY(-10px); } to { opacity: 1; transform: none; } }
.st-key-notice > *:first-child { flex: 1 1 auto; }
.nt-wrap { display: flex; align-items: center; gap: 14px; }
.nt-icon {
  width: 44px; height: 44px; flex: 0 0 44px; border-radius: 14px;
  background: #FBF3E8; color: #C4773B; font-size: 1.4rem; font-weight: 700;
  display: flex; align-items: center; justify-content: center;
}
.nt-title { font-weight: 700; color: #2A1810; font-size: 1rem; }
.nt-sub { color: #6E5949; font-size: .88rem; margin-top: 2px; }
.st-key-notice_close { margin-left: auto; width: auto !important; flex: 0 0 auto; }
.st-key-notice_close button {
  width: 34px; height: 34px; min-height: 0; padding: 0; border: 0; border-radius: 10px;
  background: rgba(196, 119, 59, .2); color: #2A1810;
}
.st-key-notice_close button:hover { background: rgba(196, 119, 59, .35); }
.st-key-notice_close [data-testid="stMarkdownContainer"] { display: none; }
.st-key-notice_close [data-testid="stIconMaterial"] { color: #2A1810; font-size: 1.2rem; }
</style>
"""

def inject_css():
    st.markdown(CSS.replace("__HERO__", img(BEANS, 1600)).replace("__DASH__", img(BEANS, 1600)),
                unsafe_allow_html=True)
    st.markdown(ROAST_CSS, unsafe_allow_html=True)
    st.markdown(EXTRA_CSS, unsafe_allow_html=True)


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
