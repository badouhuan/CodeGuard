import sys
for line in sys.stdin:
    number = line.strip()
    if number == "0":
        break
    alternating = sum(map(int, number[::2])) - sum(map(int, number[1::2]))
    multiple = alternating % 11 == 0
    print(f"{number} is {'a' if multiple else 'not a'} multiple of 11.")
