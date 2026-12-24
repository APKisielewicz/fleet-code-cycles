"""Exhaustive verification for dimensions 1 to 4. Python 3.9+.
Run python small.py. The main construction is checked separately by verify.py.
"""
from bisect import bisect_left
from collections import Counter


def lists_and_codes(d):
    # A letter is specified by a bit b (outer=1 or inner=0) and
    # a bit y selecting the complementary pair (0,2) or (3,1).
    #          y=0  y=1
    #   b=0     2    1
    #   b=1     0    3
    # Two letters conflict precisely when their b bits differ and y bits agree.
    # A code therefore has one word for every binary mask b.
    # The corresponding word p(u) of Section 3.1 has bitwise entries 2*(1-b_i).
    n = 1 << d
    r = range(n)
    # Reflection u -> 3-u per coordinate permutes the windows. This
    # normalizes y[0] to 0 with exactly n original codes per representative.
    compatible = [[sum(1 << z for z in r if diff & ~(y ^ z))
                   for y in r] for diff in r]
    windows = [[tuple(e for e in r if (e ^ y) & b == 0)
                for y in r] for b in r]
    choices = [0] * n
    scores = [0] * n
    freq = Counter()
    reps = {}

    def visit(b, dom):
        cand = dom[b]
        while cand:
            bit = cand & -cand
            cand ^= bit
            y = bit.bit_length() - 1
            rest = dom.copy()
            for a in range(b + 1, n):
                rest[a] &= compatible[b ^ a][y]
                if not rest[a]:
                    break
            else:
                choices[b] = y
                shifts = windows[b][y]
                for e in shifts:
                    scores[e] += 1
                if b + 1 == n:
                    L = tuple(sorted(scores))
                    freq[L] += n
                    if L not in reps:
                        reps[L] = tuple(choices)
                else:
                    visit(b + 1, rest)
                for e in shifts:
                    scores[e] -= 1

    visit(0, [1] + [(1 << n) - 1] * (n - 1))
    assert all(len(L) == n and L[0] >= 1 and L[-1] <= n and sum(L) == 3**d for L in reps)
    return freq, reps


def code(ys, d):
    return [''.join(('21', '03')[(b >> i) & 1][(y >> i) & 1]
                    for i in reversed(range(d))) for b, y in enumerate(ys)]


def direct(F, d):
    # Recheck the witness by the original definitions, independent of the masks.
    assert all(len(u) == d and set(u) <= set("0123") for u in F)
    assert len(F) == len(set(F)) == 2**d
    assert all(any(abs(int(a)-int(b)) == 2 for a,b in zip(u,v))
               for u in F for v in F if u != v)
    return tuple(sorted(sum(all(int(e) <= int(a) <= int(e)+2 for e,a in zip(s,u))
                            for u in F) for s in (format(i, '0%db' % d) for i in range(2**d))))


def prune(out):
    # Repeatedly remove all sources and sinks.
    live = set(range(len(out)))
    while True:
        targets = {v for u in live for v in out[u] if v in live}
        rest = {u for u in targets if any(v in live for v in out[u])}
        if rest == live:
            break
        live = rest

    return live


def cycles(out, live):
    # Start each cycle at its smallest index to count it only once.
    def visit(path):
        for v in out[path[-1]]:
            if v == path[0]:
                yield tuple(path)
            elif v in live and v > path[0] and v not in path:
                yield from visit(path+[v])

    for v in sorted(live):
        yield from visit([v])


def run(d):
    freq, reps = lists_and_codes(d)
    L = sorted(reps)
    n = 2**d
    half = n*n//2
    assert all(direct(code(reps[x], d), d) == x for x in L)
    # below[j][a] is the number of entries of list j strictly below a.
    below = [tuple(bisect_left(y, a) for a in range(n+1)) for y in L]
    out = [{} for _ in L]
    for i, x in enumerate(L):
        for j, b in enumerate(below):
            wins = sum(b[a] for a in x)
            if wins > half:
                out[i][j] = wins
    exact = [{j:w for j,w in row.items() if w == half+1} for row in out]
    stat = (sum(freq.values()), len(L), sum(map(len, out)), sum(map(len, exact)))
    print("dimension", d, "codes, lists, majority arcs, minimal arcs:", *stat)
    assert stat == [(2,1,0,0), (12,2,0,0), (744,14,2,2), (5541744,2969,95768,33141)][d-1]
    # Simultaneous source deletion provides a second acyclicity test.
    live = set(range(len(L)))
    stages = []
    while live:
        rest = {j for i in live for j in exact[i] if j in live}
        assert len(rest) < len(live)
        stages.append(len(live)-len(rest))
        live = rest
    print("Source layers:", stages)
    assert not list(cycles(exact, prune(exact)))
    live = prune(out)
    print("Lists left after removing sources and sinks from the majority graph:", len(live))
    assert len(live) == (12 if d == 4 else 0)
    C = sorted(cycles(out, live), key=lambda p:(len(p),p))
    if d < 4:
        assert not C
    else:
        assert Counter(map(len,C)) == {3:5, 6:2}
        expected = [(129,135,129), (129,133,131), (132,131,129),
                    (129,129,133), (139,131,129),
                    (129,133,131,129,131,129), (129,133,131,129,139,129)]
        for path, target in zip(C, expected):
            weights = [out[i][j] for i,j in zip(path,path[1:]+path[:1])]
            assert tuple(weights) == target
            assert min(weights) == 129 and max(weights) > 129
            print("  indices in lexicographic order (from 0):", path, "wins:", weights)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so that all assertions are checked.")
    for d in range(1,5):
        run(d)
