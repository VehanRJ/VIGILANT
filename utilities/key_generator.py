import secrets, string
def generate_vigenere_key(length=12):
    if length < 1: raise ValueError("Key length must be positive.")
    return "".join(secrets.choice(string.ascii_uppercase) for _ in range(length))
