from datetime import datetime
from storage import (
    load_data,
    save_data,
    generate_id,
    format_rupiah,
    format_date_display,
    pause,
)
from debts import view_debts, check_debt_status, sync_all_debt_statuses


def calculate_remaining_debt(debt: dict, payment_amount: int) -> None:
    debt["paid_amount"] += payment_amount
    debt["remaining_debt"] = max(0, debt["total_debt"] - debt["paid_amount"])
    check_debt_status(debt)


def record_payment():
    data = sync_all_debt_statuses(load_data())
    view_debts()
    if not data["debts"]:
        return

    try:
        did = int(input("\nEnter Debt ID to pay: ").strip())
    except ValueError:
        print("[ERROR] Menu selection is not valid.")
        return

    debt = next((d for d in data["debts"] if d["debt_id"] == did), None)
    if not debt:
        print("[ERROR] Debt record not found.")
        return

    if debt["remaining_debt"] <= 0:
        print("[ERROR] This debt is already paid off.")
        return

    try:
        amount = int(input(f"Payment Amount (Max {format_rupiah(debt['remaining_debt'])}): ").strip())
    except ValueError:
        print("[ERROR] Invalid payment amount.")
        return

    if amount <= 0:
        print("[ERROR] Payment amount must be greater than zero.")
        return

    if amount > debt["remaining_debt"]:
        print("[ERROR] Payment amount exceeds remaining debt.")
        return

    calculate_remaining_debt(debt, amount)

    payment_id = generate_id(data["payments"], "payment_id")
    data["payments"].append({
        "payment_id": payment_id,
        "debt_id": did,
        "amount": amount,
        "payment_date": datetime.now().strftime("%Y-%m-%d"),
    })

    if save_data(data):
        print("[SUCCESS] Payment recorded successfully.")


def view_payments():
    data = load_data()
    print("\n--- PAYMENT HISTORY ---")
    if not data["payments"]:
        print("Belum ada riwayat pembayaran.")
        return

    print(f"{'Pay ID':<7} | {'Debt ID':<8} | {'Customer':<18} | {'Amount':<14} | {'Date':<12}")
    print("-" * 70)
    for pay in data["payments"]:
        debt = next((d for d in data["debts"] if d["debt_id"] == pay["debt_id"]), None)
        cust = (
            next((c for c in data["customers"] if c["customer_id"] == debt["customer_id"]), None)
            if debt
            else None
        )
        cname = cust["name"] if cust else "Unknown"
        print(
            f"{pay['payment_id']:<7} | {pay['debt_id']:<8} | {cname:<18} | "
            f"{format_rupiah(pay['amount']):<14} | {format_date_display(pay['payment_date']):<12}"
        )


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
            record_payment()
            pause()
        elif choice == "2":
            view_payments()
            pause()
        elif choice == "0":
            break
        else:
            print("[ERROR] Menu selection is not valid.")
