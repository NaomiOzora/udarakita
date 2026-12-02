import numpy as np, pandas as pd, plotly.express as px, plotly.graph_objects as go, streamlit as st
from pathlib import Path

st.set_page_config(page_title="Udara Kita · PM2.5 Indonesia", page_icon="🍃", layout="wide")

INK, MUTED, ACC, GRID = "#10242B", "#5E767C", "#0E7C86", "#DCE7E4"
LABELS = ["Baik (≤15)", "Sedang (15–35)", "Waspada (35–55)", "Tidak Sehat (55–150)", "Berbahaya (>150)"]
CCOL = ["#2E9E5B", "#E3B505", "#F08A24", "#D64545", "#6B1D1D"]
CMAP, BINS = dict(zip(LABELS, CCOL)), [-1, 15, 35, 55, 150, 1e9]
ADV = ["Aman untuk aktivitas luar ruang.",
       "Kelompok sensitif (anak, lansia, penderita asma) sebaiknya kurangi aktivitas berat di luar.",
       "Batasi aktivitas luar ruang yang lama; pertimbangkan masker saat keluar.",
       "Pakai masker N95/KN95, tutup jendela, tunda olahraga di luar ruangan.",
       "Tetap di dalam ruangan, nyalakan air purifier bila ada, ikuti arahan pemerintah daerah."]
MN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
SCALE = [[0, "#EAF4F0"], [.25, "#8FD3B6"], [.5, "#F4D35E"], [.75, "#F08A24"], [1, "#9B1C1C"]]
HOVER = dict(bgcolor="white", font_size=12)

st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;800&family=Figtree:wght@400;500;700&display=swap');
html, body, .stApp, [class*="css"] {{ font-family:'Figtree',sans-serif; color:{INK}; }}
h1,h2,h3,h4 {{ font-family:'Bricolage Grotesque',sans-serif !important; color:{INK} !important; letter-spacing:-.02em; }}
footer, #MainMenu {{ visibility:hidden; }} header[data-testid="stHeader"] {{ background:transparent; }}
.block-container {{ padding-top:1.2rem; max-width:1440px; }}
section[data-testid="stSidebar"] {{ background:{INK}; }}
section[data-testid="stSidebar"] * {{ color:#E6F0EE !important; }}
section[data-testid="stSidebar"] [data-baseweb="select"] * {{ color:{INK} !important; }}
section[data-testid="stSidebar"] input {{ color:{INK} !important; }}
.hero {{ display:grid; grid-template-columns:1.25fr 1fr; gap:48px; align-items:end; padding:18px 4px 26px; border-bottom:1px solid {GRID}; margin-bottom:18px; }}
.hero h1 {{ font-size:3rem; line-height:1.02; margin:0 0 10px; font-weight:800; }}
.hero p {{ color:{MUTED}; font-size:1.02rem; max-width:560px; margin:0; }}
.big {{ font-family:'Bricolage Grotesque'; font-size:4.4rem; font-weight:800; line-height:.9; }}
.big small {{ font-size:1rem; font-weight:500; color:{MUTED}; margin-left:6px; }}
.strip {{ position:relative; display:flex; height:12px; border-radius:6px; overflow:hidden; margin:16px 0 6px; }}
.pin {{ position:absolute; top:-5px; width:4px; height:22px; background:{INK}; border-radius:2px; }}
.ticks {{ display:flex; justify-content:space-between; font-size:.72rem; color:{MUTED}; }}
.stats {{ display:grid; grid-template-columns:repeat(4,1fr); margin:6px 0 22px; }}
.stat {{ padding:2px 22px; border-left:1px solid {GRID}; }} .stat:first-child {{ border-left:none; padding-left:4px; }}
.stat .k {{ color:{MUTED}; font-size:.85rem; }} .stat .v {{ font-family:'Bricolage Grotesque'; font-size:2rem; font-weight:800; line-height:1.15; }}
.stat .s {{ font-size:.82rem; color:{MUTED}; }}
.note {{ border-left:4px solid {ACC}; background:#fff; padding:12px 16px; border-radius:0 10px 10px 0; font-size:.94rem; margin:10px 0 18px; }}
.stTabs [data-baseweb="tab-list"] {{ gap:4px; border-bottom:1px solid {GRID}; }}
.stTabs [data-baseweb="tab"] {{ padding:10px 16px; }} .stTabs [data-baseweb="tab"] p {{ font-weight:700; font-size:.95rem; }}
.stTabs [aria-selected="true"] {{ color:{ACC}; }}
@media (max-width:900px) {{ .hero {{ grid-template-columns:1fr; gap:18px; }} .hero h1 {{ font-size:2.2rem; }} .stats {{ grid-template-columns:1fr 1fr; row-gap:14px; }} }}
</style>""", unsafe_allow_html=True)


def cat(x):
    return pd.cut(x, BINS, labels=LABELS)


def put(fn, *a, **k):
    try:
        return fn(*a, width="stretch", **k)
    except Exception:
        return fn(*a, use_container_width=True, **k)


def show(fig, h=380, legend=True):
    fig.update_layout(height=h, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", hoverlabel=HOVER,
                      font=dict(family="Figtree, sans-serif", color=INK, size=12), margin=dict(l=4, r=4, t=14, b=4),
                      showlegend=legend, legend=dict(orientation="h", y=-0.18, title_text=""))
    fig.update_xaxes(gridcolor=GRID, zeroline=False)
    fig.update_yaxes(gridcolor=GRID, zeroline=False)
    put(st.plotly_chart, fig, config={"displayModeBar": False})


def note(t):
    st.markdown(f'<div class="note">{t}</div>', unsafe_allow_html=True)


@st.cache_data(show_spinner="Memuat data…")
def load():
    root = Path(__file__).parent
    base = next((p for p in (root / "data", root) if (p / "idn_air_quality_daily.csv").exists()), None)
    if base is None:
        return None
    d = pd.read_csv(base / "idn_air_quality_daily.csv", parse_dates=["date"])
    c = pd.read_csv(base / "cities.csv")[["city", "latitude", "longitude"]].drop_duplicates("city")
    d = d.merge(c, on="city", how="left")
    d["island"] = d["island"].replace({"Java": "Jawa"})
    d["year"], d["month"], d["ym"] = d.date.dt.year, d.date.dt.month, d.date.dt.strftime("%Y-%m")
    d["cat"] = cat(d.pm2_5_mean)
    return d


df = load()
if df is None:
    st.error("Dataset tidak ditemukan. Taruh `idn_air_quality_daily.csv` dan `cities.csv` di folder `data/` (sejajar dengan app.py).")
    st.stop()

# ---------------- SIDEBAR: filter global ----------------
with st.sidebar:
    st.markdown("## 🍃 Udara Kita")
    st.caption("Filter di sini berlaku untuk semua tab.")
    dmin, dmax = df.date.min().date(), df.date.max().date()
    rng = st.date_input("Rentang tanggal", (dmin, dmax), min_value=dmin, max_value=dmax)
    isl_all = sorted(df.island.unique())
    isl = st.multiselect("Pulau", isl_all, default=isl_all)
    metric = st.radio("Ukuran ringkas", ["Median", "Rata-rata", "Persentil 95"], help="Median tahan terhadap episode ekstrem; P95 menunjukkan hari-hari terburuk.")
    st.divider()
    st.caption("Sumber: estimasi model CAMS via Open-Meteo (Kaggle). Cocok untuk membaca pola wilayah dan waktu, bukan paparan individu.")
    st.caption("Kelompok Your Answer · UNSIKA")

if len(rng) < 2:
    st.info("Pilih tanggal akhir pada filter rentang tanggal.")
    st.stop()
f = df[(df.date >= pd.Timestamp(rng[0])) & (df.date <= pd.Timestamp(rng[1])) & df.island.isin(isl)]
if f.empty:
    st.warning("Tidak ada data untuk filter ini. Longgarkan rentang tanggal atau tambah pulau.")
    st.stop()
with st.sidebar:
    st.download_button("Unduh data terfilter (CSV)", f.drop(columns=["cat"]).to_csv(index=False).encode(), "udara_kita_terfilter.csv", "text/csv")

AGG = {"Median": "median", "Rata-rata": "mean", "Persentil 95": lambda s: s.quantile(.95)}[metric]
nat = f.pm2_5_mean.agg(AGG)
by_city = f.groupby("city").pm2_5_mean.agg(AGG).sort_values()
who = f.exceeds_who_pm25.mean() * 100
end = f.date.max()
cur = f[f.date > end - pd.Timedelta(days=30)].pm2_5_mean.median()
prv = f[(f.date <= end - pd.Timedelta(days=30)) & (f.date > end - pd.Timedelta(days=60))].pm2_5_mean.median()
nat_cat = str(cat([nat])[0])
pin = min(nat, 100)

# ---------------- HERO ----------------
st.markdown(f"""<div class="hero"><div>
<h1>Seberapa bersih udara di kotamu?</h1>
<p>PM2.5 harian di {f.city.nunique()} kota Indonesia, {f.date.min():%d %b %Y} sampai {f.date.max():%d %b %Y}. Jelajahi peta, musim, dan episode ekstrem, lalu cek rekomendasi untuk kotamu.</p></div>
<div><div class="big">{nat:.1f}<small>µg/m³ · {metric.lower()} nasional</small></div>
<div class="strip"><div style="width:15%;background:{CCOL[0]}"></div><div style="width:20%;background:{CCOL[1]}"></div><div style="width:20%;background:{CCOL[2]}"></div><div style="width:45%;background:{CCOL[3]}"></div><div class="pin" style="left:calc({pin}% - 2px)"></div></div>
<div class="ticks"><span>0</span><span>15 batas WHO</span><span>35</span><span>55</span><span>100+</span></div>
<div style="margin-top:8px;font-weight:700">{nat_cat}</div></div></div>""", unsafe_allow_html=True)

best, worst = by_city.index[0], by_city.index[-1]
if pd.notna(cur) and pd.notna(prv) and prv:
    d = (cur - prv) / prv * 100
    trend = f'<span style="color:{"#D64545" if d > 0 else "#2E9E5B"};font-weight:700">{"▲" if d > 0 else "▼"} {abs(d):.1f}%</span> dibanding 30 hari sebelumnya'
else:
    trend = "Data belum cukup untuk tren 30 hari"
st.markdown(f"""<div class="stats">
<div class="stat"><div class="k">Hari-kota melewati batas WHO</div><div class="v">{who:.0f}%</div><div class="s">dari {len(f):,} pengamatan</div></div>
<div class="stat"><div class="k">Median 30 hari terakhir</div><div class="v">{cur:.1f}</div><div class="s">{trend}</div></div>
<div class="stat"><div class="k">Kota terbersih</div><div class="v" style="color:{CCOL[0]}">{best}</div><div class="s">{by_city.iloc[0]:.1f} µg/m³</div></div>
<div class="stat"><div class="k">Kota terkotor</div><div class="v" style="color:{CCOL[3]}">{worst}</div><div class="s">{by_city.iloc[-1]:.1f} µg/m³</div></div></div>""", unsafe_allow_html=True)

t1, t2, t3, t4, t5, t6 = st.tabs(["Ringkasan", "Peta & peringkat", "Musim & waktu", "Episode ekstrem", "Bandingkan kota", "Kesehatan & aksi"])

# ---------------- T1 RINGKASAN ----------------
with t1:
    c1, c2 = st.columns([1.5, 1])
    with c1:
        st.subheader("Tren bulanan nasional")
        mo = f.groupby("ym").pm2_5_mean.agg(med="median", q1=lambda s: s.quantile(.25), q3=lambda s: s.quantile(.75)).reset_index()
        mo["t"] = pd.to_datetime(mo.ym + "-01")
        fg = go.Figure()
        fg.add_scatter(x=mo.t, y=mo.q3, line=dict(width=0), showlegend=False, hoverinfo="skip")
        fg.add_scatter(x=mo.t, y=mo.q1, line=dict(width=0), fill="tonexty", fillcolor="rgba(14,124,134,.16)", name="Rentang P25–P75", hoverinfo="skip")
        fg.add_scatter(x=mo.t, y=mo.med, mode="lines+markers", line=dict(color=ACC, width=3), name="Median", hovertemplate="%{x|%b %Y}: %{y:.1f} µg/m³<extra></extra>")
        fg.add_hline(y=15, line_dash="dash", line_color=CCOL[3], annotation_text="Batas WHO 15")
        show(fg, 340)
    with c2:
        st.subheader("Komposisi kategori per tahun")
        sh = f.groupby(["year", "cat"], observed=True).size().reset_index(name="n")
        sh["pct"] = sh.n / sh.groupby("year").n.transform("sum") * 100
        sh["year"] = sh.year.astype(str)
        show(px.bar(sh, x="year", y="pct", color="cat", color_discrete_map=CMAP, category_orders={"cat": LABELS}, labels={"pct": "% hari-kota", "year": "", "cat": ""}), 340)
    st.subheader("Kondisi terkini tiap kota")
    last = f.date.max()
    rows = []
    for c, g in f.sort_values("date").groupby("city"):
        rows.append({"Kota": c, "Pulau": g.island.iloc[0], "PM2.5 (7 hari)": g[g.date > last - pd.Timedelta(days=7)].pm2_5_mean.mean(), "Tren 30 hari": g[g.date > last - pd.Timedelta(days=30)].pm2_5_mean.tolist()})
    tb = pd.DataFrame(rows).sort_values("PM2.5 (7 hari)", ascending=False)
    tb["Status"] = cat(tb["PM2.5 (7 hari)"]).astype(str).replace("nan", "—")
    cc = st.column_config
    put(st.dataframe, tb, hide_index=True, height=360, column_config={
        "PM2.5 (7 hari)": cc.ProgressColumn("PM2.5 (7 hari)", min_value=0, max_value=80, format="%.1f"),
        "Tren 30 hari": cc.LineChartColumn("Tren 30 hari", y_min=0)})

# ---------------- T2 PETA ----------------
with t2:
    mc, rc = st.columns([1.5, 1])
    with mc:
        st.subheader("Peta kualitas udara")
        anim = st.toggle("Animasikan per bulan (median bulanan)", value=False)
        if anim:
            m = f.groupby(["ym", "city", "island", "latitude", "longitude"], as_index=False).pm2_5_mean.median().sort_values("ym")
        else:
            m = f.groupby(["city", "island", "latitude", "longitude"], as_index=False).pm2_5_mean.agg(AGG)
        m["Kategori"] = cat(m.pm2_5_mean).astype(str)
        m["ukuran"] = np.sqrt(m.pm2_5_mean.clip(lower=1))
        fm = px.scatter_map(m, lat="latitude", lon="longitude", color="Kategori", size="ukuran", size_max=34, hover_name="city",
                            hover_data={"island": True, "pm2_5_mean": ":.1f", "ukuran": False, "latitude": False, "longitude": False, "Kategori": False},
                            color_discrete_map=CMAP, category_orders={"Kategori": LABELS}, labels={"pm2_5_mean": "PM2.5", "island": "Pulau"},
                            zoom=3.2, center={"lat": -2.5, "lon": 118}, map_style="carto-positron", animation_frame="ym" if anim else None)
        show(fm, 520)
    with rc:
        st.subheader("Peringkat kota")
        a, b = st.columns(2)
        order = a.radio("Urutan", ["Tertinggi", "Terendah"], horizontal=True)
        n = b.slider("Jumlah kota", 5, 15, 10)
        r = by_city.sort_values(ascending=(order == "Terendah")).head(n).reset_index()
        r.columns = ["city", "v"]
        r["Kategori"] = cat(r.v).astype(str)
        r = r.sort_values("v", ascending=(order == "Tertinggi"))
        fb = px.bar(r, x="v", y="city", orientation="h", color="Kategori", color_discrete_map=CMAP, text=r.v.round(1), labels={"v": f"{metric} PM2.5 (µg/m³)", "city": ""})
        fb.add_vline(x=15, line_dash="dash", line_color=INK, annotation_text="WHO")
        fb.update_traces(textposition="outside")
        show(fb, 480, legend=False)
    st.subheader("Peta panas kota × bulan")
    hm = f.groupby(["city", "month"]).pm2_5_mean.agg(AGG).unstack().reindex(columns=range(1, 13))
    hm = hm.loc[hm.mean(axis=1).sort_values(ascending=False).index]
    show(px.imshow(hm.values, x=MN, y=list(hm.index), aspect="auto", color_continuous_scale=SCALE, zmin=0, zmax=60, text_auto=".0f", labels=dict(color="µg/m³")), 80 + 24 * len(hm), legend=False)

# ---------------- T3 MUSIM ----------------
with t3:
    ent = st.selectbox("Lihat untuk", ["Nasional"] + sorted(f.city.unique()))
    g = f if ent == "Nasional" else f[f.city == ent]
    l, r = st.columns(2)
    with l:
        st.subheader("Pola bulanan, tiap tahun")
        ov = g.groupby(["year", "month"], as_index=False).pm2_5_mean.median()
        ov["Bulan"], ov["Tahun"] = ov.month.map(lambda x: MN[x - 1]), ov.year.astype(str)
        fo = px.line(ov, x="Bulan", y="pm2_5_mean", color="Tahun", markers=True, category_orders={"Bulan": MN}, labels={"pm2_5_mean": "Median PM2.5 (µg/m³)"})
        fo.add_hline(y=15, line_dash="dash", line_color=CCOL[3])
        show(fo, 360)
    with r:
        st.subheader("Pulau × bulan")
        ih = f.groupby(["island", "month"]).pm2_5_mean.median().unstack().reindex(columns=range(1, 13))
        ih = ih.loc[ih.mean(axis=1).sort_values(ascending=False).index]
        show(px.imshow(ih.values, x=MN, y=list(ih.index), aspect="auto", color_continuous_scale=SCALE, zmin=0, zmax=60, text_auto=".0f"), 360, legend=False)
    st.subheader(f"Kalender harian: {ent}")
    dd = g.groupby(["year", g.date.dt.dayofyear]).pm2_5_mean.median().unstack().reindex(columns=range(1, 367))
    fc = px.imshow(dd.values, x=list(dd.columns), y=dd.index.astype(str), aspect="auto", color_continuous_scale=SCALE, zmin=0, zmax=60, labels=dict(color="µg/m³", x="", y=""))
    fc.update_xaxes(tickvals=[1, 32, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335], ticktext=MN)
    show(fc, 100 + 46 * len(dd), legend=False)
    pk = g.groupby("month").pm2_5_mean.median()
    note(f"Puncak musiman <b>{ent}</b> ada di bulan <b>{MN[pk.idxmax() - 1]}</b> ({pk.max():.1f} µg/m³) dan terendah di <b>{MN[pk.idxmin() - 1]}</b> ({pk.min():.1f} µg/m³).")

# ---------------- T4 EKSTREM ----------------
with t4:
    top = f.nlargest(10, "pm2_5_mean")[["city", "date", "pm2_5_mean"]]
    w = top.iloc[0]
    st.subheader("Episode ekstrem")
    note(f"Hari terburuk di data terfilter: <b>{w.city}</b> pada <b>{w.date:%d %b %Y}</b> dengan <b>{w.pm2_5_mean:,.0f} µg/m³</b>, sekitar {w.pm2_5_mean / 15:.0f}× batas harian WHO.")
    c = st.selectbox("Kota untuk ditelusuri", sorted(f.city.unique()), index=sorted(f.city.unique()).index(w.city))
    lg = st.toggle("Skala logaritmik", value=True)
    gc = f[f.city == c].sort_values("date")
    fe = go.Figure()
    for (lo, hi), col in zip([(1, 15), (15, 35), (35, 55), (55, 150), (150, 3000)], CCOL):
        fe.add_hrect(y0=lo, y1=hi, fillcolor=col, opacity=.09, line_width=0, layer="below")
    fe.add_scatter(x=gc.date, y=gc.pm2_5_mean, mode="lines", line=dict(color="#9AB1B6", width=1), name="Harian")
    fe.add_scatter(x=gc.date, y=gc.pm2_5_mean.rolling(7, min_periods=1).mean(), mode="lines", line=dict(color=ACC, width=2.5), name="Rata-rata 7 hari")
    fe.update_yaxes(type="log" if lg else "linear", title="PM2.5 (µg/m³)")
    show(fe, 380)
    l, r = st.columns(2)
    with l:
        st.subheader("Uji sensitivitas")
        wo = f[f.city != c]
        s1, s2 = st.columns(2)
        s1.metric("Rata-rata nasional", f"{f.pm2_5_mean.mean():.1f}", f"{wo.pm2_5_mean.mean() - f.pm2_5_mean.mean():+.1f} tanpa {c}", delta_color="off")
        s2.metric("Median nasional", f"{f.pm2_5_mean.median():.1f}", f"{wo.pm2_5_mean.median() - f.pm2_5_mean.median():+.1f} tanpa {c}", delta_color="off")
        st.caption("Rata-rata bergeser jauh bila kota ekstrem dikeluarkan, median hampir tidak. Karena itu median lebih representatif untuk data yang miring ke kanan.")
        n150 = f[f.pm2_5_mean > 150].groupby("city").size().sort_values(ascending=False).head(8).reset_index(name="hari")
        if len(n150):
            st.subheader("Hari berbahaya (>150) per kota")
            show(px.bar(n150, x="hari", y="city", orientation="h", color_discrete_sequence=[CCOL[4]], labels={"city": "", "hari": "Jumlah hari"}).update_yaxes(autorange="reversed"), 300, legend=False)
    with r:
        st.subheader("10 hari terburuk")
        put(st.dataframe, top.rename(columns={"city": "Kota", "date": "Tanggal", "pm2_5_mean": "PM2.5"}), hide_index=True,
            column_config={"Tanggal": st.column_config.DateColumn(format="DD MMM YYYY"), "PM2.5": st.column_config.ProgressColumn("PM2.5 (µg/m³)", min_value=0, max_value=float(top.pm2_5_mean.max()), format="%.0f")})
        st.subheader("Korelasi antarpolutan (data per jam)")
        cols = ["pm2_5", "pm10", "CO", "NO2", "SO2", "Ozone", "Dust", "UV Index"]
        cm = np.array([[1, .99, .62, .57, .55, .15, -.01, -.10], [.99, 1, .62, .60, .56, .17, 0, -.11], [.62, .62, 1, .61, .42, .05, -.02, -.16],
                       [.57, .60, .61, 1, .63, -.14, -.03, -.22], [.55, .56, .42, .63, 1, .26, -.03, -.01], [.15, .17, .05, -.14, .26, 1, .02, .38],
                       [-.01, 0, -.02, -.03, -.03, .02, 1, .04], [-.10, -.11, -.16, -.22, -.01, .38, .04, 1]])
        show(px.imshow(cm, x=cols, y=cols, text_auto=".2f", color_continuous_scale="RdYlGn_r", zmin=-.2, zmax=1), 340, legend=False)
        st.caption("Dihitung dari notebook (±1,16 juta baris per jam), bukan dari CSV harian di dashboard ini.")

# ---------------- T5 BANDINGKAN ----------------
with t5:
    cs = sorted(f.city.unique())
    dflt = [x for x in ["Jakarta", "Bandung", "Palangka Raya", "Sorong"] if x in cs] or cs[:3]
    sel = st.multiselect("Pilih 2 sampai 5 kota", cs, default=dflt, max_selections=5)
    if len(sel) < 2:
        st.info("Pilih minimal dua kota untuk dibandingkan.")
    else:
        g = f[f.city.isin(sel)]
        sm = g.groupby("city").agg(Median=("pm2_5_mean", "median"), Rata=("pm2_5_mean", "mean"), P95=("pm2_5_mean", lambda s: s.quantile(.95)), Maks=("pm2_5_mean", "max"), WHO=("exceeds_who_pm25", lambda s: s.mean() * 100)).reset_index()
        put(st.dataframe, sm.rename(columns={"city": "Kota", "Rata": "Rata-rata", "WHO": "% hari > WHO"}).round(1), hide_index=True,
            column_config={"% hari > WHO": st.column_config.ProgressColumn("% hari > WHO", min_value=0, max_value=100, format="%.0f%%")})
        l, r = st.columns(2)
        with l:
            st.subheader("Tren bulanan")
            ml = g.groupby(["ym", "city"], as_index=False).pm2_5_mean.median()
            ml["t"] = pd.to_datetime(ml.ym + "-01")
            show(px.line(ml, x="t", y="pm2_5_mean", color="city", labels={"t": "", "pm2_5_mean": "Median PM2.5 (µg/m³)"}).add_hline(y=15, line_dash="dash", line_color=CCOL[3]), 360)
        with r:
            st.subheader("Sebaran harian (skala log)")
            show(px.box(g, x="city", y="pm2_5_mean", color="city", log_y=True, points=False, labels={"city": "", "pm2_5_mean": "PM2.5 (µg/m³)"}), 360, legend=False)
        st.subheader("Perbandingan antartahun")
        yy = g.groupby(["year", "city"], as_index=False).pm2_5_mean.agg(AGG)
        yy["Tahun"] = yy.year.astype(str)
        show(px.bar(yy, x="city", y="pm2_5_mean", color="Tahun", barmode="group", labels={"city": "", "pm2_5_mean": f"{metric} PM2.5 (µg/m³)"}), 340)
        cov = f.groupby("year").date.nunique()
        part = [str(y) for y, v in cov.items() if v < 350]
        if part:
            st.caption(f"Tahun {', '.join(part)} berisi data parsial pada rentang filter ini, jadi bandingkan dengan hati-hati.")

# ---------------- T6 KESEHATAN ----------------
with t6:
    l, r = st.columns([1, 1.1])
    with l:
        st.subheader("Cek kotamu")
        city = st.selectbox("Kota", sorted(df.city.unique()), index=sorted(df.city.unique()).index("Jakarta") if "Jakarta" in set(df.city) else 0)
        v = df[(df.city == city) & (df.date > df.date.max() - pd.Timedelta(days=7))].pm2_5_mean.mean()
        k = int(cat([v]).codes[0])
        top_ax = max(80, v * 1.15)
        gg = go.Figure(go.Indicator(mode="gauge+number", value=v, number=dict(suffix=" µg/m³", font=dict(size=34)),
                                    gauge=dict(axis=dict(range=[0, top_ax]), bar=dict(color=INK, thickness=.25),
                                               steps=[dict(range=[a, min(b, top_ax)], color=c) for a, b, c in zip([0, 15, 35, 55, 150], [15, 35, 55, 150, 1e9], CCOL) if a < top_ax])))
        show(gg, 260, legend=False)
        st.markdown(f"**{city}: {LABELS[k]}** (rata-rata 7 hari terakhir, per {df.date.max():%d %b %Y})")
        note(ADV[k])
    with r:
        st.subheader(f"Berapa hari {city} di tiap kategori")
        cd = f[f.city == city].cat.value_counts().reindex(LABELS).fillna(0).reset_index()
        cd.columns = ["Kategori", "Hari"]
        show(px.pie(cd, names="Kategori", values="Hari", hole=.55, color="Kategori", color_discrete_map=CMAP, category_orders={"Kategori": LABELS}), 330)
    st.subheader("Prioritas berdasarkan data terfilter")
    isl_med = f.groupby("island").pm2_5_mean.median().sort_values(ascending=False)
    mon = f.groupby("month").pm2_5_mean.median()
    ex = f[f.pm2_5_mean > 150].groupby("city").size().sort_values(ascending=False)
    a, b, c = st.columns(3)
    a.markdown(f"**Wilayah prioritas**\n\n{isl_med.index[0]} punya median tertinggi ({isl_med.iloc[0]:.1f} µg/m³). Tiga kota teratas: {', '.join(by_city.index[::-1][:3])}.")
    b.markdown(f"**Waktu kritis**\n\nBulan {MN[mon.idxmax() - 1]} adalah puncak nasional ({mon.max():.1f} µg/m³). Fokuskan pemantauan dan imbauan di bulan ini.")
    c.markdown(f"**Siaga episode akut**\n\n" + (f"{ex.index[0]} mencatat {ex.iloc[0]} hari di atas 150 µg/m³. Siapkan protokol darurat sebelum musim kemarau." if len(ex) else "Tidak ada hari di atas 150 µg/m³ pada filter ini."))
    st.subheader("Yang bisa dilakukan warga")
    a, b, c, d = st.columns(4)
    a.markdown("**Naik transportasi umum**\n\nKurangi kendaraan pribadi untuk jarak dekat.")
    b.markdown("**Jangan bakar sampah**\n\nPembakaran terbuka langsung menaikkan PM2.5 lokal.")
    c.markdown("**Pantau sebelum olahraga**\n\nCek kategori kotamu, tunda lari luar ruang saat Waspada ke atas.")
    d.markdown("**Hemat listrik**\n\nMengurangi emisi pembangkit berbahan bakar fosil.")
