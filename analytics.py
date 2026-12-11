"""
Modul Analitik, Profil Rasa, dan Audit Transparansi Data untuk Koffee Craft.
Diimplementasikan 100% manual di atas primitif dan struktur dari algorithms.py
(tanpa built-in len, sorted, min, max, sum, abs, set, range, enumerate, zip,
dan tanpa analitik pandas/numpy seperti rank, corr, groupby, quantile).
"""
import time

from algorithms import (
    HashTable,
    buat_search_blob,
    bulatkan_atas,
    huruf_kecil,
    manual_median,
    manual_quantile,
    mengandung,
    merge_sort,
    nilai_maks,
    nilai_min,
    panjang,
    parse_tags,
    potong_nilai,
)


ROAST_ORDER = ["Light", "Medium-Light", "Medium", "Medium-Dark", "Dark"]
TASTES = [("asam", "Asam"), ("pahit", "Pahit"), ("manis", "Manis")]
TASTE_LEVELS = {
    1: "Sangat rendah",
    2: "Rendah",
    3: "Sedang",
    4: "Tinggi",
    5: "Sangat tinggi",
}
SENSORY_COLS = ["aroma", "acid", "body", "flavor", "aftertaste", "with_milk"]
CORR_COLS = ["rating", "aroma", "body", "flavor", "aftertaste"]


def _ms_since(start):
    return (time.perf_counter() - start) * 1000


def _is_nan(val):
    return val is None or val != val


def _safe_str(val):
    if _is_nan(val):
        return ""
    return str(val)


def _build_weight_table(pairs):
    table = HashTable(initial_capacity=37, max_load_factor=0.75)
    for pair in pairs:
        table.put(pair[0], pair[1])
    return table


ACID_WORD_PAIRS = [
    ["tart", 1], ["bright", 1], ["juicy", 1], ["citrus", 1], ["lemon", 1],
    ["crisp", 0.5], ["tangy", 1], ["winy", 1], ["lively", 1], ["high-toned", 1],
]
ACID_TAG_PAIRS = [
    ["Citrus", 1], ["Berry", 0.5], ["Apple", 0.5], ["Cherry", 0.5],
    ["Bergamot", 0.5], ["Peach", 0.5], ["Tropical", 0.5], ["Stone Fruit", 0.5],
]
BITTER_WORD_PAIRS = [
    ["bittersweet", 1], ["bitter", 1.5], ["smoky", 1], ["roasty", 1],
    ["char", 1], ["pungent", 1], ["dark chocolate", 1], ["cocoa nib", 1],
    ["scorched", 1.5],
]
BITTER_TAG_PAIRS = [["Cocoa", 0.5], ["Spice", 0.3]]
SWEET_WORD_PAIRS = [
    ["sweet", 1], ["richly sweet", 1], ["deeply sweet", 1], ["intensely sweet", 1],
    ["syrupy", 1], ["honey", 1], ["caramel", 1], ["molasses", 1],
    ["brown sugar", 1], ["toffee", 1], ["candied", 0.5], ["maple", 1],
    ["vanilla", 0.5], ["ripe", 0.5],
]
SWEET_TAG_PAIRS = [
    ["Honey", 1], ["Caramel", 1], ["Vanilla", 1], ["Chocolate", 0.5],
    ["Tropical", 0.3], ["Peach", 0.3], ["Stone Fruit", 0.3],
]
ROAST_ACID_TABLE = _build_weight_table([
    ["Light", 2], ["Medium-Light", 1.5], ["Medium", 0.5], ["Medium-Dark", 0], ["Dark", -1],
])
ROAST_BITTER_TABLE = _build_weight_table([
    ["Light", 0], ["Medium-Light", 0.5], ["Medium", 1.5], ["Medium-Dark", 3], ["Dark", 4],
])
ACID_TAG_TABLE = _build_weight_table(ACID_TAG_PAIRS)
BITTER_TAG_TABLE = _build_weight_table(BITTER_TAG_PAIRS)
SWEET_TAG_TABLE = _build_weight_table(SWEET_TAG_PAIRS)


# ==============================================================================
# 1. MATEMATIKA & STATISTIK MANUAL (SQRT, WELFORD, PEARSON)
# ==============================================================================

def akar_kuadrat(x):
    """Hitung akar kuadrat dengan metode iteratif Newton-Raphson."""
    if x <= 0:
        return 0.0
    tebakan = x if x >= 1.0 else 1.0
    langkah = 0
    while langkah < 40:
        berikutnya = 0.5 * (tebakan + x / tebakan)
        beda = tebakan - berikutnya
        if beda < 0:
            beda = -beda
        if beda <= 1e-13:
            return berikutnya
        tebakan = berikutnya
        langkah += 1
    return tebakan


def welford_stats(values):
    """Hitung rata-rata, varians sampel (ddof=1), dan simpangan baku dalam 1 pass."""
    n = 0
    mean = 0.0
    m2 = 0.0
    for val in values:
        x = float(val)
        n += 1
        delta = x - mean
        mean += delta / n
        m2 += delta * (x - mean)

    if n == 0:
        return {"count": 0, "mean": 0.0, "variance": 0.0, "std": 0.0}
    if n == 1:
        return {"count": 1, "mean": mean, "variance": 0.0, "std": 0.0}

    variance = m2 / (n - 1)
    return {
        "count": n,
        "mean": mean,
        "variance": variance,
        "std": akar_kuadrat(variance),
    }


def pearson_correlation(xs, ys):
    """Hitung koefisien korelasi Pearson r secara manual."""
    n = panjang(xs)
    if n < 2 or n != panjang(ys):
        return 0.0

    sum_x = 0.0
    sum_y = 0.0
    i = 0
    while i < n:
        sum_x += float(xs[i])
        sum_y += float(ys[i])
        i += 1
    mean_x = sum_x / n
    mean_y = sum_y / n

    sxy = 0.0
    sxx = 0.0
    syy = 0.0
    i = 0
    while i < n:
        dx = float(xs[i]) - mean_x
        dy = float(ys[i]) - mean_y
        sxy += dx * dy
        sxx += dx * dx
        syy += dy * dy
        i += 1

    if sxx <= 0.0 or syy <= 0.0:
        return 0.0
    return sxy / akar_kuadrat(sxx * syy)


# ==============================================================================
# 2. PROFIL RASA MANUAL (ASAM, PAHIT, MANIS)
# ==============================================================================

def _keyword_score(text_lower, tags_list, word_pairs, tag_table):
    score = 0.0
    for pair in word_pairs:
        if mengandung(text_lower, pair[0]):
            score += pair[1]
    for tag in tags_list:
        w = tag_table.get(tag)
        if w is not None:
            score += w
    return score


def _assign_percentile_scores(raw_values):
    """
    Konversi skor mentah ke skala 1..5 menggunakan average percentile rank
    (diurutkan dengan Merge Sort) tanpa pandas.Series.rank().
    """
    n = panjang(raw_values)
    if n == 0:
        return []

    pairs = []
    i = 0
    while i < n:
        pairs.append([raw_values[i], i])
        i += 1

    sorted_pairs, _ = merge_sort(pairs, key=lambda p: p[0], descending=False)
    scores = [1] * n

    i = 0
    while i < n:
        j = i + 1
        while j < n and sorted_pairs[j][0] == sorted_pairs[i][0]:
            j += 1
        # Rata-rata peringkat 1-based untuk nilai kembar pada rentang [i+1 .. j]
        avg_rank = ((i + 1) + j) / 2.0
        pct = avg_rank / n
        bucket_score = potong_nilai(bulatkan_atas(pct * 5.0), 1, 5)
        k = i
        while k < j:
            orig_idx = sorted_pairs[k][1]
            scores[orig_idx] = int(bucket_score)
            k += 1
        i = j

    return scores


def _copy_dict(d):
    baru = {}
    for k in d:
        baru[k] = d[k]
    return baru


def compute_taste_profiles(records):
    """
    Hitung profil rasa asam, pahit, manis (skala 1..5) serta siapkan
    _tags_list dan _search_blob tanpa memodifikasi list/dict input.
    """
    start = time.perf_counter()
    n = panjang(records)
    if n == 0:
        return [], {
            "algorithm": "Manual Taste Profiler (Hash + Merge Sort Rank)",
            "total_items": 0,
            "time_ms": _ms_since(start),
        }

    enriched = []
    raw_asam = []
    raw_pahit = []
    raw_manis = []

    for rec in records:
        kopi = _copy_dict(rec)
        tags_list = parse_tags(_safe_str(kopi.get("flavor_tags", "")))
        kopi["_tags_list"] = tags_list
        kopi["_search_blob"] = buat_search_blob(kopi)
        enriched.append(kopi)

        text_lower = huruf_kecil(_safe_str(kopi.get("desc_1", "")))
        roast = kopi.get("roast", "")

        acid_val = kopi.get("acid", 0.0)
        acid_comp = (float(acid_val) - 7.0) * 2.0 if (not _is_nan(acid_val) and float(acid_val) > 0.0) else 0.0
        roast_acid = ROAST_ACID_TABLE.get(roast, 0.0)
        asam_score = acid_comp + roast_acid + _keyword_score(text_lower, tags_list, ACID_WORD_PAIRS, ACID_TAG_TABLE)

        agtron_g = kopi.get("agtron_ground", 0.0)
        agtron_comp = (80.0 - float(agtron_g)) / 10.0 if (not _is_nan(agtron_g) and 30.0 <= float(agtron_g) <= 110.0) else 0.0
        roast_bitter = ROAST_BITTER_TABLE.get(roast, 0.0)
        pahit_score = roast_bitter + agtron_comp + _keyword_score(text_lower, tags_list, BITTER_WORD_PAIRS, BITTER_TAG_TABLE)

        manis_score = _keyword_score(text_lower, tags_list, SWEET_WORD_PAIRS, SWEET_TAG_TABLE)

        raw_asam.append(asam_score)
        raw_pahit.append(pahit_score)
        raw_manis.append(manis_score)

    asam_ranks = _assign_percentile_scores(raw_asam)
    pahit_ranks = _assign_percentile_scores(raw_pahit)
    manis_ranks = _assign_percentile_scores(raw_manis)

    i = 0
    while i < n:
        enriched[i]["asam"] = asam_ranks[i]
        enriched[i]["pahit"] = pahit_ranks[i]
        enriched[i]["manis"] = manis_ranks[i]
        i += 1

    meta = {
        "algorithm": "Manual Taste Profiler (Hash + Merge Sort Rank)",
        "total_items": n,
        "time_ms": _ms_since(start),
    }
    return enriched, meta


# ==============================================================================
# 3. AUDIT TRANSPARANSI DATA (1 PASS + WELFORD + QUICKSELECT)
# ==============================================================================

def _build_taste_formula_docs():
    return [
        {
            "dimensi": "Asam (1-5)",
            "sumber": "Skor juri langsung (acid > 0) + tingkat sangrai + kata kunci catatan rasa & tag",
            "rumus": "((acid - 7) * 2) + bobot_roast + bobot_kata_asam + bobot_tag_asam -> peringkat persentil 1..5",
            "catatan": "Jika skor acid juri = 0 (umumnya sajian With Milk / Espresso), komponen juri bernilai 0 dan diestimasi dari sangrai + kata kunci.",
        },
        {
            "dimensi": "Pahit (1-5)",
            "sumber": "Estimasi (tidak ada kolom bitterness di data mentah)",
            "rumus": "bobot_roast_pahit + ((80 - agtron_ground) / 10) + bobot_kata_pahit + bobot_tag_pahit -> peringkat persentil 1..5",
            "catatan": "Agtron ground hanya dipakai bila berada pada rentang wajar 30..110; semakin rendah nilai Agtron, semakin gelap/pahit sangraiannya.",
        },
        {
            "dimensi": "Manis (1-5)",
            "sumber": "Estimasi (tidak ada kolom sweetness di data mentah)",
            "rumus": "bobot_kata_manis (desc_1) + bobot_tag_manis (flavor_tags) -> peringkat persentil 1..5",
            "catatan": "Mengukur frekuensi sinyal kata manis (honey, caramel, syrupy, brown sugar, dll.) dibanding koleksi.",
        },
    ]


def build_data_transparency_audit(records):
    """
    Lakukan 1 pass O(n) + Welford running stats + Quickselect quantiles
    untuk menghasilkan laporan transparansi dan kelengkapan dataset.
    """
    start = time.perf_counter()
    n = panjang(records)
    roaster_set = HashTable(initial_capacity=503, max_load_factor=0.75)
    country_set = HashTable(initial_capacity=67, max_load_factor=0.75)
    tag_set = HashTable(initial_capacity=67, max_load_factor=0.75)

    r_mean = 0.0
    r_m2 = 0.0
    p_mean = 0.0
    p_m2 = 0.0

    r_min = None
    r_max = None
    p_min = None
    p_max = None
    y_min = None
    y_max = None

    rating_vals = []
    price_vals = []

    black_total = 0
    black_with_acid = 0
    acid_rated_total = 0
    milk_total = 0
    milk_with_score = 0
    milk_rated_total = 0
    agtron_whole_valid = 0
    agtron_whole_invalid = 0
    agtron_ground_valid = 0
    agtron_ground_invalid = 0
    agtron_ground_in_formula_range = 0
    missing_desc_count = 0

    idx = 0
    for c in records:
        idx += 1
        roaster_set.put(c["roaster"], True)
        country_set.put(c["loc_country"], True)
        tags = c["_tags_list"] if "_tags_list" in c else parse_tags(_safe_str(c.get("flavor_tags", "")))
        for tag in tags:
            tag_set.put(tag, True)

        rating = float(c["rating"])
        price = float(c["100g_USD"])
        year = int(c["review_year"])

        rating_vals.append(rating)
        price_vals.append(price)

        dr = rating - r_mean
        r_mean += dr / idx
        r_m2 += dr * (rating - r_mean)

        dp = price - p_mean
        p_mean += dp / idx
        p_m2 += dp * (price - p_mean)

        if r_min is None:
            r_min = r_max = rating
            p_min = p_max = price
            y_min = y_max = year
        else:
            r_min = nilai_min(r_min, rating)
            r_max = nilai_maks(r_max, rating)
            p_min = nilai_min(p_min, price)
            p_max = nilai_maks(p_max, price)
            y_min = nilai_min(y_min, year)
            y_max = nilai_maks(y_max, year)

        serving = c.get("serving_type", "")
        acid = float(c.get("acid", 0.0)) if not _is_nan(c.get("acid", 0.0)) else 0.0
        with_milk = float(c.get("with_milk", 0.0)) if not _is_nan(c.get("with_milk", 0.0)) else 0.0

        if acid > 0.0:
            acid_rated_total += 1
        if with_milk > 0.0:
            milk_rated_total += 1

        if serving == "Black / Filter":
            black_total += 1
            if acid > 0.0:
                black_with_acid += 1
        elif serving == "With Milk / Espresso":
            milk_total += 1
            if with_milk > 0.0:
                milk_with_score += 1

        aw = float(c.get("agtron_whole", 0.0)) if not _is_nan(c.get("agtron_whole", 0.0)) else 0.0
        if 0.0 < aw <= 150.0:
            agtron_whole_valid += 1
        else:
            agtron_whole_invalid += 1

        ag = float(c.get("agtron_ground", 0.0)) if not _is_nan(c.get("agtron_ground", 0.0)) else 0.0
        if 0.0 < ag <= 150.0:
            agtron_ground_valid += 1
        else:
            agtron_ground_invalid += 1
        if 30.0 <= ag <= 110.0:
            agtron_ground_in_formula_range += 1

        if _safe_str(c.get("desc_1", "")) == "":
            missing_desc_count += 1

    if n > 0:
        r_var = r_m2 / (n - 1) if n > 1 else 0.0
        p_var = p_m2 / (n - 1) if n > 1 else 0.0
        r_q1 = manual_quantile(rating_vals, 0.25)
        r_med = manual_median(rating_vals)
        r_q3 = manual_quantile(rating_vals, 0.75)
        r_p90 = manual_quantile(rating_vals, 0.90)
        p_q1 = manual_quantile(price_vals, 0.25)
        p_med = manual_median(price_vals)
        p_q3 = manual_quantile(price_vals, 0.75)
        p_p90 = manual_quantile(price_vals, 0.90)
    else:
        r_min = r_max = p_min = p_max = y_min = y_max = 0
        r_var = p_var = 0.0
        r_q1 = r_med = r_q3 = r_p90 = 0.0
        p_q1 = p_med = p_q3 = p_p90 = 0.0

    audit = {
        "total_records": n,
        "unique_roasters": roaster_set.size,
        "unique_countries": country_set.size,
        "unique_flavor_tags": tag_set.size,
        "rating": {
            "min": r_min,
            "max": r_max,
            "mean": r_mean,
            "variance": r_var,
            "std": akar_kuadrat(r_var),
            "median": float(r_med),
            "q1": r_q1,
            "q3": r_q3,
            "iqr": r_q3 - r_q1,
            "p90": r_p90,
        },
        "price": {
            "min": p_min,
            "max": p_max,
            "mean": p_mean,
            "variance": p_var,
            "std": akar_kuadrat(p_var),
            "median": float(p_med),
            "q1": p_q1,
            "q3": p_q3,
            "iqr": p_q3 - p_q1,
            "p90": p_p90,
        },
        "year": {"min": y_min, "max": y_max},
        "completeness": {
            "black_total": black_total,
            "black_with_acid": black_with_acid,
            "acid_rated_total": acid_rated_total,
            "milk_total": milk_total,
            "milk_with_score": milk_with_score,
            "milk_rated_total": milk_rated_total,
            "agtron_whole_valid": agtron_whole_valid,
            "agtron_whole_invalid": agtron_whole_invalid,
            "agtron_ground_valid": agtron_ground_valid,
            "agtron_ground_invalid": agtron_ground_invalid,
            "agtron_ground_in_formula_range": agtron_ground_in_formula_range,
            "missing_desc_count": missing_desc_count,
        },
        "taste_formula_docs": _build_taste_formula_docs(),
    }

    meta = {
        "algorithm": "Single-Pass Audit (Welford + Quickselect + HashTable)",
        "total_items": n,
        "time_ms": _ms_since(start),
    }
    return audit, meta


# ==============================================================================
# 4. AGREGASI DASHBOARD MANUAL (HASH GROUPING + MERGE SORT + PEARSON)
# ==============================================================================

def _new_sensory_acc():
    acc = HashTable(initial_capacity=17, max_load_factor=0.75)
    for col in SENSORY_COLS:
        acc.put(col, [0.0, 0])  # [jumlah_nilai, jumlah_sampel_valid]
    return acc


def _update_sensory_acc(acc, coffee):
    for col in SENSORY_COLS:
        raw = coffee.get(col, 0.0)
        if _is_nan(raw):
            continue
        val = float(raw)
        # Nilai 0 untuk acid dan with_milk berarti tidak dinilai oleh juri
        if (col == "acid" or col == "with_milk") and val <= 0.0:
            continue
        slot = acc.get(col)
        slot[0] += val
        slot[1] += 1


def _finalize_sensory_acc(acc, label_key, label_val):
    row = {label_key: label_val}
    for col in SENSORY_COLS:
        slot = acc.get(col)
        row[col] = (slot[0] / slot[1]) if slot[1] > 0 else None
    return row


def build_dashboard_aggregates(records):
    """
    Bangun seluruh data ringkasan dan grafik Dashboard menggunakan
    HashTable grouping, Merge Sort, dan Pearson Correlation manual.
    """
    start = time.perf_counter()
    roast_counts = HashTable(initial_capacity=17, max_load_factor=0.75)
    serving_counts = HashTable(initial_capacity=17, max_load_factor=0.75)
    year_acc = HashTable(initial_capacity=37, max_load_factor=0.75)
    sensory_roast_acc = HashTable(initial_capacity=17, max_load_factor=0.75)
    sensory_serving_acc = HashTable(initial_capacity=17, max_load_factor=0.75)
    taste_roast_acc = HashTable(initial_capacity=17, max_load_factor=0.75)

    prices = []
    metric_lists = HashTable(initial_capacity=17, max_load_factor=0.75)
    for col in CORR_COLS:
        metric_lists.put(col, [])

    for coffee in records:
        roast = coffee.get("roast", "")
        serving = coffee.get("serving_type", "")
        year = int(coffee["review_year"])
        rating = float(coffee["rating"])
        price = float(coffee["100g_USD"])

        roast_counts.put(roast, roast_counts.get(roast, 0) + 1)
        serving_counts.put(serving, serving_counts.get(serving, 0) + 1)

        y_slot = year_acc.get(year)
        if y_slot is None:
            year_acc.put(year, [rating, 1])
        else:
            y_slot[0] += rating
            y_slot[1] += 1

        sr = sensory_roast_acc.get(roast)
        if sr is None:
            sr = _new_sensory_acc()
            sensory_roast_acc.put(roast, sr)
        _update_sensory_acc(sr, coffee)

        ss = sensory_serving_acc.get(serving)
        if ss is None:
            ss = _new_sensory_acc()
            sensory_serving_acc.put(serving, ss)
        _update_sensory_acc(ss, coffee)

        tr = taste_roast_acc.get(roast)
        if tr is None:
            tr = [0.0, 0.0, 0.0, 0]
            taste_roast_acc.put(roast, tr)
        tr[0] += float(coffee.get("asam", 0))
        tr[1] += float(coffee.get("pahit", 0))
        tr[2] += float(coffee.get("manis", 0))
        tr[3] += 1

        prices.append(price)
        for col in CORR_COLS:
            metric_lists.get(col).append(float(coffee[col]))

    roast_distribution = []
    for r in ROAST_ORDER:
        roast_distribution.append({"roast": r, "count": roast_counts.get(r, 0)})

    serving_raw = []
    for item in serving_counts.items():
        serving_raw.append({"serving_type": item[0], "count": item[1]})
    serving_distribution, _ = merge_sort(serving_raw, key="count", descending=True)

    year_raw = []
    for item in year_acc.items():
        yr = item[0]
        total_r, cnt = item[1][0], item[1][1]
        year_raw.append({"review_year": yr, "avg_rating": total_r / cnt, "count": cnt})
    yearly_trend, _ = merge_sort(year_raw, key="review_year", descending=False)

    price_correlations = []
    for col in CORR_COLS:
        r_val = pearson_correlation(prices, metric_lists.get(col))
        price_correlations.append({"metric": col, "correlation": r_val})

    sensory_by_roast = []
    for r in ROAST_ORDER:
        acc = sensory_roast_acc.get(r)
        if acc is not None:
            sensory_by_roast.append(_finalize_sensory_acc(acc, "roast", r))

    sensory_by_serving = []
    for item in serving_distribution:
        sv = item["serving_type"]
        acc = sensory_serving_acc.get(sv)
        if acc is not None:
            sensory_by_serving.append(_finalize_sensory_acc(acc, "serving_type", sv))

    taste_by_roast = []
    for r in ROAST_ORDER:
        tr = taste_roast_acc.get(r)
        if tr is not None and tr[3] > 0:
            taste_by_roast.append({
                "roast": r,
                "asam": tr[0] / tr[3],
                "pahit": tr[1] / tr[3],
                "manis": tr[2] / tr[3],
            })

    aggregates = {
        "roast_distribution": roast_distribution,
        "serving_distribution": serving_distribution,
        "yearly_trend": yearly_trend,
        "price_correlations": price_correlations,
        "sensory_by_roast": sensory_by_roast,
        "sensory_by_serving": sensory_by_serving,
        "taste_by_roast": taste_by_roast,
    }
    meta = {
        "algorithm": "Hash Grouping + Merge Sort + Manual Pearson",
        "total_items": panjang(records),
        "time_ms": _ms_since(start),
    }
    return aggregates, meta
