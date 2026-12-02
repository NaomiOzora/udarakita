import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# ==============================================================================
# 1. KONFIGURASI HALAMAN (SINGLE-PAGE, CLEAN SPACIOUS LAYOUT)
# ==============================================================================
st.set_page_config(
    page_title="Udara Kita — Analisis Risiko PM2.5 Indonesia",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Palet Warna Alam yang Bold, Kontras Tinggi & Konsisten
FOREST_DARK   = "#0E2A22"   # Deep Pine
FOREST_MAIN   = "#15803D"   # Bold Rainforest Emerald
TEAL_DEEP     = "#0F766E"   # Deep Peat Teal
AMBER_EARTH   = "#D97706"   # Bold Ochre Amber
CRIMSON_VOLC  = "#B91C1C"   # Volcanic Crimson
SLATE_STONE   = "#64748B"   # Muted Stone (Periode Pembanding)
CANVAS_BG     = "#F4F7F5"   # Clean Light Sage Canvas
BORDER_COL    = "#D6E2DC"

ISLAND_COLORS = {
    "Jawa": "#B91C1C",                  # Volcanic Crimson (Risiko Tertinggi)
    "Sumatra": "#D97706",               # Earth Amber
    "Kalimantan": "#0F766E",            # Deep Peat Teal
    "Sulawesi": "#1D4ED8",              # Deep Ocean Blue
    "Bali & Nusa Tenggara": "#65A30D",  # Savanna Olive
    "Papua": "#15803D",                 # Rainforest Canopy
    "Maluku": "#0284C7",                # Archipelago Cyan
}

AQI_ORDER = [
    "Good (0-50)",
    "Moderate (51-100)",
    "Unhealthy for Sensitive (101-150)",
    "Unhealthy (151-200)",
    "Very Unhealthy (201-300)",
    "Hazardous (>300)",
]

AQI_COLORS = {
    "Good (0-50)": "#15803D",
    "Moderate (51-100)": "#D97706",
    "Unhealthy for Sensitive (101-150)": "#EA580C",
    "Unhealthy (151-200)": "#B91C1C",
    "Very Unhealthy (201-300)": "#7E22CE",
    "Hazardous (>300)": "#450A0A",
}

MONTH_NAMES = {
    1: "Januari", 2: "Februari", 3: "Maret", 4: "April",
    5: "Mei", 6: "Juni", 7: "Juli", 8: "Agustus",
    9: "September", 10: "Oktober", 11: "November", 12: "Desember"
}
MONTH_SHORT = {
    1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "Mei", 6: "Jun",
    7: "Jul", 8: "Agu", 9: "Sep", 10: "Okt", 11: "Nov", 12: "Des"
}

# Ikon SVG Open-Source Style: Polusi Udara Perkotaan (City Skyline + Haze + PM2.5)
CITY_POLLUTION_SVG = """
<svg width="64" height="64" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg" aria-label="Ilustrasi Polusi Kota">
  <rect width="64" height="64" rx="14" fill="#E6EFEA"/>
  <!-- Awan kabut/polusi -->
  <path d="M18 22C18 18.6863 20.6863 16 24 16C25.1 16 26.13 16.3 27.02 16.82C28.25 14.55 30.65 13 33.4 13C37.38 13 40.6 16.22 40.6 20.2C40.6 20.42 40.59 20.63 40.57 20.84C42.54 21.37 44 23.17 44 25.3C44 27.84 41.94 29.9 39.4 29.9H22.5C20.01 29.9 18 27.89 18 25.4V22Z" fill="#94A3B8" fill-opacity="0.45"/>
  <!-- Partikel PM2.5 -->
  <circle cx="48" cy="17" r="2.2" fill="#D97706"/>
  <circle cx="53" cy="23" r="1.6" fill="#B91C1C"/>
  <circle cx="13" cy="19" r="1.7" fill="#D97706"/>
  <circle cx="46" cy="27" r="1.4" fill="#64748B"/>
  <!-- Siluet gedung kota -->
  <rect x="11" y="34" width="10" height="20" rx="1.5" fill="#0E2A22"/>
  <rect x="23" y="26" width="12" height="28" rx="1.5" fill="#15803D"/>
  <rect x="37" y="31" width="9" height="23" rx="1.5" fill="#0F766E"/>
  <rect x="48" y="38" width="6" height="16" rx="1.5" fill="#0E2A22"/>
  <!-- Jendela gedung -->
  <rect x="14" y="38" width="2" height="2.5" rx="0.5" fill="#E6EFEA"/>
  <rect x="17" y="38" width="2" height="2.5" rx="0.5" fill="#E6EFEA"/>
  <rect x="14" y="43" width="2" height="2.5" rx="0.5" fill="#E6EFEA"/>
  <rect x="17" y="43" width="2" height="2.5" rx="0.5" fill="#E6EFEA"/>
  <rect x="26" y="30" width="2.2" height="2.5" rx="0.5" fill="#E6EFEA"/>
  <rect x="30" y="30" width="2.2" height="2.5" rx="0.5" fill="#E6EFEA"/>
  <rect x="26" y="35" width="2.2" height="2.5" rx="0.5" fill="#E6EFEA"/>
  <rect x="30" y="35" width="2.2" height="2.5" rx="0.5" fill="#E6EFEA"/>
  <rect x="26" y="40" width="2.2" height="2.5" rx="0.5" fill="#E6EFEA"/>
  <rect x="30" y="40" width="2.2" height="2.5" rx="0.5" fill="#E6EFEA"/>
  <rect x="40" y="35" width="2.5" height="2.5" rx="0.5" fill="#E6EFEA"/>
  <rect x="40" y="40" width="2.5" height="2.5" rx="0.5" fill="#E6EFEA"/>
  <!-- Garis gelombang udara/polusi bawah -->
  <path d="M9 54H55" stroke="#0E2A22" stroke-width="2" stroke-linecap="round"/>
</svg>
"""

# ==============================================================================
# 2. CUSTOM CSS — SLIM STICKY SIDEBAR, CLEAN BREATHING SPACE, SYMMETRIC BOXES
# ==============================================================================
st.markdown(f"""
<style>
    html {{
        scroll-behavior: smooth;
    }}
    .stApp {{
        background-color: {CANVAS_BG};
        color: {FOREST_DARK};
    }}
    .block-container {{
        padding-top: 1.5rem !important;
        padding-bottom: 3rem !important;
        padding-left: 2.2rem !important;
        padding-right: 2.2rem !important;
        max-width: 100% !important;
    }}

    /* Slim Sticky Sidebar */
    section[data-testid="stSidebar"] {{
        width: 215px !important;
        min-width: 215px !important;
        max-width: 220px !important;
        background-color: {FOREST_DARK} !important;
        border-right: 1px solid #1C4338;
    }}
    section[data-testid="stSidebar"] > div:first-child {{
        padding-top: 1.3rem !important;
        padding-left: 0.9rem !important;
        padding-right: 0.9rem !important;
    }}
    .sb-brand {{
        font-size: 1.2rem;
        font-weight: 800;
        color: #FFFFFF;
        letter-spacing: -0.02em;
        margin-bottom: 2px;
    }}
    .sb-sub {{
        font-size: 0.74rem;
        color: #9BC4B5;
        margin-bottom: 18px;
        line-height: 1.4;
    }}
    .sb-tag {{
        font-size: 0.66rem;
        font-weight: 700;
        letter-spacing: 0.09em;
        text-transform: uppercase;
        color: #6EA190;
        margin: 18px 0 8px 0;
        padding-top: 14px;
        border-top: 1px solid rgba(255, 255, 255, 0.1);
    }}
    .sb-link {{
        display: block;
        padding: 8px 10px;
        margin-bottom: 4px;
        border-radius: 7px;
        color: #DCECE6 !important;
        text-decoration: none !important;
        font-size: 0.82rem;
        font-weight: 500;
        border-left: 3px solid transparent;
        transition: all 0.15s ease;
    }}
    .sb-link:hover {{
        background-color: rgba(21, 128, 61, 0.3);
        color: #FFFFFF !important;
        border-left: 3px solid #22C55E;
    }}
    .sb-meta {{
        font-size: 0.75rem;
        color: #B4D3C8;
        line-height: 1.55;
    }}
    .sb-meta strong {{
        color: #FFFFFF;
    }}

    /* Header Utama */
    .page-header {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 14px;
        padding-bottom: 16px;
        margin-bottom: 18px;
        border-bottom: 2px solid {BORDER_COL};
    }}
    .page-header-left {{
        display: flex;
        align-items: center;
        gap: 16px;
    }}
    .header-icon {{
        flex-shrink: 0;
        line-height: 0;
        border-radius: 14px;
        border: 1px solid {BORDER_COL};
        box-shadow: 0 2px 8px rgba(14, 42, 34, 0.06);
    }}
    .page-title {{
        font-size: 1.75rem;
        font-weight: 800;
        color: {FOREST_DARK};
        margin: 0;
        line-height: 1.2;
    }}
    .page-sub {{
        font-size: 0.9rem;
        color: #4A6B60;
        margin: 4px 0 0 0;
    }}
    .coverage-badge {{
        background-color: #FFFFFF;
        border: 1px solid {BORDER_COL};
        border-left: 4px solid {FOREST_MAIN};
        padding: 8px 16px;
        border-radius: 8px;
        font-size: 0.82rem;
        font-weight: 600;
        color: {FOREST_DARK};
    }}

    /* Section Header */
    .sec-anchor {{
        scroll-margin-top: 24px;
        margin-top: 34px;
        margin-bottom: 14px;
        padding-bottom: 8px;
        border-bottom: 1px solid {BORDER_COL};
        display: flex;
        justify-content: space-between;
        align-items: baseline;
        flex-wrap: wrap;
        gap: 8px;
    }}
    .sec-title {{
        font-size: 1.26rem;
        font-weight: 800;
        color: {FOREST_DARK};
        margin: 0;
    }}
    .sec-desc {{
        font-size: 0.84rem;
        color: #517066;
    }}

    /* Container Card Bersih & Konsisten */
    div[data-testid="stVerticalBlockBorderWrapper"] {{
        background-color: #FFFFFF !important;
        border: 1px solid {BORDER_COL} !important;
        border-radius: 12px !important;
        padding: 6px 8px !important;
        box-shadow: 0 2px 10px rgba(14, 42, 34, 0.04) !important;
    }}

    .card-head {{
        font-size: 1.04rem;
        font-weight: 800;
        color: {FOREST_DARK};
        margin: 0 0 2px 0;
    }}
    .card-sub {{
        font-size: 0.82rem;
        color: #5A796F;
        margin: 0 0 12px 0;
    }}

    /* KPI Cards Simetris Sempurna */
    .kpi-card {{
        background-color: #FFFFFF;
        border: 1px solid {BORDER_COL};
        border-top: 4px solid {FOREST_MAIN};
        border-radius: 12px;
        padding: 18px 20px;
        height: 158px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        box-shadow: 0 2px 10px rgba(14, 42, 34, 0.04);
        box-sizing: border-box;
    }}
    .kpi-card.crimson {{ border-top-color: {CRIMSON_VOLC}; }}
    .kpi-card.amber   {{ border-top-color: {AMBER_EARTH}; }}
    .kpi-card.teal    {{ border-top-color: {TEAL_DEEP}; }}

    .kpi-label {{
        font-size: 0.74rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #517066;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }}
    .kpi-value {{
        font-size: 1.7rem;
        font-weight: 800;
        color: {FOREST_DARK};
        line-height: 1.15;
    }}
    .kpi-unit {{
        font-size: 0.88rem;
        font-weight: 600;
        color: #517066;
    }}
    .delta-bad {{
        display: inline-block;
        background: #FEE2E2;
        color: #991B1B;
        padding: 3px 9px;
        border-radius: 6px;
        font-size: 0.75rem;
        font-weight: 700;
    }}
    .delta-good {{
        display: inline-block;
        background: #DCFCE7;
        color: #166534;
        padding: 3px 9px;
        border-radius: 6px;
        font-size: 0.75rem;
        font-weight: 700;
    }}
    .delta-flat {{
        display: inline-block;
        background: #E2E8F0;
        color: #334155;
        padding: 3px 9px;
        border-radius: 6px;
        font-size: 0.75rem;
        font-weight: 700;
    }}
    .kpi-foot {{
        font-size: 0.78rem;
        color: #5A796F;
        line-height: 1.35;
    }}

    /* Insight Strip Ringkas */
    .note-strip {{
        background-color: #F7FAF8;
        border: 1px solid {BORDER_COL};
        border-left: 4px solid {TEAL_DEEP};
        padding: 12px 16px;
        border-radius: 8px;
        font-size: 0.86rem;
        color: #1B3A34;
        line-height: 1.5;
        margin-top: 10px;
    }}

    /* Tabs lebih tegas & lega */
    button[data-baseweb="tab"] {{
        font-weight: 700 !important;
        font-size: 0.88rem !important;
        padding-left: 16px !important;
        padding-right: 16px !important;
    }}
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# 3. LOAD & PREPARE DATA (CACHED)
# ==============================================================================
@st.cache_data
def load_data():
    df = pd.read_csv("data/idn_air_quality_daily.csv", parse_dates=["date"])
    cities = pd.read_csv("data/cities.csv")

    # Ganti semua kata "Java" menjadi "Jawa"
    if "island" in df.columns:
        df["island"] = df["island"].replace({"Java": "Jawa"})

    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["month_name"] = df["month"].map(MONTH_NAMES)
    df["month_short"] = df["month"].map(MONTH_SHORT)

    def aqi_cat(val):
        if pd.isna(val):
            return np.nan
        elif val <= 50:
            return "Good (0-50)"
        elif val <= 100:
            return "Moderate (51-100)"
        elif val <= 150:
            return "Unhealthy for Sensitive (101-150)"
        elif val <= 200:
            return "Unhealthy (151-200)"
        elif val <= 300:
            return "Very Unhealthy (201-300)"
        else:
            return "Hazardous (>300)"

    df["aqi_category"] = df["us_aqi_mean"].apply(aqi_cat)
    coords = cities[["city", "latitude", "longitude"]].drop_duplicates(subset=["city"])
    df = df.merge(coords, on="city", how="left")
    return df

try:
    df = load_data()
except FileNotFoundError:
    st.error("Dataset tidak ditemukan. Pastikan data/idn_air_quality_daily.csv dan data/cities.csv tersedia.")
    st.stop()

YEARS_AVAIL = sorted(df["year"].unique().tolist())
ISLANDS_AVAIL = sorted(df["island"].unique().tolist())
CITIES_AVAIL = sorted(df["city"].unique().tolist())

# ==============================================================================
# 4. HELPER FUNCTIONS
# ==============================================================================
def fmt_val(val, unit="µg/m³", decimals=1):
    if pd.isna(val):
        return "N/A"
    return f"{val:.{decimals}f} {unit}".strip()


def delta_badge_html(curr_val, prev_val, unit="µg/m³", higher_is_worse=True):
    if pd.isna(curr_val) or pd.isna(prev_val):
        return '<span class="delta-flat">Pembanding tidak tersedia</span>'
    diff = curr_val - prev_val
    pct = (diff / prev_val * 100) if prev_val != 0 else 0.0
    sign = "+" if diff > 0 else ""
    if abs(diff) < 0.05:
        cls, tag = "delta-flat", "Stabil"
    elif (diff > 0 and higher_is_worse) or (diff < 0 and not higher_is_worse):
        cls, tag = "delta-bad", ("Naik" if diff > 0 else "Turun")
    else:
        cls, tag = "delta-good", ("Turun" if diff < 0 else "Naik")
    return f'<span class="{cls}">{tag} {sign}{diff:.1f} {unit} ({sign}{pct:.1f}%)</span>'


def style_big_chart(fig, height=480, show_legend=True, bottom_margin=50):
    """
    Layout Plotly besar, lega, font tajam, anti-tabrakan antara judul & legend.
    """
    fig.update_layout(
        title=None,
        height=height,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(family="sans-serif", size=12.5, color=FOREST_DARK),
        margin=dict(l=56, r=32, t=46 if show_legend else 20, b=bottom_margin),
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.04,
            xanchor="left",
            x=0,
            title_text="",
            font=dict(size=12)
        ) if show_legend else None,
        hoverlabel=dict(bgcolor=FOREST_DARK, font_size=12.5, font_color="#FFFFFF"),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#EDF3F0", linecolor=BORDER_COL, zeroline=False, tickfont=dict(size=12))
    fig.update_yaxes(showgrid=True, gridcolor="#EDF3F0", linecolor=BORDER_COL, zeroline=False, tickfont=dict(size=12))
    return fig


def section_header(anchor_id, title, desc):
    st.markdown(f"""
    <div id="{anchor_id}" class="sec-anchor">
        <h2 class="sec-title">{title}</h2>
        <div class="sec-desc">{desc}</div>
    </div>
    """, unsafe_allow_html=True)


# ==============================================================================
# 5. BAGIAN 1: HEADER & FILTER PERBANDINGAN GLOBAL
# ==============================================================================
st.markdown(f"""
<div id="ringkasan" class="page-header">
    <div class="page-header-left">
        <div class="header-icon">{CITY_POLLUTION_SVG}</div>
        <div>
            <h1 class="page-title">Udara Kita — Analisis Risiko PM2.5 Indonesia</h1>
            <p class="page-sub">Pemantauan PM2.5 harian pada 31 kota di Indonesia untuk peringatan dini dan evaluasi kualitas udara antar-periode.</p>
        </div>
    </div>
    <div class="coverage-badge">
        Dataset: {df['date'].min().strftime('%d %b %Y')} - {df['date'].max().strftime('%d %b %Y')} | 31 Kota
    </div>
</div>
""", unsafe_allow_html=True)

with st.container(border=True):
    st.markdown('<div class="card-head">Filter Perbandingan Global</div>', unsafe_allow_html=True)
    st.markdown('<div class="card-sub">Pilihan periode dan wilayah di sini langsung memperbarui seluruh peta, grafik, dan tabel di bawah.</div>', unsafe_allow_html=True)

    f1, f2, f3, f4, f5 = st.columns([1.4, 0.9, 0.9, 1.15, 1.2], gap="medium")
    with f1:
        cmp_mode = st.radio(
            "Mode Perbandingan",
            ["Tahun vs Tahun", "Bulan vs Bulan"],
            horizontal=True
        )
    with f2:
        year_curr = st.selectbox(
            "Tahun Utama",
            YEARS_AVAIL,
            index=YEARS_AVAIL.index(2026) if 2026 in YEARS_AVAIL else len(YEARS_AVAIL) - 1
        )
    with f3:
        year_prev = st.selectbox(
            "Tahun Pembanding",
            YEARS_AVAIL,
            index=YEARS_AVAIL.index(2025) if 2025 in YEARS_AVAIL else 0
        )
    with f4:
        if cmp_mode == "Bulan vs Bulan":
            default_m = int(df[df["year"] == year_curr]["month"].max())
            month_sel = st.selectbox(
                "Bulan Spesifik",
                list(MONTH_NAMES.keys()),
                format_func=lambda m: MONTH_NAMES[m],
                index=list(MONTH_NAMES.keys()).index(default_m)
            )
            same_months = True
        else:
            month_sel = None
            st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
            same_months = st.checkbox(
                "Samakan rentang bulan",
                value=True,
                help="Tahun 2022 (Agt-Des) dan 2026 (Jan-Nov) parsial. Centang agar bulan yang dibandingkan identik."
            )
    with f5:
        island_filter = st.selectbox("Filter Wilayah (Pulau)", ["Semua Pulau"] + ISLANDS_AVAIL)

# Terapkan filter global
base_df = df if island_filter == "Semua Pulau" else df[df["island"] == island_filter]

if cmp_mode == "Bulan vs Bulan":
    m_name = MONTH_NAMES[month_sel]
    df_curr = base_df[(base_df["year"] == year_curr) & (base_df["month"] == month_sel)]
    df_prev = base_df[(base_df["year"] == year_prev) & (base_df["month"] == month_sel)]
    lbl_curr = f"{m_name} {year_curr}"
    lbl_prev = f"{m_name} {year_prev}"
    scope_desc = f"{lbl_curr} vs {lbl_prev} | Wilayah: {island_filter}"
else:
    df_curr = base_df[base_df["year"] == year_curr]
    df_prev = base_df[base_df["year"] == year_prev]
    if same_months:
        common_m = sorted(list(set(df_curr["month"].unique()).intersection(set(df_prev["month"].unique()))))
        df_curr = df_curr[df_curr["month"].isin(common_m)]
        df_prev = df_prev[df_prev["month"].isin(common_m)]
        m_range = f"{MONTH_SHORT[common_m[0]]}-{MONTH_SHORT[common_m[-1]]}" if common_m else "N/A"
        lbl_curr = f"{year_curr} ({m_range})"
        lbl_prev = f"{year_prev} ({m_range})"
        scope_desc = f"Setara {len(common_m)} bulan ({m_range}): {year_curr} vs {year_prev} | Wilayah: {island_filter}"
    else:
        lbl_curr = f"Tahun {year_curr}"
        lbl_prev = f"Tahun {year_prev}"
        scope_desc = f"Seluruh data tersedia: {lbl_curr} vs {lbl_prev} | Wilayah: {island_filter}"

# ==============================================================================
# 6. SLIM STICKY SIDEBAR — NAVIGASI ANCHOR SATU HALAMAN
# ==============================================================================
with st.sidebar:
    st.markdown('<div class="sb-brand">Udara Kita</div>', unsafe_allow_html=True)
    st.markdown('<div class="sb-sub">Monitor PM2.5 Indonesia<br>31 Kota | 2022 - 2026</div>', unsafe_allow_html=True)

    st.markdown('<div class="sb-tag">Navigasi Bagian</div>', unsafe_allow_html=True)
    st.markdown("""
    <a class="sb-link" href="#ringkasan">01. Ringkasan &amp; Filter</a>
    <a class="sb-link" href="#peta-wilayah">02. Peta Sebaran</a>
    <a class="sb-link" href="#perbandingan">03. Tren Lintasan Pertahun</a>
    <a class="sb-link" href="#jelajahi-data">04. Kota &amp; Pulau</a>
    <a class="sb-link" href="#pola-bulanan">05. Pola Musiman Bulanan</a>
    <a class="sb-link" href="#ekstrem-aqi">06. Ekstrem &amp; US AQI</a>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sb-tag">Filter Aktif</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="sb-meta">
        Mode: <strong>{cmp_mode}</strong><br>
        Utama: <strong>{lbl_curr}</strong><br>
        Pembanding: <strong>{lbl_prev}</strong><br>
        Wilayah: <strong>{island_filter}</strong><br>
        Observasi: <strong>{len(df_curr):,} hari-kota</strong>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sb-tag">Sumber &amp; Tim</div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="sb-meta">
        Estimasi model CAMS via Open-Meteo (Kaggle).<br><br>
        <strong>Kelompok Your Answer</strong><br>
        Teknik Informatika — UNSIKA
    </div>
    """, unsafe_allow_html=True)

if df_curr.empty:
    st.warning(f"Data untuk periode {lbl_curr} pada wilayah {island_filter} tidak tersedia. Tahun 2022 hanya memiliki data Agustus-Desember dan tahun 2026 Januari-November.")
    st.stop()

# ==============================================================================
# 7. BARIS 4 KARTU KPI SIMETRIS (SATUAN LENGKAP)
# ==============================================================================
st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

med_curr = df_curr["pm2_5_mean"].median()
med_prev = df_prev["pm2_5_mean"].median() if not df_prev.empty else np.nan

who_curr = df_curr["exceeds_who_pm25"].mean() * 100
who_prev = df_prev["exceeds_who_pm25"].mean() * 100 if not df_prev.empty else np.nan

city_med_curr = df_curr.groupby("city")["pm2_5_mean"].median().sort_values()
best_city, best_val = city_med_curr.index[0], city_med_curr.iloc[0]
worst_city, worst_val = city_med_curr.index[-1], city_med_curr.iloc[-1]

best_prev = df_prev[df_prev["city"] == best_city]["pm2_5_mean"].median() if not df_prev.empty else np.nan
worst_prev = df_prev[df_prev["city"] == worst_city]["pm2_5_mean"].median() if not df_prev.empty else np.nan

k1, k2, k3, k4 = st.columns(4, gap="medium")
with k1:
    c_cls = "crimson" if med_curr > 35 else ("amber" if med_curr > 15 else "")
    st.markdown(f"""
    <div class="kpi-card {c_cls}">
        <div class="kpi-label">Median PM2.5 ({lbl_curr})</div>
        <div class="kpi-value">{med_curr:.1f} <span class="kpi-unit">µg/m³</span></div>
        <div>{delta_badge_html(med_curr, med_prev, "µg/m³")}</div>
        <div class="kpi-foot">Pembanding {lbl_prev}: <strong>{fmt_val(med_prev, "µg/m³")}</strong> (WHO: 15 µg/m³)</div>
    </div>
    """, unsafe_allow_html=True)

with k2:
    st.markdown(f"""
    <div class="kpi-card amber">
        <div class="kpi-label">Pelampauan WHO ({lbl_curr})</div>
        <div class="kpi-value">{who_curr:.1f} <span class="kpi-unit">% hari-kota</span></div>
        <div>{delta_badge_html(who_curr, who_prev, "pp")}</div>
        <div class="kpi-foot">Pembanding {lbl_prev}: <strong>{fmt_val(who_prev, "%")}</strong> melewati 15 µg/m³</div>
    </div>
    """, unsafe_allow_html=True)

with k3:
    st.markdown(f"""
    <div class="kpi-card teal">
        <div class="kpi-label">Kota Udara Terbersih</div>
        <div class="kpi-value" style="color:{FOREST_MAIN};">{best_city}</div>
        <div>{delta_badge_html(best_val, best_prev, "µg/m³")}</div>
        <div class="kpi-foot">Median: <strong>{best_val:.1f} µg/m³</strong> | {lbl_prev}: {fmt_val(best_prev, "µg/m³")}</div>
    </div>
    """, unsafe_allow_html=True)

with k4:
    st.markdown(f"""
    <div class="kpi-card crimson">
        <div class="kpi-label">Kota Paling Tercemar</div>
        <div class="kpi-value" style="color:{CRIMSON_VOLC};">{worst_city}</div>
        <div>{delta_badge_html(worst_val, worst_prev, "µg/m³")}</div>
        <div class="kpi-foot">Median: <strong>{worst_val:.1f} µg/m³</strong> | {lbl_prev}: {fmt_val(worst_prev, "µg/m³")}</div>
    </div>
    """, unsafe_allow_html=True)

# ==============================================================================
# 8. BAGIAN 2: PETA SEBARAN FULL-WIDTH BESAR
# ==============================================================================
section_header(
    "peta-wilayah",
    "Peta Sebaran Kualitas Udara Indonesia",
    scope_desc
)

with st.container(border=True):
    mh1, mh2 = st.columns([2.2, 1.0])
    with mh1:
        st.markdown(f'<div class="card-head">Sebaran Spasial PM2.5 di 31 Kota — {lbl_curr}</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-sub">Arahkan kursor pada titik kota untuk melihat median PM2.5 (µg/m³), persentase lewat WHO (%), dan selisih terhadap periode pembanding.</div>', unsafe_allow_html=True)
    with mh2:
        map_metric = st.radio(
            "Metrik Peta",
            ["Median PM2.5 (µg/m³)", "Pelampauan WHO (%)"],
            horizontal=True,
            label_visibility="collapsed"
        )

    map_df = df_curr.groupby(["city", "island", "latitude", "longitude"], as_index=False).agg(
        median_pm25=("pm2_5_mean", "median"),
        who_pct=("exceeds_who_pm25", lambda x: x.mean() * 100),
        max_pm25=("pm2_5_mean", "max")
    )
    if not df_prev.empty:
        prev_c = df_prev.groupby("city", as_index=False)["pm2_5_mean"].median().rename(columns={"pm2_5_mean": "prev_pm25"})
        map_df = map_df.merge(prev_c, on="city", how="left")
        map_df["delta_pm25"] = map_df["median_pm25"] - map_df["prev_pm25"]
    else:
        map_df["delta_pm25"] = np.nan

    col_m = "median_pm25" if "Median" in map_metric else "who_pct"
    cb_title = "Median PM2.5 (µg/m³)" if "Median" in map_metric else "Hari Melewati WHO (%)"

    map_kwargs = dict(
        data_frame=map_df,
        lat="latitude", lon="longitude",
        size=col_m, color=col_m,
        hover_name="city",
        hover_data={
            "island": True,
            "median_pm25": ":.1f",
            "who_pct": ":.1f",
            "delta_pm25": ":+.1f",
            "latitude": False,
            "longitude": False,
        },
        color_continuous_scale=["#15803D", "#65A30D", "#F59E0B", "#EA580C", "#B91C1C", "#7F1D1D"],
        size_max=32,
        zoom=4.0,
        center={"lat": -2.2, "lon": 117.8},
        labels={
            "island": "Pulau",
            "median_pm25": "Median PM2.5 (µg/m³)",
            "who_pct": "Lewat WHO (%)",
            "delta_pm25": f"Selisih vs {lbl_prev} (µg/m³)"
        }
    )
    if hasattr(px, "scatter_map"):
        fig_map = px.scatter_map(**map_kwargs, map_style="carto-positron")
    else:
        fig_map = px.scatter_mapbox(**map_kwargs, mapbox_style="carto-positron")

    fig_map.update_layout(
        height=520,
        margin=dict(l=0, r=0, t=6, b=0),
        coloraxis_colorbar=dict(
            title=dict(text=cb_title, side="top", font=dict(size=12)),
            orientation="h",
            x=0.5, xanchor="center",
            y=-0.05, yanchor="top",
            thickness=12,
            len=0.55
        ),
        hoverlabel=dict(bgcolor=FOREST_DARK, font_size=12.5, font_color="#FFFFFF")
    )
    st.plotly_chart(fig_map, use_container_width=True)

# ==============================================================================
# 9. BAGIAN 3: TREN LINTASAN PERTAHUN (SUMBU-X PER TAHUN)
# ==============================================================================
section_header(
    "perbandingan",
    "Tren Lintasan Pertahun",
    "Pergerakan lintasan median PM2.5 multi-tahun per kota (2022 - 2026)"
)

with st.container(border=True):
    if cmp_mode == "Bulan vs Bulan":
        df_trend_src = base_df[base_df["month"] == month_sel]
        tr_note = f"Menampilkan pergerakan khusus bulan {MONTH_NAMES[month_sel]} dari tahun ke tahun (2022-2026)."
    else:
        df_trend_src = base_df
        tr_note = "Menampilkan lintasan median PM2.5 tahunan (2022 mulai Agustus dan 2026 hingga November bersifat parsial)."

    st.markdown(f'<div class="card-sub">{tr_note}</div>', unsafe_allow_html=True)
    top5_def = df_trend_src.groupby("city")["pm2_5_mean"].median().nlargest(5).index.tolist()
    tr_cities = st.multiselect(
        "Pilih Kota pada Tren Multi-Tahun (maksimal 6 kota):",
        sorted(df_trend_src["city"].unique().tolist()),
        default=top5_def,
        max_selections=6
    )

    if tr_cities:
        trend_df = (
            df_trend_src[df_trend_src["city"].isin(tr_cities)]
            .groupby(["year", "city"], as_index=False)["pm2_5_mean"]
            .median()
            .sort_values("year")
        )
        trend_df["Tahun"] = trend_df["year"].astype(str)
        year_order = [str(y) for y in sorted(trend_df["year"].unique())]

        fig_tr = px.line(
            trend_df, x="Tahun", y="pm2_5_mean", color="city", markers=True,
            color_discrete_sequence=[CRIMSON_VOLC, AMBER_EARTH, TEAL_DEEP, "#1D4ED8", FOREST_MAIN, "#7E22CE"],
            labels={"pm2_5_mean": "Median PM2.5 (µg/m³)", "city": "Kota"}
        )
        fig_tr.update_traces(
            line=dict(width=3.5), marker=dict(size=9),
            hovertemplate="<b>%{fullData.name}</b><br>Tahun: %{x}<br>Median: %{y:.1f} µg/m³<extra></extra>"
        )
        fig_tr.add_hline(
            y=15, line_dash="dash", line_color=CRIMSON_VOLC, line_width=1.8,
            annotation_text="Batas WHO (15 µg/m³)", annotation_position="bottom right",
            annotation_font=dict(size=11.5, color=CRIMSON_VOLC)
        )
        fig_tr = style_big_chart(fig_tr, height=480, show_legend=True)
        # Kunci sumbu-X agar rentangnya tepat per tahun tanpa angka desimal
        fig_tr.update_xaxes(
            type="category",
            categoryorder="array",
            categoryarray=year_order,
            title="Tahun"
        )
        st.plotly_chart(fig_tr, use_container_width=True)

# ==============================================================================
# 10. BAGIAN 4: JELAJAHI DATA KOTA & PULAU
# ==============================================================================
section_header(
    "jelajahi-data",
    "Peringkat Kota & Perbandingan Antarpulau",
    f"Eksplorasi peringkat 31 kota, komparasi 7 pulau, dan tabel data ({lbl_curr})"
)

p1_curr = df_curr.groupby(["city", "province", "island"], as_index=False).agg(
    median_pm25=("pm2_5_mean", "median"),
    mean_pm25=("pm2_5_mean", "mean"),
    max_pm25=("pm2_5_mean", "max"),
    who_pct=("exceeds_who_pm25", lambda x: x.mean() * 100),
    hari=("pm2_5_mean", "count")
).sort_values("median_pm25", ascending=False)

if not df_prev.empty:
    p1_prev = df_prev.groupby("city", as_index=False).agg(
        prev_median=("pm2_5_mean", "median"),
        prev_who=("exceeds_who_pm25", lambda x: x.mean() * 100)
    )
    p1_curr = p1_curr.merge(p1_prev, on="city", how="left")
    p1_curr["selisih_pm25"] = p1_curr["median_pm25"] - p1_curr["prev_median"]
else:
    p1_curr["prev_median"] = np.nan
    p1_curr["selisih_pm25"] = np.nan

with st.container(border=True):
    tab_p1, tab_p2, tab_tbl = st.tabs([
        "Peringkat Kota",
        "Perbandingan Antarpulau",
        "Tabel Lengkap & Unduh CSV"
    ])

    # --- TAB PERINGKAT KOTA ---
    with tab_p1:
        p1_c1, p1_c2 = st.columns([1.2, 1.2])
        with p1_c1:
            p1_view = st.radio(
                "Tampilan Kota",
                ["Top 5 Tertinggi & Top 5 Terendah", "Seluruh Kota Terfilter"],
                horizontal=True
            )
        with p1_c2:
            p1_sort_by = st.radio(
                "Urutkan Berdasarkan",
                ["Median PM2.5 (µg/m³)", "Pelampauan WHO (%)"],
                horizontal=True
            )

        sort_col = "median_pm25" if "Median" in p1_sort_by else "who_pct"
        unit_p1 = "µg/m³" if "Median" in p1_sort_by else "%"
        p1_sorted = p1_curr.sort_values(sort_col, ascending=False)

        if p1_view.startswith("Top 5") and len(p1_sorted) >= 10:
            sel_bar = pd.concat([p1_sorted.head(5), p1_sorted.tail(5)]).sort_values(sort_col, ascending=True)
            h_p1 = 500
        else:
            sel_bar = p1_sorted.sort_values(sort_col, ascending=True)
            h_p1 = max(500, len(sel_bar) * 28)

        sel_bar["Status"] = np.where(sel_bar["median_pm25"] > 15, "Di atas batas WHO (>15 µg/m³)", "Aman WHO (<=15 µg/m³)")

        fig_p1 = px.bar(
            sel_bar, x=sort_col, y="city", orientation="h",
            color="Status",
            color_discrete_map={"Di atas batas WHO (>15 µg/m³)": CRIMSON_VOLC, "Aman WHO (<=15 µg/m³)": FOREST_MAIN},
            hover_data={"island": True, "median_pm25": ":.1f", "who_pct": ":.1f", "selisih_pm25": ":+.1f"},
            labels={
                "median_pm25": "Median PM2.5 (µg/m³)",
                "who_pct": "Hari Melewati WHO (%)",
                "city": "",
                "island": "Pulau",
                "selisih_pm25": f"Selisih vs {lbl_prev} (µg/m³)"
            }
        )
        fig_p1.update_traces(
            texttemplate=f"%{{x:.1f}} {unit_p1}",
            textposition="outside",
            textfont=dict(size=11.5),
            cliponaxis=False
        )
        if "Median" in p1_sort_by:
            fig_p1.add_vline(
                x=15, line_dash="dash", line_color=FOREST_DARK, line_width=1.8,
                annotation_text="Batas WHO (15 µg/m³)", annotation_position="top right",
                annotation_font=dict(size=11.5, color=FOREST_DARK)
            )
            fig_p1.update_xaxes(range=[0, float(sel_bar[sort_col].max()) * 1.22])
        else:
            fig_p1.update_xaxes(range=[0, 115])

        st.plotly_chart(style_big_chart(fig_p1, height=h_p1, show_legend=True), use_container_width=True)

        st.markdown(f"""
        <div class="note-strip">
            <strong>Ringkasan Peringkat Kota ({lbl_curr}):</strong> Kota dengan median tertinggi adalah <strong>{p1_curr.iloc[0]['city']} ({p1_curr.iloc[0]['median_pm25']:.1f} µg/m³; {p1_curr.iloc[0]['who_pct']:.1f}% hari lewat WHO)</strong>, sedangkan yang terbersih adalah <strong>{p1_curr.iloc[-1]['city']} ({p1_curr.iloc[-1]['median_pm25']:.1f} µg/m³; {p1_curr.iloc[-1]['who_pct']:.1f}% hari lewat WHO)</strong>.
        </div>
        """, unsafe_allow_html=True)

    # --- TAB PERBANDINGAN ANTARPULAU ---
    with tab_p2:
        p2_metric = st.radio(
            "Metrik Perbandingan Antarpulau",
            ["Median PM2.5 (µg/m³)", "Persentase Hari Melewati WHO (%)"],
            horizontal=True
        )

        d_p2_c = df[df["year"] == year_curr]
        d_p2_p = df[df["year"] == year_prev]
        if cmp_mode == "Bulan vs Bulan":
            d_p2_c = d_p2_c[d_p2_c["month"] == month_sel]
            d_p2_p = d_p2_p[d_p2_p["month"] == month_sel]
        elif same_months:
            cm2 = sorted(list(set(d_p2_c["month"].unique()).intersection(set(d_p2_p["month"].unique()))))
            d_p2_c = d_p2_c[d_p2_c["month"].isin(cm2)]
            d_p2_p = d_p2_p[d_p2_p["month"].isin(cm2)]

        p2_c = d_p2_c.groupby("island", as_index=False).agg(
            median_pm25=("pm2_5_mean", "median"),
            who_pct=("exceeds_who_pm25", lambda x: x.mean() * 100),
            hari_kota=("pm2_5_mean", "count")
        )
        p2_p = d_p2_p.groupby("island", as_index=False).agg(
            prev_pm25=("pm2_5_mean", "median"),
            prev_who=("exceeds_who_pm25", lambda x: x.mean() * 100)
        )
        p2_all = p2_c.merge(p2_p, on="island", how="left")

        if "Median" in p2_metric:
            p2_all = p2_all.sort_values("median_pm25", ascending=True)
            m_df = p2_all[["island", "prev_pm25", "median_pm25"]].rename(
                columns={"prev_pm25": lbl_prev, "median_pm25": lbl_curr}
            ).melt(id_vars="island", var_name="Periode", value_name="Nilai")
            bar_color = CRIMSON_VOLC
            unit_p2 = "µg/m³"
            x_title = "Median PM2.5 Harian (µg/m³)"
        else:
            p2_all = p2_all.sort_values("who_pct", ascending=True)
            m_df = p2_all[["island", "prev_who", "who_pct"]].rename(
                columns={"prev_who": lbl_prev, "who_pct": lbl_curr}
            ).melt(id_vars="island", var_name="Periode", value_name="Nilai")
            bar_color = TEAL_DEEP
            unit_p2 = "%"
            x_title = "Persentase Hari Melewati Batas WHO (%)"

        fig_p2 = px.bar(
            m_df, y="island", x="Nilai", color="Periode", barmode="group", orientation="h",
            color_discrete_map={lbl_prev: SLATE_STONE, lbl_curr: bar_color},
            labels={"island": "", "Nilai": x_title}
        )
        fig_p2.update_traces(texttemplate=f"%{{x:.1f}} {unit_p2}", textposition="outside", textfont=dict(size=11.5), cliponaxis=False)
        if "Median" in p2_metric:
            fig_p2.add_vline(
                x=15, line_dash="dash", line_color=FOREST_DARK, line_width=1.8,
                annotation_text="Batas WHO (15 µg/m³)", annotation_position="top right",
                annotation_font=dict(size=11.5, color=FOREST_DARK)
            )
            fig_p2.update_xaxes(range=[0, float(m_df["Nilai"].max()) * 1.22])
        else:
            fig_p2.update_xaxes(range=[0, 115])

        fig_p2.update_layout(bargap=0.22, bargroupgap=0.08)
        st.plotly_chart(style_big_chart(fig_p2, height=490, show_legend=True), use_container_width=True)

        st.markdown("""
        <div class="note-strip">
            <strong>Ringkasan Antarpulau:</strong> Pulau Jawa secara konsisten memiliki median PM2.5 dan tingkat pelampauan WHO tertinggi (lebih dari dua kali lipat Sumatra). Kualitas udara semakin membaik menuju kawasan timur Indonesia (Maluku dan Papua).
        </div>
        """, unsafe_allow_html=True)

    # --- TAB TABEL LENGKAP ---
    with tab_tbl:
        tbl = p1_curr[["city", "province", "island", "median_pm25", "prev_median", "selisih_pm25", "who_pct", "max_pm25", "hari"]].copy()
        tbl.columns = [
            "Kota", "Provinsi", "Pulau",
            f"Median {lbl_curr} (µg/m³)",
            f"Median {lbl_prev} (µg/m³)",
            "Selisih (µg/m³)",
            f"Lewat WHO {lbl_curr} (%)",
            "Puncak Harian (µg/m³)",
            "Observasi (hari)"
        ]
        st.dataframe(tbl.round(2), use_container_width=True, hide_index=True, height=460)
        st.download_button(
            "Unduh Tabel Ringkasan (CSV)",
            data=tbl.round(2).to_csv(index=False).encode("utf-8"),
            file_name=f"udara_kita_{year_curr}_vs_{year_prev}.csv",
            mime="text/csv"
        )

# ==============================================================================
# 11. BAGIAN 5: POLA MUSIMAN BULANAN
# ==============================================================================
section_header(
    "pola-bulanan",
    "Pola Musiman Bulanan",
    "Identifikasi bulan puncak risiko PM2.5 per pulau sepanjang tahun"
)

with st.container(border=True):
    p3_c1, p3_c2 = st.columns([1.2, 1.8], gap="medium")
    with p3_c1:
        p3_mode = st.radio(
            "Cakupan Pola Bulanan",
            ["Semua Tahun (2022-2026)", f"Khusus Tahun {year_curr}"],
            horizontal=True
        )
    with p3_c2:
        default_hl = [i for i in ["Jawa", "Sumatra", "Kalimantan"] if i in ISLANDS_AVAIL]
        hl_islands = st.multiselect(
            "Sorot Pulau (Garis Tebal Bold):",
            ISLANDS_AVAIL,
            default=default_hl
        )

    fig_p3 = go.Figure()
    src_p3 = df if p3_mode.startswith("Semua") else df[df["year"] == year_curr]
    p3_agg = src_p3.groupby(["month", "island"], as_index=False)["pm2_5_mean"].median()
    p3_agg["Bulan"] = p3_agg["month"].map(MONTH_SHORT)

    for isl in ISLANDS_AVAIL:
        sub = p3_agg[p3_agg["island"] == isl].sort_values("month")
        is_hl = isl in hl_islands
        fig_p3.add_trace(go.Scatter(
            x=sub["Bulan"], y=sub["pm2_5_mean"], mode="lines+markers",
            name=isl,
            line=dict(color=ISLAND_COLORS.get(isl, SLATE_STONE), width=3.8 if is_hl else 1.5, dash="solid" if is_hl else "dot"),
            marker=dict(size=8 if is_hl else 5),
            opacity=1.0 if is_hl else 0.4,
            hovertemplate=f"<b>{isl}</b><br>Bulan: %{{x}}<br>Median: %{{y:.1f}} µg/m³<extra></extra>"
        ))

    fig_p3.add_hline(
        y=15, line_dash="dash", line_color=FOREST_DARK, line_width=1.6,
        annotation_text="Batas WHO (15 µg/m³)", annotation_position="bottom right"
    )
    fig_p3 = style_big_chart(fig_p3, height=500, show_legend=True)
    fig_p3.update_xaxes(
        type="category",
        categoryorder="array",
        categoryarray=[MONTH_SHORT[m] for m in range(1, 13)],
        title="Bulan"
    )
    fig_p3.update_yaxes(title="Median PM2.5 (µg/m³)")
    st.plotly_chart(fig_p3, use_container_width=True)

    st.markdown("""
    <div class="note-strip">
        <strong>Ringkasan Pola Musiman:</strong> Secara nasional, polusi memuncak pada September-Oktober (puncak Oktober). Khusus Pulau Jawa, pola risikonya bersifat ganda: polusi sudah melonjak tinggi pada April-Juni (puncak Juni sekitar 41,2 µg/m³) lalu kembali naik pada Oktober.
    </div>
    """, unsafe_allow_html=True)

# ==============================================================================
# 12. BAGIAN 6: EPISODE EKSTREM & DISTRIBUSI US AQI (BATAS TETAP WHO 15 µg/m³)
# ==============================================================================
section_header(
    "ekstrem-aqi",
    "Eksplorasi Episode Ekstrem, Sensitivitas & Kategori US AQI",
    "Deteksi pelampauan batas WHO di seluruh kota Indonesia, uji sensitivitas Palangka Raya, dan distribusi US AQI"
)

WHO_LIMIT = 15

with st.container(border=True):
    ex1, ex2 = st.columns([1.2, 1.6], gap="medium")
    with ex1:
        ep_scope = st.radio(
            "Cakupan Deteksi Ekstrem",
            ["Seluruh Dataset (2022-2026)", f"Periode Aktif ({lbl_curr})"],
            horizontal=True
        )
    with ex2:
        st.markdown("<div style='height:24px;'></div>", unsafe_allow_html=True)
        exclude_pr = st.toggle(
            "Uji Sensitivitas: Keluarkan Episode Palangka Raya (Agt-Okt 2026)",
            value=False
        )

    df_ep_base = df.copy() if ep_scope.startswith("Seluruh") else df_curr.copy()
    is_pr_ep = (df_ep_base["city"] == "Palangka Raya") & (df_ep_base["date"] >= "2026-08-01") & (df_ep_base["date"] <= "2026-10-31")
    df_ep_sens = df_ep_base[~is_pr_ep] if exclude_pr else df_ep_base
    extreme_rows = df_ep_sens[df_ep_sens["pm2_5_mean"] > WHO_LIMIT]

    # 3 Kartu KPI Ekstrem Simetris
    ek1, ek2, ek3 = st.columns(3, gap="medium")
    with ek1:
        st.markdown(f"""
        <div class="kpi-card crimson">
            <div class="kpi-label">Total Hari Lewat Batas WHO (&gt;{WHO_LIMIT} µg/m³)</div>
            <div class="kpi-value">{len(extreme_rows):,} <span class="kpi-unit">hari-kota</span></div>
            <div class="kpi-foot">Tersebar pada <strong>{extreme_rows['city'].nunique()} kota</strong> di rentang terpilih</div>
        </div>
        """, unsafe_allow_html=True)
    with ek2:
        st.markdown(f"""
        <div class="kpi-card amber">
            <div class="kpi-label">Rata-rata vs Median (Sensitivitas)</div>
            <div class="kpi-value">{df_ep_sens['pm2_5_mean'].mean():.2f} <span class="kpi-unit">µg/m³ (Mean)</span></div>
            <div class="kpi-foot">Median: <strong>{df_ep_sens['pm2_5_mean'].median():.2f} µg/m³</strong> | Episode Palangka Raya: {'Dikeluarkan' if exclude_pr else 'Termasuk'}</div>
        </div>
        """, unsafe_allow_html=True)
    with ek3:
        if not df_ep_sens.empty:
            idx_m = df_ep_sens["pm2_5_mean"].idxmax()
            mx_val = df_ep_sens.loc[idx_m, "pm2_5_mean"]
            mx_city = df_ep_sens.loc[idx_m, "city"]
            mx_dt = df_ep_sens.loc[idx_m, "date"].strftime("%d %b %Y")
        else:
            mx_val, mx_city, mx_dt = 0.0, "-", "-"
        st.markdown(f"""
        <div class="kpi-card teal">
            <div class="kpi-label">Rekor Puncak PM2.5 Tertinggi</div>
            <div class="kpi-value" style="color:{CRIMSON_VOLC};">{mx_val:.1f} <span class="kpi-unit">µg/m³</span></div>
            <div class="kpi-foot">Lokasi: <strong>{mx_city}</strong> pada <strong>{mx_dt}</strong></div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height:14px;'></div>", unsafe_allow_html=True)

    tab_ex_bar, tab_aqi = st.tabs([
        f"Frekuensi Kota Melewati Batas WHO (>{WHO_LIMIT} µg/m³)",
        f"Distribusi Kategori US AQI ({lbl_curr})"
    ])

    with tab_ex_bar:
        if not extreme_rows.empty:
            ex_city = extreme_rows.groupby(["city", "island"], as_index=False).size().rename(columns={"size": "Jumlah Hari"})
            ex_city = ex_city.sort_values("Jumlah Hari", ascending=True).tail(12)
            fig_ex = px.bar(
                ex_city, x="Jumlah Hari", y="city", orientation="h",
                color="island", color_discrete_map=ISLAND_COLORS,
                labels={"Jumlah Hari": f"Frekuensi Hari Melewati Batas WHO (>{WHO_LIMIT} µg/m³)", "city": "", "island": "Pulau"}
            )
            fig_ex.update_traces(texttemplate="%{x} hari", textposition="outside", textfont=dict(size=11.5), cliponaxis=False)
            fig_ex.update_xaxes(range=[0, float(ex_city["Jumlah Hari"].max()) * 1.22])
            st.plotly_chart(style_big_chart(fig_ex, height=480, show_legend=True), use_container_width=True)
        else:
            st.info(f"Tidak ada observasi di atas batas WHO ({WHO_LIMIT} µg/m³) pada rentang terpilih.")

    with tab_aqi:
        aqi_counts = df_curr["aqi_category"].value_counts().reindex(AQI_ORDER).dropna().reset_index()
        aqi_counts.columns = ["Kategori US AQI", "Jumlah Hari-Kota"]
        total_a = aqi_counts["Jumlah Hari-Kota"].sum()
        aqi_counts["Persentase (%)"] = (aqi_counts["Jumlah Hari-Kota"] / total_a * 100) if total_a > 0 else 0.0

        fig_aqi = px.bar(
            aqi_counts, x="Persentase (%)", y="Kategori US AQI", orientation="h",
            color="Kategori US AQI", color_discrete_map=AQI_COLORS,
            hover_data={"Jumlah Hari-Kota": ":,"},
            labels={"Persentase (%)": "Proporsi Observasi Hari-Kota (%)", "Kategori US AQI": ""}
        )
        fig_aqi.update_traces(
            texttemplate="%{x:.1f}% (%{customdata[0]:,} hari-kota)",
            textposition="outside",
            textfont=dict(size=11.5),
            cliponaxis=False
        )
        max_a = float(aqi_counts["Persentase (%)"].max()) if not aqi_counts.empty else 10.0
        fig_aqi.update_xaxes(range=[0, max(max_a * 1.32, 15)])
        fig_aqi.update_yaxes(autorange="reversed")
        st.plotly_chart(style_big_chart(fig_aqi, height=460, show_legend=False), use_container_width=True)
