# Nontransitive cycles of geometric dice

These Python programs verify the finite computations in Section 5.2 of the revised manuscript *Local fluctuations, majorization, and nontransitivity in cube tilings of Z^d* by Andrzej P. Kisielewicz ([arXiv:2611.09844](https://arxiv.org/abs/2611.09844)). The numbering below refers to the revision containing the section “Nontransitive cycles of geometric dice”.

In dimension five a single cycle of 1,751 distinct dice contains a cycle of every length from 3 to 1,751. For each shorter length, a closing arc joins the last die of a consecutive segment to its first die. Every arc used in these cycles has winning probability **513/1024**. The construction gives a lower bound on the maximum length.

## Run the checks

Use Python 3.9 or later with assertions enabled. Keep the scripts and data files in the same directory. Open a terminal there and run the commands below. On Windows, `py` can replace `python`. All checks use the Python standard library, local files and integer arithmetic.

| Command | What it checks |
| --- | --- |
| `python verify.py` | The complete certificate for Theorem 5.3 in dimension five |
| `python verify.py 3` | The same certificate, followed by the codes, lists and win matrix for a triangle |
| `python small.py` | Exhaustive enumeration in dimensions one through four for Proposition 5.2 |
| `python chords.py` | The 22-chord construction of Proposition 5.4 |
| `python pool.py` | Optional count of the vertices and arcs in the final search graph |

### Dimension five

The first command should print

```text
Verified 1751 distinct geometric dice and all 1751 successor arcs.
Verified 1748 closing chords. All lengths from 3 to 1751 occur.
Every certified arc has 513 strict wins out of 1024 comparisons.
```

For example, `python verify.py 3` selects indices 22, 23 and 24. Die 22 beats die 23, die 23 beats die 24, and die 24 beats die 22. Replace `3` by any length through `1751` to print the indices of another cycle. For lengths up to 10 the program also prints the codes, lists and win matrix.

- `codes.txt` contains 1,751 fleet codes in cyclic order, indexed from zero. Each row gives the 32 words of a code. Leading zeros are significant.
- `starts.txt` contains one pair `k a_k` for each length from 3 to 1,750. Read `k` successive rows of `codes.txt` beginning at index `a_k`, wrapping around at 1,751. For the full cycle start at zero.

For every code the program checks pairwise dichotomy of the words, computes the scores at all 32 shifts and sorts the scores to obtain the list. It checks that all lists are distinct. To compare two lists, it counts the ordered pairs of entries for which the first entry strictly exceeds the second. The denominator is 32 × 32 = 1,024, including ties.

### A pancyclic subgraph with 22 chords

Theorem 5.3 uses exactly one closing chord for each shorter cycle. Proposition 5.4 allows several chords on a cycle. The same 1,751 successor arcs together with a fixed set of 22 chords suffice for all lengths.

Run `python chords.py` with `verify.py` and `codes.txt` in the same directory. The program checks all 1,773 arcs, enumerates the 7,001 subsets whose replaced paths are pairwise arc-disjoint (including the empty subset), and reconstructs and checks a simple directed cycle of each length from 3 through 1,751.

Compare `python verify.py 5` and `python chords.py 5`. The first cycle uses the closing chord (18, 14). The second uses (6, 1750) and (1750, 3). The argument gives an upper bound of 22. The minimum remains undetermined.

### Dimensions one through four

Run `python small.py` without the `-O` flag. The program enumerates fleet codes up to coordinate reflections. Its binary encoding represents a letter by a pair of bits.

| | y = 0 | y = 1 |
| --- | ---: | ---: |
| b = 0 | 2 | 1 |
| b = 1 | 0 | 3 |

In the notation of Section 3.1, `p(u)_i = 2(1-b_i)`. Complementary letters have opposite first bits and equal second bits. The program chooses the vectors of second bits recursively and tests each new word against the preceding ones. Reflections set the second vector of the word with all first bits zero to zero. Each normalized code represents `2^d` labelled codes. The program checks representative lists independently by the window rule of Section 2.3.

| Dimension | Labelled codes | Distinct lists | Strict majority arcs | Minimal advantage arcs |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 2 | 1 | 0 | 0 |
| 2 | 12 | 2 | 0 | 0 |
| 3 | 744 | 14 | 2 | 2 |
| 4 | 5,541,744 | 2,969 | 95,768 | 33,141 |

Strict majority means more than half of the `4^d` comparisons are wins. Minimal advantage means exactly one win above half. In dimensions one through three the strict majority graph is acyclic. In dimension four it has five directed triangles and two directed cycles of length six. The program prints the cycles using zero-based indices in lexicographic order of the lists. The minimal advantage graph is acyclic in all four dimensions.

### Optional search graph check

`others.txt` holds 3,513 additional codes in the same format as `codes.txt`. Using both files, `pool.py` verifies that the final search graph has 5,264 distinct lists and 221,437 arcs with 513 wins, and that every vertex has an incoming and an outgoing arc. This is the slowest check.

The graph is the finite sample used in the search. The programs verify the supplied construction independently of the original randomized search. Only `verify.py`, `codes.txt` and `starts.txt` are needed to check Theorem 5.3.

## Acknowledgement

ChatGPT assisted with the arguments in Section 5.2, the search for cycles and the preparation of the verification programs.
