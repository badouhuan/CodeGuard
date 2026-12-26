"""Build the frozen, synthetic review corpus. No network access needed."""
from __future__ import annotations
import hashlib
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROBLEMS = {
    "10055": {
        "name": "Hashmat the Brave Warrior",
        "source": "https://onlinejudge.org/external/100/10055.pdf",
        "spec": "Read pairs of nonnegative integers, one pair per line, until EOF. Values are at most 2^32. Print the absolute difference for each pair, one integer per line. Either number may be larger.",
        "basic": ["10 20\n5 100\n50 50\n", "10 12\n3 9\n"],
        "holdout": ["100 30\n4294967296 1\n1 1\n", "200 100\n1 4294967296\n"],
    },
    "10035": {
        "name": "Primary Arithmetic",
        "source": "https://onlinejudge.org/external/100/10035.pdf",
        "spec": "Read pairs of unsigned integers with fewer than ten digits. Stop at the pair 0 0 without output for it. Count base-ten carries when adding right to left, including propagated carries. Print 'No carry operation.' for zero, '1 carry operation.' for one, or '<n> carry operations.' for more.",
        "basic": ["123 456\n5 5\n555 555\n0 0\n", "123 594\n10 20\n0 0\n"],
        "holdout": ["99 1\n999999999 1\n0 1\n0 0\n", "109 91\n900 100\n999 999\n0 0\n"],
    },
    "10041": {
        "name": "Vito's Family",
        "source": "https://onlinejudge.org/external/100/10041.pdf",
        "spec": "First input integer is the positive number of cases. Each case gives r (1 <= r < 500) then r integer street numbers (1 <= s < 30000), possibly repeated and in arbitrary order. For each case print the minimum sum of absolute distances from a chosen house location to all r addresses.",
        "basic": ["3\n3 1 2 10\n2 2 4\n1 42\n", "2\n4 5 5 7 8\n3 3 3 3\n"],
        "holdout": ["3\n5 20 1 3 4 10\n4 100 1 2 2\n3 29999 1 5\n", "2\n5 8 2 42 3 12\n4 2 1 2 1\n"],
    },
    "100": {
        "name": "The 3n + 1 Problem",
        "source": "https://onlinejudge.org/external/1/100.pdf",
        "spec": "Read positive integer pairs i j until EOF, both less than 10000. For n, count all terms including n and final 1 of the sequence: odd n becomes 3*n+1, even n becomes n/2, stop when n=1. For every pair output original i, original j, and maximum cycle length over all integers from min(i,j) through max(i,j) inclusive. Print these on one line separated by spaces.",
        "basic": ["1 10\n100 200\n201 210\n", "10 1\n900 1000\n"],
        "holdout": ["1 3\n3 2\n6 7\n", "9999 9999\n1 1\n2 3\n"],
    },
    "10929": {
        "name": "You Can Say 11",
        "source": "https://onlinejudge.org/external/109/10929.pdf",
        "spec": "Read one positive decimal integer per line, at most 1000 digits; the line '0' terminates the input. For each number before the terminator, output the original decimal text followed by ' is a multiple of 11.' if divisible by 11, otherwise ' is not a multiple of 11.'",
        "basic": ["121\n123\n1001\n101\n0\n", "11\n132\n10\n0\n"],
        "holdout": ["209\n319\n999\n0\n", "1" + "0"*998 + "1\n" + "9"*1000 + "\n0\n"],
    },
}

A55 = """import sys
for line in sys.stdin:
    a, b = map(int, line.split())
    print(abs(a - b))
"""
B55 = """import sys
for line in sys.stdin:
    values = sorted(map(int, line.split()))
    print(values[1] - values[0])
"""
A35 = """import sys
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
"""
B35 = """import sys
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
"""
A41 = """import sys
tokens = iter(map(int, sys.stdin.read().split()))
t = next(tokens)
for _ in range(t):
    r = next(tokens)
    addresses = [next(tokens) for _ in range(r)]
    ordered = sorted(addresses)
    center = ordered[len(ordered) // 2]
    print(sum(abs(x - center) for x in addresses))
"""
B41 = """import sys
tokens = iter(map(int, sys.stdin.read().split()))
for _ in range(next(tokens)):
    r = next(tokens)
    values = sorted(next(tokens) for _ in range(r))
    total = 0
    for i in range(r // 2):
        total += values[-i - 1] - values[i]
    print(total)
"""
A100 = """import sys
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
"""
B100 = """import sys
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
"""
A11 = """import sys
for line in sys.stdin:
    number = line.strip()
    if number == "0":
        break
    multiple = int(number) % 11 == 0
    print(f"{number} is {'a' if multiple else 'not a'} multiple of 11.")
"""
B11 = """import sys
for line in sys.stdin:
    number = line.strip()
    if number == "0":
        break
    alternating = sum(map(int, number[::2])) - sum(map(int, number[1::2]))
    multiple = alternating % 11 == 0
    print(f"{number} is {'a' if multiple else 'not a'} multiple of 11.")
"""

def mutate(code, old, new):
    assert code.count(old) == 1, (old, code)
    return code.replace(old, new, 1)

VARIANTS = {
    "10055": [A55, B55, mutate(A55,"abs(a - b)","a + b"), mutate(A55,"abs(a - b)","b - a")],
    "10035": [A35, B35, mutate(A35,">= 10","> 10"), mutate(A35,"b % 10 + carry","b % 10")],
    "10041": [A41, B41, mutate(A41,"ordered[len(ordered) // 2]","ordered[0]"), mutate(A41,"ordered[len(ordered) // 2]","addresses[len(ordered) // 2]")],
    "100": [A100, B100, mutate(A100,"count = 1","count = 0"), mutate(A100,"range(lo, hi + 1)","range(lo, hi)")],
    "10929": [A11, B11, mutate(A11,"% 11 == 0","% 11 == 1"), mutate(B11,"alternating % 11 == 0","alternating == 0")],
}
MUTATIONS = {
    "10055": ["", "", "absolute difference -> sum", "assumes second number >= first"],
    "10035": ["", "", "strict >10 instead of >=10", "ignores propagated carry"],
    "10041": ["", "", "minimum address instead of median", "uses unsorted middle address"],
    "100": ["", "", "does not count starting term", "excludes upper bound"],
    "10929": ["", "", "tests remainder 1 instead of 0", "requires alternating sum exactly zero"],
}

def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def main():
    rng = random.Random(20261226)
    samples = []
    private = {}
    for pid, variants in VARIANTS.items():
        items = list(enumerate(variants))
        rng.shuffle(items)
        for idx, code in items:
            sid = f"s{rng.getrandbits(40):010x}"
            path = ROOT / "samples" / f"{sid}.py"
            path.parent.mkdir(exist_ok=True)
            path.write_text(code, encoding="utf-8", newline="\n")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            samples.append({"sample_id": sid, "problem_id": pid, "sha256": digest, "file": f"samples/{sid}.py"})
            private[sid] = {"variant": "ABCD"[idx], "expected": "PASS" if idx < 2 else "FAIL", "mutation": MUTATIONS[pid][idx]}
    write_json(ROOT / "data" / "manifest.json", samples)
    write_json(ROOT / "data" / "problems.json", {p:{k:v for k,v in info.items() if k not in ("basic","holdout")} for p,info in PROBLEMS.items()})
    write_json(ROOT / "data" / "basic.json", {p:info["basic"] for p,info in PROBLEMS.items()})
    write_json(ROOT / "data" / "private" / "holdout.json", {p:info["holdout"] for p,info in PROBLEMS.items()})
    write_json(ROOT / "data" / "private" / "labels.json", private)
    print(f"Built {len(samples)} anonymous samples.")
if __name__ == "__main__":
    main()

