import sys
for line in sys.stdin:
    values = sorted(map(int, line.split()))
    print(values[1] - values[0])
