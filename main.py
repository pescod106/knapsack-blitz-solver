"""0/1 Knapsack Blitz: exact solver, Python 3.13 stdlib only.

Reads the batch from /input/<id>.in, writes answers to /output/<id>.out.
Per case it picks the cheapest exact method the case's bounds allow:
  - every usable item fits  -> sum of values
  - n <= 30                 -> meet in the middle
  - otherwise               -> Pareto-frontier DP (list of non-dominated
                               (weight, value) pairs, merged item by item)
The frontier stays tiny on the graded distributions (bounded by the number
of distinct achievable weights, at most W+1 / total-value+1) and each step
is a tight list-comprehension / merge loop.
"""

import os
import sys
from bisect import bisect_right


def solve_case(items, W):
    """items: list of (weight, value) with 0 < weight <= W, value > 0.
    Returns the maximum total value within capacity W."""
    n = len(items)
    if n == 0 or W == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    if n <= 30:
        return _meet_in_middle(items, W)
    if n * W <= 2_000_000:
        return _cap_dp(items, W)
    if n * total_v <= 2_000_000:
        return _val_dp(items, W, total_v)
    return _frontier(items, W)


def _cap_dp(items, W):
    """DP over capacities: dp[c] = best value with capacity exactly c.
    Tight reversed loop; fastest when n*W is bounded (bound 1)."""
    dp = [0] * (W + 1)
    for wi, vi in items:
        d = dp
        for c in range(W, wi - 1, -1):
            nv = d[c - wi] + vi
            if nv > d[c]:
                d[c] = nv
    return dp[W]


def _val_dp(items, W, total_v):
    """DP over values: dp[v] = min weight achieving value v.
    Fastest when n*total_value is bounded (bound 2)."""
    INF = 1 << 62
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for wi, vi in items:
        d = dp
        for v in range(total_v, vi - 1, -1):
            nw = d[v - vi] + wi
            if nw < d[v]:
                d[v] = nw
    ans = 0
    for v in range(total_v, -1, -1):
        if dp[v] <= W:
            ans = v
            break
    return ans


def _meet_in_middle(items, W):
    half = len(items) // 2
    left = _subsets(items[:half], W)
    right = _subsets(items[half:], W)
    # right: sort by weight, keep prefix-max of value (dominance-pruned)
    right.sort()
    rw = []
    rv = []
    best = -1
    for w, v in right:
        if v > best:
            best = v
            rw.append(w)
            rv.append(v)
    ans = 0
    for w, v in left:
        rem = W - w
        i = bisect_right(rw, rem) - 1
        if i >= 0:
            tot = v + rv[i]
            if tot > ans:
                ans = tot
    return ans


def _subsets(items, W):
    subs = [(0, 0)]
    for wi, vi in items:
        subs += [(w + wi, v + vi) for (w, v) in subs if w + wi <= W]
    return subs


def _frontier(items, W):
    # fw/fv: frontier weights/values, weights strictly increasing,
    # values strictly increasing (no pair dominated by a lighter one).
    fw = [0]
    fv = [0]
    for wi, vi in items:
        # new pairs from the current frontier (weights ascending, so break
        # as soon as the shifted weight exceeds W)
        nw = []
        nv = []
        for w0, v0 in zip(fw, fv):
            w1 = w0 + wi
            if w1 > W:
                break
            nw.append(w1)
            nv.append(v0 + vi)
        if not nw:
            continue
        # merge fw/fv with nw/nv (both weight-sorted), pruning dominated
        # pairs in a single pass: keep a pair only if its value beats every
        # lighter pair's value.
        mfw = []
        mfv = []
        i = 0
        j = 0
        nf = len(fw)
        nn = len(nw)
        best = -1
        while i < nf or j < nn:
            if j >= nn or (i < nf and fw[i] <= nw[j]):
                w = fw[i]
                v = fv[i]
                i += 1
            else:
                w = nw[j]
                v = nv[j]
                j += 1
            if v > best:
                # same weight as previous kept pair: keep the larger value
                if mfw and mfw[-1] == w:
                    if v > mfv[-1]:
                        mfv[-1] = v
                        best = v
                    continue
                best = v
                mfw.append(w)
                mfv.append(v)
        fw = mfw
        fv = mfv
    return fv[-1]


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    if not names:
        return
    name = names[0]
    case_id = name[:-3]
    with open(os.path.join(in_dir, name), "rb") as fh:
        nums = list(map(int, fh.read().split()))
    out = []
    p = 0
    t = nums[p]
    p += 1
    for _ in range(t):
        n = nums[p]
        W = nums[p + 1]
        p += 2
        items = []
        for _ in range(n):
            w = nums[p]
            v = nums[p + 1]
            p += 2
            if w <= W and v > 0:
                items.append((w, v))
        out.append(str(solve_case(items, W)))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, case_id + ".out"), "w") as fh:
        fh.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
