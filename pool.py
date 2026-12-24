"""Optional check of the graph used to find the cycle in Section 5.2.

Run python pool.py. Only the Python standard library is needed.
The proof of Theorem 5.3 is checked separately by verify.py.
"""
from bisect import bisect_left
from verify import ROOT, N, die, check


def main():
    rows = (ROOT / 'codes.txt').read_text(encoding="ascii").splitlines()
    extra = (ROOT / 'others.txt').read_text(encoding="ascii").splitlines()
    check(len(rows) == N and len(extra) == 3513, 'wrong pool size')
    lists = [die(row, i) for i, row in enumerate(rows + extra)]
    check(len(set(lists)) == len(lists), 'duplicate lists')
    m = len(lists)

    # below[j][t] counts entries of the j-th list strictly below t.
    below = [tuple(bisect_left(y, t) for t in range(33)) for y in lists]
    incoming = [0] * m
    arcs = 0
    for i, x in enumerate(lists):
        count = 0
        for j, b in enumerate(below):
            if sum(b[t] for t in x) == 513:
                incoming[j] += 1
                count += 1
        check(count > 0, f'sink at {i}')
        arcs += count
    check(min(incoming) > 0, 'a vertex has indegree zero')
    check(arcs == 221437, 'unexpected number of arcs')
    print(f'Verified {m} vertices and {arcs} arcs, with no sources or sinks.')


if __name__ == "__main__":
    main()
