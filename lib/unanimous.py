"""The exact unanimous-correction frontier, for groups of every size (Appendix C.3 of the
paper, "Search for unanimous correction").

The rule. A group is a default model d and a panel S of at least two other models. On
each query, the group gives the answer of d, unless every member of the panel S gives
the same answer, in which case the group gives that answer. No-parse is a fifth output that is
always wrong: if every member of S gives no-parse, the group gives no-parse and errs.
The price of a group is the sum of the prices of its members. Single models are also
on the frontier.

The models of a market include the four constant rules at price zero (lib/data.py). A
constant rule on the panel restricts the correction to one letter: with "always B" in S,
the group overrides d only on queries where every other member of S answers B.

Counting the errors of a group. Let A(S) be the queries on which every member of S gives
the correct answer, and let B(S) be the queries on which every member of S gives the
same wrong answer. The group is correct on A(S), wrong on B(S), and on every other query
it is wrong exactly when d is. The answers of each model are stored as one list of bits
per output (A-D and no-parse), so A(S) and B(S) are bitwise ANDs and every count is a
count of 1 bits.

The search follows the numbered steps of Appendix C.3:
  1. Sort the models by their number of errors, fewest first.
  2. Start the list of best groups with every single model and every group with exactly
     two models in S.
  3. Visit the sets S depth first, extending a set only by models that come after all
     of its members in the sorted order.
  4. At each S with at least two models, count the errors of the group for every
     default d not in S, and add a group to the list if it has fewer errors than every
     group on the list that costs at most as much (the best known error at its price).
  5. For each candidate k that could still be added to S and each default d, bound
     from below the errors of every group with default d and a set containing S and k:
       a  the queries outside A(S) on which d errs;
       b  the queries in A(S) on which both d and k err;
       c  the queries on which d is correct but every member of S and every candidate
          that the larger set could contain give the same wrong answer.
     For each d, sort the candidates by term b; if i is the last position among the
     candidates the larger set adds, the set errs on at least b_i queries of type b,
     and term c needs agreement only from the first i candidates (c_i). The bound is
     a + min over positions i at or after the position of k of (b_i + c_i).
  6. Such a group costs at least price(S) + price(d) + price(k). If for every d the
     bound is at least the best known error at that price, drop k.
  7. Dropping candidates can only increase term c, so repeat 5 and 6 until no more
     candidates are dropped.
  8. Extend S by each remaining candidate in turn.

Parallel run. The search below each pair of first members of S is an independent task,
run on up to 16 processes. Each task starts with the best groups found so far by all
tasks, and adds the ones it finds. All of them are real groups, so every bound stays
valid. Every group on the final list is recounted query by query from the rule.

Used by scripts/compute_frontiers.py. checks/check_unanimous_small.py compares the
result with checking every group on small sets of models.
"""
from __future__ import annotations

import bisect
import os
import time
from multiprocessing import Pool

import numpy as np

from .data import K, NOPARSE, OPTIONS, load_market


def bits(mask_2d):
    """(n, k) bool -> (k, words) uint64, one bit per question."""
    n = mask_2d.shape[0]
    pad = (-n) % 64
    b = np.packbits(np.pad(mask_2d, ((0, pad), (0, 0))).T, axis=1, bitorder="little")
    return np.ascontiguousarray(b).view(np.uint64)


def pop(a):
    return np.bitwise_count(a).sum(axis=-1)


class Frontier:
    """The list of best groups: (price, errors) pairs sorted by price, errors strictly falling."""

    def __init__(self):
        self.cost, self.err, self.group = [], [], []

    def best(self, budget):
        i = bisect.bisect_right(self.cost, budget)
        return self.err[i - 1] if i else np.inf

    def best_many(self, budgets):
        fe = np.r_[np.inf, np.asarray(self.err, dtype=float)]
        return fe[np.searchsorted(np.asarray(self.cost), budgets, side="right")]

    def offer(self, cost, err, group):
        if err >= self.best(cost):
            return
        i = bisect.bisect_left(self.cost, cost)
        j = i
        while j < len(self.cost) and self.err[j] >= err:
            j += 1
        self.cost[i:j], self.err[i:j], self.group[i:j] = [cost], [err], [group]


def rule_errors(pred, truth, d, panel):
    """The number of errors of one group, counted query by query from the rule."""
    if not panel:
        out = pred[:, d]
    else:
        pp = pred[:, panel]
        agree = (pp == pp[:, :1]).all(axis=1)          # agreeing on no-parse counts too
        out = np.where(agree, pp[:, 0], pred[:, d])
    return int(((out != truth) | (out == NOPARSE)).sum())


class Market:
    """The bit tables of one market, models reordered by accuracy (best first).
    subset: optional list of model indices to keep (used by the brute-force check)."""

    def __init__(self, day, subset=None, bmax=None):
        mk = load_market(day)
        if subset is not None:
            subset = list(subset)
            mk = dict(mk, pred=mk["pred"][:, subset], costs=mk["costs"][subset],
                      models=mk["models"][subset], wrong=mk["wrong"][:, subset],
                      err=mk["err"][subset])
        self.mk = mk
        self.order = np.argsort(mk["wrong"].sum(axis=0), kind="stable")
        o = self.order
        self.m = len(o)
        self.cs = mk["costs"].astype(np.int64)[o]
        self.bmax = int(self.cs.max()) if bmax is None else int(bmax)
        # one row per answer option, A-D and no-parse (never the correct answer)
        self.A = np.stack([bits(mk["pred"][:, o] == l) for l in range(OPTIONS)], axis=1)  # (m, 5, w)
        self.T = bits(np.stack([mk["truth"] == l for l in range(OPTIONS)], axis=1))         # (5, w)
        self.W = bits(mk["wrong"][:, o])                                              # (m, w)
        self.allq = bits(np.ones((mk["n"], 1), bool))[0]

    def agree_of(self, S):
        ag = np.broadcast_to(self.allq, (OPTIONS, len(self.allq))).copy()
        for k in S:
            ag &= self.A[k]
        return ag


def evaluate(M, F, S, cost, agree, right):
    """Step 4: count the errors of the group with set S for every default, and update the list F."""
    wrongset = np.bitwise_or.reduce(agree & ~M.T, axis=0)
    e_all = pop(wrongset) + pop(M.W & ~(right | wrongset))
    c_all = cost + M.cs
    notS = np.ones(M.m, bool); notS[list(S)] = False
    for d in np.flatnonzero(notS & (c_all <= M.bmax) & (e_all < F.best_many(c_all))):
        F.offer(int(c_all[d]), int(e_all[d]), (int(d), tuple(S)))


def prune(M, F, S, cost, agree, right, cand):
    """The candidates that survive the test of steps 5 to 7 (see the module docstring)."""
    def once(cand):
        notS = np.ones(M.m, bool); notS[list(S)] = False
        cand_and = np.bitwise_and.reduce(M.A[cand], axis=0)
        floorset = np.bitwise_or.reduce(agree & cand_and & ~M.T, axis=0)
        floor = pop(floorset & ~M.W)
        base = pop(M.W & ~right)
        c_lo = cost + M.cs + M.cs[cand].min()
        alive = np.flatnonzero(notS & (c_lo <= M.bmax) & (base + floor < F.best_many(c_lo)))
        if len(alive) == 0:
            return cand[:0]
        loss = pop((M.W[alive] & right)[:, None, :] & M.W[cand][None, :, :])   # (D, Kc)
        rank = np.argsort(loss, axis=1, kind="stable")
        ls = np.take_along_axis(loss, rank, axis=1)
        P = np.bitwise_and.accumulate(M.A[cand][rank], axis=1) & agree[None, None] & ~M.T[None, None]
        harm = pop(np.bitwise_or.reduce(P, axis=2) & ~M.W[alive][:, None, :])  # (D, Kc)
        sm = np.minimum.accumulate((ls + harm)[:, ::-1], axis=1)[:, ::-1]
        lb = np.empty_like(sm)
        np.put_along_axis(lb, rank, base[alive][:, None] + sm, axis=1)
        c_dk = cost + M.cs[alive][:, None] + M.cs[cand][None, :]
        ok = (c_dk <= M.bmax) & (alive[:, None] != cand[None, :]) & \
             (lb < F.best_many(c_dk.ravel()).reshape(c_dk.shape))
        return cand[ok.any(axis=0)]

    if len(cand) == 0:
        return cand
    new = once(cand)
    while 0 < len(new) < len(cand):
        cand, new = new, once(new)
    return new


def search(M, F, S, cost, agree, cand, counter):
    """The depth-first search below set S (steps 4 to 8)."""
    counter[0] += 1
    right = np.bitwise_or.reduce(agree & M.T, axis=0)
    if len(S) >= 2:
        evaluate(M, F, S, cost, agree, right)
    if len(cand) == 0:
        return
    cand = prune(M, F, S, cost, agree, right, cand)
    for i, k in enumerate(cand):
        search(M, F, S + (int(k),), cost + M.cs[k], agree & M.A[k], cand[i + 1:], counter)


def seed(M):
    """Step 2: every single model and every group with exactly two models in S."""
    F = Frontier()
    for j in range(M.m):
        F.offer(int(M.cs[j]), int(pop(M.W[j])), (j, ()))
    for i in range(M.m):
        for j in range(i + 1, M.m):
            ag = M.A[i] & M.A[j]
            evaluate(M, F, (i, j), int(M.cs[i] + M.cs[j]), ag,
                     np.bitwise_or.reduce(ag & M.T, axis=0))
    return F


_M, _F = None, None


def _init(day, subset, seed_groups, bmax=None):
    global _M, _F
    _M = Market(day, subset, bmax)
    _F = Frontier()
    for c, e, g in seed_groups:
        _F.offer(c, e, g)


def _task(args):
    S, cand, known = args
    for c, e, g in known:                     # the best groups found so far by any worker
        _F.offer(c, e, g)
    counter = [0]
    search(_M, _F, S, int(_M.cs[list(S)].sum()), _M.agree_of(S), np.array(cand, dtype=np.int64), counter)
    return counter[0], list(zip(_F.cost, _F.err, _F.group))


def frontier(day, procs=None, log=print, start_groups=None, subset=None, bmax=None):
    """Exact unanimous-correction frontier of one market, as a list of dicts
    (cost_units, errors, group_size, default_model, panel_models).

    start_groups: optional list of groups (default model name, names of the panel models) to
    start from, e.g. a frontier saved earlier. Each is recounted here from the rule
    before use, so it only speeds up the cuts; the search still proves that nothing
    better exists at any budget. subset: optional model indices to restrict to.
    bmax: the largest budget searched (default: the most expensive single model's
    price, as in the paper's frontier figures)."""
    procs = procs or min(16, os.cpu_count() or 1)
    t0 = time.time()
    M = Market(day, subset, bmax)
    F = seed(M)
    if start_groups:
        pos = {name: i for i, name in enumerate(np.asarray(M.mk["models"])[M.order])}
        for dname, onames in start_groups:
            d, S = pos[dname], tuple(sorted(pos[p] for p in onames))
            dd, panel = int(M.order[d]), [int(M.order[j]) for j in S]
            F.offer(int(M.cs[[d, *S]].sum()),
                    rule_errors(M.mk["pred"], M.mk["truth"], dd, panel), (d, S))
    seed_groups = list(zip(F.cost, F.err, F.group))
    # tasks: every pair of first panel members that survives the root and first-level tests
    tasks = []
    root = np.arange(M.m)
    agree0 = M.agree_of(())
    cand0 = prune(M, F, (), 0, agree0, np.bitwise_or.reduce(agree0 & M.T, axis=0), root)
    for a, i in enumerate(cand0):
        ag = agree0 & M.A[i]
        c1 = prune(M, F, (int(i),), int(M.cs[i]), ag, np.bitwise_or.reduce(ag & M.T, axis=0), cand0[a + 1:])
        for b, j in enumerate(c1):
            tasks.append(((int(i), int(j)), c1[b + 1:].tolist()))
    log(f"{day}: {M.m} models, seed {len(seed_groups)} groups, {len(tasks)} tasks "
        f"({time.time() - t0:.0f}s)")
    # Keep `procs` tasks in flight; each new task carries the best groups found so far.
    nodes, done, nxt, pending = 0, 0, 0, set()
    with Pool(procs, initializer=_init, initargs=(day, subset, seed_groups, bmax)) as pool:
        while done < len(tasks):
            while nxt < len(tasks) and len(pending) < procs:
                S, cand = tasks[nxt]
                pending.add(pool.apply_async(_task, ((S, cand, list(zip(F.cost, F.err, F.group))),)))
                nxt += 1
            ready = [r for r in pending if r.ready()]
            if not ready:
                time.sleep(0.002)
                continue
            for r in ready:
                pending.remove(r)
                cnt, groups = r.get()
                nodes += cnt
                done += 1
                for c, e, g in groups:
                    F.offer(c, e, g)
                if done % max(1, len(tasks) // 10) == 0:
                    log(f"  {done}/{len(tasks)} tasks, {nodes:,} sets S, {time.time() - t0:.0f}s")
    log(f"{day}: {nodes:,} sets S visited, {time.time() - t0:.0f}s")
    pred, truth, costs = M.mk["pred"], M.mk["truth"], M.mk["costs"].astype(np.int64)
    env = []
    for cost, err, (d, S) in zip(F.cost, F.err, F.group):
        dd, panel = int(M.order[d]), [int(M.order[j]) for j in S]
        assert rule_errors(pred, truth, dd, panel) == err
        assert costs[[dd] + panel].sum() == cost
        env.append(dict(cost_units=int(cost), errors=int(err), group_size=1 + len(panel),
                        default_model=M.mk["models"][dd],
                        panel_models=[M.mk["models"][j] for j in panel]))
    return env
