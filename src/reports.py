from datetime import date, datetime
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


def get_days_info(status: str, tanggal_jatuh_tempo) -> str:
    if status == "Lunas":
        return "-"
    due = tanggal_jatuh_tempo
    if isinstance(due, str):
        due = datetime.strptime(due, "%Y-%m-%d").date()
    elif isinstance(due, datetime):
        due = due.date()
    diff = (due - date.today()).days
    if diff < 0:
        return f"{-diff} day{'s' if diff != -1 else ''} late"
    if diff == 0:
        return "Due today"
    return f"{diff} day{'s' if diff != 1 else ''} left"


def show_debts_by_status(status_filter: str | None = None):
    title = status_filter.upper() if status_filter else "SEMUA"
    print(f"\n--- DEBT REPORT: {title} ---")
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT k.id_kasbon, p.nama_pelanggan, k.tanggal_kasbon,
                   k.jumlah_kasbon, COALESCE(SUM(pb.jumlah_pembayaran), 0) AS total_bayar,
                   (k.jumlah_kasbon - COALESCE(SUM(pb.jumlah_pembayaran), 0)) AS sisa_hutang,
                   k.tanggal_jatuh_tempo
            FROM kasbon k
            JOIN pelanggan p ON k.id_pelanggan = p.id_pelanggan
            LEFT JOIN pembayaran pb ON k.id_kasbon = pb.id_kasbon
            GROUP BY k.id_kasbon, p.nama_pelanggan, k.tanggal_kasbon,
                     k.jumlah_kasbon, k.tanggal_jatuh_tempo
            ORDER BY k.id_kasbon ASC
            """
        )
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        rows = [
            {**r, "status": check_debt_status(r["sisa_hutang"], r["tanggal_jatuh_tempo"])}
            for r in rows
        ]
        if status_filter:
            rows = [r for r in rows if r["status"] == status_filter]
        if not rows:
            print("Data tidak ditemukan.")
            return

        header = (
            f"{'ID':<4} | {'Customer':<15} | {'Debt Date':<12} | {'Total':<13} | "
            f"{'Paid':<13} | {'Remaining':<13} | {'Due Date':<12} | {'Days':<13} | {'Status'}"
        )
        line = "-" * (len(header) + 3)
        print(header)
        print(line)
        for r in rows:
            print(
                f"{r['id_kasbon']:<4} | {r['nama_pelanggan']:<15} | "
                f"{format_date_display(r['tanggal_kasbon']):<12} | "
                f"{format_rupiah(r['jumlah_kasbon']):<13} | {format_rupiah(r['total_bayar']):<13} | "
                f"{format_rupiah(r['sisa_hutang']):<13} | "
                f"{format_date_display(r['tanggal_jatuh_tempo']):<12} | "
                f"{get_days_info(r['status'], r['tanggal_jatuh_tempo']):<13} | {r['status']}"
            )

        total_debt = sum(Decimal(str(r["jumlah_kasbon"])) for r in rows)
        total_paid = sum(Decimal(str(r["total_bayar"])) for r in rows)
        total_remaining = sum(Decimal(str(r["sisa_hutang"])) for r in rows)
        print(line)
        print(
            f"{'':<4} | {f'TOTAL ({len(rows)})':<15} | {'':<12} | "
            f"{format_rupiah(total_debt):<13} | {format_rupiah(total_paid):<13} | "
            f"{format_rupiah(total_remaining):<13} |"
        )
    except Error:
        print("[ERROR] Data file could not be accessed.")


def generate_report():
    print("\n========================================")
    print("             DEBT REPORTS")
    print("========================================")

    statuses = {"1": "Lunas", "2": "Belum Lunas", "3": "Terlambat"}

    print("\nSelect which debts to display by status:")
    print("----------------------------------------")
    print("1. Lunas")
    print("2. Belum Lunas")
    print("3. Terlambat")
    print("4. Semua")
    print("0. Back")
    print("----------------------------------------")
    choice = input("Select Filter: ").strip()

    if choice == "0":
        return
    if choice == "4":
        show_debts_by_status()
        return
    if choice in statuses:
        show_debts_by_status(statuses[choice])
        return
    print("[ERROR] Menu selection is not valid.")