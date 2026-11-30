import string


def _filler(char):
    return "Q" if char == "X" else "X"


def _square(key):
    chars = []
    for ch in (key + string.ascii_uppercase):
        if ch.isalpha() and ch.isascii():
            c = ch.upper().replace("J", "I")
            if c not in chars: chars.append(c)
    chars = [c for c in chars if c != "J"]
    return [chars[i:i+5] for i in range(0,25,5)]

def _prepare(text):
    s = "".join(c.upper().replace("J","I") for c in text if c.isascii() and c.isalpha())
    pairs, i = [], 0
    while i < len(s):
        a = s[i]
        if i+1 >= len(s): b = _filler(a); i += 1
        elif s[i] == s[i+1]: b = _filler(a); i += 1
        else: b = s[i+1]; i += 2
        pairs.append(a+b)
    return pairs

def _transform(text, key, direction):
    sq = _square(key)
    pos = {sq[r][c]:(r,c) for r in range(5) for c in range(5)}
    pairs = _prepare(text) if direction == 1 else [text[i:i+2] for i in range(0,len(text),2)]
    out = []
    for pair in pairs:
        if len(pair) != 2 or any(ch not in pos for ch in pair): raise ValueError("Invalid Playfair input.")
        (r1,c1),(r2,c2) = pos[pair[0]],pos[pair[1]]
        if r1 == r2: out.extend([sq[r1][(c1+direction)%5],sq[r2][(c2+direction)%5]])
        elif c1 == c2: out.extend([sq[(r1+direction)%5][c1],sq[(r2+direction)%5][c2]])
        else: out.extend([sq[r1][c2],sq[r2][c1]])
    return "".join(out)

def encrypt(text,key):
    if not key: raise ValueError("Enter a Playfair keyword.")
    return _transform(text,key,1)

def decrypt(text,key):
    if not key: raise ValueError("Enter a Playfair keyword.")
    clean = "".join(c.upper().replace("J","I") for c in text if c.isascii() and c.isalpha())
    if len(clean)%2: raise ValueError("Playfair ciphertext must contain an even number of letters.")
    return _transform(clean,key,-1)
