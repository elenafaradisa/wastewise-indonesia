"""Komponen bersama + design system WasteWise (CSS terpusat di sini)."""
import inspect
import re
from pathlib import Path
import plotly.express as px
import streamlit as st
from PIL import Image
from data_access import sumber_data

JUDUL_TAB = "WasteWise | Indonesia Data Studio"
LAMA, BARU = "#4169A8", "#A88BC4"   # definisi data 2020-2022 vs 2023-2024
TIDAK_ADA = "tidak ada di data SIPSN"
TANGGAL_AKSES = "5 Desember 2026"   # tanggal 25 file Excel diunduh dari SIPSN (docs/sumber_data.md)
NAVY, BIRU, SOFT = "#202B46", "#4169A8", "#8DA9D2"
ORANYE, PEACH, LAV, TEAL = "#F1A77F", "#F5D8BC", "#A88BC4", "#6D9B9B"
ABU, TEKS2, BORDER = "#B9BDC7", "#7B8190", "#E8E5DF"
SKALA = [[0, "#E6EEF8"], [0.5, SOFT], [1, "#2F4E9A"]]
PALET = [BIRU, ORANYE, LAV, TEAL, SOFT, PEACH]
AKSEN = {"cobalt": (BIRU, "#DCE6F4"), "apricot": (ORANYE, "#FBE6D6"),
         "lavender": (LAV, "#E9E0F2"), "teal": (TEAL, "#DDEBEB")}
JENIS = ["Sisa Makanan", "Kayu Ranting", "Kertas/Karton", "Plastik", "Logam",
         "Kain", "Karet/Kulit", "Kaca", "Lainnya"]
NAV = [("Beranda.py", "Beranda", ":material/home:"),
       ("pages/1_Peringkat.py", "Peringkat", ":material/emoji_events:"),
       ("pages/2_Rapor_Kota_Saya.py", "Rapor Kota Saya", ":material/location_on:"),
       ("pages/3_Kualitas_Data.py", "Kualitas Data", ":material/verified_user:"),
       ("pages/4_Tren.py", "Tren", ":material/trending_up:"),
       ("pages/5_Tipologi.py", "Tipologi", ":material/widgets:"),
       ("pages/6_Skenario.py", "Skenario", ":material/tune:"),
       ("pages/7_Prediksi.py", "Prediksi", ":material/psychology:")]

px.defaults.template = "plotly_white"
px.defaults.color_discrete_sequence = PALET

# Logo: tiga daun (navy, cobalt, apricot). Satu definisi bentuk -> dipakai untuk SVG sidebar dan favicon.
_DAUN = [(NAVY, (6, 30), [(6, 12), (20, 4), (36, 4)], [(36, 22), (26, 32), (6, 30)], 1.0),
         (BIRU, (18, 36), [(18, 20), (30, 12), (44, 14)], [(44, 30), (36, 40), (18, 36)], .9),
         (ORANYE, (30, 40), [(32, 26), (42, 18), (56, 22)], [(54, 36), (44, 44), (30, 40)], .9)]

def _svg_logo(lebar=52):
    d = ""
    for warna, p0, a, b, op in _DAUN:
        j = lambda ps: " ".join(f"{x},{y}" for x, y in ps)
        d += f'<path d="M{p0[0]} {p0[1]}C{j(a)}C{j(b)}z" fill="{warna}" opacity="{op}"/>'
    return f'<svg width="{lebar}" height="{lebar * 52 // 64}" viewBox="0 0 64 52">{d}</svg>'

LOGO = _svg_logo()

@st.cache_resource
def favicon():
    """Favicon dibuat dari bentuk daun yang sama (tanpa file gambar)."""
    from PIL import ImageDraw
    S, ss = 128, 4
    im = Image.new("RGBA", (S * ss, S * ss), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([0, 0, S * ss - 1, S * ss - 1], radius=int(S * ss * .22), fill="#F7F6F2")
    k, ox, oy = S * ss * .9 / 56, S * ss * .05 - 4 * S * ss * .9 / 56, S * ss * .5 - 24 * S * ss * .9 / 56
    def bez(p0, c, n=30):
        pts = [p0] + c
        return [tuple((1-t)**3*pts[0][i] + 3*(1-t)**2*t*pts[1][i] + 3*(1-t)*t**2*pts[2][i] + t**3*pts[3][i] for i in (0, 1))
                for t in [j / n for j in range(n + 1)]]
    for warna, p0, a, b, _ in _DAUN:
        up = bez(p0, a); lo = bez(up[-1], b)
        dr.polygon([(x * k + ox, y * k + oy) for x, y in up + lo], fill=warna)
    return im.resize((S, S), Image.LANCZOS)

DEKOR = f"""<svg class="ww-deco" width="360" height="190" viewBox="0 0 360 190">
<path d="M10 190C30 80 110 10 210 4c10 90-60 170-200 186z" fill="{SOFT}" opacity=".55"/>
<path d="M120 190C140 90 220 20 350 30c-20 90-90 160-230 160z" fill="{ORANYE}" opacity=".45"/></svg>"""

CSS = f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');
html,body,.stApp,[data-testid="stMarkdownContainer"]{{font-family:Inter,sans-serif;color:{NAVY}}}
.stApp{{background:#F3F1EC}}
h1,h2,h3,.ww-h{{font-family:'Plus Jakarta Sans',sans-serif!important;color:{NAVY};letter-spacing:-.01em}}
[data-testid="stHeader"]{{background:transparent}}
.block-container{{padding-top:2rem;padding-left:2.5rem;padding-right:2.5rem;max-width:none}}
[data-testid="stSidebar"]{{background:#FBFAF7;border-right:1px solid {BORDER}}}
[data-testid="stSidebar"][data-collapsed="false"]{{width:240px!important;min-width:240px!important;max-width:240px!important}}
[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"] *{{color:{NAVY}}}
[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"] [data-testid="stIconMaterial"]{{color:{BIRU}!important}}
[data-testid="stExpandSidebarButton"],[data-testid="stSidebarCollapseButton"] button{{color:{NAVY}!important;background:#fff!important;border:1px solid {BORDER}!important;border-radius:10px!important;box-shadow:0 1px 4px rgba(32,43,70,.12)}}
[data-testid="stExpandSidebarButton"] *,[data-testid="stSidebarCollapseButton"] button *{{color:{NAVY}!important}}
[data-testid="stSidebarCollapseButton"]{{visibility:visible!important;opacity:1!important}}
[data-testid="stSidebarNav"]{{display:none}}
[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"]{{border-radius:12px;padding:.5rem .8rem;color:{NAVY};font-family:'Plus Jakarta Sans',sans-serif}}
[data-testid="stSidebar"] a[data-testid="stPageLink-NavLink"]:hover{{background:#EEF3FA}}
[data-testid="stSidebar"] a[aria-current="page"]{{background:#DCE6F4!important;color:{BIRU}!important;font-weight:700}}
.ww-side-foot{{margin-top:2rem;padding-top:1rem;border-top:1px solid {BORDER};font-size:.8rem;color:{TEKS2}}}
.hero{{position:relative;padding:.2rem 0 1rem}} .hero h1{{font-size:2.8rem;line-height:1.05;font-weight:800;max-width:560px;margin:.2rem 0 .6rem;padding:0}}
.hero p{{max-width:560px;color:{NAVY};margin:0}} .ww-deco{{position:absolute;right:0;top:-1rem;pointer-events:none}}
.kicker{{color:{BIRU};font-size:.78rem;letter-spacing:.08em;font-weight:700}}
div[class*="st-key-card"]{{background:#fff;border:1px solid #E3DFD6;border-radius:16px;padding:.8rem 1rem;box-shadow:0 1px 3px rgba(32,43,70,.06);transition:box-shadow .2s}}
div[class*="st-key-card"]:hover{{box-shadow:0 6px 18px rgba(32,43,70,.09)}}
.pill{{display:inline-block;background:#EFEDE7;color:{TEKS2};border-radius:99px;padding:.1rem .6rem;font-size:.75rem}}
.banner{{border-radius:12px;padding:.7rem 1rem;margin:1rem 0;font-size:.9rem}}
.banner.info{{background:#E3ECF8}} .banner.info b{{color:{BIRU}}} .banner.warn{{background:#FBEBDD;border-left:4px solid {ORANYE}}}
.stDownloadButton button,.stButton button{{background:{BIRU};color:#fff;border:0;border-radius:10px}}
.stDownloadButton button *,.stButton button *{{color:#fff!important}} .stDownloadButton button:hover,.stButton button:hover{{background:#2F4E9A}}
[data-testid="stDataFrame"]{{border:1px solid {BORDER};border-radius:12px;overflow:hidden}}

[data-testid="stWidgetLabel"] p{{font-size:.76rem;font-weight:600;color:{TEKS2}}}
div[data-baseweb="select"]>div{{border-radius:10px;border-color:{BORDER};min-height:42px;background:#fff}}
div[class*="st-key-card_filter"]{{background:#EEF2F8;border-color:#D5DFEE;padding:.7rem 1rem .3rem;box-shadow:none}}
.hero.small h1{{font-size:2rem;margin:.1rem 0 .3rem}} .hero.small .ww-deco{{width:200px;opacity:.7}} .hero.small p{{color:{TEKS2}}}
.badge{{display:inline-block;border-radius:99px;padding:.15rem .7rem;font-size:.78rem;font-weight:600}}
.empty{{text-align:center;color:{TEKS2};padding:2rem;border:1px dashed {BORDER};border-radius:14px;background:#fff}}
.cap{{color:{TEKS2};font-size:.8rem}}
.ww-ket{{display:flex;align-items:center;height:42px;margin-bottom:1rem;color:{TEKS2};font-size:.88rem;line-height:1.3}}
[data-testid="stExpander"]{{background:#fff;border:1px solid #E3DFD6;border-radius:14px}}
[data-testid="stExpander"] details,[data-testid="stExpander"] summary{{background:#fff!important;color:{NAVY}!important;border-radius:14px}}
[data-testid="stExpander"] summary:hover{{background:#EEF2F8!important}}
.st-key-ww_batasan [data-testid="stExpander"]{{border:1px solid #F1C9A8;border-left:5px solid {ORANYE};background:#FDF3EA}}
.st-key-ww_batasan [data-testid="stExpander"] details,.st-key-ww_batasan [data-testid="stExpander"] summary{{background:#FDF3EA!important}}
.st-key-ww_batasan [data-testid="stExpander"] summary:hover{{background:#FBE6D6!important}}
.st-key-ww_batasan summary p{{font-weight:700!important;font-size:.95rem}} .st-key-ww_batasan summary [data-testid="stIconMaterial"]{{color:#D9822B!important}}
[data-testid="stExpander"] summary *,[data-testid="stExpander"] [data-testid="stExpanderDetails"] *{{color:{NAVY}!important}}
.kpi{{background:#fff;border:1px solid #E3DFD6;box-shadow:0 1px 3px rgba(32,43,70,.06);border-radius:16px;padding:.85rem 1rem;height:124px;display:flex;flex-direction:column;justify-content:space-between;transition:box-shadow .2s}}
.kpi:hover{{box-shadow:0 4px 14px rgba(32,43,70,.08)}}
.kpi-h{{display:flex;align-items:center;gap:.55rem}} .kpi-i{{width:32px;height:32px;border-radius:9px;display:flex;align-items:center;justify-content:center;font-size:.95rem;flex:none}}
.ms{{font-family:'Material Symbols Rounded';font-weight:normal;font-style:normal;font-size:20px;line-height:1;letter-spacing:normal;text-transform:none;white-space:nowrap;direction:ltr;-webkit-font-feature-settings:'liga';font-feature-settings:'liga';-webkit-font-smoothing:antialiased}}
.kpi-l{{font-weight:600;font-size:.85rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.kpi-v{{font-size:1.75rem;font-weight:700;line-height:1.1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;text-align:center}}
.kpi-v small{{font-size:.85rem;font-weight:500;color:{TEKS2};margin-left:.3rem}}
.kpi-s{{color:{TEKS2};font-size:.78rem;line-height:1.25;text-align:center;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}}
.sec{{display:flex;align-items:center;gap:.6rem;margin:.1rem 0 .2rem;border-left:4px solid {BIRU};padding-left:.65rem}} .sec-t{{font-family:'Plus Jakarta Sans',sans-serif;font-weight:700;font-size:1.12rem;color:{NAVY}}}
.sec-s{{color:{TEKS2};font-size:.84rem;margin:0 0 .6rem;padding-left:calc(4px + .65rem)}}
.legend{{display:flex;flex-wrap:wrap;gap:.4rem 1.1rem;background:#FBFAF7;border:1px solid {BORDER};border-radius:10px;padding:.45rem .8rem;margin:.3rem 0 .4rem;font-size:.8rem}}
.legend b{{color:{NAVY}}} .chip{{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:.35rem;vertical-align:-1px;border:1px solid rgba(32,43,70,.18)}}
.ln{{display:inline-block;width:22px;border-top:2px solid {NAVY};margin-right:.35rem;vertical-align:3px}} .ln.dot{{border-top-style:dotted}}
[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] p,.stCaption,details summary p,.stButton button,.stDownloadButton button,label p{{font-family:Inter,sans-serif!important}}
.ww-logo{{display:flex;align-items:center;gap:.7rem;margin:.1rem 0 1.3rem}} .ww-logo .t b{{font-family:'Plus Jakarta Sans';font-size:1.45rem;display:block;line-height:1.05}}
.ww-logo .t span{{display:block;font-size:.72rem;letter-spacing:.14em;font-weight:700}} .ww-logo .t small{{color:{TEKS2};letter-spacing:.12em;font-size:.64rem}}
@media (max-width:900px){{.hero h1{{font-size:2rem!important}} .ww-deco{{display:none}} .block-container{{padding-left:1rem;padding-right:1rem}}}}
</style>"""

def num(x, d=2):
    if x is None or x != x:
        return TIDAK_ADA
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")

def juta_ton(x, d=2):
    return f"{num(x, d)} juta ton" if x == x and x is not None else TIDAK_ADA

def persen(x, d=1):
    return f"{num(x, d)}%" if x == x and x is not None else TIDAK_ADA

def _md(t):
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)

def _aktif():
    for fr in inspect.stack()[1:6]:
        nama = Path(fr.filename).name
        for i, (path, _, _) in enumerate(NAV):
            if Path(path).name == nama:
                return i + 1
    return 0

def sidebar(aktif=0):
    with st.sidebar:
        st.markdown(f'<div class="ww-logo">{LOGO}<div class="t"><b>WasteWise</b><span>INDONESIA</span><small>DATA STUDIO</small></div></div>',
                    unsafe_allow_html=True)
        with st.container(key="ww_nav"):
            for path, nama, ikon in NAV:
                st.page_link(path, label=nama, icon=ikon)
        if aktif:
            st.markdown(f"<style>.st-key-ww_nav>div:nth-child({aktif}) a{{background:#DCE6F4!important;color:{BIRU}!important;font-weight:700}}"
                        f".st-key-ww_nav>div:nth-child({aktif}) a *{{color:{BIRU}!important}}</style>", unsafe_allow_html=True)
        st.markdown('<div class="ww-side-foot"><b>SIPSN KLHK</b><br>Sumber Data<br><br>v1.0.0</div>', unsafe_allow_html=True)

def setup(judul, ikon="♻️", kicker="WASTEWISE DATA STUDIO", deskripsi="", tab=None, hero=False):
    st.set_page_config(page_title=JUDUL_TAB, page_icon=favicon(), layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)
    sidebar(_aktif())
    st.markdown(f'<div class="hero{"" if hero else " small"}">{DEKOR}<div class="kicker">{kicker}</div><h1>{judul}</h1>'
                f'{f"<p>{deskripsi}</p>" if deskripsi else ""}</div>', unsafe_allow_html=True)

_n = [0]
def kartu():
    """Kartu putih berborder (dipakai sebagai chart/section container)."""
    _n[0] += 1
    return st.container(border=True, key=f"card_{_n[0]}")

def section(judul, n=None, sub=None):
    pill = f'<span class="pill">{n}</span>' if n else ""
    st.markdown(f'<div class="sec"><span class="sec-t">{judul}</span>{pill}</div>'
                + (f'<div class="sec-s">{sub}</div>' if sub else ""), unsafe_allow_html=True)

def kpi(label, nilai, satuan="", ikon="bar_chart", warna="cobalt"):
    """ikon = nama Material Symbols (mis. 'scale', 'location_on'); lihat fonts.google.com/icons."""
    solid, pastel = AKSEN[warna]
    ik = f'<span class="ms">{ikon}</span>' if re.fullmatch(r"[a-z0-9_]+", str(ikon)) else ikon
    m = re.fullmatch(r"([+\-−]?[\d.,]+)\s+(.+)", str(nilai))   # "355 dari 475" -> 355 besar, "dari 475" kecil abu
    nilai = f"{m[1]}<small>{m[2]}</small>" if m else nilai
    st.markdown(f'<div class="kpi"><div class="kpi-h"><span class="kpi-i" style="background:{pastel};color:{solid}">{ik}</span>'
                f'<span class="kpi-l">{label}</span></div><div class="kpi-v">{nilai}</div><div class="kpi-s">{satuan}</div></div>',
                unsafe_allow_html=True)

def warna_legend(items, judul="Warna"):
    """items: [(hex_atau_'garis'/'putus', penjelasan)]"""
    h = ""
    for k, t in items:
        mark = '<span class="ln"></span>' if k == "garis" else '<span class="ln dot"></span>' if k == "putus" else f'<span class="chip" style="background:{k}"></span>'
        h += f"<span>{mark}{t}</span>"
    st.markdown(f'<div class="legend"><b>{judul}:</b>{h}</div>', unsafe_allow_html=True)

def intinya(teks):
    st.markdown(f'<div class="banner info" style="margin:.2rem 0 .5rem"><b>Intinya</b> &nbsp;{_md(teks)}</div>', unsafe_allow_html=True)

def plot(fig, tinggi=None):
    if tinggi:
        gaya(fig, tinggi)
    st.plotly_chart(fig, width="stretch", theme=None, config={"displayModeBar": False})

def kmetric(col, label, nilai, satuan="", ikon="bar_chart", warna="cobalt"):
    """KPI di dalam kolom (pengganti st.metric)."""
    with col:
        kpi(label, nilai, satuan, ikon, warna)

def kpi_row(items):
    """items: [(label, nilai, satuan, ikon, warna), ...] -> satu baris kartu sama tinggi."""
    for col, it in zip(st.columns(len(items)), items):
        kmetric(col, *it)
    st.write("")

def ket_filter(col, teks):
    """Keterangan di samping kotak pilihan, sejajar tengah dengan kotaknya (pakai kolom vertical_alignment="bottom")."""
    col.markdown(f'<div class="ww-ket">{teks}</div>', unsafe_allow_html=True)

def filter_panel():
    """Wadah filter seragam; pakai: with filter_panel(): ..."""
    _n[0] += 1
    return st.container(border=True, key=f"card_filter_{_n[0]}")

def badge(teks, warna="cobalt"):
    solid, pastel = AKSEN[warna]
    return f'<span class="badge" style="background:{pastel};color:{solid}">{teks}</span>'

def kosong(teks="Tidak ada data untuk pilihan ini."):
    st.markdown(f'<div class="empty">{teks}<br><small>{TIDAK_ADA}</small></div>', unsafe_allow_html=True)

def tabel(df, desimal=None, tinggi=None, na="tidak ada di data SIPSN"):
    """Tabel seragam: angka berformat Indonesia, nilai kosong berlabel (bukan nol)."""
    desimal = desimal or {}
    df = df.reset_index(drop=True)
    sty = df.style.format(na_rep=na)
    if desimal:
        sty = sty.format({c: (lambda v, d=d: num(v, d)) for c, d in desimal.items() if c in df.columns}, na_rep=na)
        sty = sty.set_properties(subset=[c for c in desimal if c in df.columns], **{"text-align": "right"})
    kw = {"height": tinggi} if tinggi else {}
    st.dataframe(sty, hide_index=True, width="stretch", **kw)

def unduh(df, nama, label=None):
    st.download_button(label or f"Unduh {nama}.csv", df.to_csv(index=False).encode("utf-8"),
                       f"{nama}.csv", "text/csv", key=f"dl_{nama}", width="stretch")

def batasan():
    """Kotak batasan data (sama di semua halaman)."""
    with st.container(key="ww_batasan"), st.expander("Batasan yang perlu diingat", icon=":material/report:"):
        st.markdown(
            "- Angka timbulan sebagian bisa berupa estimasi daerah, bukan pengukuran langsung.\n"
            "- Perubahan persen terkelola dari 2022 ke 2023 bertepatan dengan perubahan struktur data, "
            "jadi kemungkinan perubahan pelaporan, bukan kinerja.\n"
            "- Pengelompokan dan skenario hanya mencakup daerah dengan komposisi sampah yang valid; "
            "daerah lain bisa berbeda secara sistematis.\n"
            "- Hasil dibaca sebagai pola dan asosiasi, bukan sebab-akibat.")

def info(label, teks):
    st.markdown(f'<div class="banner info"><b>{label}</b> &nbsp;|&nbsp; {_md(teks)}</div>', unsafe_allow_html=True)

def peringatan(teks, **_):
    st.markdown(f'<div class="banner warn">{_md(teks)}</div>', unsafe_allow_html=True)

def cara_membaca(teks):
    """Lama: kotak biru terpisah. Sekarang isinya masuk ke batasan(cara=...); dipertahankan agar kode lama tetap jalan."""
    info("Cara membaca dan keterbatasan", teks)

def footer():
    st.markdown(f'<div style="color:{TEKS2};font-size:.8rem;margin-top:1.5rem">Sumber: SIPSN KLHK (diakses {TANGGAL_AKSES}) · '
                f'Pengolahan: tim WasteWise · Data dibaca dari {sumber_data()}</div>', unsafe_allow_html=True)

def gaya(fig, tinggi=380):
    fig.update_layout(separators=",.", height=tinggi, template="plotly_white", colorway=PALET,
                      paper_bgcolor="#fff", plot_bgcolor="#fff", margin=dict(l=10, r=10, t=56, b=10),
                      font=dict(family="Inter, sans-serif", size=13, color=NAVY),
                      hoverlabel=dict(bgcolor=NAVY, font_color="#fff", font_family="Inter"),
                      legend=dict(orientation="h", y=-0.22, x=0, font=dict(color=NAVY), bgcolor="rgba(0,0,0,0)"))
    for ax in (fig.update_xaxes, fig.update_yaxes):
        ax(gridcolor="#EFEDE7", zeroline=False, tickfont=dict(color=NAVY), title_font=dict(color=NAVY))
    return fig

def pilih_tahun(df, kolom="tahun", key=None):
    th = sorted(df[kolom].dropna().unique())
    return st.selectbox("Tahun", th, index=len(th) - 1, key=key)