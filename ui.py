"""Komponen tampilan, sistem token CSS, dan kartu Specialty Cupping Sheet untuk RoastLedger."""
import html

import streamlit as st
import streamlit.components.v1 as components

from theme import ROAST_COLORS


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


def html_esc(text):
    """Escape karakter khusus HTML agar data kopi aman dirender."""
    return html.escape("" if text is None else str(text), quote=True)


def _clean_str(val):
    if val is None or val != val:
        return ""
    return str(val).strip()


def _roast_badge_style(roast):
    bg = ROAST_COLORS.get(roast, "#6E3B1E")
    text_color = "#1D140F" if roast in ("Light", "Medium-Light") else "#FFFDF9"
    return bg, text_color


CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Fraunces:opsz,wght@9..144,400;9..144,600;9..144,700&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {
  --bg-canvas: #F6F1E9;
  --bg-surface: #FFFDF9;
  --bg-muted: #EFE8DD;
  --bg-dark: #1D140F;
  --ink-primary: #1D140F;
  --ink-muted: #6B5B4E;
  --ink-on-dark: #F6F1E9;
  --ink-on-dark-muted: #CFC3B6;
  --accent-moss: #2C4A34;
  --accent-moss-tint: #EEF3EF;
  --accent-moss-light: #8FB89B;
  --accent-copper: #B36228;
  --accent-copper-dark: #934E1D;
  --accent-copper-light: #DFA163;
  --border-hairline: rgba(29, 20, 15, 0.14);
  --border-dark: rgba(246, 241, 233, 0.18);
  --font-display: 'Fraunces', serif;
  --font-body: 'DM Sans', sans-serif;
  --font-mono: 'JetBrains Mono', monospace;
}

::selection {
  background: var(--accent-moss);
  color: var(--bg-surface);
}

html {
  scroll-behavior: smooth;
  scrollbar-width: thin;
  scrollbar-color: var(--accent-copper) var(--bg-muted);
}

html, body, .stApp, .stApp p, .stApp input, .stApp textarea, .stApp select {
  font-family: var(--font-body);
  color: var(--ink-primary);
}

.stApp {
  background: var(--bg-canvas);
}

header[data-testid="stHeader"],
[data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"] {
  display: none;
}

[data-testid="stMainBlockContainer"] {
  max-width: 1200px;
  padding: 96px 24px 56px;
}

.stApp h1, .stApp h2, .stApp h3, .display {
  font-family: var(--font-display) !important;
  color: var(--ink-primary);
  letter-spacing: -0.02em;
}

.mono {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
}

/* Focus ring terlihat jelas untuk aksesibilitas keyboard */
button:focus-visible,
a:focus-visible,
input:focus-visible,
[tabindex]:focus-visible {
  outline: 2px solid var(--accent-copper) !important;
  outline-offset: 2px !important;
}

/* ================= NAVBAR FLOATING PILL ================= */
.st-key-navbar {
  position: fixed;
  top: 14px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 1000;
  width: min(1152px, calc(100vw - 24px)) !important;
  padding: 8px 16px;
  background: rgba(29, 20, 15, 0.94);
  backdrop-filter: blur(10px);
  border: 1px solid var(--border-dark);
  border-radius: 999px;
  box-shadow: 0 12px 28px rgba(29, 20, 15, 0.22);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
}

.brand {
  font-family: var(--font-display);
  font-size: 1.24rem;
  font-weight: 700;
  line-height: 1;
  letter-spacing: -0.02em;
  color: var(--ink-on-dark);
  white-space: nowrap;
  display: flex;
  align-items: center;
  margin: 0 12px 0 4px;
}

.brand span {
  color: var(--accent-copper-light);
}

.st-key-navbar button {
  background: transparent;
  border: 1px solid transparent;
  border-radius: 999px;
  color: var(--ink-on-dark-muted);
  padding: 6px 14px;
  min-height: 38px;
  font-size: 0.88rem;
  font-weight: 500;
  white-space: nowrap;
  transition: background-color 160ms ease-out, color 160ms ease-out;
}

.st-key-navbar button p {
  color: inherit;
  font-family: var(--font-body);
}

.st-key-navbar button:hover {
  background: rgba(246, 241, 233, 0.12);
  color: #FFFFFF;
}

.st-key-navbar button[data-testid="stBaseButton-primary"] {
  background: var(--accent-copper);
  border-color: var(--accent-copper);
  color: #FFFFFF;
}

/* ================= TOMBOL UMUM ================= */
[data-testid="stMain"] button[data-testid="stBaseButton-primary"] {
  background: var(--accent-copper);
  border: 1px solid var(--accent-copper);
  color: #FFFFFF;
  border-radius: 999px;
  min-height: 40px;
  font-weight: 600;
  transition: background-color 160ms ease-out, border-color 160ms ease-out;
}

[data-testid="stMain"] button[data-testid="stBaseButton-primary"] p {
  color: #FFFFFF !important;
}

[data-testid="stMain"] button[data-testid="stBaseButton-primary"]:hover {
  background: var(--accent-copper-dark);
  border-color: var(--accent-copper-dark);
}

[data-testid="stMain"] button[data-testid="stBaseButton-secondary"] {
  background: var(--bg-surface);
  border: 1px solid var(--border-hairline);
  color: var(--ink-primary);
  border-radius: 999px;
  min-height: 40px;
  font-weight: 500;
  transition: border-color 160ms ease-out, background-color 160ms ease-out;
}

[data-testid="stMain"] button[data-testid="stBaseButton-secondary"] p {
  color: inherit !important;
}

[data-testid="stMain"] button[data-testid="stBaseButton-secondary"]:hover {
  border-color: var(--accent-copper);
  background: var(--bg-muted);
}

/* ================= HERO BAND ================= */
.st-key-hero {
  position: relative;
  overflow: hidden;
  padding: 52px clamp(24px, 5vw, 64px) 44px;
  border-radius: 8px;
  border: 1px solid rgba(246, 241, 233, 0.14);
  background:
    linear-gradient(95deg, rgba(29, 20, 15, 0.96) 44%, rgba(29, 20, 15, 0.62) 100%),
    url('__HERO__') center/cover,
    var(--bg-dark);
}

.stApp .hero-title {
  font-family: var(--font-display);
  font-size: clamp(2.35rem, 5vw, 4.35rem);
  line-height: 1.04;
  font-weight: 700;
  letter-spacing: -0.025em;
  color: var(--ink-on-dark);
  max-width: 15ch;
  margin: 0 0 16px;
}

.stApp .hero-sub {
  color: var(--ink-on-dark-muted);
  font-size: 1.05rem;
  line-height: 1.62;
  max-width: 58ch;
  margin-bottom: 24px;
}

[data-testid="stMain"] .st-key-hero button[data-testid="stBaseButton-secondary"] {
  background: rgba(246, 241, 233, 0.14) !important;
  color: #F6F1E9 !important;
  border: 1px solid rgba(246, 241, 233, 0.58) !important;
}

[data-testid="stMain"] .st-key-hero button[data-testid="stBaseButton-secondary"] p {
  color: #F6F1E9 !important;
}

[data-testid="stMain"] .st-key-hero button[data-testid="stBaseButton-secondary"]:hover {
  background: rgba(246, 241, 233, 0.26) !important;
  border-color: #FFFFFF !important;
  color: #FFFFFF !important;
}

.hero-stats {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 16px;
  margin-top: 32px;
  padding-top: 22px;
  border-top: 1px solid var(--border-dark);
}

.hero-stat-item {
  min-width: 0;
  padding-right: 12px;
}

.hero-stat-item + .hero-stat-item {
  border-left: 1px solid var(--border-dark);
  padding-left: 16px;
}

.hero-stat-val {
  display: block;
  font-family: var(--font-display);
  font-weight: 400;
  font-variant-numeric: tabular-nums;
  font-size: clamp(1.7rem, 2.8vw, 2.35rem);
  line-height: 1.1;
  color: var(--ink-on-dark);
}

.hero-stat-label {
  display: block;
  margin-top: 4px;
  font-family: var(--font-body);
  font-size: 0.84rem;
  color: var(--ink-on-dark-muted);
}

/* ================= SECTION HEADINGS & BANNERS ================= */
.section {
  margin: 52px 0 12px;
  scroll-margin-top: 100px;
}

.section h2 {
  margin: 0;
  padding: 0;
  font-family: var(--font-display);
  font-size: clamp(1.55rem, 2.6vw, 2.05rem);
  font-weight: 600;
  line-height: 1.18;
  color: var(--ink-primary);
}

.section p {
  color: var(--ink-muted);
  margin: 6px 0 0;
  max-width: 68ch;
  line-height: 1.55;
  font-size: 0.96rem;
}

.banner {
  border-radius: 8px;
  padding: 36px clamp(22px, 4vw, 40px);
  margin-bottom: 14px;
  border: 1px solid rgba(246, 241, 233, 0.14);
  background-size: cover;
  background-position: center;
}

.banner .t {
  font-family: var(--font-display);
  font-size: clamp(1.85rem, 3.2vw, 2.4rem);
  font-weight: 700;
  line-height: 1.12;
  color: var(--ink-on-dark);
}

.banner .d {
  color: var(--ink-on-dark-muted);
  max-width: 62ch;
  margin-top: 8px;
  line-height: 1.55;
}

.steps {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
  margin-bottom: 22px;
}

.steps div {
  background: var(--bg-surface);
  border: 1px solid var(--border-hairline);
  border-radius: 6px;
  padding: 12px 14px;
  font-size: 0.88rem;
  line-height: 1.45;
  color: var(--ink-primary);
}

.steps .step-num {
  font-family: var(--font-mono);
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--accent-copper);
  margin-right: 8px;
}

/* ================= FEATURE & ROAST BLOCKS ================= */
[class*="st-key-feat_"] {
  background: var(--bg-surface) !important;
  border: 1px solid var(--border-hairline) !important;
  border-radius: 8px !important;
  transition: border-color 160ms ease-out;
}

[class*="st-key-feat_"]:hover {
  border-color: rgba(179, 98, 40, 0.55) !important;
}

.photo {
  height: 148px;
  border-radius: 6px;
  background-size: cover;
  background-position: center;
  background-color: #5C3D28;
}

.feat-title {
  font-family: var(--font-display);
  font-size: 1.22rem;
  font-weight: 600;
  color: var(--ink-primary);
  margin-top: 6px;
}

.feat-text {
  color: var(--ink-muted);
  font-size: 0.89rem;
  line-height: 1.5;
  min-height: 4.5em;
}

.taste-text {
  color: var(--ink-muted);
  font-size: 0.9rem;
  line-height: 1.5;
  min-height: 3em;
  margin-bottom: 6px;
}

.roast-card-photo {
  height: 140px;
  border-radius: 6px;
  background-size: cover;
  background-position: center;
  background-color: #5C3D28;
  border: 1px solid var(--border-hairline);
  margin-bottom: 8px;
}

[class*="st-key-roast_"],
[class*="st-key-roast_"] [data-testid="stButton"],
[class*="st-key-roast_"] button {
  width: 100% !important;
}

[class*="st-key-roast_"] button {
  white-space: nowrap !important;
  padding: 6px 4px !important;
  font-size: 0.84rem !important;
}

/* Search Box Toolbar */
.st-key-search_box {
  background: var(--bg-surface) !important;
  border: 1px solid var(--border-hairline) !important;
  border-radius: 8px !important;
  padding: 16px 18px 10px !important;
  margin-bottom: 16px !important;
}

/* ================= SPECIALTY CUPPING SHEET CARD ================= */
[data-testid="stHorizontalBlock"]:has([class*="st-key-card_"]) {
  align-items: stretch;
}

[data-testid="stColumn"]:has([class*="st-key-card_"]) > [data-testid="stVerticalBlock"],
[data-testid="stColumn"]:has([class*="st-key-card_"]) > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"],
[data-testid="stColumn"]:has([class*="st-key-card_"]) > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"],
[class*="st-key-card_"] {
  height: 100%;
}

[class*="st-key-card_"] {
  background: var(--bg-surface) !important;
  border: 1px solid var(--border-hairline) !important;
  border-radius: 8px !important;
  transition: border-color 160ms ease-out;
}

[class*="st-key-card_"]:hover {
  border-color: rgba(179, 98, 40, 0.55) !important;
}

.cup-card-body {
  display: flex;
  flex-direction: column;
  gap: 10px;
  min-width: 0;
  max-width: 100%;
  overflow: hidden;
}

.cup-photo {
  position: relative;
  height: 152px;
  border-radius: 6px;
  background-size: cover;
  background-position: center;
  background-color: #5C3D28;
  overflow: hidden;
}

.cup-photo::after {
  content: "";
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, rgba(29, 20, 15, 0.34) 0%, rgba(29, 20, 15, 0.05) 55%);
  pointer-events: none;
}

.cup-roast-pill {
  position: absolute;
  top: 10px;
  left: 10px;
  z-index: 2;
  padding: 3px 10px;
  border-radius: 999px;
  font-family: var(--font-body);
  font-size: 0.74rem;
  font-weight: 700;
  white-space: nowrap;
  flex-shrink: 0;
  border: 1px solid rgba(255, 253, 249, 0.3);
}

.cup-rating-stamp {
  position: absolute;
  top: 10px;
  right: 10px;
  z-index: 2;
  padding: 3px 9px;
  border-radius: 4px;
  background: rgba(29, 20, 15, 0.9);
  border: 1px solid rgba(246, 241, 233, 0.3);
  color: var(--ink-on-dark);
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 0.78rem;
  font-weight: 600;
  white-space: nowrap;
  flex-shrink: 0;
}

.cup-title {
  font-family: var(--font-display);
  font-size: 1.12rem;
  font-weight: 600;
  line-height: 1.28;
  color: var(--ink-primary);
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  min-height: 2.56em;
  overflow-wrap: anywhere;
}

.cup-meta-row {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 10px;
  min-width: 0;
  width: 100%;
  max-width: 100%;
}

.cup-meta-text {
  font-size: 0.83rem;
  color: var(--ink-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  min-width: 0;
  max-width: 100%;
  flex: 1;
}

.cup-price {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 0.83rem;
  font-weight: 600;
  color: var(--ink-primary);
  white-space: nowrap;
  flex-shrink: 0;
}

.cup-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  min-height: 24px;
}

.cup-chip {
  background: var(--bg-muted);
  color: var(--ink-primary);
  border: 1px solid var(--border-hairline);
  border-radius: 4px;
  padding: 2px 7px;
  font-size: 0.74rem;
  font-weight: 500;
  white-space: nowrap;
}

.cup-chip-match {
  background: var(--accent-moss-tint);
  color: var(--accent-moss);
  border-color: rgba(44, 74, 52, 0.38);
  font-weight: 700;
}

.cup-chip-more {
  background: transparent;
  color: var(--ink-muted);
}

/* Precision Taste Bars */
.taste-bars {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 8px 0;
  border-top: 1px solid var(--border-hairline);
  border-bottom: 1px solid var(--border-hairline);
}

.tb-row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.tb-label {
  width: 44px;
  flex-shrink: 0;
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--ink-primary);
}

.tb-track {
  flex: 1;
  height: 6px;
  border-radius: 999px;
  background: #EAE1D4;
  overflow: hidden;
  min-width: 0;
}

.tb-fill {
  height: 100%;
  border-radius: 999px;
  background: var(--accent-copper);
}

.tb-val {
  width: 28px;
  flex-shrink: 0;
  text-align: right;
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 0.74rem;
  color: var(--ink-muted);
}

.cup-summary {
  font-size: 0.85rem;
  line-height: 1.48;
  color: var(--ink-muted);
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  min-height: 2.96em;
  overflow-wrap: anywhere;
  margin-bottom: 4px;
}

/* Card action buttons stay side-by-side cleanly on all viewports */
[class*="st-key-card_"] [data-testid="stHorizontalBlock"] {
  display: flex !important;
  flex-direction: row !important;
  flex-wrap: nowrap !important;
  gap: 4px !important;
}

[class*="st-key-card_"] [data-testid="stColumn"] {
  flex: 1 1 0 !important;
  min-width: 0 !important;
  width: auto !important;
}

[class*="st-key-card_"] [data-testid="stHorizontalBlock"] button {
  width: 100% !important;
  padding: 5px 2px !important;
  font-size: 0.76rem !important;
  min-height: 36px !important;
  white-space: nowrap !important;
}

/* Pagination alignment */
[class*="st-key-pager_"] [data-testid="stHorizontalBlock"] {
  align-items: center;
}

[class*="st-key-pager_"] [data-testid="stColumn"]:nth-child(2) p {
  text-align: center;
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 0.84rem;
  color: var(--ink-muted);
}

[class*="st-key-pager_"] [data-testid="stColumn"]:last-child,
[class*="st-key-pager_"] [data-testid="stColumn"]:last-child [data-testid="stVerticalBlock"],
[class*="st-key-pager_"] [data-testid="stColumn"]:last-child [data-testid="stElementContainer"],
[class*="st-key-pager_"] [data-testid="stColumn"]:last-child [data-testid="stLayoutWrapper"] {
  display: flex !important;
  justify-content: flex-end !important;
  width: 100% !important;
}

[class*="st-key-pager_"] [data-testid="stColumn"]:last-child [data-testid="stButton"] {
  width: auto !important;
  margin-left: auto !important;
}

/* Editorial Transparency Rows (zero horizontal clipping) */
.ed-list {
  border-top: 1px solid var(--ink-primary);
  margin: 10px 0 14px;
}

.ed-row {
  display: grid;
  grid-template-columns: minmax(150px, 1.1fr) minmax(160px, 1.4fr) minmax(200px, 2fr);
  gap: 14px;
  padding: 12px 0;
  border-bottom: 1px solid var(--border-hairline);
  font-size: 0.88rem;
  line-height: 1.5;
}

.ed-col-title {
  font-weight: 600;
  color: var(--ink-primary);
}

.ed-col-mid {
  color: var(--ink-primary);
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 0.8rem;
  overflow-wrap: anywhere;
}

.ed-col-note {
  color: var(--ink-muted);
  overflow-wrap: anywhere;
}

/* ================= DARK ESPRESSO DASHBOARD BAND ================= */
.st-key-dash {
  margin-top: 52px;
  padding: 36px clamp(20px, 4vw, 44px) 32px;
  border-radius: 8px;
  border: 1px solid rgba(246, 241, 233, 0.14);
  background: var(--bg-dark);
}

.st-key-dash .section {
  margin-top: 0;
}

.st-key-dash .section h2 {
  color: var(--ink-on-dark);
}

.st-key-dash .section p {
  color: var(--ink-on-dark-muted);
}

.st-key-dash [data-testid="stMarkdownContainer"] p,
.st-key-dash [data-testid="stMarkdownContainer"] strong {
  color: var(--ink-on-dark);
}

.st-key-dash [data-testid="stCaptionContainer"],
.st-key-dash [data-testid="stCaptionContainer"] p {
  color: var(--ink-on-dark-muted);
}

.st-key-dash [data-testid="stMetric"] {
  background: rgba(255, 253, 249, 0.05);
  border: 1px solid var(--border-dark);
  border-radius: 6px;
  padding: 14px 16px;
}

.st-key-dash [data-testid="stMetric"] [data-testid="stMetricLabel"] p {
  color: var(--ink-on-dark-muted);
  font-size: 0.84rem;
}

.st-key-dash [data-testid="stMetric"] [data-testid="stMetricValue"] {
  color: var(--ink-on-dark);
  font-family: var(--font-display);
  font-weight: 400;
  font-variant-numeric: tabular-nums;
}

.st-key-dash .stTabs [data-baseweb="tab"] {
  color: var(--ink-on-dark-muted);
}

.st-key-dash .stTabs [aria-selected="true"] {
  color: var(--accent-copper-light);
}

.st-key-dash .stTabs [data-baseweb="tab-highlight"] {
  background-color: var(--accent-copper-light);
}

.st-key-dash .stTabs [data-baseweb="tab-border"] {
  background-color: var(--border-dark);
}

.st-key-dash [data-testid="stDataFrame"] {
  border-radius: 6px;
  overflow: hidden;
  border: 1px solid var(--border-dark);
}

/* ================= TRANSPARENCY PANEL (BOTANICAL MOSS) ================= */
.st-key-transparency_panel {
  background: var(--bg-surface);
  border: 1px solid rgba(44, 74, 52, 0.28);
  border-radius: 8px;
  padding: 24px clamp(18px, 3vw, 32px);
}

.transparency-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding-bottom: 14px;
  margin-bottom: 12px;
  border-bottom: 1px solid rgba(44, 74, 52, 0.18);
}

.transparency-badge {
  display: inline-block;
  padding: 3px 10px;
  border-radius: 999px;
  background: var(--accent-moss);
  color: var(--bg-surface);
  font-family: var(--font-mono);
  font-size: 0.74rem;
  font-weight: 600;
}

.transparency-note {
  font-size: 0.86rem;
  color: var(--ink-muted);
}

.trust-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
  margin-bottom: 16px;
}

.trust-card {
  background: var(--bg-canvas);
  border: 1px solid var(--border-hairline);
  border-radius: 6px;
  padding: 12px 14px;
}

.trust-card-title {
  font-family: var(--font-display);
  font-size: 0.98rem;
  font-weight: 600;
  color: var(--ink-primary);
  margin-bottom: 4px;
}

.trust-card-text {
  font-size: 0.83rem;
  line-height: 1.48;
  color: var(--ink-muted);
}

/* ================= ECDF BANNER & SPEC TABLE (DETAIL MODAL) ================= */
.ecdf-banner {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
  background: var(--accent-moss-tint);
  border: 1px solid rgba(44, 74, 52, 0.28);
  border-radius: 6px;
  padding: 10px 14px;
  margin: 8px 0 12px;
  font-size: 0.86rem;
  color: var(--accent-moss);
}

.ecdf-tag {
  font-family: var(--font-mono);
  font-weight: 600;
  font-size: 0.76rem;
  background: var(--accent-moss);
  color: var(--bg-surface);
  padding: 2px 8px;
  border-radius: 4px;
  white-space: nowrap;
}

.ecdf-item {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 0.82rem;
  color: var(--ink-primary);
}

.spec-table {
  border-top: 1px solid var(--ink-primary);
  margin: 8px 0 14px;
}

.spec-row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 16px;
  padding: 9px 0;
  border-bottom: 1px solid var(--border-hairline);
  font-size: 0.92rem;
}

.spec-row .k {
  color: var(--ink-muted);
  flex-shrink: 0;
}

.spec-row .v {
  color: var(--ink-primary);
  font-weight: 500;
  text-align: right;
  overflow-wrap: anywhere;
  min-width: 0;
}

/* ================= ALGORITHM INSPECTOR STRIP ================= */
.psda-inspector {
  display: flex;
  align-items: baseline;
  gap: 10px;
  background: var(--accent-moss-tint);
  border: 1px solid rgba(44, 74, 52, 0.28);
  border-radius: 6px;
  padding: 9px 14px;
  margin: 8px 0 12px;
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 0.79rem;
  line-height: 1.5;
  color: var(--ink-primary);
  overflow-wrap: anywhere;
}

.psda-tag {
  flex-shrink: 0;
  background: var(--accent-moss);
  color: var(--bg-surface);
  border-radius: 4px;
  padding: 1px 6px;
  font-size: 0.72rem;
  font-weight: 600;
}

.st-key-dash .psda-inspector {
  background: rgba(143, 184, 155, 0.12);
  border-color: rgba(143, 184, 155, 0.32);
  color: var(--ink-on-dark);
}

.st-key-dash .psda-tag {
  background: var(--accent-moss-light);
  color: var(--bg-dark);
}

/* ================= TABS & METRICS GLOBAL ================= */
.stTabs [data-baseweb="tab"] {
  color: var(--ink-muted);
  font-weight: 500;
}

.stTabs [aria-selected="true"] {
  color: var(--accent-copper);
}

.stTabs [data-baseweb="tab-highlight"] {
  background-color: var(--accent-copper);
}

[data-testid="stMetric"] {
  background: var(--bg-surface);
  border: 1px solid var(--border-hairline);
  border-radius: 6px;
  padding: 12px 14px;
}

[data-testid="stMetricValue"] {
  font-family: var(--font-display);
  font-variant-numeric: tabular-nums;
  color: var(--ink-primary);
}

/* ================= FOOTER ================= */
.footer {
  margin-top: 56px;
  padding: 24px 28px;
  border-radius: 8px;
  background: var(--bg-dark);
  color: var(--ink-on-dark-muted);
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  font-size: 0.86rem;
}

.footer b {
  font-family: var(--font-display);
  color: var(--ink-on-dark);
  font-weight: 600;
}

/* ================= REDUCED MOTION ================= */
@media (prefers-reduced-motion: reduce) {
  html {
    scroll-behavior: auto !important;
  }
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}

/* ================= RESPONSIVE BREAKPOINTS ================= */
@media (max-width: 960px) {
  .st-key-navbar button {
    padding: 5px 10px;
    font-size: 0.82rem;
  }
  .hero-stats {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .hero-stat-item + .hero-stat-item {
    border-left: none;
    padding-left: 0;
  }
  .steps {
    grid-template-columns: 1fr;
  }
  .trust-grid {
    grid-template-columns: 1fr;
  }
  .ed-row {
    grid-template-columns: 1fr;
    gap: 4px;
  }
}

@media (max-width: 768px) {
  .st-key-navbar {
    position: relative;
    top: 0;
    left: auto;
    transform: none;
    width: 100% !important;
    margin-bottom: 14px;
    border-radius: 12px;
    padding: 8px 10px;
  }
  .st-key-navbar button {
    padding: 5px 10px;
    font-size: 0.8rem;
    min-height: 36px;
  }
  [data-testid="stMainBlockContainer"] {
    padding: 16px 14px 40px;
  }
}

@media (max-width: 520px) {
  .st-key-hero {
    padding: 28px 18px 24px;
  }
  .st-key-dash {
    padding: 24px 14px;
  }
  .cup-meta-row {
    flex-direction: column;
    align-items: flex-start;
    gap: 2px;
  }
  .cup-meta-text {
    width: 100%;
    max-width: 100%;
    white-space: normal;
    overflow-wrap: anywhere;
    flex: none;
  }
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
        "Rak Saya": f"Rak ({len(s.wishlist)})",
        "Bandingkan": f"Banding ({len(s.compare_ids)}/2)",
    }
    with st.container(key="navbar", horizontal=True, vertical_alignment="center"):
        st.markdown("<div class='brand'>Roast<span>Ledger</span></div>", unsafe_allow_html=True, width="content")
        for page, text in labels.items():
            st.button(
                text,
                key=f"nav_{page}",
                on_click=go,
                args=(page,),
                type="primary" if s.page == page else "secondary",
            )


def scroll_top_on_change():
    """Scroll ke atas saat berpindah halaman secara kompatibel di Streamlit 1.51+."""
    page = st.session_state.page
    if st.session_state.get("_last_page") != page:
        st.session_state["_last_page"] = page
        n = st.session_state.get("_scroll_n", 0) + 1
        st.session_state["_scroll_n"] = n
        try:
            components.html(
                f"<script>/* {n} */"
                "try{var doc=window.parent.document;"
                "var m=doc.querySelector('[data-testid=\"stMain\"]');"
                "if(m){m.scrollTo(0,0);} window.parent.scrollTo(0,0);}catch(e){}"
                "</script>",
                height=0,
            )
        except Exception:
            pass


def section(title, text, anchor=""):
    attr = f" id='{html_esc(anchor)}'" if anchor else ""
    st.markdown(
        f"<div class='section'{attr}><h2>{html_esc(title)}</h2><p>{html_esc(text)}</p></div>",
        unsafe_allow_html=True,
    )


def banner(title, text, photo_id, steps):
    steps_html = "".join(
        f"<div><span class='step-num'>({i:02d})</span>{html_esc(step)}</div>"
        for i, step in enumerate(steps, 1)
    )
    st.markdown(
        "<div class='banner' style=\"background-image:linear-gradient(95deg,rgba(29,20,15,0.95) 42%,"
        f"rgba(29,20,15,0.48)),url('{img(photo_id, 1400)}')\">"
        f"<div class='t'>{html_esc(title)}</div>"
        f"<div class='d'>{html_esc(text)}</div></div>"
        f"<div class='steps'>{steps_html}</div>",
        unsafe_allow_html=True,
    )


def photo(url):
    st.markdown(f"<div class='photo' style=\"background-image:url('{html_esc(url)}')\"></div>", unsafe_allow_html=True)


def roast_preview_photo(url):
    st.markdown(
        f"<div class='roast-card-photo' style=\"background-image:url('{html_esc(url)}')\"></div>",
        unsafe_allow_html=True,
    )


def taste_bars_html(coffee):
    rows = []
    for key, label in (("asam", "Asam"), ("pahit", "Pahit"), ("manis", "Manis")):
        raw_val = coffee.get(key, 1)
        try:
            val = int(raw_val)
        except (TypeError, ValueError):
            val = 1
        if val < 1:
            val = 1
        elif val > 5:
            val = 5
        pct = val * 20
        rows.append(
            "<div class='tb-row'>"
            f"<span class='tb-label'>{label}</span>"
            f"<div class='tb-track'><div class='tb-fill' style='width:{pct}%'></div></div>"
            f"<span class='tb-val'>{val}/5</span>"
            "</div>"
        )
    return f"<div class='taste-bars'>{''.join(rows)}</div>"


def cupping_card_html(coffee, highlight_terms=None):
    """Render kartu kopi bergaya Specialty Cupping Sheet dengan perlindungan data ekstrem."""
    cid = int(coffee.get("coffee_id", 0))
    roast = _clean_str(coffee.get("roast")) or "Medium"
    badge_bg, badge_fg = _roast_badge_style(roast)
    rating_val = coffee.get("rating", 0)
    price_val = float(coffee.get("100g_USD", 0.0))

    name = _clean_str(coffee.get("name")) or "Kopi tanpa nama"
    roaster = _clean_str(coffee.get("roaster")) or "Roaster tidak tercatat"
    o1 = _clean_str(coffee.get("origin_1"))
    o2 = _clean_str(coffee.get("origin_2"))
    origin_parts = [p for p in (o1, o2) if p]
    origin_text = ", ".join(origin_parts) if origin_parts else "Asal tidak tercatat"
    meta_line = f"{roaster} · {origin_text}"

    raw_tags = coffee.get("_tags_list")
    if raw_tags is None:
        raw_tags = [t.strip() for t in _clean_str(coffee.get("flavor_tags")).split(",") if t.strip()]
    tags = [t for t in raw_tags if _clean_str(t)]

    terms_lower = [_clean_str(t).lower() for t in (highlight_terms or []) if _clean_str(t)]
    matched_tags = []
    other_tags = []
    for tag in tags:
        tl = tag.lower()
        if terms_lower and any(term in tl for term in terms_lower):
            matched_tags.append((tag, True))
        else:
            other_tags.append((tag, False))
    ordered_tags = matched_tags + other_tags

    chips_html = ""
    if ordered_tags:
        shown_chips = []
        for tag_text, is_match in ordered_tags[:3]:
            cls = "cup-chip cup-chip-match" if is_match else "cup-chip"
            shown_chips.append(f"<span class='{cls}'>{html_esc(tag_text)}</span>")
        if len(ordered_tags) > 3:
            hidden_names = ", ".join(t[0] for t in ordered_tags[3:])
            shown_chips.append(
                f"<span class='cup-chip cup-chip-more' title='Tag lain: {html_esc(hidden_names)}'>"
                f"+{len(ordered_tags) - 3}</span>"
            )
        chips_html = f"<div class='cup-chips'>{''.join(shown_chips)}</div>"

    summary = _clean_str(coffee.get("desc_3")) or "Ringkasan ulasan belum tersedia."
    photo_url = coffee_image(roast, cid)

    return (
        "<div class='cup-card-body'>"
        f"<div class='cup-photo' style=\"background-image:url('{html_esc(photo_url)}')\">"
        f"<span class='cup-roast-pill' style='background:{badge_bg};color:{badge_fg}'>{html_esc(roast)}</span>"
        f"<span class='cup-rating-stamp'>{html_esc(rating_val)}/100</span>"
        "</div>"
        f"<div class='cup-title' title='{html_esc(name)}'>{html_esc(name)}</div>"
        "<div class='cup-meta-row'>"
        f"<span class='cup-meta-text' title='{html_esc(meta_line)}'>{html_esc(meta_line)}</span>"
        f"<span class='cup-price'>${price_val:,.2f}/100g</span>"
        "</div>"
        f"{chips_html}"
        f"{taste_bars_html(coffee)}"
        f"<div class='cup-summary' title='{html_esc(summary)}'>{html_esc(summary)}</div>"
        "</div>"
    )


def ecdf_banner(pct_rating, pct_price):
    st.markdown(
        "<div class='ecdf-banner'>"
        "<span class='ecdf-tag'>ECDF</span>"
        f"<span class='ecdf-item'>Rating >= {pct_rating:.1f}% koleksi</span>"
        f"<span class='ecdf-item'>Harga lebih hemat dari {100.0 - pct_price:.1f}% koleksi</span>"
        "</div>",
        unsafe_allow_html=True,
    )


def spec_table(rows):
    items = []
    for k, v in rows:
        val = _clean_str(v) or "Tidak tercatat"
        items.append(
            f"<div class='spec-row'><span class='k'>{html_esc(k)}</span>"
            f"<span class='v'>{html_esc(val)}</span></div>"
        )
    st.markdown(f"<div class='spec-table'>{''.join(items)}</div>", unsafe_allow_html=True)


def inspector_strip(text):
    st.markdown(
        "<div class='psda-inspector'>"
        "<span class='psda-tag'>PSDA</span>"
        f"<span>{html_esc(text)}</span>"
        "</div>",
        unsafe_allow_html=True,
    )


def editorial_list(rows):
    """Render daftar 3-kolom responsif tanpa pemotongan teks horizontal."""
    items = []
    for col1, col2, col3 in rows:
        items.append(
            "<div class='ed-row'>"
            f"<div class='ed-col-title'>{html_esc(col1)}</div>"
            f"<div class='ed-col-mid'>{html_esc(col2)}</div>"
            f"<div class='ed-col-note'>{html_esc(col3)}</div>"
            "</div>"
        )
    st.markdown(f"<div class='ed-list'>{''.join(items)}</div>", unsafe_allow_html=True)


def trust_summary_cards(cards):
    """Render 3 kartu ringkas berbahasa sederhana untuk panel transparansi data."""
    items = []
    for title, desc in cards:
        items.append(
            "<div class='trust-card'>"
            f"<div class='trust-card-title'>{html_esc(title)}</div>"
            f"<div class='trust-card-text'>{html_esc(desc)}</div>"
            "</div>"
        )
    st.markdown(f"<div class='trust-grid'>{''.join(items)}</div>", unsafe_allow_html=True)
