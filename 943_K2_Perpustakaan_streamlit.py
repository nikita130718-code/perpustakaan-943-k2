import streamlit as st
import pandas as pd

# =========================================================================
# KONSTANTA ATURAN BISNIS (KASUS 2 - SESI 943)
# =========================================================================
MAX_DATA = 50          # Kapasitas maksimal data buku
HARI_KERJA = 6         # Jumlah hari operasional: 0=Senin .. 5=Sabtu
BATAS_HARI_PINJAM = 7  # Lama pinjam maksimal 7 hari
TARIF_DENDA = 1000     # Denda keterlambatan Rp1.000 per hari
MAKS_PINJAM_ORANG = 2  # Maksimal 2 buku aktif per peminjam
PANJANG_NIM = 8        # Panjang digit NIM standar
NAMA_HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu"]

# =========================================================================
# INISIALISASI MEMORI (SESSION STATE)
# =========================================================================
if "daftar_buku" not in st.session_state:
    st.session_state.daftar_buku = []
if "daftar_pinjam" not in st.session_state:
    st.session_state.daftar_pinjam = []
if "pinjam_harian" not in st.session_state:
    st.session_state.pinjam_harian = []

# =========================================================================
# FUNGSI VALIDASI, ALGORITMA & REKURSIF
# =========================================================================
def validasi_nim(nim: str) -> bool:
    return len(nim) == PANJANG_NIM and nim.isdigit()

def hitung_pinjaman_aktif(nim: str) -> int:
    return sum(
        1 for trx in st.session_state.daftar_pinjam
        if trx["nim"] == nim and trx["status_kembali"] == 0
    )

def cari_indeks_buku_by_kode(kode: str) -> int:
    for i, buku in enumerate(st.session_state.daftar_buku):
        if buku["kode"] == kode:
            return i
    return -1

def hitung_denda_rekursif(hari_terlambat: int) -> int:
    if hari_terlambat <= 0:
        return 0
    return TARIF_DENDA + hitung_denda_rekursif(hari_terlambat - 1)

def cari_buku_sequential_judul(target_judul: str) -> int:
    for i, buku in enumerate(st.session_state.daftar_buku):
        if buku["judul"] == target_judul:
            return i
    return -1

def urutkan_buku_berdasarkan_kode():
    n = len(st.session_state.daftar_buku)
    for i in range(n - 1):
        min_idx = i
        for j in range(i + 1, n):
            if st.session_state.daftar_buku[j]["kode"] < st.session_state.daftar_buku[min_idx]["kode"]:
                min_idx = j
        if min_idx != i:
            st.session_state.daftar_buku[i], st.session_state.daftar_buku[min_idx] = (
                st.session_state.daftar_buku[min_idx],
                st.session_state.daftar_buku[i],
            )
            st.session_state.pinjam_harian[i], st.session_state.pinjam_harian[min_idx] = (
                st.session_state.pinjam_harian[min_idx],
                st.session_state.pinjam_harian[i],
            )

def cari_buku_binary_kode(target_kode: str) -> int:
    kiri = 0
    kanan = len(st.session_state.daftar_buku) - 1
    while kiri <= kanan:
        tengah = kiri + (kanan - kiri) // 2
        kode_tengah = st.session_state.daftar_buku[tengah]["kode"]
        if kode_tengah == target_kode:
            return tengah
        elif kode_tengah < target_kode:
            kiri = tengah + 1
        else:
            kanan = tengah - 1
    return -1

def urutkan_buku_terpopuler():
    n = len(st.session_state.daftar_buku)
    for i in range(n - 1):
        max_idx = i
        for j in range(i + 1, n):
            if st.session_state.daftar_buku[j]["jumlah_dipinjam"] > st.session_state.daftar_buku[max_idx]["jumlah_dipinjam"]:
                max_idx = j
        if max_idx != i:
            st.session_state.daftar_buku[i], st.session_state.daftar_buku[max_idx] = (
                st.session_state.daftar_buku[max_idx],
                st.session_state.daftar_buku[i],
            )
            st.session_state.pinjam_harian[i], st.session_state.pinjam_harian[max_idx] = (
                st.session_state.pinjam_harian[max_idx],
                st.session_state.pinjam_harian[i],
            )

# =========================================================================
# ANTARMUKA WEB STREAMLIT
# =========================================================================
st.set_page_config(page_title="Perpustakaan Jurusan - Kasus 2 (943)", layout="wide")
st.title("Aplikasi Peminjaman Buku Perpustakaan (Kasus 2 - Sesi 943)")
st.caption("Versi Web Python (Streamlit) — Kelompok 2 Sesi 943")

menu = st.sidebar.radio(
    "Pilih Menu",
    [
        "1. Entri Buku",
        "2. Pinjam Buku",
        "3. Kembalikan Buku",
        "4. Daftar Buku",
        "5. Cari Buku (Judul / Kode)",
        "6. Buku Terpopuler (Selection Sort)",
        "7. Rekapitulasi Perpustakaan",
    ],
)

if menu == "1. Entri Buku":
    st.subheader("Entri Data Buku")
    with st.form("form_entri_buku", clear_on_submit=True):
        kode = st.text_input("Kode buku (mis. BK01)").strip()
        judul = st.text_input("Judul buku").strip()
        penulis = st.text_input("Nama penulis").strip()
        stok = st.number_input("Jumlah stok awal", min_value=0, step=1, value=1)
        submit = st.form_submit_button("Simpan Buku")

        if submit:
            if len(st.session_state.daftar_buku) >= MAX_DATA:
                st.warning(f"Kapasitas penyimpanan buku sudah penuh ({MAX_DATA} data).")
            elif not kode or not judul or not penulis:
                st.error("Kode, judul, dan nama penulis tidak boleh kosong.")
            elif cari_indeks_buku_by_kode(kode) != -1:
                st.error("Kode buku sudah terdaftar.")
            else:
                st.session_state.daftar_buku.append({
                    "kode": kode,
                    "judul": judul,
                    "penulis": penulis,
                    "stok": int(stok),
                    "jumlah_dipinjam": 0,
                })
                st.session_state.pinjam_harian.append([0] * HARI_KERJA)
                st.success("Data buku berhasil disimpan.")

elif menu == "2. Pinjam Buku":
    st.subheader("Transaksi Peminjaman Buku")
    if not st.session_state.daftar_buku:
        st.info("Data buku masih kosong. Silakan entri buku terlebih dahulu.")
    else:
        with st.form("form_pinjam_buku", clear_on_submit=True):
            nim = st.text_input("NIM peminjam (8 digit)").strip()
            nama = st.text_input("Nama peminjam").strip()
            kode_buku = st.text_input("Kode buku yang dipinjam").strip()
            hari_pinjam = st.number_input("Hari ke- saat meminjam (>= 1)", min_value=1, step=1, value=1)
            hari_operasional = st.selectbox(
                "Hari operasional",
                options=list(range(HARI_KERJA)),
                format_func=lambda x: f"{x} = {NAMA_HARI[x]}",
            )
            submit_pinjam = st.form_submit_button("Proses Peminjaman")

            if submit_pinjam:
                idx_buku = cari_indeks_buku_by_kode(kode_buku)
                if not validasi_nim(nim):
                    st.error(f"NIM tidak valid. Harus berupa {PANJANG_NIM} digit angka.")
                elif hitung_pinjaman_aktif(nim) >= MAKS_PINJAM_ORANG:
                    st.error(f"Peminjam sudah mencapai batas maksimal {MAKS_PINJAM_ORANG} buku aktif.")
                elif not nama:
                    st.error("Nama peminjam tidak boleh kosong.")
                elif idx_buku == -1:
                    st.error("Buku dengan kode tersebut tidak ditemukan.")
                elif st.session_state.daftar_buku[idx_buku]["stok"] <= 0:
                    st.error("Stok buku sedang habis.")
                else:
                    st.session_state.daftar_pinjam.append({
                        "nim": nim,
                        "nama": nama,
                        "kode_buku": kode_buku,
                        "hari_pinjam": int(hari_pinjam),
                        "hari_kembali": 0,
                        "denda": 0,
                        "status_kembali": 0,
                    })
                    st.session_state.daftar_buku[idx_buku]["stok"] -= 1
                    st.session_state.daftar_buku[idx_buku]["jumlah_dipinjam"] += 1
                    st.session_state.pinjam_harian[idx_buku][hari_operasional] += 1
                    st.success(f"Peminjaman tercatat. Batas lama pinjam: {BATAS_HARI_PINJAM} hari.")

elif menu == "3. Kembalikan Buku":
    st.subheader("Transaksi Pengembalian Buku")
    if not st.session_state.daftar_pinjam:
        st.info("Belum ada data peminjaman.")
    else:
        with st.form("form_kembali_buku", clear_on_submit=True):
            nim_cari = st.text_input("NIM peminjam").strip()
            kode_cari = st.text_input("Kode buku yang dikembalikan").strip()
            hari_kembali = st.number_input("Hari ke- saat mengembalikan", min_value=1, step=1, value=1)
            submit_kembali = st.form_submit_button("Proses Pengembalian")

            if submit_kembali:
                idx_trx = -1
                for i, trx in enumerate(st.session_state.daftar_pinjam):
                    if trx["nim"] == nim_cari and trx["kode_buku"] == kode_cari and trx["status_kembali"] == 0:
                        idx_trx = i
                        break

                if idx_trx == -1:
                    st.error("Transaksi peminjaman aktif dengan NIM dan kode buku tersebut tidak ditemukan.")
                elif hari_kembali < st.session_state.daftar_pinjam[idx_trx]["hari_pinjam"]:
                    st.error(f"Hari kembali tidak boleh lebih kecil dari hari pinjam ({st.session_state.daftar_pinjam[idx_trx]['hari_pinjam']}).")
                else:
                    selisih_hari = int(hari_kembali) - st.session_state.daftar_pinjam[idx_trx]["hari_pinjam"]
                    hari_terlambat = max(0, selisih_hari - BATAS_HARI_PINJAM)
                    denda = hitung_denda_rekursif(hari_terlambat)

                    st.session_state.daftar_pinjam[idx_trx]["hari_kembali"] = int(hari_kembali)
                    st.session_state.daftar_pinjam[idx_trx]["denda"] = denda
                    st.session_state.daftar_pinjam[idx_trx]["status_kembali"] = 1

                    idx_buku = cari_indeks_buku_by_kode(kode_cari)
                    if idx_buku != -1:
                        st.session_state.daftar_buku[idx_buku]["stok"] += 1

                    st.success(f"Buku dikembalikan | Lama pinjam: {selisih_hari} hari | Keterlambatan: {hari_terlambat} hari | Denda: Rp{denda}")

elif menu == "4. Daftar Buku":
    st.subheader("Daftar Koleksi Buku")
    if not st.session_state.daftar_buku:
        st.info("Data buku masih kosong.")
    else:
        df = pd.DataFrame(st.session_state.daftar_buku)
        df.index = range(1, len(df) + 1)
        df.columns = ["Kode", "Judul", "Penulis", "Stok", "Dipinjam"]
        st.dataframe(df, use_container_width=True)

elif menu == "5. Cari Buku (Judul / Kode)":
    st.subheader("Cari Buku")
    if not st.session_state.daftar_buku:
        st.info("Data buku masih kosong. Silakan entri buku terlebih dahulu.")
    else:
        metode = st.radio(
            "Metode Pencarian",
            ["Cari berdasarkan Judul (Sequential Search)", "Cari berdasarkan Kode Buku (Binary Search)"],
        )
        kata_kunci = st.text_input("Masukkan kata kunci pencarian").strip()
        if st.button("Cari"):
            if metode.startswith("Cari berdasarkan Judul"):
                idx = cari_buku_sequential_judul(kata_kunci)
            else:
                urutkan_buku_berdasarkan_kode()
                idx = cari_buku_binary_kode(kata_kunci)

            if idx != -1:
                b = st.session_state.daftar_buku[idx]
                st.success(f"[Ditemukan] Kode: {b['kode']} | Judul: {b['judul']} | Penulis: {b['penulis']} | Stok: {b['stok']} | Dipinjam: {b['jumlah_dipinjam']}")
            else:
                st.warning(f"Buku \"{kata_kunci}\" tidak ditemukan.")

elif menu == "6. Buku Terpopuler (Selection Sort)":
    st.subheader("Peringkat Buku Terpopuler")
    if not st.session_state.daftar_buku:
        st.info("Data buku masih kosong. Silakan entri buku terlebih dahulu.")
    else:
        urutkan_buku_terpopuler()
        df = pd.DataFrame(st.session_state.daftar_buku)
        df.index = range(1, len(df) + 1)
        df.index.name = "Rank"
        df.columns = ["Kode", "Judul", "Penulis", "Stok", "Dipinjam"]
        st.dataframe(df, use_container_width=True)

elif menu == "7. Rekapitulasi Perpustakaan":
    st.subheader("Rekapitulasi Perpustakaan (Sesi 943)")
    if not st.session_state.daftar_buku:
        st.info("Data buku masih kosong. Belum ada rekapitulasi.")
    else:
        total_denda = sum(t["denda"] for t in st.session_state.daftar_pinjam)
        sedang_dipinjam = sum(1 for t in st.session_state.daftar_pinjam if t["status_kembali"] == 0)
        stok_habis = sum(1 for b in st.session_state.daftar_buku if b["stok"] == 0)

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Denda Terkumpul", f"Rp{total_denda}")
        col2.metric("Buku Sedang Dipinjam", f"{sedang_dipinjam} transaksi aktif")
        col3.metric("Buku Stok Habis", f"{stok_habis} judul")

        st.markdown("### Rekap Peminjaman Harian per Buku (Senin - Sabtu)")
        baris_rekap = []
        for i, buku in enumerate(st.session_state.daftar_buku):
            row = {"Kode": buku["kode"], "Judul": buku["judul"]}
            for h_idx, nama_hari in enumerate(NAMA_HARI):
                row[nama_hari] = st.session_state.pinjam_harian[i][h_idx]
            baris_rekap.append(row)
        st.dataframe(pd.DataFrame(baris_rekap), use_container_width=True)
