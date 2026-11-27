# Sistem Evaluasi Status Gizi & Deteksi Dini Stunting Balita Berbasis Logika Fuzzy

## Masalah yang Diselesaikan
Penilaian status pertumbuhan dan deteksi dini risiko stunting maupun malnutrisi pada anak balita (usia 0–60 bulan) sering kali menghadapi kondisi batas (*borderline*) yang kabur (*fuzzy*) di sekitar ambang standar kurva pertumbuhan WHO. Jika hanya mengandalkan batas tegas (*crisp*), anak yang berada tepat di perbatasan kategori (misalnya tinggi badan atau berat badan yang sedikit di bawah median) berisiko terlewat dari pemantauan dini. 

Aplikasi berbasis web ini menyelesaikan masalah tersebut dengan mengintegrasikan standar pertumbuhan anak **WHO Child Growth Standards** dan metode **Logika Fuzzy Mamdani** untuk mengevaluasi data antropometri balita secara lebih halus, terukur, dan menghasilkan skor tingkat risiko/prioritas intervensi gizi pada skala kontinu 0–100.

---

## Dataset & Standar Acuan
1. **Referensi Standar Pertumbuhan (Antropometri Individu):**
   - **Sumber:** WHO Child Growth Standards (Standar Antropometri Anak Usia 0–60 Bulan — Tinggi Badan menurut Umur / TB/U & Berat Badan menurut Umur / BB/U).
   - **Fitur Input Pengguna:** Nama Anak (maksimal karakter tervalidasi), Jenis Kelamin, Usia (0–60 bulan), Tinggi Badan (cm), dan Berat Badan (kg).
2. **Dataset Makro Referensi & Validasi:**
   - **Nama File:** `country-wise-average.csv` (UNICEF / WHO / World Bank Joint Child Malnutrition Estimates)
   - **Sumber:** [Kaggle - Malnutrition Across the Globe](https://www.kaggle.com/code/tanyajain3108/how-can-we-prevent-malnutrition-in-children/notebook)
   - **Lisensi:** Apache License 2.0 (Sumber Notebook Kaggle) / CC0 Public Domain (Dataset Dasar)
   - **Cakupan Data:** 152 negara dan 8 kolom fitur (150 baris valid setelah pembersihan *missing values*), dilengkapi fitur filter berdasarkan negara dan klasifikasi pendapatan (*Income Classification*) sebagai pembanding makro.

---

## Metode & Arsitektur Sistem
Sistem dibangun menggunakan framework web **Django** (`fuzzy_project` & `gizi_app`) dengan pustaka komputasi fuzzy `scikit-fuzzy`:

1. **Pra-pemrosesan & Pencocokan Kurva WHO (`who_standards.py`):**
   - Menghitung deviasi/rasio antropometri balita berdasarkan usia (0–60 bulan) dan jenis kelamin terhadap kurva rujukan median WHO untuk memperoleh indeks status tinggi badan (indikator *Stunting*) dan indeks berat badan (indikator *Underweight* / *Wasting*).
2. **Fuzzifikasi (Variabel Input & Output):**
   - **Indeks Tinggi Badan / Stunting:** Dikelompokkan ke dalam himpunan fuzzy (*Sangat Pendek / Tinggi Risiko*, *Pendek / Sedang*, *Normal / Rendah*) menggunakan fungsi keanggotaan trapesium (`trapmf`) dan segitiga (`trimf`).
   - **Indeks Berat Badan / Gizi Kurang:** Dikelompokkan ke dalam himpunan fuzzy (*Gizi Buruk / Tinggi Risiko*, *Gizi Kurang / Sedang*, *Gizi Baik / Rendah*).
   - **Usia Balita (0–60 Bulan):** Dikelompokkan berdasarkan fase krusial pertumbuhan (*0–24 Bulan / Baduta*, *25–42 Bulan*, *43–60 Bulan*).
   - **Output — Skor Risiko & Prioritas Intervensi (0–100):**
     - *Normal / Prioritas Rendah:* `trapmf([0, 0, 20, 40])`
     - *Waspada / Risiko Sedang:* `trimf([30, 50, 70])`
     - *Intervensi Segera / Risiko Tinggi:* `trapmf([60, 80, 100, 100])`
3. **Basis Pengetahuan (Inferensi Mamdani):**
   - Menggunakan aturan logika `IF-THEN` dengan operator `AND` (`np.fmin`) untuk mengombinasikan derajat keparahan deviasi tinggi badan, berat badan, dan kelompok usia balita.
4. **Defuzzifikasi & Visualisasi:**
   - Menggunakan metode **Centroid** (*Center of Gravity*) untuk menghasilkan nilai skor tegas (*crisp*) pada rentang 0–100, yang ditampilkan melalui indikator visual gauge yang ringkas beserta rekomendasi tindak lanjut gizi.

---

## Hasil & Evaluasi Pengujian
Pengujian sistem dilakukan menggunakan simulasi profil antropometri balita pada berbagai rentang usia (0–60 bulan) serta validasi silang dengan data agregat makro:

| Skenario Uji | Usia (Bulan) | Tinggi Badan (cm) | Berat Badan (kg) | Skor Risiko Fuzzy | Kategori Keputusan Sistem |
| :---: | :---: | :---: | :---: | :---: | :--- |
| Kasus 1 (Pertumbuhan Optimal) | 24 | 87.0 | 12.2 | 16.40 | Normal (Pemantauan Rutin) |
| Kasus 2 (Batas Transisi / Perbatasan) | 40 | 93.5 | 13.0 | 50.00 | Waspada / Risiko Stunting (Edukasi & Perbaikan Gizi) |
| Kasus 3 (Defisit Tinggi & Berat) | 40 | 86.0 | 11.2 | 83.15 | Risiko Tinggi Stunting / Malnutrisi (Intervensi Medis) |
| Kasus 4 (Tinggi Normal, Berat Sangat Rendah) | 40 | 108.0 | 12.0 | 78.50 | Risiko Tinggi Wasting / Gizi Kurang Akut (Intervensi Segera) |

**Analisis Verifikasi:**
Sistem mampu membedakan secara akurat antara kondisi pertumbuhan normal, kondisi perbatasan (*borderline*), indikasi **stunting** (defisit tinggi badan kronis terhadap usia), serta **wasting** (berat badan sangat rendah meskipun tinggi badan normal), sekaligus mempertahankan konsistensi pemetaan referensi makro negara (skor aman `< 20`, waspada `50.00`, dan darurat gizi `> 82`).

---

## Cara Menjalankan Proyek

Jalankan migrasi database (jika belum):
   ```powershell
   & "D:\TUGAS-S-3\pak_ipul\venv\Scripts\python.exe" manage.py migrate
