from collections import Counter

from core.vigenere import decrypt as vigenere_decrypt
from .frequency import clean

# Approximate English monogram frequencies, indexed A..Z.
ENGLISH = (
    .08167, .01492, .02782, .04253, .12702, .02228, .02015, .06094,
    .06966, .00153, .00772, .04025, .02406, .06749, .07507, .01929,
    .00095, .05987, .06327, .09056, .02758, .00978, .02360, .00150,
    .01974, .00074,
)

_COMMON_NGRAMS = {
    2: (
        "TH HE IN ER AN RE ON AT EN ND TI ES OR TE OF ED IS IT AL AR ST "
        "TO NT NG SE HA AS OU IO LE VE CO ME DE HI RI RO IC NE EA RA CE "
        "LI CH LL BE MA SI OM UR"
    ).split(),
    3: (
        "THE AND ING HER ERE ENT THA NTH WAS ETH FOR DTH HAT SHE ION "
        "TIO VER TER EST ers ATI ALL WIT HIS OTH RES ONT TED NOT ARE "
        "BUT you OUR EVE REA COM INT THI WOU"
    ).upper().split(),
}
_NGRAM_SCORES = {
    size: {gram: len(grams) - index for index, gram in enumerate(grams)}
    for size, grams in _COMMON_NGRAMS.items()
}


def _chi_square(group, shift):
    n = len(group)
    if not n:
        return float("inf")
    counts = Counter((ord(char) - 65 - shift) % 26 for char in group)
    return sum(
        (counts[index] - n * probability) ** 2 / (n * probability)
        for index, probability in enumerate(ENGLISH)
        if probability
    )


def _plaintext_score(text):
    score = 0
    for size, weights in _NGRAM_SCORES.items():
        score += sum(weights.get(text[index:index + size], 0)
                     for index in range(len(text) - size + 1))
    return score


def _shortest_period(key):
    for size in range(1, len(key) + 1):
        if len(key) % size == 0 and key == key[:size] * (len(key) // size):
            return key[:size]
    return key


def _improve_key(cipher, shifts):
    for _ in range(2):
        changed = False
        for offset in range(len(shifts)):
            original = shifts[offset]
            best_shift = original
            best_score = _plaintext_score(
                "".join(chr((ord(char) - 65 - shifts[index % len(shifts)]) % 26 + 65)
                        for index, char in enumerate(cipher))
            )
            for shift in range(26):
                shifts[offset] = shift
                plaintext = "".join(
                    chr((ord(char) - 65 - shifts[index % len(shifts)]) % 26 + 65)
                    for index, char in enumerate(cipher)
                )
                score = _plaintext_score(plaintext)
                if score > best_score:
                    best_score = score
                    best_shift = shift
            shifts[offset] = best_shift
            changed = changed or best_shift != original
        if not changed:
            break
    return "".join(chr(65 + shift) for shift in shifts)


def recover_vigenere(text, max_key_length=12, top_n=5):
    cipher = clean(text)
    if len(cipher) < 40:
        return []
    if max_key_length < 1:
        raise ValueError("Maximum key length must be positive.")
    if top_n < 1:
        raise ValueError("Number of candidates must be positive.")

    results = {}
    limit = min(int(max_key_length), len(cipher) // 5)
    for length in range(1, limit + 1):
        shifts = [
            min(range(26), key=lambda shift: _chi_square(cipher[offset::length], shift))
            for offset in range(length)
        ]
        key = _shortest_period(_improve_key(cipher, shifts))
        plaintext = vigenere_decrypt(text, key)
        normalized_plaintext = clean(plaintext)
        results[key] = {
            "key": key,
            "key_length": len(key),
            "plaintext": plaintext,
            "score": _plaintext_score(normalized_plaintext) / len(normalized_plaintext),
        }

    return sorted(results.values(), key=lambda item: item["score"], reverse=True)[:top_n]
