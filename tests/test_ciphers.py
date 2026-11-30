from core.vigenere import encrypt as ve, decrypt as vd
from core.caesar import encrypt as ce, decrypt as cd
from core.rail_fence import encrypt as re, decrypt as rd
from core.hill import encrypt as he, decrypt as hd
from core.playfair import encrypt as pe, decrypt as pd
from cryptanalysis.frequency import average_column_ic, index_of_coincidence
from cryptanalysis.recovery import recover_vigenere

def test_vigenere_roundtrip():
    p="Attack at dawn!"
    assert vd(ve(p,"LEMON"),"LEMON")==p
    assert ve("ATTACKATDAWN","LEMON")=="LXFOPVEFRNHR"
def test_caesar_roundtrip():
    assert cd(ce("Hello, World!",3),3)=="Hello, World!"
def test_rail_fence_roundtrip():
    p="WEAREDISCOVEREDFLEEATONCE"
    assert rd(re(p,3),3)==p
def test_hill_roundtrip():
    p="HELP"
    assert hd(he(p,[3,3,2,5]),[3,3,2,5])==p

def test_playfair_known_example():
    assert pe("HIDE THE GOLD IN THE TREE STUMP", "PLAYFAIR EXAMPLE") == "BMODZBXDNABEKUDMUIXMMOUVIF"

def test_playfair_uses_alternate_filler_for_repeated_or_trailing_filler_letters():
    for text, expected in (("X", "XQ"), ("XX", "XQXQ"), ("XXX", "XQXQXQ"), ("QQ", "QXQX")):
        assert pd(pe(text, "KEY"), "KEY") == expected

def test_average_column_ic_identifies_repeating_key_pattern():
    p = "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG " * 20
    c = ve(p, "LEMON")
    assert average_column_ic(c, 5) > index_of_coincidence(c)

def test_vigenere_recovery_ranks_known_plaintext():
    p = (
        "The history of cryptography is full of clever ideas. "
        "A repeating key changes each letter by a different amount, "
        "but the same key positions repeat again and again. "
    ) * 8
    c = ve(p, "LEMON")
    candidates = recover_vigenere(c, max_key_length=8, top_n=5)
    assert any(candidate["key"] == "LEMON" for candidate in candidates)
