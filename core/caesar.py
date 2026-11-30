def _run(text, shift):
    out = []
    for ch in text:
        if ch.isascii() and ch.isalpha():
            base = ord('A') if ch.isupper() else ord('a')
            out.append(chr((ord(ch) - base + shift) % 26 + base))
        else:
            out.append(ch)
    return "".join(out)

def encrypt(text, shift=3):
    return _run(text, int(shift) % 26)

def decrypt(text, shift=3):
    return _run(text, -int(shift) % 26)
