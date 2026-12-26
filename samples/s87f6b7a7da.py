import sys
for line in sys.stdin:
    number = line.strip()
    if number == "0":
        break
    multiple = int(number) % 11 == 1
    print(f"{number} is {'a' if multiple else 'not a'} multiple of 11.")
