"""Independent reference calculations and conservative input validation.

The reviewer supplies candidate input only. Expected output is recomputed locally.
The input validator rejects ambiguous formats and caps work for counterexamples.
"""
import functools
import re

class InvalidInput(ValueError):
    pass

def require(condition, message="input outside accepted format"):
    if not condition:
        raise InvalidInput(message)

def decimal(token, max_digits=10, *, leading=False):
    require(re.fullmatch(r"[0-9]+", token) is not None and len(token) <= max_digits)
    require(leading or token == "0" or not token.startswith("0"))
    return int(token)

def pair_rows(text, max_digits, allow_zero=True):
    rows = text.strip().splitlines()
    require(0 < len(rows) <= 20)
    result = []
    for row in rows:
        vals = row.split()
        require(len(vals) == 2)
        nums = [decimal(x, max_digits) for x in vals]
        require(allow_zero or min(nums) > 0)
        result.append(nums)
    return result

@functools.lru_cache(maxsize=None)
def collatz_terms(n):
    seq = []
    while n != 1:
        seq.append(n)
        n = n // 2 if n % 2 == 0 else n * 3 + 1
    return len(seq) + 1

def expected(pid, stdin):
    require(isinstance(stdin, str) and 0 < len(stdin) <= 12000)
    output = []
    if pid == "10055":
        for a, b in pair_rows(stdin, 10):
            require(max(a,b) <= 2**32)
            output.append(str(max(a,b) - min(a,b)))
    elif pid == "10035":
        rows = pair_rows(stdin, 9)
        require(rows[-1] == [0,0] and [0,0] not in rows[:-1])
        for a, b in rows[:-1]:
            # A carry from the low k digits iff their sum >= 10^k.
            carries = sum((a % (10**k) + b % (10**k)) >= 10**k for k in range(1,10))
            output.append("No carry operation." if carries == 0 else
                          "1 carry operation." if carries == 1 else f"{carries} carry operations.")
    elif pid == "10041":
        tokens = stdin.split()
        require(bool(tokens))
        t = decimal(tokens[0], 2)
        require(1 <= t <= 20)
        pos = 1
        for _ in range(t):
            require(pos < len(tokens))
            r = decimal(tokens[pos], 3)
            pos += 1
            require(1 <= r < 500 and pos+r <= len(tokens))
            xs = [decimal(x, 5) for x in tokens[pos:pos+r]]
            pos += r
            require(all(0 < x < 30000 for x in xs))
            # Exhaustive search over observed locations, independent of median.
            output.append(str(min(sum(abs(x-y) for x in xs) for y in set(xs))))
        require(pos == len(tokens))
    elif pid == "100":
        rows = pair_rows(stdin, 4, allow_zero=False)
        for i,j in rows:
            require(max(i,j) < 10000)
            answer = max(collatz_terms(n) for n in range(min(i,j),max(i,j)+1))
            output.append(f"{i} {j} {answer}")
    elif pid == "10929":
        rows = stdin.strip().splitlines()
        require(1 <= len(rows) <= 20 and rows[-1] == "0" and "0" not in rows[:-1])
        for s in rows[:-1]:
            require(re.fullmatch(r"[1-9][0-9]{0,999}", s) is not None)
            # Streaming modular arithmetic avoids relying on alternating sums.
            rem = 0
            for digit in s:
                rem = (10 * rem + int(digit)) % 11
            output.append(f"{s} is {'a' if rem == 0 else 'not a'} multiple of 11.")
    else:
        raise InvalidInput("unknown problem")
    return "\n".join(output) + ("\n" if output else "")

