"""Unit test untuk kalkulator Z-Score WHO, mesin Fuzzy Mamdani, dan view Django."""

from django.test import SimpleTestCase
from django.urls import reverse

from .fuzzy_engine import evaluate_child_stunting, get_test_cases
from .who_standards import calculate_who_zscores


class WhoStandardsTests(SimpleTestCase):
    def test_median_child_produces_near_zero_zscores(self):
        res = calculate_who_zscores(
            usia_bulan=24,
            jenis_kelamin="L",
            berat_kg=12.15,
            tinggi_cm=87.1,
            posisi_ukur="berdiri",
        )
        self.assertAlmostEqual(res["z_tbu"], 0.0, delta=0.1)
        self.assertAlmostEqual(res["z_bbu"], 0.0, delta=0.1)

    def test_height_position_adjustment_under_24_months(self):
        res = calculate_who_zscores(
            usia_bulan=12,
            jenis_kelamin="P",
            berat_kg=8.9,
            tinggi_cm=73.3,
            posisi_ukur="berdiri",
        )
        self.assertAlmostEqual(res["tinggi_standar_cm"], 74.0, places=2)


class FuzzyEngineTests(SimpleTestCase):
    def test_four_stunting_categories(self):
        normal = evaluate_child_stunting(24, "L", 12.2, 87.2, include_charts=False)
        berisiko = evaluate_child_stunting(18, "L", 9.3, 77.5, include_charts=False)
        stunting = evaluate_child_stunting(36, "L", 12.0, 87.5, include_charts=False)
        stunting_berat = evaluate_child_stunting(48, "L", 12.4, 89.0, include_charts=False)

        self.assertEqual(normal["status_tag"], "NORMAL")
        self.assertEqual(berisiko["status_tag"], "BERISIKO")
        self.assertEqual(stunting["status_tag"], "STUNTING")
        self.assertEqual(stunting_berat["status_tag"], "STUNTING BERAT")
        self.assertEqual(normal["chart_output"], "")

    def test_wasting_triggers_berisiko_when_height_normal(self):
        wasted = evaluate_child_stunting(30, "P", 9.7, 88.0, include_charts=False)
        self.assertEqual(wasted["status_tag"], "BERISIKO")

    def test_eight_sample_test_cases(self):
        cases = get_test_cases()
        self.assertEqual(len(cases), 8)


class IndexViewTests(SimpleTestCase):
    def test_get_index_renders_successfully(self):
        response = self.client.get(reverse("index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sistem Cek Risiko & Status Stunting Anak Balita")
        self.assertContains(response, 'value="10.8"')
        self.assertContains(response, 'value="82.0"')

    def test_post_manual_valid(self):
        response = self.client.post(
            reverse("index"),
            {
                "mode": "manual",
                "nama_anak": "Ananda Uji",
                "usia_bulan": "36",
                "jenis_kelamin": "L",
                "berat_kg": "12.0",
                "tinggi_cm": "87.5",
                "posisi_ukur": "berdiri",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "STUNTING")

    def test_post_manual_empty_shows_validation_errors_not_500(self):
        response = self.client.post(
            reverse("index"),
            {
                "mode": "manual",
                "nama_anak": "",
                "usia_bulan": "",
                "jenis_kelamin": "L",
                "berat_kg": "",
                "tinggi_cm": "",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Input tidak valid")

    def test_post_sample_mode(self):
        response = self.client.post(
            reverse("index"),
            {
                "mode": "sample",
                "sample_id": "balita_7",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "STUNTING BERAT")
