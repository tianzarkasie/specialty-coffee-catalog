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

FONT_BODY = "Plus Jakarta Sans, sans-serif"
FONT_HEAD = "Playfair Display, serif"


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
