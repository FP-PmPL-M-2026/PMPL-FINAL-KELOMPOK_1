from storage import load_data, format_rupiah, format_date_display, pause
from debts import sync_all_debt_statuses


def get_admin_summary() -> dict:
    data = sync_all_debt_statuses(load_data())
    total_customers = len(data["customers"])
    total_receivables = sum(d["remaining_debt"] for d in data["debts"])
    unpaid_debts = sum(1 for d in data["debts"] if d["remaining_debt"] > 0)
    overdue_customers = len(
        {d["customer_id"] for d in data["debts"] if d["status"] == "Terlambat"}
    )
    return {
        "total_customers": total_customers,
        "total_receivables": total_receivables,
        "unpaid_debts": unpaid_debts,
        "overdue_customers": overdue_customers,
    }


def get_customer_summary(customer_id: int) -> dict:
    data = sync_all_debt_statuses(load_data())
    cust = next((c for c in data["customers"] if c["customer_id"] == customer_id), None)
    name = cust["name"] if cust else "Customer"
    cust_debts = [d for d in data["debts"] if d["customer_id"] == customer_id]

    total_debt = sum(d["total_debt"] for d in cust_debts)
    paid_amount = sum(d["paid_amount"] for d in cust_debts)
    remaining_debt = sum(d["remaining_debt"] for d in cust_debts)

    active_debts = [d for d in cust_debts if d["remaining_debt"] > 0]
    if active_debts:
        nearest_debt = min(active_debts, key=lambda x: x["due_date"])
        due_date = format_date_display(nearest_debt["due_date"])
        status = (
            "Terlambat"
            if any(d["status"] == "Terlambat" for d in active_debts)
            else "Belum Lunas"
        )
    else:
        due_date = "-"
        status = "Lunas" if cust_debts else "-"

    return {
        "name": name,
        "total_debt": total_debt,
        "paid_amount": paid_amount,
        "remaining_debt": remaining_debt,
        "due_date": due_date,
        "status": status,
    }


def show_history(customer_id: int | None = None):
    data = sync_all_debt_statuses(load_data())
    print("\n========================================")
    print("          TRANSACTION HISTORY")
    print("========================================")

    debts = (
        [d for d in data["debts"] if d["customer_id"] == customer_id]
        if customer_id is not None
        else data["debts"]
    )
    debt_ids = {d["debt_id"] for d in debts}
    payments = [p for p in data["payments"] if p["debt_id"] in debt_ids]

    print("\n[1] Riwayat Kasbon:")
    if not debts:
        print("  Tidak ada transaksi kasbon.")
    else:
        for d in debts:
            cust = next((c for c in data["customers"] if c["customer_id"] == d["customer_id"]), None)
            cname = cust["name"] if cust else "Unknown"
            print(
                f"  - Debt #{d['debt_id']} ({cname}): {format_rupiah(d['total_debt'])} | "
                f"Sisa: {format_rupiah(d['remaining_debt'])} | Jatuh Tempo: {format_date_display(d['due_date'])} [{d['status']}]"
            )

    print("\n[2] Riwayat Pembayaran:")
    if not payments:
        print("  Tidak ada transaksi pembayaran.")
    else:
        for p in payments:
            print(
                f"  - Payment #{p['payment_id']} (Debt #{p['debt_id']}): {format_rupiah(p['amount'])} "
                f"pada {format_date_display(p['payment_date'])}"
            )


def generate_report():
    data = sync_all_debt_statuses(load_data())
    while True:
        print("\n========================================")
        print("             DEBT REPORTS")
        print("========================================")
        print("1. All Receivables Report")
        print("2. Filter by Status (Belum Lunas / Terlambat / Lunas)")
        print("0. Back")
        print("----------------------------------------")
        choice = input("Select Menu: ").strip()

        if choice == "0":
            break
        elif choice == "1":
            filtered = data["debts"]
        elif choice == "2":
            status_filter = input("Enter Status (Belum Lunas / Terlambat / Lunas): ").strip()
            filtered = [d for d in data["debts"] if d["status"].lower() == status_filter.lower()]
        else:
            print("[ERROR] Menu selection is not valid.")
            continue

        print("\n--- RECEIVABLES REPORT ---")
        if not filtered:
            print("Data tidak ditemukan.")
        else:
            total = sum(d["remaining_debt"] for d in filtered)
            for d in filtered:
                cust = next(
                    (c for c in data["customers"] if c["customer_id"] == d["customer_id"]), None
                )
                cname = cust["name"] if cust else "Unknown"
                print(
                    f"Debt #{d['debt_id']} | {cname:<15} | Total: {format_rupiah(d['total_debt'])} | "
                    f"Sisa: {format_rupiah(d['remaining_debt'])} | Tempo: {format_date_display(d['due_date'])} | {d['status']}"
                )
            print("-" * 60)
            print(f"Total Sisa Piutang: {format_rupiah(total)}")
        pause()
