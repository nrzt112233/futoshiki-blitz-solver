#!/usr/bin/env python3
"""Futoshiki Blitz solver.

Reads a batch of Futoshiki puzzles (from /input/<id>.in in grading, else
stdin) and writes the solved grids (to /output/<id>.out in grading, else
stdout). Pure standard library.

Method: bitmask domains + queue-driven constraint propagation
(singleton elimination in rows/columns, inequality bound propagation)
with MRV backtracking search. Deterministic: values tried smallest first.
"""

import os
import sys

# ---------------------------------------------------------------- tables
# LOW[k]  = bitmask of values < (k+1)  (bits 0..k-1), for k = bit index
# HIGH[k] = bitmask of values > (k+1)  (bits k+1..N-1), per N
_LOW = [0] * 9
for _k in range(9):
    _LOW[_k] = (1 << _k) - 1


def _high_masks(n):
    full = (1 << n) - 1
    return [full & ~((1 << (k + 1)) - 1) for k in range(n)]


class Tables:
    __slots__ = ("n", "nn", "full", "peers", "ineq", "high")

    def __init__(self, n):
        self.n = n
        self.nn = n * n
        self.full = (1 << n) - 1
        self.high = _high_masks(n)
        peers = []
        for r in range(n):
            for c in range(n):
                ps = []
                base = r * n
                for cc in range(n):
                    if cc != c:
                        ps.append(base + cc)
                for rr in range(n):
                    if rr != r:
                        ps.append(rr * n + c)
                peers.append(tuple(ps))
        self.peers = peers
        self.ineq = None  # filled per puzzle: tuple per cell of (j, less)


_TABLES = {}


def get_tables(n):
    t = _TABLES.get(n)
    if t is None:
        t = Tables(n)
        _TABLES[n] = t
    return t


# ------------------------------------------------------------- propagation
def propagate(dom, queue, inq, peers, ineq, high):
    """Queue-driven propagation. queue holds cells whose domain shrank.
    Returns False on contradiction."""
    low = _LOW
    head = 0
    append = queue.append
    while head < len(queue):
        i = queue[head]
        head += 1
        inq[i] = 0
        d = dom[i]
        if d == 0:
            return False
        if d & (d - 1) == 0:  # singleton: eliminate from row/col peers
            for j in peers[i]:
                dj = dom[j]
                if dj & d:
                    nd = dj & ~d
                    if nd == 0:
                        return False
                    dom[j] = nd
                    if not inq[j]:
                        inq[j] = 1
                        append(j)
        # inequality bounds: min/max of this cell bound the neighbours
        lo = (d & -d).bit_length() - 1   # bit index of smallest value
        hi = d.bit_length() - 1          # bit index of largest value
        for j, less in ineq[i]:
            dj = dom[j]
            if less:  # cell i < cell j: j must exceed min(i)
                nd = dj & high[lo]
            else:     # cell i > cell j: j must stay below max(i)
                nd = dj & low[hi]
            if nd != dj:
                if nd == 0:
                    return False
                dom[j] = nd
                if not inq[j]:
                    inq[j] = 1
                    append(j)
    return True


def dfs(dom, n, nn, peers, ineq, high):
    """dom is already propagated. Returns solved dom list or None."""
    # find the unassigned cell with the fewest values (MRV)
    best = -1
    best_cnt = 99
    for i in range(nn):
        d = dom[i]
        c = d.bit_count()
        if c == 0:
            return None
        if c > 1 and c < best_cnt:
            best_cnt = c
            best = i
            if c == 2:
                # cannot do better than 2 without a full scan; keep
                # scanning cheaply only until a 2 is found? A 2 is the
                # minimum possible here, so stop.
                break
    if best < 0:
        return dom
    ineq_b = ineq
    peers_b = peers
    high_b = high
    d = dom[best]
    while d:
        bit = d & -d
        d ^= bit
        nd = dom[:]  # copy (C-level, fast)
        nd[best] = bit
        inq = bytearray(nn)
        inq[best] = 1
        if propagate(nd, [best], inq, peers_b, ineq_b, high_b):
            r = dfs(nd, n, nn, peers_b, ineq_b, high_b)
            if r is not None:
                return r
    return None


def solve_puzzle(n, grid, cons, tables):
    nn = tables.nn
    full = tables.full
    dom = [0] * nn
    for i in range(nn):
        g = grid[i]
        dom[i] = (1 << (g - 1)) if g else full
    ineq = [[] for _ in range(nn)]
    for a, b in cons:
        ineq[a].append((b, True))   # a < b
        ineq[b].append((a, False))  # b > a
    tables.ineq = tuple(tuple(x) for x in ineq)
    inq = bytearray(nn)
    queue = list(range(nn))
    for i in range(nn):
        inq[i] = 1
    if not propagate(dom, queue, inq, tables.peers, tables.ineq, tables.high):
        return None
    return dfs(dom, n, nn, tables.peers, tables.ineq, tables.high)


# ------------------------------------------------------------------- main
def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    in_path = None
    in_id = None
    try:
        names = sorted(os.listdir(in_dir))
        if names:
            in_id = names[0]
            in_path = os.path.join(in_dir, in_id)
    except OSError:
        pass
    if in_path is not None:
        with open(in_path, "rb") as f:
            data = f.read()
    else:
        data = sys.stdin.buffer.read()

    nums = list(map(int, data.split()))
    pos = 0
    t = nums[pos]
    pos += 1
    out_lines = []
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        nn = n * n
        grid = nums[pos:pos + nn]
        pos += nn
        cons = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            cons.append((r1 * n + c1, r2 * n + c2))
        tables = get_tables(n)
        sol = solve_puzzle(n, grid, cons, tables)
        if sol is None:
            # No solution (should not happen: every puzzle has one).
            # Emit the givens rather than crashing.
            sol = [(1 << (g - 1)) if g else 1 for g in grid]
        for r in range(n):
            base = r * n
            out_lines.append(
                " ".join(str(sol[base + c].bit_length()) for c in range(n))
            )
    text = "\n".join(out_lines) + "\n"
    if in_id is not None:
        os.makedirs(out_dir, exist_ok=True)
        stem = in_id.rsplit(".", 1)[0] if "." in in_id else in_id
        with open(os.path.join(out_dir, stem + ".out"), "w") as f:
            f.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
