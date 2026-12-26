import sys
from functools import lru_cache
@lru_cache(maxsize=None)
def cycle(n):
    count = 1
    while n != 1:
        n = 3 * n + 1 if n % 2 else n // 2
        count += 1
    return count

for line in sys.stdin:
    i, j = map(int, line.split())
    lo, hi = sorted((i, j))
    best = cycle(lo)
    for n in range(lo, hi + 1):
        best = max(best, cycle(n))
    print(i, j, best)
