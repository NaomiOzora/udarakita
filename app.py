import numpy as np, pandas as pd, plotly.express as px, plotly.graph_objects as go, streamlit as st
from pathlib import Path

st.set_page_config(page_title="Udara Kita", page_icon="🍃", layout="wide")

G, GD, INK, MUT, LINE = "#2F9E6B", "#1F4D3A", "#1B3A2E", "#667A70", "#E3EEE7"
LB = ["Baik (0–15)", "Sedang (16–35)", "Tidak Sehat (36–55)", "Sangat Tidak Sehat (56–150)", "Berbahaya (>150)"]
CC = ["#3A9D68", "#F3D55B", "#F4A340", "#E4572E", "#7B1E2B"]
CM, BINS = dict(zip(LB, CC)), [-1, 15, 35, 55, 150, 1e9]
STAT = ["Baik", "Sedang", "Tidak Sehat", "Sangat Tidak Sehat", "Berbahaya"]
STXT = ["Udara bersih, aman untuk beraktivitas di luar.", "Masih dalam batas aman, namun tetap jaga kesehatan.", "Kurangi aktivitas berat di luar ruangan.", "Pakai masker dan batasi aktivitas di luar.", "Tetap di dalam ruangan dan ikuti arahan pemerintah."]
AQL = ["Good (0–50)", "Moderate (51–100)", "Unhealthy for Sensitive (101–150)", "Unhealthy (151–200)", "Very Unhealthy (201–300)", "Hazardous (>300)"]
AQC = dict(zip(AQL, ["#3A9D68", "#F3D55B", "#F4A340", "#E4572E", "#8E5BBF", "#7B1E2B"]))
MN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
LINES = ["#2F9E6B", "#3B82C4", "#E07A3F", "#8E6BBF", "#D4A72C", "#E4572E"]
GR = {"Tahunan": "YS", "Bulanan": "MS", "Mingguan": "W", "Harian": "D"}
TF = {"Tahunan": "%Y", "Bulanan": "%b %Y", "Mingguan": "%d %b %Y", "Harian": "%d %b %Y"}
CFG = {"displayModeBar": "hover", "displaylogo": False, "modeBarButtonsToRemove": ["lasso2d", "select2d"], "doubleClick": "reset+autosize"}
U = "µg/m³"
SKY = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 600 120'%3E%3Cg fill='%23CFE6D8'%3E%3Crect x='20' y='60' width='30' height='60'/%3E%3Crect x='60' y='40' width='26' height='80'/%3E%3Crect x='96' y='70' width='36' height='50'/%3E%3Crect x='150' y='50' width='28' height='70'/%3E%3Crect x='300' y='64' width='34' height='56'/%3E%3Crect x='345' y='44' width='24' height='76'/%3E%3Crect x='380' y='72' width='40' height='48'/%3E%3Crect x='440' y='54' width='28' height='66'/%3E%3C/g%3E%3Cg fill='%23B7D9C4'%3E%3Crect x='236' y='6' width='8' height='114'/%3E%3Ccircle cx='240' cy='8' r='9'/%3E%3Ccircle cx='520' cy='88' r='30'/%3E%3Ccircle cx='560' cy='96' r='24'/%3E%3C/g%3E%3C/svg%3E"

st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800&display=swap');
html, body, .stApp, [class*="css"] {{ font-family:'Nunito',sans-serif; color:{INK}; }}
.stApp {{ background:#F1F7F3; }}
h1,h2,h3,h4 {{ font-family:'Nunito',sans-serif !important; color:{GD} !important; font-weight:800 !important; }}
footer, #MainMenu {{ visibility:hidden; }} header[data-testid="stHeader"] {{ background:transparent; }}
.block-container {{ padding-top:1rem; max-width:1400px; }}
section[data-testid="stSidebar"] {{ background:#E9F3EC; border-right:1px solid {LINE}; }}
.logo {{ font-size:1.7rem; font-weight:800; color:{GD}; text-align:center; margin:14px 0 22px; line-height:1.1; }}
.logo small {{ display:block; font-size:.82rem; font-weight:600; color:{MUT}; margin-top:6px; }}
section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child {{ display:none; }}
section[data-testid="stSidebar"] div[role="radiogroup"] label {{ padding:11px 16px; border-radius:14px; margin-bottom:4px; width:100%; cursor:pointer; }}
section[data-testid="stSidebar"] div[role="radiogroup"] label p {{ font-weight:700; font-size:.98rem; color:{GD}; }}
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {{ background:#fff; box-shadow:0 2px 8px rgba(31,77,58,.10); }}
.about {{ background:#fff; border-radius:16px; padding:14px 16px; font-size:.82rem; color:{MUT}; margin-top:26px; }} .about b {{ color:{GD}; font-size:.92rem; }}
.top {{ border-radius:22px; padding:24px 30px 20px; margin-bottom:6px; background:url("{SKY}") right bottom/ 560px no-repeat, linear-gradient(120deg,#DDF0E5,#F1F7F3); }}
.top h1 {{ font-size:2.1rem; margin:0 0 6px; }} .top p {{ margin:0; color:{INK}; font-size:1rem; max-width:560px; }}
.pill {{ display:inline-block; padding:5px 14px; border-radius:99px; background:#fff; font-size:.82rem; font-weight:700; color:{GD}; border:1px solid {LINE}; }}
.card {{ border-radius:20px; padding:18px 22px; background:#fff; box-shadow:0 4px 16px rgba(31,77,58,.07); height:100%; }}
.card .ct {{ font-weight:800; font-size:1rem; color:{GD}; margin-bottom:10px; }}
.warm {{ background:linear-gradient(120deg,#FFF3E4,#fff); }} .good {{ background:linear-gradient(120deg,#E4F5EA,#fff); }} .bad {{ background:linear-gradient(120deg,#FDE9E5,#fff); }} .sun {{ background:linear-gradient(135deg,#FFF6D8,#fff); }}
.badge {{ display:inline-block; padding:5px 16px; border-radius:99px; font-weight:800; font-size:1rem; color:#1B3A2E; }}
.num {{ font-size:2.1rem; font-weight:800; line-height:1.1; color:{INK}; }} .num small {{ font-size:.95rem; font-weight:700; color:{MUT}; margin-left:4px; }}
.sub {{ color:{MUT}; font-size:.84rem; }} .msg {{ color:{INK}; font-size:.9rem; border-left:2px solid #E8D5B5; padding-left:14px; }}
.srow {{ display:flex; gap:22px; align-items:center; flex-wrap:wrap; }}
.mini {{ background:#E6F4EB; border-radius:14px; padding:12px 12px; font-size:.82rem; font-weight:700; color:{GD}; text-align:center; }} .mini.r {{ background:#FDE9E5; }}
div[data-testid="stVerticalBlockBorderWrapper"] {{ background:#fff; border:none !important; border-radius:20px; box-shadow:0 4px 16px rgba(31,77,58,.07); padding:8px 12px; }}
.ph {{ font-weight:800; font-size:1.05rem; color:{GD}; }} .pd {{ color:{MUT}; font-size:.84rem; margin-bottom:6px; }}
.note {{ background:#EAF5EE; border-radius:12px; padding:10px 14px; font-size:.9rem; margin:6px 0; }}
.tip {{ color:{MUT}; font-size:.76rem; }}
@media (max-width:900px) {{ .top {{ background:linear-gradient(120deg,#DDF0E5,#F1F7F3); }} }}
</style>""", unsafe_allow_html=True)


def cat(x):
    return pd.cut(x, BINS, labels=LB)


def dt(d):
    return f"{d.day} {['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember'][d.month - 1]} {d.year}"


def put(fn, *a, **k):
    try:
        return fn(*a, width="stretch", **k)
    except Exception:
        return fn(*a, use_container_width=True, **k)


def fx(fig, h=340, leg="h", tip=False):
    fig.update_layout(height=h, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", dragmode="zoom", hoverlabel=dict(bgcolor="white", font_size=12),
                      font=dict(family="Nunito, sans-serif", color=INK, size=12), margin=dict(l=4, r=4, t=8, b=4), showlegend=leg is not None,
                      legend=dict(orientation="h", y=-0.22, title_text="") if leg == "h" else dict(orientation="v", title_text="", x=1.0, y=.5))
    fig.update_xaxes(gridcolor=LINE, zeroline=False, linecolor=LINE)
    fig.update_yaxes(gridcolor=LINE, zeroline=False)
    put(st.plotly_chart, fig, config=CFG)
    if tip:
        st.markdown('<div class="tip">Tarik di grafik untuk zoom. Klik dua kali atau tombol rumah di pojok grafik untuk kembali.</div>', unsafe_allow_html=True)


def head(t, d=""):
    st.markdown(f'<div class="ph">{t}</div><div class="pd">{d}</div>', unsafe_allow_html=True)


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
    st.error("Dataset tidak ditemukan. Taruh idn_air_quality_daily.csv dan cities.csv di folder data/ (sejajar app.py).")
    st.stop()
ISL = sorted(df.island.unique())
dmax = df.date.max()

with st.sidebar:
    st.markdown('<div class="logo">Udara Kita<small>Kenali Udara, Jaga Kesehatan</small></div>', unsafe_allow_html=True)
    page = st.radio("Menu", ["Beranda", "Jelajahi Data", "Pola Waktu", "Kenali Risikonya", "Aksi Bersama"], label_visibility="collapsed")
    st.markdown(f'<div class="about"><b>Tentang Data</b><br>Estimasi PM2.5 harian dari model CAMS (via Open-Meteo) untuk {df.city.nunique()} kota Indonesia, {dt(df.date.min())} sampai {dt(dmax)}. Bukan pengukuran langsung stasiun darat.</div>', unsafe_allow_html=True)
    st.caption("Kelompok Your Answer · UNSIKA")

hl, hr = st.columns([3, 1.1])
hl.markdown(f'<div class="top"><h1>Selamat datang di Udara Kita</h1><p>Kenali kualitas udara di {df.city.nunique()} kota Indonesia: mana yang paling bersih, mana yang paling berisiko, dan langkah sederhana untuk menjaga diri.</p></div>', unsafe_allow_html=True)
with hr:
    st.markdown(f'<span class="pill">Data hingga {dt(dmax)}</span>', unsafe_allow_html=True)
    per = st.selectbox("Periode untuk kartu, peta, dan peringkat", ["Semua data", "12 bulan terakhir", "30 hari terakhir"])
days = {"Semua data": None, "12 bulan terakhir": 365, "30 hari terakhir": 30}[per]
f = df if days is None else df[df.date > dmax - pd.Timedelta(days=days)]
isl_of = df.drop_duplicates("city").set_index("city").island
cs = f.groupby("city").agg(med=("pm2_5_mean", "median"), who=("exceeds_who_pm25", "mean")).reset_index()
cs["who"] *= 100
cs["island"] = cs.city.map(isl_of)
cs = cs.sort_values("med")
nat = f.pm2_5_mean.median()
k = int(cat([nat]).codes[0])


def series(d, g, by=None):
    keys = [pd.Grouper(key="date", freq=GR[g])] + ([by] if by else [])
    return d.groupby(keys).pm2_5_mean.median().reset_index().rename(columns={"pm2_5_mean": "v"})


def tline(o, by, g, h=340, who=True, log=False):
    fg = px.line(o, x="date", y="v", color=by, markers=len(o) < 70, color_discrete_sequence=LINES, labels={"v": f"Median PM2.5 ({U})", "date": ""})
    fg.update_traces(hovertemplate="%{x|" + TF[g] + "}<br><b>%{y:.1f}</b> " + U + "<extra>%{fullData.name}</extra>")
    if who:
        fg.add_hline(y=15, line_dash="dash", line_color=CC[3], annotation_text="Batas harian WHO (15)", annotation_position="top left")
    fg.update_xaxes(tickformat=TF[g], dtick="M12" if g == "Tahunan" else None,
                    rangeselector=dict(buttons=[dict(count=1, label="1 bln", step="month", stepmode="backward"), dict(count=6, label="6 bln", step="month", stepmode="backward"),
                                                dict(count=1, label="1 thn", step="year", stepmode="backward"), dict(step="all", label="Semua")], bgcolor="#EAF5EE", activecolor="#BFE3CD"))
    if log:
        fg.update_yaxes(type="log")
    fx(fg, h, tip=True)


# ================= BERANDA =================
if page == "Beranda":
    b, w = cs.iloc[0], cs.iloc[-1]
    c1, c2, c3 = st.columns([1.5, 1, 1])
    c1.markdown(f'<div class="card warm"><div class="ct">Kualitas Udara Indonesia</div><div class="srow"><div><span class="badge" style="background:{CC[k]}">{STAT[k]}</span><div class="num" style="margin-top:8px">{nat:.1f}<small>{U}</small></div><div class="sub">Median PM2.5 nasional ({per.lower()})</div></div><div class="msg">{STXT[k]}</div></div></div>', unsafe_allow_html=True)
    c2.markdown(f'<div class="card good"><div class="ct">Kota dengan udara terbaik</div><div style="font-size:1.5rem;font-weight:800">{b.city}</div><div class="num" style="font-size:1.7rem">{b.med:.1f}<small>{U}</small></div><div class="sub">Median PM2.5</div></div>', unsafe_allow_html=True)
    c3.markdown(f'<div class="card bad"><div class="ct">Kota dengan udara terburuk</div><div style="font-size:1.5rem;font-weight:800">{w.city}</div><div class="num" style="font-size:1.7rem">{w.med:.1f}<small>{U}</small></div><div class="sub">Median PM2.5</div></div>', unsafe_allow_html=True)
    st.write("")
    mc, tc = st.columns([2, 1])
    with mc.container(border=True):
        a1, a2 = st.columns([2, 1])
        a1.markdown('<div class="ph">Peta Kualitas Udara Indonesia</div><div class="pd">Satu lingkaran = satu kota. Makin besar dan makin merah, makin tinggi median PM2.5.</div>', unsafe_allow_html=True)
        pi = a2.selectbox("Pulau", ["Semua Pulau"] + ISL, key="mapi", label_visibility="collapsed")
        m = f.groupby(["city", "island", "latitude", "longitude"], as_index=False).pm2_5_mean.median()
        if pi != "Semua Pulau":
            m = m[m.island == pi]
        m["Kategori"], m["u"] = cat(m.pm2_5_mean).astype(str), np.sqrt(m.pm2_5_mean.clip(lower=1))
        fm = px.scatter_map(m, lat="latitude", lon="longitude", color="Kategori", size="u", size_max=30, hover_name="city", color_discrete_map=CM, category_orders={"Kategori": LB},
                            hover_data={"island": True, "pm2_5_mean": ":.1f", "u": False, "latitude": False, "longitude": False, "Kategori": False}, labels={"pm2_5_mean": f"Median PM2.5 ({U})", "island": "Pulau"},
                            zoom=3.2 if pi == "Semua Pulau" else 5, center={"lat": -2.5, "lon": 118} if pi == "Semua Pulau" else {"lat": m.latitude.mean(), "lon": m.longitude.mean()}, map_style="carto-positron")
        fx(fm, 400, leg="v")
    with tc:
        who = f.exceeds_who_pm25.mean() * 100
        st.markdown(f'<div class="card sun"><div class="ct">Tahukah kamu?</div><div style="font-weight:800;font-size:1.15rem;margin-bottom:8px">PM2.5 adalah partikel sangat kecil di udara</div><div style="font-size:.9rem">Ukurannya kurang dari 2,5 mikrometer, sekitar 30 kali lebih tipis dari rambut. Partikel ini bisa masuk ke paru-paru dan darah, terutama berbahaya bagi anak-anak, lansia, dan penderita penyakit pernapasan.<br><br><b>{who:.0f}%</b> hari-kota di periode ini melewati batas harian WHO (15 {U}).</div></div>', unsafe_allow_html=True)
        with st.expander("Apa arti angka di dashboard ini?"):
            st.markdown(f"**{U}**: mikrogram partikel per meter kubik udara. Makin besar, makin kotor.\n\n**Median**: nilai tengah. Dipakai karena tidak terpengaruh hari ekstrem seperti kebakaran hutan.\n\n**Batas WHO 15 {U}**: pedoman rata-rata harian yang dianggap aman.\n\n**% hari di atas WHO**: dari seluruh hari yang diamati, berapa persen yang melewati batas itu.")
    tr, ac = st.columns([2, 1])
    with tr.container(border=True):
        head("Tren Kualitas Udara", "Median PM2.5 harian per kota. Pilih rincian waktu, pulau, dan kota. Tren memakai seluruh data, tidak terpengaruh filter periode.")
        t1, t2, t3 = st.columns([1.4, 1, 1.6])
        g = t1.radio("Rincian waktu", list(GR), horizontal=True, index=0)
        pi2 = t2.selectbox("Pulau", ISL, index=ISL.index("Jawa") if "Jawa" in ISL else 0, key="tri")
        cl = df[df.island == pi2].groupby("city").pm2_5_mean.median().sort_values(ascending=False)
        cy = t3.multiselect("Kota", list(cl.index), default=list(cl.index[:5]), key=f"trc_{pi2}")
        if cy:
            tline(series(df[df.city.isin(cy)], g, "city"), "city", g)
            if g == "Tahunan":
                st.caption("Catatan: tahun 2022 (mulai Agustus) dan 2026 adalah periode data parsial.")
        else:
            st.info("Pilih minimal satu kota.")
    with ac:
        st.markdown(f'<div class="card"><div class="ct">Aksi sederhana untuk udara lebih bersih</div><div style="display:grid;grid-template-columns:1fr 1fr;gap:10px"><div class="mini">Kurangi kendaraan pribadi</div><div class="mini">Tanam pohon dan jaga ruang hijau</div><div class="mini r">Hindari bakar sampah</div><div class="mini">Hemat energi listrik</div></div><div class="note" style="text-align:center;font-weight:800;margin-top:14px">Udara bersih, hidup lebih sehat</div></div>', unsafe_allow_html=True)

# ================= JELAJAHI DATA =================
elif page == "Jelajahi Data":
    with st.container(border=True):
        head("Peringkat Kota", f"Periode: {per.lower()}. Batang kiri = median PM2.5 ({U}); batang kanan = persen hari yang melewati batas WHO 15 {U}.")
        f1, f2, f3 = st.columns(3)
        pi = f1.selectbox("Pulau", ["Semua Pulau"] + ISL)
        od = f2.radio("Tampilkan", ["Tertinggi", "Terendah"], horizontal=True)
        n = f3.radio("Jumlah kota", [5, 10, 15], horizontal=True, index=1)
        d = cs if pi == "Semua Pulau" else cs[cs.island == pi]
        r = d.sort_values("med", ascending=(od == "Terendah")).head(n)
        r = r.assign(Kategori=cat(r.med).astype(str))
        order = list(r.city)[::-1]
        l, rr = st.columns(2)
        with l:
            fb = px.bar(r, x="med", y="city", orientation="h", color="Kategori", color_discrete_map=CM, text=r.med.round(1), category_orders={"city": order}, labels={"med": f"Median PM2.5 ({U})", "city": ""})
            fb.add_vline(x=15, line_dash="dash", line_color=INK, annotation_text="WHO 15")
            fb.update_traces(textposition="outside")
            fx(fb, 40 * n + 70, leg=None)
        with rr:
            fw = px.bar(r, x="who", y="city", orientation="h", color_discrete_sequence=["#6BB8A0"], text=r.who.round(0).astype(int).astype(str) + "%", category_orders={"city": order}, labels={"who": "% hari di atas batas WHO", "city": ""})
            fw.update_traces(textposition="outside")
            fw.update_xaxes(range=[0, 115])
            fx(fw, 40 * n + 70, leg=None)
    c1, c2 = st.columns(2)
    isd = f.groupby("island").agg(med=("pm2_5_mean", "median"), who=("exceeds_who_pm25", "mean")).reset_index().sort_values("med")
    isd["who"] *= 100
    with c1.container(border=True):
        head("Perbandingan Antarpulau", f"Median PM2.5 ({U}) tiap pulau.")
        fi = px.bar(isd, x="med", y="island", orientation="h", color="med", color_continuous_scale=["#9ED8B5", "#F3D55B", "#E4572E"], text=isd.med.round(1), labels={"med": f"Median PM2.5 ({U})", "island": ""})
        fi.update_traces(textposition="outside")
        fi.update_coloraxes(showscale=False)
        fx(fi, 320, leg=None)
    with c2.container(border=True):
        head("Seberapa Sering Melewati Batas WHO", "Persen hari-kota di atas 15 µg/m³ tiap pulau.")
        isd2 = isd.sort_values("who")
        fiw = px.bar(isd2, x="who", y="island", orientation="h", color_discrete_sequence=["#6BB8A0"], text=isd2.who.round(0).astype(int).astype(str) + "%", labels={"who": "% hari di atas batas WHO", "island": ""})
        fiw.update_traces(textposition="outside")
        fiw.update_xaxes(range=[0, 110])
        fx(fiw, 320, leg=None)
    top = f.nlargest(10, "pm2_5_mean")[["city", "date", "pm2_5_mean"]]
    with st.container(border=True):
        head("Kapan dan di Mana PM2.5 Tertinggi", f"10 hari dengan PM2.5 harian tertinggi pada periode ini ({U}).")
        t = top.iloc[0]
        note(f"Tertinggi: <b>{t.pm2_5_mean:,.0f} {U}</b> di <b>{t.city}</b> pada <b>{dt(t.date)}</b>, sekitar {t.pm2_5_mean / 15:.0f} kali batas harian WHO.")
        put(st.dataframe, top.rename(columns={"city": "Kota", "date": "Tanggal", "pm2_5_mean": f"PM2.5 ({U})"}), hide_index=True, column_config={"Tanggal": st.column_config.DateColumn(format="DD MMM YYYY"), f"PM2.5 ({U})": st.column_config.ProgressColumn(f"PM2.5 ({U})", min_value=0, max_value=float(top.pm2_5_mean.max()), format="%.0f")})

# ================= POLA WAKTU =================
elif page == "Pola Waktu":
    sel = st.multiselect("Pulau yang dibandingkan", ISL, default=[i for i in ["Jawa", "Kalimantan", "Sumatra"] if i in ISL])
    if not sel:
        st.info("Pilih minimal satu pulau.")
        st.stop()
    with st.container(border=True):
        head("Tren PM2.5 per Pulau", f"Median PM2.5 ({U}) semua kota di tiap pulau, memakai seluruh data.")
        g = st.radio("Rincian waktu", list(GR), horizontal=True, index=1)
        tline(series(df[df.island.isin(sel)], g, "island"), "island", g, h=360)
    with st.container(border=True):
        head("Bulan Apa Polusi Memuncak?", f"Median PM2.5 ({U}) menurut bulan dalam setahun, gabungan semua tahun.")
        pm = df[df.island.isin(sel)].groupby(["month", "island"], as_index=False).pm2_5_mean.median()
        pm["Bulan"] = pm.month.map(lambda x: MN[x - 1])
        fo = px.line(pm, x="Bulan", y="pm2_5_mean", color="island", markers=True, category_orders={"Bulan": MN}, color_discrete_sequence=LINES, labels={"pm2_5_mean": f"Median PM2.5 ({U})", "island": "Pulau"})
        fo.add_hline(y=15, line_dash="dash", line_color=CC[3], annotation_text="Batas harian WHO (15)", annotation_position="top left")
        fx(fo, 340)
        nm = df.groupby("month").pm2_5_mean.median()
        txt = f"Secara nasional puncak ada di bulan <b>{MN[nm.idxmax() - 1]}</b> ({nm.max():.1f} {U})."
        for i in sel:
            s = pm[pm.island == i]
            txt += f"<br>{i}: puncak di bulan {MN[int(s.loc[s.pm2_5_mean.idxmax(), 'month']) - 1]} ({s.pm2_5_mean.max():.1f} {U})."
        note(txt)
    with st.container(border=True):
        head("Episode Palangka Raya (Agustus–Oktober 2026)", f"Lonjakan PM2.5 Palangka Raya dibanding median seluruh kota ({U}). Skala logaritmik: tiap garis grid = 10 kali lipat.")
        g2 = st.radio("Rincian waktu", list(GR), horizontal=True, index=3, key="g2")
        pr = series(df[(df.city == "Palangka Raya") & (df.date >= "2026-01-01")], g2)
        na = series(df[df.date >= "2026-01-01"], g2)
        fe = go.Figure()
        fe.add_scatter(x=na.date, y=na.v, name="Median nasional", line=dict(color="#3B82C4", width=2))
        fe.add_scatter(x=pr.date, y=pr.v, name="Palangka Raya", line=dict(color=CC[3], width=2.4))
        fe.add_hline(y=15, line_dash="dash", line_color=INK, annotation_text="Batas WHO 15")
        fe.update_yaxes(type="log", title=f"PM2.5 ({U})")
        fe.update_xaxes(tickformat=TF[g2], rangeselector=dict(buttons=[dict(count=1, label="1 bln", step="month", stepmode="backward"), dict(count=3, label="3 bln", step="month", stepmode="backward"), dict(step="all", label="Semua")], bgcolor="#EAF5EE", activecolor="#BFE3CD"))
        fx(fe, 340, tip=True)
        ep = (df.city == "Palangka Raya") & (df.date >= "2026-08-01") & (df.date <= "2026-10-31")
        wo = df[~ep]
        m1, m2, m3 = st.columns(3)
        m1.metric(f"Rata-rata nasional ({U})", f"{df.pm2_5_mean.mean():.1f}", f"{wo.pm2_5_mean.mean() - df.pm2_5_mean.mean():+.1f} tanpa episode", delta_color="off")
        m2.metric(f"Median nasional ({U})", f"{df.pm2_5_mean.median():.1f}", f"{wo.pm2_5_mean.median() - df.pm2_5_mean.median():+.1f} tanpa episode", delta_color="off")
        m3.metric("Median Palangka Raya saat episode", f"{df[ep].pm2_5_mean.median():.0f} {U}")
        note("Episode ini menaikkan rata-rata nasional cukup terasa, tetapi median hampir tidak berubah. Dampaknya sangat besar di tingkat lokal, kecil di tingkat nasional.")

# ================= KENALI RISIKONYA =================
elif page == "Kenali Risikonya":
    l, r = st.columns([1.1, 1])
    with l.container(border=True):
        head("Sebaran Kategori US AQI", f"US AQI adalah indeks 0–500 tanpa satuan: makin tinggi makin berbahaya. Angka = persen hari-kota. Periode: {per.lower()}.")
        ck = st.selectbox("Kota", ["Semua kota"] + sorted(df.city.unique()))
        d = f if ck == "Semua kota" else f[f.city == ck]
        ac = d.aqi_cat.value_counts().reindex(AQL).fillna(0).reset_index()
        ac.columns = ["Kategori", "Hari"]
        fp = px.pie(ac, names="Kategori", values="Hari", hole=.6, color="Kategori", color_discrete_map=AQC, category_orders={"Kategori": AQL})
        fp.update_traces(texttemplate="%{percent:.1%}", sort=False, hovertemplate="%{label}<br>%{value:,} hari-kota<extra></extra>")
        fp.add_annotation(text=f"<b>{int(ac.Hari.sum()):,}</b><br>hari-kota", showarrow=False)
        fx(fp, 380, leg="v")
    with r.container(border=True):
        head("Cek Udara Kotamu", f"Median PM2.5 ({U}) 7 hari terakhir di data.")
        c = st.selectbox("Kota", sorted(df.city.unique()), index=sorted(df.city.unique()).index("Jakarta") if "Jakarta" in set(df.city) else 0, key="ck2")
        v = df[(df.city == c) & (df.date > dmax - pd.Timedelta(days=7))].pm2_5_mean.median()
        kk = int(cat([v]).codes[0])
        st.markdown(f'<div class="card warm"><div class="sub">{c}, per {dt(dmax)}</div><span class="badge" style="background:{CC[kk]}">{STAT[kk]}</span><div class="num" style="margin-top:8px">{v:.1f}<small>{U}</small></div><div class="msg" style="margin-top:10px">{STXT[kk]}</div></div>', unsafe_allow_html=True)
        st.write("")
        head("Panduan Kategori PM2.5", f"Rentang dalam {U}.")
        for i in range(5):
            st.markdown(f'<div style="display:flex;gap:10px;align-items:center;margin:6px 0"><span class="badge" style="background:{CC[i]};min-width:190px;text-align:center;font-size:.82rem;padding:4px 10px">{LB[i]}</span><span style="font-size:.85rem">{STXT[i]}</span></div>', unsafe_allow_html=True)

# ================= AKSI BERSAMA =================
else:
    im = f.groupby("island").pm2_5_mean.median().sort_values(ascending=False)
    mo = df.groupby("month").pm2_5_mean.median()
    e150 = df[df.pm2_5_mean > 150].groupby("city").size().sort_values(ascending=False)
    st.markdown("### Prioritas pengendalian berdasarkan data")
    a, b, c = st.columns(3)
    a.markdown(f'<div class="card good"><div class="ct">Wilayah prioritas</div>{im.index[0]} punya median tertinggi ({im.iloc[0]:.1f} {U}). Tiga kota teratas: {", ".join(cs.city.values[::-1][:3])}.</div>', unsafe_allow_html=True)
    b.markdown(f'<div class="card sun"><div class="ct">Waktu kritis</div>Bulan {MN[mo.idxmax() - 1]} adalah puncak nasional ({mo.max():.1f} {U}). Fokuskan imbauan dan pemantauan menjelang bulan ini.</div>', unsafe_allow_html=True)
    c.markdown(f'<div class="card bad"><div class="ct">Siaga episode akut</div>' + (f"{e150.index[0]} mencatat {e150.iloc[0]} hari di atas 150 {U}. Siapkan protokol darurat sebelum musim kemarau." if len(e150) else "Tidak ada hari di atas 150 µg/m³.") + "</div>", unsafe_allow_html=True)
    st.write("")
    st.markdown("### Yang bisa dilakukan warga")
    x = st.columns(4)
    for col, (t, s) in zip(x, [("Kurangi kendaraan pribadi", "Naik transportasi umum, sepeda, atau jalan kaki untuk jarak dekat."), ("Tanam pohon dan jaga ruang hijau", "Vegetasi membantu menyaring partikel di sekitar rumah."), ("Hindari bakar sampah", "Pembakaran terbuka langsung menaikkan PM2.5 di sekitar."), ("Cek udara sebelum olahraga", "Lihat kategori kotamu di menu Kenali Risikonya.")]):
        col.markdown(f'<div class="card"><div class="ct">{t}</div><div style="font-size:.88rem">{s}</div></div>', unsafe_allow_html=True)
    st.caption("Keterbatasan: data estimasi model CAMS/Open-Meteo, bukan pengukuran langsung stasiun darat. Gunakan untuk membaca pola wilayah dan waktu, bukan paparan individu.")
