"""Step 5. Specialization (Section 6.3, Appendices C.7 and D.2 of the paper).

The budget is equal to the price of the most expensive model in the market, so every
model is affordable and the best model overall is the most accurate model in the market.
For each value v of a signal (supercategory or subject), the advantage eta_v is the
error of the best model overall on the queries with value v, minus the lowest error of
any model in the market on those queries.

Figures (figures/specialization/), for each market (the figure "Specialization" of
Section 6.3 for January 2025, and its variants for the four earlier markets in
Appendix D.2):
  supercategories_<market>  one row per supercategory: the error of the best model
                            overall (black dot) and, if a different model does better,
                            the error of the best model on that supercategory. A bracket
                            marks the theoretical bound of the proposition "Specialists"
                            (Section 5): the gap of the router by supercategory at this
                            budget divided by Pr[V = v], since d = 0 and R(B - d) = R(B).
  subjects_<market>         histogram of the advantages of the 57 subjects, each subject
                            weighted by its share of the queries. The four subjects with
                            the largest advantages (and any tied with the fourth) are
                            named.
Tables (tables/):
  specialization_supercategories.csv   one row per market and supercategory;
  specialization_subjects.csv          one row per market and subject: the best model on
                            the subject, its error, the error of the best model overall,
                            and the advantage. When the best model overall ties for best
                            on a subject, it is the one named; when several other models
                            tie, all are named.

Run from the repo root:  python scripts/specialization.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib import data as D, style as S        # noqa: E402

PALETTE = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
MARKERS = ["s", "D", "^", "v", "P", "X", "h", "p"]
C_BOUND = "#8a5a00"     # the bound brackets on the supercategory figure


def group_errors(mk, signal, values):
    return np.array([mk["wrong"][signal == v].mean(axis=0) for v in values])   # (groups, models)


def supercategories(mk, day, rows_out):
    plt = S.style()
    from matplotlib.legend_handler import HandlerLine2D
    best = int(np.argmin(mk["err"]))
    E = group_errors(mk, mk["cats"], D.SUPER_ORDER)
    share = np.array([(mk["cats"] == v).mean() for v in D.SUPER_ORDER])
    winners = E.argmin(axis=1)
    others = [h for h in dict.fromkeys(winners.tolist()) if h != best]
    style = {h: (PALETTE[i], MARKERS[i]) for i, h in enumerate(others)}
    # the gap of the router by supercategory at this budget
    gap = mk["err"][best] - (E[np.arange(4), winners] * share).sum()
    bound = gap / share                          # Proposition (Specialists) with d = 0
    fig, ax = plt.subplots(figsize=(5.0, S.PANEL_HEIGHT))
    # right margin: room for the "x pts (n questions)" labels beside the rows
    S.margins(fig, left=1.2, right=1.0, bottom=S.PANEL_BOTTOM, top=0.55)
    ypos = np.arange(len(D.SUPER_ORDER))[::-1]
    for r, (v, y) in enumerate(zip(D.SUPER_ORDER, ypos)):
        eb = 100 * E[r, best]
        ax.scatter([eb], [y], s=46, color=S.INK, zorder=4, edgecolor="white", lw=0.8)
        # the bound, as a bracket above the row from the best model's error down to the
        # lowest error the router gap allows any model on this supercategory
        if gap > 0:
            lo_x, yb = eb - 100 * bound[r], y + 0.24
            ax.plot([lo_x, eb], [yb, yb], color=C_BOUND, lw=0.9, zorder=3,
                    solid_capstyle="butt")
            for x in (lo_x, eb):
                ax.plot([x, x], [yb - 0.07, yb + 0.07], color=C_BOUND, lw=0.9, zorder=3)
            ax.text(lo_x, yb + 0.1, f"at most {100 * bound[r]:.2f} pts", ha="left",
                    va="bottom", fontsize=6.3, color=C_BOUND)
        h = winners[r]
        if h != best:
            ew = 100 * E[r, h]
            # a near-tie would hide one dot behind the other: nudge the challenger down
            yc = y - 0.2 if abs(eb - ew) < 0.4 else y
            ax.plot([ew, eb], [yc, y], color=S.MUTED, lw=0.8, zorder=2)
            col, mkr = style[h]
            ax.scatter([ew], [yc], s=46, color=col, marker=mkr, zorder=5, edgecolor="white", lw=0.8)
            nq = int(round((E[r, best] - E[r, h]) * (mk["cats"] == v).sum()))
            ax.text(max(ew, eb) + 0.45, y, f"{eb - ew:.2f} pts ({nq} questions)",
                    ha="left", va="center", fontsize=6.8, color=S.MUTED)
        rows_out.append(dict(day=day, group=v, share=share[r], best_model=mk["models"][best],
                             best_model_err=E[r, best], group_best=mk["models"][h],
                             group_best_err=E[r, h], advantage=E[r, best] - E[r, h],
                             router_gap=gap, advantage_bound=bound[r]))
    ax.set_yticks(ypos)
    ax.set_yticklabels([f"{D.SUPER_LABEL[v]}\n{100 * s:.1f}% of questions"
                        for v, s in zip(D.SUPER_ORDER, share)], fontsize=7.5)
    ax.set_ylim(-0.6, len(D.SUPER_ORDER) - 0.3 + 0.25)
    ax.set_xlabel("Error rate on the supercategory (%)")
    ax.grid(True, axis="x", color=S.GRID, lw=0.5)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    lo = 100 * min(min(E[r, winners[r]] for r in range(4)), (E[:, best] - bound).min())
    hi = 100 * E[:, best].max()
    ax.set_xlim(lo - 0.15 * (hi - lo) - 0.5, hi + 0.15 * (hi - lo) + 0.5)
    handles = [Line2D([], [], ls="", marker="o", color=S.INK, ms=6,
                      label=S.short(mk["models"][best]))]
    handles += [Line2D([], [], ls="", marker=style[h][1], color=style[h][0], ms=6,
                       label=S.short(mk["models"][h])) for h in others]
    hmap = {}
    if gap > 0:
        bracket = Line2D([], [], color=C_BOUND, lw=0.9, marker="|", ms=5, mew=0.9,
                         label="theoretical bound on the advantage")
        handles.append(bracket)
        hmap[bracket] = HandlerLine2D(numpoints=2)
    fig.legend(handles=handles, handler_map=hmap, frameon=False, loc="upper center",
               bbox_to_anchor=(0.5, 1.0), fontsize=7, ncol=2, borderaxespad=0.3,
               columnspacing=1.2, handletextpad=0.4)
    S.save(fig, "specialization", f"supercategories_{D.TAG[day]}",
           tight=False)
    plt.close(fig)


def subject_rows(mk):
    """One row per subject of one market (see the docstring), largest advantage first."""
    best = int(np.argmin(mk["err"]))
    subs = sorted(np.unique(mk["subjects"]))
    wrong = np.array([mk["wrong"][mk["subjects"] == s].sum(axis=0) for s in subs])    # (subjects, models)
    size = np.array([(mk["subjects"] == s).sum() for s in subs])
    rows = []
    for r, s in enumerate(subs):
        lo = wrong[r].min()
        tied = [best] if wrong[r, best] == lo else list(np.flatnonzero(wrong[r] == lo))
        rows.append(dict(subject=s, questions=int(size[r]),
                         subject_best=";".join(mk["models"][h] for h in tied),
                         subject_best_err=lo / size[r], best_model_err=wrong[r, best] / size[r],
                         advantage_pp=100 * (wrong[r, best] - lo) / size[r]))
    rows.sort(key=lambda d: (-round(d["advantage_pp"], 9), -d["questions"], d["subject"]))
    return rows


def subjects(mk, day, rows_out):
    plt = S.style()
    best = int(np.argmin(mk["err"]))
    subs = sorted(np.unique(mk["subjects"]))
    E = group_errors(mk, mk["subjects"], subs)
    # rounded so that a whole-number advantage (e.g. 4 points, stored as 3.9999999) lands
    # in its own bar, not the one below
    adv = np.round(100 * (E[:, best] - E.min(axis=1)), 9)
    size = np.array([(mk["subjects"] == s).sum() for s in subs])
    share = 100 * size / size.sum()
    N_LABEL = 4                                  # name the four largest advantages, and ties
    fourth = np.sort(adv)[::-1][N_LABEL - 1]
    labelled = adv >= fourth - 1e-9
    trows = subject_rows(mk)
    tb = {d["subject"]: d for d in trows}
    for s, a, k, l in zip(subs, adv, size, labelled):
        rows_out.append(dict(day=day, subject=s, questions=int(k), advantage_pp=a,
                             subject_best=tb[s]["subject_best"], subject_best_err=tb[s]["subject_best_err"],
                             best_model=mk["models"][best], best_model_err=tb[s]["best_model_err"],
                             labelled=bool(l)))
    fig, ax = plt.subplots(figsize=(4.6, S.PANEL_HEIGHT))
    S.margins(fig, left=0.55, right=0.1, bottom=S.PANEL_BOTTOM, top=0.55)
    bins = np.arange(0, 22.0001, 1.0)          # same axis in every market
    assert adv.max() <= 22
    heights, _, _ = ax.hist(adv, bins=bins, weights=share, color=S.C_SUBJ, edgecolor="white", lw=1.0)
    ax.set_xlabel("Advantage of the best model in the subject (percentage points)")
    ax.set_ylabel("Share of the benchmark (% of questions)")
    ax.grid(True, axis="y", color=S.GRID, lw=0.5)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlim(0, 22)
    top = max(heights.max(), 1e-9)
    ax.set_ylim(0, top * 1.08)

    # name the labelled subjects: one label per bar, listing its subjects, with an arrow
    # from the label's lower corner down to the bar's top. Labels are stacked from the
    # top of the plot down. A label that would run past the right edge is right-aligned;
    # those go first, rightmost highest. The others are left-aligned, leftmost highest.
    # With that order no arrow crosses a label.
    b_of = np.minimum(np.searchsorted(bins, adv, side="right") - 1, len(bins) - 2)
    groups = {}
    for i in np.flatnonzero(labelled):
        groups.setdefault(int(b_of[i]), []).append(i)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    inv = ax.transData.inverted()
    fs = 6.3
    labels = {}
    for b in groups:
        text = "\n".join(f"{subs[i].replace('_', ' ')} ({adv[i]:.1f})"
                          for i in sorted(groups[b], key=lambda i: -adv[i]))
        t = ax.text(0, 0, text, fontsize=fs)
        ext = t.get_window_extent(renderer)
        t.remove()
        x0, y0 = inv.transform((ext.x0, ext.y0))
        x1, y1 = inv.transform((ext.x1, ext.y1))
        labels[b] = (text, x1 - x0, y1 - y0)
    right = sorted((b for b in groups if bins[b] + 0.5 - 0.15 + labels[b][1] > bins[-1]), reverse=True)
    left = sorted(b for b in groups if b not in right)
    y = 0.99 * top
    gap = 0.035 * top
    for b in right + left:
        text, w, h = labels[b]
        x_bar = bins[b] + 0.5
        ha = "right" if b in right else "left"
        ax.annotate(text, xy=(x_bar, heights[b]), xytext=(x_bar + (0.15 if ha == "right" else -0.15), y),
                    ha=ha, va="top", fontsize=fs, color=S.INK,
                    arrowprops=dict(arrowstyle="->", color=S.MUTED, lw=0.7, shrinkA=1.5, shrinkB=1.5,
                                    relpos=(1.0, 0.0) if ha == "right" else (0.0, 0.0)))
        y -= h + gap
    assert y > 0.1 * top, "subject labels do not fit above the bars"
    S.save(fig, "specialization", f"subjects_{D.TAG[day]}", tight=False)
    plt.close(fig)


def main():
    sup_rows, subj_rows = [], []
    for day in D.DAYS:
        mk = D.load_market(day)
        supercategories(mk, day, sup_rows)
        subjects(mk, day, subj_rows)
    D.TABLES.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(sup_rows).to_csv(D.TABLES / "specialization_supercategories.csv", index=False)
    pd.DataFrame(subj_rows).to_csv(D.TABLES / "specialization_subjects.csv", index=False)


if __name__ == "__main__":
    main()
