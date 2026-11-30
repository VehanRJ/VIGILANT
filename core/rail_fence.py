def encrypt(text, rails):
    rails = int(rails)
    if rails < 2: raise ValueError("Rails must be at least 2.")
    if rails >= len(text): return text
    rows = [[] for _ in range(rails)]
    row, direction = 0, 1
    for ch in text:
        rows[row].append(ch)
        if row == 0: direction = 1
        elif row == rails - 1: direction = -1
        row += direction
    return "".join("".join(r) for r in rows)

def decrypt(cipher, rails):
    rails = int(rails)
    if rails < 2: raise ValueError("Rails must be at least 2.")
    if rails >= len(cipher): return cipher
    pattern, row, direction = [], 0, 1
    for _ in cipher:
        pattern.append(row)
        if row == 0: direction = 1
        elif row == rails - 1: direction = -1
        row += direction
    counts = [pattern.count(r) for r in range(rails)]
    rows, pos = [], 0
    for count in counts:
        rows.append(list(cipher[pos:pos+count])); pos += count
    indices = [0] * rails
    out = []
    for r in pattern:
        out.append(rows[r][indices[r]])
        indices[r] += 1
    return "".join(out)
