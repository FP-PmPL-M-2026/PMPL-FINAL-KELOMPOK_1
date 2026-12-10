# BONGUS

## Functional Requirements (FR)

| ID | Functional Requirement | Description |
|---|---|---|
| FR-01 | Login & Logout | Pemilik toko dan pelanggan dapat masuk dan keluar dari akun masing-masing. |
| FR-02 | Manajemen Pelanggan | Pemilik toko dapat menambah, melihat, mengubah, dan menghapus data pelanggan. |
| FR-03 | Dashboard | Sistem menampilkan ringkasan total piutang, jumlah pelanggan, dan hutang yang belum lunas. |
| FR-04 | Pencatatan Kasbon | Pemilik toko dapat mencatat transaksi kasbon pelanggan. |
| FR-05 | Pembayaran Hutang | Pemilik toko dapat mencatat pembayaran cicilan maupun pelunasan hutang. |
| FR-06 | Perhitungan Sisa Hutang | Sistem menghitung sisa hutang pelanggan secara otomatis. |
| FR-07 | Pengaturan Jatuh Tempo | Pemilik toko dapat menentukan tanggal jatuh tempo pembayaran. |
| FR-08 | Informasi Jatuh Tempo | Pelanggan dapat melihat nominal hutang dan tanggal jatuh tempo melalui akun masing-masing. |
| FR-09 | Pengajuan Perpanjangan | Pelanggan dapat mengajukan perpanjangan tanggal jatuh tempo pembayaran disertai alasan. |
| FR-10 | Persetujuan Perpanjangan | Pemilik toko dapat menerima atau menolak pengajuan perpanjangan jatuh tempo. |
| FR-11 | Status Hutang | Sistem menampilkan status hutang berupa Belum Lunas, Lunas, dan Terlambat. |
| FR-12 | Pembatasan Kasbon | Sistem membatasi kasbon baru bagi pelanggan yang memiliki hutang melewati jatuh tempo. |
| FR-13 | Riwayat Transaksi | Pelanggan dan pemilik toko dapat melihat riwayat kasbon serta pembayaran. |
| FR-14 | Laporan Piutang | Pemilik toko dapat melihat laporan piutang berdasarkan pelanggan dan status pembayaran. |

## Non-Functional Requirements (NFR)

| ID | Category | Concerns | Requirement |
|---|---|---|---|
| NFR-01 | Performance | Speed, response time | Halaman utama dan informasi hutang dapat ditampilkan maksimal 3 detik dalam kondisi normal. |
| NFR-02 | Security | Protection from misuse | Sistem mewajibkan pengguna login dan membatasi akses berdasarkan peran pemilik toko dan pelanggan. |
| NFR-03 | Usability | Ease of use | Sistem memiliki antarmuka sederhana sehingga pemilik toko dan pelanggan dapat menggunakan fitur tanpa panduan khusus. |
| NFR-04 | Reliability | Stays up, no data loss | Data pelanggan, kasbon, pembayaran, dan pengajuan perpanjangan harus tersimpan dengan benar. |
| NFR-05 | Scalability | Handles growth | Sistem mampu mengelola minimal 100 akun pelanggan dan 500 transaksi. |
| NFR-06 | Maintainability | Easy to fix and change | Kode program disusun secara terstruktur agar mudah diperbaiki dan dikembangkan. |
| NFR-07 | Portability | Runs in many places | Aplikasi dapat diakses melalui Google Chrome pada perangkat desktop maupun smartphone. |