"""
Algoritma untuk Koffee Craft.

1. Linear Search      : mencari kopi berdasarkan kata kunci
2. Merge Sort         : mengurutkan data (rekursif, divide and conquer)
3. Rekursif           : pohon negara -> roaster -> kopi, dan rantai rasa
4. Binary Search Tree : mencari kopi berdasarkan rating

Setiap fungsi mengembalikan (hasil, meta). Meta berisi info singkat untuk
Algorithm Inspector, misalnya waktu proses.
"""
import time


def _ms_since(start):
    """Selisih waktu dalam milidetik, untuk Algorithm Inspector."""
    return round((time.perf_counter() - start) * 1000, 2)


# ==============================================================================
# 1. LINEAR SEARCH
# ==============================================================================
# Ide: periksa kopi satu per satu dari awal sampai akhir.
# Kopi cocok jika SEMUA kata kunci ada di nama, roaster, asal, atau rasanya.

def linear_search(records, query):
    start = time.perf_counter()
    words = query.lower().split()
    results = []

    for coffee in records:
        text = " ".join([
            str(coffee["name"]), str(coffee["roaster"]),
            str(coffee["origin_1"]), str(coffee["origin_2"]),
            str(coffee["flavor_tags"]),
        ]).lower()

        cocok = True
        for word in words:
            if word not in text:
                cocok = False
                break
        if cocok:
            results.append(coffee)

    meta = {
        "algorithm": "Linear Search",
        "total_scanned": len(records),
        "total_matched": len(results),
        "time_ms": _ms_since(start),
    }
    return results, meta


# ==============================================================================
# 2. MERGE SORT (rekursif)
# ==============================================================================
# Ide: bagi list jadi dua, urutkan masing-masing (memanggil diri sendiri),
# lalu gabungkan dua list yang sudah urut.

def _merge(left, right, key, descending):
    """Gabungkan dua list yang sudah urut menjadi satu list urut."""
    hasil = []
    i = j = 0
    while i < len(left) and j < len(right):
        a, b = left[i][key], right[j][key]
        if isinstance(a, str):            # huruf besar/kecil dianggap sama
            a, b = a.lower(), b.lower()
        ambil_kiri = a >= b if descending else a <= b
        if ambil_kiri:
            hasil.append(left[i])
            i += 1
        else:
            hasil.append(right[j])
            j += 1
    # sisa salah satu list langsung ditambahkan
    return hasil + left[i:] + right[j:]


def _merge_sort(data, key, descending):
    if len(data) <= 1:                    # base case: 0 atau 1 data sudah urut
        return data
    tengah = len(data) // 2
    kiri = _merge_sort(data[:tengah], key, descending)
    kanan = _merge_sort(data[tengah:], key, descending)
    return _merge(kiri, kanan, key, descending)


def merge_sort(records, key="rating", descending=True):
    start = time.perf_counter()
    hasil = _merge_sort(list(records), key, descending)
    meta = {
        "algorithm": "Merge Sort",
        "total_items": len(records),
        "time_ms": _ms_since(start),
    }
    return hasil, meta


# ==============================================================================
# 3. REKURSIF: POHON ROASTER DAN RANTAI RASA
# ==============================================================================

def build_origin_tree(records):
    """
    Susun data menjadi pohon 3 tingkat:
    negara roaster -> nama roaster -> daftar kopi
    """
    tree = {}
    for coffee in records:
        negara = coffee["loc_country"]
        roaster = coffee["roaster"]
        if negara not in tree:
            tree[negara] = {}
        if roaster not in tree[negara]:
            tree[negara][roaster] = []
        tree[negara][roaster].append(coffee)
    return tree


def count_tree_leaves_recursive(node):
    """
    Hitung jumlah kopi di dalam pohon secara rekursif.
    - Jika node berupa list (daun), jumlahnya = panjang list.
    - Jika node berupa dict (cabang), jumlahkan hasil tiap anaknya.
    """
    if isinstance(node, list):
        return len(node)
    total = 0
    for anak in node.values():
        total += count_tree_leaves_recursive(anak)
    return total


def _tags(coffee):
    """Ubah teks 'Chocolate, Floral' menjadi himpunan {'Chocolate', 'Floral'}."""
    return set(t.strip() for t in str(coffee["flavor_tags"]).split(","))


def _rantai_rekursif(records, current, sisa, rantai):
    """
    Fungsi rekursif pembentuk rantai rasa.
    - Base case: sisa langkah 0 -> selesai.
    - Langkah  : cari kopi dengan tag rasa paling banyak yang sama dengan 'current',
                 tambahkan ke rantai, lalu panggil fungsi ini lagi dengan sisa - 1.
    """
    if sisa == 0:
        return rantai

    nama_dipakai = [c["name"] for c in rantai]
    terbaik, jumlah_sama_terbaik = None, 0
    for coffee in records:
        if coffee["name"] in nama_dipakai:
            continue
        jumlah_sama = len(_tags(current) & _tags(coffee))
        if jumlah_sama > jumlah_sama_terbaik:
            terbaik, jumlah_sama_terbaik = coffee, jumlah_sama

    if terbaik is None:                        # tidak ada kopi yang mirip
        return rantai
    return _rantai_rekursif(records, terbaik, sisa - 1, rantai + [terbaik])


def find_similar_flavor_chain(records, start_coffee_id, max_depth=3):
    """Rekomendasi berantai: kopi awal -> paling mirip -> paling mirip lagi, dst."""
    start = time.perf_counter()
    kopi_awal = next(c for c in records if c["coffee_id"] == start_coffee_id)
    rantai = _rantai_rekursif(records, kopi_awal, max_depth, [kopi_awal])

    chain = [{"level": i, "coffee": c} for i, c in enumerate(rantai)]
    meta = {
        "algorithm": "Rekursif (Rantai Rasa)",
        "depth_reached": len(rantai) - 1,
        "nodes_visited": len(rantai),
        "time_ms": _ms_since(start),
    }
    return chain, meta


# ==============================================================================
# 4. BINARY SEARCH TREE (BST) BERDASARKAN RATING
# ==============================================================================
# Setiap node menyimpan satu nilai rating dan semua kopi dengan rating itu.
# Kiri: rating lebih kecil. Kanan: rating lebih besar.

class BSTNode:
    def __init__(self, rating, coffee):
        self.rating = rating
        self.coffees = [coffee]
        self.left = None
        self.right = None


class RatingBST:
    def __init__(self):
        self.root = None
        self.total_nodes = 0

    def insert(self, coffee):
        rating = int(coffee["rating"])
        if self.root is None:
            self.root = BSTNode(rating, coffee)
            self.total_nodes += 1
            return

        node = self.root
        while True:
            if rating == node.rating:          # rating sudah ada: tambahkan kopinya
                node.coffees.append(coffee)
                return
            if rating < node.rating:           # lebih kecil: ke kiri
                if node.left is None:
                    node.left = BSTNode(rating, coffee)
                    self.total_nodes += 1
                    return
                node = node.left
            else:                              # lebih besar: ke kanan
                if node.right is None:
                    node.right = BSTNode(rating, coffee)
                    self.total_nodes += 1
                    return
                node = node.right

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
            if node.rating > min_rating:       # kiri mungkin masih masuk rentang
                telusuri(node.left)
            if min_rating <= node.rating <= max_rating:
                hasil.extend(node.coffees)
            if node.rating < max_rating:       # kanan mungkin masih masuk rentang
                telusuri(node.right)

        telusuri(self.root)
        meta = {
            "algorithm": "BST Range Search",
            "range": f"{min_rating} - {max_rating}",
            "nodes_visited": dikunjungi[0],
            "total_nodes": self.total_nodes,
            "time_ms": _ms_since(start),
        }
        return hasil, meta

    def find_closest_rating(self, target):
        """Cari rating yang sama dengan target, atau yang paling dekat."""
        start = time.perf_counter()
        node = self.root
        terdekat = self.root
        dikunjungi = 0

        while node is not None:
            dikunjungi += 1
            if abs(node.rating - target) < abs(terdekat.rating - target):
                terdekat = node
            if target == node.rating:
                break
            node = node.left if target < node.rating else node.right

        meta = {
            "algorithm": "BST Search",
            "nodes_visited": dikunjungi,
            "total_nodes": self.total_nodes,
            "time_ms": _ms_since(start),
        }
        return terdekat.rating, terdekat.coffees, meta


def build_rating_bst(records):
    bst = RatingBST()
    for coffee in records:
        bst.insert(coffee)
    return bst
