from datetime import datetime
from storage import (
    load_data,
    save_data,
    generate_id,
    format_rupiah,
    format_date_display,
    validate_date,
    pause,
)
from customers import view_customers


def check_debt_status(debt: dict) -> str:
    if debt["remaining_debt"] <= 0:
        debt["remaining_debt"] = 0
        debt["status"] = "Lunas"
        return "Lunas"

    today = datetime.now().strftime("%Y-%m-%d")
    if today > debt["due_date"]:
        debt["status"] = "Terlambat"
    else:
        debt["status"] = "Belum Lunas"
    return debt["status"]


def sync_all_debt_statuses(data: dict) -> dict:
    for debt in data["debts"]:
        check_debt_status(debt)
    save_data(data)
    return data


def check_debt_limit(data: dict, customer_id: int) -> bool:
    """Mengembalikan True jika pelanggan memiliki hutang yang terlambat (dibatasi)."""
    for debt in data["debts"]:
        if debt["customer_id"] == customer_id:
            status = check_debt_status(debt)
            if status == "Terlambat":
                return True
    return False


def add_debt():
    data = sync_all_debt_statuses(load_data())
    view_customers()
    if not data["customers"]:
        return

    try:
        cid = int(input("\nEnter Customer ID: ").strip())
    except ValueError:
        print("[ERROR] Menu selection is not valid.")
        return

    customer = next((c for c in data["customers"] if c["customer_id"] == cid), None)
    if not customer:
        print("[ERROR] Customer not found.")
        return

    # FR-12: Pembatasan kasbon bagi pelanggan yang melewati jatuh tempo
    if check_debt_limit(data, cid):
        print("[ERROR] Customer has overdue debt.")
        return

    try:
        amount = int(input("Debt Amount (Rp) : ").strip())
        if amount <= 0:
            print("[ERROR] Amount must be greater than zero.")
            return
    except ValueError:
        print("[ERROR] Invalid amount.")
        return

    due_date = input("Due Date (YYYY-MM-DD): ").strip()
    if not validate_date(due_date):
        print("[ERROR] Invalid date format. Use YYYY-MM-DD.")
        return

    debt_id = generate_id(data["debts"], "debt_id")
    new_debt = {
        "debt_id": debt_id,
        "customer_id": cid,
        "total_debt": amount,
        "paid_amount": 0,
        "remaining_debt": amount,
        "due_date": due_date,
        "status": "Belum Lunas",
    }
    check_debt_status(new_debt)
    data["debts"].append(new_debt)

    if save_data(data):
        print("[SUCCESS] Debt recorded successfully.")


def view_debts():
    data = sync_all_debt_statuses(load_data())
    print("\n--- DEBT LIST ---")
    if not data["debts"]:
        print("Belum ada data kasbon.")
        return

    print(
        f"{'ID':<4} | {'Customer':<15} | {'Total':<13} | {'Paid':<13} | {'Remaining':<13} | {'Due Date':<12} | {'Status':<12}"
    )
    print("-" * 95)
    for debt in data["debts"]:
        cust = next((c for c in data["customers"] if c["customer_id"] == debt["customer_id"]), None)
        cname = cust["name"] if cust else "Unknown"
        print(
            f"{debt['debt_id']:<4} | {cname:<15} | {format_rupiah(debt['total_debt']):<13} | "
            f"{format_rupiah(debt['paid_amount']):<13} | {format_rupiah(debt['remaining_debt']):<13} | "
            f"{format_date_display(debt['due_date']):<12} | {debt['status']:<12}"
        )


def set_due_date():
    data = sync_all_debt_statuses(load_data())
    view_debts()
    if not data["debts"]:
        return

    try:
        did = int(input("\nEnter Debt ID to update due date: ").strip())
    except ValueError:
        print("[ERROR] Menu selection is not valid.")
        return

    debt = next((d for d in data["debts"] if d["debt_id"] == did), None)
    if not debt:
        print("[ERROR] Debt record not found.")
        return

    new_due_date = input("Enter New Due Date (YYYY-MM-DD): ").strip()
    if not validate_date(new_due_date):
        print("[ERROR] Invalid date format. Use YYYY-MM-DD.")
        return

    debt["due_date"] = new_due_date
    check_debt_status(debt)

    if save_data(data):
        print("[SUCCESS] Due date updated successfully.")


def view_customer_debt_detail(customer_id: int):
    data = sync_all_debt_statuses(load_data())
    customer_debts = [d for d in data["debts"] if d["customer_id"] == customer_id]

    print("\n--- MY DEBT DETAILS ---")
    if not customer_debts:
        print("Anda tidak memiliki catatan kasbon.")
        return

    for d in customer_debts:
        print(f"Debt ID        : {d['debt_id']}")
        print(f"Total Debt     : {format_rupiah(d['total_debt'])}")
        print(f"Paid Amount    : {format_rupiah(d['paid_amount'])}")
        print(f"Remaining Debt : {format_rupiah(d['remaining_debt'])}")
        print(f"Due Date       : {format_date_display(d['due_date'])}")
        print(f"Debt Status    : {d['status']}")
        print("-" * 40)


def manage_debts():
    while True:
        print("\n========================================")
        print("             MANAGE DEBTS")
        print("========================================")
        print("1. Add Debt")
        print("2. View Debts")
        print("0. Back")
        print("----------------------------------------")
        choice = input("Select Menu: ").strip()

        if choice == "1":
            add_debt()
            pause()
        elif choice == "2":
            view_debts()
            pause()
        elif choice == "0":
            break
        else:
            print("[ERROR] Menu selection is not valid.")
