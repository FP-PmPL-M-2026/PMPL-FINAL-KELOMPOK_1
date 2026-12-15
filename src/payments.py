from datetime import date
from decimal import Decimal
from mysql.connector import Error
from database import get_connection, format_rupiah, format_date_display, pause
from debts import view_debts


def calculate_remaining_debt(id_kasbon: int) -> Decimal | None:
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT (k.jumlah_kasbon - COALESCE(SUM(pb.jumlah_pembayaran), 0)) AS sisa_hutang
        FROM kasbon k
        LEFT JOIN pembayaran pb ON k.id_kasbon = pb.id_kasbon
        WHERE k.id_kasbon = %s
        GROUP BY k.id_kasbon, k.jumlah_kasbon
        """,
        (id_kasbon,),
    )
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    if not row:
        return None
    return Decimal(str(row["sisa_hutang"]))


def add_payment():
    print("\n--- RECORD PAYMENT ---")
    view_debts()
    try:
        id_kasbon = int(input("\nEnter Debt ID            : ").strip())
    except ValueError:
        print("[ERROR] Menu selection is not valid.")
        return

    try:
        sisa = calculate_remaining_debt(id_kasbon)
        if sisa is None:
            print("[ERROR] Debt record not found.")
            return

        if sisa <= 0:
            print("[ERROR] This debt is already paid off.")
            return

        print(f"Remaining Debt           : {format_rupiah(sisa)}")
        
        try:
            jumlah_bayar = Decimal(input("Payment Amount (Rp)      : ").strip())
            if not jumlah_bayar.is_finite():
                raise ValueError
        except Exception:
            print("[ERROR] Invalid payment amount.")
            return

        if jumlah_bayar <= 0:
            print("[ERROR] Payment amount must be greater than zero.")
            return

        if jumlah_bayar > sisa:
            print("[ERROR] Payment amount exceeds remaining debt.")
            return

        conn = get_connection()
        cursor = conn.cursor()
        today_str = date.today().strftime("%Y-%m-%d")
        cursor.execute(
            """
            INSERT INTO pembayaran (id_kasbon, tanggal_pembayaran, jumlah_pembayaran)
            VALUES (%s, %s, %s)
            """,
            (id_kasbon, today_str, jumlah_bayar),
        )
        conn.commit()
        cursor.close()
        conn.close()
        print("[SUCCESS] Payment recorded successfully.")
    except Error as err:
        print(f"[ERROR] Database error: {err}")


def view_payments():
    print("\n--- PAYMENT LIST ---")
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT pb.id_pembayaran, pb.id_kasbon, p.nama_pelanggan,
                   pb.jumlah_pembayaran, pb.tanggal_pembayaran
            FROM pembayaran pb
            JOIN kasbon k ON pb.id_kasbon = k.id_kasbon
            JOIN pelanggan p ON k.id_pelanggan = p.id_pelanggan
            ORDER BY pb.id_pembayaran ASC
            """
        )
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        if not rows:
            print("Belum ada data pembayaran.")
            return

        print(f"{'Pay ID':<7} | {'Debt ID':<8} | {'Customer':<18} | {'Amount':<15} | {'Date'}")
        print("-" * 68)
        for r in rows:
            print(
                f"{r['id_pembayaran']:<7} | {r['id_kasbon']:<8} | "
                f"{r['nama_pelanggan']:<18} | {format_rupiah(r['jumlah_pembayaran']):<15} | "
                f"{format_date_display(r['tanggal_pembayaran'])}"
            )
    except Error:
        print("[ERROR] Data file could not be accessed.")


def manage_payments():
    while True:
        print("\n========================================")
        print("            MANAGE PAYMENTS")
        print("========================================")
        print("1. Record Payment")
        print("2. View Payments")
        print("0. Back")
        print("----------------------------------------")
        choice = input("Select Menu: ").strip()

        if choice == "1":
            add_payment()
            pause()
        elif choice == "2":
            view_payments()
            pause()
        elif choice == "0":
            break
        else:
            print("[ERROR] Menu selection is not valid.")
