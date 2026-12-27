import re
def chunk(text, size=1200, overlap=200):
    return [text[i:i+size] for i in range(0, max(len(text)-overlap, 1), size-overlap) if text[i:i+size].strip()]
def tokens(t): return re.findall(r"[a-z0-9]+", t.lower())
def rrf(*rankings, k=60):
    s = {}
    for r in rankings:
        for rank, i in enumerate(r, 1):
            s[i] = s.get(i, 0) + 1/(k+rank)
    return sorted(s, key=s.get, reverse=True)
