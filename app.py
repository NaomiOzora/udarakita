import numpy as np, pandas as pd, plotly.express as px, plotly.graph_objects as go, streamlit as st
from pathlib import Path

st.set_page_config(page_title="Udara Kita · PM2.5 Indonesia", page_icon="🍃", layout="wide")

NAVY, INK, MUTED, TEAL, SKY, GRID = "#0A1F33", "#12283B", "#5F7385", "#14B8A6", "#38BDF8", "#E4ECF2"
LABELS = ["Baik (≤15)", "Sedang (15–35)", "Waspada (35–55)", "Tidak Sehat (55–150)", "Berbahaya (>150)"]
CCOL = ["#22B07D", "#F2C94C", "#F2994A", "#EB5757", "#7A1F2B"]
CMAP, BINS = dict(zip(LABELS, CCOL)), [-1, 15, 35, 55, 150, 1e9]
ADV = ["Aman untuk beraktivitas di luar ruangan.", "Kelompok sensitif (anak, lansia, penderita asma) sebaiknya kurangi aktivitas berat di luar.",
       "Batasi aktivitas luar ruang yang lama; pertimbangkan memakai masker.", "Pakai masker N95/KN95, tutup jendela, tunda olahraga di luar.",
       "Tetap di dalam ruangan, nyalakan air purifier bila ada, ikuti arahan pemerintah daerah."]
MEAN = ["Memenuhi pedoman WHO.", "Sedikit di atas pedoman WHO.", "Berisiko bagi kelompok sensitif.", "Berisiko bagi semua orang.", "Darurat kesehatan."]
AQL = ["Good (0–50)", "Moderate (51–100)", "Unhealthy for Sensitive (101–150)", "Unhealthy (151–200)", "Very Unhealthy (201–300)", "Hazardous (>300)"]
AQC = dict(zip(AQL, ["#22B07D", "#F2C94C", "#F2994A", "#EB5757", "#9B51E0", "#7A1F2B"]))
MN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
DOW = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]
GR = {"Hari": "D", "Minggu": "W", "Bulan": "MS", "Tahun": "YS"}
CFG = {"displayModeBar": "hover", "displaylogo": False, "modeBarButtonsToRemove": ["lasso2d", "select2d"], "doubleClick": "reset+autosize"}
UNIT = "µg/m³"

st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@600;800&family=Figtree:wght@400;500;700&display=swap');
html, body, .stApp, [class*="css"] {{ font-family:'Figtree',sans-serif; color:{INK}; }}
.stApp {{ background:linear-gradient(180deg,#EAF4FA 0%,#F6F9FC 320px); }}
h1,h2,h3,h4 {{ font-family:'Sora',sans-serif !important; color:{INK} !important; letter-spacing:-.02em; }}
footer, #MainMenu {{ visibility:hidden; }} header[data-testid="stHeader"] {{ background:transparent; }}
.block-container {{ padding-top:1rem; max-width:1440px; }}
section[data-testid="stSidebar"] {{ background:#fff; border-right:1px solid {GRID}; }}
.hero {{ position:relative; overflow:hidden; border-radius:28px; padding:34px 38px 26px; color:#fff; margin-bottom:18px;
  background:radial-gradient(420px 260px at 88% 8%,rgba(56,189,248,.45),transparent 70%),radial-gradient(360px 240px at 70% 110%,rgba(20,184,166,.5),transparent 70%),linear-gradient(120deg,{NAVY} 0%,#0D3B52 55%,#0F6E7E 100%); }}
.hero:before {{ content:""; position:absolute; inset:0; background-image:radial-gradient(rgba(255,255,255,.16) 1.4px,transparent 1.6px),radial-gradient(rgba(255,255,255,.09) 3px,transparent 3.2px);
  background-size:46px 46px,97px 97px; background-position:0 0,23px 31px; opacity:.55; }}
.hero > * {{ position:relative; }} .hgrid {{ display:grid; grid-template-columns:1.2fr 1fr; gap:36px; align-items:center; }}
.brand {{ display:inline-block; padding:5px 14px; border-radius:99px; background:rgba(255,255,255,.14); font-weight:700; font-size:.85rem; margin-bottom:14px; }}
.hero h1 {{ color:#fff !important; font-size:2.9rem; line-height:1.04; margin:0 0 12px; font-weight:800; }}
.hero p {{ color:#CFE6F0; margin:0; max-width:540px; font-size:1rem; }}
.glass {{ background:rgba(255,255,255,.12); border:1px solid rgba(255,255,255,.22); border-radius:22px; padding:20px 24px; backdrop-filter:blur(8px); }}
.glass .lb {{ font-size:.85rem; color:#CFE6F0; }} .glass .bg {{ font-family:'Sora'; font-size:4rem; font-weight:800; line-height:1; }}
.glass .bg small {{ font-size:1rem; font-weight:600; margin-left:6px; color:#CFE6F0; }}
.ribbon {{ position:relative; height:12px; border-radius:99px; margin:16px 0 6px; background:linear-gradient(90deg,{CCOL[0]} 0%,{CCOL[1]} 22%,{CCOL[2]} 42%,{CCOL[3]} 70%,{CCOL[4]} 100%); }}
.pin {{ position:absolute; top:-6px; width:6px; height:24px; background:#fff; border-radius:3px; box-shadow:0 0 0 3px rgba(10,31,51,.5); }}
.tk {{ display:flex; justify-content:space-between; font-size:.72rem; color:#CFE6F0; }}
.badge {{ display:inline-block; margin-top:8px; padding:4px 12px; border-radius:99px; font-weight:800; font-size:.85rem; color:#fff; }}
.kpis {{ display:grid; grid-template-columns:repeat(4,1fr); gap:14px; margin-bottom:14px; }}
.kpi {{ background:#fff; border-radius:20px; padding:16px 18px 14px; box-shadow:0 6px 22px rgba(10,31,51,.07); border-top:5px solid var(--c); }}
.kl {{ color:{MUTED}; font-size:.82rem; font-weight:700; }} .kv {{ font-family:'Sora'; font-size:1.9rem; font-weight:800; line-height:1.2; color:var(--c); }}
.kv small {{ font-size:.8rem; color:{MUTED}; font-weight:600; margin-left:5px; }} .ke {{ color:{MUTED}; font-size:.8rem; }}
.gloss {{ display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin-bottom:6px; }}
.gl {{ background:linear-gradient(135deg,#fff,#EEF7FB); border-radius:16px; padding:12px 14px; font-size:.82rem; border:1px solid {GRID}; }} .gl b {{ font-family:'Sora'; font-size:.9rem; }}
div[data-testid="stVerticalBlockBorderWrapper"] {{ background:#fff; border:none !important; border-radius:22px; box-shadow:0 6px 24px rgba(10,31,51,.07); padding:6px 10px; }}
.ph b {{ font-family:'Sora'; font-size:1.08rem; }} .ph span {{ display:block; color:{MUTED}; font-size:.84rem; margin:2px 0 8px; }}
.note {{ border-radius:14px; padding:12px 16px; font-size:.92rem; margin:8px 0; background:linear-gradient(90deg,#E6F7F4,#EAF4FD); border-left:5px solid {TEAL}; }}
.tip {{ color:{MUTED}; font-size:.78rem; }}
.stTabs [data-baseweb="tab-list"] {{ gap:8px; border:none; margin-bottom:6px; }}
.stTabs [data-baseweb="tab"] {{ background:#fff; border-radius:99px; padding:8px 18px; box-shadow:0 2px 8px rgba(10,31,51,.06); }}
.stTabs [data-baseweb="tab"] p {{ font-weight:700; font-size:.92rem; }}
.stTabs [aria-selected="true"] {{ background:linear-gradient(120deg,{TEAL},{SKY}); }} .stTabs [aria-selected="true"] p {{ color:#fff; }}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {{ display:none; }}
@media (max-width:900px) {{ .hgrid {{ grid-template-columns:1fr; }} .kpis, .gloss {{ grid-template-columns:1fr 1fr; }} .hero h1 {{ font-size:2rem; }} }}
</style>""", unsafe_allow_html=True)


def cat(x):
    return pd.cut(x, BINS, labels=LABELS)


def put(fn, *a, **k):
    try:
        return fn(*a, width="stretch", **k)
    except Exception:
        return fn(*a, use_container_width=True, **k)


def show(fig, h=360, legend=True, zoomtip=True):
    fig.update_layout(height=h, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", dragmode="zoom", hoverlabel=dict(bgcolor="white", font_size=12),
                      font=dict(family="Figtree, sans-serif", color=INK, size=12), margin=dict(l=4, r=4, t=10, b=4), showlegend=legend, legend=dict(orientation="h", y=-0.2, title_text=""))
    fig.update_xaxes(gridcolor=GRID, zeroline=False)
    fig.update_yaxes(gridcolor=GRID, zeroline=False)
    put(st.plotly_chart, fig, config=CFG)
    if zoomtip:
        st.markdown('<div class="tip">🔍 Tarik pada grafik untuk zoom · klik dua kali atau tombol 🏠 di pojok grafik untuk zoom-out</div>', unsafe_allow_html=True)


def head(t, how):
    st.markdown(f'<div class="ph"><b>{t}</b><span>{how}</span></div>', unsafe_allow_html=True)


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
    d["month"], d["year"], d["ym"] = d.date.dt.month, d.date.dt.year, d.date.dt.strftime("%Y-%m")
    d["aqi_cat"] = pd.cut(d.us_aqi_mean, [-1, 50, 100, 150, 200, 300, 1e9], labels=AQL)
    return d


df = load()
if df is None:
    st.error("Dataset tidak ditemukan. Taruh `idn_air_quality_daily.csv` dan `cities.csv` di folder `data/` (sejajar app.py).")
    st.stop()

# ---------- SIDEBAR ----------
with st.sidebar:
    st.markdown("## 🍃 Udara Kita")
    st.caption("Filter ini berlaku untuk semua tab.")
    dmin, dmax = df.date.min(), df.date.max()
    per = st.radio("Periode data", ["Semua data", "12 bulan terakhir", "90 hari terakhir", "30 hari terakhir", "Pilih tanggal"])
    if per == "Pilih tanggal":
        rng = st.date_input("Rentang tanggal", (dmin.date(), dmax.date()), min_value=dmin.date(), max_value=dmax.date())
        if len(rng) < 2:
            st.info("Pilih tanggal akhir.")
            st.stop()
        d0, d1 = pd.Timestamp(rng[0]), pd.Timestamp(rng[1])
    else:
        days = {"Semua data": None, "12 bulan terakhir": 365, "90 hari terakhir": 90, "30 hari terakhir": 30}[per]
        d0, d1 = (dmin if days is None else dmax - pd.Timedelta(days=days - 1)), dmax
    isl_all = sorted(df.island.unique())
    isl = st.multiselect("Pulau", isl_all, default=isl_all)
    metric = st.radio("Cara meringkas angka", ["Median", "Rata-rata", "Persentil 95"], help="Median = nilai tengah (tahan terhadap hari ekstrem). Rata-rata = jumlah dibagi banyaknya hari. Persentil 95 = nilai yang hanya dilewati 5% hari terburuk.")
    st.divider()
    st.caption("Sumber: estimasi model CAMS via Open-Meteo (Kaggle). Untuk membaca pola wilayah dan waktu, bukan paparan individu.")
    st.caption("Kelompok Your Answer · UNSIKA")

f = df[(df.date >= d0) & (df.date <= d1) & df.island.isin(isl)]
if f.empty:
    st.warning("Tidak ada data untuk filter ini. Longgarkan periode atau tambah pulau.")
    st.stop()
with st.sidebar:
    st.download_button("⬇️ Unduh data terfilter (CSV)", f.drop(columns=["aqi_cat"]).to_csv(index=False).encode(), "udara_kita_terfilter.csv", "text/csv")

AGG = {"Median": "median", "Rata-rata": "mean", "Persentil 95": lambda s: s.quantile(.95)}[metric]


def stats(by):
    g = f.groupby(by)
    return pd.DataFrame({"val": g.pm2_5_mean.agg(AGG), "who": g.exceeds_who_pm25.mean() * 100, "hari": g.size()}).reset_index()


def gran(key, default="Bulan"):
    return st.radio("Rincian waktu", list(GR), index=list(GR).index(default), horizontal=True, key=key, help="Hari/Minggu/Bulan/Tahun: seberapa rinci grafik dibagi menurut waktu.")


def series(d, g, by=None):
    keys = [pd.Grouper(key="date", freq=GR[g])] + ([by] if by else [])
    o = d.groupby(keys).pm2_5_mean.agg(AGG).reset_index().rename(columns={"pm2_5_mean": "v"})
    return o


def tline(o, by=None, h=360, who=True, selector=True, slider=False, log=False):
    fg = px.line(o, x="date", y="v", color=by, markers=len(o) < 80, labels={"v": f"{metric} PM2.5 ({UNIT})", "date": ""}, color_discrete_sequence=px.colors.qualitative.Bold)
    fg.update_traces(hovertemplate="%{x|%d %b %Y}<br><b>%{y:.1f}</b> " + UNIT + "<extra>%{fullData.name}</extra>")
    if who:
        fg.add_hline(y=15, line_dash="dash", line_color=CCOL[3], annotation_text="Batas harian WHO 15")
    if selector:
        fg.update_xaxes(rangeselector=dict(buttons=[dict(count=1, label="1B", step="month", stepmode="backward"), dict(count=6, label="6B", step="month", stepmode="backward"),
                                                    dict(count=1, label="1T", step="year", stepmode="backward"), dict(step="all", label="Semua ↺")], bgcolor="#EAF4FA", activecolor=TEAL), rangeslider=dict(visible=slider, thickness=.07))
    if log:
        fg.update_yaxes(type="log")
    show(fg, h)


nat = f.pm2_5_mean.agg(AGG)
cs = stats("city").merge(f.drop_duplicates("city")[["city", "island"]], on="city").sort_values("val")
who_all = f.exceeds_who_pm25.mean() * 100
end = f.date.max()
cur = f[f.date > end - pd.Timedelta(days=30)].pm2_5_mean.median()
prv = f[(f.date <= end - pd.Timedelta(days=30)) & (f.date > end - pd.Timedelta(days=60))].pm2_5_mean.median()
k = int(cat([nat]).codes[0])
pin = min(nat / 150, 1) * 100

# ---------- HERO ----------
st.markdown(f"""<div class="hero"><div class="hgrid"><div>
<span class="brand">🍃 Udara Kita · Analisis PM2.5 Indonesia</span>
<h1>Seberapa bersih udara yang kita hirup?</h1>
<p>Pantau PM2.5 harian di {f.city.nunique()} kota Indonesia ({f.date.min():%d %b %Y} – {f.date.max():%d %b %Y}). Temukan kota paling berisiko, kapan polusi memuncak, dan apa yang bisa kita lakukan.</p></div>
<div class="glass"><div class="lb">PM2.5 nasional ({metric.lower()} harian semua kota)</div>
<div class="bg">{nat:.1f}<small>{UNIT}</small></div>
<div class="ribbon"><div class="pin" style="left:calc({pin}% - 3px)"></div></div>
<div class="tk"><span>0</span><span>15 batas WHO</span><span>55</span><span>150+</span></div>
<span class="badge" style="background:{CCOL[k]}">{LABELS[k]}</span> <span style="font-size:.85rem;color:#CFE6F0"> {MEAN[k]}</span></div></div></div>""", unsafe_allow_html=True)

if pd.notna(cur) and pd.notna(prv) and prv:
    dl = (cur - prv) / prv * 100
    ex = f'{"▲ naik" if dl > 0 else "▼ turun"} {abs(dl):.1f}% dari 30 hari sebelumnya'
else:
    ex = "Rentang data belum cukup untuk tren 30 hari"
b, w = cs.iloc[0], cs.iloc[-1]
st.markdown(f"""<div class="kpis">
<div class="kpi" style="--c:{CCOL[3]}"><div class="kl">Hari-kota di atas batas WHO</div><div class="kv">{who_all:.1f}<small>% dari {len(f):,} pengamatan</small></div><div class="ke">Persentase hari dengan PM2.5 harian lebih dari 15 {UNIT}.</div></div>
<div class="kpi" style="--c:{SKY}"><div class="kl">Median 30 hari terakhir</div><div class="kv">{cur:.1f}<small>{UNIT}</small></div><div class="ke">{ex}.</div></div>
<div class="kpi" style="--c:{CCOL[0]}"><div class="kl">Kota paling bersih</div><div class="kv">{b.city}<small>{b.val:.1f} {UNIT}</small></div><div class="ke">{metric} PM2.5 terendah di periode terpilih.</div></div>
<div class="kpi" style="--c:{CCOL[4]}"><div class="kl">Kota paling tercemar</div><div class="kv">{w.city}<small>{w.val:.1f} {UNIT}</small></div><div class="ke">{metric} PM2.5 tertinggi di periode terpilih.</div></div></div>
<div class="gloss">
<div class="gl"><b>µg/m³</b><br>Mikrogram partikel per meter kubik udara. Makin besar, makin kotor.</div>
<div class="gl"><b>PM2.5</b><br>Partikel lebih kecil dari 2,5 mikrometer (±30× lebih tipis dari rambut), bisa masuk ke paru dan darah.</div>
<div class="gl"><b>Batas WHO = 15 {UNIT}</b><br>Pedoman rata-rata harian aman dari WHO. Garis putus-putus merah di grafik.</div>
<div class="gl"><b>Median vs rata-rata</b><br>Median = nilai tengah, tidak terpengaruh hari ekstrem seperti kebakaran hutan.</div></div>""", unsafe_allow_html=True)

t1, t2, t3, t4, t5, t6 = st.tabs(["📈 Ringkasan", "🏙️ Peringkat kota", "🗺️ Peta & pulau", "📅 Pola musiman", "🔥 Episode ekstrem", "💚 Aksi"])

# ---------- T1 ----------
with t1:
    with st.container(border=True):
        head("Bagaimana PM2.5 nasional berubah dari waktu ke waktu?", f"Garis = {metric.lower()} PM2.5 semua kota ({UNIT}). Di atas garis merah putus-putus berarti melewati batas harian WHO.")
        tline(series(f, gran("g1", "Bulan")), slider=True, h=380)
    a, c = st.columns(2)
    with a.container(border=True):
        head("Q6 · Seberapa sering udara masuk tiap kategori US AQI?", "US AQI adalah indeks 0–500 (tanpa satuan). Makin tinggi indeks, makin berbahaya. Angka di grafik = % hari-kota.")
        ac = f.aqi_cat.value_counts().reindex(AQL).fillna(0).reset_index()
        ac.columns = ["Kategori", "Hari"]
        fp = px.pie(ac, names="Kategori", values="Hari", hole=.62, color="Kategori", color_discrete_map=AQC, category_orders={"Kategori": AQL})
        fp.update_traces(texttemplate="%{percent:.1%}", hovertemplate="%{label}<br>%{value:,} hari-kota<extra></extra>", sort=False)
        fp.add_annotation(text=f"<b>{int(ac.Hari.sum()):,}</b><br>hari-kota", showarrow=False, font=dict(size=15))
        show(fp, 360, zoomtip=False)
    with c.container(border=True):
        head("Kenapa dashboard ini memakai median?", f"Sebagian besar hari PM2.5 rendah, tapi ada hari ekstrem yang menarik rata-rata naik. Sumbu x = PM2.5 harian ({UNIT}), dipotong ≤200.")
        hh = f[f.pm2_5_mean <= 200]
        fh = px.histogram(hh, x="pm2_5_mean", nbins=50, color_discrete_sequence=[TEAL], labels={"pm2_5_mean": f"PM2.5 harian ({UNIT})", "count": "Jumlah hari-kota"})
        fh.add_vline(x=f.pm2_5_mean.median(), line_color=NAVY, line_width=2.5, annotation_text=f"Median {f.pm2_5_mean.median():.1f}")
        fh.add_vline(x=f.pm2_5_mean.mean(), line_color=CCOL[3], line_dash="dash", annotation_text=f"Rata-rata {f.pm2_5_mean.mean():.1f}", annotation_position="top right")
        fh.update_layout(yaxis_title="Jumlah hari-kota", bargap=.04)
        show(fh, 360, legend=False, zoomtip=False)

# ---------- T2 ----------
with t2:
    with st.container(border=True):
        head("Q1 · Kota mana yang paling tercemar dan paling bersih?", f"Panjang batang = {metric.lower()} PM2.5 ({UNIT}). Warna = kategori. Tabel di kanan menampilkan dua ukuran sekaligus.")
        c1, c2, c3 = st.columns(3)
        srt = c1.radio("Urutkan menurut", ["Konsentrasi PM2.5", "% hari di atas WHO"], horizontal=True)
        order = c2.radio("Tampilkan", ["Tertinggi", "Terendah"], horizontal=True)
        n = c3.slider("Jumlah kota", 5, min(15, len(cs)), min(10, len(cs)))
        col = "val" if srt.startswith("Konsentrasi") else "who"
        r = cs.sort_values(col, ascending=(order == "Terendah")).head(n)
        r = r.assign(Kategori=cat(r.val).astype(str)).sort_values(col, ascending=(order == "Tertinggi"))
        l, rr = st.columns([1.2, 1])
        with l:
            fb = px.bar(r, x=col, y="city", orientation="h", color="Kategori", color_discrete_map=CMAP, text=r[col].round(1),
                        labels={"val": f"{metric} PM2.5 ({UNIT})", "who": "% hari di atas batas WHO", "city": ""}, hover_data={"island": True, "Kategori": False})
            if col == "val":
                fb.add_vline(x=15, line_dash="dash", line_color=NAVY, annotation_text="WHO 15")
            fb.update_traces(textposition="outside")
            show(fb, 420, legend=False, zoomtip=False)
        with rr:
            put(st.dataframe, r.sort_values(col, ascending=(order == "Terendah"))[["city", "island", "val", "who"]].rename(columns={"city": "Kota", "island": "Pulau", "val": f"{metric} ({UNIT})", "who": "% hari > WHO"}),
                hide_index=True, height=420, column_config={f"{metric} ({UNIT})": st.column_config.NumberColumn(format="%.1f"), "% hari > WHO": st.column_config.ProgressColumn("% hari > WHO", min_value=0, max_value=100, format="%.0f%%")})
    with st.container(border=True):
        pick = st.selectbox("Profil kota", sorted(f.city.unique()), index=sorted(f.city.unique()).index(w.city))
        row = cs[cs.city == pick].iloc[0]
        head(f"Profil {pick}", f"Rata-rata harian {pick} dari waktu ke waktu ({UNIT}). Garis putus-putus merah = batas harian WHO.")
        m1, m2, m3 = st.columns(3)
        m1.metric(f"{metric} PM2.5", f"{row.val:.1f} {UNIT}")
        m2.metric("Hari di atas batas WHO", f"{row.who:.0f}%", help="Persentase hari dengan PM2.5 harian > 15 µg/m³")
        m3.metric("Peringkat dari terkotor", f"{len(cs) - cs.reset_index(drop=True).index[cs.city.values == pick][0]} dari {len(cs)}")
        tline(series(f[f.city == pick], gran("g2", "Minggu")), h=320)

# ---------- T3 ----------
with t3:
    mc, ic = st.columns([1.5, 1])
    with mc.container(border=True):
        head("P5 · Di mana polusi terkonsentrasi?", f"Setiap lingkaran = satu kota. Makin besar dan makin merah, makin tinggi {metric.lower()} PM2.5 ({UNIT}). Geser peta, scroll untuk zoom.")
        anim = st.toggle("Putar animasi per bulan (median bulanan)")
        if anim:
            m = f.groupby(["ym", "city", "island", "latitude", "longitude"], as_index=False).pm2_5_mean.median().sort_values("ym")
        else:
            m = f.groupby(["city", "island", "latitude", "longitude"], as_index=False).pm2_5_mean.agg(AGG)
        m["Kategori"], m["ukuran"] = cat(m.pm2_5_mean).astype(str), np.sqrt(m.pm2_5_mean.clip(lower=1))
        fm = px.scatter_map(m, lat="latitude", lon="longitude", color="Kategori", size="ukuran", size_max=34, hover_name="city",
                            hover_data={"island": True, "pm2_5_mean": ":.1f", "ukuran": False, "latitude": False, "longitude": False, "Kategori": False},
                            color_discrete_map=CMAP, category_orders={"Kategori": LABELS}, labels={"pm2_5_mean": f"PM2.5 ({UNIT})", "island": "Pulau"},
                            zoom=3.2, center={"lat": -2.5, "lon": 118}, map_style="carto-positron", animation_frame="ym" if anim else None)
        show(fm, 520, zoomtip=False)
    with ic.container(border=True):
        head("Q2 · Pulau mana yang paling berisiko?", f"Batang = {metric.lower()} PM2.5 ({UNIT}); angka di bawah nama pulau = % hari di atas batas WHO.")
        isd = stats("island").sort_values("val")
        isd["lbl"] = isd.island + "<br>" + isd.who.round(0).astype(int).astype(str) + "% > WHO"
        fi = px.bar(isd, x="val", y="lbl", orientation="h", color="val", color_continuous_scale=[[0, "#8EDDC9"], [.5, "#F2C94C"], [1, "#EB5757"]], text=isd.val.round(1), labels={"val": f"{metric} PM2.5 ({UNIT})", "lbl": ""})
        fi.update_traces(textposition="outside")
        fi.update_coloraxes(showscale=False)
        show(fi, 520, legend=False, zoomtip=False)
    if len(isd) > 1:
        note(f"<b>{isd.iloc[-1].island}</b> paling tercemar ({isd.iloc[-1].val:.1f} {UNIT}, {isd.iloc[-1].who:.0f}% hari di atas WHO), sekitar <b>{isd.iloc[-1].val / max(isd.iloc[-2].val, .1):.1f}×</b> pulau di bawahnya ({isd.iloc[-2].island}).")

# ---------- T4 ----------
with t4:
    with st.container(border=True):
        head("Q3 · Kapan polusi memuncak, dan apakah tiap pulau punya pola berbeda?", f"Sumbu y = {metric.lower()} PM2.5 ({UNIT}) untuk setiap periode. Pilih pulau dan cara membagi waktunya.")
        c1, c2 = st.columns([1, 1.4])
        prof = c1.radio("Pola berdasarkan", ["Bulan", "Minggu ke-", "Hari dalam seminggu"], horizontal=True)
        sel = c2.multiselect("Pulau yang dibandingkan", sorted(f.island.unique()), default=[i for i in ["Jawa", "Kalimantan", "Sumatra"] if i in set(f.island)] or sorted(f.island.unique())[:3])
        pk = {"Bulan": f.date.dt.month, "Minggu ke-": f.date.dt.isocalendar().week.astype(int).clip(upper=52), "Hari dalam seminggu": f.date.dt.dayofweek + 1}[prof]
        lab = {"Bulan": lambda x: MN[x - 1], "Minggu ke-": lambda x: x, "Hari dalam seminggu": lambda x: DOW[x - 1]}[prof]
        g = f.assign(p=pk)
        nat_p = g.groupby("p").pm2_5_mean.agg(AGG)
        isl_p = g[g.island.isin(sel)].groupby(["p", "island"]).pm2_5_mean.agg(AGG).reset_index()
        isl_p["Periode"] = isl_p.p.map(lab)
        order = [lab(x) for x in sorted(g.p.unique())]
        fo = px.line(isl_p, x="Periode", y="pm2_5_mean", color="island", markers=True, category_orders={"Periode": order}, labels={"pm2_5_mean": f"{metric} PM2.5 ({UNIT})", "island": "Pulau"}, color_discrete_sequence=px.colors.qualitative.Bold)
        fo.update_traces(hovertemplate="%{x}<br><b>%{y:.1f}</b> " + UNIT + "<extra>%{fullData.name}</extra>")
        fo.add_hline(y=15, line_dash="dash", line_color=CCOL[3], annotation_text="Batas WHO 15")
        show(fo, 380)
        pkm = nat_p.idxmax()
        txt = f"Secara nasional puncak ada di <b>{prof.lower().replace(' ke-', '')} {lab(pkm)}</b> ({nat_p.max():.1f} {UNIT}), terendah di <b>{lab(nat_p.idxmin())}</b> ({nat_p.min():.1f} {UNIT})."
        for i in sel:
            s = isl_p[isl_p.island == i]
            if len(s):
                txt += f"<br>• {i}: puncak di {s.loc[s.pm2_5_mean.idxmax(), 'Periode']} ({s.pm2_5_mean.max():.1f} {UNIT})."
        note(txt)
    with st.container(border=True):
        head("Dibanding tahun lain: apakah membaik?", f"Setiap garis = satu tahun. Pilih pulau, lalu bandingkan bentuk garisnya. Tahun parsial (2022 mulai Agustus) tidak setara dengan tahun penuh.")
        pl = st.selectbox("Cakupan", ["Semua pulau"] + sorted(f.island.unique()), key="yp")
        gy = f if pl == "Semua pulau" else f[f.island == pl]
        yy = gy.groupby(["year", "month"], as_index=False).pm2_5_mean.agg(AGG)
        yy["Bulan"], yy["Tahun"] = yy.month.map(lambda x: MN[x - 1]), yy.year.astype(str)
        fy = px.line(yy, x="Bulan", y="pm2_5_mean", color="Tahun", markers=True, category_orders={"Bulan": MN}, labels={"pm2_5_mean": f"{metric} PM2.5 ({UNIT})"}, color_discrete_sequence=px.colors.sequential.Teal_r)
        fy.add_hline(y=15, line_dash="dash", line_color=CCOL[3])
        show(fy, 330)

# ---------- T5 ----------
with t5:
    top = f.nlargest(10, "pm2_5_mean")[["city", "date", "pm2_5_mean"]]
    wr = top.iloc[0]
    with st.container(border=True):
        head("Q5 · Kapan dan di mana PM2.5 tertinggi?", f"Hari terburuk di periode terpilih, dengan nilai dalam {UNIT}.")
        note(f"Tertinggi: <b>{wr.pm2_5_mean:,.0f} {UNIT}</b> di <b>{wr.city}</b> pada <b>{wr.date:%d %B %Y}</b>, sekitar <b>{wr.pm2_5_mean / 15:.0f}×</b> batas harian WHO (15 {UNIT}).")
        cl = sorted(f.city.unique())
        c1, c2 = st.columns([1, 1.4])
        ck = c1.selectbox("Telusuri kota", cl, index=cl.index(wr.city))
        lg = c1.toggle("Skala logaritmik", value=True, help="Skala log membuat hari ekstrem dan hari biasa sama-sama terbaca. Tiap garis grid = kelipatan 10×.")
        with c2:
            st.caption("Pilih Rincian waktu 'Hari' untuk melihat lonjakan secara detail.")
            gk = gran("g5", "Hari")
        o = series(f[f.city == ck], gk)
        fe = go.Figure()
        for (lo, hi), cc in zip([(1, 15), (15, 35), (35, 55), (55, 150), (150, 3000)], CCOL):
            fe.add_hrect(y0=lo, y1=hi, fillcolor=cc, opacity=.10, line_width=0, layer="below")
        fe.add_scatter(x=o.date, y=o.v, mode="lines", line=dict(color=TEAL, width=2.2), name=f"{metric} PM2.5", hovertemplate="%{x|%d %b %Y}<br><b>%{y:.1f}</b> " + UNIT + "<extra></extra>")
        fe.update_yaxes(type="log" if lg else "linear", title=f"PM2.5 ({UNIT})")
        fe.update_xaxes(rangeselector=dict(buttons=[dict(count=1, label="1B", step="month", stepmode="backward"), dict(count=6, label="6B", step="month", stepmode="backward"), dict(step="all", label="Semua ↺")], bgcolor="#EAF4FA", activecolor=TEAL))
        show(fe, 380, legend=False)
        st.caption("Latar warna = kategori: hijau Baik, kuning Sedang, oranye Waspada, merah Tidak Sehat, marun Berbahaya.")
    with st.container(border=True):
        head("Q4 · Seberapa besar Episode Palangka Raya memengaruhi angka nasional?", "Bandingkan angka nasional dengan dan tanpa Palangka Raya pada Agustus–Oktober 2026 (periode kebakaran hutan dan lahan).")
        ep = (f.city == "Palangka Raya") & (f.date >= "2026-08-01") & (f.date <= "2026-10-31")
        if not ep.any():
            st.info("Episode ini tidak ada pada filter periode atau pulau saat ini. Pilih 'Semua data' dan pulau Kalimantan.")
        else:
            wo = f[~ep]
            a, b2, c3 = st.columns(3)
            a.metric(f"Rata-rata nasional ({UNIT})", f"{f.pm2_5_mean.mean():.1f}", f"{wo.pm2_5_mean.mean() - f.pm2_5_mean.mean():+.1f} bila episode dikeluarkan", delta_color="off")
            b2.metric(f"Median nasional ({UNIT})", f"{f.pm2_5_mean.median():.1f}", f"{wo.pm2_5_mean.median() - f.pm2_5_mean.median():+.1f} bila episode dikeluarkan", delta_color="off")
            c3.metric("Hari di atas 500 µg/m³", f"{(f.pm2_5_mean > 500).sum()} hari", f"{(wo.pm2_5_mean > 500).sum() - (f.pm2_5_mean > 500).sum():+d} bila dikeluarkan", delta_color="off")
            dm = (f.pm2_5_mean.mean() - wo.pm2_5_mean.mean()) / wo.pm2_5_mean.mean() * 100
            note(f"Episode ini ({int(ep.sum())} hari, median Palangka Raya {f[ep].pm2_5_mean.median():.1f} {UNIT}) menaikkan <b>rata-rata</b> nasional {dm:.1f}%, tetapi <b>median</b> nasional hampir tidak bergeser. Dampaknya sangat besar secara lokal, kecil secara nasional.")
        head("10 hari dengan PM2.5 tertinggi", f"Nilai = PM2.5 harian rata-rata ({UNIT}).")
        put(st.dataframe, top.rename(columns={"city": "Kota", "date": "Tanggal", "pm2_5_mean": f"PM2.5 ({UNIT})"}), hide_index=True,
            column_config={"Tanggal": st.column_config.DateColumn(format="DD MMM YYYY"), f"PM2.5 ({UNIT})": st.column_config.ProgressColumn(f"PM2.5 ({UNIT})", min_value=0, max_value=float(top.pm2_5_mean.max()), format="%.0f")})

# ---------- T6 ----------
with t6:
    l, r = st.columns([1, 1.1])
    with l.container(border=True):
        head("Cek udara kotamu", f"Berdasarkan rata-rata 7 hari terakhir di data ({UNIT}).")
        ck2 = st.selectbox("Kota", sorted(df.city.unique()), index=sorted(df.city.unique()).index("Jakarta") if "Jakarta" in set(df.city) else 0, key="c6")
        v = df[(df.city == ck2) & (df.date > df.date.max() - pd.Timedelta(days=7))].pm2_5_mean.mean()
        kk = int(cat([v]).codes[0])
        st.markdown(f'<div class="glass" style="background:linear-gradient(135deg,{NAVY},#0F6E7E)"><div class="lb" style="color:#CFE6F0">{ck2} · per {df.date.max():%d %b %Y}</div><div class="bg" style="color:#fff">{v:.1f}<small>{UNIT}</small></div><span class="badge" style="background:{CCOL[kk]}">{LABELS[kk]}</span></div>', unsafe_allow_html=True)
        note(f"{MEAN[kk]} {ADV[kk]}")
    with r.container(border=True):
        head("Panduan kategori PM2.5", f"Rentang dalam {UNIT}. Acuan disederhanakan dari WHO dan US EPA.")
        for i in range(5):
            st.markdown(f'<div style="display:flex;gap:12px;align-items:center;margin:7px 0"><span class="badge" style="background:{CCOL[i]};min-width:150px;text-align:center;margin:0">{LABELS[i]}</span><span style="font-size:.88rem">{ADV[i]}</span></div>', unsafe_allow_html=True)
    with st.container(border=True):
        head("Prioritas berdasarkan data terfilter", "Dihitung otomatis dari filter di sidebar.")
        im = f.groupby("island").pm2_5_mean.median().sort_values(ascending=False)
        mo = f.groupby("month").pm2_5_mean.median()
        e150 = f[f.pm2_5_mean > 150].groupby("city").size().sort_values(ascending=False)
        a, b3, c4 = st.columns(3)
        a.markdown(f"**🏙️ Wilayah prioritas**\n\n{im.index[0]} punya median tertinggi ({im.iloc[0]:.1f} {UNIT}). Tiga kota teratas: {', '.join(cs.city.values[::-1][:3])}.")
        b3.markdown(f"**📅 Waktu kritis**\n\nBulan {MN[mo.idxmax() - 1]} adalah puncak nasional ({mo.max():.1f} {UNIT}). Fokuskan imbauan dan pemantauan di bulan ini.")
        c4.markdown("**🔥 Siaga episode akut**\n\n" + (f"{e150.index[0]} mencatat {e150.iloc[0]} hari di atas 150 {UNIT}. Siapkan protokol darurat sebelum musim kemarau." if len(e150) else f"Tidak ada hari di atas 150 {UNIT} pada filter ini."))
        st.markdown("**🌱 Yang bisa dilakukan warga:** naik transportasi umum, jangan bakar sampah, cek kategori kotamu sebelum olahraga di luar, dan hemat listrik.")
        st.caption("Keterbatasan: data estimasi model CAMS/Open-Meteo, bukan pengukuran langsung stasiun darat. Interpretasikan sebagai pola wilayah dan waktu, bukan paparan individu.")
