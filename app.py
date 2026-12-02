import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# ==========================================
# 1. KONFIGURASI HALAMAN & CUSTOM CSS
# ==========================================
st.set_page_config(
    page_title="Udara Kita — Analisis PM2.5 Indonesia",
    page_icon="🍃",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    /* Background & Typography */
    .stApp {
        background-color: #F4FBF8;
    }
    h1, h2, h3 {
        color: #163C34 !important;
        font-weight: 700 !important;
    }
    /* KPI Card Style ala Udara Kita */
    .kpi-card {
        background-color: #FFFFFF;
        border-radius: 16px;
        padding: 20px 22px;
        box-shadow: 0 4px 14px rgba(22, 60, 52, 0.06);
        border: 1px solid #DFF0E9;
        height: 100%;
    }
    .kpi-title {
        font-size: 0.9rem;
        color: #557A71;
        font-weight: 600;
        margin-bottom: 6px;
    }
    .kpi-value {
        font-size: 1.9rem;
        color: #163C34;
        font-weight: 800;
        margin-bottom: 4px;
    }
    .kpi-sub {
        font-size: 0.82rem;
        color: #6B8E85;
    }
    .badge-good { background:#D1FAE5; color:#065F46; padding:3px 10px; border-radius:12px; font-weight:700; font-size:0.8rem; }
    .badge-mod  { background:#FEF3C7; color:#92400E; padding:3px 10px; border-radius:12px; font-weight:700; font-size:0.8rem; }
    .badge-bad  { background:#FEE2E2; color:#991B1B; padding:3px 10px; border-radius:12px; font-weight:700; font-size:0.8rem; }

    /* Info Box */
    .info-box {
        background-color: #FFFBEB;
        border-left: 5px solid #F59E0B;
        padding: 14px 18px;
        border-radius: 10px;
        color: #78350F;
        font-size: 0.9rem;
        margin-bottom: 16px;
    }
    .action-card {
        background-color: #FFFFFF;
        border-radius: 14px;
        padding: 16px;
        border: 1px solid #DFF0E9;
        text-align: center;
        box-shadow: 0 2px 8px rgba(22, 60, 52, 0.04);
    }
</style>
""", unsafe_allow_html=True)

# Palet Warna Konsisten
TEAL = "#2A7F6F"
NAVY = "#1F3864"
ORANGE = "#D97706"
RED = "#B42318"
MINT = "#A7F3D0"

MONTH_NAMES = {
    1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "Mei", 6: "Jun",
    7: "Jul", 8: "Agu", 9: "Sep", 10: "Okt", 11: "Nov", 12: "Des"
}

# ==========================================
# 2. LOAD & PREPARE DATA (CACHED)
# ==========================================
@st.cache_data
def load_data():
    df = pd.read_csv("data/idn_air_quality_daily.csv", parse_dates=["date"])
    cities = pd.read_csv("data/cities.csv")

    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["month_name"] = df["month"].map(MONTH_NAMES)

    # Kategori US AQI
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

    # Gabungkan koordinat
    coords = cities[["city", "latitude", "longitude"]].drop_duplicates(subset=["city"])
    df = df.merge(coords, on="city", how="left")
    return df, coords

try:
    df, coords = load_data()
except FileNotFoundError:
    st.error("File dataset tidak ditemukan! Pastikan `idn_air_quality_daily.csv` dan `cities.csv` ada di dalam folder `data/`.")
    st.stop()

# Helper kategori PM2.5 untuk tampilan Beranda
def pm25_status(val):
    if val <= 15:
        return "Baik (≤15)", "badge-good", "Memenuhi ambang batas harian WHO."
    elif val <= 35:
        return "Sedang (16–35)", "badge-mod", "Melewati ambang WHO, kelompok sensitif perlu waspada."
    else:
        return "Tidak Sehat (>35)", "badge-bad", "Risiko tinggi! Kurangi aktivitas luar ruang."

# ==========================================
# 4. SIDEBAR NAVIGASI ALA "UDARA KITA"
# ==========================================
with st.sidebar:
    st.markdown("## 🍃 Udara Kita")
    st.caption("Kenali Udara, Jaga Kesehatan")
    st.divider()

    menu = st.radio(
        "Navigasi Dashboard",
        [
            "🏠 Beranda",
            "📅 Perbandingan Tahun vs Tahun",
            "🗺️ Jelajahi Kota & Pulau (P1, P2, P5)",
            "📈 Pola Musiman & EDA (P3)",
            "🔥 Episode Ekstrem & Polutan (P4, P6)",
            "💚 Kenali Risiko & Aksi"
        ],
        label_visibility="collapsed"
    )

    st.divider()
    st.markdown("### ℹ️ Tentang Data")
    st.caption(
        f"**31 Kota di Indonesia**\n\n"
        f"Periode: {df['date'].min().strftime('%d %b %Y')} – {df['date'].max().strftime('%d %b %Y')}\n\n"
        f"Sumber: Estimasi model CAMS via Open-Meteo (Kaggle). "
        f"Interpretasi untuk pola wilayah & waktu, bukan paparan individu."
    )
    st.divider()
    st.caption("**Kelompok Your Answer**\nUniversitas Singaperbangsa Karawang (UNSIKA)")

# ==========================================
# HALAMAN 1: BERANDA (OVERVIEW)
# ==========================================
if menu == "🏠 Beranda":
    col_head1, col_head2 = st.columns([3, 1])
    with col_head1:
        st.title("Selamat datang di Udara Kita! 🍃")
        st.markdown("Analisis visual risiko **PM2.5 harian di 31 kota Indonesia** untuk peringatan dini dan prioritas pengendalian polusi.")
    with col_head2:
        st.markdown(f"""
        <div style="background:#FFFFFF; padding:10px 14px; border-radius:12px; border:1px solid #DFF0E9; text-align:center; margin-top:12px;">
            <span style="font-size:0.8rem; color:#557A71;">📅 Data hingga</span><br>
            <strong style="color:#163C34;">{df['date'].max().strftime('%d %B %Y')}</strong>
        </div>
        """, unsafe_allow_html=True)

    # Filter cepat di Beranda
    st.markdown("")
    f_col1, f_col2 = st.columns([1, 2])
    with f_col1:
        selected_year_home = st.selectbox(
            "Filter Tahun (Ringkasan):",
            ["Semua Tahun (2022–2026)"] + sorted(df["year"].unique().tolist(), reverse=True)
        )
    with f_col2:
        selected_island_home = st.selectbox(
            "Filter Pulau:",
            ["Semua Pulau"] + sorted(df["island"].unique().tolist())
        )

    df_home = df.copy()
    if selected_year_home != "Semua Tahun (2022–2026)":
        df_home = df_home[df_home["year"] == selected_year_home]
    if selected_island_home != "Semua Pulau":
        df_home = df_home[df_home["island"] == selected_island_home]

    # Hitung KPI
    med_nat = df_home["pm2_5_mean"].median()
    who_pct = df_home["exceeds_who_pm25"].mean() * 100
    city_stats = df_home.groupby("city")["pm2_5_mean"].median().sort_values()
    best_city, best_val = city_stats.index[0], city_stats.iloc[0]
    worst_city, worst_val = city_stats.index[-1], city_stats.iloc[-1]
    status_lbl, badge_cls, status_desc = pm25_status(med_nat)

    # 3 Kartu KPI Utama
    k1, k2, k3 = st.columns(3)
    with k1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">Median PM2.5 Nasional / Filter</div>
            <div class="kpi-value">{med_nat:.1f} <span style="font-size:1rem; font-weight:600;">µg/m³</span></div>
            <span class="{badge_cls}">{status_lbl}</span>
            <div class="kpi-sub" style="margin-top:8px;">{who_pct:.1f}% hari-kota melewati batas harian WHO (15 µg/m³)</div>
        </div>
        """, unsafe_allow_html=True)
    with k2:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">✅ Kota dengan Udara Terbaik</div>
            <div class="kpi-value" style="color:#065F46;">{best_city}</div>
            <div class="kpi-sub">Median PM2.5: <strong>{best_val:.1f} µg/m³</strong></div>
        </div>
        """, unsafe_allow_html=True)
    with k3:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">⚠️ Kota dengan Udara Terburuk</div>
            <div class="kpi-value" style="color:#991B1B;">{worst_city}</div>
            <div class="kpi-sub">Median PM2.5: <strong>{worst_val:.1f} µg/m³</strong></div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("")
    # Baris 2: Peta Interaktif + Tahukah Kamu
    c_map, c_edu = st.columns([2.2, 1])
    with c_map:
        st.subheader("🗺️ Peta Kualitas Udara Indonesia")
        map_df = df_home.groupby(["city", "island", "latitude", "longitude"], as_index=False).agg(
            median_pm25=("pm2_5_mean", "median"),
            who_pct=("exceeds_who_pm25", lambda x: x.mean() * 100)
        )
        fig_map = px.scatter_mapbox(
            map_df,
            lat="latitude", lon="longitude",
            size="median_pm25", color="median_pm25",
            hover_name="city",
            hover_data={"island": True, "median_pm25": ":.1f", "who_pct": ":.1f", "latitude": False, "longitude": False},
            color_continuous_scale="RdYlGn_r",
            size_max=28, zoom=3.6, center={"lat": -2.5, "lon": 118.0},
            mapbox_style="carto-positron",
            labels={"median_pm25": "Median PM2.5", "who_pct": "% Lewat WHO", "island": "Pulau"}
        )
        fig_map.update_layout(margin={"r": 0, "t": 10, "l": 0, "b": 0}, height=380)
        st.plotly_chart(fig_map, use_container_width=True)

    with c_edu:
        st.subheader("💡 Tahukah Kamu?")
        st.markdown("""
        <div class="kpi-card" style="background:#FFFDF5; border-color:#FDE68A;">
            <h4 style="color:#92400E; margin-top:0;">PM2.5 adalah partikel sangat kecil di udara</h4>
            <p style="font-size:0.9rem; color:#4B5563; line-height:1.5;">
                Ukurannya kurang dari 2,5 mikrometer (30x lebih kecil dari rambut manusia). Partikel ini bisa masuk jauh ke paru-paru dan aliran darah, berbahaya bagi anak-anak, lansia, dan penderita penyakit pernapasan.
            </p>
            <p style="font-size:0.85rem; color:#163C34; margin-bottom:0;">
                <strong>Ambang Harian WHO:</strong> 15 µg/m³<br>
                <strong>Temuan Utama:</strong> Pulau Jawa menjadi episentrum polusi dengan median >2x lipat Sumatra.
            </p>
        </div>
        """, unsafe_allow_html=True)

    # Baris 3: Mini Tren Tahunan
    st.markdown("")
    st.subheader("📊 Ringkasan Tren Kualitas Udara Tahunan (Top 5 Kota)")
    top5_cities = df.groupby("city")["pm2_5_mean"].median().nlargest(5).index.tolist()
    trend_top5 = df[df["city"].isin(top5_cities)].groupby(["year", "city"], as_index=False)["pm2_5_mean"].median()
    fig_mini = px.line(
        trend_top5, x="year", y="pm2_5_mean", color="city", markers=True,
        labels={"year": "Tahun", "pm2_5_mean": "Median PM2.5 (µg/m³)", "city": "Kota"}
    )
    fig_mini.update_xaxes(dtick=1)
    fig_mini.update_layout(height=320, plot_bgcolor="white", margin=dict(t=20, b=20))
    st.plotly_chart(fig_mini, use_container_width=True)
    st.caption("⚠️ *Catatan: Tahun 2022 (mulai Agustus) dan 2026 (hingga Oktober/November) merupakan periode data parsial.*")

# ==========================================
# HALAMAN 2: PERBANDINGAN TAHUN VS TAHUN (YoY)
# ==========================================
elif menu == "📅 Perbandingan Tahun vs Tahun":
    st.title("📅 Agregasi & Perbandingan Tahun vs Tahun (YoY)")
    st.markdown("Bandingkan tingkat PM2.5 antar-tahun secara langsung berdasarkan **kota**, **pulau**, dan **metrik agregasi**.")

    st.markdown("""
    <div class="info-box">
        <strong>⚠️ Catatan Metodologi (Data Parsial):</strong> Tahun <strong>2022</strong> hanya mencakup Agustus–Desember, dan tahun <strong>2026</strong> mencakup Januari–Oktober/November. Untuk perbandingan tahun penuh yang setara, gunakan <strong>2023 vs 2024 vs 2025</strong>, atau aktifkan filter <strong>Bulan yang Sama</strong> di bawah ini!
    </div>
    """, unsafe_allow_html=True)

    # Panel Kontrol YoY
    col_y1, col_y2, col_y3, col_y4 = st.columns(4)
    years_avail = sorted(df["year"].unique().tolist())
    with col_y1:
        year_a = st.selectbox("Tahun Dasar (A):", years_avail, index=years_avail.index(2023) if 2023 in years_avail else 0)
    with col_y2:
        year_b = st.selectbox("Tahun Pembanding (B):", years_avail, index=years_avail.index(2025) if 2025 in years_avail else len(years_avail)-1)
    with col_y3:
        agg_level = st.selectbox("Level Agregasi:", ["Kota", "Pulau"])
    with col_y4:
        metric_yoy = st.selectbox("Metrik:", ["Median PM2.5 (µg/m³)", "Rata-rata PM2.5 (µg/m³)", "% Hari Melewati WHO"])

    # Opsi filter bulan agar perbandingan dengan 2022/2026 bisa apple-to-apple
    same_months_only = st.checkbox("Samakan rentang bulan antara Tahun A dan Tahun B (Apple-to-Apple)", value=True)

    df_a = df[df["year"] == year_a]
    df_b = df[df["year"] == year_b]

    if same_months_only:
        common_months = sorted(list(set(df_a["month"].unique()).intersection(set(df_b["month"].unique()))))
        df_a = df_a[df_a["month"].isin(common_months)]
        df_b = df_b[df_b["month"].isin(common_months)]
        st.caption(f"Bulan yang dibandingkan ({len(common_months)} bulan): {', '.join([MONTH_NAMES[m] for m in common_months])}")

    # KPI Perbandingan Nasional A vs B
    if metric_yoy == "Median PM2.5 (µg/m³)":
        val_a, val_b = df_a["pm2_5_mean"].median(), df_b["pm2_5_mean"].median()
        unit = "µg/m³"
    elif metric_yoy == "Rata-rata PM2.5 (µg/m³)":
        val_a, val_b = df_a["pm2_5_mean"].mean(), df_b["pm2_5_mean"].mean()
        unit = "µg/m³"
    else:
        val_a, val_b = df_a["exceeds_who_pm25"].mean() * 100, df_b["exceeds_who_pm25"].mean() * 100
        unit = "%"

    delta = val_b - val_a
    delta_pct = (delta / val_a * 100) if val_a != 0 else 0

    m1, m2, m3 = st.columns(3)
    m1.metric(f"Nasional {year_a}", f"{val_a:.1f} {unit}")
    m2.metric(f"Nasional {year_b}", f"{val_b:.1f} {unit}", delta=f"{delta:+.1f} {unit} ({delta_pct:+.1f}%)", delta_color="inverse")
    m3.metric("Jumlah Observasi Hari-Kota", f"{len(df_b):,}", delta=f"{len(df_b) - len(df_a):+,} vs {year_a}", delta_color="off")

    st.divider()

    # Grafik 1: Grouped Bar Chart Year A vs Year B
    group_col = "city" if agg_level == "Kota" else "island"
    if metric_yoy == "Median PM2.5 (µg/m³)":
        g_a = df_a.groupby(group_col)["pm2_5_mean"].median()
        g_b = df_b.groupby(group_col)["pm2_5_mean"].median()
    elif metric_yoy == "Rata-rata PM2.5 (µg/m³)":
        g_a = df_a.groupby(group_col)["pm2_5_mean"].mean()
        g_b = df_b.groupby(group_col)["pm2_5_mean"].mean()
    else:
        g_a = df_a.groupby(group_col)["exceeds_who_pm25"].mean() * 100
        g_b = df_b.groupby(group_col)["exceeds_who_pm25"].mean() * 100

    comp_df = pd.DataFrame({str(year_a): g_a, str(year_b): g_b}).dropna()
    comp_df["Selisih"] = comp_df[str(year_b)] - comp_df[str(year_a)]
    comp_df = comp_df.sort_values(str(year_b), ascending=False)

    st.subheader(f"Perbandingan {metric_yoy} per {agg_level}: {year_a} vs {year_b}")
    comp_melt = comp_df[[str(year_a), str(year_b)]].reset_index().melt(
        id_vars=group_col, var_name="Tahun", value_name="Nilai"
    )
    fig_yoy_bar = px.bar(
        comp_melt, x=group_col, y="Nilai", color="Tahun", barmode="group",
        color_discrete_map={str(year_a): "#94A3B8", str(year_b): TEAL},
        labels={group_col: agg_level, "Nilai": metric_yoy}
    )
    fig_yoy_bar.update_layout(height=430, plot_bgcolor="white", xaxis_tickangle=-40)
    st.plotly_chart(fig_yoy_bar, use_container_width=True)

    # Grafik 2: Overlay Bulanan Multi-Tahun (Jan-Des) untuk Kota/Pulau pilihan
    st.subheader("📈 Kurva Bulanan Multi-Tahun (Januari – Desember)")
    c_ov1, c_ov2 = st.columns([1, 2])
    with c_ov1:
        target_entity = st.selectbox(
            f"Pilih {agg_level} untuk melihat pergeseran bulanan antar-tahun:",
            ["Nasional (Semua)"] + sorted(df[group_col].unique().tolist())
        )
    with c_ov2:
        selected_years_multi = st.multiselect(
            "Pilih Tahun yang Ditampilkan:",
            years_avail, default=years_avail
        )

    df_ov = df[df["year"].isin(selected_years_multi)].copy()
    if target_entity != "Nasional (Semua)":
        df_ov = df_ov[df_ov[group_col] == target_entity]

    if not df_ov.empty:
        ov_agg = df_ov.groupby(["year", "month"], as_index=False)["pm2_5_mean"].median()
        ov_agg["Bulan"] = ov_agg["month"].map(MONTH_NAMES)
        ov_agg["year_str"] = ov_agg["year"].astype(str)

        fig_ov = px.line(
            ov_agg, x="Bulan", y="pm2_5_mean", color="year_str", markers=True,
            category_orders={"Bulan": list(MONTH_NAMES.values())},
            labels={"pm2_5_mean": "Median PM2.5 (µg/m³)", "year_str": "Tahun"}
        )
        fig_ov.add_hline(y=15, line_dash="dash", line_color=RED, annotation_text="Batas Harian WHO (15 µg/m³)")
        fig_ov.update_layout(height=380, plot_bgcolor="white")
        st.plotly_chart(fig_ov, use_container_width=True)

    # Tabel Ringkasan Perubahan
    with st.expander("📋 Lihat Tabel Lengkap Perubahan Tahun vs Tahun"):
        st.dataframe(comp_df.round(2), use_container_width=True)

# ==========================================
# HALAMAN 3: JELAJAHI KOTA & PULAU (P1, P2, P5)
# ==========================================
elif menu == "🗺️ Jelajahi Kota & Pulau (P1, P2, P5)":
    st.title("🗺️ Peringkat Kota & Perbandingan Pulau (P1, P2, P5)")
    st.markdown("Mengidentifikasi wilayah dengan risiko polusi tertinggi untuk penentuan prioritas pengendalian.")

    # Filter Pulau & Tahun
    col_f1, col_f2 = st.columns(2)
    with col_f1:
        islands_sel = st.multiselect("Filter Pulau:", sorted(df["island"].unique()), default=sorted(df["island"].unique()))
    with col_f2:
        years_sel = st.multiselect("Filter Tahun:", sorted(df["year"].unique()), default=sorted(df["year"].unique()))

    df_f = df[(df["island"].isin(islands_sel)) & (df["year"].isin(years_sel))]
    if df_f.empty:
        st.warning("Silakan pilih minimal satu pulau dan satu tahun.")
        st.stop()

    # P1: Peringkat Kota
    st.subheader("P1. Peringkat Kota: Median PM2.5 vs % Hari Melewati Batas WHO")
    p1 = df_f.groupby(["city", "island"], as_index=False).agg(
        median_pm25=("pm2_5_mean", "median"),
        who_pct=("exceeds_who_pm25", lambda x: x.mean() * 100)
    ).sort_values("median_pm25", ascending=False)

    tab_p1_a, tab_p1_b = st.tabs(["📊 Top 5 Tertinggi & Terendah", "📋 Semua 31 Kota"])
    with tab_p1_a:
        sel_cities = pd.concat([p1.head(5), p1.tail(5)]).sort_values("median_pm25", ascending=True)
        sel_cities["warna"] = np.where(sel_cities["median_pm25"] >= 15, "Di atas WHO (≥15)", "Di bawah WHO (<15)")
        fig_p1 = px.bar(
            sel_cities, x="median_pm25", y="city", orientation="h", color="warna",
            text=sel_cities["median_pm25"].round(1),
            color_discrete_map={"Di atas WHO (≥15)": RED, "Di bawah WHO (<15)": TEAL},
            labels={"median_pm25": "Median PM2.5 (µg/m³)", "city": ""}
        )
        fig_p1.update_traces(textposition="outside")
        fig_p1.update_layout(height=420, plot_bgcolor="white", showlegend=True)
        st.plotly_chart(fig_p1, use_container_width=True)
        st.info("**Insight P1:** Jakarta dan Bandung konsisten menempati posisi teratas sebagai kota paling tercemar, sementara Sorong, Ambon, dan Jayapura memiliki kualitas udara paling bersih.")

    with tab_p1_b:
        fig_p1_all = px.scatter(
            p1, x="median_pm25", y="who_pct", color="island", size="median_pm25",
            hover_name="city", text="city",
            labels={"median_pm25": "Median PM2.5 (µg/m³)", "who_pct": "% Hari Melewati WHO", "island": "Pulau"}
        )
        fig_p1_all.update_traces(textposition="top center")
        fig_p1_all.update_layout(height=500, plot_bgcolor="white")
        st.plotly_chart(fig_p1_all, use_container_width=True)

    st.divider()

    # P2: Perbandingan Pulau
    st.subheader("P2. Perbandingan Antarpulau")
    p2 = df_f.groupby("island", as_index=False).agg(
        median_pm25=("pm2_5_mean", "median"),
        who_pct=("exceeds_who_pm25", lambda x: x.mean() * 100),
        hari_kota=("pm2_5_mean", "count")
    ).sort_values("median_pm25", ascending=False)

    c_p2_1, c_p2_2 = st.columns(2)
    with c_p2_1:
        fig_p2 = px.bar(
            p2, x="island", y="median_pm25", text=p2["median_pm25"].round(1),
            color=np.where(p2["median_pm25"] > 30, "Sangat Tinggi", "Lainnya"),
            color_discrete_map={"Sangat Tinggi": RED, "Lainnya": TEAL},
            labels={"island": "Pulau", "median_pm25": "Median PM2.5 (µg/m³)"}
        )
        fig_p2.update_traces(textposition="outside")
        fig_p2.update_layout(showlegend=False, plot_bgcolor="white", title="Median PM2.5 per Pulau")
        st.plotly_chart(fig_p2, use_container_width=True)
    with c_p2_2:
        fig_p2_who = px.bar(
            p2.sort_values("who_pct", ascending=False), x="island", y="who_pct",
            text=p2.sort_values("who_pct", ascending=False)["who_pct"].round(1).astype(str) + "%",
            color_discrete_sequence=[NAVY],
            labels={"island": "Pulau", "who_pct": "% Hari Melewati WHO"}
        )
        fig_p2_who.update_traces(textposition="outside")
        fig_p2_who.update_layout(plot_bgcolor="white", title="Persentase Hari Melewati Batas WHO")
        st.plotly_chart(fig_p2_who, use_container_width=True)

    st.success("**Insight P2:** Pulau Jawa memiliki median PM2.5 lebih dari **2 kali lipat** pulau urutan kedua (Sumatra). Kualitas udara membaik secara konsisten ke arah timur Indonesia (Maluku & Papua).")

# ==========================================
# HALAMAN 4: POLA MUSIMAN & EDA (P3)
# ==========================================
elif menu == "📈 Pola Musiman & EDA (P3)":
    st.title("📈 Pola Bulanan & Eksplorasi Distribusi (EDA & P3)")

    # P3: Pola Bulanan per Pulau
    st.subheader("P3. Median PM2.5 per Bulan Menurut Pulau")
    p3 = df.groupby(["month", "island"], as_index=False)["pm2_5_mean"].median()
    p3["Bulan"] = p3["month"].map(MONTH_NAMES)

    fig_p3 = px.line(
        p3, x="Bulan", y="pm2_5_mean", color="island", markers=True,
        category_orders={"Bulan": list(MONTH_NAMES.values())},
        labels={"pm2_5_mean": "Median PM2.5 (µg/m³)", "island": "Pulau"}
    )
    fig_p3.add_hline(y=15, line_dash="dash", line_color="gray", annotation_text="Batas WHO (15)")
    fig_p3.update_layout(height=430, plot_bgcolor="white")
    st.plotly_chart(fig_p3, use_container_width=True)

    st.info(
        "**Insight P3:** Secara nasional polusi memuncak di **September–Oktober**. Namun, **Pulau Jawa** punya pola unik: "
        "lonjakan tinggi sudah terjadi sejak **April hingga Juni** (puncak di Juni ~41,2 µg/m³) lalu naik lagi di Oktober."
    )

    st.divider()

    # EDA: Histogram & Boxplot Skala Log
    st.subheader("🔍 Eksplorasi Distribusi Data (Mengapa Memakai Median?)")
    c_eda1, c_eda2 = st.columns(2)
    with c_eda1:
        df_hist = df[df["pm2_5_mean"] <= 200]
        fig_hist = px.histogram(
            df_hist, x="pm2_5_mean", nbins=45, color_discrete_sequence=[NAVY],
            labels={"pm2_5_mean": "PM2.5 Rata-rata Harian (µg/m³, dipotong ≤200)"},
            title="Distribusi PM2.5 Menjulur ke Kanan (Right-Skewed)"
        )
        fig_hist.add_vline(x=df["pm2_5_mean"].median(), line_color=ORANGE, line_width=2.5,
                           annotation_text=f"Median: {df['pm2_5_mean'].median():.1f}")
        fig_hist.update_layout(plot_bgcolor="white", height=380)
        st.plotly_chart(fig_hist, use_container_width=True)

    with c_eda2:
        island_order = df.groupby("island")["pm2_5_mean"].median().sort_values(ascending=False).index.tolist()
        fig_box = px.box(
            df, x="pm2_5_mean", y="island", log_x=True,
            category_orders={"island": island_order},
            color_discrete_sequence=[TEAL],
            labels={"pm2_5_mean": "PM2.5 Harian (Skala Log)", "island": ""},
            title="Sebaran per Pulau (Ekor Kalimantan = Episode Palangka Raya)"
        )
        fig_box.update_layout(plot_bgcolor="white", height=380)
        st.plotly_chart(fig_box, use_container_width=True)

# ==========================================
# HALAMAN 5: EPISODE EKSTREM & POLUTAN (P4, P6)
# ==========================================
elif menu == "🔥 Episode Ekstrem & Polutan (P4, P6)":
    st.title("🔥 Episode Palangka Raya, Korelasi Polutan & US AQI")

    # Bagian 1: Deep-Dive Episode Palangka Raya + Analisis Sensitivitas
    st.subheader("P4 / P6. Dampak Episode Ekstrem Palangka Raya (Agt – Okt 2026)")

    exclude_pr = st.toggle("🔍 Analisis Sensitivitas: Keluarkan Episode Palangka Raya (Agt–Okt 2026)")

    is_pr_ep = (df["city"] == "Palangka Raya") & (df["date"] >= "2026-08-01") & (df["date"] <= "2026-10-31")
    df_sens = df[~is_pr_ep] if exclude_pr else df

    s1, s2, s3 = st.columns(3)
    s1.metric("Rata-rata PM2.5 Nasional", f"{df_sens['pm2_5_mean'].mean():.2f} µg/m³")
    s2.metric("Median PM2.5 Nasional", f"{df_sens['pm2_5_mean'].median():.2f} µg/m³")
    s3.metric("Hari Ekstrem (>500 µg/m³)", f"{(df_sens['pm2_5_mean'] > 500).sum()} hari")

    # Line chart 2026 Palangka Raya vs kota lain
    cities_ep = st.multiselect(
        "Pilih kota untuk dibandingkan pada 2026:",
        sorted(df["city"].unique()),
        default=["Palangka Raya", "Jakarta", "Bandung", "Pontianak"]
    )
    df_ep = df[(df["date"] >= "2026-04-01") & (df["city"].isin(cities_ep))]
    fig_ep = px.line(
        df_ep, x="date", y="pm2_5_mean", color="city", log_y=True,
        labels={"date": "Tanggal", "pm2_5_mean": "PM2.5 Harian (µg/m³, Skala Log)", "city": "Kota"},
        title="Lonjakan Tajam Palangka Raya (Agt–Okt 2026) Mendekati >1.000 µg/m³"
    )
    fig_ep.add_hline(y=15, line_dash="dash", line_color="black", annotation_text="Batas WHO (15)")
    fig_ep.update_layout(height=420, plot_bgcolor="white")
    st.plotly_chart(fig_ep, use_container_width=True)
    st.warning("**Insight:** Lonjakan ekstrem di Palangka Raya (puncak 1.228 µg/m³ pada 25 Okt 2026) mengindikasikan bencana polusi akut musiman seperti karhutla, sangat berbeda dengan pola emisi perkotaan rutin di Jakarta.")

    st.divider()

    # Bagian 2: Korelasi Antarpolutan & Distribusi US AQI
    c_corr, c_aqi = st.columns([1.2, 1])

    with c_corr:
        st.subheader("🧪 Korelasi Antarpolutan (Data Per Jam)")
        # Matriks korelasi precomputed dari hasil notebook (1,16 juta baris) agar ringan saat deploy
        cols_corr = ["pm2_5", "pm10", "CO", "NO2", "SO2", "Ozone", "Dust", "UV Index"]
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
            color_continuous_scale="RdYlGn_r", zmin=-0.2, zmax=1.0
        )
        fig_corr.update_layout(height=400, margin=dict(t=20, b=20))
        st.plotly_chart(fig_corr, use_container_width=True)
        st.caption("PM2.5 & PM10 berkorelasi nyaris sempurna (0.99) dan berkorelasi sedang dengan CO, NO2, SO2 (indikasi sumber emisi pembakaran/kendaraan).")

    with c_aqi:
        st.subheader("🎯 Distribusi Kategori US AQI")
        aqi_order = [
            "Good (0-50)", "Moderate (51-100)", "Unhealthy for Sensitive (101-150)",
            "Unhealthy (151-200)", "Very Unhealthy (201-300)", "Hazardous (>300)"
        ]
        aqi_colors = {
            "Good (0-50)": "#10B981",
            "Moderate (51-100)": "#F59E0B",
            "Unhealthy for Sensitive (101-150)": "#F97316",
            "Unhealthy (151-200)": "#EF4444",
            "Very Unhealthy (201-300)": "#8B5CF6",
            "Hazardous (>300)": "#7F1D1D"
        }
        aqi_counts = df["aqi_category"].value_counts().reindex(aqi_order).dropna().reset_index()
        aqi_counts.columns = ["Kategori", "Jumlah"]
        aqi_counts["Persen"] = aqi_counts["Jumlah"] / aqi_counts["Jumlah"].sum() * 100

        fig_aqi = px.pie(
            aqi_counts, names="Kategori", values="Jumlah", hole=0.45,
            color="Kategori", color_discrete_map=aqi_colors
        )
        fig_aqi.update_layout(height=400, margin=dict(t=20, b=20), legend=dict(orientation="h", y=-0.2))
        st.plotly_chart(fig_aqi, use_container_width=True)

# ==========================================
# HALAMAN 6: KENALI RISIKO & AKSI BERSAMA
# ==========================================
elif menu == "💚 Kenali Risiko & Aksi":
    st.title("💚 Kenali Risiko & Aksi Sederhana untuk Udara Lebih Bersih")
    st.markdown("Rekomendasi kebijakan untuk pemerintah daerah dan langkah praktis bagi masyarakat berdasarkan temuan data.")

    st.subheader("🏛️ Rekomendasi Prioritas Pengendalian")
    r1, r2 = st.columns(2)
    with r1:
        st.markdown("""
        <div class="kpi-card">
            <h4>1. Prioritas Berbasis Wilayah & Musim</h4>
            <p style="font-size:0.9rem; color:#4B5563;">
                Sumber daya pemantauan dan pengendalian emisi tidak perlu dibagi rata. Fokuskan intervensi utama di <strong>Pulau Jawa</strong> (terutama Jakarta & Bandung) pada <strong>April–Juni</strong> dan <strong>Oktober</strong>.
            </p>
        </div>
        """, unsafe_allow_html=True)
    with r2:
        st.markdown("""
        <div class="kpi-card">
            <h4>2. Sistem Peringatan Dini Karhutla</h4>
            <p style="font-size:0.9rem; color:#4B5563;">
                Untuk wilayah <strong>Kalimantan & Sumatra</strong>, siapkan protokol tanggap darurat kualitas udara menjelang <strong>Agustus–Oktober</strong> guna memitigasi lonjakan akut seperti episode Palangka Raya.
            </p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("")
    st.subheader("🌱 Aksi Sederhana Masyarakat")
    a1, a2, a3, a4 = st.columns(4)
    with a1:
        st.markdown('<div class="action-card"><h3>🚌</h3><strong>Kurangi Kendaraan Pribadi</strong><p style="font-size:0.82rem; color:#557A71;">Gunakan transportasi umum, sepeda, atau berjalan kaki untuk jarak dekat.</p></div>', unsafe_allow_html=True)
    with a2:
        st.markdown('<div class="action-card"><h3>🌳</h3><strong>Tanam Pohon & Ruang Hijau</strong><p style="font-size:0.82rem; color:#557A71;">Vegetasi membantu menyaring partikel halus di sekitar lingkungan rumah.</p></div>', unsafe_allow_html=True)
    with a3:
        st.markdown('<div class="action-card"><h3>🚭</h3><strong>Hindari Bakar Sampah</strong><p style="font-size:0.82rem; color:#557A71;">Pembakaran terbuka menyumbang lonjakan PM2.5 lokal secara langsung.</p></div>', unsafe_allow_html=True)
    with a4:
        st.markdown('<div class="action-card"><h3>⚡</h3><strong>Hemat Energi</strong><p style="font-size:0.82rem; color:#557A71;">Kurangi konsumsi listrik berlebih untuk menekan emisi pembangkit.</p></div>', unsafe_allow_html=True)
