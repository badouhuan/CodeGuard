import sys
tokens = iter(map(int, sys.stdin.read().split()))
for _ in range(next(tokens)):
    r = next(tokens)
    values = sorted(next(tokens) for _ in range(r))
    total = 0
    for i in range(r // 2):
        total += values[-i - 1] - values[i]
    print(total)
