from .frequency import clean, index_of_coincidence
def estimate_key_length(text, english_ic=0.0667, random_ic=0.0385):
    s=clean(text); n=len(s); ic=index_of_coincidence(s)
    denom=ic*(n-1)-random_ic*n+english_ic
    if n<20 or denom<=0: return None
    estimate=(english_ic-random_ic)*n/denom
    if estimate<=0: return None
    return max(1,estimate)
