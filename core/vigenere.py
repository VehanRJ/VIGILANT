def _shift_char(ch, shift):
    base = ord('A') if ch.isupper() else ord('a')
    return chr((ord(ch) - base + shift) % 26 + base)

def _validate_key(key):
    if not key or not any(c.isalpha() and c.isascii() for c in key):
        raise ValueError("Key must contain at least one ASCII letter.")
    return [ord(c.upper()) - 65 for c in key if c.isalpha() and c.isascii()]

def encrypt(text, key):
    shifts = _validate_key(key)
    out, j = [], 0
    for ch in text:
        if ch.isascii() and ch.isalpha():
            out.append(_shift_char(ch, shifts[j % len(shifts)]))
            j += 1
        else:
            out.append(ch)
    return "".join(out)

def decrypt(text, key):
    shifts = _validate_key(key)
    out, j = [], 0
    for ch in text:
        if ch.isascii() and ch.isalpha():
            out.append(_shift_char(ch, -shifts[j % len(shifts)]))
            j += 1
        else:
            out.append(ch)
    return "".join(out)
