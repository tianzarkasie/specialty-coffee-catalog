# theme.py
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

# Warna terang (dipakai chart di luar dashboard, mis. radar)
BG_CREAM   = "#F8F0E8"
CARD       = "#FFFDFA"
DARK_BROWN = "#2B1810"
MID_BROWN  = "#6B4F3F"
CARAMEL    = "#C8793F"
GRID       = "#E8DDD2"

COFFEE_COLORWAY = ["#C8793F", "#2B1810", "#8B5A3C", "#E3B58A", "#5A3825", "#B89A82"]

ROAST_COLORS = {
    "Light": "#E3B58A",
    "Medium-Light": "#C8793F",
    "Medium": "#8B5A3C",
    "Medium-Dark": "#5A3825",
    "Dark": "#2B1810",
}

# Warna untuk panel dashboard yang gelap
DARK_BG = "#1E0F08"
CREAM = "#F6E7D2"
SOFT = "#CDB9A2"
ACCENT = "#E0A266"
GRID_DARK = "rgba(246,231,210,.16)"
DARK_COLORWAY = ["#E0A266", "#F6E7D2", "#B8743F", "#CDB9A2", "#9A5A32", "#7A6453"]

# Roast di panel gelap: terang ke gelap, tetap terbaca di latar gelap
ROAST_COLORS_DARK = {
    "Light": "#F6E7D2",
    "Medium-Light": "#E0A266",
    "Medium": "#C4773B",
    "Medium-Dark": "#9A5A32",
    "Dark": "#6E4430",
}

FONT_BODY = "Plus Jakarta Sans, sans-serif"
FONT_HEAD = "Playfair Display, serif"


def apply_coffee_theme(fig, title=None, height=300):
    """Tema gelap untuk chart di panel dashboard. Judul bawaan px dipertahankan kalau title kosong."""
    text = title or (fig.layout.title.text if fig.layout.title else None)
    fig.update_layout(
        title=dict(text=text, x=0, font=dict(family=FONT_HEAD, size=18, color=CREAM)),
        font=dict(family=FONT_BODY, size=12, color=SOFT),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=DARK_COLORWAY,
        height=height,
        margin=dict(l=10, r=10, t=50 if text else 20, b=10),
        legend=dict(font=dict(color=SOFT)),
        hoverlabel=dict(bgcolor=CREAM, font=dict(color=DARK_BROWN, family=FONT_BODY)),
    )
    fig.update_xaxes(showgrid=False, linecolor=GRID_DARK, tickfont=dict(color=SOFT),
                     title_font=dict(color=SOFT))
    fig.update_yaxes(gridcolor=GRID_DARK, zerolinecolor=GRID_DARK, linecolor=GRID_DARK,
                     tickfont=dict(color=SOFT), title_font=dict(color=SOFT))
    return fig


def show(fig, height=300):
    """Tampilkan chart Plotly dengan tema kopi (gelap)."""
    st.plotly_chart(apply_coffee_theme(fig, height=height))


def inject_dashboard_css():
    """Gaya st.metric dan st.tabs untuk dashboard."""
    st.markdown("""
    <style>
    [data-testid="stMetric"] { border-radius: 16px; padding: 14px 18px; }
    [data-testid="stMetricValue"] { font-family: "Playfair Display", serif; }
    </style>
    """, unsafe_allow_html=True)


# Tema default untuk chart Plotly lain (radar, dll.)
pio.templates["coffee"] = go.layout.Template(
    layout=dict(
        font=dict(family=FONT_BODY, color=MID_BROWN),
        colorway=COFFEE_COLORWAY,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
)
pio.templates.default = "coffee"
