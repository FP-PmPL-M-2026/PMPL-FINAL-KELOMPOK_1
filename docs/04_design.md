# Design: BONGUS (Bagus Jaya Cash Management System)



## 1. Design Overview & Strategy



### 1.1 Purpose

Dokumen ini menjabarkan rancangan teknis (blueprint) sistem BONGUS (Bagus Jaya Cash Management System) sebagai hasil translasi dari daftar kebutuhan (Requirements) dan spesifikasi Use Case menjadi rancangan yang siap diimplementasikan ke dalam kode program. Setiap keputusan desain pada dokumen ini ditelusuri kembali ke Functional Requirements (FR) dan Non-Functional Requirements (NFR).



### 1.2 Software Design Strategy: Structured Design

Sistem dikembangkan menggunakan pendekatan Structured (Function-Oriented) Design, di mana blok penyusun utama sistem adalah fungsi-fungsi terpisah yang masing-masing menjalankan satu tugas spesifik dan saling meneruskan data secara berurutan.



Pemilihan strategi ini didasarkan pada pertimbangan:

1. Karakteristik Proses: Alur transaksi kasbon, pencatatan cicilan, pengecekan jatuh tempo, dan pengajuan perpanjangan berjalan secara sekuensial (step-by-step) melalui antarmuka terminal (CLI).

2. Struktur Data Stabil: Data transaksi disimpan secara terstruktur di dalam tabel relasional MySQL sehingga pemrosesan berbasis fungsi dan kueri SQL menjadi lebih ringkas dan mudah diuji.



### 1.3 Core Design Principles

Rancangan arsitektur dan modul menerapkan empat prinsip utama rekayasa perangkat lunak:

- Modularity: Sistem dipecah ke dalam modul-modul independen (login.py, customers.py, debts.py, payments.py, extensions.py, reports.py, database.py) sehingga setiap bagian dapat dibangun dan diuji secara terpisah.

- Abstraction: Detail koneksi SQL, hashing password, dan format tampilan disembunyikan di dalam modul database.py, sehingga modul fitur cukup memanggil fungsi koneksi tanpa menangani konfigurasi level rendah.

- Low Coupling: Ketergantungan antar-modul fitur diminimalkan; setiap modul berinteraksi langsung dengan database MySQL melalui antarmuka koneksi standar tanpa saling mengubah state internal modul lain.

- High Cohesion: Setiap modul hanya mengelompokkan fungsi-fungsi yang berkaitan erat dengan satu domain tugas (misalnya payments.py hanya menangani pencatatan dan riwayat pembayaran).



---



## 2. Architectural Design (High-Level Design)



### 2.1 System Architecture & Technology Stack

BONGUS menggunakan arsitektur 2-Tier Desktop/CLI Application yang memisahkan lapisan aplikasi (Application Logic & CLI) dengan lapisan penyimpanan data (Database Server):

- Bahasa Pemrograman: Python 

- Antarmuka Pengguna: Command Line Interface (CLI) berbasis teks interaktif

- Database Management System (DBMS): MySQL (bongus_db)

- Database Driver: mysql-connector-python

- Access Control: Role-Based Access Control (RBAC) untuk peran Admin (Pemilik Toko) dan Pelanggan (Customer)



### 2.2 Repository & Module Structure

PMPL-FINAL-KELOMPOK_1/

├── README.md

├── docs/

│   └── 04_design.md

└── src/

    ├── __init__.py

    ├── requirements.txt

    ├── schema.sql

    ├── database.py

    ├── login.py

    ├── customers.py

    ├── debts.py

    ├── payments.py

    ├── extensions.py

    ├── reports.py

    └── main.py



### 2.3 Component Relationship Diagram

                        [ main.py ]

             (Entry Point, Routing, & Role Menus)

                             |

        +--------------------+--------------------+

        |                                         |

   [ login.py ]                           [ Feature Modules ]

 (Autentikasi RBAC)           +------+------+------+------+------+

        |                     |      |      |      |      |      |

        |                 customers debts payments ext. reports  |

        |                     |      |      |      |      |      |

        +---------------------+------+------+------+------+------+

                                     |

                              [ database.py ]

                   (Koneksi MySQL, Init Schema, Helpers)

                                     |

                                     v

                           [ MySQL: bongus_db ]

            (users, pelanggan, kasbon, pembayaran, pengajuan_perpanjangan)



---



## 3. Data Design (Detailed Database Schema)



### 3.1 Database Overview & Relationships

Penyimpanan data menggunakan database MySQL bernama bongus_db dengan lima tabel relasional sesuai rancangan ERD:

1. users - pelanggan (One-to-One / 1:1): Satu akun pengguna dengan peran Pelanggan terhubung ke tepat satu profil pelanggan.

2. pelanggan - kasbon (One-to-Many / 1:N): Satu pelanggan dapat memiliki banyak transaksi kasbon.

3. kasbon - pembayaran (One-to-Many / 1:N): Satu transaksi kasbon dapat dibayar secara bertahap melalui beberapa transaksi pembayaran cicilan.

4. kasbon - pengajuan_perpanjangan (One-to-Many / 1:N): Satu transaksi kasbon dapat memiliki beberapa riwayat pengajuan perpanjangan jatuh tempo.



### 3.2 Detailed Table Specifications



#### A. Tabel users

Menyimpan kredensial dan hak akses seluruh pengguna sistem.

- id_user: INT | PRIMARY KEY, AUTO_INCREMENT | ID unik pengguna

- username: VARCHAR(50) | NOT NULL, UNIQUE | Username untuk login

- password: VARCHAR(64) | NOT NULL | Password terenkripsi (SHA-256)

- role: ENUM('Admin', 'Pelanggan') | NOT NULL | Hak akses pengguna



#### B. Tabel pelanggan

Menyimpan biodata pelanggan yang memiliki akses kasbon.

- id_pelanggan: INT | PRIMARY KEY, AUTO_INCREMENT | ID unik pelanggan

- id_user: INT | NOT NULL, UNIQUE, FOREIGN KEY | Referensi ke users(id_user)

- nama_pelanggan: VARCHAR(100) | NOT NULL | Nama lengkap pelanggan

- nomor_hp: VARCHAR(20) | NOT NULL | Nomor telepon aktif pelanggan

- alamat: TEXT | NOT NULL | Alamat tempat tinggal pelanggan



#### C. Tabel kasbon

Menyimpan catatan transaksi hutang/kasbon pelanggan.

- id_kasbon: INT | PRIMARY KEY, AUTO_INCREMENT | ID unik transaksi kasbon

- id_pelanggan: INT | NOT NULL, FOREIGN KEY | Referensi ke pelanggan(id_pelanggan)

- tanggal_kasbon: DATE | NOT NULL | Tanggal pencatatan kasbon

- jumlah_kasbon: DECIMAL(12,2) | NOT NULL | Nominal awal kasbon (Rupiah)

- tanggal_jatuh_tempo: DATE | NOT NULL | Batas tanggal pelunasan kasbon



#### D. Tabel pembayaran

Menyimpan catatan pembayaran cicilan maupun pelunasan kasbon.

- id_pembayaran: INT | PRIMARY KEY, AUTO_INCREMENT | ID unik transaksi pembayaran

- id_kasbon: INT | NOT NULL, FOREIGN KEY | Referensi ke kasbon(id_kasbon)

- tanggal_pembayaran: DATE | NOT NULL | Tanggal pembayaran dilakukan

- jumlah_pembayaran: DECIMAL(12,2) | NOT NULL | Nominal uang yang dibayarkan



#### E. Tabel pengajuan_perpanjangan

Menyimpan permohonan perpanjangan tanggal jatuh tempo dari pelanggan.

- id_pengajuan: INT | PRIMARY KEY, AUTO_INCREMENT | ID unik pengajuan

- id_kasbon: INT | NOT NULL, FOREIGN KEY | Referensi ke kasbon(id_kasbon)

- tanggal_pengajuan: DATE | NOT NULL | Tanggal permohonan diajukan

- tanggal_perpanjangan: DATE | NOT NULL | Tanggal jatuh tempo baru yang diminta

- alasan: TEXT | NOT NULL | Alasan pengajuan perpanjangan

- status_pengajuan: ENUM('Menunggu', 'Disetujui', 'Ditolak') | NOT NULL, DEFAULT 'Menunggu' | Status persetujuan Admin



### 3.3 Data Integrity & Derived Calculation Rules

1. Referential Integrity: Seluruh Foreign Key menerapkan aturan ON UPDATE CASCADE dan ON DELETE RESTRICT untuk mencegah penghapusan data induk yang masih memiliki riwayat transaksi terkait.

2. Perhitungan Sisa Hutang (Derived Attribute):

   Sisa Hutang = jumlah_kasbon - SUM(jumlah_pembayaran)

3. Penentuan Status Hutang (Derived Status):

   - Lunas: Sisa Hutang <= 0

   - Terlambat: Sisa Hutang > 0 dan Tanggal Hari Ini > tanggal_jatuh_tempo

   - Belum Lunas: Sisa Hutang > 0 dan Tanggal Hari Ini <= tanggal_jatuh_tempo



---



## 4. Interface Design (CLI Screens & Navigation)



### 4.1 Navigation & Interaction Standards

- Seluruh navigasi menggunakan input angka berbasis menu (1, 2, 3, ...).

- Angka 0 digunakan secara konsisten untuk kembali ke menu sebelumnya (Back), keluar akun (Logout), atau keluar aplikasi (Exit).

- Format input tanggal wajib menggunakan standar ISO YYYY-MM-DD (contoh: 2026-12-20) dan ditampilkan kepada pengguna dalam format DD-MM-YYYY dengan nominal mata uang RpX.XXX.



### 4.2 Screen Layouts



#### 4.2.1 Main Menu

========================================

       BONGUS - BAGUS JAYA

       CASH MANAGEMENT SYSTEM

========================================



1. Login

0. Exit



========================================

Select Menu:



#### 4.2.2 Login Interface

========================================

                 LOGIN

========================================

[1] Login

[0] Back

----------------------------------------

Select Menu:

Username :

Password :



#### 4.2.3 Admin Dashboard Interface

========================================

             ADMIN DASHBOARD

========================================



Total Customers       : 25

Total Receivables     : Rp5.000.000

Unpaid Debts          : 15

Overdue Customers     : 3



----------------------------------------

1. Manage Customers

2. Manage Debts

3. Manage Payments

4. Manage Due Dates

5. Manage Extensions

6. Transaction History

7. Debt Reports

0. Logout



Select Menu:



#### 4.2.4 Customer Dashboard Interface

========================================

           CUSTOMER DASHBOARD

========================================



Welcome, Andi!



Total Debt       : Rp500.000

Paid Amount      : Rp100.000

Remaining Debt   : Rp400.000

Due Date         : 20-12-2026

Debt Status      : Belum Lunas



----------------------------------------

1. View My Debt

2. View Due Date

3. View Transaction History

4. Request Due Date Extension

5. View Extension Status

0. Logout



Select Menu:



### 4.3 Standardized Feedback Messages

Error Messages:

[ERROR] Username or password is incorrect.

[ERROR] Menu selection is not valid.

[ERROR] Customer not found.

[ERROR] Debt record not found.

[ERROR] Payment amount must be greater than zero.

[ERROR] Payment amount exceeds remaining debt.

[ERROR] Customer has overdue debt.

[ERROR] Extension request not found.

[ERROR] Data file could not be accessed.



Success Messages:

[SUCCESS] Login successful.

[SUCCESS] Customer added successfully.

[SUCCESS] Customer updated successfully.

[SUCCESS] Customer deleted successfully.

[SUCCESS] Debt recorded successfully.

[SUCCESS] Payment recorded successfully.

[SUCCESS] Extension request submitted.

[SUCCESS] Extension request approved.

[SUCCESS] Extension request rejected.



---



## 5. Component Design (Detailed Module & Function Structure)



Setiap modul bertanggung jawab atas sekumpulan fungsi spesifik yang terhubung langsung ke kebutuhan fungsional sistem:



1. database.py

   - get_connection() : Membuka koneksi ke server MySQL bongus_db (NFR-04, NFR-07)

   - init_database() : Membuat database, 5 tabel relasional, dan akun default admin (NFR-04)

   - hash_password() : Mengenkripsi password menggunakan SHA-256 (NFR-02)

   - validate_date() / format_rupiah() : Validasi input tanggal dan pemformatan mata uang (NFR-03, NFR-04)



2. login.py

   - login() : Memvalidasi kredensial pengguna dan mengembalikan sesi + role (FR-01)

   - logout() : Mengakhiri sesi pengguna aktif (FR-01)



3. customers.py

   - manage_customers() : Menu CRUD (add, view, update, delete) data pelanggan & akun (FR-02)



4. debts.py

   - add_debt() : Mencatat kasbon baru ke tabel kasbon (FR-04)

   - check_debt_limit() : Memblokir kasbon baru jika pelanggan memiliki hutang Terlambat (FR-12)

   - set_due_date() : Mengubah tanggal_jatuh_tempo pada transaksi kasbon (FR-07)

   - check_debt_status() / view_due_date() : Menghitung status (Lunas/Belum Lunas/Terlambat) & menampilkan jatuh tempo (FR-08, FR-11)



5. payments.py

   - add_payment() : Mencatat pembayaran ke pembayaran dengan validasi sisa hutang (FR-05)

   - calculate_remaining_debt() : Menghitung selisih jumlah_kasbon dengan total jumlah_pembayaran (FR-06)



6. extensions.py

   - request_extension() : Pelanggan mengajukan perpanjangan tempo (status_pengajuan = 'Menunggu') (FR-09)

   - manage_extension() : Admin menyetujui (memperbarui tanggal_jatuh_tempo) atau menolak pengajuan (FR-10)



7. reports.py

   - show_dashboard() : Menampilkan ringkasan metrik pada Admin & Customer Dashboard (FR-03)

   - show_history() : Menampilkan riwayat kasbon dan pembayaran (JOIN antar-tabel) (FR-13)

   - generate_report() : Menyusun rekapitulasi piutang seluruh pelanggan (FR-14)



8. main.py

   - main_menu(), admin_menu(), customer_menu() : Mengatur alur utama aplikasi dan pembatasan menu berbasis role (FR-01, NFR-02)



---



## 6. Interaction & Flow Verification (Basic & Alternative Flows)



### 6.1 Basic Flow

1. Aplikasi dijalankan (python src/main.py), memanggil init_database() untuk memastikan database dan tabel siap.

2. Pengguna masuk melalui login(); sistem memverifikasi username dan password (SHA-256) pada tabel users.

3. main.py mengarahkan pengguna ke admin_menu() jika role == 'Admin' atau customer_menu() jika role == 'Pelanggan'.

4. Setiap aksi transaksi mengeksekusi kueri SQL terparameterisasi (%s) dan melakukan commit() ke MySQL.



### 6.2 Alternative Flows

- AF-01 Login Gagal: Jika kueri SELECT tidak menemukan kecocokan username dan password, login() menampilkan [ERROR] Username or password is incorrect. dan mengembalikan pengguna ke menu login.

- AF-02 Kasbon Baru Ditolak (Hutang Terlambat): Sebelum INSERT INTO kasbon, check_debt_limit() memeriksa seluruh kasbon milik pelanggan tersebut. Jika ditemukan kasbon dengan Sisa Hutang > 0 dan tanggal_jatuh_tempo < CURDATE(), transaksi dibatalkan dengan pesan [ERROR] Customer has overdue debt.

- AF-03 Pembayaran Melebihi Sisa Hutang: Pada add_payment(), sistem menghitung sisa hutang melalui calculate_remaining_debt(). Jika jumlah_pembayaran <= 0 atau jumlah_pembayaran > sisa_hutang, transaksi ditolak sebelum perintah INSERT dijalankan.

- AF-04 Pengajuan Perpanjangan Disetujui: Saat Admin memilih menyetujui pada manage_extension(), sistem menjalankan transaksi SQL untuk mengubah status_pengajuan = 'Disetujui' pada tabel pengajuan_perpanjangan sekaligus memperbarui tanggal_jatuh_tempo pada tabel kasbon.

- AF-05 Pengajuan Perpanjangan Ditolak: Saat Admin menolak pengajuan, status_pengajuan diubah menjadi 'Ditolak' dan tanggal_jatuh_tempo pada tabel kasbon tetap tidak berubah.

- AF-06 Penghapusan Pelanggan Ditolak: Jika Admin mencoba menghapus pelanggan yang masih memiliki sisa hutang atau riwayat transaksi terikat (ON DELETE RESTRICT), database menolak penghapusan dan sistem menampilkan pesan peringatan.



---



## 7. Requirements Traceability Matrix



- FR-01 (Authentication) -> Tabel users + Login Interface + login.py (login(), logout())

- FR-02 (Customer Management) -> Tabel users & pelanggan + Menu Manage Customers + customers.py

- FR-03 (Dashboard Summary) -> Kueri agregasi kasbon & pembayaran + Admin/Customer Dashboard + reports.py

- FR-04 (Record Debt) -> Tabel kasbon + Menu Add Debt + debts.py (add_debt())

- FR-05 (Record Payment) -> Tabel pembayaran + Menu Record Payment + payments.py (add_payment())

- FR-06 (Remaining Debt Calculation) -> Relasi kasbon-pembayaran + payments.py (calculate_remaining_debt())

- FR-07 (Set Due Date) -> Kolom tanggal_jatuh_tempo + Menu Manage Due Dates + debts.py (set_due_date())

- FR-08 (View Due Date) -> Customer Dashboard & View Due Date + debts.py (view_due_date())

- FR-09 (Request Extension) -> Tabel pengajuan_perpanjangan + Menu Request Extension + extensions.py

- FR-10 (Manage Extension) -> Update pengajuan_perpanjangan & kasbon + extensions.py (manage_extension())

- FR-11 (Check Debt Status) -> Logika Lunas/Belum Lunas/Terlambat + debts.py (check_debt_status())

- FR-12 (Debt Limit Validation) -> Validasi keterlambatan sebelum INSERT + debts.py (check_debt_limit())

- FR-13 (Transaction History) -> Kueri JOIN kasbon & pembayaran + reports.py (show_history())

- FR-14 (Debt Report) -> Rekapitulasi piutang per pelanggan + reports.py (generate_report())

- NFR-01 (Performance) -> Kueri SQL terindeks (PRIMARY KEY, FOREIGN KEY) langsung ke MySQL

- NFR-02 (Security) -> Hashing SHA-256 pada users.password dan pembatasan menu berbasis role

- NFR-03 (Usability) -> Navigasi angka konsisten (0 untuk kembali) dan format pesan standar

- NFR-04 (Reliability) -> Validasi input, transaksi commit()/rollback(), dan ON DELETE RESTRICT

- NFR-05 (Scalability) -> Pemisahan skema relasional normalisasi 5 tabel di MySQL

- NFR-06 (Maintainability) -> Pemisahan kode menjadi 8 modul terstruktur dengan kohesi tinggi

- NFR-07 (Portability) -> Implementasi berbasis Python 3 standar dan MySQL lintas sistem operasi
