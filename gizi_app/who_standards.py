"""Standar Antropometri Anak WHO (0-60 bulan) berbasis metode LMS dan profil kasus uji."""

import math
import numpy as np

# Parameter referensi Panjang/Tinggi Badan menurut Umur (TB/U) WHO 2006 (L = 1.0)
# Format: usia_bulan: (M_median_cm, S_cv)
# Catatan: usia 0-23 bln menggunakan panjang badan terlentang; 24-60 bln menggunakan tinggi badan berdiri.
LHFA_BOYS = {
    0: (49.88, 0.03795),
    1: (54.72, 0.03557),
    2: (58.42, 0.03424),
    3: (61.43, 0.03328),
    6: (67.62, 0.03165),
    9: (72.00, 0.03117),
    12: (75.75, 0.03137),
    15: (79.15, 0.03197),
    18: (82.26, 0.03279),
    24: (87.10, 0.03502),
    30: (91.90, 0.03680),
    36: (96.10, 0.03850),
    42: (99.90, 0.03980),
    48: (103.30, 0.04105),
    54: (106.70, 0.04180),
    60: (110.00, 0.04227),
}

LHFA_GIRLS = {
    0: (49.15, 0.03790),
    1: (53.69, 0.03640),
    2: (57.07, 0.03568),
    3: (59.80, 0.03520),
    6: (65.73, 0.03455),
    9: (70.14, 0.03444),
    12: (74.02, 0.03473),
    15: (77.49, 0.03534),
    18: (80.71, 0.03598),
    24: (85.70, 0.03711),
    30: (90.70, 0.03859),
    36: (95.10, 0.03996),
    42: (99.00, 0.04091),
    48: (102.70, 0.04177),
    54: (106.30, 0.04233),
    60: (109.40, 0.04296),
}

# Parameter referensi Berat Badan menurut Umur (BB/U) WHO 2006
# Format: usia_bulan: (L, M_median_kg, S)
WFA_BOYS = {
    0: (0.3487, 3.3464, 0.14602),
    1: (0.2297, 4.4709, 0.13395),
    2: (0.1970, 5.5675, 0.12385),
    3: (0.1738, 6.3762, 0.11727),
    6: (0.1257, 7.9340, 0.10958),
    9: (0.0917, 8.9014, 0.10881),
    12: (0.0644, 9.6479, 0.10925),
    15: (0.0413, 10.3108, 0.11007),
    18: (0.0211, 10.9385, 0.11119),
    24: (-0.0137, 12.1515, 0.11426),
    30: (-0.0347, 13.3152, 0.11545),
    36: (-0.0532, 14.3204, 0.11874),
    42: (-0.0751, 15.2530, 0.11904),
    48: (-0.0792, 16.2737, 0.12282),
    54: (-0.1030, 17.0425, 0.12248),
    60: (-0.0977, 18.2501, 0.12685),
}

WFA_GIRLS = {
    0: (0.3809, 3.2322, 0.14171),
    1: (0.2857, 4.1558, 0.13840),
    2: (0.2307, 5.1281, 0.12781),
    3: (0.1904, 5.8457, 0.12078),
    6: (-0.0756, 7.2970, 0.12204),
    9: (-0.1450, 8.2238, 0.12230),
    12: (-0.2024, 8.9481, 0.12268),
    15: (-0.2380, 9.6105, 0.12310),
    18: (-0.2640, 10.2076, 0.12345),
    24: (-0.2941, 11.4775, 0.12390),
    30: (-0.3250, 12.5350, 0.12530),
    36: (-0.3523, 13.8646, 0.12686),
    42: (-0.3830, 14.9900, 0.13000),
    48: (-0.4137, 16.1264, 0.13322),
    54: (-0.4550, 17.1800, 0.13650),
    60: (-0.4900, 18.2346, 0.13980),
}

# Parameter referensi Berat Badan menurut Panjang/Tinggi Badan (BB/TB) WHO 2006
# Format: tinggi_cm: (L, M_median_kg, S)
WFH_BOYS = {
    45.0: (0.3500, 2.441, 0.1320),
    50.0: (0.3182, 3.346, 0.1264),
    55.0: (0.2050, 4.550, 0.1050),
    60.0: (0.1150, 6.020, 0.0940),
    65.0: (0.0485, 7.433, 0.0898),
    75.0: (-0.0633, 10.147, 0.0850),
    85.0: (-0.1171, 12.339, 0.0863),
    95.0: (-0.1423, 14.288, 0.0883),
    105.0: (-0.1504, 16.486, 0.0911),
    115.0: (-0.1466, 19.332, 0.0945),
    120.0: (-0.1420, 21.150, 0.0965),
}

WFH_GIRLS = {
    45.0: (0.3200, 2.400, 0.1300),
    50.0: (0.2878, 3.226, 0.1245),
    55.0: (0.1850, 4.400, 0.1050),
    60.0: (0.1000, 5.750, 0.0950),
    65.0: (0.0321, 7.042, 0.0906),
    75.0: (-0.0762, 9.654, 0.0870),
    85.0: (-0.1275, 11.954, 0.0894),
    95.0: (-0.1508, 13.978, 0.0921),
    105.0: (-0.1578, 16.273, 0.0954),
    115.0: (-0.1535, 18.910, 0.0985),
    120.0: (-0.1512, 20.650, 0.0998),
}

# 8 Profil Kasus Uji Balita Individu untuk Evaluasi & Demo UAS
SAMPLE_CHILDREN = [
    {
        "id": "balita_1",
        "nama": "Ananda Bima (Normal Optimal)",
        "usia_bulan": 24,
        "jenis_kelamin": "L",
        "berat_kg": 12.2,
        "tinggi_cm": 87.2,
        "posisi_ukur": "berdiri",
    },
    {
        "id": "balita_2",
        "nama": "Ananda Nadia (Normal, BB Mendekati Bawah)",
        "usia_bulan": 12,
        "jenis_kelamin": "P",
        "berat_kg": 8.6,
        "tinggi_cm": 73.5,
        "posisi_ukur": "terlentang",
    },
    {
        "id": "balita_3",
        "nama": "Ananda Rafi (Berisiko Stunting)",
        "usia_bulan": 18,
        "jenis_kelamin": "L",
        "berat_kg": 9.3,
        "tinggi_cm": 77.5,
        "posisi_ukur": "terlentang",
    },
    {
        "id": "balita_4",
        "nama": "Ananda Sinta (Berisiko - Wasting Akut)",
        "usia_bulan": 30,
        "jenis_kelamin": "P",
        "berat_kg": 9.7,
        "tinggi_cm": 88.0,
        "posisi_ukur": "berdiri",
    },
    {
        "id": "balita_5",
        "nama": "Ananda Dafa (Stunting Sedang)",
        "usia_bulan": 36,
        "jenis_kelamin": "L",
        "berat_kg": 12.0,
        "tinggi_cm": 87.5,
        "posisi_ukur": "berdiri",
    },
    {
        "id": "balita_6",
        "nama": "Ananda Mei (Stunting + Underweight)",
        "usia_bulan": 24,
        "jenis_kelamin": "P",
        "berat_kg": 8.6,
        "tinggi_cm": 77.2,
        "posisi_ukur": "berdiri",
    },
    {
        "id": "balita_7",
        "nama": "Ananda Fajar (Stunting Berat / Severely Stunted)",
        "usia_bulan": 48,
        "jenis_kelamin": "L",
        "berat_kg": 12.4,
        "tinggi_cm": 89.0,
        "posisi_ukur": "berdiri",
    },
    {
        "id": "balita_8",
        "nama": "Ananda Kirana (Stunting Berat + Gizi Buruk)",
        "usia_bulan": 6,
        "jenis_kelamin": "P",
        "berat_kg": 4.9,
        "tinggi_cm": 58.2,
        "posisi_ukur": "terlentang",
    },
]


def _interp_params(table, key):
    """Interpolasi linear parameter referensi WHO berdasarkan usia atau tinggi."""
    keys = sorted(table.keys())
    clamped = float(np.clip(key, keys[0], keys[-1]))
    cols = list(zip(*(table[k] for k in keys)))
    return tuple(float(np.interp(clamped, keys, col)) for col in cols)


def _compute_lms_zscore(value, l_val, m_val, s_val):
    """Hitung Z-Score WHO menggunakan metode LMS beserta penyesuaian |Z| > 3 SD."""
    if value <= 0 or m_val <= 0 or s_val <= 0:
        return 0.0

    if abs(l_val) < 1e-6:
        z_raw = math.log(value / m_val) / s_val
    else:
        z_raw = (((value / m_val) ** l_val) - 1.0) / (l_val * s_val)

    # Koreksi standar WHO Anthro untuk nilai ekstrem di luar +/- 3 SD
    if z_raw > 3.0:
        sd3_pos = m_val * ((1.0 + l_val * s_val * 3.0) ** (1.0 / l_val)) if abs(l_val) >= 1e-6 else m_val * math.exp(s_val * 3.0)
        sd2_pos = m_val * ((1.0 + l_val * s_val * 2.0) ** (1.0 / l_val)) if abs(l_val) >= 1e-6 else m_val * math.exp(s_val * 2.0)
        sd23_pos = max(sd3_pos - sd2_pos, 1e-6)
        return 3.0 + (value - sd3_pos) / sd23_pos

    if z_raw < -3.0:
        sd3_neg = m_val * ((1.0 + l_val * s_val * (-3.0)) ** (1.0 / l_val)) if abs(l_val) >= 1e-6 else m_val * math.exp(s_val * (-3.0))
        sd2_neg = m_val * ((1.0 + l_val * s_val * (-2.0)) ** (1.0 / l_val)) if abs(l_val) >= 1e-6 else m_val * math.exp(s_val * (-2.0))
        sd23_neg = max(sd2_neg - sd3_neg, 1e-6)
        return -3.0 + (value - sd3_neg) / sd23_neg

    return z_raw


def normalize_height_by_age(usia_bulan, tinggi_cm, posisi_ukur="auto"):
    """Sesuaikan panjang/tinggi badan dengan standar posisi ukur WHO (koreksi 0.7 cm)."""
    usia = float(usia_bulan)
    tinggi = float(tinggi_cm)
    catatan = "Sesuai standar usia WHO"
    tinggi_standar = tinggi

    if posisi_ukur == "berdiri" and usia < 24:
        tinggi_standar = tinggi + 0.7
        catatan = "Koreksi +0.7 cm (ukur berdiri pada usia < 24 bln ke standar panjang badan)"
    elif posisi_ukur == "terlentang" and usia >= 24:
        tinggi_standar = max(40.0, tinggi - 0.7)
        catatan = "Koreksi -0.7 cm (ukur terlentang pada usia >= 24 bln ke standar tinggi badan)"

    return round(tinggi_standar, 2), catatan


def classify_who_tbu(z_tbu):
    if z_tbu < -3.0:
        return "Sangat Pendek (Severely Stunted)"
    if z_tbu < -2.0:
        return "Pendek (Stunted)"
    if z_tbu < -1.0:
        return "Normal (Waspada / Mendekati Ambang Stunting)"
    return "Normal"


def classify_who_bbu(z_bbu):
    if z_bbu < -3.0:
        return "Berat Badan Sangat Kurang (Severely Underweight)"
    if z_bbu < -2.0:
        return "Berat Badan Kurang (Underweight)"
    if z_bbu > 1.0:
        return "Risiko Berat Badan Lebih"
    return "Berat Badan Normal"


def classify_who_bbtb(z_bbtb):
    if z_bbtb < -3.0:
        return "Gizi Buruk (Severely Wasted)"
    if z_bbtb < -2.0:
        return "Gizi Kurang (Wasted)"
    if z_bbtb > 2.0:
        return "Gizi Lebih / Obesitas"
    if z_bbtb > 1.0:
        return "Berisiko Gizi Lebih"
    return "Gizi Baik (Normal)"


def calculate_who_zscores(usia_bulan, jenis_kelamin, berat_kg, tinggi_cm, posisi_ukur="auto"):
    """Hitung Z-Score TB/U, BB/U, dan BB/TB individu berdasarkan standar WHO."""
    usia = float(np.clip(usia_bulan, 0.0, 60.0))
    jk = "L" if str(jenis_kelamin).upper() == "L" else "P"
    berat = float(berat_kg)
    tinggi_standar, catatan_posisi = normalize_height_by_age(usia, tinggi_cm, posisi_ukur)

    lhfa_table = LHFA_BOYS if jk == "L" else LHFA_GIRLS
    wfa_table = WFA_BOYS if jk == "L" else WFA_GIRLS
    wfh_table = WFH_BOYS if jk == "L" else WFH_GIRLS

    m_tb, s_tb = _interp_params(lhfa_table, usia)
    z_tbu = _compute_lms_zscore(tinggi_standar, 1.0, m_tb, s_tb)

    l_bb, m_bb, s_bb = _interp_params(wfa_table, usia)
    z_bbu = _compute_lms_zscore(berat, l_bb, m_bb, s_bb)

    l_bt, m_bt, s_bt = _interp_params(wfh_table, tinggi_standar)
    z_bbtb = _compute_lms_zscore(berat, l_bt, m_bt, s_bt)

    return {
        "usia_bulan": round(usia, 1),
        "jenis_kelamin": jk,
        "berat_kg": round(berat, 2),
        "tinggi_input_cm": round(float(tinggi_cm), 2),
        "tinggi_standar_cm": tinggi_standar,
        "catatan_posisi": catatan_posisi,
        "median_tb_who": round(m_tb, 2),
        "median_bb_who": round(m_bb, 2),
        "z_tbu": round(z_tbu, 2),
        "z_bbu": round(z_bbu, 2),
        "z_bbtb": round(z_bbtb, 2),
        "who_tbu_label": classify_who_tbu(z_tbu),
        "who_bbu_label": classify_who_bbu(z_bbu),
        "who_bbtb_label": classify_who_bbtb(z_bbtb),
    }
