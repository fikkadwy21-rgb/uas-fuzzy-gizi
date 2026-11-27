"""View utama untuk pemeriksaan status & risiko stunting anak balita."""

from django.shortcuts import render

from .forms import ChildStuntingForm
from .fuzzy_engine import evaluate_child_stunting, get_test_cases, get_country_classification_dataset, get_country_record, INCOME_CLASS_LABELS
from .who_standards import SAMPLE_CHILDREN

SAMPLE_MAP = {c["id"]: c for c in SAMPLE_CHILDREN}


def index(request):
    mode = "manual"
    selected_sample_id = SAMPLE_CHILDREN[0]["id"]
    nama_anak = ""
    usia_bulan = 24.0
    jenis_kelamin = "P"
    berat_kg = 10.8
    tinggi_cm = 82.0
    posisi_ukur = "auto"
    errors = []

    if request.method == "POST":
        mode = request.POST.get("mode", "manual")
        if mode == "sample":
            req_id = request.POST.get("sample_id", selected_sample_id)
            child = SAMPLE_MAP.get(req_id, SAMPLE_CHILDREN[0])
            selected_sample_id = child["id"]
            nama_anak = child["nama"]
            usia_bulan = float(child["usia_bulan"])
            jenis_kelamin = child["jenis_kelamin"]
            berat_kg = float(child["berat_kg"])
            tinggi_cm = float(child["tinggi_cm"])
            posisi_ukur = child["posisi_ukur"]
        else:
            mode = "manual"
            form = ChildStuntingForm(request.POST)
            if form.is_valid():
                cd = form.cleaned_data
                nama_anak = cd["nama_anak"].strip() or "Ananda"
                usia_bulan = cd["usia_bulan"]
                jenis_kelamin = cd["jenis_kelamin"]
                berat_kg = cd["berat_kg"]
                tinggi_cm = cd["tinggi_cm"]
                posisi_ukur = cd.get("posisi_ukur") or "auto"
            else:
                for field_errors in form.errors.values():
                    errors.extend(field_errors)
                nama_anak = request.POST.get("nama_anak", nama_anak)
    nama_anak = str(nama_anak).strip()[:50]

    hasil = evaluate_child_stunting(
        usia_bulan=usia_bulan,
        jenis_kelamin=jenis_kelamin,
        berat_kg=berat_kg,
        tinggi_cm=tinggi_cm,
        posisi_ukur=posisi_ukur,
        include_charts=True,
    )


    df_negara = get_country_classification_dataset()
    selected_income_class = request.POST.get("selected_income_class", "")
    if selected_income_class != "":
        df_filtered = df_negara[df_negara["Income_Class_Num"] == float(selected_income_class)]
    else:
        df_filtered = df_negara

    country_options = sorted(df_filtered["Country"].dropna().unique().tolist()) if not df_filtered.empty else []
    selected_country = request.POST.get("selected_country", "INDONESIA")
    if selected_country not in country_options and country_options:
        selected_country = "INDONESIA" if "INDONESIA" in country_options else country_options[0]

    country_detail = get_country_record(selected_country) if selected_country else None
    income_class_options = [{"value": str(k), "label": v} for k, v in INCOME_CLASS_LABELS.items()]
    context = {
        "mode": mode,
        "selected_sample_id": selected_sample_id,
        "sample_children": SAMPLE_CHILDREN,
        "nama_anak": nama_anak,
        "usia_bulan": usia_bulan,
        "jenis_kelamin": jenis_kelamin,
        "berat_kg": berat_kg,
        "tinggi_cm": tinggi_cm,
        "posisi_ukur": posisi_ukur,
        "errors": errors,
        "hasil": hasil,
        "test_cases": get_test_cases(),
    }
    context.update({
        "income_class_options": income_class_options,
        "selected_income_class": selected_income_class,
        "country_options": country_options,
        "selected_country": selected_country,
        "country_detail": country_detail,
    })
    return render(request, "gizi_app/index.html", context)
