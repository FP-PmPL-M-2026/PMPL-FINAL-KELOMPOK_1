# Spesifikasi Kebutuhan Sistem (SRS)
## BONGUS (Bagus Jaya Cash Management System)

**Versi:** 1.1 (Menggunakan Database MySQL `bongus_db`)  
**Standar Acuan:** Materi *Requirements Engineering* (ISO/IEC/IEEE 29148 & ISO/IEC 25010)

---

## 1. Gambaran Awal & Ruang Lingkup (*Inception*)

| Bagian | Penjelasan |
| :--- | :--- |
| **Pemilik Proyek** | Pemilik Toko Bagus Jaya |
| **Pengguna Sistem** | • **Admin (Pemilik Toko):** Mengelola data pelanggan, mencatat kasbon & cicilan, menyetujui perpanjangan jatuh tempo, dan melihat laporan.<br>• **Pelanggan:** Mengecek sisa hutang, jatuh tempo, riwayat transaksi, dan mengajukan perpanjangan waktu bayar. |
| **Masalah Utama** | Catatan kasbon di buku tulis rawan hilang, sering salah hitung saat pelanggan mencicil, jatuh tempo mudah terlewat, dan pelanggan sulit mengecek sisa hutangnya sendiri. |
| **Tujuan** | Mengganti buku kasbon manual dengan aplikasi terminal (CLI) berbasis MySQL agar sisa hutang terhitung otomatis tanpa salah, keterlambatan terpantau jelas, dan catatan transaksi transparan. |
| **Batasan Fitur** | **Termasuk:** Login berbeda peran (`Admin`/`Pelanggan`), kelola data pelanggan, catat kasbon & cicilan, blokir kasbon menunggak, perpanjangan jatuh tempo, dashboard, riwayat, dan laporan.<br>**Tidak Termasuk:** Pembayaran otomatis (QRIS/Transfer), pesan WhatsApp otomatis, dan pencatatan stok barang. |
| **Batasan Teknis** | Berjalan di layar terminal (CLI) menggunakan Python 3 dan MySQL (`bongus_db`), dikerjakan dalam 7 hari (10–16 Desember 2026). |

---

## 2. Pengumpulan Kebutuhan (*Elicitation*)

### 2.1 Hubungan Masalah ke Fitur Sistem

| Masalah di Toko | Fitur yang Dibuat | Kode Kebutuhan |
| :--- | :--- | :--- |
| Buku catatan gampang hilang dan data tidak aman. | Login akun terpisah (`Admin`/`Pelanggan`) & database MySQL terpusat. | `FR-01`, `FR-02`, `NFR-02`, `NFR-04` |
| Pemilik toko sulit memantau total piutang dengan cepat. | Halaman ringkasan (*Dashboard*) & laporan piutang. | `FR-03`, `FR-13`, `FR-14` |
| Sering salah hitung sisa hutang saat pelanggan mencicil. | Catat kasbon & hitung sisa hutang otomatis setiap ada pembayaran. | `FR-04`, `FR-05`, `FR-06` |
| Pelanggan yang menunggak sering lupa jatuh tempo dan tetap kasbon lagi. | Cek status hutang otomatis & blokir kasbon baru bagi yang menunggak. | `FR-07`, `FR-08`, `FR-11`, `FR-12` |
| Permintaan mundur tanggal bayar secara lisan sering lupa dicatat. | Fitur pengajuan dan persetujuan perpanjangan jatuh tempo. | `FR-09`, `FR-10` |

### 2.2 Kebutuhan Fitur Utama (*Functional Requirements*)

| ID | Nama Fitur | Penjelasan Cara Kerja Sistem | Sumber |
| :--- | :--- | :--- | :--- |
| **FR-01** | **Login & Logout** | Admin dan pelanggan bisa masuk (*login*) dan keluar (*logout*). Akun Admin dibuat saat instalasi awal, sedangkan akun pelanggan didaftarkan oleh Admin. | Pemilik Toko |
| **FR-02** | **Kelola Pelanggan** | Admin bisa menambah, melihat, mengubah, dan menghapus data pelanggan—kecuali pelanggan yang masih punya riwayat kasbon (tidak boleh dihapus). | Pemilik Toko |
| **FR-03** | **Dashboard** | Layar utama menampilkan jumlah pelanggan, total piutang, jumlah hutang yang belum lunas, dan jumlah pelanggan yang terlambat bayar. | Pemilik Toko |
| **FR-04** | **Catat Kasbon** | Admin mencatat kasbon baru dengan jumlah uang lebih dari 0 beserta tanggal jatuh temponya. | Pemilik Toko |
| **FR-05** | **Bayar Cicilan** | Admin mencatat pembayaran cicilan atau pelunasan dengan nominal lebih dari 0 dan tidak boleh melebihi sisa hutang. | Pemilik Toko |
| **FR-06** | **Hitung Sisa Otomatis** | Sistem langsung mengurangi sisa hutang pelanggan secara otomatis setiap kali pembayaran dicatat. | Observasi Toko |
| **FR-07** | **Atur Jatuh Tempo** | Tanggal jatuh tempo ditentukan Admin saat mencatat kasbon, dan hanya bisa berubah jika pengajuan perpanjangan disetujui (`FR-10`). | Pemilik Toko |
| **FR-08** | **Info Jatuh Tempo** | Pelanggan bisa melihat total hutang, sisa hutang, dan tanggal jatuh tempo tiap kasbon lewat akunnya sendiri. | Pelanggan |
| **FR-09** | **Ajukan Perpanjangan** | Pelanggan bisa mengajukan mundur tanggal jatuh tempo beserta alasannya untuk hutang yang belum `Lunas` (tanggal baru harus setelah jatuh tempo lama, dan maksimal 1 pengajuan menunggu per kasbon). | Pelanggan |
| **FR-10** | **Persetujuan Perpanjangan** | Admin bisa menyetujui pengajuan (tanggal jatuh tempo otomatis berubah) atau menolaknya (tanggal jatuh tempo tetap). | Pemilik Toko |
| **FR-11** | **Status Hutang** | Sistem otomatis memberi status `Lunas` jika sisa hutang 0, `Terlambat` jika masih ada sisa hutang dan sudah lewat jatuh tempo, serta `Belum Lunas` jika belum lewat jatuh tempo. | Observasi Toko |
| **FR-12** | **Blokir Kasbon Menunggak** | Sistem otomatis menolak kasbon baru jika pelanggan masih punya hutang berstatus `Terlambat` (`FR-11`). | Pemilik Toko |
| **FR-13** | **Riwayat Transaksi** | Pelanggan hanya bisa melihat riwayat kasbon dan cicilannya sendiri, sedangkan Admin bisa melihat riwayat semua pelanggan. | Pemilik & Pelanggan |
| **FR-14** | **Laporan Piutang** | Admin bisa melihat rekap laporan piutang berdasarkan nama pelanggan dan status pembayarannya. | Pemilik Toko |

### 2.3 Standar Kualitas Sistem (*Non-Functional Requirements* — Dapat Diukur)

| ID | Aspek Kualitas | Target yang Harus Dicapai Sistem |
| :--- | :--- | :--- |
| **NFR-01** | **Kecepatan (*Performance*)** | Menu utama dan rincian hutang muncul di layar dalam waktu maksimal **3 detik**. |
| **NFR-02** | **Keamanan (*Security*)** | Wajib login sesuai peran, password diacak (*hash* SHA-256), perintah database aman dari manipulasi, dan pelanggan tidak bisa membuka data milik orang lain. |
| **NFR-03** | **Kemudahan (*Usability*)** | Menu memakai angka yang konsisten (`0` untuk kembali/keluar) sehingga minimal **8 dari 10 pengguna baru** bisa memakai fitur utama dalam waktu **$\le 2$ menit** tanpa buku panduan. |
| **NFR-04** | **Keandalan (*Reliability*)** | **0% data hilang** karena setiap transaksi memakai sistem simpan permanen (`commit`/`rollback`) dan relasi tabel MySQL yang saling mengunci data penting. |
| **NFR-05** | **Kapasitas (*Scalability*)** | Sistem tetap lancar menampung minimal **100 akun pelanggan** dan **500 transaksi** tanpa melambat melebihi batas 3 detik. |
| **NFR-06** | **Kemudahan Perbaikan (*Maintainability*)** | Kode Python dipisah rapi ke dalam **8 file modul** berdasarkan tugasnya agar mudah diperbaiki jika ada *error*. |
| **NFR-07** | **Fleksibilitas Tempat (*Portability*)** | Bisa dijalankan di berbagai sistem operasi (Windows, Linux, macOS/Codespaces) yang terpasang Python 3 dan MySQL. |

---

## 3. Pendalaman Alur & Kesepakatan (*Elaboration & Negotiation*)

### 3.1 Penanganan Jika Terjadi Kesalahan Input
* Salah mengetik username/password → ditolak dan diminta ulang tanpa membuat program tertutup paksa (`FR-01`).
* Pelanggan punya hutang `Terlambat` → kasbon baru otomatis dibatalkan (`FR-12`).
* Nominal bayar $\le 0$ atau lebih besar dari sisa hutang → pembayaran ditolak (`FR-05`).
* Tanggal perpanjangan baru $\le$ jatuh tempo lama, atau sudah ada pengajuan yang belum diproses → pengajuan ditolak (`FR-09`).
* Menghapus pelanggan yang masih punya catatan hutang → ditolak oleh database (`FR-02`).

### 3.2 Jalan Tengah Antar-Pengguna (*Win-Win Solution*)
* **Masalah:** Pelanggan ingin tetap boleh berhutang meski hutang lama belum lunas, sedangkan pemilik toko takut piutang menumpuk dan macet.
* **Kesepakatan:** Pelanggan tetap boleh menambah kasbon baru selama hutang lamanya **belum lewat jatuh tempo** (`Belum Lunas`). Jika sudah lewat tempo (`Terlambat`), kasbon baru diblokir (`FR-12`), tetapi pelanggan diberi jalan keluar berupa fitur mengajukan perpanjangan jatuh tempo (`FR-09`) atas izin Admin (`FR-10`).

### 3.3 Urutan Prioritas Pengerjaan (*MoSCoW*)

| Tingkat Prioritas | Arti | Kode Kebutuhan |
| :--- | :--- | :--- |
| **Must Have** | Wajib ada (inti aplikasi) | `FR-01`, `FR-02`, `FR-04`, `FR-05`, `FR-06`, `FR-07`, `FR-11`, `FR-12`, `NFR-01`, `NFR-02`, `NFR-04` |
| **Should Have** | Sangat penting untuk kelancaran toko | `FR-03`, `FR-08`, `FR-09`, `FR-10`, `FR-13`, `NFR-03`, `NFR-06` |
| **Could Have** | Pelengkap jika waktu cukup | `FR-14`, `NFR-05`, `NFR-07` |
| **Won't Have (Now)** | Belum dibuat pada versi ini | Pembayaran QRIS/Transfer otomatis, Notifikasi WhatsApp, Tampilan Web/HP |

---

## 4. Contoh Spesifikasi Detail & Kriteria Berhasil (*Specification*)

| Bagian | Keterangan |
| :--- | :--- |
| **Fitur** | **FR-12 — Pemblokiran Kasbon bagi Pelanggan Menunggak** |
| **Aturan Sistem** | Sebelum menyimpan kasbon baru, sistem wajib mengecek semua hutang pelanggan tersebut. Jika ada minimal satu hutang yang sudah melewati jatuh tempo (`Terlambat`), kasbon baru harus dibatalkan. |
| **Alasan** | Mencegah pelanggan menumpuk hutang baru saat kewajiban sebelumnya sudah telat dibayar. |
| **Kriteria Berhasil** | • Jika pelanggan punya hutang berstatus `Terlambat`, saat Admin menginput kasbon baru, muncul pesan `[ERROR] Customer has overdue debt.` dan data tidak tersimpan.<br>• Jika pelanggan tidak punya hutang `Terlambat`, kasbon baru berhasil disimpan ke database. |

---

## 5. Pengecekan Ulang Kebutuhan (*Validation*)

Seluruh kebutuhan di atas sudah dicek ulang berdasarkan 5 hal:
1. **Sesuai Kebutuhan (*Validity*):** Semua fitur menjawab langsung masalah kasbon di Toko Bagus Jaya.
2. **Tidak Saling Bertentangan (*Consistency*):** Aturan blokir tunggakan, perpanjangan tempo, dan larangan hapus pelanggan saling selaras.
3. **Lengkap (*Completeness*):** Sudah mencakup semua menu Admin & Pelanggan beserta penanganan salah input.
4. **Masuk Akal (*Realism*):** Bisa selesai dibuat dalam 7 hari memakai Python CLI dan MySQL.
5. **Bisa Diuji (*Verifiability*):** Semua fitur dan target kecepatan/keamanan bisa dibuktikan lewat pengujian di `05_testing.md`.

---

## 6. Pelacakan & Riwayat Perubahan (*Requirements Management*)

### 6.1 Keterhubungan Kebutuhan ke Kode & Tabel Database

| Kode Kebutuhan | File Kode Python (`src/`) | Tabel di MySQL (`bongus_db`) |
| :--- | :--- | :--- |
| `FR-01`, `NFR-02` | `login.py`, `main.py`, `database.py` | `users` |
| `FR-02` | `customers.py` | `users`, `pelanggan` |
| `FR-03`, `FR-13`, `FR-14` | `reports.py` | `pelanggan`, `kasbon`, `pembayaran` |
| `FR-04`, `FR-07`, `FR-08`, `FR-11`, `FR-12` | `debts.py` | `kasbon` |
| `FR-05`, `FR-06` | `payments.py` | `pembayaran`, `kasbon` |
| `FR-09`, `FR-10` | `extensions.py` | `pengajuan_perpanjangan`, `kasbon` |
| `NFR-01`, `NFR-03`–`NFR-07` | Semua file di `src/` | Semua tabel di `bongus_db` |

### 6.2 Catatan Perubahan (*Change Log*)
* **v1.0 (10 Desember 2026):** Rancangan awal masih memakai penyimpanan file lokal (JSON).
* **v1.1 (11–13 Desember 2026):** Penyimpanan dipindahkan ke database **MySQL (`bongus_db`)** agar data lebih aman dari risiko hilang (`NFR-04`) dan mampu menampung lebih banyak transaksi (`NFR-05`).
