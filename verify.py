"""Verify the finite certificate for the 1751-vertex construction.
Python 3.9+ (standard library only). Run python verify.py [length].
Each line of codes.txt is a code, with lines numbered from zero.
"""
from itertools import combinations, product
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
N = 1751


def check(ok, message):
    if not ok:
        raise ValueError(message)


def die(line, i):
    words = line.split()
    check(len(words) == len(set(words)) == 32, f"code {i}: size")
    check(all(len(w) == 5 and set(w) <= set("0123") for w in words),
          f"code {i}: alphabet or dimension")
    code = [tuple(map(int, w)) for w in words]
    for u, v in combinations(code, 2):
        check(any(abs(a-b) == 2 for a, b in zip(u, v)), f"code {i}: {u}, {v}")
    scores = []
    for eps in product((0, 1), repeat=5):
        count = sum(all(e <= a <= e+2 for e, a in zip(eps, u)) for u in code)
        scores.append(count)
    check(sum(scores) == 243 and min(scores) >= 1 and max(scores) <= 32,
          f"code {i}: scores")
    return tuple(sorted(scores))


def wins(x, y):
    return sum(a > b for a in x for b in y)


def main():
    rows = (ROOT / 'codes.txt').read_text(encoding="ascii").splitlines()
    check(len(rows) == N, "wrong number of codes")
    lists = [die(row, i) for i, row in enumerate(rows)]
    check(len(set(lists)) == N, "duplicate dice")
    for i in range(N):
        check(wins(lists[i], lists[(i+1) % N]) == 513, f"successor of {i}")

    table = (ROOT / 'starts.txt').read_text(encoding="ascii").splitlines()
    check(len(table) == N-3, "wrong number of start indices")
    starts = {N: 0}
    for k, line in enumerate(table, 3):
        length, start = map(int, line.split())
        check(length == k and 0 <= start < N, f"bad record for {k}")
        end = (start + k - 1) % N
        check(wins(lists[end], lists[start]) == 513, f"closing edge for {k}")
        starts[k] = start

    print(f"Verified {N} distinct geometric dice and all {N} successor arcs.")
    print(f"Verified {N-3} closing chords. All lengths from 3 to {N} occur.")
    print("Every certified arc has 513 strict wins out of 1024 comparisons.")
    if len(sys.argv) > 1:
        k = int(sys.argv[1])
        check(3 <= k <= N, "length outside the certified interval")
        cycle = [(starts[k] + j) % N for j in range(k)]
        check(len(set(cycle)) == k, "repeated index")
        print("Cycle indices:", *cycle)
        if k <= 10:
            for i in cycle:
                print(i, "code:", rows[i])
                print(i, "die: ", *lists[i])
            print("Win matrix:")
            for i in cycle:
                print(*(wins(lists[i], lists[j]) for j in cycle))


if __name__ == "__main__":
    main()
