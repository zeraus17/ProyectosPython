import json
import os
from crypto_utils import encrypt, decrypt

PASSWORD_FILE = "passwords.json"

def load_passwords():
    if not os.path.exists(PASSWORD_FILE):
        return []
    with open(PASSWORD_FILE, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []

def save_password(service, username, password):
    data = load_passwords()
    encrypted = encrypt(password)
    data.append({"service": service, "username": username, "password": encrypted})
    with open(PASSWORD_FILE, "w") as f:
        json.dump(data, f)

def get_decrypted_passwords():
    data = load_passwords()
    for item in data:
        try:
            item["password"] = decrypt(item["password"])
        except Exception:
            item["password"] = "[ERROR]"
    return data
