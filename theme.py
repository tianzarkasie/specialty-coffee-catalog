# theme.py
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

# Warna dan font disamakan dengan ui.py
BG_CREAM   = "#F8F2EA"   # latar halaman
CARD       = "#FFFDF9"   # latar kartu
DARK_BROWN = "#2A1810"   # judul, teks utama
MID_BROWN  = "#6E5949"   # teks sekunder
CARAMEL    = "#C4773B"   # warna aksen utama
GRID       = "#E9DCCB"   # garis grid

COFFEE_COLORWAY = ["#C4773B", "#2A1810", "#8B5A3C", "#E3B58A", "#5A3825", "#B89A82"]

ROAST_COLORS = {
    "Light": "#E3B58A",
    "Medium-Light": "#C4773B",
    "Medium": "#8B5A3C",
    "Medium-Dark": "#5A3825",
    "Dark": "#2A1810",
}

# Warna khusus chart di panel dashboard yang gelap
DARK_BG   = "#1E0F08"
CREAM     = "#F6E7D2"
SOFT      = "#CDB9A2"
ACCENT    = "#E0A266"
GRID_DARK = "rgba(246,231,210,.14)"
DARK_COLORWAY = ["#E0A266", "#F6E7D2", "#C4773B", "#F2D9B3", "#9A5A32", "#B89A82"]
ROAST_COLORS_DARK = {
    "Light": "#F2D9B3",
    "Medium-Light": "#E0A266",
    "Medium": "#C4773B",
    "Medium-Dark": "#9A5A32",
    "Dark": "#6E4026",
}

FONT_BODY = "Plus Jakarta Sans, sans-serif"
FONT_HEAD = "Playfair Display, serif"


def apply_coffee_theme(fig, title=None, height=300):
    """Tema chart untuk panel gelap. Judul bawaan px dipertahankan kalau title tidak diisi."""
    text = title or (fig.layout.title.text if fig.layout.title else None)
    fig.update_layout(
        title=dict(text=text, x=0, font=dict(family=FONT_HEAD, size=18, color=CREAM)),
        font=dict(family=FONT_BODY, size=12, color=SOFT),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=DARK_COLORWAY,
        height=height,
        margin=dict(l=10, r=10, t=50 if text else 20, b=10),
        legend=dict(font=dict(color=CREAM)),
        hoverlabel=dict(bgcolor=CREAM, font=dict(color=DARK_BROWN, family=FONT_BODY)),
    )
    fig.update_xaxes(showgrid=False, linecolor=GRID_DARK, tickfont=dict(color=SOFT),
                     title_font=dict(color=SOFT))
    fig.update_yaxes(gridcolor=GRID_DARK, zerolinecolor=GRID_DARK, linecolor=GRID_DARK,
                     tickfont=dict(color=SOFT), title_font=dict(color=SOFT))
    return fig


def show(fig, height=300):
    """Tampilkan chart Plotly dengan tema kopi."""
    st.plotly_chart(apply_coffee_theme(fig, height=height))


def inject_dashboard_css():
    """Tema untuk st.metric dan st.tabs (versi terang, dipakai di luar panel gelap)."""
    st.markdown("""
    <style>
    [data-testid="stMetric"] {
        background: #FFFDF9;
        border: 1px solid #E9DCCB;
        border-radius: 16px;
        padding: 14px 18px;
    }
    [data-testid="stMetricLabel"] p { color: #6E5949; }
    [data-testid="stMetricValue"] {
        color: #2A1810;
        font-family: "Playfair Display", serif;
    }
    .stTabs [data-baseweb="tab"] { color: #6E5949; }
    .stTabs [aria-selected="true"] { color: #C4773B; }
    .stTabs [data-baseweb="tab-highlight"] { background-color: #C4773B; }
    </style>
    """, unsafe_allow_html=True)


# Template default (untuk chart di luar dashboard, mis. radar)
pio.templates["coffee"] = go.layout.Template(
    layout=dict(
        font=dict(family=FONT_BODY, color=MID_BROWN),
        colorway=COFFEE_COLORWAY,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
)
pio.templates.default = "coffee"
