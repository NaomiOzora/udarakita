import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# ==============================================================================
# 1. KONFIGURASI HALAMAN & TEMA BOLD NATURE
# ==============================================================================
st.set_page_config(
    page_title="Udara Kita — Analisis Risiko PM2.5 Indonesia",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Palet Warna Alam yang Bold, Kontras Tinggi & Konsisten
FOREST_DARK   = "#0F2F28"   # Deep Pine (Sidebar & Header)
FOREST_MAIN   = "#15803D"   # Bold Emerald (Periode Utama / Positif)
TEAL_DEEP     = "#0F766E"   # Deep Peat Teal
AMBER_EARTH   = "#D97706"   # Ochre / Sedang
CRIMSON_VOLC  = "#B91C1C"   # Volcanic Red / Bahaya / Highlight Risiko
SLATE_STONE   = "#64748B"   # Muted Stone (Periode Pembanding)
BG_SOFT       = "#F3F7F4"   # Soft Sage Canvas

ISLAND_COLORS = {
    "Java": "#B91C1C",                  # Volcanic Crimson (Episentrum Risiko)
    "Sumatra": "#D97706",               # Earth Amber
    "Kalimantan": "#0F766E",            # Deep Peat Teal
    "Sulawesi": "#1D4ED8",              # Deep Ocean Blue
    "Bali & Nusa Tenggara": "#65A30D",  # Savanna Olive
    "Papua": "#15803D",                 # Rainforest Canopy
    "Maluku": "#0284C7",                # Archipelago Cyan
}

AQI_ORDER = [
    "Good (0–50)",
    "Moderate (51–100)",
    "Unhealthy for Sensitive (101–150)",
    "Unhealthy (151–200)",
    "Very Unhealthy (201–300)",
    "Hazardous (>300)",
]

AQI_COLORS = {
    "Good (0–50)": "#15803D",
    "Moderate (51–100)": "#D97706",
    "Unhealthy for Sensitive (101–150)": "#EA580C",
    "Unhealthy (151–200)": "#B91C1C",
    "Very Unhealthy (201–300)": "#7E22CE",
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

# Custom CSS: Sidebar Ramping, Grid Simetris, Kartu Sejajar, Typography Tegas
st.markdown(f"""
<style>
    /* Canvas Utama */
    .stApp {{
        background-color: {BG_SOFT};
        color: #0F2922;
    }}
    .block-container {{
        padding-top: 1.5rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1380px;
    }}

    /* Sidebar Ramping & Bold Forest */
    section[data-testid="stSidebar"] {{
        width: 245px !important;
        min-width: 245px !important;
        max-width: 255px !important;
        background-color: {FOREST_DARK} !important;
        border-right: 1px solid #1E4D42;
    }}
    section[data-testid="stSidebar"] * {{
        color: #E6F4EE !important;
    }}
    section[data-testid="stSidebar"] .stRadio > div {{
        gap: 6px;
    }}
    section[data-testid="stSidebar"] .stRadio label {{
        background-color: rgba(255, 255, 255, 0.05);
        padding: 10px 12px !important;
        border-radius: 10px;
        border: 1px solid rgba(255, 255, 255, 0.08);
        transition: all 0.2s ease;
        cursor: pointer;
    }}
    section[data-testid="stSidebar"] .stRadio label:hover {{
        background-color: rgba(21, 128, 61, 0.35);
        border-color: #22C55E;
    }}

    /* Heading */
    h1, h2, h3, h4 {{
        color: {FOREST_DARK} !important;
        font-weight: 800 !important;
        letter-spacing: -0.01em;
    }}

    /* Banner Hero */
    .hero-banner {{
        background: linear-gradient(125deg, #0F2F28 0%, #14532D 60%, #0F766E 100%);
        color: #FFFFFF;
        padding: 22px 28px;
        border-radius: 16px;
        margin-bottom: 18px;
        box-shadow: 0 8px 24px rgba(15, 47, 40, 0.14);
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 12px;
    }}
    .hero-banner h1 {{
        color: #FFFFFF !important;
        font-size: 1.75rem !important;
        margin: 0 0 4px 0 !important;
    }}
    .hero-banner p {{
        color: #D1FAE5;
        margin: 0;
        font-size: 0.94rem;
    }}
    .hero-pill {{
        background: rgba(255, 255, 255, 0.14);
        border: 1px solid rgba(255, 255, 255, 0.28);
        padding: 10px 16px;
        border-radius: 12px;
        text-align: right;
        font-size: 0.85rem;
        color: #ECFDF5;
    }}

    /* Active Filter Strip */
    .filter-strip {{
        background-color: #E6F4EE;
        border: 1px solid #A7D7C5;
        border-left: 5px solid {FOREST_MAIN};
        padding: 10px 16px;
        border-radius: 10px;
        margin-bottom: 18px;
        font-size: 0.88rem;
        color: #0F2F28;
        display: flex;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 8px;
    }}

    /* Kartu KPI Simetris & Sejajar */
    .kpi-card {{
        background-color: #FFFFFF;
        border-radius: 14px;
        padding: 18px 20px;
        border: 1px solid #CBE0D5;
        border-top: 4px solid {FOREST_MAIN};
        box-shadow: 0 4px 12px rgba(15, 47, 40, 0.05);
        min-height: 158px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        margin-bottom: 12px;
    }}
    .kpi-card.danger {{
        border-top-color: {CRIMSON_VOLC};
    }}
    .kpi-card.amber {{
        border-top-color: {AMBER_EARTH};
    }}
    .kpi-card.teal {{
        border-top-color: {TEAL_DEEP};
    }}
    .kpi-label {{
        font-size: 0.82rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: #476B61;
        margin-bottom: 6px;
    }}
    .kpi-main {{
        font-size: 1.72rem;
        font-weight: 800;
        color: #0F2F28;
        line-height: 1.15;
        margin-bottom: 6px;
    }}
    .kpi-unit {{
        font-size: 0.95rem;
        font-weight: 600;
        color: #476B61;
    }}
    .kpi-delta-bad {{
        display: inline-block;
        background: #FEE2E2;
        color: #991B1B;
        padding: 3px 9px;
        border-radius: 8px;
        font-size: 0.78rem;
        font-weight: 700;
    }}
    .kpi-delta-good {{
        display: inline-block;
        background: #DCFCE7;
        color: #166534;
        padding: 3px 9px;
        border-radius: 8px;
        font-size: 0.78rem;
        font-weight: 700;
    }}
    .kpi-delta-neutral {{
        display: inline-block;
        background: #E2E8F0;
        color: #334155;
        padding: 3px 9px;
        border-radius: 8px;
        font-size: 0.78rem;
        font-weight: 700;
    }}
    .kpi-foot {{
        font-size: 0.8rem;
        color: #5C7C73;
        margin-top: 8px;
        line-height: 1.35;
    }}

    /* Insight Box */
    .insight-box {{
        background-color: #FFFFFF;
        border: 1px solid #CBE0D5;
        border-left: 5px solid {TEAL_DEEP};
        padding: 14px 18px;
        border-radius: 10px;
        font-size: 0.9rem;
        color: #1B3A34;
        margin-top: 8px;
        margin-bottom: 16px;
        line-height: 1.5;
    }}
    .warn-box {{
        background-color: #FFFBEB;
        border: 1px solid #FDE68A;
        border-left: 5px solid {AMBER_EARTH};
        padding: 12px 16px;
        border-radius: 10px;
        font-size: 0.86rem;
        color: #78350F;
        margin-bottom: 16px;
    }}

    /* Action / Info Cards Simetris */
    .equal-card {{
        background-color: #FFFFFF;
        border: 1px solid #CBE0D5;
        border-radius: 14px;
        padding: 18px 20px;
        min-height: 185px;
        display: flex;
        flex-direction: column;
        justify-content: flex-start;
        box-shadow: 0 3px 10px rgba(15, 47, 40, 0.04);
        margin-bottom: 12px;
    }}
    .equal-card h4 {{
        margin: 0 0 8px 0 !important;
        font-size: 1.02rem !important;
    }}
    .equal-card p {{
        font-size: 0.88rem;
        color: #3F5E55;
        line-height: 1.5;
        margin: 0;
    }}

    /* Filter Container di Beranda */
    .filter-panel-title {{
        font-size: 0.95rem;
        font-weight: 800;
        color: {FOREST_DARK};
        margin-bottom: 6px;
    }}
</style>
""", unsafe_allow_html=True)

# ==============================================================================
# 2. LOAD DATA & PREPROCESSING (CACHED)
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
            return "Good (0–50)"
        elif val <= 100:
            return "Moderate (51–100)"
        elif val <= 150:
            return "Unhealthy for Sensitive (101–150)"
        elif val <= 200:
            return "Unhealthy (151–200)"
        elif val <= 300:
            return "Very Unhealthy (201–300)"
        else:
            return "Hazardous (>300)"

    df["aqi_category"] = df["us_aqi_mean"].apply(aqi_cat)

    coords = cities[["city", "latitude", "longitude"]].drop_duplicates(subset=["city"])
    df = df.merge(coords, on="city", how="left")
    return df

try:
    df = load_data()
except FileNotFoundError:
    st.error("File dataset tidak ditemukan! Pastikan `data/idn_air_quality_daily.csv` dan `data/cities.csv` tersedia.")
    st.stop()

YEARS_AVAIL = sorted(df["year"].unique().tolist())
ISLANDS_AVAIL = sorted(df["island"].unique().tolist())
CITIES_AVAIL = sorted(df["city"].unique().tolist())

# ==============================================================================
# 3. GLOBAL SESSION STATE (FILTER DI BERANDA -> NGEFEK KE SEMUA HALAMAN)
# ==============================================================================
if "cmp_mode" not in st.session_state:
    st.session_state.cmp_mode = "Tahun vs Tahun (YoY)"
if "year_curr" not in st.session_state:
    st.session_state.year_curr = 2026 if 2026 in YEARS_AVAIL else YEARS_AVAIL[-1]
if "year_prev" not in st.session_state:
    st.session_state.year_prev = 2025 if 2025 in YEARS_AVAIL else YEARS_AVAIL[0]
if "month_sel" not in st.session_state:
    # Default bulan terbaru yang ada di year_curr (mis. November)
    st.session_state.month_sel = int(df[df["year"] == st.session_state.year_curr]["month"].max())
if "same_months" not in st.session_state:
    st.session_state.same_months = True
if "island_filter" not in st.session_state:
    st.session_state.island_filter = "Semua Pulau"


def get_filtered_periods(dataframe):
    """Mengembalikan (df_curr, df_prev, label_curr, label_prev, note_text) berdasarkan Global Filter."""
    base = dataframe.copy()
    if st.session_state.island_filter != "Semua Pulau":
        base = base[base["island"] == st.session_state.island_filter]

    yc = st.session_state.year_curr
    yp = st.session_state.year_prev

    if st.session_state.cmp_mode == "Bulan vs Bulan (Antar-Tahun)":
        m = st.session_state.month_sel
        m_name = MONTH_NAMES[m]
        d_curr = base[(base["year"] == yc) & (base["month"] == m)]
        d_prev = base[(base["year"] == yp) & (base["month"] == m)]
        lbl_curr = f"{m_name} {yc}"
        lbl_prev = f"{m_name} {yp}"
        note = f"Perbandingan bulan spesifik: **{lbl_curr}** vs **{lbl_prev}** | Wilayah: **{st.session_state.island_filter}**"
    else:
        d_curr = base[base["year"] == yc]
        d_prev = base[base["year"] == yp]
        if st.session_state.same_months:
            common_m = sorted(list(set(d_curr["month"].unique()).intersection(set(d_prev["month"].unique()))))
            d_curr = d_curr[d_curr["month"].isin(common_m)]
            d_prev = d_prev[d_prev["month"].isin(common_m)]
            if common_m:
                m_range = f"{MONTH_SHORT[common_m[0]]}–{MONTH_SHORT[common_m[-1]]}"
            else:
                m_range = "Tidak ada irisan bulan"
            lbl_curr = f"{yc} ({m_range})"
            lbl_prev = f"{yp} ({m_range})"
            note = f"Perbandingan tahunan setara (*Apple-to-Apple* {len(common_m)} bulan: {m_range}): **{yc}** vs **{yp}** | Wilayah: **{st.session_state.island_filter}**"
        else:
            lbl_curr = f"Tahun {yc}"
            lbl_prev = f"Tahun {yp}"
            note = f"Perbandingan seluruh data tersedia: **{lbl_curr}** vs **{lbl_prev}** (2022 & 2026 parsial) | Wilayah: **{st.session_state.island_filter}**"

    return d_curr, d_prev, lbl_curr, lbl_prev, note


def fmt_val(val, unit="µg/m³", decimals=1):
    if pd.isna(val):
        return "N/A"
    return f"{val:.{decimals}f} {unit}".strip()


def format_delta_badge(curr_val, prev_val, unit="µg/m³", higher_is_worse=True):
    """Membuat badge delta HTML dengan satuan yang jelas."""
    if pd.isna(curr_val) or pd.isna(prev_val):
        return '<span class="kpi-delta-neutral">Data pembanding tidak tersedia</span>'
    diff = curr_val - prev_val
    pct = (diff / prev_val * 100) if prev_val != 0 else 0.0
    sign = "+" if diff > 0 else ""
    if abs(diff) < 0.05:
        cls = "kpi-delta-neutral"
        arrow = "→"
    elif (diff > 0 and higher_is_worse) or (diff < 0 and not higher_is_worse):
        cls = "kpi-delta-bad"
        arrow = "▲" if diff > 0 else "▼"
    else:
        cls = "kpi-delta-good"
        arrow = "▼" if diff < 0 else "▲"
    return f'<span class="{cls}">{arrow} {sign}{diff:.1f} {unit} ({sign}{pct:.1f}%)</span>'


def style_plotly(fig, height=400, legend_top=True):
    """Standar styling Plotly agar bersih, bold, font terbaca jelas, dan tidak kepotong."""
    legend_cfg = dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0) if legend_top else dict()
    fig.update_layout(
        height=height,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(family="sans-serif", size=12, color="#0F2922"),
        margin=dict(l=20, r=20, t=55, b=35),
        legend=legend_cfg,
        hoverlabel=dict(bgcolor="#0F2F28", font_size=12, font_color="#FFFFFF"),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#E6EFEA", linecolor="#CBE0D5", zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor="#E6EFEA", linecolor="#CBE0D5", zeroline=False)
    return fig


def render_active_filter_strip(note_text, lbl_curr, lbl_prev, n_curr, n_prev):
    st.markdown(f"""
    <div class="filter-strip">
        <div>🌿 <strong>Filter Aktif (dari Beranda):</strong> {note_text}</div>
        <div><strong>{lbl_curr}:</strong> {n_curr:,} hari-kota &nbsp;|&nbsp; <strong>{lbl_prev}:</strong> {n_prev:,} hari-kota</div>
    </div>
    """, unsafe_allow_html=True)


# ==============================================================================
# 4. SIDEBAR NAVIGASI RAMPING
# ==============================================================================
with st.sidebar:
    st.markdown("### 🌿 Udara Kita")
    st.caption("Dashboard Kualitas Udara PM2.5 Indonesia")
    st.markdown("---")

    menu = st.radio(
        "Navigasi",
        [
            "🏠 Beranda & Filter Global",
            "🗺️ Jelajahi Data (P1, P2, P5)",
            "📈 Pola Bulanan & EDA (P3)",
            "🔥 Episode Ekstrem & Polutan (P4, P6)",
            "💚 Kenali Risiko & Aksi"
        ],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("**📌 Ringkasan Filter Aktif**")
    st.caption(
        f"• Mode: **{st.session_state.cmp_mode}**\n\n"
        f"• Utama: **{st.session_state.year_curr}**"
        + (f" ({MONTH_NAMES[st.session_state.month_sel]})" if st.session_state.cmp_mode == "Bulan vs Bulan (Antar-Tahun)" else "")
        + f"\n\n• Pembanding: **{st.session_state.year_prev}**"
        + (f" ({MONTH_NAMES[st.session_state.month_sel]})" if st.session_state.cmp_mode == "Bulan vs Bulan (Antar-Tahun)" else "")
        + f"\n\n• Wilayah: **{st.session_state.island_filter}**"
    )
    st.markdown("---")
    st.caption(
        f"**Sumber Data:** CAMS / Open-Meteo (Kaggle)\n\n"
        f"**Cakupan:** 31 Kota ({df['date'].min().strftime('%b %Y')}–{df['date'].max().strftime('%b %Y')})\n\n"
        f"**Tim:** Your Answer — UNSIKA"
    )

# Hitung data terfilter global (dipakai semua halaman)
df_curr, df_prev, lbl_curr, lbl_prev, filter_note = get_filtered_periods(df)

# ==============================================================================
# HALAMAN 1: BERANDA & FILTER PERBANDINGAN GLOBAL
# ==============================================================================
if menu == "🏠 Beranda & Filter Global":
    st.markdown(f"""
    <div class="hero-banner">
        <div>
            <h1>🌿 Udara Kita — Monitor PM2.5 Indonesia</h1>
            <p>Analisis visual risiko PM2.5 harian di 31 kota Indonesia untuk peringatan dini & prioritas pengendalian polusi.</p>
        </div>
        <div class="hero-pill">
            <div>📅 Rentang Dataset</div>
            <strong>{df['date'].min().strftime('%d %b %Y')} – {df['date'].max().strftime('%d %b %Y')}</strong>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # --- PANEL FILTER PERBANDINGAN GLOBAL (NGEFEK KE SEMUA HALAMAN) ---
    with st.container(border=True):
        st.markdown('<div class="filter-panel-title">🎛️ Pengaturan Perbandingan Global (Otomatis Diterapkan ke Seluruh Halaman)</div>', unsafe_allow_html=True)

        fc1, fc2, fc3, fc4 = st.columns([1.4, 1, 1, 1.3])
        with fc1:
            st.session_state.cmp_mode = st.radio(
                "Mode Perbandingan:",
                ["Tahun vs Tahun (YoY)", "Bulan vs Bulan (Antar-Tahun)"],
                index=0 if st.session_state.cmp_mode == "Tahun vs Tahun (YoY)" else 1,
                horizontal=True
            )
        with fc2:
            st.session_state.year_curr = st.selectbox(
                "Tahun Utama (B):",
                YEARS_AVAIL,
                index=YEARS_AVAIL.index(st.session_state.year_curr)
            )
        with fc3:
            st.session_state.year_prev = st.selectbox(
                "Tahun Pembanding (A):",
                YEARS_AVAIL,
                index=YEARS_AVAIL.index(st.session_state.year_prev)
            )
        with fc4:
            island_opts = ["Semua Pulau"] + ISLANDS_AVAIL
            st.session_state.island_filter = st.selectbox(
                "Filter Wilayah (Pulau):",
                island_opts,
                index=island_opts.index(st.session_state.island_filter)
            )

        sub_c1, sub_c2 = st.columns([1.5, 2.5])
        if st.session_state.cmp_mode == "Bulan vs Bulan (Antar-Tahun)":
            with sub_c1:
                st.session_state.month_sel = st.selectbox(
                    "Pilih Bulan Spesifik yang Dibandingkan:",
                    list(MONTH_NAMES.keys()),
                    format_func=lambda m: MONTH_NAMES[m],
                    index=list(MONTH_NAMES.keys()).index(st.session_state.month_sel)
                )
            with sub_c2:
                st.caption("💡 Contoh: Pilih **2026** vs **2025** dengan bulan **November** untuk melihat perbandingan *November 2026 vs November 2025* di seluruh halaman.")
        else:
            with sub_c1:
                st.session_state.same_months = st.checkbox(
                    "Samakan rentang bulan (Apple-to-Apple)",
                    value=st.session_state.same_months,
                    help="Tahun 2022 (mulai Agt) & 2026 (sampai Nov) parsial. Centang agar bulan yang dibandingkan identik."
                )
            with sub_c2:
                st.caption("⚠️ Tahun **2022** (Agt–Des) & **2026** (Jan–Nov) bersifat parsial. Mode *Apple-to-Apple* menjaga perbandingan tetap adil.")

    # Refresh hasil filter setelah interaksi widget di Beranda
    df_curr, df_prev, lbl_curr, lbl_prev, filter_note = get_filtered_periods(df)
    render_active_filter_strip(filter_note, lbl_curr, lbl_prev, len(df_curr), len(df_prev))

    if df_curr.empty:
        st.warning(f"Tidak ada data untuk periode **{lbl_curr}** pada wilayah **{st.session_state.island_filter}**. Silakan pilih bulan atau tahun lain (misal: 2022 hanya memiliki data Agustus–Desember, dan 2026 Januari–November).")
        st.stop()

    # --- 4 KARTU KPI SIMETRIS & SEJAJAR DENGAN SATUAN LENGKAP ---
    med_curr = df_curr["pm2_5_mean"].median()
    med_prev = df_prev["pm2_5_mean"].median() if not df_prev.empty else np.nan

    who_curr = df_curr["exceeds_who_pm25"].mean() * 100
    who_prev = df_prev["exceeds_who_pm25"].mean() * 100 if not df_prev.empty else np.nan

    city_med_curr = df_curr.groupby("city")["pm2_5_mean"].median().sort_values()
    best_city, best_val = city_med_curr.index[0], city_med_curr.iloc[0]
    worst_city, worst_val = city_med_curr.index[-1], city_med_curr.iloc[-1]

    best_prev = df_prev[df_prev["city"] == best_city]["pm2_5_mean"].median() if not df_prev.empty else np.nan
    worst_prev = df_prev[df_prev["city"] == worst_city]["pm2_5_mean"].median() if not df_prev.empty else np.nan

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        card_cls = "danger" if med_curr > 35 else ("amber" if med_curr > 15 else "")
        st.markdown(f"""
        <div class="kpi-card {card_cls}">
            <div class="kpi-label">Median PM2.5 ({lbl_curr})</div>
            <div class="kpi-main">{med_curr:.1f} <span class="kpi-unit">µg/m³</span></div>
            <div>{format_delta_badge(med_curr, med_prev, "µg/m³")}</div>
            <div class="kpi-foot">vs {lbl_prev}: <strong>{fmt_val(med_prev, "µg/m³")}</strong> (Ambang WHO: 15 µg/m³)</div>
        </div>
        """, unsafe_allow_html=True)
    with k2:
        st.markdown(f"""
        <div class="kpi-card amber">
            <div class="kpi-label">Pelampauan WHO ({lbl_curr})</div>
            <div class="kpi-main">{who_curr:.1f} <span class="kpi-unit">% hari-kota</span></div>
            <div>{format_delta_badge(who_curr, who_prev, "pp")}</div>
            <div class="kpi-foot">vs {lbl_prev}: <strong>{fmt_val(who_prev, "%")}</strong> hari melewati batas 15 µg/m³</div>
        </div>
        """, unsafe_allow_html=True)
    with k3:
        st.markdown(f"""
        <div class="kpi-card teal">
            <div class="kpi-label">Kota Terbersih ({lbl_curr})</div>
            <div class="kpi-main" style="color:{FOREST_MAIN};">{best_city}</div>
            <div>{format_delta_badge(best_val, best_prev, "µg/m³")}</div>
            <div class="kpi-foot">Median: <strong>{best_val:.1f} µg/m³</strong> (vs {lbl_prev}: {fmt_val(best_prev, "µg/m³")})</div>
        </div>
        """, unsafe_allow_html=True)
    with k4:
        st.markdown(f"""
        <div class="kpi-card danger">
            <div class="kpi-label">Kota Paling Tercemar ({lbl_curr})</div>
            <div class="kpi-main" style="color:{CRIMSON_VOLC};">{worst_city}</div>
            <div>{format_delta_badge(worst_val, worst_prev, "µg/m³")}</div>
            <div class="kpi-foot">Median: <strong>{worst_val:.1f} µg/m³</strong> (vs {lbl_prev}: {fmt_val(worst_prev, "µg/m³")})</div>
        </div>
        """, unsafe_allow_html=True)

    # --- PETA FULL-WIDTH (TIDAK KEPOTONG!) ---
    st.subheader(f"🗺️ Peta Sebaran Risiko PM2.5 — {lbl_curr} ({st.session_state.island_filter})")
    map_metric = st.radio(
        "Metrik warna & ukuran titik peta:",
        ["Median PM2.5 (µg/m³)", "% Hari Melewati Batas WHO (%)"],
        horizontal=True
    )

    map_df = df_curr.groupby(["city", "island", "latitude", "longitude"], as_index=False).agg(
        median_pm25=("pm2_5_mean", "median"),
        who_pct=("exceeds_who_pm25", lambda x: x.mean() * 100),
        max_pm25=("pm2_5_mean", "max")
    )
    if not df_prev.empty:
        prev_city = df_prev.groupby("city", as_index=False)["pm2_5_mean"].median().rename(columns={"pm2_5_mean": "prev_pm25"})
        map_df = map_df.merge(prev_city, on="city", how="left")
        map_df["delta_pm25"] = map_df["median_pm25"] - map_df["prev_pm25"]
    else:
        map_df["delta_pm25"] = np.nan

    col_m = "median_pm25" if "Median" in map_metric else "who_pct"
    unit_m = "µg/m³" if "Median" in map_metric else "%"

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
        size_max=30,
        zoom=3.9,
        center={"lat": -2.3, "lon": 117.8},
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
        height=460,
        margin=dict(l=0, r=0, t=10, b=0),
        coloraxis_colorbar=dict(
            title=map_metric,
            thickness=14,
            len=0.75,
            bgcolor="rgba(255,255,255,0.85)"
        ),
        hoverlabel=dict(bgcolor=FOREST_DARK, font_color="#FFFFFF")
    )
    st.plotly_chart(fig_map, use_container_width=True)

    # --- GRAFIK PERBANDINGAN LANGSUNG PERIODE B VS PERIODE A ---
    st.subheader(f"📊 Perbandingan Langsung: {lbl_curr} vs {lbl_prev}")
    c_home1, c_home2 = st.columns(2)

    with c_home1:
        # Perbandingan per Pulau (atau per Kota jika 1 pulau dipilih)
        grp_col = "island" if st.session_state.island_filter == "Semua Pulau" else "city"
        grp_lbl = "Pulau" if grp_col == "island" else "Kota"
        g_curr = df_curr.groupby(grp_col)["pm2_5_mean"].median()
        g_prev = df_prev.groupby(grp_col)["pm2_5_mean"].median() if not df_prev.empty else pd.Series(dtype=float)

        bar_df = pd.DataFrame({lbl_prev: g_prev, lbl_curr: g_curr}).dropna(how="all").sort_values(lbl_curr, ascending=False).reset_index()
        bar_melt = bar_df.melt(id_vars=grp_col, var_name="Periode", value_name="Median PM2.5 (µg/m³)")

        fig_cmp_bar = px.bar(
            bar_melt, x=grp_col, y="Median PM2.5 (µg/m³)", color="Periode", barmode="group",
            text_auto=".1f",
            color_discrete_map={lbl_prev: SLATE_STONE, lbl_curr: FOREST_MAIN},
            title=f"Median PM2.5 per {grp_lbl} (µg/m³)"
        )
        fig_cmp_bar.add_hline(y=15, line_dash="dash", line_color=CRIMSON_VOLC, annotation_text="Batas WHO (15 µg/m³)")
        fig_cmp_bar.update_traces(texttemplate="%{y:.1f}", textposition="outside")
        fig_cmp_bar.update_xaxes(tickangle=-25)
        st.plotly_chart(style_plotly(fig_cmp_bar, height=400), use_container_width=True)

    with c_home2:
        # Tren Multi-Tahun (2022-2026) untuk Wilayah terpilih
        df_base_area = df if st.session_state.island_filter == "Semua Pulau" else df[df["island"] == st.session_state.island_filter]
        if st.session_state.cmp_mode == "Bulan vs Bulan (Antar-Tahun)":
            m_sel = st.session_state.month_sel
            df_trend_src = df_base_area[df_base_area["month"] == m_sel]
            trend_title = f"Tren Khusus Bulan {MONTH_NAMES[m_sel]} Antar-Tahun (µg/m³)"
        else:
            df_trend_src = df_base_area
            trend_title = f"Tren Median PM2.5 Tahunan 2022–2026 (µg/m³)"

        top_entities = df_trend_src.groupby("city")["pm2_5_mean"].median().nlargest(5).index.tolist()
        trend_df = df_trend_src[df_trend_src["city"].isin(top_entities)].groupby(["year", "city"], as_index=False)["pm2_5_mean"].median()
        trend_df["year_str"] = trend_df["year"].astype(str)

        fig_trend = px.line(
            trend_df, x="year_str", y="pm2_5_mean", color="city", markers=True,
            color_discrete_sequence=[CRIMSON_VOLC, AMBER_EARTH, TEAL_DEEP, "#1D4ED8", FOREST_MAIN],
            labels={"year_str": "Tahun", "pm2_5_mean": "Median PM2.5 (µg/m³)", "city": "Kota"},
            title=trend_title
        )
        fig_trend.update_traces(line=dict(width=3), marker=dict(size=8))
        fig_trend.add_hline(y=15, line_dash="dash", line_color=CRIMSON_VOLC, annotation_text="Batas WHO (15 µg/m³)")
        st.plotly_chart(style_plotly(fig_trend, height=400), use_container_width=True)

# ==============================================================================
# HALAMAN 2: JELAJAHI DATA (P1, P2, P5 — EKSPLORATIF & KAYA)
# ==============================================================================
elif menu == "🗺️ Jelajahi Data (P1, P2, P5)":
    st.title("🗺️ Jelajahi Data Kota & Pulau (P1, P2, P5)")
    render_active_filter_strip(filter_note, lbl_curr, lbl_prev, len(df_curr), len(df_prev))

    if df_curr.empty:
        st.warning(f"Data untuk periode **{lbl_curr}** tidak tersedia. Silakan ubah filter di halaman Beranda.")
        st.stop()

    # Agregasi lengkap per kota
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
        p1_curr["selisih_who"] = p1_curr["who_pct"] - p1_curr["prev_who"]
    else:
        p1_curr["prev_median"] = np.nan
        p1_curr["selisih_pm25"] = np.nan
        p1_curr["selisih_who"] = np.nan

    # TAB EKSPLORASI KAYA
    t1, t2, t3, t4 = st.tabs([
        "🏆 Peringkat Kota (P1)",
        "🏝️ Perbandingan Pulau (P2)",
        "⚔️ Duel Head-to-Head Kota",
        "📋 Tabel Lengkap & Unduh CSV"
    ])

    # --- TAB 1: PERINGKAT KOTA & KUADRAN RISIKO ---
    with t1:
        c_p1_a, c_p1_b = st.columns([1.05, 1.15])
        with c_p1_a:
            n_show = min(5, len(p1_curr) // 2) if len(p1_curr) >= 4 else len(p1_curr)
            if len(p1_curr) >= 10:
                sel_bar = pd.concat([p1_curr.head(5), p1_curr.tail(5)]).sort_values("median_pm25", ascending=True)
                bar_title = f"Top 5 Tertinggi & Terendah — {lbl_curr} (µg/m³)"
            else:
                sel_bar = p1_curr.sort_values("median_pm25", ascending=True)
                bar_title = f"Peringkat Kota — {lbl_curr} (µg/m³)"

            sel_bar["Status WHO"] = np.where(sel_bar["median_pm25"] > 15, "Melewati WHO (>15 µg/m³)", "Aman WHO (≤15 µg/m³)")
            fig_p1 = px.bar(
                sel_bar, x="median_pm25", y="city", orientation="h",
                color="Status WHO",
                color_discrete_map={"Melewati WHO (>15 µg/m³)": CRIMSON_VOLC, "Aman WHO (≤15 µg/m³)": FOREST_MAIN},
                hover_data={"who_pct": ":.1f", "selisih_pm25": ":+.1f", "island": True},
                labels={"median_pm25": "Median PM2.5 (µg/m³)", "city": "", "who_pct": "% Lewat WHO", "selisih_pm25": f"Selisih vs {lbl_prev} (µg/m³)"},
                title=bar_title
            )
            fig_p1.update_traces(texttemplate="%{x:.1f} µg/m³", textposition="outside")
            fig_p1.add_vline(x=15, line_dash="dash", line_color="#0F2922", annotation_text="WHO 15 µg/m³")
            fig_p1.update_xaxes(range=[0, sel_bar["median_pm25"].max() * 1.25])
            st.plotly_chart(style_plotly(fig_p1, height=450), use_container_width=True)

        with c_p1_b:
            fig_quad = px.scatter(
                p1_curr, x="median_pm25", y="who_pct",
                color="island", size="median_pm25",
                color_discrete_map=ISLAND_COLORS,
                hover_name="city", text="city",
                hover_data={"max_pm25": ":.1f", "selisih_pm25": ":+.1f"},
                labels={
                    "median_pm25": "Median PM2.5 (µg/m³)",
                    "who_pct": "Frekuensi Melewati WHO (% hari)",
                    "island": "Pulau",
                    "max_pm25": "Maksimum Harian (µg/m³)",
                    "selisih_pm25": f"Selisih vs {lbl_prev} (µg/m³)"
                },
                title=f"Kuadran Risiko Kota: Median (µg/m³) vs Pelampauan WHO (%)"
            )
            fig_quad.update_traces(textposition="top center", textfont=dict(size=10))
            fig_quad.add_vline(x=15, line_dash="dash", line_color=CRIMSON_VOLC)
            fig_quad.add_hline(y=50, line_dash="dot", line_color=SLATE_STONE)
            st.plotly_chart(style_plotly(fig_quad, height=450), use_container_width=True)

        st.markdown(f"""
        <div class="insight-box">
            <strong>📌 Insight P1 ({lbl_curr}):</strong> Kota dengan median PM2.5 tertinggi adalah <strong>{p1_curr.iloc[0]['city']} ({p1_curr.iloc[0]['median_pm25']:.1f} µg/m³; {p1_curr.iloc[0]['who_pct']:.1f}% hari lewat WHO)</strong>, sedangkan yang terbersih adalah <strong>{p1_curr.iloc[-1]['city']} ({p1_curr.iloc[-1]['median_pm25']:.1f} µg/m³; {p1_curr.iloc[-1]['who_pct']:.1f}% hari lewat WHO)</strong>. Kuadran kanan atas menunjukkan kota prioritas utama pengendalian polusi.
        </div>
        """, unsafe_allow_html=True)

    # --- TAB 2: PERBANDINGAN PULAU (P2) ---
    with t2:
        # Gunakan seluruh pulau pada periode global agar P2 tetap bisa dibandingkan lintas pulau
        df_p2_curr = df[(df["year"] == st.session_state.year_curr)]
        df_p2_prev = df[(df["year"] == st.session_state.year_prev)]
        if st.session_state.cmp_mode == "Bulan vs Bulan (Antar-Tahun)":
            df_p2_curr = df_p2_curr[df_p2_curr["month"] == st.session_state.month_sel]
            df_p2_prev = df_p2_prev[df_p2_prev["month"] == st.session_state.month_sel]
        elif st.session_state.same_months:
            cm = sorted(list(set(df_p2_curr["month"].unique()).intersection(set(df_p2_prev["month"].unique()))))
            df_p2_curr = df_p2_curr[df_p2_curr["month"].isin(cm)]
            df_p2_prev = df_p2_prev[df_p2_prev["month"].isin(cm)]

        p2_c = df_p2_curr.groupby("island", as_index=False).agg(
            median_pm25=("pm2_5_mean", "median"),
            who_pct=("exceeds_who_pm25", lambda x: x.mean() * 100)
        ).sort_values("median_pm25", ascending=False)
        p2_p = df_p2_prev.groupby("island", as_index=False).agg(
            prev_pm25=("pm2_5_mean", "median"),
            prev_who=("exceeds_who_pm25", lambda x: x.mean() * 100)
        )
        p2_all = p2_c.merge(p2_p, on="island", how="left")

        col_p2_1, col_p2_2 = st.columns(2)
        with col_p2_1:
            m1 = p2_all[["island", "prev_pm25", "median_pm25"]].rename(
                columns={"prev_pm25": lbl_prev, "median_pm25": lbl_curr}
            ).melt(id_vars="island", var_name="Periode", value_name="Median PM2.5 (µg/m³)")
            fig_p2_1 = px.bar(
                m1, x="island", y="Median PM2.5 (µg/m³)", color="Periode", barmode="group",
                color_discrete_map={lbl_prev: SLATE_STONE, lbl_curr: CRIMSON_VOLC},
                title="Median PM2.5 Antarpulau (µg/m³)"
            )
            fig_p2_1.update_traces(texttemplate="%{y:.1f}", textposition="outside")
            fig_p2_1.add_hline(y=15, line_dash="dash", line_color="#0F2922", annotation_text="WHO 15 µg/m³")
            fig_p2_1.update_xaxes(tickangle=-25)
            st.plotly_chart(style_plotly(fig_p2_1, height=420), use_container_width=True)

        with col_p2_2:
            m2 = p2_all[["island", "prev_who", "who_pct"]].rename(
                columns={"prev_who": lbl_prev, "who_pct": lbl_curr}
            ).melt(id_vars="island", var_name="Periode", value_name="Pelampauan WHO (% hari)")
            fig_p2_2 = px.bar(
                m2, x="island", y="Pelampauan WHO (% hari)", color="Periode", barmode="group",
                color_discrete_map={lbl_prev: SLATE_STONE, lbl_curr: TEAL_DEEP},
                title="Persentase Hari Melewati Batas WHO (%)"
            )
            fig_p2_2.update_traces(texttemplate="%{y:.1f}%", textposition="outside")
            fig_p2_2.update_xaxes(tickangle=-25)
            fig_p2_2.update_yaxes(range=[0, 112])
            st.plotly_chart(style_plotly(fig_p2_2, height=420), use_container_width=True)

        st.markdown("""
        <div class="insight-box">
            <strong>📌 Insight P2:</strong> Pulau <strong>Jawa</strong> secara konsisten mencatat median PM2.5 dan persentase pelampauan WHO tertinggi (>2 kali lipat Sumatra). Kualitas udara membaik secara bertahap menuju wilayah timur Indonesia (Bali & Nusa Tenggara, Papua, dan Maluku).
        </div>
        """, unsafe_allow_html=True)

    # --- TAB 3: DUEL HEAD-TO-HEAD KOTA ---
    with t3:
        st.markdown(f"Pilih 2 hingga 4 kota untuk dibandingkan secara mendalam pada periode **{lbl_curr}**.")
        default_duel = [c for c in ["Jakarta", "Bandung", "Palangka Raya", "Sorong"] if c in p1_curr["city"].values]
        if len(default_duel) < 2:
            default_duel = p1_curr["city"].head(3).tolist()
        duel_cities = st.multiselect("Pilih Kota untuk Dibandingkan:", p1_curr["city"].tolist(), default=default_duel, max_selections=5)

        if duel_cities:
            duel_df = df_curr[df_curr["city"].isin(duel_cities)]
            fig_duel = px.line(
                duel_df, x="date", y="pm2_5_mean", color="city",
                color_discrete_sequence=[CRIMSON_VOLC, AMBER_EARTH, TEAL_DEEP, "#1D4ED8", FOREST_MAIN],
                labels={"date": "Tanggal", "pm2_5_mean": "PM2.5 Harian (µg/m³)", "city": "Kota"},
                title=f"Dinamika PM2.5 Harian Antar-Kota — {lbl_curr} (µg/m³)"
            )
            fig_duel.update_traces(line=dict(width=2.2))
            fig_duel.add_hline(y=15, line_dash="dash", line_color="#0F2922", annotation_text="Batas WHO (15 µg/m³)")
            st.plotly_chart(style_plotly(fig_duel, height=410), use_container_width=True)

            # Kartu ringkasan duel simetris
            d_cols = st.columns(len(duel_cities))
            for idx, cname in enumerate(duel_cities):
                row_c = p1_curr[p1_curr["city"] == cname].iloc[0]
                with d_cols[idx]:
                    st.markdown(f"""
                    <div class="kpi-card {'danger' if row_c['median_pm25'] > 35 else ('amber' if row_c['median_pm25'] > 15 else '')}">
                        <div class="kpi-label">{cname} ({row_c['island']})</div>
                        <div class="kpi-main">{row_c['median_pm25']:.1f} <span class="kpi-unit">µg/m³</span></div>
                        <div class="kpi-foot">
                            Lewat WHO: <strong>{row_c['who_pct']:.1f}%</strong><br>
                            Puncak Harian: <strong>{row_c['max_pm25']:.1f} µg/m³</strong>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

    # --- TAB 4: TABEL LENGKAP & DOWNLOAD ---
    with t4:
        tbl = p1_curr[["city", "province", "island", "median_pm25", "prev_median", "selisih_pm25", "who_pct", "max_pm25", "hari"]].copy()
        tbl.columns = [
            "Kota", "Provinsi", "Pulau",
            f"Median {lbl_curr} (µg/m³)",
            f"Median {lbl_prev} (µg/m³)",
            "Selisih (µg/m³)",
            f"Lewat WHO {lbl_curr} (%)",
            "Puncak Harian (µg/m³)",
            "Jumlah Hari"
        ]
        st.dataframe(tbl.round(2), use_container_width=True, hide_index=True)
        csv_bytes = tbl.round(2).to_csv(index=False).encode("utf-8")
        st.download_button(
            "⬇️ Unduh Tabel Ringkasan (CSV)",
            data=csv_bytes,
            file_name=f"ringkasan_pm25_{st.session_state.year_curr}_vs_{st.session_state.year_prev}.csv",
            mime="text/csv"
        )

# ==============================================================================
# HALAMAN 3: POLA BULANAN & EDA (P3 — EKSPLORATIF)
# ==============================================================================
elif menu == "📈 Pola Bulanan & EDA (P3)":
    st.title("📈 Pola Bulanan & Eksplorasi Distribusi (P3 & EDA)")
    render_active_filter_strip(filter_note, lbl_curr, lbl_prev, len(df_curr), len(df_prev))

    st.subheader("P3. Pola Musiman Bulanan Menurut Pulau (Januari – Desember)")
    p3_c1, p3_c2 = st.columns([1.4, 2])
    with p3_c1:
        p3_scope = st.radio(
            "Cakupan Data Pola Bulanan:",
            [f"Tahun {st.session_state.year_curr} saja", f"Bandingkan {st.session_state.year_curr} vs {st.session_state.year_prev} (Nasional/Wilayah)", "Semua Tahun (2022–2026)"],
            index=2
        )
    with p3_c2:
        highlight_islands = st.multiselect(
            "Sorot Pulau (Bold Highlight):",
            ISLANDS_AVAIL,
            default=["Java", "Sumatra", "Kalimantan"]
        )

    if p3_scope == "Semua Tahun (2022–2026)":
        df_p3 = df.copy()
        p3_agg = df_p3.groupby(["month", "island"], as_index=False)["pm2_5_mean"].median()
        p3_agg["Bulan"] = p3_agg["month"].map(MONTH_SHORT)

        fig_p3 = go.Figure()
        for isl in ISLANDS_AVAIL:
            sub = p3_agg[p3_agg["island"] == isl].sort_values("month")
            is_hl = isl in highlight_islands
            fig_p3.add_trace(go.Scatter(
                x=sub["Bulan"], y=sub["pm2_5_mean"],
                mode="lines+markers",
                name=isl,
                line=dict(color=ISLAND_COLORS[isl], width=3.5 if is_hl else 1.5, dash="solid" if is_hl else "dot"),
                marker=dict(size=8 if is_hl else 5),
                opacity=1.0 if is_hl else 0.45,
                hovertemplate=f"<b>{isl}</b><br>Bulan: %{{x}}<br>Median PM2.5: %{{y:.1f}} µg/m³<extra></extra>"
            ))
        fig_p3.add_hline(y=15, line_dash="dash", line_color="#0F2922", annotation_text="Batas WHO (15 µg/m³)")
        fig_p3.update_layout(title="Median PM2.5 per Bulan Menurut Pulau — 2022–2026 (µg/m³)", xaxis_title="Bulan", yaxis_title="Median PM2.5 (µg/m³)")
        st.plotly_chart(style_plotly(fig_p3, height=440), use_container_width=True)

    elif p3_scope.startswith("Tahun"):
        df_p3 = df[df["year"] == st.session_state.year_curr]
        p3_agg = df_p3.groupby(["month", "island"], as_index=False)["pm2_5_mean"].median()
        p3_agg["Bulan"] = p3_agg["month"].map(MONTH_SHORT)

        fig_p3 = go.Figure()
        for isl in ISLANDS_AVAIL:
            sub = p3_agg[p3_agg["island"] == isl].sort_values("month")
            is_hl = isl in highlight_islands
            fig_p3.add_trace(go.Scatter(
                x=sub["Bulan"], y=sub["pm2_5_mean"],
                mode="lines+markers",
                name=isl,
                line=dict(color=ISLAND_COLORS[isl], width=3.5 if is_hl else 1.5, dash="solid" if is_hl else "dot"),
                marker=dict(size=8 if is_hl else 5),
                opacity=1.0 if is_hl else 0.45,
                hovertemplate=f"<b>{isl}</b> ({st.session_state.year_curr})<br>Bulan: %{{x}}<br>Median PM2.5: %{{y:.1f}} µg/m³<extra></extra>"
            ))
        fig_p3.add_hline(y=15, line_dash="dash", line_color="#0F2922", annotation_text="Batas WHO (15 µg/m³)")
        fig_p3.update_layout(title=f"Median PM2.5 per Bulan Menurut Pulau — Tahun {st.session_state.year_curr} (µg/m³)", xaxis_title="Bulan", yaxis_title="Median PM2.5 (µg/m³)")
        st.plotly_chart(style_plotly(fig_p3, height=440), use_container_width=True)

    else:
        # Bandingkan kurva bulanan Year Curr vs Year Prev untuk wilayah terpilih
        df_base_p3 = df if st.session_state.island_filter == "Semua Pulau" else df[df["island"] == st.session_state.island_filter]
        d_yc = df_base_p3[df_base_p3["year"] == st.session_state.year_curr].groupby("month", as_index=False)["pm2_5_mean"].median()
        d_yp = df_base_p3[df_base_p3["year"] == st.session_state.year_prev].groupby("month", as_index=False)["pm2_5_mean"].median()
        d_yc["Bulan"] = d_yc["month"].map(MONTH_SHORT)
        d_yp["Bulan"] = d_yp["month"].map(MONTH_SHORT)

        fig_p3 = go.Figure()
        fig_p3.add_trace(go.Scatter(
            x=d_yp["Bulan"], y=d_yp["pm2_5_mean"], mode="lines+markers",
            name=f"Tahun {st.session_state.year_prev}",
            line=dict(color=SLATE_STONE, width=2.5, dash="dash"), marker=dict(size=7),
            hovertemplate=f"<b>{st.session_state.year_prev}</b><br>Bulan: %{{x}}<br>Median PM2.5: %{{y:.1f}} µg/m³<extra></extra>"
        ))
        fig_p3.add_trace(go.Scatter(
            x=d_yc["Bulan"], y=d_yc["pm2_5_mean"], mode="lines+markers",
            name=f"Tahun {st.session_state.year_curr}",
            line=dict(color=FOREST_MAIN, width=3.8), marker=dict(size=9),
            hovertemplate=f"<b>{st.session_state.year_curr}</b><br>Bulan: %{{x}}<br>Median PM2.5: %{{y:.1f}} µg/m³<extra></extra>"
        ))
        fig_p3.add_hline(y=15, line_dash="dash", line_color=CRIMSON_VOLC, annotation_text="Batas WHO (15 µg/m³)")
        fig_p3.update_layout(
            title=f"Pergeseran Pola Bulanan: {st.session_state.year_curr} vs {st.session_state.year_prev} ({st.session_state.island_filter})",
            xaxis_title="Bulan", yaxis_title="Median PM2.5 (µg/m³)"
        )
        st.plotly_chart(style_plotly(fig_p3, height=440), use_container_width=True)

    # Heatmap Musiman Bulan x Pulau (Eksplorasi Pola P3)
    st.subheader("🗓️ Matriks Heatmap Musiman: Bulan × Pulau (Median PM2.5 dalam µg/m³)")
    heat_src = df if p3_scope == "Semua Tahun (2022–2026)" else df[df["year"] == st.session_state.year_curr]
    piv = heat_src.pivot_table(index="island", columns="month", values="pm2_5_mean", aggfunc="median")
    piv = piv.reindex(heat_src.groupby("island")["pm2_5_mean"].median().sort_values(ascending=False).index)
    piv.columns = [MONTH_SHORT[m] for m in piv.columns]

    fig_heat = px.imshow(
        piv.round(1), text_auto=".1f", aspect="auto",
        color_continuous_scale=["#DCFCE7", "#86EFAC", "#FDE047", "#FB923C", "#DC2626", "#7F1D1D"],
        labels=dict(x="Bulan", y="Pulau", color="Median PM2.5 (µg/m³)")
    )
    fig_heat.update_layout(height=340, margin=dict(l=20, r=20, t=25, b=25))
    st.plotly_chart(fig_heat, use_container_width=True)

    st.markdown("""
    <div class="insight-box">
        <strong>📌 Insight P3:</strong> Secara nasional, polusi memuncak pada <strong>September–Oktober</strong> (median tertinggi Oktober ~16,5 µg/m³). Namun, <strong>Pulau Jawa</strong> menunjukkan pola ganda: polusi sudah tinggi sejak <strong>April–Juni</strong> (puncak Juni ~41,2 µg/m³) lalu kembali melonjak pada <strong>Oktober</strong>. Sementara Sumatra & Kalimantan memuncak tajam pada September–Oktober.
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # EDA Distribusi
    st.subheader("🔍 Eksplorasi Distribusi Data (Mengapa Memakai Median?)")
    c_eda1, c_eda2 = st.columns(2)
    with c_eda1:
        df_hist = df_curr[df_curr["pm2_5_mean"] <= 200]
        fig_hist = px.histogram(
            df_hist, x="pm2_5_mean", nbins=40,
            color_discrete_sequence=[TEAL_DEEP],
            labels={"pm2_5_mean": "PM2.5 Rata-rata Harian (µg/m³, tampilan ≤200)", "count": "Jumlah Hari-Kota"},
            title=f"Distribusi PM2.5 Menjulur ke Kanan — {lbl_curr}"
        )
        med_v = df_curr["pm2_5_mean"].median()
        mean_v = df_curr["pm2_5_mean"].mean()
        fig_hist.add_vline(x=med_v, line_color=AMBER_EARTH, line_width=3, annotation_text=f"Median: {med_v:.1f} µg/m³")
        fig_hist.add_vline(x=mean_v, line_color=CRIMSON_VOLC, line_dash="dash", line_width=2.5, annotation_text=f"Mean: {mean_v:.1f} µg/m³", annotation_position="top left")
        st.plotly_chart(style_plotly(fig_hist, height=390, legend_top=False), use_container_width=True)

    with c_eda2:
        isl_ord = df_curr.groupby("island")["pm2_5_mean"].median().sort_values(ascending=False).index.tolist()
        fig_box = px.box(
            df_curr, x="pm2_5_mean", y="island", log_x=True,
            color="island", color_discrete_map=ISLAND_COLORS,
            category_orders={"island": isl_ord},
            labels={"pm2_5_mean": "PM2.5 Harian (µg/m³, Skala Log)", "island": ""},
            title=f"Sebaran PM2.5 per Pulau (Skala Log) — {lbl_curr}"
        )
        fig_box.update_layout(showlegend=False)
        st.plotly_chart(style_plotly(fig_box, height=390, legend_top=False), use_container_width=True)

# ==============================================================================
# HALAMAN 4: EPISODE EKSTREM & POLUTAN (P4 & P6 — EKSPLORATIF!)
# ==============================================================================
elif menu == "🔥 Episode Ekstrem & Polutan (P4, P6)":
    st.title("🔥 Eksplorasi Episode Ekstrem, Korelasi Polutan & US AQI (P4, P6)")
    render_active_filter_strip(filter_note, lbl_curr, lbl_prev, len(df_curr), len(df_prev))

    # --- BAGIAN 1: DETEKTOR EPISODE EKSTREM EKSPLORATIF (BUKAN CUMA PALANGKA RAYA!) ---
    st.subheader("🚨 Detektor Episode Ekstrem Seluruh Indonesia (Eksploratif)")
    ex_c1, ex_c2, ex_c3 = st.columns([1.2, 1.2, 1.6])
    with ex_c1:
        thresh_val = st.select_slider(
            "Ambang Batas Hari Ekstrem (µg/m³):",
            options=[50, 75, 100, 150, 250, 500],
            value=100
        )
    with ex_c2:
        ep_scope = st.radio(
            "Rentang Deteksi:",
            ["Seluruh Dataset (2022–2026)", f"Periode Filter ({lbl_curr})"],
            horizontal=False
        )
    with ex_c3:
        exclude_pr = st.toggle(
            "🧪 Analisis Sensitivitas: Keluarkan Episode Palangka Raya (Agt–Okt 2026)",
            value=False
        )

    df_ep_base = df.copy() if ep_scope.startswith("Seluruh") else df_curr.copy()
    is_pr_ep = (df_ep_base["city"] == "Palangka Raya") & (df_ep_base["date"] >= "2026-08-01") & (df_ep_base["date"] <= "2026-10-31")
    df_ep_sens = df_ep_base[~is_pr_ep] if exclude_pr else df_ep_base

    extreme_rows = df_ep_sens[df_ep_sens["pm2_5_mean"] > thresh_val]

    # 3 Kartu KPI Sensitivitas & Ekstrem Simetris
    e1, e2, e3 = st.columns(3)
    with e1:
        st.markdown(f"""
        <div class="kpi-card danger">
            <div class="kpi-label">Total Hari Ekstrem (>{thresh_val} µg/m³)</div>
            <div class="kpi-main">{len(extreme_rows):,} <span class="kpi-unit">hari-kota</span></div>
            <div class="kpi-foot">Tersebar di <strong>{extreme_rows['city'].nunique()} kota</strong> pada rentang terpilih</div>
        </div>
        """, unsafe_allow_html=True)
    with e2:
        st.markdown(f"""
        <div class="kpi-card amber">
            <div class="kpi-label">Rata-rata vs Median PM2.5</div>
            <div class="kpi-main">{df_ep_sens['pm2_5_mean'].mean():.2f} <span class="kpi-unit">µg/m³ (Mean)</span></div>
            <div class="kpi-foot">Median: <strong>{df_ep_sens['pm2_5_mean'].median():.2f} µg/m³</strong> (jauh lebih stabil dari outlier)</div>
        </div>
        """, unsafe_allow_html=True)
    with e3:
        if not df_ep_sens.empty:
            idx_max = df_ep_sens["pm2_5_mean"].idxmax()
            p_max_val = df_ep_sens.loc[idx_max, "pm2_5_mean"]
            p_max_city = df_ep_sens.loc[idx_max, "city"]
            p_max_date = df_ep_sens.loc[idx_max, "date"].strftime("%d %b %Y")
        else:
            p_max_val, p_max_city, p_max_date = 0, "-", "-"
        st.markdown(f"""
        <div class="kpi-card teal">
            <div class="kpi-label">Rekor Puncak PM2.5 Tertinggi</div>
            <div class="kpi-main" style="color:{CRIMSON_VOLC};">{p_max_val:.1f} <span class="kpi-unit">µg/m³</span></div>
            <div class="kpi-foot">Terjadi di <strong>{p_max_city}</strong> pada <strong>{p_max_date}</strong></div>
        </div>
        """, unsafe_allow_html=True)

    # Visualisasi Eksplorasi Kota & Waktu Kejadian Ekstrem
    col_ex1, col_ex2 = st.columns([1.1, 1.3])
    with col_ex1:
        if not extreme_rows.empty:
            ex_city = extreme_rows.groupby(["city", "island"], as_index=False).size().rename(columns={"size": "Jumlah Hari"})
            ex_city = ex_city.sort_values("Jumlah Hari", ascending=True).tail(10)
            fig_ex_city = px.bar(
                ex_city, x="Jumlah Hari", y="city", orientation="h",
                color="island", color_discrete_map=ISLAND_COLORS,
                labels={"Jumlah Hari": f"Jumlah Hari > {thresh_val} µg/m³", "city": "", "island": "Pulau"},
                title=f"Kota Paling Sering Mengalami Hari > {thresh_val} µg/m³"
            )
            fig_ex_city.update_traces(texttemplate="%{x} hari", textposition="outside")
            fig_ex_city.update_xaxes(range=[0, ex_city["Jumlah Hari"].max() * 1.25])
            st.plotly_chart(style_plotly(fig_ex_city, height=410), use_container_width=True)
        else:
            st.info(f"Tidak ditemukan hari dengan PM2.5 > {thresh_val} µg/m³ pada filter saat ini.")

    with col_ex2:
        # Eksplorasi Timeline Harian Bebas Pilih Kota & Tahun
        ep_cities_sel = st.multiselect(
            "Pilih Kota untuk Eksplorasi Timeline Harian:",
            CITIES_AVAIL,
            default=["Palangka Raya", "Jakarta", "Bandung", "Pontianak", "Surabaya"]
        )
        use_log_y = st.checkbox("Gunakan Skala Logaritmik (agar lonjakan ekstrem & batas WHO sama-sama terbaca)", value=True)
        df_tl = df_ep_sens[df_ep_sens["city"].isin(ep_cities_sel)]
        if ep_scope.startswith("Seluruh"):
            # Tampilkan tahun utama yang dipilih agar timeline tajam & tidak terlalu padat
            df_tl = df_tl[df_tl["year"] == st.session_state.year_curr]
            tl_title = f"Timeline Harian PM2.5 Tahun {st.session_state.year_curr} (µg/m³)"
        else:
            tl_title = f"Timeline Harian PM2.5 — {lbl_curr} (µg/m³)"

        if not df_tl.empty:
            fig_tl = px.line(
                df_tl, x="date", y="pm2_5_mean", color="city", log_y=use_log_y,
                color_discrete_sequence=[CRIMSON_VOLC, FOREST_MAIN, AMBER_EARTH, "#1D4ED8", TEAL_DEEP],
                labels={"date": "Tanggal", "pm2_5_mean": "PM2.5 Harian (µg/m³)", "city": "Kota"},
                title=tl_title
            )
            fig_tl.update_traces(line=dict(width=2.3))
            fig_tl.add_hline(y=15, line_dash="dash", line_color="#0F2922", annotation_text="Batas WHO (15 µg/m³)")
            st.plotly_chart(style_plotly(fig_tl, height=345), use_container_width=True)

    with st.expander(f"📋 Lihat Top 15 Rekor Hari PM2.5 Tertinggi ({ep_scope})"):
        top15 = df_ep_sens.nlargest(15, "pm2_5_mean")[["date", "city", "island", "pm2_5_mean", "pm2_5_max", "us_aqi_mean"]].copy()
        top15["date"] = top15["date"].dt.strftime("%d %b %Y")
        top15.columns = ["Tanggal", "Kota", "Pulau", "PM2.5 Harian (µg/m³)", "PM2.5 Puncak Jam (µg/m³)", "US AQI (poin)"]
        st.dataframe(top15.round(1), use_container_width=True, hide_index=True)

    st.divider()

    # --- BAGIAN 2: KORELASI ANTARPOLUTAN & DISTRIBUSI US AQI ---
    c_corr, c_aqi = st.columns([1.15, 1])

    with c_corr:
        st.subheader("🧪 Korelasi Antarpolutan (Data Per Jam — 1,16 Juta Obs.)")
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
        fig_corr.update_layout(height=420, margin=dict(l=15, r=15, t=25, b=25))
        st.plotly_chart(fig_corr, use_container_width=True)
        st.caption("PM2.5 & PM10 bergerak nyaris identik (r = 0,99) dan berkorelasi sedang dengan gas buang CO, NO2, SO2 (r = 0,42–0,63).")

    with c_aqi:
        st.subheader(f"🎯 Distribusi Kategori US AQI ({lbl_curr})")
        aqi_counts = df_curr["aqi_category"].value_counts().reindex(AQI_ORDER).dropna().reset_index()
        aqi_counts.columns = ["Kategori US AQI", "Jumlah Hari-Kota"]
        aqi_counts["Persentase (%)"] = aqi_counts["Jumlah Hari-Kota"] / aqi_counts["Jumlah Hari-Kota"].sum() * 100

        fig_aqi = px.bar(
            aqi_counts, x="Persentase (%)", y="Kategori US AQI", orientation="h",
            color="Kategori US AQI", color_discrete_map=AQI_COLORS,
            hover_data={"Jumlah Hari-Kota": ":,"},
            labels={"Persentase (%)": "Proporsi Observasi (%)", "Kategori US AQI": ""}
        )
        fig_aqi.update_traces(texttemplate="%{x:.1f}%", textposition="outside")
        fig_aqi.update_layout(showlegend=False)
        max_aqi_pct = float(aqi_counts["Persentase (%)"].max()) if not aqi_counts.empty else 10.0
        fig_aqi.update_xaxes(range=[0, max(max_aqi_pct * 1.25, 10)])
        st.plotly_chart(style_plotly(fig_aqi, height=420, legend_top=False), use_container_width=True)
        st.caption("Distribusi kategori US AQI otomatis mengikuti filter periode & wilayah dari Beranda.")

# ==============================================================================
# HALAMAN 5: KENALI RISIKO & AKSI BERSAMA
# ==============================================================================
elif menu == "💚 Kenali Risiko & Aksi":
    st.title("💚 Kenali Risiko & Aksi Bersama untuk Udara Bersih")
    st.markdown("Rekomendasi prioritas berbasis data bagi pemerintah daerah serta langkah praktis masyarakat.")

    st.subheader("🏛️ Rekomendasi Kebijakan Berbasis Temuan Data")
    r1, r2, r3 = st.columns(3)
    with r1:
        st.markdown("""
        <div class="equal-card" style="border-top:4px solid #B91C1C;">
            <h4>1. Fokus Intervensi Pulau Jawa</h4>
            <p>Prioritaskan pengendalian emisi transportasi & industri di <strong>Jakarta, Bandung, Serang, dan Surabaya</strong>, terutama pada jendela risiko tinggi <strong>April–Juni</strong> dan <strong>Oktober</strong>.</p>
        </div>
        """, unsafe_allow_html=True)
    with r2:
        st.markdown("""
        <div class="equal-card" style="border-top:4px solid #D97706;">
            <h4>2. Peringatan Dini Karhutla</h4>
            <p>Untuk <strong>Kalimantan & Sumatra</strong>, aktifkan protokol kesiapsiagaan polusi akut sebelum <strong>Agustus–Oktober</strong> agar lonjakan ekstrem seperti Palangka Raya (>1.000 µg/m³) dapat dimitigasi lebih cepat.</p>
        </div>
        """, unsafe_allow_html=True)
    with r3:
        st.markdown("""
        <div class="equal-card" style="border-top:4px solid #0F766E;">
            <h4>3. Validasi Stasiun Tanah</h4>
            <p>Data model CAMS/Open-Meteo sangat efektif memetakan pola wilayah & waktu, namun perlu dipadukan dengan sensor stasiun tanah lokal untuk peringatan paparan perorangan yang lebih presisi.</p>
        </div>
        """, unsafe_allow_html=True)

    st.subheader("🌱 Aksi Sederhana Masyarakat")
    a1, a2, a3, a4 = st.columns(4)
    actions = [
        ("🚌", "Kurangi Kendaraan Pribadi", "Gunakan transportasi umum, sepeda, atau berjalan kaki untuk menekan emisi CO, NO2, dan PM2.5."),
        ("🌳", "Perbanyak Ruang Hijau", "Menanam pohon & tanaman penyaring debu di sekitar hunian membantu menyerap partikel halus."),
        ("🚭", "Stop Bakar Sampah", "Pembakaran sampah terbuka memicu lonjakan PM2.5 lokal secara langsung di lingkungan warga."),
        ("😷", "Pantau & Lindungi Diri", "Cek status PM2.5 sebelum beraktivitas luar ruang; gunakan masker N95/KF94 saat melewati 35 µg/m³.")
    ]
    for col, (ico, ttl, desc) in zip([a1, a2, a3, a4], actions):
        with col:
            st.markdown(f"""
            <div class="equal-card" style="text-align:center; border-top:4px solid #15803D;">
                <div style="font-size:2rem; margin-bottom:6px;">{ico}</div>
                <h4>{ttl}</h4>
                <p>{desc}</p>
            </div>
            """, unsafe_allow_html=True)
