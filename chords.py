"""Verify Proposition 5.4. Run python chords.py [length] with Python 3.9+.

Keep verify.py and codes.txt in this directory. No external packages are used.
Indices start at zero. Each pair (a, b) is directed from v_a to v_b.
"""
import sys

from verify import N, ROOT, check, die, wins


CHORDS = (
    (0, 3), (6, 1750), (7, 9), (11, 1568), (17, 23),
    (17, 26), (26, 52), (26, 1572), (30, 16), (58, 1558),
    (60, 105), (105, 889), (767, 764), (896, 1269), (1269, 1456),
    (1457, 1551), (1558, 1571), (1569, 1750), (1572, 1750), (1742, 1740),
    (1750, 3), (1750, 9)
)


def check_graph():
    rows = (ROOT / 'codes.txt').read_text(encoding='ascii').splitlines()
    check(len(rows) == N, 'number of codes')
    lists = [die(row, i) for i, row in enumerate(rows)]
    check(len(set(lists)) == N, 'duplicate lists')
    check(len(set(CHORDS)) == len(CHORDS) == 22, 'number of chords')
    check(all(0 <= a < N and 0 <= b < N and 2 <= (b-a) % N <= N-2
              for a, b in CHORDS), 'invalid chord')
    arcs = {(i, (i+1) % N) for i in range(N)} | set(CHORDS)
    for a, b in arcs:
        check(wins(lists[a], lists[b]) == 513, f'arc {a} -> {b}')
    return arcs


def families():
    # Index every arc of C by its tail. Two paths may share an endpoint.
    paths = [frozenset((a+t) % N for t in range((b-a) % N))
             for a, b in CHORDS]

    def visit(first, used, chosen, length):
        yield chosen, length
        # Increasing indices enumerate each admissible family exactly once.
        for j in range(first, len(CHORDS)):
            if used.isdisjoint(paths[j]):
                yield from visit(j+1, used | paths[j], chosen + (CHORDS[j],),
                                 length - len(paths[j]) + 1)

    yield from visit(0, frozenset(), (), N)


def reconstruct(chosen, length, arcs):
    nxt = dict(chosen)
    check(len(nxt) == len(chosen), 'repeated tail')
    start = chosen[0][0] if chosen else 0
    cycle = []
    a = start
    for _ in range(length):
        cycle.append(a)
        b = nxt.get(a, (a+1) % N)
        check((a, b) in arcs, f'missing arc {a} -> {b}')
        a = b
    check(a == start and len(set(cycle)) == length, f'not a cycle of length {length}')
    check(set(nxt).issubset(cycle), 'unused chord')
    return cycle


def main():
    arcs = check_graph()
    print(f'Verified {N} cycle arcs and 22 chords. Each has 513 wins.')
    witnesses = {}
    count = 0
    for chosen, k in families():
        count += 1
        if k not in witnesses or len(chosen) < len(witnesses[k]):
            witnesses[k] = chosen
    check(count == 7001, 'number of admissible families')
    check(set(witnesses) == set(range(3, N+1)), 'set of lengths')
    print(f'Verified {count} admissible families, including the empty set.')
    for k, chosen in witnesses.items():
        reconstruct(chosen, k, arcs)
    check(reconstruct(((6, 1750), (1750, 3)), 5, arcs) == [6, 1750, 3, 4, 5],
          'five-cycle in the example')
    print(f'Reconstructed a simple directed cycle of every length from 3 to {N}.')
    if len(sys.argv) > 1:
        k = int(sys.argv[1])
        check(3 <= k <= N, 'length outside the certified interval')
        chosen = witnesses[k]
        cycle = reconstruct(chosen, k, arcs)
        print('Chords:', chosen)
        print('Cycle indices, including return to start:', *cycle, cycle[0])


if __name__ == '__main__':
    main()
