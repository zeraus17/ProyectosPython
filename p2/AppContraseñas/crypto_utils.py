from cryptography.fernet import Fernet

# Clave correcta generada con Fernet.generate_key()
KEY = b'5Nx4fLhB1vA4kJD3HtQ-zvVJuXLBtF0yHw_PpmmQFfM='

cipher = Fernet(KEY)

MASTER_PASSWORD = "1234"  # Cambiá esto por tu contraseña maestra

def encrypt(text):
    return cipher.encrypt(text.encode()).decode()

def decrypt(token):
    return cipher.decrypt(token.encode()).decode()

def check_master_password(input_password):
    return input_password == MASTER_PASSWORD
