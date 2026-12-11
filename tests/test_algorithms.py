import csv
import math
import os
import unittest

import algorithms as alg


DATA_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "data",
    "processed",
    "coffees_clean_full.csv",
)


def load_csv_records():
    records = []
    with open(DATA_PATH, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            row["coffee_id"] = int(row["coffee_id"])
            row["100g_USD"] = float(row["100g_USD"])
            row["rating"] = int(row["rating"])
            row["review_year"] = int(row["review_year"])
            row["agtron_whole"] = float(row["agtron_whole"])
            row["agtron_ground"] = float(row["agtron_ground"])
            row["aroma"] = float(row["aroma"])
            row["acid"] = float(row["acid"])
            row["body"] = float(row["body"])
            row["flavor"] = float(row["flavor"])
            row["aftertaste"] = float(row["aftertaste"])
            row["with_milk"] = float(row["with_milk"])
            row["is_milk_friendly"] = row["is_milk_friendly"] == "True"
            records.append(row)
    return records


def make_coffee(cid, name, rating=90, price=5.0, roast="Medium", tags="Chocolate", country="US", roaster="RoasterA"):
    return {
        "coffee_id": cid,
        "name": name,
        "roaster": roaster,
        "roast": roast,
        "loc_country": country,
        "origin_1": "Huila",
        "origin_2": "Colombia",
        "100g_USD": price,
        "rating": rating,
        "review_year": 2022,
        "flavor_tags": tags,
        "brew_method": "Pour Over / Aeropress",
        "serving_type": "Black / Filter",
    }


def reference_quantile_type7(values, p):
    xs = sorted(values)
    n = len(xs)
    h = (n - 1) * p
    lo = int(math.floor(h))
    hi = int(math.ceil(h))
    frac = h - lo
    return xs[lo] + frac * (xs[hi] - xs[lo])


class TestManualPrimitives(unittest.TestCase):
    def test_panjang_and_selisih(self):
        self.assertEqual(alg.panjang([]), 0)
        self.assertEqual(alg.panjang([10, 20, 30]), 3)
        self.assertEqual(alg.panjang("kopi"), 4)
        self.assertEqual(alg.selisih(5, 12), 7)
        self.assertEqual(alg.selisih(12, 5), 7)
        self.assertEqual(alg.selisih(-3, 4), 7)

    def test_min_max_ceil_clamp_copy(self):
        self.assertEqual(alg.nilai_min(3, 9), 3)
        self.assertEqual(alg.nilai_maks(3, 9), 9)
        self.assertEqual(alg.bulatkan_atas(3.0), 3)
        self.assertEqual(alg.bulatkan_atas(3.01), 4)
        self.assertEqual(alg.bulatkan_atas(0.0), 0)
        self.assertEqual(alg.bulatkan_atas(-2.7), -2)
        self.assertEqual(alg.bulatkan_atas(-2.0), -2)
        self.assertEqual(alg.potong_nilai(10, 1, 5), 5)
        self.assertEqual(alg.potong_nilai(-2, 1, 5), 1)
        self.assertEqual(alg.potong_nilai(3, 1, 5), 3)
        orig = [1, 2, 3]
        copied = alg.salin_list(orig)
        copied.append(4)
        self.assertEqual(orig, [1, 2, 3])
        self.assertEqual(copied, [1, 2, 3, 4])

    def test_string_primitives(self):
        self.assertEqual(alg.huruf_kecil("KOPI ÖŌŪÉÑ 123!"), "kopi öōūéñ 123!")
        self.assertEqual(alg.pecah("  ethiopia   geisha  ", " "), ["ethiopia", "geisha"])
        self.assertEqual(alg.pecah("", " "), [])
        self.assertEqual(alg.rapikan(" \t\nhello world \n "), "hello world")
        self.assertEqual(alg.rapikan("   "), "")
        self.assertTrue(alg.mengandung("ethiopia yirgacheffe", "yirga"))
        self.assertFalse(alg.mengandung("ethiopia", "kenya"))
        self.assertTrue(alg.mengandung("abc", ""))
        self.assertFalse(alg.mengandung("ab", "abcd"))
        self.assertTrue(alg.ada_di_list(["a", "b", "c"], "b"))
        self.assertFalse(alg.ada_di_list(["a", "b", "c"], "z"))

    def test_parse_tags_and_search_blob(self):
        self.assertEqual(alg.parse_tags("Chocolate, Floral ,  Berry "), ["Chocolate", "Floral", "Berry"])
        self.assertEqual(alg.parse_tags(""), [])
        c = make_coffee(1, "Geisha Lot #1", roaster="Onyx", tags="Floral, Citrus")
        blob = alg.buat_search_blob(c)
        self.assertTrue(alg.mengandung(blob, "geisha"))
        self.assertTrue(alg.mengandung(blob, "onyx"))
        self.assertTrue(alg.mengandung(blob, "citrus"))


class TestHashing(unittest.TestCase):
    def test_poly_hash_deterministic_and_order_sensitive(self):
        h1 = alg.poly_hash("listen", m=1000003)
        h2 = alg.poly_hash("listen", m=1000003)
        h3 = alg.poly_hash("silent", m=1000003)
        self.assertEqual(h1, h2)
        self.assertNotEqual(h1, h3)
        self.assertTrue(0 <= h1 < 1000003)

    def test_hash_table_crud_and_update(self):
        ht = alg.HashTable(initial_capacity=11)
        ht.put("a", 1)
        ht.put("b", 2)
        ht.put("a", 99)
        self.assertEqual(ht.get("a"), 99)
        self.assertEqual(ht.get("b"), 2)
        self.assertIsNone(ht.get("missing"))
        self.assertEqual(ht.get("missing", -1), -1)
        self.assertTrue(ht.contains("a"))
        self.assertFalse(ht.contains("missing"))
        self.assertEqual(ht.stats()["size"], 2)

        self.assertTrue(ht.delete("a"))
        self.assertFalse(ht.delete("a"))
        self.assertFalse(ht.contains("a"))
        self.assertEqual(ht.stats()["size"], 1)
        self.assertEqual(ht.keys(), ["b"])
        self.assertEqual(ht.values(), [2])
        self.assertEqual(ht.items(), [("b", 2)])

    def test_hash_table_forced_collisions(self):
        ht = alg.HashTable(initial_capacity=3, max_load_factor=10.0)
        for i in range(6):
            ht.put(f"key_{i}", i * 10)
        stats = ht.stats()
        self.assertGreater(stats["collisions"], 0)
        self.assertEqual(stats["size"], 6)
        for i in range(6):
            self.assertEqual(ht.get(f"key_{i}"), i * 10)

    def test_hash_table_auto_resize(self):
        ht = alg.HashTable(initial_capacity=5, max_load_factor=0.75)
        for i in range(20):
            ht.put(f"item_{i}", i)
        stats = ht.stats()
        self.assertGreater(stats["capacity"], 5)
        self.assertGreaterEqual(stats["resizes"], 1)
        self.assertLessEqual(stats["load_factor"], 0.75)
        for i in range(20):
            self.assertEqual(ht.get(f"item_{i}"), i)

    def test_hash_intersect_edge_cases(self):
        empty_res, _ = alg.hash_intersect([])
        self.assertEqual(empty_res, [])
        disjoint_res, _ = alg.hash_intersect([[1, 2], [3, 4]])
        self.assertEqual(disjoint_res, [])
        common_res, _ = alg.hash_intersect([[1, 2, 3], [2, 3, 4], [3, 5]])
        self.assertEqual(common_res, [3])


class TestSorting(unittest.TestCase):
    def test_merge_sort_stability_and_order(self):
        recs = [
            make_coffee(1, "Beta", rating=92, price=6.0),
            make_coffee(2, "alpha", rating=95, price=5.0),
            make_coffee(3, "Gamma", rating=92, price=7.0),
            make_coffee(4, "Delta", rating=92, price=4.0),
        ]
        asc, meta = alg.merge_sort(recs, key="rating", descending=False)
        self.assertEqual([c["coffee_id"] for c in asc], [1, 3, 4, 2])
        self.assertEqual(meta["total_items"], 4)

        desc, _ = alg.merge_sort(recs, key="rating", descending=True)
        self.assertEqual([c["coffee_id"] for c in desc], [2, 1, 3, 4])

        by_name, _ = alg.merge_sort(recs, key="name", descending=False)
        self.assertEqual([c["coffee_id"] for c in by_name], [2, 1, 4, 3])

        empty_sorted, _ = alg.merge_sort([], key="rating")
        self.assertEqual(empty_sorted, [])

    def test_insertion_sort_adaptive_and_stable(self):
        already = [1, 2, 3, 4, 5]
        out, meta = alg.insertion_sort(already)
        self.assertEqual(out, [1, 2, 3, 4, 5])
        self.assertEqual(meta["shifts"], 0)

        recs = [
            make_coffee(10, "A", rating=90),
            make_coffee(11, "B", rating=88),
            make_coffee(12, "C", rating=90),
        ]
        sorted_recs, _ = alg.insertion_sort(recs, key="rating", descending=False)
        self.assertEqual([c["coffee_id"] for c in sorted_recs], [11, 10, 12])

        by_fn, _ = alg.insertion_sort(recs, key=lambda c: c["name"], descending=True)
        self.assertEqual([c["coffee_id"] for c in by_fn], [12, 11, 10])

    def test_quickselect_median_and_quantiles(self):
        vals = [9, 1, 5, 5, 5, 3, 7, 5, 2]
        self.assertEqual(alg.quickselect(vals, 0), 1)
        self.assertEqual(alg.quickselect(vals, 4), 5)
        self.assertEqual(alg.quickselect(vals, len(vals) - 1), 9)
        self.assertEqual(vals, [9, 1, 5, 5, 5, 3, 7, 5, 2])  # input not mutated

        with self.assertRaises(ValueError):
            alg.quickselect([], 0)
        with self.assertRaises(ValueError):
            alg.quickselect([1, 2], 2)

        self.assertEqual(alg.manual_median([10, 2, 6]), 6)
        self.assertAlmostEqual(alg.manual_median([10, 2, 6, 4]), 5.0)

        sample = [12.5, 4.0, 7.5, 9.0, 4.0, 15.0, 6.2, 8.8]
        for p in (0.0, 0.25, 0.5, 0.75, 0.9, 1.0):
            self.assertAlmostEqual(
                alg.manual_quantile(sample, p),
                reference_quantile_type7(sample, p),
                places=6,
            )


class TestSearching(unittest.TestCase):
    def test_linear_search_with_and_without_blob(self):
        c1 = make_coffee(1, "Ethiopia Yirgacheffe", roaster="Onyx", tags="Floral, Citrus")
        c2 = make_coffee(2, "Colombia Huila", roaster="Counter Culture", tags="Chocolate, Caramel")
        c3 = make_coffee(3, "Kenya AA", roaster="Onyx", tags="Berry, Citrus")
        recs = [c1, c2, c3]

        res, meta = alg.linear_search(recs, "onyx citrus")
        self.assertEqual([c["coffee_id"] for c in res], [1, 3])
        self.assertEqual(meta["total_scanned"], 3)
        self.assertEqual(meta["total_matched"], 2)

        for c in recs:
            c["_search_blob"] = alg.buat_search_blob(c)
        res_blob, _ = alg.linear_search(recs, "onyx citrus")
        self.assertEqual([c["coffee_id"] for c in res_blob], [1, 3])

        none_res, _ = alg.linear_search(recs, "nonexistent")
        self.assertEqual(none_res, [])

    def test_bounds_binary_search_and_ecdf(self):
        xs = [10, 20, 20, 20, 35, 50]
        self.assertEqual(alg.lower_bound(xs, 5), 0)
        self.assertEqual(alg.lower_bound(xs, 20), 1)
        self.assertEqual(alg.upper_bound(xs, 20), 4)
        self.assertEqual(alg.upper_bound(xs, 50), 6)
        self.assertEqual(alg.lower_bound([], 10), 0)

        idx = alg.binary_search_rec(xs, 35)
        self.assertEqual(idx, 4)
        self.assertEqual(alg.binary_search_rec(xs, 25), -1)
        self.assertEqual(alg.binary_search_rec([], 10), -1)

        p_empty, _ = alg.ecdf_percentile([], 10)
        self.assertEqual(p_empty, 0.0)
        p_low, _ = alg.ecdf_percentile(xs, 5)
        self.assertEqual(p_low, 0.0)
        p_mid, _ = alg.ecdf_percentile(xs, 20)
        self.assertAlmostEqual(p_mid, (4 / 6) * 100.0)
        p_high, _ = alg.ecdf_percentile(xs, 50)
        self.assertEqual(p_high, 100.0)

    def test_binary_range_search(self):
        recs = [make_coffee(i, f"C{i}", price=float(p)) for i, p in enumerate([2.0, 4.5, 4.5, 6.0, 9.0], 1)]
        pairs = [[c["100g_USD"], c] for c in recs]
        res, meta = alg.binary_range_search(pairs, 4.5, 6.0)
        self.assertEqual([c["coffee_id"] for c in res], [2, 3, 4])
        self.assertEqual(meta["total_matched"], 3)

        rev_res, _ = alg.binary_range_search(pairs, 6.0, 4.5)
        self.assertEqual([c["coffee_id"] for c in rev_res], [2, 3, 4])


class TestTrees(unittest.TestCase):
    def _assert_avl_valid(self, tree):
        self.assertTrue(tree.is_balanced())
        inorder_vals = tree.inorder()
        for i in range(1, len(inorder_vals)):
            self.assertLess(inorder_vals[i - 1], inorder_vals[i])

    def test_avl_four_rotations(self):
        cases = [
            ("LL", [30, 20, 10], 20),
            ("RR", [10, 20, 30], 20),
            ("LR", [30, 10, 20], 20),
            ("RL", [10, 30, 20], 20),
        ]
        for label, seq, expected_root in cases:
            with self.subTest(rotation=label):
                tree = alg.RatingAVLTree()
                for idx, val in enumerate(seq, 1):
                    tree.insert(make_coffee(idx, f"C{val}", rating=val))
                self.assertEqual(tree.root.rating, expected_root)
                self.assertGreaterEqual(tree.rotation_types[label], 1)
                self._assert_avl_valid(tree)

    def test_avl_sorted_insert_stays_logarithmic(self):
        tree = alg.RatingAVLTree()
        for i in range(1, 101):
            tree.insert(make_coffee(i, f"C{i}", rating=i))
        self._assert_avl_valid(tree)
        self.assertLessEqual(tree.height(), 8)
        self.assertEqual(tree.total_nodes, 100)

    def test_avl_empty_closest(self):
        tree = alg.RatingAVLTree()
        rating, coffees, meta = tree.find_closest_rating(95)
        self.assertIsNone(rating)
        self.assertEqual(coffees, [])
        self.assertEqual(meta["total_nodes"], 0)

    def test_binary_heap_and_top_k(self):
        heap = alg.BinaryHeap()
        with self.assertRaises(IndexError):
            heap.pop()
        for p, v in [(5, "e"), (1, "a"), (3, "c"), (1, "a2")]:
            heap.push(p, v)
        self.assertEqual(heap.peek()[0], 1)
        popped = [heap.pop()[0] for _ in range(4)]
        self.assertEqual(popped, [1, 1, 3, 5])

        recs = [
            make_coffee(1, "A", rating=90, price=10.0),
            make_coffee(2, "B", rating=96, price=8.0),
            make_coffee(3, "C", rating=94, price=4.0),
            make_coffee(4, "D", rating=96, price=12.0),
        ]
        top2, _ = alg.heap_top_k(recs, 2, key="rating")
        self.assertEqual([c["rating"] for c in top2], [96, 96])
        self.assertEqual(alg.heap_top_k(recs, 0, key="rating")[0], [])
        self.assertEqual(alg.heap_top_k([], 3, key="rating")[0], [])

        best_val, _ = alg.heap_top_k(recs, 2, key_fn=lambda c: c["rating"] / c["100g_USD"])
        self.assertEqual(best_val[0]["coffee_id"], 3)


class TestRecursion(unittest.TestCase):
    def test_flavor_chain_no_duplicates_and_stops_cleanly(self):
        recs = [
            make_coffee(1, "Start", tags="Floral, Citrus, Berry"),
            make_coffee(2, "MatchTwo", tags="Floral, Citrus"),
            make_coffee(3, "MatchOne", tags="Citrus, Nutty"),
            make_coffee(4, "Isolated", tags="Smoky, Cedar"),
        ]
        chain, meta = alg.find_similar_flavor_chain(recs, 1, max_depth=4)
        ids = [step["coffee"]["coffee_id"] for step in chain]
        self.assertEqual(ids, [1, 2, 3])
        self.assertEqual(meta["depth_reached"], 2)

        missing_chain, _ = alg.find_similar_flavor_chain(recs, 999, max_depth=3)
        self.assertEqual(missing_chain, [])


class TestRealDatasetIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = load_csv_records()
        for c in cls.records:
            c["_tags_list"] = alg.parse_tags(c["flavor_tags"])
            c["_search_blob"] = alg.buat_search_blob(c)
        cls.id_table, _ = alg.build_id_hash_table(cls.records)
        cls.tag_index, _ = alg.build_inverted_index(cls.records, "flavor_tags", is_multi_tag=True)
        cls.roast_index, _ = alg.build_inverted_index(cls.records, "roast")
        cls.avl = alg.build_rating_avl(cls.records)

    def test_id_hash_lookup_all_2032(self):
        self.assertEqual(len(self.records), 2032)
        self.assertEqual(self.id_table.stats()["size"], 2032)
        for idx in (0, len(self.records) // 2, len(self.records) - 1):
            expected = self.records[idx]
            self.assertEqual(self.id_table.get(expected["coffee_id"]), expected)

    def test_inverted_index_and_intersect_parity(self):
        choco = self.tag_index.get("Chocolate", [])
        berry = self.tag_index.get("Berry", [])
        light = self.roast_index.get("Light", [])
        got, _ = alg.hash_intersect([choco, berry, light])
        got_ids = sorted(c["coffee_id"] for c in got)

        expected_ids = sorted(
            c["coffee_id"]
            for c in self.records
            if c["roast"] == "Light"
            and "Chocolate" in c["_tags_list"]
            and "Berry" in c["_tags_list"]
        )
        self.assertEqual(got_ids, expected_ids)

    def test_avl_vs_brute_force_on_real_data(self):
        self.assertTrue(self.avl.is_balanced())
        inorder = self.avl.inorder()
        self.assertEqual(inorder, sorted(inorder))

        got_range, _ = self.avl.range_query(92, 95)
        got_ids = sorted(c["coffee_id"] for c in got_range)
        expected_ids = sorted(c["coffee_id"] for c in self.records if 92 <= c["rating"] <= 95)
        self.assertEqual(got_ids, expected_ids)

        for target in (50, 94, 100):
            closest_r, closest_coffees, _ = self.avl.find_closest_rating(target)
            distinct_ratings = {c["rating"] for c in self.records}
            best_diff = min(abs(r - target) for r in distinct_ratings)
            self.assertEqual(abs(closest_r - target), best_diff)
            expected_cids = sorted(c["coffee_id"] for c in self.records if c["rating"] == closest_r)
            self.assertEqual(sorted(c["coffee_id"] for c in closest_coffees), expected_cids)

    def test_binary_range_search_vs_brute_force_real_prices(self):
        sorted_by_price, _ = alg.merge_sort(self.records, key="100g_USD", descending=False)
        pairs = [[c["100g_USD"], c] for c in sorted_by_price]
        got, _ = alg.binary_range_search(pairs, 5.0, 8.5)
        got_ids = sorted(c["coffee_id"] for c in got)
        expected_ids = sorted(c["coffee_id"] for c in self.records if 5.0 <= c["100g_USD"] <= 8.5)
        self.assertEqual(got_ids, expected_ids)

    def test_quickselect_quantile_vs_reference_real_prices(self):
        prices = [c["100g_USD"] for c in self.records]
        for p in (0.25, 0.5, 0.75, 0.9):
            self.assertAlmostEqual(alg.manual_quantile(prices, p), reference_quantile_type7(prices, p), places=6)

    def test_heap_top_k_vs_full_sort_real_data(self):
        top5, _ = alg.heap_top_k(self.records, 5, key="rating")
        full_sorted = sorted(self.records, key=lambda c: c["rating"], reverse=True)[:5]
        self.assertEqual([c["rating"] for c in top5], [c["rating"] for c in full_sorted])

    def test_general_origin_tree_counts_2032(self):
        tree = alg.build_origin_tree(self.records)
        self.assertEqual(alg.count_tree_leaves_recursive(tree), 2032)
        summaries = alg.tree_country_summaries_recursive(tree)
        self.assertEqual(sum(s["coffee_count"] for s in summaries), 2032)

    def test_flavor_chain_parity_with_and_without_indexes(self):
        cid = self.records[0]["coffee_id"]
        c_fast, m_fast = alg.find_similar_flavor_chain(
            self.records, cid, max_depth=3, id_table=self.id_table, tag_index=self.tag_index
        )
        c_compat, m_compat = alg.find_similar_flavor_chain(self.records, cid, max_depth=3)
        self.assertEqual(m_fast["depth_reached"], 3)
        self.assertEqual(len(c_fast), 4)
        self.assertEqual(len(c_compat), 4)
        self.assertEqual(len({s["coffee"]["coffee_id"] for s in c_fast}), 4)
        self.assertEqual([s["coffee"]["coffee_id"] for s in c_fast], [s["coffee"]["coffee_id"] for s in c_compat])

    def test_ecdf_percentile_vs_brute_force_real_data(self):
        sorted_ratings = sorted(float(c["rating"]) for c in self.records)
        sorted_prices = sorted(float(c["100g_USD"]) for c in self.records)
        n = len(self.records)
        for target_r in (84.0, 90.0, 93.0, 95.0, 98.0):
            got_r, _ = alg.ecdf_percentile(sorted_ratings, target_r)
            expected_r = (sum(1 for x in sorted_ratings if x <= target_r) / n) * 100.0
            self.assertAlmostEqual(got_r, expected_r, places=9)
        for target_p in (0.17, 4.94, 5.88, 10.0, 132.28):
            got_p, _ = alg.ecdf_percentile(sorted_prices, target_p)
            expected_p = (sum(1 for x in sorted_prices if x <= target_p) / n) * 100.0
            self.assertAlmostEqual(got_p, expected_p, places=9)
