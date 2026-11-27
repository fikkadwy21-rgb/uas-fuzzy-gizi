import io
import base64
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["figure.max_open_warning"] = 0

SAMPLE_CHILDREN = [
    {"nama": "Raka Pratama", "usia_bulan": 24, "jenis_kelamin": "L", "tinggi_cm": 88.0, "berat_kg": 12.4, "posisi_ukur": "auto"},
    {"nama": "Nadia Putri", "usia_bulan": 18, "jenis_kelamin": "P", "tinggi_cm": 81.5, "berat_kg": 10.6, "posisi_ukur": "auto"},
    {"nama": "Dimas Saputra", "usia_bulan": 30, "jenis_kelamin": "L", "tinggi_cm": 84.0, "berat_kg": 10.8, "posisi_ukur": "auto"},
    {"nama": "Aisyah Rahma", "usia_bulan": 36, "jenis_kelamin": "P", "tinggi_cm": 83.0, "berat_kg": 9.5, "posisi_ukur": "auto"},
    {"nama": "Fajar Maulana", "usia_bulan": 48, "jenis_kelamin": "L", "tinggi_cm": 86.0, "berat_kg": 10.2, "posisi_ukur": "auto"},
]


def hitung_antropometri_who(usia_bulan, jenis_kelamin, tinggi_cm, berat_kg, posisi_ukur="auto"):
    usia = float(np.clip(usia_bulan, 0, 60))
    tinggi = float(np.clip(tinggi_cm, 40, 130))
    berat = float(np.clip(berat_kg, 1.5, 35))

    tb_koreksi = tinggi
    if posisi_ukur == "berdiri" and usia < 24:
        tb_koreksi = tinggi + 0.7
    elif posisi_ukur == "terlentang" and usia >= 24:
        tb_koreksi = tinggi - 0.7

    faktor_jk = 0.0 if jenis_kelamin == "L" else -1.2

    if usia <= 12:
        median_tb = 50.0 + (usia * 2.15) + faktor_jk
        sd_tb = 2.6
    elif usia <= 24:
        median_tb = 75.8 + ((usia - 12) * 0.98) + faktor_jk
        sd_tb = 3.2
    else:
        median_tb = 87.5 + ((usia - 24) * 0.62) + faktor_jk
        sd_tb = 3.8

    if usia <= 12:
        median_bbu = 3.3 + (usia * 0.52) + (faktor_jk * 0.25)
        sd_bbu = 1.0
    else:
        median_bbu = 9.5 + ((usia - 12) * 0.18) + (faktor_jk * 0.35)
        sd_bbu = 1.4

    median_bbtb = max(2.5, (tb_koreksi - 45.0) * 0.25 + 3.2 + (faktor_jk * 0.2))
    sd_bbtb = max(0.6, median_bbtb * 0.095)

    z_tbu = round(float(np.clip((tb_koreksi - median_tb) / sd_tb, -4.0, 3.0)), 2)
    z_bbu = round(float(np.clip((berat - median_bbu) / sd_bbu, -4.0, 3.0)), 2)
    z_bbtb = round(float(np.clip((berat - median_bbtb) / sd_bbtb, -4.0, 3.0)), 2)

    return {
        "median_tb": round(median_tb, 1),
        "median_bb_u": round(median_bbu, 1),
        "median_bb_tb": round(median_bbtb, 1),
        "z_tbu": z_tbu,
        "z_bbu": z_bbu,
        "z_bbtb": z_bbtb,
    }


def build_fuzzy_system():
    z_tbu = ctrl.Antecedent(np.arange(-4.0, 3.1, 0.1), "z_tbu")
    z_bbu = ctrl.Antecedent(np.arange(-4.0, 3.1, 0.1), "z_bbu")
    z_bbtb = ctrl.Antecedent(np.arange(-4.0, 3.1, 0.1), "z_bbtb")
    risiko = ctrl.Consequent(np.arange(0, 101, 1), "risiko")

    z_tbu["sangat_pendek"] = fuzz.trapmf(z_tbu.universe, [-4.0, -4.0, -3.2, -2.7])
    z_tbu["pendek"] = fuzz.trimf(z_tbu.universe, [-3.1, -2.5, -1.9])
    z_tbu["berisiko"] = fuzz.trimf(z_tbu.universe, [-2.2, -1.5, -0.8])
    z_tbu["normal"] = fuzz.trapmf(z_tbu.universe, [-1.2, -0.5, 3.0, 3.0])

    z_bbu["kurang"] = fuzz.trapmf(z_bbu.universe, [-4.0, -4.0, -2.5, -1.5])
    z_bbu["normal"] = fuzz.trimf(z_bbu.universe, [-2.0, 0.0, 2.0])
    z_bbu["lebih"] = fuzz.trapmf(z_bbu.universe, [1.2, 2.0, 3.0, 3.0])

    z_bbtb["kurus"] = fuzz.trapmf(z_bbtb.universe, [-4.0, -4.0, -2.5, -1.5])
    z_bbtb["normal"] = fuzz.trimf(z_bbtb.universe, [-2.0, 0.0, 2.0])
    z_bbtb["lebih"] = fuzz.trapmf(z_bbtb.universe, [1.2, 2.0, 3.0, 3.0])

    risiko["normal"] = fuzz.trapmf(risiko.universe, [0, 0, 18, 32])
    risiko["berisiko"] = fuzz.trimf(risiko.universe, [25, 42, 58])
    risiko["stunting"] = fuzz.trimf(risiko.universe, [52, 68, 84])
    risiko["stunting_berat"] = fuzz.trapmf(risiko.universe, [78, 88, 100, 100])

    rules = [
        ctrl.Rule(z_tbu["sangat_pendek"], risiko["stunting_berat"]),
        ctrl.Rule(z_tbu["pendek"] & (z_bbu["kurang"] | z_bbtb["kurus"]), risiko["stunting_berat"]),
        ctrl.Rule(z_tbu["pendek"] & z_bbu["normal"] & z_bbtb["normal"], risiko["stunting"]),
        ctrl.Rule(z_tbu["pendek"] & (z_bbu["lebih"] | z_bbtb["lebih"]), risiko["stunting"]),
        ctrl.Rule(z_tbu["berisiko"] & (z_bbu["kurang"] | z_bbtb["kurus"]), risiko["stunting"]),
        ctrl.Rule(z_tbu["berisiko"] & z_bbu["normal"], risiko["berisiko"]),
        ctrl.Rule(z_tbu["berisiko"] & z_bbu["lebih"], risiko["berisiko"]),
        ctrl.Rule(z_tbu["normal"] & (z_bbu["kurang"] | z_bbtb["kurus"]), risiko["berisiko"]),
        ctrl.Rule(z_tbu["normal"] & z_bbu["normal"] & z_bbtb["normal"], risiko["normal"]),
        ctrl.Rule(z_tbu["normal"] & (z_bbu["lebih"] | z_bbtb["lebih"]), risiko["normal"]),
    ]

    return ctrl.ControlSystem(rules)


FUZZY_CTRL = build_fuzzy_system()


def _fig_to_base64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight", dpi=110)
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode("utf-8")


def _buat_grafik_sederhana(nama_anak, skor, status_warna, z_tbu, z_bbu, z_bbtb):
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.5, 3.8), gridspec_kw={"height_ratios": [1.35, 2.05]})
    fig.patch.set_facecolor("#f8f9fa")

    ax1.set_facecolor("#f8f9fa")
    ax1.broken_barh([(0, 30), (30, 25), (55, 25), (80, 20)], (0, 8),
                    facecolors=("#4caf50", "#ffb74d", "#ff7043", "#e53935"), alpha=0.9)
    ax1.text(15, 4, "Aman\n(0-30)", ha="center", va="center", color="white", fontweight="bold", fontsize=8.5)
    ax1.text(42.5, 4, "Waspada\n(30-55)", ha="center", va="center", color="black", fontweight="bold", fontsize=8.5)
    ax1.text(67.5, 4, "Stunting\n(55-80)", ha="center", va="center", color="white", fontweight="bold", fontsize=8.5)
    ax1.text(90, 4, "Darurat\n(80-100)", ha="center", va="center", color="white", fontweight="bold", fontsize=8.5)

    ax1.axvline(skor, color="#212121", linestyle="--", linewidth=2.2)
    ax1.plot(skor, 8.3, marker="v", color="#212121", markersize=9)
    ax1.text(skor, 11.2, f"{nama_anak}: {skor:.1f}", ha="center", fontweight="bold",
             color=status_warna, fontsize=9.5,
             bbox=dict(boxstyle="round,pad=0.3", facecolor="#ffffff", edgecolor="#bdbdbd"))

    ax1.set_xlim(0, 100)
    ax1.set_ylim(0, 14.5)
    ax1.axis("off")
    ax1.set_title("Tingkat Urgensi Penanganan Anak (Skala 0 - 100)", fontweight="bold", fontsize=10.5, loc="left", pad=12)

    ax2.set_facecolor("#f8f9fa")
    labels = ["Tinggi vs Umur\n(Stunting)", "Berat vs Umur\n(Berat/Umur)", "Berat vs Tinggi\n(Proporsi)"]
    z_vals = [z_tbu, z_bbu, z_bbtb]
    persens = [float(np.clip((z + 4.0) / 4.5 * 100.0, 12, 100)) for z in z_vals]

    status_teks = []
    bar_colors = []
    for i, z in enumerate(z_vals):
        if z >= -1.0:
            status_teks.append("NORMAL / BAIK")
            bar_colors.append("#4caf50")
        elif z >= -2.0:
            status_teks.append("MULAI KURANG (Waspada)")
            bar_colors.append("#ff9800")
        elif z >= -3.0:
            status_teks.append("KURANG / PENDEK" if i == 0 else "KURANG / KURUS")
            bar_colors.append("#ff5722")
        else:
            status_teks.append("SANGAT PENDEK" if i == 0 else "SANGAT KURUS")
            bar_colors.append("#e53935")

    y_pos = np.arange(len(labels))
    ax2.barh(y_pos, [100] * 3, color="#e0e0e0", height=0.45, align="center", alpha=0.6)
    ax2.barh(y_pos, persens, color=bar_colors, height=0.45, align="center")

    for i, txt in enumerate(status_teks):
        ax2.text(102, i, txt, va="center", fontweight="bold", color=bar_colors[i], fontsize=9)

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(labels, fontsize=9.5, fontweight="semibold")
    ax2.set_xlim(0, 148)
    for spine in ["top", "right", "bottom", "left"]:
        ax2.spines[spine].set_visible(False)
    ax2.get_xaxis().set_visible(False)
    ax2.set_title("Rapor Pemeriksaan Fisik Anak (Standar WHO)", fontweight="bold", fontsize=10.5, loc="left", pad=8)

    plt.tight_layout()
    return _fig_to_base64(fig)


def evaluate_child_stunting(usia_bulan, jenis_kelamin, tinggi_cm, berat_kg, posisi_ukur="auto", nama_anak="Anak", include_charts=True, **kwargs):
    antro = hitung_antropometri_who(usia_bulan, jenis_kelamin, tinggi_cm, berat_kg, posisi_ukur)

    sim = ctrl.ControlSystemSimulation(FUZZY_CTRL)
    sim.input["z_tbu"] = antro["z_tbu"]
    sim.input["z_bbu"] = antro["z_bbu"]
    sim.input["z_bbtb"] = antro["z_bbtb"]
    sim.compute()

    skor = round(float(sim.output["risiko"]), 2)

    if skor < 30:
        status_judul = "NORMAL (Tumbuh Kembang Baik)"
        badge_class = "success"
        status_warna = "#2e7d32"
        rekomendasi = [
            "Pertahankan pemantauan tinggi dan berat badan anak setiap bulan di Posyandu.",
            "Berikan makanan bergizi seimbang harian dengan sumber protein hewani (telur, ikan, ayam, daging).",
            "Lengkapi imunisasi dasar dan jaga kebersihan air minum serta sanitasi rumah."
        ]
    elif skor < 55:
        status_judul = "BERISIKO (Perlu Pemantauan & Pencegahan)"
        badge_class = "warning"
        status_warna = "#ef6c00"
        rekomendasi = [
            "Anak menunjukkan tanda perlambatan pertumbuhan atau berat badan kurang sehingga perlu perhatian.",
            "Tingkatkan asupan protein hewani harian dan pantau kenaikan tinggi serta berat badan minimal setiap bulan.",
            "Periksa kecukupan ASI/MP-ASI, kelengkapan imunisasi, serta kebersihan lingkungan anak."
        ]
    elif skor < 80:
        status_judul = "STUNTING (Perlu Intervensi Gizi Terarah)"
        badge_class = "danger"
        status_warna = "#d84315"
        rekomendasi = [
            "Konsultasikan hasil pengukuran anak ke Puskesmas atau tenaga gizi untuk program intervensi stunting.",
            "Berikan Pemberian Makanan Tambahan (PMT) padat energi dan protein hewani secara rutin selama 90 hari.",
            "Pantau pertumbuhan tinggi dan berat badan setiap 2 minggu melalui Posyandu/Puskesmas."
        ]
    else:
        status_judul = "STUNTING BERAT / DARURAT GIZI (Segera Rujuk)"
        badge_class = "danger"
        status_warna = "#b71c1c"
        rekomendasi = [
            "Segera rujuk anak ke Puskesmas atau dokter spesialis anak untuk pemeriksaan klinis menyeluruh.",
            "Ikuti tata laksana gizi buruk/stunting berat dan pemberian suplemen mikronutrien sesuai resep medis.",
            "Lakukan pendampingan intensif mingguan oleh bidan desa dan petugas gizi."
        ]

    chart_output = ""
    if include_charts:
        chart_output = _buat_grafik_sederhana(
            nama_anak, skor, status_warna, antro["z_tbu"], antro["z_bbu"], antro["z_bbtb"]
        )

    return {
        "antro": antro,
        "z_tbu": antro["z_tbu"],
        "z_bbu": antro["z_bbu"],
        "z_bbtb": antro["z_bbtb"],
        "median_tb": antro["median_tb"],
        "median_bb_u": antro["median_bb_u"],
        "skor": skor,
        "status_judul": status_judul,
        "badge_class": badge_class,
        "rekomendasi": rekomendasi,
        "chart_output": chart_output,
        "chart_inputs": "",
    }


def get_test_cases():
    rows = []
    for c in SAMPLE_CHILDREN:
        res = evaluate_child_stunting(
            usia_bulan=c["usia_bulan"],
            jenis_kelamin=c["jenis_kelamin"],
            tinggi_cm=c["tinggi_cm"],
            berat_kg=c["berat_kg"],
            posisi_ukur=c.get("posisi_ukur", "auto"),
            nama_anak=c["nama"],
            include_charts=False,
        )
        rows.append({
            "nama": c["nama"],
            "usia": c["usia_bulan"],
            "jk": "Laki-laki" if c["jenis_kelamin"] == "L" else "Perempuan",
            "tb": c["tinggi_cm"],
            "bb": c["berat_kg"],
            "z_tbu": res["z_tbu"],
            "z_bbu": res["z_bbu"],
            "z_bbtb": res["z_bbtb"],
            "skor": res["skor"],
            "status": res["status_judul"],
        })
    return rows
# --- TAMBAHAN DATA NEGARA & KLASIFIKASI (NON-DESTRUKTIF) ---
from pathlib import Path
import pandas as pd

INCOME_CLASS_LABELS = {
    0: "Klasifikasi 0 (Low Income)",
    1: "Klasifikasi 1 (Lower-Middle Income)",
    2: "Klasifikasi 2 (Upper-Middle Income)",
    3: "Klasifikasi 3 (High Income)",
}


def get_country_classification_dataset():
    for candidate in [
        Path(__file__).resolve().parent / "country-wise-average.csv",
        Path(__file__).resolve().parent.parent / "country-wise-average.csv",
    ]:
        if candidate.exists():
            df = pd.read_csv(candidate)
            df["Country"] = df["Country"].astype(str).str.strip()
            df["Income_Class_Num"] = pd.to_numeric(df["Income Classification"], errors="coerce")
            df["Income_Class_Label"] = df["Income_Class_Num"].map(
                lambda x: INCOME_CLASS_LABELS.get(int(x), f"Klasifikasi {x}") if pd.notna(x) else "Tidak Diketahui"
            )
            return df
    return pd.DataFrame(columns=["Country", "Income Classification", "Stunting", "Wasting", "Underweight"])


def get_country_record(country_name):
    df = get_country_classification_dataset()
    if df.empty:
        return None
    match = df[df["Country"].str.upper() == str(country_name).strip().upper()]
    if match.empty:
        match = df[df["Country"].str.upper() == "INDONESIA"]
    if match.empty:
        match = df.iloc[[0]]
    row = match.iloc[0]
    return {
        "country": row["Country"],
        "income_class": int(row["Income_Class_Num"]) if pd.notna(row["Income_Class_Num"]) else "-",
        "income_label": row["Income_Class_Label"],
        "stunting": round(float(row["Stunting"]), 2) if pd.notna(row.get("Stunting")) else "-",
        "wasting": round(float(row["Wasting"]), 2) if pd.notna(row.get("Wasting")) else "-",
        "underweight": round(float(row["Underweight"]), 2) if pd.notna(row.get("Underweight")) else "-",
        "severe_wasting": round(float(row["Severe Wasting"]), 2) if pd.notna(row.get("Severe Wasting")) else "-",
        "overweight": round(float(row["Overweight"]), 2) if pd.notna(row.get("Overweight")) else "-",
        "u5_pop": round(float(row["U5 Population ('000s)"]), 1) if pd.notna(row.get("U5 Population ('000s)")) else "-",
    }