import sys
memo = {1: 1}
def length(n):
    path = []
    while n not in memo:
        path.append(n)
        n = (3*n+1) if n & 1 else (n >> 1)
    value = memo[n]
    for item in reversed(path):
        value += 1
        memo[item] = value
    return value

for row in sys.stdin:
    i, j = map(int, row.split())
    result = max(map(length, range(min(i,j), max(i,j)+1)))
    print(i, j, result)
