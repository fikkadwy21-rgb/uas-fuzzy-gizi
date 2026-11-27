"""Validasi input form pemeriksaan status stunting per individu anak."""

from django import forms
from .who_standards import SAMPLE_CHILDREN


class ChildStuntingForm(forms.Form):
    MODE_CHOICES = [
        ("manual", "Input Data Anak Sendiri (Manual)"),
        ("sample", "Gunakan Sampel Profil Balita (Kasus Uji)"),
    ]
    GENDER_CHOICES = [
        ("L", "Laki-laki"),
        ("P", "Perempuan"),
    ]
    POSITION_CHOICES = [
        ("auto", "Sesuai Standar Usia (< 24 bln Terlentang, >= 24 bln Berdiri)"),
        ("terlentang", "Diukur Terlentang (Panjang Badan)"),
        ("berdiri", "Diukur Berdiri (Tinggi Badan)"),
    ]

    mode = forms.ChoiceField(choices=MODE_CHOICES, required=False, initial="manual")
    sample_id = forms.ChoiceField(
        choices=[(c["id"], c["nama"]) for c in SAMPLE_CHILDREN],
        required=False,
        initial=SAMPLE_CHILDREN[0]["id"],
    )
    nama_anak = forms.CharField(
        max_length=100,
        required=True,
        initial="",
        error_messages={"required": "Nama anak wajib diisi."},
    )
    usia_bulan = forms.FloatField(
        min_value=0,
        max_value=60,
        required=True,
        initial=24,
        error_messages={
            "required": "Usia anak (bulan) wajib diisi.",
            "min_value": "Usia minimal adalah 0 bulan.",
            "max_value": "Usia maksimal untuk standar balita WHO adalah 60 bulan.",
            "invalid": "Usia harus berupa angka yang valid.",
        },
    )
    jenis_kelamin = forms.ChoiceField(choices=GENDER_CHOICES, required=True, initial="P")
    berat_kg = forms.FloatField(
        min_value=1.0,
        max_value=35.0,
        required=True,
        initial=10.8,
        error_messages={
            "required": "Berat badan (kg) wajib diisi.",
            "min_value": "Berat badan minimal 1.0 kg.",
            "max_value": "Berat badan maksimal 35.0 kg.",
            "invalid": "Berat badan harus berupa angka yang valid.",
        },
    )
    tinggi_cm = forms.FloatField(
        min_value=40.0,
        max_value=130.0,
        required=True,
        initial=82.0,
        error_messages={
            "required": "Tinggi/panjang badan (cm) wajib diisi.",
            "min_value": "Tinggi/panjang badan minimal 40.0 cm.",
            "max_value": "Tinggi/panjang badan maksimal 130.0 cm.",
            "invalid": "Tinggi/panjang badan harus berupa angka yang valid.",
        },
    )
    posisi_ukur = forms.ChoiceField(choices=POSITION_CHOICES, required=False, initial="auto")
