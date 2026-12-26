import sys
from itertools import zip_longest
for line in sys.stdin:
    a, b = line.split()
    if int(a) == int(b) == 0:
        break
    carry = count = 0
    for x, y in zip_longest(reversed(a), reversed(b), fillvalue="0"):
        carry, _ = divmod(int(x) + int(y) + carry, 10)
        count += carry
    words = ["No carry operation.", "1 carry operation."]
    print(words[count] if count < 2 else f"{count} carry operations.")
