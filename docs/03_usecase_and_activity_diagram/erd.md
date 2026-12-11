# Data Schema & Entity Relationship

## BONGUS – Sistem Manajemen Kasbon Toko Bagus Jaya

### 1. Overview

Penyimpanan data BONGUS (Sistem Manajemen Kasbon Toko Bagus Jaya) menggunakan **MySQL** sebagai sistem manajemen basis data untuk menyimpan dan mengelola informasi pengguna, pelanggan, transaksi kasbon, pembayaran hutang, serta pengajuan perpanjangan jatuh tempo.

Struktur database dirancang menggunakan lima tabel utama yang saling berelasi berdasarkan rancangan Entity Relationship Diagram (ERD) untuk mendukung proses pengelolaan kasbon dan pembayaran hutang di Toko Bagus Jaya.

### 2. Data Tables

| **No.** | **Table Name** | **Description** |
|---|---|---|
| 1 | `users` | Menyimpan informasi akun pengguna, termasuk username, password, dan role pengguna (Admin dan Pelanggan). |
| 2 | `pelanggan` | Menyimpan informasi identitas pelanggan, seperti nama, nomor HP, dan alamat. |
| 3 | `kasbon` | Menyimpan informasi transaksi kasbon pelanggan, jumlah hutang, tanggal transaksi, dan tanggal jatuh tempo. |
| 4 | `pembayaran` | Menyimpan informasi pembayaran hutang pelanggan, baik pembayaran cicilan maupun pelunasan. |
| 5 | `pengajuan_perpanjangan` | Menyimpan informasi pengajuan perpanjangan tanggal jatuh tempo beserta alasan dan status persetujuannya. |
### 3. Entity Relationships

| **No.** | **Relationship** | **Cardinality** |
|---|---|---|
| 1 | `users` - `pelanggan` | One-to-One (1:1) |
| 2 | `pelanggan` - `kasbon` | One-to-Many (1:N) |
| 3 | `kasbon` - `pembayaran` | One-to-Many (1:N) |
| 4 | `kasbon` - `pengajuan_perpanjangan` | One-to-Many (1:N) |

**Penjelasan relasi:**

- **Users - Pelanggan:** Satu akun pengguna pelanggan terhubung dengan satu data pelanggan.
- **Pelanggan - Kasbon:** Satu pelanggan dapat memiliki banyak transaksi kasbon.
- **Kasbon - Pembayaran:** Satu transaksi kasbon dapat memiliki beberapa pembayaran cicilan hingga hutang lunas.
- **Kasbon - Pengajuan Perpanjangan:** Satu transaksi kasbon dapat memiliki beberapa pengajuan perpanjangan tanggal jatuh tempo.

### 4. Data Design Concept

- **User Management:** Mengelola akun pengguna berdasarkan role, yaitu Admin dan Pelanggan.
- **Customer Management:** Mengelola informasi pelanggan yang terhubung dengan akun pengguna.
- **Kasbon Management:** Menyimpan transaksi kasbon pelanggan beserta nominal hutang dan tanggal jatuh tempo.
- **Payment Management:** Mencatat pembayaran cicilan maupun pelunasan serta mendukung perhitungan sisa hutang.
- **Due Date Extension:** Mengelola pengajuan perpanjangan tanggal jatuh tempo yang dapat disetujui atau ditolak oleh pemilik toko.
- **Data Integrity:** Menerapkan Primary Key, Foreign Key, Unique Constraint, serta aturan penghapusan dan pembaruan data untuk menjaga konsistensi hubungan antartabel.
- ### 5. Database Implementation

Implementasi penyimpanan data menggunakan **MySQL** dengan konsep utama:

- Database disimpan dalam satu database bernama `bongus_db`.
- Primary Key menggunakan `INT AUTO_INCREMENT` untuk menghasilkan ID secara otomatis.
- Foreign Key digunakan untuk menghubungkan tabel yang saling berelasi.
- Relasi antartabel menggunakan aturan `ON UPDATE CASCADE` dan `ON DELETE RESTRICT`.
- Unique Constraint diterapkan pada username agar tidak terjadi duplikasi akun.
- Tipe data `DECIMAL(12,2)` digunakan untuk menyimpan nominal transaksi dan pembayaran.
- Tipe data `DATE` digunakan untuk menyimpan tanggal kasbon, pembayaran, dan jatuh tempo.
- Status pengajuan perpanjangan menggunakan `ENUM` dengan pilihan `Menunggu`, `Disetujui`, dan `Ditolak`.
- Perhitungan sisa hutang dilakukan berdasarkan jumlah kasbon dikurangi total pembayaran yang telah dilakukan.
