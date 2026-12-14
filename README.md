# minimum-vertex-cover-kernel

[![make.fun](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/WaterRainCat/minimum-vertex-cover-kernel/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/WaterRainCat/minimum-vertex-cover-kernel/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

An entry for the make.fun **Minimum Vertex Cover: Fast Exact Graph
Kernel** bounty: for every graph in a batch (up to 64 graphs, up to 40
vertices each), print the size of a minimum vertex cover, exactly and
as fast as possible.

## Algorithm

Minimum vertex cover = N − maximum independent set, so the program
solves the independent-set side, which is where the reductions and the
bound are strongest:

1. **Parse** the whole batch with one `map(int, data.split())` and build
   neighbour bitmasks (Python ints). Repeated or reversed edge lines
   collapse into the same bit, so duplicates cost nothing extra.
2. **Degree-0/1 reductions**: an isolated vertex is always in some
   maximum independent set; for a leaf, some maximum independent set
   contains the leaf, so take it and drop both endpoints. This alone
   solves trees, forests and pendant-heavy graphs.
3. **Split** what remains into connected components and solve each one
   separately.
4. **Branch and bound**: a maximum independent set of a component is a
   maximum clique in its complement graph. Vertices are relabelled by
   ascending degree (descending degree in the complement), a greedy
   clique seeds the lower bound, and a Tomita-style search branches on
   candidates in reverse greedy-colouring order. A colour class of the
   complement is a clique of the original graph, so a clique meets each
   class at most once and the colour number bounds any completion —
   the branch is pruned as soon as it cannot beat the incumbent. All
   set operations are single big-int bit operations on ≤40-bit masks.

See `IDEA.md` for the correctness argument and complexity discussion.

## Run

The program reads the single batch file in `/input` (`<id>.in`) and
writes one integer per graph, in input order, to `/output/<id>.out`:

```sh
python3 -P -s main.py
```

Set `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` to use different
directories (as the local grader's process driver does):

```sh
mkdir -p /tmp/in /tmp/out
printf '3\n5 5\n0 1\n1 2\n2 3\n3 4\n4 0\n4 6\n0 1\n0 2\n0 3\n1 2\n1 3\n2 3\n4 3\n0 1\n1 2\n2 3\n' > /tmp/in/sample.in
MAKEFUN_INPUT_DIR=/tmp/in MAKEFUN_OUTPUT_DIR=/tmp/out python3 -P -s main.py
cat /tmp/out/sample.out   # 3, 3, 2
```

Input format: line 1 is T (1–64 graphs); each graph is a line `N M`
(1 ≤ N ≤ 40) followed by M lines `u v`. Edges are undirected and may be
listed more than once. Standard library only.
