# IDEA — exact minimum vertex cover for N ≤ 40, T ≤ 64

## Reformulation

For any graph, the complement of a minimum vertex cover is a maximum
independent set, so `answer = N − α(G)`. The independent-set side is
the better one to search: pendant vertices are forced into it, and the
colouring bound below is tight exactly where the cover side is awkward
(dense graphs have tiny independent sets; sparse graphs reduce away).

## Reductions (kernelisation step)

Applied repeatedly to the remaining vertex mask, before any branching:

- **Degree 0**: an isolated vertex belongs to some maximum independent
  set. Take it (+1), delete it.
- **Degree 1**: let `v` be a leaf with neighbour `u`. Some maximum
  independent set contains `v`: if one contains `u` instead, swap `u`
  for `v` (v's only neighbour is u, so independence is preserved and
  the size is unchanged); if it contains neither, adding `v` grows it.
  Take `v` (+1), delete `v` and `u`.

Each step deletes at least one vertex, so this terminates, and the
count accumulated plus α of the remainder equals α of the original.
Trees and forests reduce to nothing; planted/reducible graphs lose
their pendant fringe before branching. (Degree-2 folding was
considered and dropped: at N ≤ 40 the colouring bound already closes
paths, cycles and grids at or near the root — a cycle's clique cover
by edges is exact — so folding's bookkeeping would cost more time
than it saves.)

The remainder (minimum degree ≥ 2) is split into connected components
by bitmask flood fill; α is additive over components, and small
components are exponentially cheaper than the whole.

## Branch and bound on the complement

A maximum independent set of a component is a maximum clique in the
complement graph. This is the classic Tomita MCQ scheme, with every
vertex set a Python-int bitmask (≤ 40 bits, so set intersection,
difference and population count are single big-int operations):

- Vertices are relabelled by ascending degree in G — descending degree
  in the complement — so the greedy colouring meets high-degree
  complement vertices first and produces fewer colours. Regular
  components on vertices `0..k−1` skip relabelling: complement masks
  are `full ^ adj[i] ^ (1<<i)` directly.
- A greedy clique (repeatedly take a candidate with most complement
  neighbours left) seeds the incumbent lower bound.
- `expand(mask, depth)` greedily colours the complement graph on
  `mask`. A colour class is independent in the complement, i.e. a
  clique in G; a clique of the complement meets each class at most
  once, so if the first `i+1` coloured vertices use `c` colours, any
  clique inside them has size ≤ `c`. Candidates are tried in reverse
  colour order; the loop returns as soon as `depth + colour ≤ best`,
  since earlier candidates have no larger colour. Trying vertex `v`
  recurses on `mask ∩ N_complement(v)` (the vertices that can still
  extend the clique) and then removes `v` from `mask`, so each clique
  is generated once and no branch that could beat the incumbent is
  pruned — the search is exact.

Why this bound is strong on the expected inputs: on dense graphs the
complement is sparse, cliques are tiny and colour numbers are small;
on sparse/bipartite graphs colour classes are edges of G, so the bound
is `k − (greedy matching size)`, close to α by Kőnig's theorem; on
random regular graphs (the hard core) the colouring bound still cuts
the tree to a size that runs in about a millisecond per graph.

## Complexity

Worst case is exponential in the component size (the problem is
NP-hard), bounded by the number of maximal-clique-like nodes the
colouring bound cannot prune; memory is O(N) masks plus recursion
depth ≤ α(G) ≤ 40. Parsing is one C-speed `map(int, data.split())`
over the file plus one bit-OR per edge line, so duplicated edges
(which the brief allows, up to 1,560 lines for K40 listed twice) cost
only their parse. Measured locally (Python 3.12, this VM): the
practice batch (38 random regular graphs, N=40) runs end to end in
~66 ms including interpreter start; synthetic 64-graph batches of the
hardest shapes (random 4–6-regular, circulant) solve in ~30–95 ms of
solver time — far inside the 1.9 s hidden-test cap, with the margin
intended to convert into CPU-time ranking rather than mere survival.

## Correctness checks performed

- All three public examples reproduce the reference outputs byte for
  byte (brief example, 64 edge cases, practice batch).
- 4,000 random graphs (N ≤ 16, densities 0–1) checked against
  brute-force subset enumeration of α(G); plus structured families
  (path/cycle/star/complete, N=3..14) and hand-checked edge cases
  (empty graph, K40, P40, star, C40, disjoint triangles).
