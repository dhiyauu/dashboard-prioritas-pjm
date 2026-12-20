import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(page_title="PJM | Electricity Load Analytics", page_icon="⚡", layout="wide", initial_sidebar_state="expanded")
DATA = Path(__file__).parent / "data"

@st.cache_data
def load_csv(filename):
    path = DATA / filename
    if not path.exists():
        return pd.DataFrame()
    try:
        return pd.read_csv(path)
    except Exception:
        return pd.DataFrame()

topsis = load_csv("hasil_topsis_tahap3.csv")
electre = load_csv("hasil_electre_tahap3.csv")
top2 = load_csv("hasil_top2_sensitivitas.csv")
corr = load_csv("hasil_korelasi_sensitivitas.csv")
sens = load_csv("hasil_sensitivitas_topsis.csv")
spearman = load_csv("perbandingan_peringkat_spearman.csv")
verify = load_csv("hasil_verifikasi_spearman.csv")

# Visual theme inspired by the supplied Power BI reference.
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] {font-family: Inter, sans-serif;}
.stApp {background:#f3f6fb;}
.block-container {padding-top:1.25rem; padding-bottom:2rem; max-width:1500px;}
section[data-testid="stSidebar"] {background:linear-gradient(180deg,#123d68 0%,#0d3156 100%);}
section[data-testid="stSidebar"] * {color:#fff !important;}
section[data-testid="stSidebar"] [data-testid="stRadio"] label {padding:7px 10px; border-radius:8px;}
.hero {background:linear-gradient(105deg,#0d3b68,#1765a6); padding:22px 26px; border-radius:15px; color:white; margin-bottom:18px; box-shadow:0 5px 16px #173b601c;}
.hero h1 {font-size:27px; font-weight:800; margin:0 0 5px 0; color:white;}
.hero p {margin:0; color:#dcecff; font-size:13px;}
.sectionbar {background:#155b98; color:white; font-weight:700; padding:10px 15px; border-radius:9px; margin:14px 0 12px 0;}
.kpi {background:white; border:1px solid #e3eaf3; border-radius:13px; padding:15px 17px; min-height:108px; box-shadow:0 3px 10px #163a5a0b;}
.kpi-label {color:#65758b; font-size:12px; font-weight:600;}
.kpi-value {color:#123d68; font-size:25px; font-weight:800; margin-top:7px;}
.kpi-note {color:#18845b; font-size:11px; margin-top:3px;}
.panel {background:white; border:1px solid #e3eaf3; border-radius:13px; padding:16px 18px; box-shadow:0 3px 10px #163a5a0b;}
.small-note {color:#65758b; font-size:12px;}
div[data-testid="stDataFrame"] {background:white;}
footer {visibility:hidden;}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("<div style='font-size:28px;font-weight:800;line-height:1.15'>⚡ PJM<br>LOAD ANALYTICS</div><div style='font-size:11px;color:#c7def4;margin:8px 0 22px'>FORECASTING & DECISION SUPPORT</div>", unsafe_allow_html=True)
    page = st.radio("NAVIGASI DASHBOARD", ["Executive Overview", "TOPSIS Ranking", "ELECTRE I Analysis", "Sensitivity Analysis", "Decision & Recommendation"], label_visibility="visible")
    st.markdown("---")
    st.caption("Tugas Besar Sistem Pendukung Keputusan")
    st.caption("Metode: AHP · TOPSIS · ELECTRE I")

st.markdown("<div class='hero'><h1> P J M  E L E C T R I C I T Y  L O A D  A N A L Y T I C S</h1><p>Dashboard prioritas penanganan beban puncak listrik pada enam zona PJM</p></div>", unsafe_allow_html=True)

# Helper for KPI cards
def kpi(col, label, value, note=""):
    col.markdown(f"<div class='kpi'><div class='kpi-label'>{label}</div><div class='kpi-value'>{value}</div><div class='kpi-note'>{note}</div></div>", unsafe_allow_html=True)

def section(text):
    st.markdown(f"<div class='sectionbar'>{text}</div>", unsafe_allow_html=True)

if page == "Executive Overview":
    c = st.columns(4)
    kpi(c[0], "ZONA YANG DIANALISIS", "6", "AEP · COMED · DAYTON · DOM · DUQ · PJME")
    kpi(c[1], "PRIORITAS UTAMA", "PJME", "Peringkat 1 berdasarkan TOPSIS")
    kpi(c[2], "PRIORITAS KEDUA", "DOM", "Peringkat 2 berdasarkan TOPSIS")
    kpi(c[3], "STABILITAS TOP 2", "9 / 9", "Dua prioritas teratas tetap sama")
    section("EXECUTIVE DECISION OVERVIEW")
    left, right = st.columns([1.55, 1])
    with left:
        st.markdown("<div class='panel'>", unsafe_allow_html=True)
        st.subheader("TOPSIS – Nilai Preferensi per Zona")
        if not topsis.empty and {"Zona", "Nilai_Preferensi"}.issubset(topsis.columns):
            t = topsis.sort_values("Peringkat") if "Peringkat" in topsis else topsis.sort_values("Nilai_Preferensi", ascending=False)
            fig = px.bar(t, x="Zona", y="Nilai_Preferensi", text="Nilai_Preferensi", color="Nilai_Preferensi", color_continuous_scale=["#b9d5ee", "#155b98"])
            fig.update_traces(texttemplate="%{text:.3f}", textposition="outside", marker_line_width=0)
            fig.update_layout(height=330, margin=dict(l=5,r=5,t=10,b=5), coloraxis_showscale=False, plot_bgcolor="white", paper_bgcolor="white", xaxis_title="Zona", yaxis_title="Nilai preferensi")
            st.plotly_chart(fig, use_container_width=True)
        else: st.info("Data TOPSIS belum tersedia.")
        st.markdown("</div>", unsafe_allow_html=True)
    with right:
        st.markdown("<div class='panel'>", unsafe_allow_html=True)
        st.subheader("Key Insights")
        st.success("PJME menempati prioritas pertama berdasarkan TOPSIS.")
        st.success("DOM menempati prioritas kedua dan termasuk kernel ELECTRE I.")
        st.info("PJME dan DOM tetap menjadi dua prioritas teratas dalam seluruh 9 skenario sensitivitas.")
        st.metric("AHP Consistency Ratio", "0,0490", "Memenuhi batas CR < 0,10")
        st.markdown("</div>", unsafe_allow_html=True)
    section("RINGKASAN HASIL PERHITUNGAN")
    a,b = st.columns(2)
    with a:
        st.markdown("**Hasil TOPSIS**")
        if not topsis.empty: st.dataframe(topsis.sort_values("Peringkat"), use_container_width=True, hide_index=True)
    with b:
        st.markdown("**Hasil ELECTRE I**")
        if not electre.empty: st.dataframe(electre, use_container_width=True, hide_index=True)

elif page == "TOPSIS Ranking":
    section("TOPSIS – ALTERNATIVE PRIORITY RANKING")
    st.write("TOPSIS menghasilkan nilai preferensi untuk membandingkan prioritas penanganan pada setiap zona.")
    if not topsis.empty:
        t = topsis.sort_values("Peringkat")
        fig = px.bar(t, x="Zona", y="Nilai_Preferensi", text="Nilai_Preferensi", color="Nilai_Preferensi", color_continuous_scale="Blues")
        fig.update_traces(texttemplate="%{text:.4f}", textposition="outside")
        fig.update_layout(height=400, coloraxis_showscale=False, plot_bgcolor="white", paper_bgcolor="white", yaxis_title="Nilai preferensi", xaxis_title="Zona")
        st.plotly_chart(fig, use_container_width=True)
        st.subheader("Detail nilai dan peringkat")
        st.dataframe(t, use_container_width=True, hide_index=True)
    else: st.warning("File hasil TOPSIS belum ditemukan.")

elif page == "ELECTRE I Analysis":
    section("ELECTRE I – OUTRANKING & KERNEL")
    st.info("ELECTRE I menghasilkan himpunan kernel (alternatif yang tidak didominasi dalam relasi outranking), bukan urutan peringkat lengkap.")
    if not electre.empty:
        l,r = st.columns([1.25,1])
        with l: st.dataframe(electre, use_container_width=True, hide_index=True)
        with r:
            if {"Zona","Outranking_Keluar","Outranking_Masuk"}.issubset(electre.columns):
                e = electre.melt(id_vars="Zona", value_vars=["Outranking_Keluar","Outranking_Masuk"], var_name="Relasi", value_name="Jumlah")
                fig = px.bar(e, x="Zona", y="Jumlah", color="Relasi", barmode="group", color_discrete_sequence=["#1765a6","#f0a43a"])
                fig.update_layout(height=330, plot_bgcolor="white", paper_bgcolor="white", margin=dict(t=15,b=5))
                st.plotly_chart(fig, use_container_width=True)
        if "Status" in electre.columns:
            kernels = electre.loc[electre["Status"].astype(str).str.contains("Kernel", case=False, na=False), "Zona"].tolist()
            st.success("Alternatif yang termasuk kernel: " + (", ".join(kernels) if kernels else "Tidak teridentifikasi"))
    else: st.warning("File hasil ELECTRE I belum ditemukan.")
    if not verify.empty:
        with st.expander("Lihat perbandingan peringkat TOPSIS dan net flow ELECTRE"):
            st.dataframe(verify, use_container_width=True, hide_index=True)

elif page == "Sensitivity Analysis":
    section("SENSITIVITY & ROBUSTNESS TEST")
    c1,c2 = st.columns(2)
    kpi(c1,"JUMLAH SKENARIO","9","Bobot awal dan perubahan ±20%")
    kpi(c2,"KONSISTENSI TOP 2","100%","PJME dan DOM tetap berada di posisi teratas")
    if not corr.empty:
        st.subheader("Korelasi peringkat terhadap kondisi awal")
        if {"Skenario","Spearman"}.issubset(corr.columns):
            fig = px.bar(corr, x="Skenario", y="Spearman", color="Spearman", color_continuous_scale="Blues", text="Spearman")
            fig.update_traces(texttemplate="%{text:.3f}", textposition="outside")
            fig.update_layout(height=390, yaxis_range=[0,1.08], coloraxis_showscale=False, xaxis_tickangle=-35, plot_bgcolor="white", paper_bgcolor="white")
            st.plotly_chart(fig, use_container_width=True)
        st.dataframe(corr, use_container_width=True, hide_index=True)
    if not top2.empty:
        st.subheader("Dua zona prioritas pada setiap skenario")
        st.dataframe(top2, use_container_width=True, hide_index=True)
    if not sens.empty:
        with st.expander("Rincian seluruh nilai TOPSIS pada skenario sensitivitas"):
            st.dataframe(sens, use_container_width=True, hide_index=True)
    if not spearman.empty:
        with st.expander("Perbandingan peringkat TOPSIS dan ELECTRE"):
            st.dataframe(spearman, use_container_width=True, hide_index=True)

elif page == "Decision & Recommendation":
    section("FINAL DECISION & RECOMMENDATION")
    x,y = st.columns(2)
    with x:
        st.markdown("<div class='panel'><div style='color:#60758b;font-size:12px'>PRIORITAS PERTAMA</div><div style='font-size:36px;font-weight:800;color:#155b98'>01 · PJME</div><p>Zona dengan nilai preferensi TOPSIS tertinggi.</p></div>", unsafe_allow_html=True)
    with y:
        st.markdown("<div class='panel'><div style='color:#60758b;font-size:12px'>PRIORITAS KEDUA</div><div style='font-size:36px;font-weight:800;color:#155b98'>02 · DOM</div><p>Zona dengan nilai preferensi TOPSIS tertinggi kedua.</p></div>", unsafe_allow_html=True)
    st.subheader("Rekomendasi")
    st.markdown("""
    1. **Memprioritaskan zona PJME** untuk penanganan beban puncak.
    2. **Menempatkan zona DOM sebagai prioritas kedua**.
    3. Mempertahankan kedua zona tersebut sebagai fokus awal karena hasilnya konsisten pada seluruh sembilan skenario sensitivitas.
    """)
    st.warning("Batasan interpretasi: nilai ramalan beban puncak yang digunakan berasal dari jendela uji 168 jam (7 hari), bukan proyeksi puncak tahunan. Hasil ini merupakan dukungan pengambilan keputusan dan tetap perlu dipertimbangkan bersama kondisi operasional aktual.")

st.markdown("---")
st.markdown("<div style='text-align:center;color:#718096;font-size:11px'>PJM ELECTRICITY LOAD ANALYTICS · SISTEM PENDUKUNG KEPUTUSAN · AHP | TOPSIS | ELECTRE I</div>", unsafe_allow_html=True)
