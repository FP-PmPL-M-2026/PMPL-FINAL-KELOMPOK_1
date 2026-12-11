import json
import os
import hashlib
from datetime import datetime

# Mengarahkan penyimpanan otomatis ke dalam folder src/data/bongus.json
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DATA_FILE = os.path.join(DATA_DIR, "bongus.json")


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def get_default_data() -> dict:
    return {
        "users": [
            {
                "user_id": 1,
                "username": "admin",
                "password_hash": hash_password("admin123"),
                "role": "admin",
                "customer_id": None,
            }
        ],
        "customers": [],
        "debts": [],
        "payments": [],
        "extensions": [],
    }


def load_data() -> dict:
    try:
        if not os.path.exists(DATA_DIR):
            os.makedirs(DATA_DIR)

        if not os.path.exists(DATA_FILE):
            default_data = get_default_data()
            save_data(default_data)
            return default_data

        with open(DATA_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError):
        print("[ERROR] Data file could not be accessed.")
        return get_default_data()


def save_data(data: dict) -> bool:
    try:
        if not os.path.exists(DATA_DIR):
            os.makedirs(DATA_DIR)
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)
        return True
    except OSError:
        print("[ERROR] Data file could not be accessed.")
        return False


def generate_id(records: list, id_key: str) -> int:
    if not records:
        return 1
    return max(item[id_key] for item in records) + 1


def format_rupiah(amount: int | float) -> str:
    return f"Rp{int(amount):,}".replace(",", ".")


def format_date_display(date_str: str) -> str:
    """Mengubah format YYYY-MM-DD menjadi DD-MM-YYYY untuk tampilan UI."""
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        return dt.strftime("%d-%m-%Y")
    except ValueError:
        return date_str


def validate_date(date_str: str) -> bool:
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def pause():
    input("\nTekan Enter untuk melanjutkan...")
