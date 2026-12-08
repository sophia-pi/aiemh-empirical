"""Step 4. Hard cores (Section 6.3, Appendices C.6 and D.2 of the paper).

The hard core is defined in Section 4 (Definition "Hard core") and computed by the
linear program in lib/cores.py. No-parse is a fifth label, so K = 5.

Two groups in each market:
  - the eight most accurate models in the market (the group of the error-concentration
    figures);
  - a group of three models: rank the companies that make the models by their most
    accurate model in the market (ties going to the cheaper model) and take the most
    accurate model of each of the top three companies. A model's company is the part of
    its name before the slash.

Each figure shows the models' errors, with the queries of the largest hard core first,
and marks:
  - the mass of the largest hard core of the group (dashed line);
  - the mass of the largest hard core of the most accurate model in the group on its
    own (gray dotted line). A hard core of a group is also a hard core of each member, so
    this bounds the hard core of the group; the script checks that it does.
For the group of three, the bottom row shows the errors of the best generalized weighted
vote on the three models (lib/gw_vote.py), and a blue dotted line marks the theoretical
bound K/(K-1) alpha(G) = (5/4) alpha(G) of Remark B.1 of the paper (Appendix B), where
alpha(G) is the error of that vote. The script checks that the
largest hard core is at least this bound.

Figures (figures/hard_cores/):
  hard_cores_2025-01        the figure "Hard core" of Section 6.3: the eight models (left)
                            and the three models (right) in January 2025;
  eight_models_<market>     the left panel for each of the four earlier markets;
  three_models_<market>     the right panel for each of the four earlier markets.
Tables: tables/hard_cores_eight_models.csv and tables/hard_cores_three_models.csv.

Every hard core is rechecked with the solver-independent check in lib/cores.py, and the
best generalized weighted vote is applied to every query to recount its errors.

Run from the repo root:  python scripts/hard_cores.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib import data as D, style as S                                          # noqa: E402
from lib.cores import largest_hard_core, to_core_input, verify_hard_core       # noqa: E402
from lib.gw_vote import best_gw_vote, counts_table, gw_vote_error, gw_vote_wrong   # noqa: E402
from lib.strips import (EPS, base_handles, dot_handle, draw, draw_ax, draw_lines,  # noqa: E402
                        set_handle, set_ticks, stagger_overlapping_ticks, strip_axes)

K_PAPER = D.K + 1                    # A-D plus no-parse
FACTOR = K_PAPER / (K_PAPER - 1)     # K/(K-1) = 5/4
CORE_LABEL = "largest hard core"
SINGLE_LABEL = "hard core of the best single model"
_CORES = {}
_VOTES = {}
LETTERS = "ABCD"
OUTPUTS = ["A", "B", "C", "D", "no-parse"]
SOLUTIONS = D.TABLES / "hard_cores"


def hard_core(mk, G):
    """The largest hard core of group G, verified: dict(beta = mass, w = weight per query)."""
    key = (mk["day"], tuple(int(h) for h in G))
    if key not in _CORES:
        pred = to_core_input(mk["pred"][:, list(G)])
        core = largest_hard_core(pred, mk["truth"], D.K)
        verify_hard_core(core["omega"], pred, mk["truth"], D.K)
        _CORES[key] = core
    return _CORES[key]


def company(name):
    """The company that made a model: the part of its name before the slash."""
    return str(name).split("/")[0]


def eight_models(mk):
    return np.argsort(mk["err"], kind="stable")[:8]


def three_models(mk):
    """The most accurate model of each of the three companies with the most accurate models."""
    best = {}
    for h in np.lexsort((mk["costs"], mk["err"])):        # lowest error first, then price
        best.setdefault(company(mk["models"][h]), int(h))
    return sorted(best.values(), key=lambda h: (mk["err"][h], mk["costs"][h]))[:3]


def most_accurate(mk, G):
    G = list(G)
    return G[int(np.lexsort((mk["costs"][G], mk["err"][G]))[0])]


def single_model_core(mk, G, beta):
    """The mass of the largest hard core of the most accurate model in G on its own, checked
    to be at least beta, the mass of the largest hard core of G."""
    c = hard_core(mk, [most_accurate(mk, G)])["beta"]
    assert beta <= c + 1e-9, f"group core {beta} above the core of its best member {c}"
    return c


def core_order(mk, G, w):
    """Query order for a strip picture: the hard core first (heaviest weight first, so
    fractional weights sit just before the dashed line), then queries some member gets
    wrong, then queries every member gets right."""
    W = mk["wrong"][:, list(G)]
    nw = W.sum(axis=1)
    pattern = W @ (1 << np.arange(W.shape[1]))
    inside = w > EPS
    return np.lexsort((np.arange(mk["n"]), -pattern, -nw, -np.where(inside, w, 0),
                       np.where(inside, 0, nw == 0), ~inside))


def three_model_data(mk, G):
    """alpha(G), the queries the best generalized weighted vote gets wrong, and the hard core."""
    alpha, Wv, bv, core = solve_three(mk, G)
    return alpha, gw_vote_wrong(Wv, bv, mk["pred"][:, G], mk["truth"]), core


def solve_three(mk, G):
    """alpha(G), the weights and offsets of the best generalized weighted vote, and the
    hard core, for the three models G. Solved once for each market."""
    key = (mk["day"], tuple(int(h) for h in G))
    if key not in _VOTES:
        p3, y = mk["pred"][:, G], mk["truth"]
        assert y.max() < D.NOPARSE                   # no query has no-parse as its answer
        alpha, Wv, bv = best_gw_vote(counts_table(p3, y))
        assert abs(gw_vote_error(Wv, bv, p3, y) - alpha) < 1e-9
        core = hard_core(mk, G)
        assert core["beta"] >= FACTOR * alpha - 1e-9, "theorem violated"
        _VOTES[key] = (alpha, Wv, bv, core)
    return _VOTES[key]


def three_model_order(mk, G, w):
    """Query order for the three-model picture: as core_order, with the queries inside
    each part sorted by which of the three models err."""
    W = mk["wrong"][:, G]
    nw, pattern = W.sum(axis=1), W @ np.array([4, 2, 1])
    inside = w > EPS
    return np.lexsort((np.arange(mk["n"]), pattern, -nw, -np.where(inside, w, 0),
                       np.where(inside, 0, nw == 0), ~inside))


def three_model_ax(ax, mk, G, alpha, vote_wrong, core):
    """The three-model picture on the axes ax, without a legend."""
    w, beta = core["w"], core["beta"]
    W = mk["wrong"][:, G]
    order = three_model_order(mk, G, w)
    rows = [W[order, j] for j in range(3)] + [vote_wrong[order]]
    strip_axes(ax, np.stack(rows),
               [f"{S.short(mk['models'][h])}   {100 * mk['err'][h]:.1f}%" for h in G]
               + [f"Best generalized weighted vote   {100 * alpha:.1f}%"])
    for r in (0.5, 1.5, 2.5):
        ax.axhline(r, color="white", lw=2 if r < 2.5 else 4)
    ax.get_yticklabels()[-1].set_fontweight("bold")
    single = single_model_core(mk, G, beta)
    set_ticks(ax, draw_lines(ax, 100 * beta, [(100 * FACTOR * alpha, S.C_CORE_BOUND),
                                              (100 * single, S.MUTED)]))


def legend_entries():
    handles, labels = base_handles()
    handles += [set_handle(), dot_handle(S.C_CORE_BOUND), dot_handle(S.MUTED)]
    labels += [CORE_LABEL, "theoretical bound", SINGLE_LABEL]
    return handles, labels


def plot_eight(mk, day):
    G = eight_models(mk)
    core = hard_core(mk, G)
    single = single_model_core(mk, G, core["beta"])
    draw(mk, G, core_order(mk, G, core["w"]), core["beta"], CORE_LABEL, "hard_cores",
         f"eight_models_{D.TAG[day]}", dotted=[(single, S.MUTED, SINGLE_LABEL)])


def plot_three(mk, day):
    plt = S.style()
    G = three_models(mk)
    alpha, vote_wrong, core = three_model_data(mk, G)
    fig, ax = plt.subplots(figsize=(5.8, 2.6))
    three_model_ax(ax, mk, G, alpha, vote_wrong, core)
    handles, labels = legend_entries()
    ax.legend(handles, labels, frameon=False, ncol=2, loc="lower center",
              bbox_to_anchor=(0.42, 1.01), fontsize=7)
    S.save(fig, "hard_cores", f"three_models_{D.TAG[day]}")
    plt.close(fig)


def plot_main(day="2025-01-01"):
    """The figure "Hard core" of Section 6.3: the eight models (left), the three (right)."""
    plt = S.style()
    mk = D.load_market(day)
    G8, G3 = eight_models(mk), three_models(mk)
    core8 = hard_core(mk, G8)
    alpha, vote_wrong, core3 = three_model_data(mk, G3)
    fig, (left, right) = plt.subplots(1, 2, figsize=(8.2, 3.0))
    draw_ax(left, mk, G8, core_order(mk, G8, core8["w"]), core8["beta"],
            [(single_model_core(mk, G8, core8["beta"]), S.MUTED, SINGLE_LABEL)])
    left.texts[-1].set_position((-0.03, -0.025))      # "model and its error", clear of the 0 tick
    three_model_ax(right, mk, G3, alpha, vote_wrong, core3)
    right.set_yticklabels([t.get_text().replace("Best generalized weighted vote   ",
                                                 "Best generalized\nweighted vote   ")
                           for t in right.get_yticklabels()])
    right.get_yticklabels()[-1].set_fontweight("bold")
    fig.subplots_adjust(left=0.165, right=0.985, bottom=0.2, top=0.80, wspace=0.52)
    for ax in (left, right):
        stagger_overlapping_ticks(fig, ax)
    fig.align_xlabels([left, right])
    handles, labels = legend_entries()
    fig.legend(handles, labels, frameon=False, ncol=3, loc="upper center",
               bbox_to_anchor=(0.5, 1.0), fontsize=7.2)
    S.save(fig, "hard_cores", f"hard_cores_{D.TAG[day]}")
    plt.close(fig)


def save_hard_core(mk, G, order, name):
    """Write one largest hard core to tables/hard_cores/<name>.csv: one row for each query
    with positive weight, in the order of the figure (heaviest first). to_A ... to_D is
    the alternative key: the probability that it gives each letter on this query. The
    four add up to the weight, and the entry of the correct answer is zero."""
    core = hard_core(mk, G)
    w, omega = core["w"], core["omega"]
    keep = [int(i) for i in order if w[i] > 1e-12]
    assert abs(w[keep].sum() / mk["n"] - core["beta"]) < 1e-9
    rows = [dict(query=mk["qids"][i], correct_answer=LETTERS[mk["truth"][i]], weight=repr(float(w[i])),
                 **{f"to_{a}": repr(float(omega[i, r])) for r, a in enumerate(LETTERS)}) for i in keep]
    pd.DataFrame(rows).to_csv(SOLUTIONS / f"{name}.csv", index=False)


def save_vote(mk, G, day):
    """Write the best generalized weighted vote on the three models G.
    vote_weights_<day>.csv: the offset of each letter, and for each model and each of its
    outputs, the weight it adds to the score of each letter.
    vote_answers_<day>.csv: for each combination of outputs of the three models that
    occurs, the letter the vote returns ("tie" if no letter has the strictly highest
    score, which counts as an error), the number of queries, and the number it gets wrong."""
    alpha, Wv, bv, _ = solve_three(mk, G)
    rows = [dict(model="(offset)", output="", **{f"score_{a}": repr(float(bv[r])) for r, a in enumerate(LETTERS)})]
    for j, h in enumerate(G):
        for o, out in enumerate(OUTPUTS):
            rows.append(dict(model=mk["models"][h], output=out,
                             **{f"score_{a}": repr(float(Wv[j, o, r])) for r, a in enumerate(LETTERS)}))
    pd.DataFrame(rows).to_csv(SOLUTIONS / f"vote_weights_{day}.csv", index=False)
    p3, y = mk["pred"][:, G], mk["truth"]
    wrong = gw_vote_wrong(Wv, bv, p3, y)
    combos, inv = np.unique(p3, axis=0, return_inverse=True)
    inv = np.asarray(inv).ravel()
    F = bv[None, :] + sum(Wv[j][combos[:, j]] for j in range(3))
    out = []
    for c, (combo, f) in enumerate(zip(combos, F)):
        top = f.max()
        lead = np.flatnonzero(f >= top - 1e-9)
        out.append(dict(**{f"output_{j + 1}": OUTPUTS[int(o)] for j, o in enumerate(combo)},
                        vote="tie" if len(lead) > 1 else LETTERS[int(lead[0])],
                        queries=int((inv == c).sum()), wrong=int(wrong[inv == c].sum())))
    df = pd.DataFrame(out)
    assert df.queries.sum() == mk["n"] and abs(df.wrong.sum() / mk["n"] - alpha) < 1e-12
    df.to_csv(SOLUTIONS / f"vote_answers_{day}.csv", index=False)


def save_solutions(mk, day, orders):
    """Write the solutions behind the hard-core figures of one market, and add the order
    of the queries in its two figures to `orders`."""
    G8, G3 = eight_models(mk), three_models(mk)
    o8 = core_order(mk, G8, hard_core(mk, G8)["w"])
    o3 = three_model_order(mk, G3, hard_core(mk, G3)["w"])
    save_hard_core(mk, G8, o8, f"hard_core_eight_models_{day}")
    save_hard_core(mk, G3, o3, f"hard_core_three_models_{day}")
    save_vote(mk, G3, day)
    for name, order in ((f"eight_models_{day}", o8), (f"three_models_{day}", o3)):
        position = np.empty(mk["n"], dtype=int)
        position[order] = np.arange(mk["n"])
        orders[name] = position


def summary(mk, day):
    G8, G3 = eight_models(mk), three_models(mk)
    assert most_accurate(mk, G8) == most_accurate(mk, G3)     # the same gray line in both
    core8 = hard_core(mk, G8)
    alpha, _, core3 = three_model_data(mk, G3)
    single = hard_core(mk, [most_accurate(mk, G8)])["beta"]
    eight = dict(day=day, models=";".join(mk["models"][G8]), hard_core=core8["beta"],
                 most_accurate_model=mk["models"][most_accurate(mk, G8)],
                 hard_core_most_accurate_model=single)
    three = dict(day=day, models=";".join(mk["models"][G3]),
                 combined_price_usd_per_1k=mk["costs"][G3].sum() / D.UNITS)
    for i, h in enumerate(G3, 1):
        three.update({f"model_{i}": mk["models"][h], f"company_{i}": company(mk["models"][h]),
                      f"error_{i}": float(mk["err"][h])})
    three.update(alpha=alpha, hard_core=core3["beta"], theoretical_bound=FACTOR * alpha,
                 hard_core_most_accurate_model=single)
    return eight, three


if __name__ == "__main__":
    eights, threes, orders = [], [], {}
    SOLUTIONS.mkdir(parents=True, exist_ok=True)
    for day in D.DAYS:
        mk = D.load_market(day)
        e, t = summary(mk, day)
        eights.append(e)
        threes.append(t)
        save_solutions(mk, day, orders)
        if day != D.DAYS[-1]:
            plot_eight(mk, day)
            plot_three(mk, day)
        print(e, t, sep="\n", flush=True)
    plot_main()
    D.TABLES.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(eights).to_csv(D.TABLES / "hard_cores_eight_models.csv", index=False)
    pd.DataFrame(threes).to_csv(D.TABLES / "hard_cores_three_models.csv", index=False)
    pd.DataFrame(dict(query=D.load_market(D.DAYS[0])["qids"], **orders)).to_csv(
        SOLUTIONS / "strip_order.csv", index=False)
