"""
Core PSDA Engine untuk Koffee Craft — diimplementasikan 100% manual
tanpa built-in function maupun library untuk logika struktur data & algoritma
(tanpa len, sorted, min, max, sum, abs, set, range, enumerate, zip, bisect,
heapq, random, str.lower, str.split, str.strip, .sort()).

Mencakup seluruh 5 materi PSDA secara terstruktur:
0. Primitif Manual
1. Hashing        : Polynomial Horner Hash, HashTable (Separate Chaining + Resize),
                    InvertedHashIndex, Hash Intersection
2. Sorting        : Merge Sort (rekursif & stabil), Insertion Sort (adaptif),
                    Quickselect (LCG pivot + 3-way partition) & Quantiles
3. Searching      : Linear Search, Binary Search (lower_bound, upper_bound, rekursif),
                    Binary Range Search, ECDF Percentile Search
4. Trees          : RatingAVLTree (LL, RR, LR, RL rotations), BinaryHeap (Top-K),
                    GeneralTreeNode (Negara -> Roaster -> Kopi)
5. Recursion      : Traversal & ringkasan GeneralTree, serta Rantai Rasa
                    (dipercepat HashTable & InvertedHashIndex)

Modul time hanya dipakai untuk mencatat durasi eksekusi (Algorithm Inspector).
"""
import time


# ==============================================================================
# 0. PRIMITIF MANUAL
# ==============================================================================

def panjang(data):
    """Pengganti len(): hitung jumlah elemen secara manual."""
    jumlah = 0
    for _ in data:
        jumlah += 1
    return jumlah


def selisih(a, b):
    """Pengganti abs(a - b): jarak dua angka, selalu non-negatif."""
    if a > b:
        return a - b
    return b - a


def nilai_min(a, b):
    """Pengganti min(a, b)."""
    if a < b:
        return a
    return b


def nilai_maks(a, b):
    """Pengganti max(a, b)."""
    if a > b:
        return a
    return b


def bulatkan_atas(x):
    """Pengganti math.ceil(x): pembulatan ke bilangan bulat di atas/sama."""
    n = int(x)
    if x > 0 and x != n:
        return n + 1
    return n


def potong_nilai(x, lo, hi):
    """Pengganti clip(x, lo, hi): batasi x dalam rentang [lo, hi]."""
    if x < lo:
        return lo
    if x > hi:
        return hi
    return x


def salin_list(xs):
    """Salin elemen list ke list baru secara manual."""
    hasil = []
    for x in xs:
        hasil.append(x)
    return hasil


HURUF_BESAR = "ABCDEFGHIJKLMNOPQRSTUVWXYZÖŌŪÉÑÈÊÀÁÂÄÃÅÇÍÎÏÓÔÕÚÛÜÝ"
HURUF_KECIL = "abcdefghijklmnopqrstuvwxyzöōūéñèêàáâäãåçíîïóôõúûüý"
PETA_HURUF = {}
_idx_huruf = 0
while _idx_huruf < panjang(HURUF_BESAR):
    PETA_HURUF[HURUF_BESAR[_idx_huruf]] = HURUF_KECIL[_idx_huruf]
    _idx_huruf += 1


def huruf_kecil(teks):
    """Pengganti str.lower(): ubah huruf kapital menjadi huruf kecil."""
    hasil = ""
    for karakter in teks:
        if karakter in PETA_HURUF:
            hasil += PETA_HURUF[karakter]
        else:
            hasil += karakter
    return hasil


def pecah(teks, pemisah):
    """Pengganti str.split(): pecah teks pada pemisah dan buang potongan kosong."""
    hasil = []
    potongan = ""
    for karakter in teks:
        if karakter == pemisah:
            if potongan != "":
                hasil.append(potongan)
            potongan = ""
        else:
            potongan += karakter
    if potongan != "":
        hasil.append(potongan)
    return hasil


def _is_whitespace(ch):
    return ch == " " or ch == "\t" or ch == "\n" or ch == "\r"


def rapikan(teks):
    """Pengganti str.strip(): buang whitespace di awal dan akhir teks."""
    awal, akhir = 0, panjang(teks)
    while awal < akhir and _is_whitespace(teks[awal]):
        awal += 1
    while akhir > awal and _is_whitespace(teks[akhir - 1]):
        akhir -= 1
    return teks[awal:akhir]


def mengandung(teks, kata):
    """Pengganti 'kata in teks': pencocokan substring huruf demi huruf."""
    n, m = panjang(teks), panjang(kata)
    if m == 0:
        return True
    posisi = 0
    while posisi + m <= n:
        cocok = True
        j = 0
        while j < m:
            if teks[posisi + j] != kata[j]:
                cocok = False
                break
            j += 1
        if cocok:
            return True
        posisi += 1
    return False


def ada_di_list(daftar, nilai):
    """Periksa keberadaan nilai di dalam list secara linear."""
    for isi in daftar:
        if isi == nilai:
            return True
    return False


def parse_tags(teks):
    """Ubah 'Chocolate, Floral, Berry' menjadi ['Chocolate', 'Floral', 'Berry']."""
    if teks is None:
        return []
    hasil = []
    for bagian in pecah(str(teks), ","):
        bersih = rapikan(bagian)
        if bersih != "":
            hasil.append(bersih)
    return hasil


def buat_search_blob(coffee):
    """Gabungkan field utama kopi dalam huruf kecil untuk mempercepat pencarian."""
    bagian = (
        str(coffee["name"])
        + " "
        + str(coffee["roaster"])
        + " "
        + str(coffee["origin_1"])
        + " "
        + str(coffee["origin_2"])
        + " "
        + str(coffee["flavor_tags"])
    )
    return huruf_kecil(bagian)


def _ms_since(start):
    """Hitung durasi eksekusi dalam milidetik."""
    return (time.perf_counter() - start) * 1000


# ==============================================================================
# 1. HASHING (POLY HASH, SEPARATE CHAINING HASH TABLE, INVERTED INDEX)
# ==============================================================================

def poly_hash(teks, base=31, m=1000003):
    """Polynomial rolling hash dengan Horner's rule untuk string."""
    h = 0
    s = str(teks)
    for ch in s:
        h = (h * base + ord(ch)) % m
    return h


def hash_key(key, capacity):
    """Petakan key (integer atau string) ke slot [0, capacity - 1]."""
    if type(key) is int:
        k = key if key >= 0 else -key
        return k % capacity
    return poly_hash(str(key), base=31, m=capacity)


def _is_prime(n):
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def _next_prime(n):
    k = n if n >= 3 else 3
    if k % 2 == 0:
        k += 1
    while not _is_prime(k):
        k += 2
    return k


class HashTable:
    """
    Hash Table manual menggunakan Separate Chaining dan auto-resize.
    Tidak membungkus dict Python; setiap slot adalah list bucket [key, value].
    """

    def __init__(self, initial_capacity=101, max_load_factor=0.75):
        self.capacity = initial_capacity if initial_capacity >= 3 else 3
        self.max_load_factor = max_load_factor
        self.buckets = self._make_buckets(self.capacity)
        self.size = 0
        self.collisions = 0
        self.resizes = 0

    def _make_buckets(self, cap):
        buckets = []
        i = 0
        while i < cap:
            buckets.append([])
            i += 1
        return buckets

    def load_factor(self):
        return self.size / self.capacity

    def _resize(self):
        new_cap = _next_prime(self.capacity * 2 + 1)
        new_buckets = self._make_buckets(new_cap)
        new_collisions = 0

        i = 0
        while i < self.capacity:
            bucket = self.buckets[i]
            for pair in bucket:
                idx = hash_key(pair[0], new_cap)
                if panjang(new_buckets[idx]) > 0:
                    new_collisions += 1
                new_buckets[idx].append([pair[0], pair[1]])
            i += 1

        self.capacity = new_cap
        self.buckets = new_buckets
        self.collisions = new_collisions
        self.resizes += 1

    def put(self, key, value):
        idx = hash_key(key, self.capacity)
        bucket = self.buckets[idx]
        for pair in bucket:
            if pair[0] == key:
                pair[1] = value
                return
        if panjang(bucket) > 0:
            self.collisions += 1
        bucket.append([key, value])
        self.size += 1
        if self.load_factor() > self.max_load_factor:
            self._resize()

    def get(self, key, default=None):
        idx = hash_key(key, self.capacity)
        bucket = self.buckets[idx]
        for pair in bucket:
            if pair[0] == key:
                return pair[1]
        return default

    def contains(self, key):
        idx = hash_key(key, self.capacity)
        bucket = self.buckets[idx]
        for pair in bucket:
            if pair[0] == key:
                return True
        return False

    def delete(self, key):
        idx = hash_key(key, self.capacity)
        bucket = self.buckets[idx]
        j = 0
        n = panjang(bucket)
        while j < n:
            if bucket[j][0] == key:
                bucket.pop(j)
                self.size -= 1
                return True
            j += 1
        return False

    def keys(self):
        out = []
        i = 0
        while i < self.capacity:
            for pair in self.buckets[i]:
                out.append(pair[0])
            i += 1
        return out

    def values(self):
        out = []
        i = 0
        while i < self.capacity:
            for pair in self.buckets[i]:
                out.append(pair[1])
            i += 1
        return out

    def items(self):
        out = []
        i = 0
        while i < self.capacity:
            for pair in self.buckets[i]:
                out.append((pair[0], pair[1]))
            i += 1
        return out

    def stats(self):
        return {
            "size": self.size,
            "capacity": self.capacity,
            "load_factor": self.load_factor(),
            "collisions": self.collisions,
            "resizes": self.resizes,
        }


def build_id_hash_table(records):
    """Bangun HashTable indeks O(1) dengan key coffee_id."""
    start = time.perf_counter()
    cap = _next_prime(panjang(records) * 2 + 1)
    table = HashTable(initial_capacity=cap, max_load_factor=0.75)
    for coffee in records:
        table.put(int(coffee["coffee_id"]), coffee)

    info = table.stats()
    meta = {
        "algorithm": "Hash Table (ID Lookup)",
        "size": info["size"],
        "capacity": info["capacity"],
        "load_factor": info["load_factor"],
        "collisions": info["collisions"],
        "time_ms": _ms_since(start),
    }
    return table, meta


def build_inverted_index(records, field, is_multi_tag=False):
    """
    Bangun Inverted Hash Index: memetakan nilai kategori atau tag rasa
    ke list record kopi yang memilikinya.
    """
    start = time.perf_counter()
    index = HashTable(initial_capacity=101, max_load_factor=0.75)
    for coffee in records:
        if is_multi_tag:
            vals = coffee["_tags_list"] if "_tags_list" in coffee else parse_tags(coffee[field])
        else:
            raw = coffee[field]
            vals = [raw] if raw != "" and raw is not None else []

        for val in vals:
            daftar = index.get(val)
            if daftar is None:
                index.put(val, [coffee])
            else:
                daftar.append(coffee)

    info = index.stats()
    meta = {
        "algorithm": "Inverted Hash Index",
        "field": field,
        "unique_keys": info["size"],
        "capacity": info["capacity"],
        "load_factor": info["load_factor"],
        "collisions": info["collisions"],
        "time_ms": _ms_since(start),
    }
    return index, meta


def _item_hash_key(item):
    if type(item) is dict and "coffee_id" in item:
        return int(item["coffee_id"])
    return item


def hash_intersect(lists):
    """
    Cari irisan dari beberapa list menggunakan HashTable dalam O(sum |L_i|).
    Mendukung record kopi (keyed by coffee_id) maupun nilai skalar.
    """
    start = time.perf_counter()
    num_lists = panjang(lists)
    if num_lists == 0:
        return [], {"algorithm": "Hash Intersection", "lists": 0, "matched": 0, "time_ms": _ms_since(start)}

    i = 0
    while i < num_lists:
        if panjang(lists[i]) == 0:
            return [], {"algorithm": "Hash Intersection", "lists": num_lists, "matched": 0, "time_ms": _ms_since(start)}
        i += 1

    # Pilih list terpendek sebagai tabel build awal
    min_idx = 0
    min_len = panjang(lists[0])
    i = 1
    while i < num_lists:
        cur_len = panjang(lists[i])
        if cur_len < min_len:
            min_len = cur_len
            min_idx = i
        i += 1

    ht = HashTable(initial_capacity=_next_prime(min_len * 2 + 1), max_load_factor=0.75)
    for item in lists[min_idx]:
        ht.put(_item_hash_key(item), item)

    i = 0
    while i < num_lists:
        if i != min_idx:
            next_ht = HashTable(initial_capacity=_next_prime(ht.size * 2 + 1), max_load_factor=0.75)
            for item in lists[i]:
                k = _item_hash_key(item)
                if ht.contains(k):
                    next_ht.put(k, item)
            ht = next_ht
            if ht.size == 0:
                break
        i += 1

    # Pertahankan urutan kemunculan dari list pertama, bebas duplikat
    hasil = []
    seen = HashTable(initial_capacity=_next_prime(ht.size * 2 + 1), max_load_factor=0.75)
    for item in lists[0]:
        k = _item_hash_key(item)
        if ht.contains(k) and not seen.contains(k):
            seen.put(k, True)
            hasil.append(item)

    meta = {
        "algorithm": "Hash Intersection",
        "lists": num_lists,
        "matched": panjang(hasil),
        "time_ms": _ms_since(start),
    }
    return hasil, meta


# ==============================================================================
# 2. SORTING (MERGE SORT, INSERTION SORT, QUICKSELECT & QUANTILES)
# ==============================================================================

KUNCI_TEKS = ["name", "roaster"]


def _extract_sort_value(item, key):
    if key is None:
        return item
    if callable(key):
        return key(item)
    val = item[key]
    if ada_di_list(KUNCI_TEKS, key):
        return huruf_kecil(str(val))
    return val


def _merge(kiri, kanan, descending, stats):
    hasil = []
    n_kiri, n_kanan = panjang(kiri), panjang(kanan)
    i = 0
    j = 0
    while i < n_kiri and j < n_kanan:
        a, b = kiri[i][0], kanan[j][0]
        stats[0] += 1
        ambil_kiri = a >= b if descending else a <= b
        if ambil_kiri:
            hasil.append(kiri[i])
            i += 1
        else:
            hasil.append(kanan[j])
            j += 1
    while i < n_kiri:
        hasil.append(kiri[i])
        i += 1
    while j < n_kanan:
        hasil.append(kanan[j])
        j += 1
    return hasil


def _merge_sort(data, descending, stats):
    n = panjang(data)
    if n <= 1:
        return data
    tengah = n // 2
    kiri = _merge_sort(data[:tengah], descending, stats)
    kanan = _merge_sort(data[tengah:], descending, stats)
    return _merge(kiri, kanan, descending, stats)


def merge_sort(records, key="rating", descending=True):
    """Merge Sort rekursif & stabil (O(n log n))."""
    start = time.perf_counter()
    pasangan = []
    for item in records:
        pasangan.append([_extract_sort_value(item, key), item])

    stats = [0]
    urut = _merge_sort(pasangan, descending, stats)

    hasil = []
    for pair in urut:
        hasil.append(pair[1])

    meta = {
        "algorithm": "Merge Sort",
        "total_items": panjang(records),
        "comparisons": stats[0],
        "time_ms": _ms_since(start),
    }
    return hasil, meta


def insertion_sort(items, key=None, descending=False):
    """Insertion Sort adaptif & stabil — optimal untuk list kecil atau hampir urut."""
    start = time.perf_counter()
    pasangan = []
    for item in items:
        pasangan.append([_extract_sort_value(item, key), item])

    n = panjang(pasangan)
    shifts = 0
    comparisons = 0
    i = 1
    while i < n:
        current = pasangan[i]
        cur_val = current[0]
        j = i - 1
        while j >= 0:
            comparisons += 1
            should_shift = pasangan[j][0] < cur_val if descending else pasangan[j][0] > cur_val
            if not should_shift:
                break
            pasangan[j + 1] = pasangan[j]
            shifts += 1
            j -= 1
        pasangan[j + 1] = current
        i += 1

    hasil = []
    for pair in pasangan:
        hasil.append(pair[1])

    meta = {
        "algorithm": "Insertion Sort",
        "total_items": n,
        "comparisons": comparisons,
        "shifts": shifts,
        "time_ms": _ms_since(start),
    }
    return hasil, meta


def _quickselect_3way(xs, k, lcg_state):
    n = panjang(xs)
    if n == 1:
        return xs[0]

    # LCG deterministik manual agar pivot acak tanpa library random
    lcg_state = (1103515245 * lcg_state + 12345) % 2147483648
    pivot = xs[lcg_state % n]

    less = []
    equal = []
    greater = []
    for x in xs:
        if x < pivot:
            less.append(x)
        elif x > pivot:
            greater.append(x)
        else:
            equal.append(x)

    n_less = panjang(less)
    if k < n_less:
        return _quickselect_3way(less, k, lcg_state)
    n_equal = panjang(equal)
    if k < n_less + n_equal:
        return pivot
    return _quickselect_3way(greater, k - n_less - n_equal, lcg_state)


def quickselect(values, k):
    """Temukan elemen terkecil ke-k (0-indexed) dalam O(n) rata-rata tanpa mengurutkan semua."""
    n = panjang(values)
    if n == 0:
        raise ValueError("quickselect tidak bisa dijalankan pada list kosong")
    if k < 0 or k >= n:
        raise ValueError("indeks k di luar rentang")
    return _quickselect_3way(salin_list(values), k, 42)


def manual_median(values):
    """Hitung median dengan Quickselect tanpa mengurutkan seluruh list."""
    n = panjang(values)
    if n == 0:
        raise ValueError("manual_median tidak bisa dijalankan pada list kosong")
    mid = n // 2
    if n % 2 == 1:
        return quickselect(values, mid)
    a = quickselect(values, mid - 1)
    b = quickselect(values, mid)
    return (a + b) / 2.0


def manual_quantile(values, p):
    """Hitung kuantil ke-p (interpolasi linear Type-7) menggunakan Quickselect."""
    n = panjang(values)
    if n == 0:
        raise ValueError("manual_quantile tidak bisa dijalankan pada list kosong")
    if p < 0.0 or p > 1.0:
        raise ValueError("p harus berada dalam rentang [0, 1]")
    h = (n - 1) * p
    lo = int(h)
    hi = bulatkan_atas(h)
    if lo == hi:
        return float(quickselect(values, lo))
    v_lo = quickselect(values, lo)
    v_hi = quickselect(values, hi)
    return float(v_lo + (h - lo) * (v_hi - v_lo))


# ==============================================================================
# 3. SEARCHING (LINEAR SEARCH, BINARY SEARCH, RANGE SEARCH, ECDF PERCENTILE)
# ==============================================================================

def linear_search(records, query):
    """Periksa kopi satu per satu: semua kata kunci harus muncul di metadata kopi."""
    start = time.perf_counter()
    kata_kunci = pecah(huruf_kecil(query), " ")
    results = []

    for coffee in records:
        teks = coffee["_search_blob"] if "_search_blob" in coffee else buat_search_blob(coffee)
        cocok = True
        for kata in kata_kunci:
            if not mengandung(teks, kata):
                cocok = False
                break
        if cocok:
            results.append(coffee)

    meta = {
        "algorithm": "Linear Search",
        "total_scanned": panjang(records),
        "total_matched": panjang(results),
        "time_ms": _ms_since(start),
    }
    return results, meta


def _search_val(item, key):
    if key is None:
        return item
    if callable(key):
        return key(item)
    return item[key]


def lower_bound(sorted_items, target, key=None):
    """Indeks pertama i dengan val(sorted_items[i]) >= target, atau n jika tidak ada."""
    lo = 0
    hi = panjang(sorted_items)
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if _search_val(sorted_items[mid], key) < target:
            lo = mid + 1
        else:
            hi = mid
    return lo


def upper_bound(sorted_items, target, key=None):
    """Indeks pertama i dengan val(sorted_items[i]) > target, atau n jika tidak ada."""
    lo = 0
    hi = panjang(sorted_items)
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if _search_val(sorted_items[mid], key) <= target:
            lo = mid + 1
        else:
            hi = mid
    return lo


def binary_search_rec(sorted_items, target, lo=0, hi=None, key=None):
    """Binary Search rekursif pada koleksi terurut. Mengembalikan indeks atau -1."""
    if hi is None:
        hi = panjang(sorted_items) - 1
    if lo > hi:
        return -1
    mid = lo + (hi - lo) // 2
    val = _search_val(sorted_items[mid], key)
    if val == target:
        return mid
    if val < target:
        return binary_search_rec(sorted_items, target, mid + 1, hi, key=key)
    return binary_search_rec(sorted_items, target, lo, mid - 1, key=key)


def binary_range_search(sorted_pairs, low, high):
    """
    Cari semua record dengan nilai dalam rentang [low, high] pada
    list pasangan [nilai, record] yang sudah terurut menaik.
    """
    start = time.perf_counter()
    if low > high:
        low, high = high, low

    n = panjang(sorted_pairs)
    steps = 0

    lo, hi = 0, n
    while lo < hi:
        steps += 1
        mid = lo + (hi - lo) // 2
        if sorted_pairs[mid][0] < low:
            lo = mid + 1
        else:
            hi = mid
    left_idx = lo

    lo, hi = left_idx, n
    while lo < hi:
        steps += 1
        mid = lo + (hi - lo) // 2
        if sorted_pairs[mid][0] <= high:
            lo = mid + 1
        else:
            hi = mid
    right_idx = lo

    hasil = []
    idx = left_idx
    while idx < right_idx:
        hasil.append(sorted_pairs[idx][1])
        idx += 1

    meta = {
        "algorithm": "Binary Range Search",
        "range": f"{low} - {high}",
        "steps": steps,
        "total_items": n,
        "total_matched": panjang(hasil),
        "time_ms": _ms_since(start),
    }
    return hasil, meta


def ecdf_percentile(sorted_values, value):
    """Hitung persentil empiris F_n(value) * 100 dalam O(log n) via upper_bound."""
    start = time.perf_counter()
    n = panjang(sorted_values)
    if n == 0:
        return 0.0, {"algorithm": "ECDF Binary Search", "steps": 0, "total_items": 0, "time_ms": _ms_since(start)}

    lo, hi = 0, n
    steps = 0
    while lo < hi:
        steps += 1
        mid = lo + (hi - lo) // 2
        if sorted_values[mid] <= value:
            lo = mid + 1
        else:
            hi = mid

    pct = (lo / n) * 100.0
    meta = {
        "algorithm": "ECDF Binary Search",
        "steps": steps,
        "total_items": n,
        "percentile": pct,
        "time_ms": _ms_since(start),
    }
    return pct, meta


# ==============================================================================
# 4. TREES (AVL SELF-BALANCING TREE, BINARY HEAP, GENERAL ORIGIN TREE)
# ==============================================================================

class AVLNode:
    def __init__(self, rating, coffee):
        self.rating = rating
        self.coffees = [coffee]
        self.left = None
        self.right = None
        self.height = 0


class RatingAVLTree:
    """Self-Balancing Binary Search Tree (AVL) berdasarkan rating kopi."""

    def __init__(self):
        self.root = None
        self.total_nodes = 0
        self.total_rotations = 0
        self.rotation_types = {"LL": 0, "RR": 0, "LR": 0, "RL": 0}

    def _node_height(self, node):
        if node is None:
            return -1
        return node.height

    def _update_height(self, node):
        node.height = 1 + nilai_maks(self._node_height(node.left), self._node_height(node.right))

    def _balance_factor(self, node):
        if node is None:
            return 0
        return self._node_height(node.left) - self._node_height(node.right)

    def _rotate_right(self, y):
        x = y.left
        t2 = x.right
        x.right = y
        y.left = t2
        self._update_height(y)
        self._update_height(x)
        return x

    def _rotate_left(self, x):
        y = x.right
        t2 = y.left
        y.left = x
        x.right = t2
        self._update_height(x)
        self._update_height(y)
        return y

    def _insert_rec(self, node, rating, coffee):
        if node is None:
            self.total_nodes += 1
            return AVLNode(rating, coffee)

        if rating == node.rating:
            node.coffees.append(coffee)
            return node
        if rating < node.rating:
            node.left = self._insert_rec(node.left, rating, coffee)
        else:
            node.right = self._insert_rec(node.right, rating, coffee)

        self._update_height(node)
        bf = self._balance_factor(node)

        if bf > 1 and rating < node.left.rating:
            self.total_rotations += 1
            self.rotation_types["LL"] += 1
            return self._rotate_right(node)
        if bf < -1 and rating > node.right.rating:
            self.total_rotations += 1
            self.rotation_types["RR"] += 1
            return self._rotate_left(node)
        if bf > 1 and rating > node.left.rating:
            self.total_rotations += 1
            self.rotation_types["LR"] += 1
            node.left = self._rotate_left(node.left)
            return self._rotate_right(node)
        if bf < -1 and rating < node.right.rating:
            self.total_rotations += 1
            self.rotation_types["RL"] += 1
            node.right = self._rotate_right(node.right)
            return self._rotate_left(node)

        return node

    def insert(self, coffee):
        self.root = self._insert_rec(self.root, coffee["rating"], coffee)

    def height(self):
        return self._node_height(self.root)

    def inorder(self):
        hasil = []

        def _walk(node):
            if node is None:
                return
            _walk(node.left)
            hasil.append(node.rating)
            _walk(node.right)

        _walk(self.root)
        return hasil

    def is_balanced(self):
        def _check(node):
            if node is None:
                return True
            if selisih(self._node_height(node.left), self._node_height(node.right)) > 1:
                return False
            return _check(node.left) and _check(node.right)

        return _check(self.root)

    def stats(self):
        return {
            "total_nodes": self.total_nodes,
            "height": self.height(),
            "total_rotations": self.total_rotations,
            "rotation_types": {
                "LL": self.rotation_types["LL"],
                "RR": self.rotation_types["RR"],
                "LR": self.rotation_types["LR"],
                "RL": self.rotation_types["RL"],
            },
        }

    def range_query(self, min_rating, max_rating):
        """Ambil semua kopi dengan rating di antara min_rating dan max_rating."""
        start = time.perf_counter()
        if min_rating > max_rating:
            min_rating, max_rating = max_rating, min_rating
        hasil = []
        dikunjungi = [0]

        def telusuri(node):
            if node is None:
                return
            dikunjungi[0] += 1
            if node.rating > min_rating:
                telusuri(node.left)
            if min_rating <= node.rating <= max_rating:
                for coffee in node.coffees:
                    hasil.append(coffee)
            if node.rating < max_rating:
                telusuri(node.right)

        telusuri(self.root)
        meta = {
            "algorithm": "AVL Range Search",
            "range": f"{min_rating} - {max_rating}",
            "nodes_visited": dikunjungi[0],
            "total_nodes": self.total_nodes,
            "tree_height": self.height(),
            "total_rotations": self.total_rotations,
            "time_ms": _ms_since(start),
        }
        return hasil, meta

    def find_closest_rating(self, target):
        """Cari rating yang sama dengan target, atau yang paling dekat."""
        start = time.perf_counter()
        if self.root is None:
            meta = {
                "algorithm": "AVL Search",
                "nodes_visited": 0,
                "total_nodes": 0,
                "tree_height": -1,
                "total_rotations": self.total_rotations,
                "time_ms": _ms_since(start),
            }
            return None, [], meta

        node = self.root
        terdekat = self.root
        dikunjungi = 0

        while node is not None:
            dikunjungi += 1
            if selisih(node.rating, target) < selisih(terdekat.rating, target):
                terdekat = node
            if target == node.rating:
                break
            if target < node.rating:
                node = node.left
            else:
                node = node.right

        meta = {
            "algorithm": "AVL Search",
            "nodes_visited": dikunjungi,
            "total_nodes": self.total_nodes,
            "tree_height": self.height(),
            "total_rotations": self.total_rotations,
            "time_ms": _ms_since(start),
        }
        return terdekat.rating, terdekat.coffees, meta


def build_rating_avl(records):
    """Bangun RatingAVLTree dari daftar record kopi."""
    tree = RatingAVLTree()
    for coffee in records:
        tree.insert(coffee)
    return tree


def build_rating_bst(records):
    """Alias kompatibilitas menuju RatingAVLTree."""
    return build_rating_avl(records)


class BinaryHeap:
    """Min-Heap (atau Max-Heap) manual berbasis array dengan sift_up dan sift_down."""

    def __init__(self, is_max=False):
        self.data = []
        self.is_max = is_max
        self._counter = 0
        self.sift_count = 0

    def size(self):
        return panjang(self.data)

    def _higher_priority(self, a, b):
        if a[0] != b[0]:
            return a[0] > b[0] if self.is_max else a[0] < b[0]
        return a[1] < b[1]

    def _sift_up(self, idx):
        while idx > 0:
            parent = (idx - 1) // 2
            if self._higher_priority(self.data[idx], self.data[parent]):
                self.data[idx], self.data[parent] = self.data[parent], self.data[idx]
                self.sift_count += 1
                idx = parent
            else:
                break

    def _sift_down(self, idx):
        n = panjang(self.data)
        while True:
            left = 2 * idx + 1
            right = 2 * idx + 2
            best = idx
            if left < n and self._higher_priority(self.data[left], self.data[best]):
                best = left
            if right < n and self._higher_priority(self.data[right], self.data[best]):
                best = right
            if best == idx:
                break
            self.data[idx], self.data[best] = self.data[best], self.data[idx]
            self.sift_count += 1
            idx = best

    def push(self, priority, item):
        entry = [priority, self._counter, item]
        self._counter += 1
        self.data.append(entry)
        self._sift_up(panjang(self.data) - 1)

    def peek(self):
        if panjang(self.data) == 0:
            raise IndexError("heap kosong")
        return self.data[0][0], self.data[0][2]

    def pop(self):
        n = panjang(self.data)
        if n == 0:
            raise IndexError("heap kosong")
        top = self.data[0]
        last = self.data.pop()
        if n > 1:
            self.data[0] = last
            self._sift_down(0)
        return top[0], top[2]


def heap_top_k(records, k, key="rating", key_fn=None):
    """
    Ambil k kopi dengan skor tertinggi dalam O(n log k) menggunakan Min-Heap
    berukuran maksimal k, tanpa mengurutkan seluruh koleksi.
    """
    start = time.perf_counter()
    n = panjang(records)
    if k <= 0 or n == 0:
        meta = {
            "algorithm": "Binary Heap Top-K",
            "k": k,
            "total_items": n,
            "sifts": 0,
            "time_ms": _ms_since(start),
        }
        return [], meta

    heap = BinaryHeap(is_max=False)
    for coffee in records:
        score = key_fn(coffee) if key_fn is not None else coffee[key]
        if heap.size() < k:
            heap.push(score, coffee)
        elif score > heap.peek()[0]:
            heap.pop()
            heap.push(score, coffee)

    asc = []
    while heap.size() > 0:
        _, item = heap.pop()
        asc.append(item)

    # Balik urutan menjadi tertinggi ke terendah
    hasil = []
    idx = panjang(asc) - 1
    while idx >= 0:
        hasil.append(asc[idx])
        idx -= 1

    meta = {
        "algorithm": "Binary Heap Top-K",
        "k": panjang(hasil),
        "total_items": n,
        "sifts": heap.sift_count,
        "time_ms": _ms_since(start),
    }
    return hasil, meta


class GeneralTreeNode:
    """Node pohon umum 3 tingkat: Root -> Negara Roaster -> Nama Roaster (daun)."""

    def __init__(self, name, level=0, payload=None):
        self.name = name
        self.level = level
        self.payload = payload if payload is not None else []
        self.children = []
        self._child_index = HashTable(initial_capacity=17, max_load_factor=0.75)

    def get_or_add_child(self, name, level):
        existing = self._child_index.get(name)
        if existing is not None:
            return existing
        child = GeneralTreeNode(name, level=level)
        self.children.append(child)
        self._child_index.put(name, child)
        return child


def build_origin_tree(records):
    """Susun koleksi kopi menjadi GeneralTreeNode 3 tingkat."""
    root = GeneralTreeNode("Semua Negara", level=0)
    for coffee in records:
        country_node = root.get_or_add_child(coffee["loc_country"], level=1)
        roaster_node = country_node.get_or_add_child(coffee["roaster"], level=2)
        roaster_node.payload.append(coffee)
    return root


# ==============================================================================
# 5. RECURSION (TRAVERSAL POHON ROASTER & RANTAI RASA)
# ==============================================================================

def count_tree_leaves_recursive(node, level=0):
    """Hitung total kopi (daun) di dalam GeneralTreeNode secara rekursif."""
    if panjang(node.children) == 0:
        return panjang(node.payload)
    total = 0
    for child in node.children:
        total += count_tree_leaves_recursive(child, level + 1)
    return total


def tree_country_summaries_recursive(root):
    """Ringkas tiap negara (jumlah roaster & jumlah kopi) menggunakan rekursi pohon."""
    summaries = []
    for country_node in root.children:
        summaries.append({
            "name": country_node.name,
            "roaster_count": panjang(country_node.children),
            "coffee_count": count_tree_leaves_recursive(country_node, level=1),
            "node": country_node,
        })
    return summaries


def _tags(coffee):
    if "_tags_list" in coffee:
        return coffee["_tags_list"]
    return parse_tags(coffee["flavor_tags"])


def _jumlah_tag_sama(tags_a, tags_b):
    jumlah = 0
    for tag in tags_a:
        if ada_di_list(tags_b, tag):
            jumlah += 1
    return jumlah


def _lebih_baik_kandidat(jumlah_sama, coffee, terbaik_sama, terbaik):
    if jumlah_sama > terbaik_sama:
        return True
    if jumlah_sama < terbaik_sama:
        return False
    if terbaik is None:
        return True
    return int(coffee["coffee_id"]) < int(terbaik["coffee_id"])


def _rantai_rekursif(records, tag_index, current, sisa, rantai, visited_ids, visited_names, stats):
    """
    Pembentuk rantai rasa rekursif:
    - Base case: sisa langkah 0 atau tidak ada kopi dengan tag sama.
    - Optimasi : jika tag_index tersedia, hanya evaluasi kandidat yang berbagi minimal 1 tag.
    """
    if sisa == 0:
        return rantai

    tags_current = _tags(current)
    kandidat = []

    if tag_index is not None:
        kandidat_seen = HashTable(initial_capacity=101, max_load_factor=0.75)
        for tag in tags_current:
            daftar = tag_index.get(tag)
            if daftar is None:
                continue
            for coffee in daftar:
                cid = int(coffee["coffee_id"])
                if not kandidat_seen.contains(cid):
                    kandidat_seen.put(cid, True)
                    kandidat.append(coffee)
    else:
        kandidat = records

    terbaik = None
    jumlah_sama_terbaik = 0
    for coffee in kandidat:
        stats[0] += 1
        cid = int(coffee["coffee_id"])
        if visited_ids.contains(cid) or visited_names.contains(coffee["name"]):
            continue
        jumlah_sama = _jumlah_tag_sama(tags_current, _tags(coffee))
        if jumlah_sama > 0 and _lebih_baik_kandidat(jumlah_sama, coffee, jumlah_sama_terbaik, terbaik):
            terbaik = coffee
            jumlah_sama_terbaik = jumlah_sama

    if terbaik is None:
        return rantai

    visited_ids.put(int(terbaik["coffee_id"]), True)
    visited_names.put(terbaik["name"], True)
    return _rantai_rekursif(
        records,
        tag_index,
        terbaik,
        sisa - 1,
        rantai + [terbaik],
        visited_ids,
        visited_names,
        stats,
    )


def find_similar_flavor_chain(records, start_coffee_id, max_depth=3, id_table=None, tag_index=None):
    """Rekomendasi berantai: kopi awal -> paling mirip -> paling mirip lagi, dst."""
    start = time.perf_counter()
    target_id = int(start_coffee_id)

    if id_table is not None:
        kopi_awal = id_table.get(target_id)
    else:
        kopi_awal = None
        for c in records:
            if int(c["coffee_id"]) == target_id:
                kopi_awal = c
                break

    if kopi_awal is None:
        meta = {
            "algorithm": "Rekursif (Rantai Rasa)",
            "depth_reached": 0,
            "nodes_visited": 0,
            "candidates_checked": 0,
            "time_ms": _ms_since(start),
        }
        return [], meta

    visited_ids = HashTable(initial_capacity=17, max_load_factor=0.75)
    visited_names = HashTable(initial_capacity=17, max_load_factor=0.75)
    visited_ids.put(int(kopi_awal["coffee_id"]), True)
    visited_names.put(kopi_awal["name"], True)

    stats = [0]
    rantai = _rantai_rekursif(
        records,
        tag_index,
        kopi_awal,
        max_depth,
        [kopi_awal],
        visited_ids,
        visited_names,
        stats,
    )

    chain = []
    level = 0
    for c in rantai:
        chain.append({"level": level, "coffee": c})
        level += 1

    meta = {
        "algorithm": "Rekursif (Rantai Rasa)",
        "depth_reached": panjang(rantai) - 1,
        "nodes_visited": panjang(rantai),
        "candidates_checked": stats[0],
        "time_ms": _ms_since(start),
    }
    return chain, meta
