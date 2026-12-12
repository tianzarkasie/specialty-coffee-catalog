"""
Algoritma untuk Koffee Craft, ditulis manual tanpa fungsi bawaan Python
(tanpa len, sorted, max, min, sum, abs, set, str.lower, str.split, dll).

1. Linear Search      : mencari kopi berdasarkan kata kunci
2. Merge Sort         : mengurutkan data (rekursif, divide and conquer)
3. Rekursif           : pohon negara -> roaster -> kopi, dan rantai rasa
4. Binary Search Tree : mencari kopi berdasarkan rating

Setiap fungsi mengembalikan (hasil, meta). Meta berisi info singkat untuk
Algorithm Inspector. Modul time hanya dipakai untuk mencatat lama proses.
"""
import time


# ==============================================================================
# 0. FUNGSI BANTU MANUAL
# ==============================================================================

def panjang(data):
    """Pengganti len(): hitung isi list atau teks satu per satu."""
    jumlah = 0
    for _ in data:
        jumlah += 1
    return jumlah


def selisih(a, b):
    """Pengganti abs(a - b): jarak dua angka, selalu positif."""
    if a > b:
        return a - b
    return b - a


HURUF_BESAR = "ABCDEFGHIJKLMNOPQRSTUVWXYZÖŌŪ"
HURUF_KECIL = "abcdefghijklmnopqrstuvwxyzöōū"
PETA_HURUF = {}
_i = 0
while _i < panjang(HURUF_BESAR):
    PETA_HURUF[HURUF_BESAR[_i]] = HURUF_KECIL[_i]
    _i += 1


def huruf_kecil(teks):
    """Pengganti str.lower(): ganti setiap huruf besar dengan huruf kecilnya."""
    hasil = ""
    for karakter in teks:
        if karakter in PETA_HURUF:
            hasil += PETA_HURUF[karakter]
        else:
            hasil += karakter
    return hasil


def pecah(teks, pemisah):
    """Pengganti str.split(): pecah teks setiap bertemu pemisah, buang potongan kosong."""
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


def rapikan(teks):
    """Pengganti str.strip(): buang spasi di awal dan akhir teks."""
    awal, akhir = 0, panjang(teks)
    while awal < akhir and teks[awal] == " ":
        awal += 1
    while akhir > awal and teks[akhir - 1] == " ":
        akhir -= 1
    return teks[awal:akhir]


def mengandung(teks, kata):
    """
    Pengganti operator 'kata in teks':
    geser kata di sepanjang teks dan cocokkan huruf demi huruf.
    """
    n, m = panjang(teks), panjang(kata)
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
    """Cek apakah nilai ada di dalam list, dengan memeriksa satu per satu."""
    for isi in daftar:
        if isi == nilai:
            return True
    return False


def _ms_since(start):
    """Lama proses dalam milidetik (untuk Algorithm Inspector)."""
    return (time.perf_counter() - start) * 1000


# ==============================================================================
# 1. LINEAR SEARCH
# ==============================================================================
# Ide: periksa kopi satu per satu dari awal sampai akhir.
# Kopi cocok jika SEMUA kata kunci ada di nama, roaster, asal, atau rasanya.

def linear_search(records, query):
    start = time.perf_counter()
    kata_kunci = pecah(huruf_kecil(query), " ")
    results = []

    for coffee in records:
        teks = huruf_kecil(coffee["name"] + " " + coffee["roaster"] + " " +
                           coffee["origin_1"] + " " + coffee["origin_2"] + " " +
                           coffee["flavor_tags"])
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


# ==============================================================================
# 2. MERGE SORT (rekursif)
# ==============================================================================
# Ide: bagi list jadi dua, urutkan masing-masing (memanggil diri sendiri),
# lalu gabungkan dua list yang sudah urut.
# Data disimpan sebagai pasangan [nilai_kunci, kopi] agar nilai kunci
# (misalnya nama dalam huruf kecil) cukup disiapkan sekali.

KUNCI_TEKS = ["name", "roaster"]   # kunci berupa teks: diurutkan tanpa beda huruf besar/kecil


def _merge(kiri, kanan, descending):
    """Gabungkan dua list yang sudah urut menjadi satu list urut."""
    hasil = []
    n_kiri, n_kanan = panjang(kiri), panjang(kanan)   # dihitung sekali saja
    i = j = 0
    while i < n_kiri and j < n_kanan:
        a, b = kiri[i][0], kanan[j][0]
        ambil_kiri = a >= b if descending else a <= b
        if ambil_kiri:
            hasil.append(kiri[i])
            i += 1
        else:
            hasil.append(kanan[j])
            j += 1
    # sisa salah satu sisi langsung ditambahkan
    while i < n_kiri:
        hasil.append(kiri[i])
        i += 1
    while j < n_kanan:
        hasil.append(kanan[j])
        j += 1
    return hasil


def _merge_sort(data, descending):
    n = panjang(data)
    if n <= 1:                             # base case: 0 atau 1 data sudah urut
        return data
    tengah = n // 2
    kiri = _merge_sort(data[:tengah], descending)
    kanan = _merge_sort(data[tengah:], descending)
    return _merge(kiri, kanan, descending)


def merge_sort(records, key="rating", descending=True):
    start = time.perf_counter()
    pasangan = []
    for item in records:
        nilai = huruf_kecil(item[key]) if ada_di_list(KUNCI_TEKS, key) else item[key]
        pasangan.append([nilai, item])

    urut = _merge_sort(pasangan, descending)

    hasil = []
    for nilai, item in urut:
        hasil.append(item)
    meta = {
        "algorithm": "Merge Sort",
        "total_items": panjang(records),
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


def count_tree_leaves_recursive(node, level=0):
    """
    Hitung jumlah kopi di dalam pohon secara rekursif.
    level 0 = semua negara, level 1 = roaster dalam satu negara,
    level 2 = daftar kopi milik satu roaster (daun).
    """
    if level == 2:                         # base case: daun, hitung isinya
        return panjang(node)
    total = 0
    for nama in node:                      # jumlahkan hasil tiap cabang
        total += count_tree_leaves_recursive(node[nama], level + 1)
    return total


def _tags(coffee):
    """Ubah teks 'Chocolate, Floral' menjadi list ['Chocolate', 'Floral']."""
    hasil = []
    for tag in pecah(coffee["flavor_tags"], ","):
        hasil.append(rapikan(tag))
    return hasil


def _jumlah_tag_sama(tags_a, tags_b):
    """Hitung berapa tag yang ada di kedua list."""
    jumlah = 0
    for tag in tags_a:
        if ada_di_list(tags_b, tag):
            jumlah += 1
    return jumlah


def _rantai_rekursif(records, current, sisa, rantai):
    """
    Fungsi rekursif pembentuk rantai rasa.
    - Base case: sisa langkah 0 -> selesai.
    - Langkah  : cari kopi dengan tag rasa paling banyak yang sama dengan 'current',
                 tambahkan ke rantai, lalu panggil fungsi ini lagi dengan sisa - 1.
    """
    if sisa == 0:
        return rantai

    nama_dipakai = []
    for c in rantai:
        nama_dipakai.append(c["name"])

    tags_current = _tags(current)
    terbaik, jumlah_sama_terbaik = None, 0
    for coffee in records:
        if ada_di_list(nama_dipakai, coffee["name"]):
            continue
        jumlah_sama = _jumlah_tag_sama(tags_current, _tags(coffee))
        if jumlah_sama > jumlah_sama_terbaik:
            terbaik, jumlah_sama_terbaik = coffee, jumlah_sama

    if terbaik is None:                    # tidak ada kopi yang mirip
        return rantai
    return _rantai_rekursif(records, terbaik, sisa - 1, rantai + [terbaik])


def find_similar_flavor_chain(records, start_coffee_id, max_depth=3):
    """Rekomendasi berantai: kopi awal -> paling mirip -> paling mirip lagi, dst."""
    start = time.perf_counter()
    kopi_awal = None
    for c in records:                      # cari kopi awal (linear search)
        if c["coffee_id"] == start_coffee_id:
            kopi_awal = c
            break

    rantai = _rantai_rekursif(records, kopi_awal, max_depth, [kopi_awal])

    chain = []
    level = 0
    for c in rantai:
        chain.append({"level": level, "coffee": c})
        level += 1
    meta = {
        "algorithm": "Rekursif (Flavor Journey)",
        "depth_reached": panjang(rantai) - 1,
        "nodes_visited": panjang(rantai),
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
        rating = coffee["rating"]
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
                for coffee in node.coffees:
                    hasil.append(coffee)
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
            if selisih(node.rating, target) < selisih(terdekat.rating, target):
                terdekat = node
            if target == node.rating:
                break
            if target < node.rating:
                node = node.left
            else:
                node = node.right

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
