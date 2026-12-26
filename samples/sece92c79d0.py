import sys
for line in sys.stdin:
    a, b = map(int, line.split())
    if a == b == 0:
        break
    carry = count = 0
    while a or b:
        carry = int(a % 10 + b % 10 + carry >= 10)
        count += carry
        a //= 10
        b //= 10
    if count == 0:
        print("No carry operation.")
    elif count == 1:
        print("1 carry operation.")
    else:
        print(f"{count} carry operations.")
