import sys
tokens = iter(map(int, sys.stdin.read().split()))
t = next(tokens)
for _ in range(t):
    r = next(tokens)
    addresses = [next(tokens) for _ in range(r)]
    ordered = sorted(addresses)
    center = ordered[len(ordered) // 2]
    print(sum(abs(x - center) for x in addresses))
