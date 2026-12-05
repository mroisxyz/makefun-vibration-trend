#!/usr/bin/env python3
"""Vibration trend classification and onset estimation.

Reads one JSON line per case from $MAKEFUN_INPUT_DIR (default /input)
({"timestamps": [...], "values": [...]}) and writes
{"label": ..., "onset_time": ...} to $MAKEFUN_OUTPUT_DIR (default /output),
same stem as the input file.
"""
import json
import math
import os
import sys
from bisect import bisect_left, bisect_right

MIN_ACTIVE = 15          # rule A
MIN_SPAN = 14.0          # rule B


def median(xs):
    if not xs:
        return 0.0
    s = sorted(xs)
    n = len(s)
    if n % 2:
        return s[n // 2]
    return 0.5 * (s[n // 2 - 1] + s[n // 2])


def percentile(xs, q):
    s = sorted(xs)
    n = len(s)
    if n == 1:
        return s[0]
    pos = q * (n - 1)
    lo = int(math.floor(pos))
    hi = min(n - 1, lo + 1)
    frac = pos - lo
    return s[lo] * (1 - frac) + s[hi] * frac


def rolling_percentile(y, w, q):
    n = len(y)
    h = w // 2
    return [percentile(y[max(0, i - h):min(n, i + h + 1)], q) for i in range(n)]


def rolling_median(y, w):
    return rolling_percentile(y, w, 0.5)


def floor_threshold(v):
    """Separate low inactive floor readings from active ones.

    Finds the widest multiplicative gap among the lower values of the
    distribution; a gap of at least 3x is the floor/operating boundary.
    Returns None when no such gap exists (every reading is active).
    """
    sv = sorted(x for x in v if x > 0)
    if len(sv) < 4:
        return None
    limit = max(3, int(0.6 * len(sv)))
    best_ratio = 0.0
    for i in range(min(limit, len(sv) - 1)):
        a, b = sv[i], sv[i + 1]
        if a <= 0:
            continue
        r = b / a
        if r > best_ratio:
            best_ratio = r
            if r >= 3.0:
                thr = math.sqrt(a * b)
    if best_ratio < 3.0:
        return None
    return thr


def runs_above(flags):
    """[(start, end_exclusive)] of consecutive True flags."""
    out = []
    i = 0
    n = len(flags)
    while i < n:
        if flags[i]:
            j = i
            while j < n and flags[j]:
                j += 1
            out.append((i, j))
            i = j
        else:
            i += 1
    return out


def crossing(ta, E, target, runs, prefer):
    """Interpolated first crossing of `target` for the run nearest `prefer`."""
    if not runs:
        return ta[prefer]
    run = min(runs, key=lambda r: (0 if r[0] <= prefer < r[1] else 1,
                                  min(abs(r[0] - prefer), abs(r[1] - 1 - prefer))))
    i0 = run[0]
    if i0 == 0 or E[i0] == E[i0 - 1]:
        return ta[i0]
    frac = (target - E[i0 - 1]) / (E[i0] - E[i0 - 1])
    frac = min(1.0, max(0.0, frac))
    return ta[i0 - 1] + frac * (ta[i0] - ta[i0 - 1])


def solve_one(t, v):
    n = len(t)
    thr = floor_threshold(v)
    if thr is None:
        act = list(range(n))
    else:
        act = [i for i in range(n) if v[i] > thr]
    ta = [t[i] for i in act]
    va = [v[i] for i in act]
    na = len(ta)

    # Rules A and B take precedence regardless of shape.
    if na < MIN_ACTIVE:
        return "insufficient_data", None
    if ta[-1] - ta[0] < MIN_SPAN:
        return "insufficient_data", None

    y = [math.log(x if x > 0 else 1e-9) for x in va]
    w = 9 if na >= 25 else (7 if na >= 12 else 5)
    E = rolling_percentile(y, w, 0.8)   # upper envelope: the operating level
    ymid = rolling_median(y, w)
    mad = median([abs(E[i] - ymid[i]) for i in range(na)])
    sigma = 1.4826 * mad if mad > 0 else 0.05
    eff = max(4.0 * sigma, 0.15)
    B = max(8, na // 5)

    # --- spike first: an excursion of the envelope above both time-neighbourhoods ---
    pk = E.index(max(E))
    diffs = [abs(E[i + 1] - E[i]) for i in range(na - 1)]
    madd = median(diffs)
    sigma_r = 1.4826 * madd / math.sqrt(2) if madd > 0 else 0.05
    tw = 0.25 * (ta[-1] - ta[0])
    K = max(8, na // 6)
    hiE = percentile(E, 0.85)
    cand = [i for i in range(na) if E[i] >= hiE]
    if len(cand) > 60:
        cand = cand[::max(1, len(cand) // 60)][:60]
    cand = sorted(set(cand) | {pk})
    best = -1e9
    best_i = pk
    best_pre = best_post = median(E)
    for i in cand:
        ti = ta[i]
        a = bisect_left(ta, ti - tw, 0, i)
        if i - a < K:
            a = max(0, i - K)
        b = bisect_right(ta, ti + tw, i + 1, na)
        if b - (i + 1) < K:
            b = min(na, i + 1 + K)
        if i - a < 5 or b - (i + 1) < 5:
            continue
        mp = median(E[a:i])
        mq = median(E[i + 1:b])
        sc = E[i] - max(mp, mq)
        if sc > best:
            best, best_i, best_pre, best_post = sc, i, mp, mq
    is_spike = (best > max(3.0 * sigma_r, 0.25) and
                (best_post - best_pre) < 0.65 * best and
                abs(best_post - best_pre) < 0.6 * best)

    # --- changepoint for step / rise / no_change (prefix sums: O(n)) ---
    lo = max(6, na // 8)
    hi = na - max(6, na // 8)
    pref = [0.0] * (na + 1)
    for i in range(na):
        pref[i + 1] = pref[i] + ymid[i]
    tot = pref[na]
    c = lo
    delta = 0.0
    for i in range(lo, hi):
        d = (tot - pref[i]) / (na - i) - pref[i] / i
        if d > delta:
            delta = d
            c = i
    Lpre = pref[c] / c
    Lpost = (tot - pref[c]) / (na - c)
    if not is_spike and delta < eff:
        return "no_change", None

    q = max(2, na // 10)
    last = median(E[-q:])
    prev = median(E[-2 * q:-q])
    is_rise = (not is_spike and
               (last - prev) > 0.12 * delta and
               (max(E) - last) < 0.25 * delta)

    if is_spike:
        label = "spike_recovery"
        target = max(best_pre, best_post) + 0.15 * best
        prefer = best_i
    elif is_rise:
        label = "sustained_rise"
        target = Lpre + 0.12 * (max(E) - Lpre)
        prefer = c
    else:
        label = "step_stable"
        target = Lpre + 0.5 * (Lpost - Lpre)
        prefer = c

    runs = runs_above([e > target for e in E])
    onset = crossing(ta, E, target, runs, prefer)
    onset = min(max(onset, ta[0]), ta[-1])

    # Rule C: a clear upward departure only at the very end.
    pre_t = [x for x in ta if x < onset]
    post_t = [x for x in ta if x >= onset]
    if len(post_t) <= 5 and pre_t:
        mid = 0.5 * (pre_t[-1] + post_t[0])
        if ta[-1] - mid < 7.0:
            return "insufficient_data", None

    # Confirmation: >=6 active readings strictly before onset spanning >=10 d,
    # and >=7 at or after it spanning >=14 d.
    pre_span = (onset - ta[0]) if pre_t else 0.0
    post_span = (ta[-1] - onset) if post_t else 0.0
    confirmed = (len(pre_t) >= 6 and pre_span >= 10.0 and
                 len(post_t) >= 7 and post_span >= 14.0)
    if not confirmed:
        return "insufficient_data", None

    return label, round(onset, 4)


def process_file(path, out_dir):
    stem = os.path.splitext(os.path.basename(path))[0]
    with open(path, "r", encoding="utf-8") as f:
        line = f.readline()
    data = json.loads(line)
    t = data.get("timestamps") or []
    v = data.get("values") or []
    if len(t) != len(v) or not t:
        ans = {"label": "insufficient_data", "onset_time": None}
    else:
        label, onset = solve_one(t, v)
        ans = {"label": label, "onset_time": onset}
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, stem + ".out"), "w", encoding="utf-8") as f:
        f.write(json.dumps(ans, separators=(",", ":")) + "\n")


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
    for name in names:
        process_file(os.path.join(in_dir, name), out_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main())
