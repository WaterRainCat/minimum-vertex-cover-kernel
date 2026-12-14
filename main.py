"""Exact minimum vertex cover size for a batch of graphs (N <= 40).

Reads the single batch file in $MAKEFUN_INPUT_DIR (default /input) and
writes one integer per graph, in input order, to the matching .out file
in $MAKEFUN_OUTPUT_DIR (default /output).

Method: minimum vertex cover = N - maximum independent set.  The
independent-set problem is solved exactly per connected component after
degree-0/1 reductions, as a maximum clique in the complement graph with
a greedy-colouring branch and bound over Python-int bitmasks.
"""

import os


def _component_mis(adj, comp):
    """Size of a maximum independent set of the induced subgraph on comp.

    adj[v] is the neighbour bitmask of v in the whole graph; comp is the
    component's vertex bitmask.  Assumes minimum degree >= 2 in comp.
    """
    verts = []
    m = comp
    while m:
        lsb = m & -m
        verts.append(lsb.bit_length() - 1)
        m ^= lsb
    k = len(verts)
    if k == 1:
        return 1
    # Relabel by ascending degree inside the component: low indices are
    # the highest-degree vertices of the complement graph, which makes
    # the greedy colouring below produce tighter bounds.
    degs = [(adj[v] & comp).bit_count() for v in verts]
    if min(degs) == k - 1:  # a clique: independent set of size 1
        return 1
    full = (1 << k) - 1
    # cadj[i]: neighbours of i in the complement graph (new labels).
    if comp == full and min(degs) == max(degs):
        # Regular graph on vertices 0..k-1: relabelling changes
        # nothing, so complement masks come straight from adj.
        cadj = [full ^ adj[i] ^ (1 << i) for i in range(k)]
    else:
        order = sorted(range(k), key=degs.__getitem__)
        verts = [verts[i] for i in order]
        pos = [0] * comp.bit_length()
        for i, v in enumerate(verts):
            pos[v] = i
        cadj = [0] * k
        for i, v in enumerate(verts):
            nb = adj[v] & comp
            t = 0
            while nb:
                lsb = nb & -nb
                t |= 1 << pos[lsb.bit_length() - 1]
                nb ^= lsb
            cadj[i] = full ^ t ^ (1 << i)

    # Greedy clique in the complement (lower bound): repeatedly take a
    # vertex with most complement-neighbours still available.
    best = 0
    cand = full
    while cand:
        bv = -1
        bd = -1
        c = cand
        while c:
            lsb = c & -c
            v = lsb.bit_length() - 1
            d = (cadj[v] & cand).bit_count()
            if d > bd:
                bd = d
                bv = v
            c ^= lsb
        best += 1
        cand &= cadj[bv]

    def expand(mask, depth):
        nonlocal best
        # Greedy colouring of the complement graph restricted to mask.
        # A colour class is independent in the complement (a clique in
        # the original graph), so a clique meets each class at most
        # once and colours[i] bounds any clique inside verts[:i + 1].
        verts_c = []
        colors = []
        p = mask
        color = 0
        while p:
            color += 1
            q = p
            while q:
                lsb = q & -q
                v = lsb.bit_length() - 1
                verts_c.append(v)
                colors.append(color)
                p ^= lsb
                q &= ~cadj[v]
                q ^= lsb
        for i in range(len(verts_c) - 1, -1, -1):
            if depth + colors[i] <= best:
                return
            v = verts_c[i]
            new_mask = mask & cadj[v]
            if new_mask:
                expand(new_mask, depth + 1)
            elif depth + 1 > best:
                best = depth + 1
            mask ^= 1 << v

    expand(full, 0)
    return best


def _mis(adj, n):
    """Size of a maximum independent set; adj holds neighbour bitmasks."""
    mask = (1 << n) - 1
    count = 0
    # Degree-0/1 reductions: an isolated vertex is always taken; for a
    # leaf, some maximum independent set contains the leaf (swap its
    # neighbour out), so take the leaf and drop both endpoints.
    while mask:
        reduced = False
        m = mask
        while m:
            lsb = m & -m
            v = lsb.bit_length() - 1
            nb = adj[v] & mask
            if not nb:
                count += 1
                mask ^= lsb
                reduced = True
                break
            if not nb & (nb - 1):  # exactly one neighbour
                count += 1
                mask &= ~(lsb | nb)
                reduced = True
                break
            m ^= lsb
        if not reduced:
            break
    # Solve each remaining connected component separately.
    while mask:
        seed = mask & -mask
        comp = seed
        frontier = seed
        while frontier:
            nxt = 0
            f = frontier
            while f:
                lsb = f & -f
                nxt |= adj[lsb.bit_length() - 1]
                f ^= lsb
            frontier = nxt & mask & ~comp
            comp |= frontier
        mask ^= comp
        count += _component_mis(adj, comp)
    return count


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    with open(os.path.join(in_dir, name), "rb") as fh:
        nums = list(map(int, fh.read().split()))
    answers = []
    pos = 1
    for _ in range(nums[0]):
        n = nums[pos]
        m = nums[pos + 1]
        pos += 2
        adj = [0] * n
        end = pos + 2 * m
        for i in range(pos, end, 2):
            u = nums[i]
            v = nums[i + 1]
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        pos = end
        answers.append(str(n - _mis(adj, n)))
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
