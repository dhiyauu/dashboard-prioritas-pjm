DASHBOARD STREAMLIT – PRIORITAS ZONA PJM

Isi paket:
- app.py: aplikasi dashboard Streamlit dengan tampilan bergaya Power BI.
- requirements.txt: pustaka yang diperlukan.
- data/: tujuh CSV hasil perhitungan Tahap 3.

MENJALANKAN DI KOMPUTER
1. Ekstrak ZIP.
2. Buka terminal pada folder streamlit_dashboard_pjm.
3. Jalankan: pip install -r requirements.txt
4. Jalankan: streamlit run app.py

DEPLOY KE STREAMLIT COMMUNITY CLOUD
1. Upload seluruh isi folder ini ke root repository GitHub.
2. Pastikan app.py dan requirements.txt berada di root repository, serta folder data berisi CSV.
3. Buka https://share.streamlit.io/ dan login dengan GitHub.
4. Pilih repository, branch main, dan Main file path: app.py.
5. Klik Deploy.

CATATAN DATA
Dashboard ini menggunakan tujuh CSV hasil perhitungan Tahap 3 yang disertakan. File evaluasi model Baseline–SARIMA–LSTM dan matriks keputusan mentah belum termasuk dalam paket, sehingga halaman dashboard berfokus pada hasil TOPSIS, ELECTRE I, perbandingan peringkat, sensitivitas, dan rekomendasi.
