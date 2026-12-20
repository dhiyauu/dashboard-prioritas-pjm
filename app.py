import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="Dashboard Prioritas Zona PJM", page_icon="⚡", layout="wide")

DATA = Path(__file__).parent / "data"

def load_csv(filename):
    path = DATA / filename
    if not path.exists():
        return pd.DataFrame()
    try:
        return pd.read_csv(path)
    except Exception as exc:
        st.warning(f"Gagal membaca {filename}: {exc}")
        return pd.DataFrame()

topsis = load_csv("hasil_topsis_tahap3.csv")
electre = load_csv("hasil_electre_tahap3.csv")
top2 = load_csv("hasil_top2_sensitivitas.csv")
corr = load_csv("hasil_korelasi_sensitivitas.csv")
sens = load_csv("hasil_sensitivitas_topsis.csv")
spearman = load_csv("perbandingan_peringkat_spearman.csv")
verify = load_csv("hasil_verifikasi_spearman.csv")

st.title("⚡ Dashboard Prioritas Penanganan Beban Puncak Listrik PJM")
st.caption("Sistem Pendukung Keputusan · AHP, TOPSIS, ELECTRE I · Enam zona PJM")

with st.sidebar:
    st.header("Navigasi")
    page = st.radio("Pilih bagian", [
        "Ringkasan keputusan", "TOPSIS", "ELECTRE I",
        "Perbandingan peringkat", "Uji sensitivitas", "Rekomendasi"
    ])
    st.divider()
    st.caption("Data berasal dari file hasil perhitungan Tahap 3.")

st.info(
    "Cakupan data: aplikasi ini menggunakan tujuh CSV Tahap 3 yang disertakan. "
    "Evaluasi model Baseline–SARIMA–LSTM dan matriks keputusan mentah belum tersedia "
    "dalam kumpulan file tersebut."
)

if page == "Ringkasan keputusan":
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Prioritas pertama", "PJME")
    c2.metric("Prioritas kedua", "DOM")
    c3.metric("CR AHP", "0,0490", "Konsisten (< 0,10)")
    c4.metric("Stabilitas prioritas", "9/9 skenario")

    st.subheader("Ringkasan hasil TOPSIS")
    if not topsis.empty:
        sort_col = "Peringkat" if "Peringkat" in topsis.columns else None
        t = topsis.sort_values(sort_col) if sort_col else topsis
        if {"Zona", "Nilai_Preferensi"}.issubset(t.columns):
            fig = px.bar(t, x="Zona", y="Nilai_Preferensi", color="Zona",
                         text_auto=".4f", title="Nilai preferensi TOPSIS per zona")
            fig.update_layout(showlegend=False, yaxis_title="Nilai preferensi")
            st.plotly_chart(fig, use_container_width=True)
        st.dataframe(t, use_container_width=True, hide_index=True)
    st.subheader("Dua zona prioritas")
    st.success("PJME menjadi prioritas pertama dan DOM menjadi prioritas kedua. Keduanya juga termasuk kernel ELECTRE I.")

elif page == "TOPSIS":
    st.header("Hasil perankingan TOPSIS")
    if not topsis.empty:
        if {"Zona", "Nilai_Preferensi"}.issubset(topsis.columns):
            sort_col = "Peringkat" if "Peringkat" in topsis.columns else "Nilai_Preferensi"
            asc = sort_col == "Peringkat"
            t = topsis.sort_values(sort_col, ascending=asc)
            fig = px.bar(t, x="Zona", y="Nilai_Preferensi", text_auto=".4f",
                         title="Nilai preferensi setiap zona")
            st.plotly_chart(fig, use_container_width=True)
        st.dataframe(topsis, use_container_width=True, hide_index=True)
    else:
        st.warning("File TOPSIS belum ditemukan.")

elif page == "ELECTRE I":
    st.header("Hasil outranking ELECTRE I")
    if not electre.empty:
        st.caption("ELECTRE I menghasilkan himpunan kernel, bukan ranking lengkap.")
        st.dataframe(electre, use_container_width=True, hide_index=True)
        if "Status" in electre.columns:
            st.subheader("Status alternatif")
            st.bar_chart(electre["Status"].value_counts())
    else:
        st.warning("File ELECTRE I belum ditemukan.")

elif page == "Perbandingan peringkat":
    st.header("Perbandingan peringkat dan Spearman")
    if not spearman.empty:
        st.dataframe(spearman, use_container_width=True, hide_index=True)
    if not verify.empty:
        st.subheader("Verifikasi Spearman")
        st.dataframe(verify, use_container_width=True, hide_index=True)
    if spearman.empty and verify.empty:
        st.warning("File perbandingan/verifikasi Spearman belum ditemukan.")

elif page == "Uji sensitivitas":
    st.header("Uji sensitivitas bobot")
    if not top2.empty:
        st.subheader("Dua zona teratas pada setiap skenario")
        st.dataframe(top2, use_container_width=True, hide_index=True)
    if not corr.empty:
        st.subheader("Korelasi peringkat pada setiap skenario")
        st.dataframe(corr, use_container_width=True, hide_index=True)
        if "Skenario" in corr.columns and "Spearman" in corr.columns:
            fig = px.bar(corr, x="Skenario", y="Spearman",
                         title="Korelasi Spearman per skenario", text_auto=".4f")
            fig.update_yaxes(range=[0, 1.05])
            st.plotly_chart(fig, use_container_width=True)
    if not sens.empty:
        with st.expander("Lihat rincian seluruh nilai TOPSIS pada skenario sensitivitas"):
            st.dataframe(sens, use_container_width=True, hide_index=True)
    if top2.empty and corr.empty and sens.empty:
        st.warning("File sensitivitas belum ditemukan.")

elif page == "Rekomendasi":
    st.header("Rekomendasi keputusan")
    st.markdown("""
    1. **PJME menjadi prioritas pertama** untuk penanganan beban puncak.
    2. **DOM menjadi prioritas kedua**.
    3. Kedua zona tersebut tetap menjadi dua prioritas teratas pada seluruh sembilan skenario sensitivitas yang diuji.
    """)
    st.warning(
        "Catatan interpretasi: nilai ramalan beban puncak yang digunakan berasal dari jendela uji "
        "168 jam (7 hari), bukan proyeksi puncak tahunan."
    )

st.divider()
st.caption("Dashboard proyek peramalan deret waktu dan MCDM · Data hasil perhitungan Tahap 3.")
