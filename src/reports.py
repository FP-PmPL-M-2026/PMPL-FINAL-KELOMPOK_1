from decimal import Decimal
from mysql.connector import Error
from database import get_connection, format_rupiah, format_date_display
from debts import check_debt_status


def show_admin_dashboard_summary():
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT COUNT(*) AS total FROM pelanggan")
        total_customers = cursor.fetchone()["total"]

        cursor.execute(
            """
            SELECT k.id_kasbon, k.id_pelanggan, k.tanggal_jatuh_tempo,
                   (k.jumlah_kasbon - COALESCE(SUM(pb.jumlah_pembayaran), 0)) AS sisa_hutang
            FROM kasbon k
            LEFT JOIN pembayaran pb ON k.id_kasbon = pb.id_kasbon
            GROUP BY k.id_kasbon, k.id_pelanggan, k.jumlah_kasbon, k.tanggal_jatuh_tempo
            """
        )
        debts = cursor.fetchall()
        cursor.close()
        conn.close()

        total_receivables = Decimal("0")
        unpaid_debts = 0
        overdue_customers = set()

        for d in debts:
            sisa = Decimal(str(d["sisa_hutang"]))
            if sisa > 0:
                total_receivables += sisa
                unpaid_debts += 1
                if check_debt_status(sisa, d["tanggal_jatuh_tempo"]) == "Terlambat":
                    overdue_customers.add(d["id_pelanggan"])

        print(f"Total Customers       : {total_customers}")
        print(f"Total Receivables     : {format_rupiah(total_receivables)}")
        print(f"Unpaid Debts          : {unpaid_debts}")
        print(f"Overdue Customers     : {len(overdue_customers)}")
    except Error:
        print("[ERROR] Data file could not be accessed.")


def show_customer_dashboard_summary(id_pelanggan: int, nama_pelanggan: str):
    print(f"Welcome, {nama_pelanggan}!\n")
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT k.id_kasbon, k.jumlah_kasbon,
                   COALESCE(SUM(pb.jumlah_pembayaran), 0) AS total_bayar,
                   (k.jumlah_kasbon - COALESCE(SUM(pb.jumlah_pembayaran), 0)) AS sisa_hutang,
                   k.tanggal_jatuh_tempo
            FROM kasbon k
            LEFT JOIN pembayaran pb ON k.id_kasbon = pb.id_kasbon
            WHERE k.id_pelanggan = %s
            GROUP BY k.id_kasbon, k.jumlah_kasbon, k.tanggal_jatuh_tempo
            ORDER BY k.id_kasbon ASC
            """,
            (id_pelanggan,),
        )
        debts = cursor.fetchall()
        cursor.close()
        conn.close()

        total_debt = sum(Decimal(str(d["jumlah_kasbon"])) for d in debts)
        paid_amount = sum(Decimal(str(d["total_bayar"])) for d in debts)
        remaining_debt = sum(Decimal(str(d["sisa_hutang"])) for d in debts)

        active_debts = [d for d in debts if Decimal(str(d["sisa_hutang"])) > 0]
        if not debts:
            due_display = "-"
            status_display = "Lunas"
        elif not active_debts:
            due_display = "-"
            status_display = "Lunas"
        else:
            nearest = min(active_debts, key=lambda x: x["tanggal_jatuh_tempo"])
            due_display = format_date_display(nearest["tanggal_jatuh_tempo"])
            has_overdue = any(
                check_debt_status(d["sisa_hutang"], d["tanggal_jatuh_tempo"]) == "Terlambat"
                for d in active_debts
            )
            status_display = "Terlambat" if has_overdue else "Belum Lunas"

        print(f"Total Debt       : {format_rupiah(total_debt)}")
        print(f"Paid Amount      : {format_rupiah(paid_amount)}")
        print(f"Remaining Debt   : {format_rupiah(remaining_debt)}")
        print(f"Due Date         : {due_display}")
        print(f"Debt Status      : {status_display}")
    except Error:
        print("[ERROR] Data file could not be accessed.")


def show_history(id_pelanggan: int | None = None):
    print("\n--- TRANSACTION HISTORY ---")
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        if id_pelanggan is None:
            cursor.execute(
                """
                SELECT 'KASBON' AS tipe, k.id_kasbon AS ref_id, p.nama_pelanggan,
                       k.jumlah_kasbon AS nominal, k.tanggal_kasbon AS tanggal
                FROM kasbon k
                JOIN pelanggan p ON k.id_pelanggan = p.id_pelanggan
                UNION ALL
                SELECT 'PEMBAYARAN' AS tipe, pb.id_pembayaran AS ref_id, p.nama_pelanggan,
                       pb.jumlah_pembayaran AS nominal, pb.tanggal_pembayaran AS tanggal
                FROM pembayaran pb
                JOIN kasbon k ON pb.id_kasbon = k.id_kasbon
                JOIN pelanggan p ON k.id_pelanggan = p.id_pelanggan
                ORDER BY tanggal ASC, ref_id ASC
                """
            )
        else:
            cursor.execute(
                """
                SELECT 'KASBON' AS tipe, k.id_kasbon AS ref_id, p.nama_pelanggan,
                       k.jumlah_kasbon AS nominal, k.tanggal_kasbon AS tanggal
                FROM kasbon k
                JOIN pelanggan p ON k.id_pelanggan = p.id_pelanggan
                WHERE k.id_pelanggan = %s
                UNION ALL
                SELECT 'PEMBAYARAN' AS tipe, pb.id_pembayaran AS ref_id, p.nama_pelanggan,
                       pb.jumlah_pembayaran AS nominal, pb.tanggal_pembayaran AS tanggal
                FROM pembayaran pb
                JOIN kasbon k ON pb.id_kasbon = k.id_kasbon
                JOIN pelanggan p ON k.id_pelanggan = p.id_pelanggan
                WHERE k.id_pelanggan = %s
                ORDER BY tanggal ASC, ref_id ASC
                """,
                (id_pelanggan, id_pelanggan),
            )

        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        if not rows:
            print("Belum ada riwayat transaksi.")
            return

        print(f"{'Date':<12} | {'Type':<12} | {'Customer':<18} | {'Amount'}")
        print("-" * 62)
        for r in rows:
            print(
                f"{format_date_display(r['tanggal']):<12} | {r['tipe']:<12} | "
                f"{r['nama_pelanggan']:<18} | {format_rupiah(r['nominal'])}"
            )
    except Error:
        print("[ERROR] Data file could not be accessed.")


def generate_report():
    print("\n========================================")
    print("             DEBT REPORTS")
    print("========================================")
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT p.id_pelanggan, p.nama_pelanggan, p.nomor_hp,
                   COALESCE(SUM(k.jumlah_kasbon), 0) AS total_kasbon,
                   COALESCE(SUM(pb_sum.total_bayar), 0) AS total_bayar,
                   (COALESCE(SUM(k.jumlah_kasbon), 0) - COALESCE(SUM(pb_sum.total_bayar), 0)) AS sisa_hutang
            FROM pelanggan p
            LEFT JOIN kasbon k ON p.id_pelanggan = k.id_pelanggan
            LEFT JOIN (
                SELECT id_kasbon, SUM(jumlah_pembayaran) AS total_bayar
                FROM pembayaran
                GROUP BY id_kasbon
            ) pb_sum ON k.id_kasbon = pb_sum.id_kasbon
            GROUP BY p.id_pelanggan, p.nama_pelanggan, p.nomor_hp
            ORDER BY sisa_hutang DESC, p.id_pelanggan ASC
            """
        )
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        if not rows:
            print("Belum ada data pelanggan untuk dilaporkan.")
            return

        print(
            f"{'ID':<4} | {'Customer':<18} | {'Total Debt':<14} | "
            f"{'Total Paid':<14} | {'Remaining Debt'}"
        )
        print("-" * 74)
        grand_total = Decimal("0")
        for r in rows:
            sisa = Decimal(str(r["sisa_hutang"]))
            grand_total += sisa
            print(
                f"{r['id_pelanggan']:<4} | {r['nama_pelanggan']:<18} | "
                f"{format_rupiah(r['total_kasbon']):<14} | "
                f"{format_rupiah(r['total_bayar']):<14} | "
                f"{format_rupiah(sisa)}"
            )
        print("-" * 74)
        print(f"Total Piutang Keseluruhan : {format_rupiah(grand_total)}")
    except Error:
        print("[ERROR] Data file could not be accessed.")
