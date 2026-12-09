# theme.py
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

# Warna diambil dari tampilan web KoffeeCraft.
BG_CREAM   = "#F8F0E8"   # latar halaman
CARD       = "#FFFDFA"   # latar kartu
DARK_BROWN = "#2B1810"   # judul, teks utama
MID_BROWN  = "#6B4F3F"   # teks sekunder
CARAMEL    = "#C8793F"   # warna aksen utama
GRID       = "#E8DDD2"   # garis grid

COFFEE_COLORWAY = ["#C8793F", "#2B1810", "#8B5A3C", "#E3B58A", "#5A3825", "#B89A82"]

# Gradasi roast dari terang ke gelap
ROAST_COLORS = {
    "Light": "#E3B58A",
    "Medium-Light": "#C8793F",
    "Medium": "#8B5A3C",
    "Medium-Dark": "#5A3825",
    "Dark": "#2B1810",
}

FONT_BODY = "Outfit, sans-serif"        # ganti sesuai font body di web
FONT_HEAD = "Playfair Display, serif"   # font judul di web


def apply_coffee_theme(fig, title=None, height=300):
    """Terapkan tema kopi. Judul bawaan px dipertahankan kalau title tidak diisi."""
    text = title or (fig.layout.title.text if fig.layout.title else None)
    fig.update_layout(
        title=dict(text=text, x=0, font=dict(family=FONT_HEAD, size=18, color=DARK_BROWN)),
        font=dict(family=FONT_BODY, size=12, color=MID_BROWN),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=COFFEE_COLORWAY,
        height=height,
        margin=dict(l=10, r=10, t=50 if text else 20, b=10),
        legend=dict(font=dict(color=MID_BROWN)),
        hoverlabel=dict(bgcolor=DARK_BROWN, font=dict(color="#FFFFFF", family=FONT_BODY)),
    )
    fig.update_xaxes(showgrid=False, linecolor=GRID, tickfont=dict(color=MID_BROWN),
                     title_font=dict(color=MID_BROWN))
    fig.update_yaxes(gridcolor=GRID, zerolinecolor=GRID, linecolor=GRID,
                     tickfont=dict(color=MID_BROWN), title_font=dict(color=MID_BROWN))
    return fig


def show(fig, height=300):
    """Tampilkan chart Plotly dengan tema kopi."""
    st.plotly_chart(apply_coffee_theme(fig, height=height))


def inject_dashboard_css():
    """Tema untuk st.metric dan st.tabs di dashboard."""
    st.markdown("""
    <style>
    [data-testid="stMetric"] {
        background: #FFFDFA;
        border: 1px solid #E8DDD2;
        border-radius: 16px;
        padding: 14px 18px;
    }
    [data-testid="stMetricLabel"] p { color: #6B4F3F; }
    [data-testid="stMetricValue"] {
        color: #2B1810;
        font-family: "Playfair Display", serif;
    }
    .stTabs [data-baseweb="tab"] { color: #6B4F3F; }
    .stTabs [aria-selected="true"] { color: #C8793F; }
    .stTabs [data-baseweb="tab-highlight"] { background-color: #C8793F; }
    </style>
    """, unsafe_allow_html=True)


# Jadikan tema default untuk semua chart Plotly
pio.templates["coffee"] = go.layout.Template(
    layout=dict(
        font=dict(family=FONT_BODY, color=MID_BROWN),
        colorway=COFFEE_COLORWAY,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
)
pio.templates.default = "coffee"
