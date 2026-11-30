from collections import Counter
from math import gcd
def kasiski_key_lengths(text, min_seq=3, max_seq=5, max_key=20):
    s="".join(c.upper() for c in text if c.isascii() and c.isalpha())
    distances=[]
    for size in range(min_seq,max_seq+1):
        seen={}
        for i in range(len(s)-size+1):
            seq=s[i:i+size]
            if seq in seen:
                distances.append(i-seen[seq])
            else: seen[seq]=i
    votes=Counter()
    for d in distances:
        for k in range(2,min(max_key,d)+1):
            if d%k==0: votes[k]+=1
    return [k for k,_ in votes.most_common()]
