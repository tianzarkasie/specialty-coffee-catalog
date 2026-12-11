import os
import unittest

from streamlit.testing.v1 import AppTest


APP_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "app.py")


class TestAppIntegration(unittest.TestCase):
    def test_no_stale_fuzzy_text_in_app(self):
        with open(APP_PATH, "r", encoding="utf-8") as f:
            source = f.read()
        self.assertNotIn("Salah ketik tetap ditemukan", source)
        self.assertNotIn("fuzzy", source.lower())

    def test_all_six_pages_render_without_exceptions(self):
        at = AppTest.from_file(APP_PATH, default_timeout=30)
        at.run()
        self.assertEqual(len(at.exception), 0, f"Beranda exception: {at.exception}")

        # 2. Cari Kopi (text query + Hash quick-filter)
        at.session_state["page"] = "Cari Kopi"
        at.session_state["q"] = "ethiopia"
        at.session_state["q_roast"] = ["Medium-Light"]
        at.run()
        self.assertEqual(len(at.exception), 0, f"Cari Kopi exception: {at.exception}")

        # 3. Katalog (AVL + Binary Search + Hash Intersection + Merge Sort)
        at.session_state["page"] = "Katalog"
        at.session_state["f_roast"] = ["Light"]
        at.session_state["f_tags"] = ["Chocolate"]
        at.session_state["f_rating"] = (90, 96)
        at.session_state["f_pmin"] = 4.0
        at.session_state["f_pmax"] = 12.0
        at.run()
        self.assertEqual(len(at.exception), 0, f"Katalog exception: {at.exception}")

        # 4. Jelajah (Pohon Roaster, Rantai Rasa, Rating Terdekat)
        at.session_state["page"] = "Jelajah"
        at.run()
        self.assertEqual(len(at.exception), 0, f"Jelajah exception: {at.exception}")

        # 5. Rak Saya (O(1) lookup + Insertion Sort + CSV export)
        at.session_state["page"] = "Rak Saya"
        at.session_state["wishlist"] = [1, 2, 3]
        at.session_state["shelf_sort"] = "Harga termurah"
        at.run()
        self.assertEqual(len(at.exception), 0, f"Rak Saya exception: {at.exception}")

        # 6. Bandingkan (O(1) lookup + Radar + ECDF)
        at.session_state["page"] = "Bandingkan"
        at.session_state["compare_ids"] = [1, 2]
        at.run()
        self.assertEqual(len(at.exception), 0, f"Bandingkan exception: {at.exception}")

        # 7. Detail Kopi dialog (Hash lookup O(1) + ECDF percentile badges)
        at.session_state["reopen"] = 1
        at.run()
        self.assertEqual(len(at.exception), 0, f"Detail dialog exception: {at.exception}")
