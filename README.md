# coffeEra - Specialty Coffee Catalog

Aplikasi web berbasis **Streamlit** untuk menjelajahi katalog kopi spesialti: mencari kopi, melihat katalog, menjelajah berdasarkan asal, menyimpan kopi ke rak pribadi, dan membandingkan beberapa kopi sekaligus.

Halaman yang tersedia: **Beranda**, **Cari Kopi**, **Katalog**, **Jelajah**, **Rak Saya**, dan **Bandingkan**.

Algoritma yang dipakai (di `algorithms.py`): *linear search*, *merge sort*, pohon asal kopi (*origin tree*), *binary search tree* untuk rating, dan pencarian rantai rasa yang mirip.

---

## Struktur Folder

```
specialty-coffee-catalog/
|-- app.py                  # File utama aplikasi (jalankan file ini)
|-- ui.py                   # Tampilan / CSS aplikasi
|-- theme.py                # Tema grafik Plotly
|-- algorithms.py           # Algoritma search, sort, dan tree
|-- requirements.txt        # Daftar library yang dibutuhkan
|-- data/
|   |-- raw/                # Data mentah
|   `-- processed/
|       `-- coffees_clean_full.csv   # Data yang dipakai aplikasi
|-- notebooks/
|   `-- FP_PSDA.ipynb       # Notebook pembersihan data
|-- streamlit/
|   `-- config.toml         # Konfigurasi tema Streamlit
`-- .devcontainer/          # Konfigurasi GitHub Codespaces
```

---

## Persyaratan

- **Python 3.9 atau lebih baru** (disarankan Python 3.11)
- **pip**
- **Git** (opsional, untuk clone repository)
- Koneksi internet (untuk install library dan memuat font di aplikasi)

Cek versi Python:

```bash
python --version
```

---

## Cara Menjalankan Program (Lokal)

### 1. Clone repository

```bash
git clone https://github.com/tianzarkasie/specialty-coffee-catalog.git
cd specialty-coffee-catalog
```

> Atau download ZIP dari GitHub (**Code > Download ZIP**), lalu ekstrak dan buka folder hasil ekstrak di terminal.

### 2. Buat virtual environment (disarankan)

**Windows (Command Prompt / PowerShell):**

```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

Jika berhasil, akan muncul tulisan `(venv)` di awal baris terminal.

### 3. Install library yang dibutuhkan

```bash
pip install -r requirements.txt
```

Library yang akan ter-install: `streamlit`, `pandas`, dan `plotly`.

### 4. Jalankan aplikasi

```bash
streamlit run app.py
```

### 5. Buka di browser

Browser biasanya terbuka otomatis. Jika tidak, buka alamat berikut:

```
http://localhost:8501
```

### 6. Menghentikan aplikasi

Tekan **`Ctrl + C`** di terminal.

---

## Cara Menjalankan di GitHub Codespaces

1. Buka repository di GitHub.
2. Klik **Code > Codespaces > Create codespace on main**.
3. Tunggu sampai proses instalasi selesai - library akan ter-install otomatis dan aplikasi langsung berjalan.
4. Aplikasi akan terbuka di tab preview (port **8501**).

Jika aplikasi belum berjalan, ketik di terminal Codespaces:

```bash
streamlit run app.py
```

---

## Mengatasi Masalah

| Masalah | Solusi |
|---|---|
| `streamlit: command not found` / `'streamlit' is not recognized` | Jalankan dengan `python -m streamlit run app.py`, atau pastikan virtual environment sudah aktif. |
| `ModuleNotFoundError: No module named ...` | Jalankan ulang `pip install -r requirements.txt`. |
| `FileNotFoundError: data/processed/coffees_clean_full.csv` | Pastikan terminal berada di folder utama project (folder yang berisi `app.py`) saat menjalankan `streamlit run app.py`. |
| Port 8501 sudah dipakai | Jalankan di port lain: `streamlit run app.py --server.port 8502`. |
| Error saat aktivasi venv di PowerShell | Jalankan `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, lalu coba aktivasi lagi. |

---

## Data

Aplikasi membaca data dari `data/processed/coffees_clean_full.csv`. Data ini adalah hasil pembersihan dari file di `data/raw/` menggunakan notebook `notebooks/FP_PSDA.ipynb`.

Untuk membuka notebook (opsional):

```bash
pip install jupyter
jupyter notebook notebooks/FP_PSDA.ipynb
```
