import math
def _inv_mod(a,m):
    a %= m
    for x in range(1,m):
        if (a*x)%m == 1: return x
    raise ValueError("Key matrix determinant has no modular inverse modulo 26.")
def _clean(text):
    return "".join(c.upper() for c in text if c.isascii() and c.isalpha())
def _inverse_matrix(k):
    a,b,c,d = k
    det = (a*d-b*c)%26
    inv = _inv_mod(det,26)
    return [(d*inv)%26,(-b*inv)%26,(-c*inv)%26,(a*inv)%26]
def _run(text,key,decrypt=False):
    if len(key)!=4: raise ValueError("Provide four integers for a 2x2 matrix.")
    k = _inverse_matrix(key) if decrypt else [x%26 for x in key]
    s = _clean(text)
    if len(s)%2: s += "X"
    out=[]
    for i in range(0,len(s),2):
        x,y=ord(s[i])-65,ord(s[i+1])-65
        out.extend([chr(((k[0]*x+k[1]*y)%26)+65),chr(((k[2]*x+k[3]*y)%26)+65)])
    return "".join(out)
def encrypt(text,key): return _run(text,key,False)
def decrypt(text,key): return _run(text,key,True)
