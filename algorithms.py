import re
import time
from typing import List, Dict, Any, Tuple


# ==============================================================================
# 1. SEARCHING: FUZZY SEARCH (Substring Matching + Levenshtein Distance)
# ==============================================================================

def levenshtein_distance(s1: str, s2: str) -> int:
    """Menghitung jarak edit (jumlah sisip/hapus/ganti karakter) antara s1 dan s2."""
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)

    prev_row = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1, start=1):
        curr_row = [i]
        for j, c2 in enumerate(s2, start=1):
            insertions = prev_row[j] + 1
            deletions = curr_row[j - 1] + 1
            substitutions = prev_row[j - 1] + (c1 != c2)
            curr_row.append(min(insertions, deletions, substitutions))
        prev_row = curr_row
    return prev_row[-1]


def _word_similarity(query: str, text: str) -> float:
    """Menghitung skor kemiripan (0.0 - 100.0) antara query dan teks target."""
    q = query.lower().strip()
    t = str(text).lower().strip()
    if not q or not t:
        return 0.0

    # Jika cocok persis sebagai substring, beri skor tinggi (90% - 100%)
    if q in t:
        ratio = len(q) / len(t)
        return round(min(100.0, 90.0 + ratio * 10.0), 1)

    # Jika tidak persis (typo), bandingkan query dengan tiap kata di teks via Levenshtein
    best_score = 0.0
    for word in t.replace(",", " ").split():
        dist = levenshtein_distance(q, word)
        max_len = max(len(q), len(word))
        sim = (1.0 - dist / max_len) * 100.0
        if sim > best_score:
            best_score = sim
    return round(best_score, 1)


SEARCH_FIELDS = ("name", "roaster", "origin_1", "origin_2", "flavor_tags")


def fuzzy_search(
    records: List[Dict[str, Any]],
    query: str,
    threshold: float = 65.0
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """
    Mencari kopi yang mendekati query pada kolom SEARCH_FIELDS.
    Query boleh lebih dari satu kata: SETIAP kata harus lolos threshold
    (boleh di kolom berbeda), skor akhir = rata-rata skor terbaik tiap kata.
    """
    start = time.perf_counter()
    results = []
    words = re.findall(r"\w+", str(query or "").lower())
    # kata 1 huruf diabaikan karena cocok dengan hampir semua data
    words = [w for w in words if len(w) >= 2]

    if words:
        for item in records:
            best_per_word = []
            for word in words:
                best = max(_word_similarity(word, item.get(f, "")) for f in SEARCH_FIELDS)
                if best < threshold:
                    break
                best_per_word.append(best)
            if len(best_per_word) == len(words):
                item_copy = dict(item)
                item_copy["match_score"] = round(sum(best_per_word) / len(words), 1)
                results.append(item_copy)

        results, _ = merge_sort(results, key="match_score", descending=True)

    elapsed_ms = (time.perf_counter() - start) * 1000
    meta = {
        "algorithm": "Fuzzy Search (Substring + Levenshtein Distance)",
        "total_scanned": len(records),
        "total_matched": len(results),
        "time_ms": round(elapsed_ms, 2),
    }
    return results, meta


# ==============================================================================
# 2. SORTING & REKURSIF: MERGE SORT (Divide & Conquer)
# ==============================================================================

def _merge(
    left: List[Dict[str, Any]],
    right: List[Dict[str, Any]],
    key: str,
    descending: bool
) -> List[Dict[str, Any]]:
    """Menggabungkan dua list terurut menjadi satu list terurut."""
    merged = []
    i = j = 0

    while i < len(left) and j < len(right):
        val_l = left[i].get(key, "")
        val_r = right[j].get(key, "")
        if isinstance(val_l, str):
            val_l = val_l.lower()
        if isinstance(val_r, str):
            val_r = val_r.lower()

        condition = (val_l >= val_r) if descending else (val_l <= val_r)
        if condition:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def _merge_sort_recursive(
    arr: List[Dict[str, Any]],
    key: str,
    descending: bool
) -> List[Dict[str, Any]]:
    """Fungsi rekursif inti Merge Sort."""
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    left = _merge_sort_recursive(arr[:mid], key, descending)
    right = _merge_sort_recursive(arr[mid:], key, descending)
    return _merge(left, right, key, descending)


def merge_sort(
    records: List[Dict[str, Any]],
    key: str = "rating",
    descending: bool = True
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Wrapper Merge Sort dengan pencatatan waktu eksekusi untuk Algorithm Inspector."""
    start = time.perf_counter()
    sorted_records = _merge_sort_recursive(list(records), key, descending)
    elapsed_ms = (time.perf_counter() - start) * 1000

    meta = {
        "algorithm": "Recursive Merge Sort",
        "sort_key": key,
        "order": "Descending" if descending else "Ascending",
        "total_items": len(records),
        "time_ms": round(elapsed_ms, 2),
    }
    return sorted_records, meta


# ==============================================================================
# 3. REKURSIF: ORIGIN TREE BUILDER & SIMILAR FLAVOR CHAIN (DFS)
# ==============================================================================

def build_origin_tree(records: List[Dict[str, Any]]) -> Dict[str, Dict[str, List[Dict[str, Any]]]]:
    """
    Membangun struktur hierarki 3 level:
    loc_country -> roaster -> list of coffees
    """
    tree: Dict[str, Dict[str, List[Dict[str, Any]]]] = {}
    for item in records:
        country = item.get("loc_country", "Unknown")
        roaster = item.get("roaster", "Unknown")
        tree.setdefault(country, {}).setdefault(roaster, []).append(item)
    return tree


def count_tree_leaves_recursive(node: Any) -> int:
    """Contoh fungsi rekursif untuk menghitung total daun (kopi) dalam nested dict/list."""
    if isinstance(node, list):
        return len(node)
    if isinstance(node, dict):
        return sum(count_tree_leaves_recursive(child) for child in node.values())
    return 0


def _tag_set(item: Dict[str, Any]) -> set:
    raw = str(item.get("flavor_tags", ""))
    return {t.strip().lower() for t in raw.split(",") if t.strip()}


SENSORY_KEYS = ("aroma", "body", "flavor", "aftertaste")


def _similarity_score(a: Dict[str, Any], b: Dict[str, Any]) -> float:
    """Skor kemiripan: irisan flavor_tags dikurangi selisih rating dan skor sensorik."""
    overlap = len(_tag_set(a) & _tag_set(b))
    if overlap == 0:
        return -1.0
    sensory_diff = sum(abs(float(a[k]) - float(b[k])) for k in SENSORY_KEYS)
    rating_diff = abs(float(a["rating"]) - float(b["rating"]))
    return overlap * 10.0 - rating_diff * 0.5 - sensory_diff * 0.5 + 10.0


def find_similar_flavor_chain(
    records: List[Dict[str, Any]],
    start_coffee_id: int,
    max_depth: int = 3,
    branch_limit: int = 3
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """
    Rekomendasi berantai dengan DFS rekursif + backtracking:
    di tiap level dicoba kandidat paling mirip dulu; jika jalurnya buntu
    sebelum mencapai max_depth, mundur lalu coba kandidat berikutnya.
    """
    start_time = time.perf_counter()
    by_id = {r["coffee_id"]: r for r in records}
    best_chain: List[Dict[str, Any]] = []
    nodes_visited = 0

    if start_coffee_id in by_id:
        path = [by_id[start_coffee_id]]
        used_names = {path[0]["name"]}

        def dfs(depth: int) -> bool:
            nonlocal best_chain, nodes_visited
            nodes_visited += 1
            if len(path) > len(best_chain):
                best_chain = list(path)
            if depth >= max_depth:
                return True

            current = path[-1]
            candidates = []
            for cand in records:
                if cand["name"] in used_names:
                    continue
                score = _similarity_score(current, cand)
                if score >= 0:
                    candidates.append({"score": score, "coffee": cand})
            ranked, _ = merge_sort(candidates, key="score", descending=True)

            for entry in ranked[:branch_limit]:
                nxt = entry["coffee"]
                path.append(nxt)
                used_names.add(nxt["name"])
                if dfs(depth + 1):
                    return True
                path.pop()
                used_names.discard(nxt["name"])
            return False

        dfs(0)

    chain = [{"level": i, "coffee": c} for i, c in enumerate(best_chain)]
    meta = {
        "algorithm": "Recursive DFS + Backtracking (Similar Flavor Chain)",
        "depth_reached": max(0, len(chain) - 1),
        "nodes_visited": nodes_visited,
        "time_ms": round((time.perf_counter() - start_time) * 1000, 2),
    }
    return chain, meta


# ==============================================================================
# 4. STRUKTUR DATA (OPSIONAL): BINARY SEARCH TREE (BST) BERDASARKAN RATING
# ==============================================================================

class BSTNode:
    """Node BST: setiap key (rating) menyimpan list kopi yang memiliki rating tersebut."""
    def __init__(self, rating: int, coffee: Dict[str, Any]):
        self.rating = rating
        self.coffees: List[Dict[str, Any]] = [coffee]
        self.left: "BSTNode | None" = None
        self.right: "BSTNode | None" = None


class RatingBST:
    """Binary Search Tree dengan key = rating (skala 84 - 98)."""
    def __init__(self):
        self.root: BSTNode | None = None
        self.total_items: int = 0
        self.total_nodes: int = 0

    def insert(self, coffee: Dict[str, Any]) -> None:
        rating = int(coffee["rating"])
        self.total_items += 1
        if self.root is None:
            self.root = BSTNode(rating, coffee)
            self.total_nodes += 1
        else:
            self._insert_recursive(self.root, rating, coffee)

    def _insert_recursive(self, node: BSTNode, rating: int, coffee: Dict[str, Any]) -> None:
        if rating == node.rating:
            node.coffees.append(coffee)
        elif rating < node.rating:
            if node.left is None:
                node.left = BSTNode(rating, coffee)
                self.total_nodes += 1
            else:
                self._insert_recursive(node.left, rating, coffee)
        else:
            if node.right is None:
                node.right = BSTNode(rating, coffee)
                self.total_nodes += 1
            else:
                self._insert_recursive(node.right, rating, coffee)

    def range_query(self, min_rating: int, max_rating: int) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
        """Mengambil semua kopi dengan min_rating <= rating <= max_rating secara efisien."""
        start = time.perf_counter()
        if min_rating > max_rating:
            min_rating, max_rating = max_rating, min_rating
        results: List[Dict[str, Any]] = []
        nodes_visited = 0

        def _traverse(node: BSTNode | None):
            nonlocal nodes_visited
            if node is None:
                return
            nodes_visited += 1
            if node.rating > min_rating:
                _traverse(node.left)
            if min_rating <= node.rating <= max_rating:
                results.extend(node.coffees)
            if node.rating < max_rating:
                _traverse(node.right)

        _traverse(self.root)
        elapsed_ms = (time.perf_counter() - start) * 1000
        meta = {
            "algorithm": "BST Range Query (Inorder Pruning)",
            "range": f"{min_rating} - {max_rating}",
            "nodes_visited": nodes_visited,
            "total_nodes": self.total_nodes,
            "total_matched": len(results),
            "time_ms": round(elapsed_ms, 2),
        }
        return results, meta

    def find_closest_rating(self, target: int) -> Tuple[int, List[Dict[str, Any]], Dict[str, Any]]:
        """Mencari kopi dengan rating tepat sama atau paling mendekati target."""
        start = time.perf_counter()
        curr = self.root
        closest_node = self.root
        nodes_visited = 0

        while curr is not None:
            nodes_visited += 1
            if abs(curr.rating - target) < abs(closest_node.rating - target):
                closest_node = curr
            if target == curr.rating:
                break
            elif target < curr.rating:
                curr = curr.left
            else:
                curr = curr.right

        elapsed_ms = (time.perf_counter() - start) * 1000
        found_rating = closest_node.rating if closest_node else target
        coffees = closest_node.coffees if closest_node else []
        meta = {
            "algorithm": "BST Exact / Closest Rating Search",
            "target": target,
            "found_rating": found_rating,
            "nodes_visited": nodes_visited,
            "total_nodes": self.total_nodes,
            "time_ms": round(elapsed_ms, 2),
        }
        return found_rating, coffees, meta


def build_rating_bst(records: List[Dict[str, Any]]) -> RatingBST:
    """Helper untuk membangun RatingBST dari list dictionary kopi."""
    bst = RatingBST()
    for item in records:
        bst.insert(item)
    return bst
