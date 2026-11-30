from collections import Counter
import string
def clean(text):
    return "".join(c.upper() for c in text if c.isascii() and c.isalpha())
def letter_frequencies(text):
    counts=Counter(clean(text))
    return {c:counts.get(c,0) for c in string.ascii_uppercase}
def index_of_coincidence(text):
    s=clean(text); n=len(s)
    if n<2: return 0.0
    counts=Counter(s)
    return sum(v*(v-1) for v in counts.values())/(n*(n-1))

def average_column_ic(text, key_length):
    s = clean(text)
    if key_length < 1:
        raise ValueError("Key length must be positive.")
    pairs = matches = 0
    for offset in range(key_length):
        counts = Counter(s[offset::key_length])
        size = sum(counts.values())
        pairs += size * (size - 1)
        matches += sum(count * (count - 1) for count in counts.values())
    return matches / pairs if pairs else 0.0
