import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# ==============================================================================
# 1. KONFIGURASI HALAMAN (SINGLE-PAGE DASHBOARD, NO EMOJI, NO ICON)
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
SLATE_STONE   = "#64748B"   # Muted Stone (Pembanding)
CANVAS_BG     = "#F2F6F4"   # Clean Light Sage Canvas
BORDER_COL    = "#D5E3DC"

ISLAND_COLORS = {
    "Java": "#B91C1C",                  # Volcanic Crimson (Risiko Tertinggi)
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

# ==============================================================================
# 2. CUSTOM CSS — SLIM STICKY SIDEBAR, SYMMETRIC GRID, ZERO OVERLAP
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
    /* Hilangkan dead-space berlebih di atas & samping */
    .block-container {{
        padding-top: 1.2rem !important;
        padding-bottom: 2.5rem !important;
        padding-left: 1.8rem !important;
        padding-right: 1.8rem !important;
        max-width: 100% !important;
    }}

    /* Sidebar Ramping, Bersih, Sticky */
    section[data-testid="stSidebar"] {{
        width: 205px !important;
        min-width: 205px !important;
        max-width: 210px !important;
        background-color: {FOREST_DARK} !important;
        border-right: 1px solid #1E463A;
    }}
    section[data-testid="stSidebar"] > div:first-child {{
        padding-top: 1.2rem !important;
        padding-left: 0.9rem !important;
        padding-right: 0.9rem !important;
    }}
    .sb-brand {{
        font-size: 1.18rem;
        font-weight: 800;
        color: #FFFFFF;
        letter-spacing: -0.02em;
        margin-bottom: 2px;
    }}
    .sb-sub {{
        font-size: 0.74rem;
        color: #9CC5B6;
        margin-bottom: 16px;
        line-height: 1.35;
    }}
    .sb-section-tag {{
        font-size: 0.66rem;
        font-weight: 700;
        letter-spacing: 0.09em;
        text-transform: uppercase;
        color: #6EA190;
        margin: 16px 0 8px 0;
        padding-top: 12px;
        border-top: 1px solid rgba(255, 255, 255, 0.1);
    }}
    .sb-nav-link {{
        display: block;
        padding: 7px 10px;
        margin-bottom: 3px;
        border-radius: 7px;
        color: #DCECE6 !important;
        text-decoration: none !important;
        font-size: 0.82rem;
        font-weight: 500;
        border-left: 3px solid transparent;
        transition: all 0.15s ease;
    }}
    .sb-nav-link:hover {{
        background-color: rgba(21, 128, 61, 0.28);
        color: #FFFFFF !important;
        border-left: 3px solid #22C55E;
    }}
    .sb-meta {{
        font-size: 0.74rem;
        color: #B4D3C8;
        line-height: 1.5;
    }}
    .sb-meta strong {{
        color: #FFFFFF;
    }}

    /* Header Halaman Utama */
    .top-header {{
        display: flex;
        justify-content: space-between;
        align-items: flex-end;
        flex-wrap: wrap;
        gap: 12px;
        padding-bottom: 12px;
        margin-bottom: 14px;
        border-bottom: 2px solid {BORDER_COL};
    }}
    .top-title {{
        font-size: 1.65rem;
        font-weight: 800;
        color: {FOREST_DARK};
        margin: 0;
        line-height: 1.2;
    }}
    .top-subtitle {{
        font-size: 0.88rem;
        color: #4A6B60;
        margin: 4px 0 0 0;
    }}
    .period-pill {{
        background-color: #FFFFFF;
        border: 1px solid {BORDER_COL};
        border-left: 4px solid {FOREST_MAIN};
        padding: 7px 14px;
        border-radius: 8px;
        font-size: 0.8rem;
        color: {FOREST_DARK};
        font-weight: 600;
    }}

    /* Section Header Tag */
    .sec-anchor {{
        scroll-margin-top: 24px;
        margin-top: 26px;
        margin-bottom: 12px;
        padding-bottom: 6px;
        border-bottom: 1px solid {BORDER_COL};
        display: flex;
        justify-content: space-between;
        align-items: baseline;
        flex-wrap: wrap;
        gap: 8px;
    }}
    .sec-tag {{
        display: inline-block;
        background-color: {FOREST_DARK};
        color: #FFFFFF;
        font-size: 0.68rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        padding: 3px 9px;
        border-radius: 5px;
        margin-right: 10px;
        vertical-align: middle;
    }}
    .sec-title {{
        font-size: 1.2rem;
        font-weight: 800;
        color: {FOREST_DARK};
        display: inline;
        vertical-align: middle;
    }}
    .sec-desc {{
        font-size: 0.82rem;
        color: #517066;
    }}

    /* Card Header di dalam Container Streamlit (Anti Tabrakan dengan Legend Plotly) */
    .card-head {{
        font-size: 0.96rem;
        font-weight: 800;
        color: {FOREST_DARK};
        margin: 0 0 2px 0;
    }}
    .card-sub {{
        font-size: 0.78rem;
        color: #5A796F;
        margin: 0 0 10px 0;
    }}

    /* Streamlit bordered container styling agar rapi & konsisten */
    div[data-testid="stVerticalBlockBorderWrapper"] {{
        background-color: #FFFFFF !important;
        border: 1px solid {BORDER_COL} !important;
        border-radius: 12px !important;
        box-shadow: 0 2px 8px rgba(14, 42, 34, 0.04) !important;
    }}

    /* 4 Kartu KPI Simetris & Sejajar Sempurna */
    .kpi-card {{
        background-color: #FFFFFF;
        border: 1px solid {BORDER_COL};
        border-top: 4px solid {FOREST_MAIN};
        border-radius: 12px;
        padding: 16px 18px;
        height: 156px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        box-shadow: 0 2px 8px rgba(14, 42, 34, 0.04);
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
        font-size: 1.62rem;
        font-weight: 800;
        color: {FOREST_DARK};
        line-height: 1.15;
    }}
    .kpi-unit {{
        font-size: 0.86rem;
        font-weight: 600;
        color: #517066;
    }}
    .delta-bad {{
        display: inline-block;
        background: #FEE2E2;
        color: #991B1B;
        padding: 2px 8px;
        border-radius: 6px;
        font-size: 0.74rem;
        font-weight: 700;
    }}
    .delta-good {{
        display: inline-block;
        background: #DCFCE7;
        color: #166534;
        padding: 2px 8px;
        border-radius: 6px;
        font-size: 0.74rem;
        font-weight: 700;
    }}
    .delta-flat {{
        display: inline-block;
        background: #E2E8F0;
        color: #334155;
        padding: 2px 8px;
        border-radius: 6px;
        font-size: 0.74rem;
        font-weight: 700;
    }}
    .kpi-foot {{
        font-size: 0.76rem;
        color: #5A796F;
        line-height: 1.3;
    }}

    /* Top List Item di samping Peta */
    .rank-row {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 7px 0;
        border-bottom: 1px solid #EDF3F0;
        font-size: 0.82rem;
    }}
    .rank-row:last-child {{
        border-bottom: none;
    }}
    .rank-city {{
        font-weight: 700;
        color: {FOREST_DARK};
    }}
    .rank-isl {{
        font-size: 0.72rem;
        color: #64748B;
        display: block;
    }}
    .rank-val {{
        font-weight: 800;
        color: {CRIMSON_VOLC};
        text-align: right;
    }}
    .rank-who {{
        font-size: 0.72rem;
        color: #475569;
        display: block;
        text-align: right;
    }}

    /* Box Insight & Rekomendasi Simetris */
    .note-strip {{
        background-color: #FFFFFF;
        border: 1px solid {BORDER_COL};
        border-left: 4px solid {TEAL_DEEP};
        padding: 12px 16px;
        border-radius: 8px;
        font-size: 0.84rem;
        color: #1B3A34;
        line-height: 1.5;
        margin-top: 10px;
    }}
    .equal-card {{
        background-color: #FFFFFF;
        border: 1px solid {BORDER_COL};
        border-top: 4px solid {FOREST_MAIN};
        border-radius: 12px;
        padding: 18px;
        height: 175px;
        display: flex;
        flex-direction: column;
        justify-content: flex-start;
        box-sizing: border-box;
        box-shadow: 0 2px 8px rgba(14, 42, 34, 0.04);
    }}
    .equal-card h4 {{
        font-size: 0.94rem;
        font-weight: 800;
        color: {FOREST_DARK};
        margin: 0 0 8px 0;
    }}
    .equal-card p {{
        font-size: 0.82rem;
        color: #476259;
        line-height: 1.48;
        margin: 0;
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
# 4. HELPER FUNCTIONS (SATUAN LENGKAP & ANTI-OVERLAP PLOTLY)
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
        cls = "delta-flat"
        tag = "Stabil"
    elif (diff > 0 and higher_is_worse) or (diff < 0 and not higher_is_worse):
        cls = "delta-bad"
        tag = "Naik" if diff > 0 else "Turun"
    else:
        cls = "delta-good"
        tag = "Turun" if diff < 0 else "Naik"
    return f'<span class="{cls}">{tag} {sign}{diff:.1f} {unit} ({sign}{pct:.1f}%)</span>'


def clean_plotly(fig, height=380, show_legend=True, legend_y=1.14, bottom_margin=45):
    """
    Standar layout Plotly anti-tabrakan:
    - Tidak memakai internal Plotly title (judul ditaruh di HTML card-head di atas chart)
    - Legend ditaruh rapi di atas area plot dengan ruang margin atas memadai
    """
    fig.update_layout(
        title=None,
        height=height,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(family="sans-serif", size=11.5, color=FOREST_DARK),
        margin=dict(l=48, r=20, t=42 if show_legend else 16, b=bottom_margin),
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=legend_y,
            xanchor="left",
            x=0,
            title_text="",
            font=dict(size=11)
        ) if show_legend else None,
        hoverlabel=dict(bgcolor=FOREST_DARK, font_size=12, font_color="#FFFFFF"),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#EDF3F0", linecolor=BORDER_COL, zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor="#EDF3F0", linecolor=BORDER_COL, zeroline=False)
    return fig


def section_header(anchor_id, tag, title, desc):
    st.markdown(f"""
    <div id="{anchor_id}" class="sec-anchor">
        <div>
            <span class="sec-tag">{tag}</span>
            <h2 class="sec-title">{title}</h2>
        </div>
        <div class="sec-desc">{desc}</div>
    </div>
    """, unsafe_allow_html=True)


# ==============================================================================
# 5. GLOBAL FILTER BAR (DI BAGIAN ATAS HALAMAN — MEMPENGARUHI SELURUH DASHBOARD)
# ==============================================================================
st.markdown(f"""
<div id="ringkasan" class="top-header">
    <div>
        <h1 class="top-title">Udara Kita — Dashboard Risiko PM2.5 Indonesia</h1>
        <p class="top-subtitle">Analisis kualitas udara harian pada 31 kota di Indonesia untuk peringatan dini dan prioritas pengendalian polusi.</p>
    </div>
    <div class="period-pill">
        Cakupan Data: {df['date'].min().strftime('%d %b %Y')} - {df['date'].max().strftime('%d %b %Y')} (31 Kota)
    </div>
</div>
""", unsafe_allow_html=True)

with st.container(border=True):
    st.markdown('<div class="card-head">Pengaturan Perbandingan Global</div>', unsafe_allow_html=True)
    st.markdown('<div class="card-sub">Filter di bawah ini berlaku otomatis untuk seluruh grafik, peta, dan metrik di halaman ini.</div>', unsafe_allow_html=True)

    f1, f2, f3, f4, f5 = st.columns([1.45, 0.9, 0.9, 1.15, 1.2])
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
            same_months = st.checkbox("Samakan rentang bulan", value=True, help="Tahun 2022 (Agt-Des) dan 2026 (Jan-Nov) parsial. Centang agar perbandingan setara.")
    with f5:
        island_filter = st.selectbox("Filter Wilayah (Pulau)", ["Semua Pulau"] + ISLANDS_AVAIL)

# Hitung subset data berdasarkan Global Filter
base_df = df if island_filter == "Semua Pulau" else df[df["island"] == island_filter]

if cmp_mode == "Bulan vs Bulan":
    m_name = MONTH_NAMES[month_sel]
    df_curr = base_df[(base_df["year"] == year_curr) & (base_df["month"] == month_sel)]
    df_prev = base_df[(base_df["year"] == year_prev) & (base_df["month"] == month_sel)]
    lbl_curr = f"{m_name} {year_curr}"
    lbl_prev = f"{m_name} {year_prev}"
    scope_desc = f"Bulan {lbl_curr} vs {lbl_prev} | Wilayah: {island_filter}"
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
# 6. SLIM STICKY SIDEBAR — NAVIGASI ANCHOR SATU HALAMAN (NO NEW PAGE, NO EMOJI)
# ==============================================================================
with st.sidebar:
    st.markdown('<div class="sb-brand">Udara Kita</div>', unsafe_allow_html=True)
    st.markdown('<div class="sb-sub">Monitor PM2.5 Indonesia<br>31 Kota | 2022 - 2026</div>', unsafe_allow_html=True)

    st.markdown('<div class="sb-section-tag">Navigasi Bagian</div>', unsafe_allow_html=True)
    st.markdown("""
    <a class="sb-nav-link" href="#ringkasan">01. Ringkasan &amp; Filter</a>
    <a class="sb-nav-link" href="#peta-wilayah">02. Peta &amp; US AQI (P5, P6)</a>
    <a class="sb-nav-link" href="#perbandingan">03. Tahun vs Tahun</a>
    <a class="sb-nav-link" href="#jelajahi-data">04. Jelajahi Data (P1, P2)</a>
    <a class="sb-nav-link" href="#pola-bulanan">05. Pola Bulanan &amp; EDA (P3)</a>
    <a class="sb-nav-link" href="#ekstrem-polutan">06. Ekstrem &amp; Polutan (P4, P6)</a>
    <a class="sb-nav-link" href="#rekomendasi">07. Prioritas &amp; Aksi</a>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sb-section-tag">Filter Aktif</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="sb-meta">
        Mode: <strong>{cmp_mode}</strong><br>
        Utama: <strong>{lbl_curr}</strong><br>
        Pembanding: <strong>{lbl_prev}</strong><br>
        Wilayah: <strong>{island_filter}</strong><br>
        Observasi: <strong>{len(df_curr):,} hari-kota</strong>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sb-section-tag">Sumber &amp; Tim</div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="sb-meta">
        Model CAMS / Open-Meteo (Kaggle).<br><br>
        <strong>Kelompok Your Answer</strong><br>
        Teknik Informatika — UNSIKA
    </div>
    """, unsafe_allow_html=True)

if df_curr.empty:
    st.warning(f"Data untuk periode {lbl_curr} pada wilayah {island_filter} tidak tersedia. Tahun 2022 hanya memiliki data Agustus-Desember dan tahun 2026 Januari-November.")
    st.stop()

# ==============================================================================
# 7. BARIS KPI UTAMA (4 KARTU SIMETRIS, SATUAN LENGKAP)
# ==============================================================================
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
# 8. BAGIAN 2: PETA SEBARAN + RINGKASAN AQI & TOP 5 (BENTO GRID ALA SOCIAPLAN)
# ==============================================================================
section_header(
    "peta-wilayah", "P5 & P6",
    "Sebaran Spasial PM2.5 & Distribusi US AQI",
    scope_desc
)

col_map_area, col_side_area = st.columns([2.25, 1.0], gap="medium")

with col_map_area:
    with st.container(border=True):
        m_top1, m_top2 = st.columns([1.4, 1.1])
        with m_top1:
            st.markdown(f'<div class="card-head">Peta Kualitas Udara Indonesia — {lbl_curr}</div>', unsafe_allow_html=True)
            st.markdown('<div class="card-sub">Ukuran dan warna titik merepresentasikan tingkat risiko kota (31 kota pantauan).</div>', unsafe_allow_html=True)
        with m_top2:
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
        cb_title = "Median PM2.5 (µg/m³)" if "Median" in map_metric else "Hari Lewat WHO (%)"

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
            size_max=28,
            zoom=3.7,
            center={"lat": -2.2, "lon": 117.6},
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
            height=450,
            margin=dict(l=0, r=0, t=4, b=0),
            coloraxis_colorbar=dict(
                title=dict(text=cb_title, side="top", font=dict(size=11)),
                orientation="h",
                x=0.5, xanchor="center",
                y=-0.06, yanchor="top",
                thickness=10,
                len=0.72
            ),
            hoverlabel=dict(bgcolor=FOREST_DARK, font_color="#FFFFFF")
        )
        st.plotly_chart(fig_map, use_container_width=True)

with col_side_area:
    # Kartu kanan atas: Distribusi US AQI
    with st.container(border=True):
        st.markdown(f'<div class="card-head">Distribusi Kategori US AQI</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="card-sub">Proporsi observasi hari-kota pada {lbl_curr} (%).</div>', unsafe_allow_html=True)

        aqi_counts = df_curr["aqi_category"].value_counts().reindex(AQI_ORDER).dropna().reset_index()
        aqi_counts.columns = ["Kategori", "Jumlah"]
        total_aqi = aqi_counts["Jumlah"].sum()
        aqi_counts["Persen"] = (aqi_counts["Jumlah"] / total_aqi * 100) if total_aqi > 0 else 0.0

        fig_aqi = px.bar(
            aqi_counts, x="Persen", y="Kategori", orientation="h",
            color="Kategori", color_discrete_map=AQI_COLORS,
            hover_data={"Jumlah": ":,"},
            labels={"Persen": "Proporsi (%)", "Kategori": "", "Jumlah": "Hari-Kota"}
        )
        fig_aqi.update_traces(texttemplate="%{x:.1f}%", textposition="outside", textfont=dict(size=10.5))
        max_aqi = float(aqi_counts["Persen"].max()) if not aqi_counts.empty else 10.0
        fig_aqi.update_xaxes(range=[0, max(max_aqi * 1.32, 15)], title="Proporsi Observasi (%)")
        fig_aqi.update_yaxes(autorange="reversed")
        st.plotly_chart(clean_plotly(fig_aqi, height=225, show_legend=False, bottom_margin=34), use_container_width=True)

    # Kartu kanan bawah: Top 5 Kota Risiko Tertinggi
    with st.container(border=True):
        st.markdown(f'<div class="card-head">Top 5 Kota Tertinggi ({lbl_curr})</div>', unsafe_allow_html=True)
        top5_side = map_df.sort_values("median_pm25", ascending=False).head(5)
        rows_html = ""
        for _, r in top5_side.iterrows():
            rows_html += f"""
            <div class="rank-row">
                <div>
                    <span class="rank-city">{r['city']}</span>
                    <span class="rank-isl">{r['island']}</span>
                </div>
                <div>
                    <span class="rank-val">{r['median_pm25']:.1f} µg/m³</span>
                    <span class="rank-who">{r['who_pct']:.1f}% lewat WHO</span>
                </div>
            </div>
            """
        st.markdown(rows_html, unsafe_allow_html=True)

# ==============================================================================
# 9. BAGIAN 3: PERBANDINGAN TAHUN VS TAHUN / BULAN VS BULAN
# ==============================================================================
section_header(
    "perbandingan", "YoY",
    f"Perbandingan Langsung: {lbl_curr} vs {lbl_prev}",
    "Agregasi perbandingan antar-periode serta lintasan tren multi-tahun"
)

c_yoy1, c_yoy2 = st.columns(2, gap="medium")

with c_yoy1:
    with st.container(border=True):
        grp_col = "island" if island_filter == "Semua Pulau" else "city"
        grp_lbl = "Pulau" if grp_col == "island" else "Kota"
        st.markdown(f'<div class="card-head">Perbandingan Median PM2.5 per {grp_lbl} (µg/m³)</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="card-sub">Komparasi {lbl_prev} (abu-abu) terhadap {lbl_curr} (hijau tua). Garis putus merah = batas WHO 15 µg/m³.</div>', unsafe_allow_html=True)

        g_curr = df_curr.groupby(grp_col)["pm2_5_mean"].median()
        g_prev = df_prev.groupby(grp_col)["pm2_5_mean"].median() if not df_prev.empty else pd.Series(dtype=float)

        bar_df = pd.DataFrame({lbl_prev: g_prev, lbl_curr: g_curr}).dropna(how="all").sort_values(lbl_curr, ascending=True).reset_index()
        bar_melt = bar_df.melt(id_vars=grp_col, var_name="Periode", value_name="Median PM2.5 (µg/m³)")

        # Gunakan Horizontal Grouped Bar agar label angka dan nama wilayah TIDAK PERNAH bertabrakan
        fig_yoy = px.bar(
            bar_melt,
            y=grp_col, x="Median PM2.5 (µg/m³)",
            color="Periode", barmode="group", orientation="h",
            color_discrete_map={lbl_prev: SLATE_STONE, lbl_curr: FOREST_MAIN},
            labels={grp_col: "", "Median PM2.5 (µg/m³)": "Median PM2.5 (µg/m³)"}
        )
        fig_yoy.update_traces(
            texttemplate="%{x:.1f} µg/m³",
            textposition="outside",
            textfont=dict(size=10),
            cliponaxis=False
        )
        max_bar = float(bar_melt["Median PM2.5 (µg/m³)"].max()) if not bar_melt.empty else 20.0
        fig_yoy.add_vline(
            x=15, line_dash="dash", line_color=CRIMSON_VOLC, line_width=1.8,
            annotation_text="WHO 15 µg/m³", annotation_position="top right",
            annotation_font=dict(size=10, color=CRIMSON_VOLC)
        )
        fig_yoy.update_xaxes(range=[0, max_bar * 1.28])
        fig_yoy.update_layout(bargap=0.22, bargroupgap=0.08)
        st.plotly_chart(clean_plotly(fig_yoy, height=400, show_legend=True, legend_y=1.06), use_container_width=True)

with c_yoy2:
    with st.container(border=True):
        if cmp_mode == "Bulan vs Bulan":
            df_trend_src = base_df[base_df["month"] == month_sel]
            tr_head = f"Tren Khusus Bulan {MONTH_NAMES[month_sel]} Antar-Tahun (µg/m³)"
            tr_sub = f"Pergerakan 5 kota tertinggi khusus pada bulan {MONTH_NAMES[month_sel]} (2022-2026)."
        else:
            df_trend_src = base_df
            tr_head = "Tren Median PM2.5 Tahunan 2022 - 2026 (µg/m³)"
            tr_sub = "Lintasan tahunan 5 kota dengan median PM2.5 tertinggi (2022 & 2026 parsial)."

        st.markdown(f'<div class="card-head">{tr_head}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="card-sub">{tr_sub}</div>', unsafe_allow_html=True)

        top5_tr = df_trend_src.groupby("city")["pm2_5_mean"].median().nlargest(5).index.tolist()
        trend_df = df_trend_src[df_trend_src["city"].isin(top5_tr)].groupby(["year", "city"], as_index=False)["pm2_5_mean"].median()
        trend_df["Tahun"] = trend_df["year"].astype(str)

        fig_tr = px.line(
            trend_df, x="Tahun", y="pm2_5_mean", color="city", markers=True,
            color_discrete_sequence=[CRIMSON_VOLC, AMBER_EARTH, TEAL_DEEP, "#1D4ED8", FOREST_MAIN],
            labels={"pm2_5_mean": "Median PM2.5 (µg/m³)", "city": "Kota"}
        )
        fig_tr.update_traces(
            line=dict(width=3), marker=dict(size=8),
            hovertemplate="<b>%{fullData.name}</b><br>Tahun: %{x}<br>Median: %{y:.1f} µg/m³<extra></extra>"
        )
        fig_tr.add_hline(
            y=15, line_dash="dash", line_color=CRIMSON_VOLC, line_width=1.6,
            annotation_text="WHO 15 µg/m³", annotation_position="bottom right",
            annotation_font=dict(size=10, color=CRIMSON_VOLC)
        )
        st.plotly_chart(clean_plotly(fig_tr, height=400, show_legend=True, legend_y=1.06), use_container_width=True)

# ==============================================================================
# 10. BAGIAN 4: JELAJAHI DATA — PERINGKAT KOTA, PULAU, DUEL & TABEL (P1, P2)
# ==============================================================================
section_header(
    "jelajahi-data", "P1 & P2",
    "Jelajahi Data Kota & Perbandingan Antarpulau",
    f"Analisis peringkat risiko, kuadran WHO, duel head-to-head, dan tabel lengkap ({lbl_curr})"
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
    tab_p1, tab_p2, tab_duel, tab_tbl = st.tabs([
        "Peringkat Kota & Kuadran WHO (P1)",
        "Perbandingan Antarpulau (P2)",
        "Duel Head-to-Head Kota",
        "Tabel Lengkap & Unduh CSV"
    ])

    with tab_p1:
        cp1, cp2 = st.columns([1.0, 1.2], gap="medium")
        with cp1:
            if len(p1_curr) >= 10:
                sel_bar = pd.concat([p1_curr.head(5), p1_curr.tail(5)]).sort_values("median_pm25", ascending=True)
                b_head = f"5 Kota Tertinggi dan 5 Kota Terendah ({lbl_curr})"
            else:
                sel_bar = p1_curr.sort_values("median_pm25", ascending=True)
                b_head = f"Peringkat Kota ({lbl_curr})"

            st.markdown(f'<div class="card-head">{b_head}</div>', unsafe_allow_html=True)
            st.markdown('<div class="card-sub">Perbandingan median PM2.5 (µg/m³) terhadap batas harian WHO (15 µg/m³).</div>', unsafe_allow_html=True)

            sel_bar["Status"] = np.where(sel_bar["median_pm25"] > 15, "Di atas WHO (>15 µg/m³)", "Aman WHO (<=15 µg/m³)")
            fig_p1 = px.bar(
                sel_bar, x="median_pm25", y="city", orientation="h",
                color="Status",
                color_discrete_map={"Di atas WHO (>15 µg/m³)": CRIMSON_VOLC, "Aman WHO (<=15 µg/m³)": FOREST_MAIN},
                hover_data={"who_pct": ":.1f", "selisih_pm25": ":+.1f", "island": True},
                labels={"median_pm25": "Median PM2.5 (µg/m³)", "city": "", "who_pct": "Lewat WHO (%)", "selisih_pm25": f"Selisih vs {lbl_prev} (µg/m³)"}
            )
            fig_p1.update_traces(texttemplate="%{x:.1f} µg/m³", textposition="outside", textfont=dict(size=10.5), cliponaxis=False)
            fig_p1.add_vline(x=15, line_dash="dash", line_color=FOREST_DARK, line_width=1.5)
            fig_p1.update_xaxes(range=[0, float(sel_bar["median_pm25"].max()) * 1.28])
            st.plotly_chart(clean_plotly(fig_p1, height=410, show_legend=True, legend_y=1.06), use_container_width=True)

        with cp2:
            st.markdown('<div class="card-head">Kuadran Risiko: Median PM2.5 vs Frekuensi Lewat WHO</div>', unsafe_allow_html=True)
            st.markdown('<div class="card-sub">Kota di kuadran kanan atas memiliki konsentrasi tinggi sekaligus frekuensi pelampauan WHO tinggi.</div>', unsafe_allow_html=True)

            fig_quad = px.scatter(
                p1_curr, x="median_pm25", y="who_pct",
                color="island", size="median_pm25",
                color_discrete_map=ISLAND_COLORS,
                hover_name="city",
                hover_data={"max_pm25": ":.1f", "selisih_pm25": ":+.1f"},
                labels={
                    "median_pm25": "Median PM2.5 (µg/m³)",
                    "who_pct": "Hari Melewati WHO (%)",
                    "island": "Pulau",
                    "max_pm25": "Maksimum Harian (µg/m³)",
                    "selisih_pm25": f"Selisih vs {lbl_prev} (µg/m³)"
                }
            )
            # Label hanya kota-kota kunci agar tidak menumpuk di scatter plot
            key_cities = set(p1_curr.head(6)["city"]).union(set(p1_curr.tail(3)["city"])).union({"Palangka Raya", "Medan", "Makassar"})
            for _, row_k in p1_curr[p1_curr["city"].isin(key_cities)].iterrows():
                fig_quad.add_annotation(
                    x=row_k["median_pm25"], y=row_k["who_pct"],
                    text=row_k["city"], showarrow=False, yshift=11,
                    font=dict(size=10, color=FOREST_DARK)
                )
            fig_quad.add_vline(x=15, line_dash="dash", line_color=CRIMSON_VOLC, line_width=1.4)
            fig_quad.add_hline(y=50, line_dash="dot", line_color=SLATE_STONE, line_width=1.2)
            fig_quad.update_yaxes(range=[-5, 112])
            st.plotly_chart(clean_plotly(fig_quad, height=410, show_legend=True, legend_y=1.06), use_container_width=True)

    with tab_p2:
        # Bandingkan seluruh pulau pada periode aktif global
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
            who_pct=("exceeds_who_pm25", lambda x: x.mean() * 100)
        ).sort_values("median_pm25", ascending=True)
        p2_p = d_p2_p.groupby("island", as_index=False).agg(
            prev_pm25=("pm2_5_mean", "median"),
            prev_who=("exceeds_who_pm25", lambda x: x.mean() * 100)
        )
        p2_all = p2_c.merge(p2_p, on="island", how="left")

        p2_col1, p2_col2 = st.columns(2, gap="medium")
        with p2_col1:
            st.markdown('<div class="card-head">Median PM2.5 Antarpulau (µg/m³)</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="card-sub">Perbandingan lintas 7 wilayah pulau ({lbl_curr} vs {lbl_prev}).</div>', unsafe_allow_html=True)
            m1 = p2_all[["island", "prev_pm25", "median_pm25"]].rename(
                columns={"prev_pm25": lbl_prev, "median_pm25": lbl_curr}
            ).melt(id_vars="island", var_name="Periode", value_name="Median PM2.5 (µg/m³)")
            fig_p2_a = px.bar(
                m1, y="island", x="Median PM2.5 (µg/m³)", color="Periode", barmode="group", orientation="h",
                color_discrete_map={lbl_prev: SLATE_STONE, lbl_curr: CRIMSON_VOLC},
                labels={"island": ""}
            )
            fig_p2_a.update_traces(texttemplate="%{x:.1f} µg/m³", textposition="outside", textfont=dict(size=10), cliponaxis=False)
            fig_p2_a.add_vline(x=15, line_dash="dash", line_color=FOREST_DARK, line_width=1.4)
            fig_p2_a.update_xaxes(range=[0, float(m1["Median PM2.5 (µg/m³)"].max()) * 1.28])
            st.plotly_chart(clean_plotly(fig_p2_a, height=390, show_legend=True, legend_y=1.06), use_container_width=True)

        with p2_col2:
            st.markdown('<div class="card-head">Persentase Hari Melewati Batas WHO (%)</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="card-sub">Proporsi hari-kota di atas 15 µg/m³ ({lbl_curr} vs {lbl_prev}).</div>', unsafe_allow_html=True)
            m2 = p2_all[["island", "prev_who", "who_pct"]].rename(
                columns={"prev_who": lbl_prev, "who_pct": lbl_curr}
            ).melt(id_vars="island", var_name="Periode", value_name="Pelampauan WHO (%)")
            fig_p2_b = px.bar(
                m2, y="island", x="Pelampauan WHO (%)", color="Periode", barmode="group", orientation="h",
                color_discrete_map={lbl_prev: SLATE_STONE, lbl_curr: TEAL_DEEP},
                labels={"island": ""}
            )
            fig_p2_b.update_traces(texttemplate="%{x:.1f}%", textposition="outside", textfont=dict(size=10), cliponaxis=False)
            fig_p2_b.update_xaxes(range=[0, 118])
            st.plotly_chart(clean_plotly(fig_p2_b, height=390, show_legend=True, legend_y=1.06), use_container_width=True)

    with tab_duel:
        default_duel = [c for c in ["Jakarta", "Bandung", "Palangka Raya", "Sorong"] if c in p1_curr["city"].values]
        if len(default_duel) < 2:
            default_duel = p1_curr["city"].head(3).tolist()
        duel_cities = st.multiselect("Pilih 2 hingga 5 Kota untuk Dibandingkan Harian:", p1_curr["city"].tolist(), default=default_duel, max_selections=5)

        if duel_cities:
            duel_df = df_curr[df_curr["city"].isin(duel_cities)]
            fig_duel = px.line(
                duel_df, x="date", y="pm2_5_mean", color="city",
                color_discrete_sequence=[CRIMSON_VOLC, AMBER_EARTH, TEAL_DEEP, "#1D4ED8", FOREST_MAIN],
                labels={"date": "Tanggal", "pm2_5_mean": "PM2.5 Harian (µg/m³)", "city": "Kota"}
            )
            fig_duel.update_traces(line=dict(width=2.2), hovertemplate="<b>%{fullData.name}</b><br>Tanggal: %{x|%d %b %Y}<br>PM2.5: %{y:.1f} µg/m³<extra></extra>")
            fig_duel.add_hline(y=15, line_dash="dash", line_color=FOREST_DARK, line_width=1.4, annotation_text="WHO 15 µg/m³", annotation_position="top right")
            st.plotly_chart(clean_plotly(fig_duel, height=360, show_legend=True, legend_y=1.07), use_container_width=True)

            d_cols = st.columns(len(duel_cities), gap="medium")
            for idx, cname in enumerate(duel_cities):
                rc = p1_curr[p1_curr["city"] == cname].iloc[0]
                cls_d = "crimson" if rc["median_pm25"] > 35 else ("amber" if rc["median_pm25"] > 15 else "")
                with d_cols[idx]:
                    st.markdown(f"""
                    <div class="kpi-card {cls_d}">
                        <div class="kpi-label">{cname} ({rc['island']})</div>
                        <div class="kpi-value">{rc['median_pm25']:.1f} <span class="kpi-unit">µg/m³</span></div>
                        <div class="kpi-foot">
                            Lewat WHO: <strong>{rc['who_pct']:.1f}%</strong><br>
                            Puncak Harian: <strong>{rc['max_pm25']:.1f} µg/m³</strong>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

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
        st.dataframe(tbl.round(2), use_container_width=True, hide_index=True)
        st.download_button(
            "Unduh Tabel Ringkasan (CSV)",
            data=tbl.round(2).to_csv(index=False).encode("utf-8"),
            file_name=f"udara_kita_{year_curr}_vs_{year_prev}.csv",
            mime="text/csv"
        )

# ==============================================================================
# 11. BAGIAN 5: POLA BULANAN & DISTRIBUSI EDA (P3)
# ==============================================================================
section_header(
    "pola-bulanan", "P3 & EDA",
    "Pola Musiman Bulanan & Distribusi Data",
    "Identifikasi bulan puncak risiko per pulau serta perbandingan distribusi skewed"
)

with st.container(border=True):
    p3_top1, p3_top2 = st.columns([1.2, 1.8], gap="medium")
    with p3_top1:
        p3_mode = st.radio(
            "Cakupan Pola Bulanan",
            ["Semua Tahun (2022-2026)", f"Khusus Tahun {year_curr}", f"Bandingkan {year_curr} vs {year_prev} ({island_filter})"],
            horizontal=False
        )
    with p3_top2:
        hl_islands = st.multiselect(
            "Sorot Pulau (Garis Tebal Bold):",
            ISLANDS_AVAIL,
            default=["Java", "Sumatra", "Kalimantan"]
        )

    c_p3_left, c_p3_right = st.columns([1.25, 1.0], gap="medium")

    with c_p3_left:
        st.markdown('<div class="card-head">Kurva Median PM2.5 Bulanan (Januari - Desember)</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-sub">Pulau yang disorot tampil tebal (solid), pulau lain tampil tipis sebagai konteks.</div>', unsafe_allow_html=True)

        fig_p3 = go.Figure()
        if p3_mode.startswith("Bandingkan"):
            d_yc = base_df[base_df["year"] == year_curr].groupby("month", as_index=False)["pm2_5_mean"].median()
            d_yp = base_df[base_df["year"] == year_prev].groupby("month", as_index=False)["pm2_5_mean"].median()
            d_yc["Bulan"] = d_yc["month"].map(MONTH_SHORT)
            d_yp["Bulan"] = d_yp["month"].map(MONTH_SHORT)

            fig_p3.add_trace(go.Scatter(
                x=d_yp["Bulan"], y=d_yp["pm2_5_mean"], mode="lines+markers",
                name=f"Tahun {year_prev}", line=dict(color=SLATE_STONE, width=2.5, dash="dash"), marker=dict(size=7),
                hovertemplate=f"<b>{year_prev}</b><br>Bulan: %{{x}}<br>Median: %{{y:.1f}} µg/m³<extra></extra>"
            ))
            fig_p3.add_trace(go.Scatter(
                x=d_yc["Bulan"], y=d_yc["pm2_5_mean"], mode="lines+markers",
                name=f"Tahun {year_curr}", line=dict(color=FOREST_MAIN, width=3.6), marker=dict(size=8),
                hovertemplate=f"<b>{year_curr}</b><br>Bulan: %{{x}}<br>Median: %{{y:.1f}} µg/m³<extra></extra>"
            ))
        else:
            src_p3 = df if p3_mode.startswith("Semua") else df[df["year"] == year_curr]
            p3_agg = src_p3.groupby(["month", "island"], as_index=False)["pm2_5_mean"].median()
            p3_agg["Bulan"] = p3_agg["month"].map(MONTH_SHORT)
            for isl in ISLANDS_AVAIL:
                sub = p3_agg[p3_agg["island"] == isl].sort_values("month")
                is_hl = isl in hl_islands
                fig_p3.add_trace(go.Scatter(
                    x=sub["Bulan"], y=sub["pm2_5_mean"], mode="lines+markers",
                    name=isl,
                    line=dict(color=ISLAND_COLORS[isl], width=3.4 if is_hl else 1.4, dash="solid" if is_hl else "dot"),
                    marker=dict(size=7 if is_hl else 4),
                    opacity=1.0 if is_hl else 0.42,
                    hovertemplate=f"<b>{isl}</b><br>Bulan: %{{x}}<br>Median: %{{y:.1f}} µg/m³<extra></extra>"
                ))

        fig_p3.add_hline(y=15, line_dash="dash", line_color=FOREST_DARK, line_width=1.4, annotation_text="WHO 15 µg/m³", annotation_position="bottom right")
        fig_p3.update_xaxes(title="Bulan")
        fig_p3.update_yaxes(title="Median PM2.5 (µg/m³)")
        st.plotly_chart(clean_plotly(fig_p3, height=400, show_legend=True, legend_y=1.06), use_container_width=True)

    with c_p3_right:
        st.markdown('<div class="card-head">Matriks Heatmap Musiman: Bulan x Pulau</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-sub">Nilai pada sel menunjukkan median PM2.5 harian (µg/m³).</div>', unsafe_allow_html=True)

        heat_src = df if p3_mode.startswith("Semua") else df[df["year"] == year_curr]
        piv = heat_src.pivot_table(index="island", columns="month", values="pm2_5_mean", aggfunc="median")
        piv = piv.reindex(heat_src.groupby("island")["pm2_5_mean"].median().sort_values(ascending=False).index)
        piv.columns = [MONTH_SHORT[m] for m in piv.columns]

        fig_heat = px.imshow(
            piv.round(1), text_auto=".1f", aspect="auto",
            color_continuous_scale=["#DCFCE7", "#86EFAC", "#FDE047", "#FB923C", "#DC2626", "#7F1D1D"],
            labels=dict(x="Bulan", y="", color="PM2.5 (µg/m³)")
        )
        fig_heat.update_layout(
            height=400,
            margin=dict(l=10, r=10, t=16, b=40),
            coloraxis_colorbar=dict(title="µg/m³", thickness=10, len=0.85)
        )
        st.plotly_chart(fig_heat, use_container_width=True)

    st.markdown("""
    <div class="note-strip">
        <strong>Temuan Musiman (P3):</strong> Secara nasional polusi memuncak di September-Oktober (puncak Oktober). Namun Pulau Jawa menunjukkan pola ganda: konsentrasi sudah tinggi sejak April-Juni (puncak Juni sekitar 41,2 µg/m³) dan kembali melonjak pada Oktober.
    </div>
    """, unsafe_allow_html=True)

# Baris EDA Distribusi (2 kolom simetris)
c_eda1, c_eda2 = st.columns(2, gap="medium")
with c_eda1:
    with st.container(border=True):
        st.markdown(f'<div class="card-head">Distribusi PM2.5 Harian — {lbl_curr} (µg/m³)</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-sub">Distribusi menjulur ke kanan (right-skewed), sehingga median lebih representatif daripada rata-rata.</div>', unsafe_allow_html=True)

        df_hist = df_curr[df_curr["pm2_5_mean"] <= 200]
        fig_hist = px.histogram(
            df_hist, x="pm2_5_mean", nbins=40, color_discrete_sequence=[TEAL_DEEP],
            labels={"pm2_5_mean": "PM2.5 Harian (µg/m³, potongan <=200)", "count": "Jumlah Hari-Kota"}
        )
        med_v = df_curr["pm2_5_mean"].median()
        mean_v = df_curr["pm2_5_mean"].mean()
        fig_hist.add_vline(x=med_v, line_color=AMBER_EARTH, line_width=2.8, annotation_text=f"Median: {med_v:.1f} µg/m³", annotation_position="top right")
        fig_hist.add_vline(x=mean_v, line_color=CRIMSON_VOLC, line_dash="dash", line_width=2.2, annotation_text=f"Mean: {mean_v:.1f} µg/m³", annotation_position="bottom right")
        fig_hist.update_yaxes(title="Jumlah Observasi (hari-kota)")
        st.plotly_chart(clean_plotly(fig_hist, height=340, show_legend=False), use_container_width=True)

with c_eda2:
    with st.container(border=True):
        st.markdown(f'<div class="card-head">Sebaran PM2.5 per Pulau Skala Log — {lbl_curr}</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-sub">Jawa memiliki median tertinggi dan sebaran paling lebar; ekor panjang Kalimantan berasal dari episode ekstrem.</div>', unsafe_allow_html=True)

        isl_ord = df_curr.groupby("island")["pm2_5_mean"].median().sort_values(ascending=False).index.tolist()
        fig_box = px.box(
            df_curr, x="pm2_5_mean", y="island", log_x=True,
            color="island", color_discrete_map=ISLAND_COLORS,
            category_orders={"island": isl_ord},
            labels={"pm2_5_mean": "PM2.5 Harian (µg/m³, Skala Log)", "island": ""}
        )
        st.plotly_chart(clean_plotly(fig_box, height=340, show_legend=False), use_container_width=True)

# ==============================================================================
# 12. BAGIAN 6: EKSPLORASI EPISODE EKSTREM & KORELASI POLUTAN (P4, P6)
# ==============================================================================
section_header(
    "ekstrem-polutan", "P4 & P6",
    "Detektor Episode Ekstrem, Sensitivitas & Korelasi Polutan",
    "Eksplorasi seluruh kota dengan lonjakan ekstrem, bukan hanya Palangka Raya"
)

with st.container(border=True):
    ex1, ex2, ex3 = st.columns([1.3, 1.1, 1.4], gap="medium")
    with ex1:
        thresh_val = st.select_slider(
            "Ambang Batas Hari Ekstrem (µg/m³)",
            options=[50, 75, 100, 150, 250, 500],
            value=100
        )
    with ex2:
        ep_scope = st.radio(
            "Cakupan Deteksi Ekstrem",
            ["Seluruh Dataset (2022-2026)", f"Periode Aktif ({lbl_curr})"]
        )
    with ex3:
        st.markdown("<div style='height:22px;'></div>", unsafe_allow_html=True)
        exclude_pr = st.toggle(
            "Uji Sensitivitas: Keluarkan Episode Palangka Raya (Agt-Okt 2026)",
            value=False
        )

    df_ep_base = df.copy() if ep_scope.startswith("Seluruh") else df_curr.copy()
    is_pr_ep = (df_ep_base["city"] == "Palangka Raya") & (df_ep_base["date"] >= "2026-08-01") & (df_ep_base["date"] <= "2026-10-31")
    df_ep_sens = df_ep_base[~is_pr_ep] if exclude_pr else df_ep_base
    extreme_rows = df_ep_sens[df_ep_sens["pm2_5_mean"] > thresh_val]

    # 3 Kartu KPI Ekstrem Simetris
    ek1, ek2, ek3 = st.columns(3, gap="medium")
    with ek1:
        st.markdown(f"""
        <div class="kpi-card crimson">
            <div class="kpi-label">Total Hari Ekstrem (&gt;{thresh_val} µg/m³)</div>
            <div class="kpi-value">{len(extreme_rows):,} <span class="kpi-unit">hari-kota</span></div>
            <div class="kpi-foot">Tersebar pada <strong>{extreme_rows['city'].nunique()} kota</strong> di rentang terpilih</div>
        </div>
        """, unsafe_allow_html=True)
    with ek2:
        st.markdown(f"""
        <div class="kpi-card amber">
            <div class="kpi-label">Rata-rata vs Median (Sensitivitas)</div>
            <div class="kpi-value">{df_ep_sens['pm2_5_mean'].mean():.2f} <span class="kpi-unit">µg/m³ (Mean)</span></div>
            <div class="kpi-foot">Median: <strong>{df_ep_sens['pm2_5_mean'].median():.2f} µg/m³</strong> | Status Palangka Raya: {'Dikeluarkan' if exclude_pr else 'Termasuk'}</div>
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

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    ce1, ce2 = st.columns([1.0, 1.3], gap="medium")

    with ce1:
        st.markdown(f'<div class="card-head">Kota Paling Sering Melewati {thresh_val} µg/m³</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-sub">Menunjukkan frekuensi kejadian polusi akut (satuan: hari) per kota.</div>', unsafe_allow_html=True)
        if not extreme_rows.empty:
            ex_city = extreme_rows.groupby(["city", "island"], as_index=False).size().rename(columns={"size": "Jumlah Hari"})
            ex_city = ex_city.sort_values("Jumlah Hari", ascending=True).tail(10)
            fig_ex = px.bar(
                ex_city, x="Jumlah Hari", y="city", orientation="h",
                color="island", color_discrete_map=ISLAND_COLORS,
                labels={"Jumlah Hari": f"Frekuensi Hari > {thresh_val} µg/m³ (hari)", "city": "", "island": "Pulau"}
            )
            fig_ex.update_traces(texttemplate="%{x} hari", textposition="outside", textfont=dict(size=10), cliponaxis=False)
            fig_ex.update_xaxes(range=[0, float(ex_city["Jumlah Hari"].max()) * 1.28])
            st.plotly_chart(clean_plotly(fig_ex, height=390, show_legend=True, legend_y=1.06), use_container_width=True)
        else:
            st.info(f"Tidak ada observasi di atas {thresh_val} µg/m³ pada rentang ini.")

    with ce2:
        st.markdown('<div class="card-head">Eksplorasi Timeline Harian Episode Polusi (µg/m³)</div>', unsafe_allow_html=True)
        tl_c1, tl_c2 = st.columns([2.2, 1.0])
        with tl_c1:
            ep_cities_sel = st.multiselect(
                "Pilih Kota pada Timeline:",
                CITIES_AVAIL,
                default=["Palangka Raya", "Jakarta", "Bandung", "Pontianak"],
                label_visibility="collapsed"
            )
        with tl_c2:
            use_log_y = st.checkbox("Skala Logaritmik", value=True)

        df_tl = df_ep_sens[df_ep_sens["city"].isin(ep_cities_sel)]
        if ep_scope.startswith("Seluruh"):
            df_tl = df_tl[df_tl["year"] == year_curr]

        if not df_tl.empty:
            fig_tl = px.line(
                df_tl, x="date", y="pm2_5_mean", color="city", log_y=use_log_y,
                color_discrete_sequence=[CRIMSON_VOLC, FOREST_MAIN, AMBER_EARTH, "#1D4ED8", TEAL_DEEP],
                labels={"date": "Tanggal", "pm2_5_mean": "PM2.5 Harian (µg/m³)", "city": "Kota"}
            )
            fig_tl.update_traces(line=dict(width=2.2), hovertemplate="<b>%{fullData.name}</b><br>%{x|%d %b %Y}<br>PM2.5: %{y:.1f} µg/m³<extra></extra>")
            fig_tl.add_hline(y=15, line_dash="dash", line_color=FOREST_DARK, line_width=1.4, annotation_text="WHO 15 µg/m³", annotation_position="bottom right")
            st.plotly_chart(clean_plotly(fig_tl, height=345, show_legend=True, legend_y=1.08), use_container_width=True)

    with st.expander(f"Lihat Top 15 Rekor Hari PM2.5 Tertinggi ({ep_scope})"):
        top15 = df_ep_sens.nlargest(15, "pm2_5_mean")[["date", "city", "island", "pm2_5_mean", "pm2_5_max", "us_aqi_mean"]].copy()
        top15["date"] = top15["date"].dt.strftime("%d %b %Y")
        top15.columns = ["Tanggal", "Kota", "Pulau", "PM2.5 Harian (µg/m³)", "PM2.5 Puncak Jam (µg/m³)", "US AQI (poin)"]
        st.dataframe(top15.round(1), use_container_width=True, hide_index=True)

# Korelasi Antarpolutan + Interpretasi Polutan
c_pol1, c_pol2 = st.columns([1.25, 1.0], gap="medium")
with c_pol1:
    with st.container(border=True):
        st.markdown('<div class="card-head">Matriks Korelasi Antarpolutan (Data Per Jam — 1,16 Juta Obs.)</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-sub">Koefisien korelasi Pearson (r) antar-parameter kualitas udara pada data per jam.</div>', unsafe_allow_html=True)

        cols_corr = ["PM2.5", "PM10", "CO", "NO2", "SO2", "Ozone", "Dust", "UV Index"]
        corr_matrix = np.array([
            [ 1.00,  0.99,  0.62,  0.57,  0.55,  0.15, -0.01, -0.10],
            [ 0.99,  1.00,  0.62,  0.60,  0.56,  0.17,  0.00, -0.11],
            [ 0.62,  0.62,  1.00,  0.61,  0.42,  0.05, -0.02, -0.16],
            [ 0.57,  0.60,  0.61,  1.00,  0.63, -0.14, -0.03, -0.22],
            [ 0.55,  0.56,  0.42,  0.63,  1.00,  0.26, -0.03, -0.01],
            [ 0.15,  0.17,  0.05, -0.14,  0.26,  1.00,  0.02,  0.38],
            [-0.01,  0.00, -0.02, -0.03, -0.03,  0.02,  1.00,  0.04],
            [-0.10, -0.11, -0.16, -0.22, -0.01,  0.38,  0.04,  1.00],
        ])
        fig_corr = px.imshow(
            corr_matrix, x=cols_corr, y=cols_corr, text_auto=".2f",
            color_continuous_scale=["#14532D", "#86EFAC", "#FEF9C3", "#FB923C", "#B91C1C"],
            zmin=-0.25, zmax=1.0,
            labels=dict(color="Korelasi (r)")
        )
        fig_corr.update_layout(height=380, margin=dict(l=10, r=10, t=12, b=16), coloraxis_colorbar=dict(thickness=10, len=0.85))
        st.plotly_chart(fig_corr, use_container_width=True)

with c_pol2:
    with st.container(border=True):
        st.markdown('<div class="card-head">Interpretasi Pola Polutan & Keterbatasan Data</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-sub">Ringkasan analitis hasil korelasi dan batasan interpretasi model.</div>', unsafe_allow_html=True)
        st.markdown("""
        <div class="note-strip" style="margin-top:4px; border-left-color:#B91C1C;">
            <strong>1. PM2.5 dan PM10 Bergerak Identik (r = 0,99)</strong><br>
            Korelasi nyaris sempurna menunjukkan peningkatan PM2.5 hampir selalu disertai lonjakan PM10, sehingga PM10 tidak diperlukan sebagai prediktor independen.
        </div>
        <div class="note-strip" style="border-left-color:#D97706;">
            <strong>2. Indikasi Sumber Emisi Pembakaran (r = 0,42 - 0,63)</strong><br>
            Korelasi positif moderat antara partikel (PM2.5/PM10) dengan gas buang CO, NO2, dan SO2 mengindikasikan kesamaan sumber emisi seperti transportasi dan pembakaran bahan bakar.
        </div>
        <div class="note-strip" style="border-left-color:#0F766E;">
            <strong>3. Debu, Ozon, dan UV Bersifat Independen</strong><br>
            Nilai korelasi mendekati nol atau negatif (r = -0,22 hingga 0,17) menunjukkan variasi debu mineral, ozon permukaan, dan indeks UV tidak mengikuti pola utama PM2.5.
        </div>
        <div class="note-strip" style="border-left-color:#64748B;">
            <strong>4. Batasan Data Model</strong><br>
            Data berasal dari estimasi model CAMS via Open-Meteo, bukan sensor stasiun tanah langsung. Gunakan untuk memetakan pola wilayah dan waktu, bukan paparan individu.
        </div>
        """, unsafe_allow_html=True)

# ==============================================================================
# 13. BAGIAN 7: PRIORITAS KEBIJAKAN & AKSI BERSAMA (SIMETRIS, NO EMOJI)
# ==============================================================================
section_header(
    "rekomendasi", "AKSI",
    "Prioritas Pengendalian Polusi & Langkah Masyarakat",
    "Rekomendasi kebijakan berbasis wilayah-musim serta mitigasi praktis harian"
)

r1, r2, r3 = st.columns(3, gap="medium")
with r1:
    st.markdown(f"""
    <div class="equal-card" style="border-top-color:{CRIMSON_VOLC};">
        <h4>01. Intervensi Prioritas Pulau Jawa</h4>
        <p>Sumber daya pengendalian emisi tidak perlu dibagi rata. Fokuskan pengawasan transportasi dan industri di Jakarta, Bandung, Serang, dan Surabaya terutama pada jendela risiko April-Juni dan Oktober.</p>
    </div>
    """, unsafe_allow_html=True)
with r2:
    st.markdown(f"""
    <div class="equal-card" style="border-top-color:{AMBER_EARTH};">
        <h4>02. Peringatan Dini Karhutla Musiman</h4>
        <p>Untuk Kalimantan dan Sumatra, aktifkan protokol tanggap darurat kualitas udara sebelum Agustus-Oktober guna memitigasi lonjakan akut ekstrem seperti episode Palangka Raya (&gt;1.000 µg/m³).</p>
    </div>
    """, unsafe_allow_html=True)
with r3:
    st.markdown(f"""
    <div class="equal-card" style="border-top-color:{TEAL_DEEP};">
        <h4>03. Integrasi Stasiun Pemantau Tanah</h4>
        <p>Padukan pemetaan luas berbasis model CAMS dengan validasi sensor stasiun tanah lokal di kota-kota berisiko tinggi agar peringatan paparan masyarakat menjadi lebih akurat.</p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

a1, a2, a3, a4 = st.columns(4, gap="medium")
actions = [
    ("Kurangi Kendaraan Pribadi", "Gunakan transportasi umum, sepeda, atau berjalan kaki untuk menekan emisi CO, NO2, dan PM2.5 harian."),
    ("Perbanyak Vegetasi & Ruang Hijau", "Menanam pohon dan tanaman penyaring debu di sekitar lingkungan membantu menangkap partikel halus."),
    ("Hentikan Pembakaran Sampah", "Pembakaran sampah terbuka secara langsung memicu lonjakan konsentrasi PM2.5 di tingkat lingkungan warga."),
    ("Atur Jadwal Aktivitas Luar Ruang", "Pantau konsentrasi PM2.5 sebelum berolahraga luar ruang dan gunakan masker N95/KF94 saat melewati 35 µg/m³.")
]
for col, (ttl, desc) in zip([a1, a2, a3, a4], actions):
    with col:
        st.markdown(f"""
        <div class="equal-card" style="border-top-color:{FOREST_MAIN}; height:150px;">
            <h4>{ttl}</h4>
            <p>{desc}</p>
        </div>
        """, unsafe_allow_html=True)
