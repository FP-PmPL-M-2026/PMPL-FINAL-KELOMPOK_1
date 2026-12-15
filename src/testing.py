import io
import re
import unittest
from contextlib import redirect_stdout
from datetime import date, timedelta
from decimal import Decimal
from unittest.mock import patch

import database

TEST_DB = "bongus_test"
database.DB_CONFIG["database"] = TEST_DB

from customers import add_customer, delete_customer
from debts import add_debt, check_debt_status, set_due_date, view_debts
from extensions import process_extension, request_extension
from login import login
from payments import add_payment
from reports import (
    generate_report,
    show_admin_dashboard_summary,
    show_customer_dashboard_summary,
    show_history,
)


# helper

def run(func, *inputs):
    """Jalankan func() dengan input() diisi `inputs`. Kembalikan (hasil, output)."""
    buf = io.StringIO()
    with patch("builtins.input", side_effect=list(inputs)), redirect_stdout(buf):
        result = func()
    return result, buf.getvalue()


def day(n):
    return date.today() + timedelta(days=n)


def iso(n):
    return day(n).strftime("%Y-%m-%d")


def query(sql, params=()):
    conn = database.get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute(sql, params)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


def execute(sql, params=()):
    conn = database.get_connection()
    cur = conn.cursor()
    cur.execute(sql, params)
    conn.commit()
    cur.close()
    conn.close()


def cid(username):
    return query(
        "SELECT p.id_pelanggan AS id FROM pelanggan p "
        "JOIN users u ON p.id_user = u.id_user WHERE u.username = %s",
        (username,),
    )[0]["id"]


def debt(id_kasbon):
    """Kembalikan (sisa, jatuh_tempo, status) untuk satu kasbon."""
    r = query(
        """
        SELECT (k.jumlah_kasbon - COALESCE(SUM(pb.jumlah_pembayaran), 0)) AS sisa,
               k.tanggal_jatuh_tempo AS due
        FROM kasbon k
        LEFT JOIN pembayaran pb ON k.id_kasbon = pb.id_kasbon
        WHERE k.id_kasbon = %s
        GROUP BY k.id_kasbon, k.jumlah_kasbon, k.tanggal_jatuh_tempo
        """,
        (id_kasbon,),
    )[0]
    return Decimal(str(r["sisa"])), r["due"], check_debt_status(r["sisa"], r["due"])


def count(table, where="1=1", params=()):
    return query(f"SELECT COUNT(*) AS n FROM {table} WHERE {where}", params)[0]["n"]


def request_id(id_kasbon):
    return query(
        "SELECT id_pengajuan AS id FROM pengajuan_perpanjangan "
        "WHERE id_kasbon = %s ORDER BY id_pengajuan DESC LIMIT 1",
        (id_kasbon,),
    )[0]["id"]


def drop_test_db():
    conn = database.get_connection(use_db=False)
    cur = conn.cursor()
    cur.execute(f"DROP DATABASE IF EXISTS {TEST_DB}")
    cur.close()
    conn.close()


# test

class BongusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assert database.DB_CONFIG["database"] == TEST_DB
        drop_test_db()
        database.init_database()
        assert count("users", "username = 'admin'") == 1, "init_database gagal"
        # Pelanggan awal (Andi ditambah lewat T04)
        for nama, user in (
            ("Budi Santoso", "budi"),
            ("Citra Lestari", "citra"),
            ("Dewi Anggraini", "dewi"),
        ):
            _, out = run(add_customer, nama, "0811111111", "Jl. Test", user, user + "123")
            assert "[SUCCESS]" in out, out

    @classmethod
    def tearDownClass(cls):
        drop_test_db()

    def assert_debt(self, id_kasbon, sisa, status):
        got_sisa, _, got_status = debt(id_kasbon)
        self.assertEqual(got_sisa, Decimal(sisa))
        self.assertEqual(got_status, status)

    def assert_due(self, id_kasbon, expected_day):
        self.assertEqual(debt(id_kasbon)[1], expected_day)

    # Login

    def test_T01_login_admin(self):
        """Login admin/admin123 masuk sebagai Admin"""
        user, out = run(login, "1", "admin", "admin123")
        self.assertIn("[SUCCESS] Login successful.", out)
        self.assertEqual(user["role"], "Admin")

    def test_T02_login_password_salah(self):
        """Login admin/salah ditolak"""
        user, out = run(login, "1", "admin", "salah")
        self.assertIsNone(user)
        self.assertIn("[ERROR] Username or password is incorrect.", out)

    def test_T03_login_field_kosong(self):
        """Username kosong dan password kosong ditolak"""
        for username, password in (("", "admin123"), ("admin", "")):
            with self.subTest(username=username, password=password):
                user, out = run(login, "1", username, password)
                self.assertIsNone(user)
                self.assertIn("[ERROR] Field cannot be blank.", out)

    # Pelanggan dan kasbon

    def test_T04_tambah_pelanggan_andi(self):
        """Tambah Andi, lalu Andi bisa login"""
        _, out = run(add_customer, "Andi Pratama", "082123456789", "Jl. Mawar 1", "andi", "andi123")
        self.assertIn("[SUCCESS] Customer added successfully.", out)
        user, _ = run(login, "1", "andi", "andi123")
        self.assertEqual(user["role"], "Pelanggan")

    def test_T05_kasbon_andi_400000(self):
        """Kasbon Andi 400000 H+14 menjadi ID 1, Belum Lunas"""
        _, out = run(add_debt, str(cid("andi")), "400000", iso(14))
        self.assertIn("[SUCCESS] Debt recorded successfully.", out)
        self.assert_debt(1, "400000", "Belum Lunas")

    def test_T06_kasbon_budi_terlambat(self):
        """Kasbon Budi 300000 H-5 menjadi ID 2, Terlambat"""
        _, out = run(add_debt, str(cid("budi")), "300000", iso(-5))
        self.assertIn("[SUCCESS] Debt recorded successfully.", out)
        self.assert_debt(2, "300000", "Terlambat")

    def test_T07_hapus_pelanggan_masih_berhutang(self):
        """Hapus Andi yang masih berhutang ditolak"""
        _, out = run(delete_customer, str(cid("andi")))
        self.assertIn("[ERROR] Customer still has unpaid debt and cannot be deleted.", out)
        self.assertEqual(count("users", "username = 'andi'"), 1)

    def test_T08_dashboard_admin(self):
        """Dashboard: 4 pelanggan, Rp700.000, 2 belum lunas, 1 terlambat"""
        _, out = run(show_admin_dashboard_summary)
        self.assertRegex(out, r"Total Customers\s*:\s*4")
        self.assertRegex(out, r"Total Receivables\s*:\s*Rp700\.000")
        self.assertRegex(out, r"Unpaid Debts\s*:\s*2")
        self.assertRegex(out, r"Overdue Customers\s*:\s*1")

    def test_T09_kasbon_andi_200000(self):
        """Kasbon Andi 200000 H+14 menjadi ID 3"""
        _, out = run(add_debt, str(cid("andi")), "200000", iso(14))
        self.assertIn("[SUCCESS] Debt recorded successfully.", out)
        self.assert_debt(3, "200000", "Belum Lunas")

    def test_T10_kasbon_nominal_tidak_valid(self):
        """Nominal abc, 0 dan -5000 ditolak"""
        cases = (
            ("abc", "[ERROR] Invalid debt amount."),
            ("0", "[ERROR] Debt amount must be greater than zero."),
            ("-5000", "[ERROR] Debt amount must be greater than zero."),
        )
        for amount, message in cases:
            with self.subTest(amount=amount):
                _, out = run(add_debt, str(cid("andi")), amount, iso(14))
                self.assertIn(message, out)
        self.assertEqual(count("kasbon"), 3)

    def test_T11_kasbon_budi_ditolak_hutang_terlambat(self):
        """Budi punya hutang terlambat, kasbon baru ditolak"""
        _, out = run(add_debt, str(cid("budi")), "100000", iso(14))
        self.assertIn("[ERROR] Customer has overdue debt.", out)
        self.assertEqual(count("kasbon"), 3)

    # Pembayaran

    def test_T12_bayar_sebagian(self):
        """Bayar ID 1 sebesar 100000, sisa 300000"""
        _, out = run(add_payment, "1", "100000")
        self.assertIn("[SUCCESS] Payment recorded successfully.", out)
        self.assert_debt(1, "300000", "Belum Lunas")

    def test_T13_kasbon_citra_lalu_lunas(self):
        """Kasbon Citra 400000 (ID 4) lalu dibayar penuh, Lunas"""
        _, out = run(add_debt, str(cid("citra")), "400000", iso(14))
        self.assertIn("[SUCCESS] Debt recorded successfully.", out)
        _, out = run(add_payment, "4", "400000")
        self.assertIn("[SUCCESS] Payment recorded successfully.", out)
        self.assert_debt(4, "0", "Lunas")

    def test_T14_kasbon_citra_kedua(self):
        """Kasbon Citra 400000 H+14 menjadi ID 5"""
        _, out = run(add_debt, str(cid("citra")), "400000", iso(14))
        self.assertIn("[SUCCESS] Debt recorded successfully.", out)
        self.assert_debt(5, "400000", "Belum Lunas")

    def test_T15_bayar_melebihi_sisa(self):
        """Bayar ID 5 sebesar 400001 ditolak"""
        _, out = run(add_payment, "5", "400001")
        self.assertIn("[ERROR] Payment amount exceeds remaining debt.", out)
        self.assert_debt(5, "400000", "Belum Lunas")

    def test_T16_bayar_kasbon_lunas(self):
        """Bayar ID 4 yang sudah lunas ditolak"""
        _, out = run(add_payment, "4", "1000")
        self.assertIn("[ERROR] This debt is already paid off.", out)
        self.assertEqual(count("pembayaran", "id_kasbon = 4"), 1)

    # Jatuh tempo

    def test_T17_jatuh_tempo_masa_lalu(self):
        """Ubah jatuh tempo ID 5 ke H-1 ditolak"""
        _, out = run(set_due_date, "5", iso(-1))
        self.assertIn("[ERROR] Due date cannot be before today.", out)
        self.assert_due(5, day(14))

    def test_T18_jatuh_tempo_kasbon_lunas(self):
        """Ubah jatuh tempo ID 4 (lunas) ditolak"""
        _, out = run(set_due_date, "4", iso(30))
        self.assertIn("[ERROR] This debt is already paid off.", out)
        self.assert_due(4, day(14))

    # Dashboard pelanggan

    def test_T19_dashboard_pelanggan(self):
        """Andi: Rp500.000 Belum Lunas. Budi: Rp300.000 Terlambat"""
        _, out = run(lambda: show_customer_dashboard_summary(cid("andi"), "Andi Pratama"))
        self.assertRegex(out, r"Remaining Debt\s*:\s*Rp500\.000")
        self.assertRegex(out, r"Debt Status\s*:\s*Belum Lunas")
        _, out = run(lambda: show_customer_dashboard_summary(cid("budi"), "Budi Santoso"))
        self.assertRegex(out, r"Remaining Debt\s*:\s*Rp300\.000")
        self.assertRegex(out, r"Debt Status\s*:\s*Terlambat")

    # Perpanjangan

    def test_T20_andi_ajukan_perpanjangan(self):
        """Andi ajukan ID 1 ke H+16, status Menunggu"""
        _, out = run(lambda: request_extension(cid("andi")), "1", iso(16), "Belum menerima gaji")
        self.assertIn("[SUCCESS] Extension request submitted.", out)
        row = query("SELECT status_pengajuan AS s FROM pengajuan_perpanjangan WHERE id_kasbon = 1")
        self.assertEqual([r["s"] for r in row], ["Menunggu"])

    def test_T21_perpanjangan_tidak_valid(self):
        """Alasan kosong, tanggal H+14 dan H+10 ditolak"""
        cases = (
            ((iso(20), ""), "[ERROR] Reason is required."),
            ((iso(14), "Alasan"), "[ERROR] Requested due date must be after current due date."),
            ((iso(10), "Alasan"), "[ERROR] Requested due date must be after current due date."),
        )
        for (date_input, reason), message in cases:
            with self.subTest(date=date_input, reason=reason):
                _, out = run(lambda: request_extension(cid("andi")), "3", date_input, reason)
                self.assertIn(message, out)
        self.assertEqual(count("pengajuan_perpanjangan", "id_kasbon = 3"), 0)

    def test_T22_perpanjangan_ganda_ditolak(self):
        """Ajukan lagi ID 1 saat masih Menunggu ditolak"""
        _, out = run(lambda: request_extension(cid("andi")), "1", iso(18), "Ajukan lagi")
        self.assertIn("[ERROR] A previous extension request is still pending.", out)
        self.assertEqual(count("pengajuan_perpanjangan", "id_kasbon = 1"), 1)

    def test_T23_budi_ajukan_perpanjangan(self):
        """Budi ajukan ID 2 ke H+10, status Menunggu"""
        _, out = run(lambda: request_extension(cid("budi")), "2", iso(10), "Menunggu gaji")
        self.assertIn("[SUCCESS] Extension request submitted.", out)
        self.assertEqual(count("pengajuan_perpanjangan", "id_kasbon = 2 AND status_pengajuan = 'Menunggu'"), 1)

    def test_T24_admin_setujui_budi(self):
        """Setujui pengajuan Budi: jatuh tempo H+10, Belum Lunas"""
        _, out = run(lambda: process_extension(True), str(request_id(2)))
        self.assertIn("[SUCCESS] Extension request approved.", out)
        self.assert_due(2, day(10))
        self.assert_debt(2, "300000", "Belum Lunas")

    def test_T25_admin_tolak_andi(self):
        """Tolak pengajuan Andi: jatuh tempo tetap H+14"""
        _, out = run(lambda: process_extension(False), str(request_id(1)))
        self.assertIn("[SUCCESS] Extension request rejected.", out)
        self.assert_due(1, day(14))

    def test_T26_setujui_ulang(self):
        """Setujui pengajuan yang sudah diproses ditolak"""
        _, out = run(lambda: process_extension(True), str(request_id(2)))
        self.assertIn("[ERROR] Request already processed (Disetujui).", out)

    # Riwayat

    def test_T27_riwayat_andi(self):
        """Riwayat Andi: 2 KASBON, 1 PEMBAYARAN, hanya milik Andi"""
        _, out = run(lambda: show_history(id_pelanggan=cid("andi")))
        self.assertEqual(out.count("KASBON"), 2)
        self.assertEqual(out.count("PEMBAYARAN"), 1)
        self.assertNotIn("Budi Santoso", out)
        self.assertNotIn("Citra Lestari", out)

    def test_T28_riwayat_admin(self):
        """Riwayat admin: 5 KASBON, 2 PEMBAYARAN"""
        _, out = run(show_history)
        self.assertEqual(out.count("KASBON"), 5)
        self.assertEqual(out.count("PEMBAYARAN"), 2)

    # Laporan

    def test_T29_laporan_filter_terlambat(self):
        """Laporan filter Terlambat hanya menampilkan ID 5 (Citra)"""
        # Siapkan kondisi Run 1: ID 5 sudah lewat jatuh tempo (diubah lewat SQL,
        # karena set_due_date sekarang menolak tanggal lampau).
        execute("UPDATE kasbon SET tanggal_jatuh_tempo = %s WHERE id_kasbon = 5", (iso(-1),))
        _, out = run(generate_report, "3")
        self.assertIn("DEBT REPORT: TERLAMBAT", out)
        self.assertIn("Citra Lestari", out)
        self.assertNotIn("Andi Pratama", out)
        self.assertNotIn("Budi Santoso", out)
        self.assertIn("TOTAL (1)", out)

    def test_T29b_laporan_semua_ada_summary(self):
        """Laporan Semua punya baris Summary (tambahan)"""
        _, out = run(generate_report, "4")
        self.assertIn("DEBT REPORT: SEMUA", out)
        self.assertIn("TOTAL (5)", out)
        self.assertIn("Summary: Lunas 1 | Belum Lunas 3 | Terlambat 1", out)

    # Hapus pelanggan tanpa kasbon

    def test_T30_hapus_pelanggan_tanpa_kasbon(self):
        """Hapus Dewi (tanpa kasbon) berhasil dan tidak bisa login"""
        _, out = run(delete_customer, str(cid("dewi")))
        self.assertIn("[SUCCESS] Customer deleted successfully.", out)
        user, out = run(login, "1", "dewi", "dewi123")
        self.assertIsNone(user)
        self.assertIn("[ERROR] Username or password is incorrect.", out)

    # Tambahan di luar testing.md

    def test_T31_bayar_nan_tidak_crash(self):
        """Pembayaran NaN ditolak tanpa crash (tambahan)"""
        _, out = run(add_payment, "5", "NaN")
        self.assertIn("[ERROR] Invalid payment amount.", out)
        self.assert_debt(5, "400000", "Terlambat")

    def test_T32_view_debts_sama_dengan_laporan(self):
        """View Debts punya kolom Debt Date, Days dan baris TOTAL (tambahan)"""
        _, out = run(view_debts)
        self.assertIn("Debt Date", out)
        self.assertIn("Days", out)
        self.assertIn("TOTAL (5)", out)


if __name__ == "__main__":
    unittest.main(verbosity=2)