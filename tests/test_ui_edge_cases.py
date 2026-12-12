import os
import unittest

from streamlit.testing.v1 import AppTest

import ui


APP_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "app.py")


class TestBreakUIEdgeCases(unittest.TestCase):
    def test_cupping_card_handles_xss_long_names_empty_fields_and_many_tags(self):
        extreme_coffee = {
            "coffee_id": 9999,
            "name": "<script>alert('xss')</script> Ethiopia Guji Natural Lot #240-Special Reserve & \"O'Connor\" Edition $12.50",
            "roaster": "Northwind Specialty Coffee Roasters & Micro-Lot Cooperative International",
            "roast": "Medium-Light",
            "origin_1": "",
            "origin_2": "Southern Ethiopia Highlands",
            "100g_USD": 132.28,
            "rating": 98,
            "flavor_tags": "Citrus, Berry, Floral, Honey, Caramel, Cocoa, Jasmine, Bergamot, Peach, Spice",
            "asam": 5,
            "pahit": 1,
            "manis": 4,
            "desc_3": "",
        }
        rendered = ui.cupping_card_html(extreme_coffee)
        self.assertNotIn("<script>", rendered)
        self.assertIn("&lt;script&gt;", rendered)
        self.assertNotIn(", Southern Ethiopia Highlands", rendered)  # no orphaned comma
        self.assertIn("Southern Ethiopia Highlands", rendered)
        self.assertIn("$132.28/100g", rendered)
        self.assertIn("+7", rendered)  # 3 chips shown + 7 overflow
        self.assertIn("Ringkasan ulasan belum tersedia.", rendered)
        self.assertIn("width:100%", rendered)
        self.assertIn("width:20%", rendered)

    def test_cupping_card_handles_nan_and_missing_tags(self):
        nan_val = float("nan")
        minimal_coffee = {
            "coffee_id": 1,
            "name": "J",
            "roaster": "",
            "roast": "Dark",
            "origin_1": nan_val,
            "origin_2": nan_val,
            "100g_USD": 0.17,
            "rating": 84,
            "flavor_tags": "",
            "asam": 0,  # out-of-range clamp test
            "pahit": 9,  # out-of-range clamp test
            "manis": "bad",  # non-numeric fallback
            "desc_3": nan_val,
        }
        rendered = ui.cupping_card_html(minimal_coffee)
        self.assertIn("Asal tidak tercatat", rendered)
        self.assertIn("Roaster tidak tercatat", rendered)
        self.assertNotIn("cup-chips", rendered)
        self.assertIn("$0.17/100g", rendered)
        self.assertIn("1/5", rendered)
        self.assertIn("5/5", rendered)

    def test_zero_item_and_extreme_states_in_app(self):
        at = AppTest.from_file(APP_PATH, default_timeout=30)
        at.run()
        self.assertEqual(len(at.exception), 0)

        # Cari Kopi: 0 matches
        at.session_state["page"] = "Cari Kopi"
        at.session_state["q"] = "zzzzzznotacoffeenotfound"
        at.run()
        self.assertEqual(len(at.exception), 0)

        # Katalog: impossible filter combination (0 matches)
        at.session_state["page"] = "Katalog"
        at.session_state["f_roast"] = ["Dark"]
        at.session_state["f_tags"] = ["Jasmine", "Bergamot", "Apple"]
        at.session_state["f_pmin"] = 0.17
        at.session_state["f_pmax"] = 0.20
        at.run()
        self.assertEqual(len(at.exception), 0)

        # Rak Saya: 0 items
        at.session_state["page"] = "Rak Saya"
        at.session_state["wishlist"] = []
        at.run()
        self.assertEqual(len(at.exception), 0)

        # Bandingkan: 0 and 1 items
        at.session_state["page"] = "Bandingkan"
        at.session_state["compare_ids"] = []
        at.run()
        self.assertEqual(len(at.exception), 0)
        at.session_state["compare_ids"] = [1]
        at.run()
        self.assertEqual(len(at.exception), 0)

    def test_cupping_card_promotes_and_highlights_searched_tag(self):
        finca_sophia_like = {
            "coffee_id": 777,
            "name": "GW01 Finca Sophia",
            "roaster": "Equator Coffees",
            "roast": "Light",
            "origin_1": "Boquete",
            "origin_2": "Panama",
            "100g_USD": 35.27,
            "rating": 97,
            "flavor_tags": "Floral, Citrus, Peach, Bergamot",
            "asam": 5,
            "pahit": 1,
            "manis": 4,
            "desc_3": "Sweetly floral and citrus-driven Panama Gesha.",
        }
        rendered = ui.cupping_card_html(finca_sophia_like, highlight_terms=["bergamot"])
        self.assertIn("cup-chip-match'>Bergamot</span>", rendered)
        self.assertIn("+1</span>", rendered)
        self.assertIn("Tag lain: Peach", rendered)

    def test_rebrand_roastledger_and_six_catalog_sorts(self):
        ui_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "ui.py")
        with open(APP_PATH, "r", encoding="utf-8") as f:
            app_src = f.read()
        with open(ui_path, "r", encoding="utf-8") as f:
            ui_src = f.read()
        self.assertIn("RoastLedger", app_src)
        self.assertIn("Roast<span>Ledger</span>", ui_src)
        self.assertNotIn("Koffee Craft", app_src)
        self.assertNotIn("KoffeeCraft", ui_src)
        self.assertNotIn("Paling asam", app_src)
        self.assertNotIn("Paling pahit", app_src)
        self.assertNotIn("Paling manis", app_src)
