from storage import load_data, hash_password


def login() -> dict | None:
    print("========================================")
    print("                 LOGIN")
    print("========================================")
    print("[1] Login")
    print("[0] Back")
    print("----------------------------------------")
    choice = input("Select Menu: ").strip()

    if choice == "0":
        return None
    if choice != "1":
        print("[ERROR] Menu selection is not valid.")
        return None

    username = input("Username : ").strip()
    password = input("Password : ").strip()

    data = load_data()
    hashed = hash_password(password)

    for user in data["users"]:
        if user["username"] == username and user["password_hash"] == hashed:
            print("[SUCCESS] Login successful.")
            return user

    print("[ERROR] Username or password is incorrect.")
    return None


def logout() -> None:
    print("[SUCCESS] Logout successful.")
