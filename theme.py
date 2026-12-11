"""Tema visual Plotly untuk Koffee Craft (Roasted Parchment & Botanical Moss)."""
import plotly.graph_objects as go
import plotly.io as pio

# Palet 6 warna utama (selaras dengan .streamlit/config.toml dan ui.py)
BG_CANVAS = "#F6F1E9"
CARD = "#FFFDF9"
ESPRESSO = "#1D140F"
STONE = "#6B5B4E"
MOSS = "#2C4A34"
COPPER = "#B36228"

CREAM = "#F6F1E9"
SOFT = "#CFC3B6"
MOSS_LIGHT = "#8FB89B"
COPPER_LIGHT = "#DFA163"

GRID_LIGHT = "rgba(29, 20, 15, 0.14)"
GRID_DARK = "rgba(246, 241, 233, 0.12)"

LIGHT_COLORWAY = ["#B36228", "#2C4A34", "#6E3B1E", "#C98A4B", "#4B6E54", "#8A6F5A"]
DARK_COLORWAY = ["#DFA163", "#8FB89B", "#F6F1E9", "#C4753A", "#B7D0BE", "#B9A594"]

ROAST_COLORS = {
    "Light": "#D9B68C",
    "Medium-Light": "#C98A4B",
    "Medium": "#A45B2A",
    "Medium-Dark": "#6E3B1E",
    "Dark": "#3A2116",
}

ROAST_COLORS_DARK = {
    "Light": "#EBD3B4",
    "Medium-Light": "#DFA163",
    "Medium": "#C4753A",
    "Medium-Dark": "#9A5428",
    "Dark": "#734026",
}

FONT_BODY = "DM Sans, sans-serif"
FONT_HEAD = "Fraunces, serif"
FONT_MONO = "JetBrains Mono, monospace"


def apply_dark_theme(fig, title=None, height=320):
    """Tema chart untuk band Dashboard gelap (#1D140F)."""
    text = title or (fig.layout.title.text if fig.layout.title and fig.layout.title.text else None)
    layout_kwargs = dict(
        font=dict(family=FONT_BODY, size=12, color=SOFT),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=DARK_COLORWAY,
        height=height,
        margin=dict(l=12, r=12, t=52 if text else 24, b=16),
        legend=dict(font=dict(family=FONT_BODY, color=CREAM)),
        hoverlabel=dict(bgcolor=CARD, bordercolor=COPPER, font=dict(color=ESPRESSO, family=FONT_BODY)),
    )
    if text:
        layout_kwargs["title"] = dict(text=text, x=0, font=dict(family=FONT_HEAD, size=18, color=CREAM))
    fig.update_layout(**layout_kwargs)
    fig.update_xaxes(
        showgrid=False,
        linecolor=GRID_DARK,
        tickfont=dict(family=FONT_MONO, size=11, color=SOFT),
        title_font=dict(family=FONT_BODY, color=SOFT),
    )
    fig.update_yaxes(
        gridcolor=GRID_DARK,
        zerolinecolor=GRID_DARK,
        linecolor=GRID_DARK,
        tickfont=dict(family=FONT_MONO, size=11, color=SOFT),
        title_font=dict(family=FONT_BODY, color=SOFT),
    )
    return fig


def apply_light_theme(fig, title=None, height=350):
    """Tema chart untuk permukaan terang (#FFFDF9 / #F6F1E9), seperti Radar Detail & Bandingkan."""
    text = title or (fig.layout.title.text if fig.layout.title and fig.layout.title.text else None)
    layout_kwargs = dict(
        font=dict(family=FONT_BODY, size=12, color=STONE),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=LIGHT_COLORWAY,
        height=height,
        margin=dict(l=36, r=36, t=44 if text else 28, b=48),
        legend=dict(font=dict(family=FONT_BODY, color=ESPRESSO)),
        hoverlabel=dict(bgcolor=ESPRESSO, bordercolor=COPPER, font=dict(color=CARD, family=FONT_BODY)),
        polar=dict(
            bgcolor="rgba(255,253,249,0.5)",
            radialaxis=dict(
                range=[0, 10],
                gridcolor=GRID_LIGHT,
                linecolor=GRID_LIGHT,
                tickfont=dict(family=FONT_MONO, size=10, color=STONE),
            ),
            angularaxis=dict(
                gridcolor=GRID_LIGHT,
                linecolor=GRID_LIGHT,
                tickfont=dict(family=FONT_BODY, size=12, color=ESPRESSO),
            ),
        ),
    )
    if text:
        layout_kwargs["title"] = dict(text=text, x=0, font=dict(family=FONT_HEAD, size=18, color=ESPRESSO))
    fig.update_layout(**layout_kwargs)
    return fig


apply_coffee_theme = apply_dark_theme

pio.templates["koffee_light"] = go.layout.Template(
    layout=dict(
        font=dict(family=FONT_BODY, color=STONE),
        colorway=LIGHT_COLORWAY,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
)
pio.templates.default = "koffee_light"
