import math
import os
import unittest

import pandas as pd

import analytics as an


DATA_PATH = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "data",
    "processed",
    "coffees_clean_full.csv",
)

ACID_WORDS = {
    "tart": 1, "bright": 1, "juicy": 1, "citrus": 1, "lemon": 1, "crisp": 0.5,
    "tangy": 1, "winy": 1, "lively": 1, "high-toned": 1,
}
ACID_TAGS = {
    "Citrus": 1, "Berry": 0.5, "Apple": 0.5, "Cherry": 0.5, "Bergamot": 0.5,
    "Peach": 0.5, "Tropical": 0.5, "Stone Fruit": 0.5,
}
BITTER_WORDS = {
    "bittersweet": 1, "bitter": 1.5, "smoky": 1, "roasty": 1, "char": 1,
    "pungent": 1, "dark chocolate": 1, "cocoa nib": 1, "scorched": 1.5,
}
BITTER_TAGS = {"Cocoa": 0.5, "Spice": 0.3}
SWEET_WORDS = {
    "sweet": 1, "richly sweet": 1, "deeply sweet": 1, "intensely sweet": 1,
    "syrupy": 1, "honey": 1, "caramel": 1, "molasses": 1, "brown sugar": 1,
    "toffee": 1, "candied": 0.5, "maple": 1, "vanilla": 0.5, "ripe": 0.5,
}
SWEET_TAGS = {
    "Honey": 1, "Caramel": 1, "Vanilla": 1, "Chocolate": 0.5, "Tropical": 0.3,
    "Peach": 0.3, "Stone Fruit": 0.3,
}
ROAST_ACID = {"Light": 2, "Medium-Light": 1.5, "Medium": 0.5, "Medium-Dark": 0, "Dark": -1}
ROAST_BITTER = {"Light": 0, "Medium-Light": 0.5, "Medium": 1.5, "Medium-Dark": 3, "Dark": 4}


def reference_keyword_score(text, tags, words, tag_weights):
    text = str(text).lower()
    score = sum(w for k, w in words.items() if k in text)
    return score + sum(tag_weights.get(t.strip(), 0) for t in str(tags).split(","))


def reference_add_taste_profile(df):
    df = df.copy()
    acid = df["acid"].where(df["acid"] > 0)
    agtron = df["agtron_ground"].where(df["agtron_ground"].between(30, 110))
    raw = pd.DataFrame(index=df.index)
    raw["asam"] = ((acid - 7) * 2).fillna(0) + df["roast"].map(ROAST_ACID) + [
        reference_keyword_score(t, g, ACID_WORDS, ACID_TAGS) for t, g in zip(df["desc_1"], df["flavor_tags"])
    ]
    raw["pahit"] = df["roast"].map(ROAST_BITTER) + ((80 - agtron) / 10).fillna(0) + [
        reference_keyword_score(t, g, BITTER_WORDS, BITTER_TAGS) for t, g in zip(df["desc_1"], df["flavor_tags"])
    ]
    raw["manis"] = [
        reference_keyword_score(t, g, SWEET_WORDS, SWEET_TAGS) for t, g in zip(df["desc_1"], df["flavor_tags"])
    ]
    for key in ("asam", "pahit", "manis"):
        df[key] = (raw[key].rank(pct=True) * 5).apply(math.ceil).clip(1, 5).astype(int)
    return df


def make_synthetic_coffee(
    cid,
    roast="Medium",
    serving="Black / Filter",
    rating=90,
    price=5.0,
    year=2022,
    acid=8.0,
    with_milk=0.0,
    agtron_whole=55.0,
    agtron_ground=75.0,
    aroma=8.0,
    body=8.0,
    flavor=8.0,
    aftertaste=8.0,
    tags="Chocolate",
    desc_1="Balanced cup",
    roaster="RoasterA",
    country="United States",
):
    return {
        "coffee_id": cid,
        "name": f"Coffee {cid}",
        "roaster": roaster,
        "roast": roast,
        "loc_country": country,
        "origin_1": "Huila",
        "origin_2": "Colombia",
        "100g_USD": price,
        "rating": rating,
        "review_year": year,
        "agtron_whole": agtron_whole,
        "agtron_ground": agtron_ground,
        "aroma": aroma,
        "acid": acid,
        "body": body,
        "flavor": flavor,
        "aftertaste": aftertaste,
        "with_milk": with_milk,
        "serving_type": serving,
        "flavor_tags": tags,
        "brew_method": "Pour Over / Aeropress",
        "desc_1": desc_1,
    }


class TestManualMathAndStats(unittest.TestCase):
    def test_akar_kuadrat(self):
        self.assertEqual(an.akar_kuadrat(0), 0.0)
        self.assertEqual(an.akar_kuadrat(-4), 0.0)
        self.assertAlmostEqual(an.akar_kuadrat(1), 1.0, places=9)
        self.assertAlmostEqual(an.akar_kuadrat(4), 2.0, places=9)
        self.assertAlmostEqual(an.akar_kuadrat(2), math.sqrt(2), places=9)
        self.assertAlmostEqual(an.akar_kuadrat(0.25), 0.5, places=9)

    def test_welford_stats(self):
        empty = an.welford_stats([])
        self.assertEqual(empty["count"], 0)
        self.assertEqual(empty["mean"], 0.0)

        single = an.welford_stats([7.5])
        self.assertEqual(single["count"], 1)
        self.assertEqual(single["mean"], 7.5)
        self.assertEqual(single["variance"], 0.0)
        self.assertEqual(single["std"], 0.0)

        vals = [10.0, 12.0, 23.0, 23.0, 16.0, 23.0, 21.0, 16.0]
        res = an.welford_stats(vals)
        s = pd.Series(vals)
        self.assertEqual(res["count"], len(vals))
        self.assertAlmostEqual(res["mean"], float(s.mean()), places=9)
        self.assertAlmostEqual(res["variance"], float(s.var(ddof=1)), places=9)
        self.assertAlmostEqual(res["std"], float(s.std(ddof=1)), places=9)

    def test_pearson_correlation(self):
        self.assertAlmostEqual(an.pearson_correlation([1, 2, 3, 4], [2, 4, 6, 8]), 1.0, places=9)
        self.assertAlmostEqual(an.pearson_correlation([1, 2, 3, 4], [8, 6, 4, 2]), -1.0, places=9)
        self.assertEqual(an.pearson_correlation([1, 1, 1], [2, 3, 4]), 0.0)
        self.assertEqual(an.pearson_correlation([], []), 0.0)
        self.assertEqual(an.pearson_correlation([1], [2]), 0.0)


class TestSyntheticAnalytics(unittest.TestCase):
    def test_compute_taste_profiles_does_not_mutate_and_ranks_correctly(self):
        c1 = make_synthetic_coffee(
            1, roast="Light", acid=9.5, agtron_ground=95.0,
            tags="Citrus, Berry", desc_1="Bright juicy tart lemon acidity"
        )
        c2 = make_synthetic_coffee(
            2, roast="Dark", acid=6.0, agtron_ground=38.0,
            tags="Cocoa, Spice", desc_1="Smoky bitter dark chocolate char"
        )
        c3 = make_synthetic_coffee(
            3, roast="Medium", acid=8.0, agtron_ground=70.0,
            tags="Honey, Caramel", desc_1="Intensely sweet syrupy honey brown sugar"
        )
        raw_recs = [c1, c2, c3]
        enriched, meta = an.compute_taste_profiles(raw_recs)

        self.assertNotIn("asam", c1)  # input not mutated
        self.assertEqual(meta["total_items"], 3)
        for c in enriched:
            for k in ("asam", "pahit", "manis"):
                self.assertIn(c[k], (1, 2, 3, 4, 5))

        e1, e2, e3 = enriched
        self.assertGreater(e1["asam"], e2["asam"])
        self.assertGreater(e2["pahit"], e1["pahit"])
        self.assertGreater(e3["manis"], e1["manis"])

        empty_res, _ = an.compute_taste_profiles([])
        self.assertEqual(empty_res, [])

    def test_transparency_audit_synthetic(self):
        recs = [
            make_synthetic_coffee(1, serving="Black / Filter", acid=8.0, with_milk=0.0, agtron_whole=55.0, agtron_ground=75.0, rating=94, price=8.0, roaster="R1", country="US", tags="Citrus, Berry"),
            make_synthetic_coffee(2, serving="With Milk / Espresso", acid=0.0, with_milk=9.0, agtron_whole=0.0, agtron_ground=25.0, rating=90, price=4.0, roaster="R2", country="TW", tags="Cocoa"),
        ]
        enriched, _ = an.compute_taste_profiles(recs)
        audit, meta = an.build_data_transparency_audit(enriched)

        self.assertEqual(meta["total_items"], 2)
        self.assertEqual(audit["total_records"], 2)
        self.assertEqual(audit["unique_roasters"], 2)
        self.assertEqual(audit["unique_countries"], 2)
        self.assertEqual(audit["unique_flavor_tags"], 3)
        self.assertEqual(audit["completeness"]["black_total"], 1)
        self.assertEqual(audit["completeness"]["black_with_acid"], 1)
        self.assertEqual(audit["completeness"]["milk_total"], 1)
        self.assertEqual(audit["completeness"]["milk_with_score"], 1)
        self.assertEqual(audit["completeness"]["agtron_whole_valid"], 1)
        self.assertEqual(audit["completeness"]["agtron_whole_invalid"], 1)
        self.assertEqual(audit["completeness"]["agtron_ground_in_formula_range"], 1)
        self.assertTrue(len(audit["taste_formula_docs"]) >= 3)

    def test_dashboard_aggregates_ignore_zeros_in_sensory(self):
        recs = [
            make_synthetic_coffee(1, roast="Light", serving="Black / Filter", acid=9.0, with_milk=0.0, rating=94, price=8.0, year=2023),
            make_synthetic_coffee(2, roast="Light", serving="Black / Filter", acid=8.0, with_milk=0.0, rating=92, price=6.0, year=2021),
            make_synthetic_coffee(3, roast="Dark", serving="With Milk / Espresso", acid=0.0, with_milk=8.5, rating=88, price=4.0, year=2021),
        ]
        enriched, _ = an.compute_taste_profiles(recs)
        agg, _ = an.build_dashboard_aggregates(enriched)

        roast_counts = {row["roast"]: row["count"] for row in agg["roast_distribution"]}
        self.assertEqual([row["roast"] for row in agg["roast_distribution"]], an.ROAST_ORDER)
        self.assertEqual(roast_counts["Light"], 2)
        self.assertEqual(roast_counts["Medium"], 0)
        self.assertEqual(roast_counts["Dark"], 1)

        years = [row["review_year"] for row in agg["yearly_trend"]]
        self.assertEqual(years, [2021, 2023])

        by_roast = {row["roast"]: row for row in agg["sensory_by_roast"]}
        self.assertAlmostEqual(by_roast["Light"]["acid"], 8.5)
        self.assertIsNone(by_roast["Light"]["with_milk"])
        self.assertIsNone(by_roast["Dark"]["acid"])
        self.assertAlmostEqual(by_roast["Dark"]["with_milk"], 8.5)


class TestRealDatasetAnalyticsParity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw_df = pd.read_csv(DATA_PATH)
        cls.ref_df = reference_add_taste_profile(cls.raw_df)
        cls.raw_records = cls.raw_df.to_dict(orient="records")
        cls.enriched_records, cls.taste_meta = an.compute_taste_profiles(cls.raw_records)
        cls.audit, cls.audit_meta = an.build_data_transparency_audit(cls.enriched_records)
        cls.agg, cls.agg_meta = an.build_dashboard_aggregates(cls.enriched_records)

    def test_taste_profiles_match_pandas_100_percent_on_2032_rows(self):
        self.assertEqual(len(self.enriched_records), 2032)
        mismatches = []
        for idx, rec in enumerate(self.enriched_records):
            for col in ("asam", "pahit", "manis"):
                expected = int(self.ref_df.iloc[idx][col])
                if rec[col] != expected:
                    mismatches.append((rec["coffee_id"], col, rec[col], expected))
        self.assertEqual(mismatches, [], f"Found taste mismatches: {mismatches[:5]}")

    def test_transparency_audit_parity_on_2032_rows(self):
        df = self.ref_df
        a = self.audit
        self.assertEqual(a["total_records"], 2032)
        self.assertEqual(a["unique_roasters"], int(df["roaster"].nunique()))
        self.assertEqual(a["unique_countries"], int(df["loc_country"].nunique()))
        unique_tags = {t.strip() for v in df["flavor_tags"] for t in str(v).split(",") if t.strip()}
        self.assertEqual(a["unique_flavor_tags"], len(unique_tags))

        for col, key in (("rating", "rating"), ("100g_USD", "price")):
            self.assertEqual(a[key]["min"], float(df[col].min()))
            self.assertEqual(a[key]["max"], float(df[col].max()))
            self.assertAlmostEqual(a[key]["mean"], float(df[col].mean()), places=6)
            self.assertAlmostEqual(a[key]["variance"], float(df[col].var(ddof=1)), places=6)
            self.assertAlmostEqual(a[key]["std"], float(df[col].std(ddof=1)), places=6)
            self.assertAlmostEqual(a[key]["median"], float(df[col].median()), places=6)
            self.assertAlmostEqual(a[key]["q1"], float(df[col].quantile(0.25)), places=6)
            self.assertAlmostEqual(a[key]["q3"], float(df[col].quantile(0.75)), places=6)
            self.assertAlmostEqual(a[key]["p90"], float(df[col].quantile(0.90)), places=6)

        comp = a["completeness"]
        black_mask = df["serving_type"] == "Black / Filter"
        milk_mask = df["serving_type"] == "With Milk / Espresso"
        self.assertEqual(comp["black_total"], int(black_mask.sum()))
        self.assertEqual(comp["black_with_acid"], int((black_mask & (df["acid"] > 0)).sum()))
        self.assertEqual(comp["milk_total"], int(milk_mask.sum()))
        self.assertEqual(comp["milk_with_score"], int((milk_mask & (df["with_milk"] > 0)).sum()))
        self.assertEqual(comp["agtron_whole_valid"], int(((df["agtron_whole"] > 0) & (df["agtron_whole"] <= 150)).sum()))
        self.assertEqual(comp["agtron_ground_valid"], int(((df["agtron_ground"] > 0) & (df["agtron_ground"] <= 150)).sum()))
        self.assertEqual(comp["agtron_ground_in_formula_range"], int(df["agtron_ground"].between(30, 110).sum()))

    def test_dashboard_aggregates_parity_on_2032_rows(self):
        df = self.ref_df
        agg = self.agg

        # Roast distribution
        expected_roast = df["roast"].value_counts().reindex(an.ROAST_ORDER).fillna(0)
        got_roast = {r["roast"]: r["count"] for r in agg["roast_distribution"]}
        for r in an.ROAST_ORDER:
            self.assertEqual(got_roast[r], int(expected_roast[r]))

        # Serving distribution
        expected_serving = df["serving_type"].value_counts()
        got_serving = {r["serving_type"]: r["count"] for r in agg["serving_distribution"]}
        self.assertEqual(got_serving, {k: int(v) for k, v in expected_serving.items()})

        # Yearly trend
        expected_trend = df.groupby("review_year").agg(avg_rating=("rating", "mean"), count=("coffee_id", "count"))
        self.assertEqual(len(agg["yearly_trend"]), len(expected_trend))
        for row in agg["yearly_trend"]:
            yr = row["review_year"]
            self.assertEqual(row["count"], int(expected_trend.loc[yr, "count"]))
            self.assertAlmostEqual(row["avg_rating"], float(expected_trend.loc[yr, "avg_rating"]), places=6)

        # Price Pearson correlations
        expected_corr = df[["100g_USD", "rating", "aroma", "body", "flavor", "aftertaste"]].corr()["100g_USD"].drop("100g_USD")
        got_corr = {r["metric"]: r["correlation"] for r in agg["price_correlations"]}
        for col in ("rating", "aroma", "body", "flavor", "aftertaste"):
            self.assertAlmostEqual(got_corr[col], float(expected_corr[col]), places=6)

        # Sensory by roast & serving (masking 0)
        scores = df[["roast", "serving_type", "aroma", "acid", "body", "flavor", "aftertaste", "with_milk"]].copy()
        scores[["acid", "with_milk"]] = scores[["acid", "with_milk"]].mask(scores[["acid", "with_milk"]] == 0)
        exp_by_roast = scores.groupby("roast")[an.SENSORY_COLS].mean()
        for row in agg["sensory_by_roast"]:
            r = row["roast"]
            for col in an.SENSORY_COLS:
                exp_val = exp_by_roast.loc[r, col]
                if pd.isna(exp_val):
                    self.assertIsNone(row[col])
                else:
                    self.assertAlmostEqual(row[col], float(exp_val), places=6)

        exp_by_serv = scores.groupby("serving_type")[an.SENSORY_COLS].mean()
        for row in agg["sensory_by_serving"]:
            s = row["serving_type"]
            for col in an.SENSORY_COLS:
                exp_val = exp_by_serv.loc[s, col]
                if pd.isna(exp_val):
                    self.assertIsNone(row[col])
                else:
                    self.assertAlmostEqual(row[col], float(exp_val), places=6)

        # Taste by roast
        exp_taste = df.groupby("roast")[["asam", "pahit", "manis"]].mean().reindex(an.ROAST_ORDER)
        for row in agg["taste_by_roast"]:
            r = row["roast"]
            for col in ("asam", "pahit", "manis"):
                self.assertAlmostEqual(row[col], float(exp_taste.loc[r, col]), places=6)
