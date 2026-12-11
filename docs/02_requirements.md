# Requirements: BONGUS

BONGUS (Bagus Jaya Cash Management System) adalah aplikasi pengelolaan kasbon Toko Bagus Jaya berbasis Command Line Interface (CLI) yang dikembangkan menggunakan Python dan MySQL.

## Functional Requirements (FR)

| ID | Functional Requirement | Description |
|---|---|---|
| FR-01 | Login & Logout | Admin (pemilik toko) dan pelanggan dapat login dan logout, dengan akun pelanggan dibuat oleh Admin dan akun Admin awal dibuat saat instalasi. |
| FR-02 | Manajemen Pelanggan | Admin dapat menambah, melihat, mengubah, dan menghapus data pelanggan, kecuali menghapus pelanggan yang sudah memiliki catatan kasbon. |
| FR-03 | Dashboard | Sistem menampilkan jumlah pelanggan, total piutang, jumlah hutang belum lunas, dan jumlah pelanggan yang terlambat membayar. |
| FR-04 | Pencatatan Kasbon | Admin dapat mencatat kasbon pelanggan dengan nominal lebih dari nol beserta tanggal jatuh temponya. |
| FR-05 | Pembayaran Hutang | Admin dapat mencatat cicilan atau pelunasan dengan nominal lebih dari nol dan tidak melebihi sisa hutang. |
| FR-06 | Perhitungan Sisa Hutang | Sistem otomatis menghitung sisa hutang pelanggan setiap kali terjadi pembayaran. |
| FR-07 | Pengaturan Jatuh Tempo | Admin menentukan tanggal jatuh tempo saat kasbon dicatat, dan perubahan setelahnya hanya melalui persetujuan perpanjangan (FR-10). |
| FR-08 | Informasi Jatuh Tempo | Pelanggan dapat melihat nominal hutang, sisa hutang, dan tanggal jatuh tempo setiap kasbon melalui akunnya. |
| FR-09 | Pengajuan Perpanjangan | Pelanggan dapat mengajukan perpanjangan disertai alasan untuk kasbon yang tidak berstatus Lunas, dengan tanggal baru setelah jatuh tempo saat ini dan hanya satu pengajuan Menunggu Persetujuan per kasbon. |
| FR-10 | Persetujuan Perpanjangan | Admin dapat menyetujui pengajuan sehingga tanggal jatuh tempo otomatis diperbarui, atau menolaknya sehingga tanggal tidak berubah. |
| FR-11 | Status Hutang | Sistem otomatis menampilkan status Lunas jika sisa hutang nol, Terlambat jika sisa hutang lebih dari nol dan hari ini melewati jatuh tempo, selain itu Belum Lunas. |
| FR-12 | Pembatasan Kasbon | Sistem menolak kasbon baru bagi pelanggan yang memiliki hutang berstatus Terlambat (FR-11). |
| FR-13 | Riwayat Transaksi | Pelanggan dapat melihat riwayat kasbon dan pembayarannya sendiri, sedangkan Admin dapat melihat riwayat seluruh pelanggan. |
| FR-14 | Laporan Piutang | Admin dapat melihat laporan piutang berdasarkan pelanggan dan status pembayaran. |

## Non-Functional Requirements (NFR)

| ID | Category | Concerns | Requirement |
|---|---|---|---|
| NFR-01 | Performance | Speed, response time | Menu utama dan info hutang tampil maksimal 3 detik dalam kondisi normal. |
| NFR-02 | Security | Protection from misuse | Wajib login, akses per peran, password di-hash, query terparameter, dan hak akses database minimal. |
| NFR-03 | Usability | Ease of use | CLI sederhana dan konsisten, bisa dipakai tanpa panduan. |
| NFR-04 | Reliability | Stays up, no data loss | Data tersimpan benar, dengan transaksi MySQL untuk operasi multi-tabel dan foreign key antar tabel. |
| NFR-05 | Scalability | Handles growth | Minimal 100 akun pelanggan dan 500 transaksi. |
| NFR-06 | Maintainability | Easy to fix and change | Kode Python terstruktur dalam modul dan fungsi terpisah. |
| NFR-07 | Portability | Runs in many places | Berjalan di terminal OS yang mendukung Python 3 dan terhubung ke server MySQL. |