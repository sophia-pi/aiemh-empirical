"""Step 2. Arbitrage gaps (Section 6.2 and Appendix D.1 of the paper).

For each market and each budget in the budget levels B^t (Appendix C.3), computes:
  - the single-model frontier R(B);
  - the unanimous-correction frontier, from tables/frontiers/ (scripts/compute_frontiers.py);
  - the frontiers of the router by supercategory (4 values) and by subject (57 values)
    (Appendix C.4).
The arbitrage gap of a class at budget B is R(B) minus the frontier of that class.

Figures (figures/arbitrage_gaps/):
  arbitrage_gaps_2025-01   the figure "Arbitrage gaps" of Section 6.2: the frontiers in
                           January 2025 (left) and the largest gap of each class in each
                           market (right);
  frontiers_<market>       the left panel for each of the four earlier markets
                           (Appendix D.1).
Tables (tables/):
  frontiers.csv            every frontier at every budget level of every market;
  largest_gaps.csv         the largest gap of each class in each market, in percentage
                           points, and the budget where it occurs.

Run from the repo root (after scripts/compute_frontiers.py, or with the saved frontiers):
    python scripts/arbitrage_gaps.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib import data as D, style as S                                  # noqa: E402
from lib.frontiers import router_frontier, single_frontier, step_at    # noqa: E402

CLASSES = [  # column, legend label, color
    ("unanimous", "Unanimous correction", S.C_UC),
    ("router_supercategory", "Router by supercategory", S.C_SUP),
    ("router_subject", "Router by subject", S.C_SUBJ),
]
XLABEL = "Budget ($ per 1,000 questions, log scale; every call costs at most this)"


def frontiers(day):
    """Every frontier of one market at its budget levels, as a list of rows."""
    mk = D.load_market(day)
    uc = json.loads((D.TABLES / "frontiers" / f"unanimous_{day}.json").read_text())
    uc_c, uc_e = [r["cost_units"] for r in uc], [r["errors"] for r in uc]
    budgets = D.budget_grid(mk, uc_c)
    single = single_frontier(mk, budgets)
    cols = dict(unanimous=step_at(uc_c, uc_e, budgets) / mk["n"],
                router_supercategory=router_frontier(mk, budgets, mk["cats"]),
                router_subject=router_frontier(mk, budgets, mk["subjects"]))
    for e in cols.values():
        assert (e <= single + 1e-12).all()        # every class contains the single models
    print(day, len(budgets), "budget levels", flush=True)
    return [dict(day=day, budget_units=int(b), budget_usd_per_1k=b / D.UNITS, single_model=single[j],
                 **{k: v[j] for k, v in cols.items()}) for j, b in enumerate(budgets)]


def largest_gaps(df):
    """The largest gap of each class in each market, in percentage points, and its budget."""
    rows = []
    for day in df.day.unique():
        d = df[df.day == day]
        row = {"day": day}
        for key, *_ in CLASSES:
            g = 100 * (d.single_model - d[key])
            i = int(np.argmax(g.to_numpy()))
            row[key] = float(g.iloc[i])
            row[key + "_budget_usd_per_1k"] = float(d.budget_usd_per_1k.iloc[i])
        rows.append(row)
    return pd.DataFrame(rows)


def draw_frontiers(ax, df, day, xlabel=XLABEL):
    """The frontiers of one market on the axes ax (no legend)."""
    d = df[df.day == day].sort_values("budget_units")
    # repeat the last row a little to the right so the most expensive model's step is visible
    d = pd.concat([d, d.iloc[[-1]].assign(budget_usd_per_1k=d.budget_usd_per_1k.iloc[-1] * 1.3)])
    x = d.budget_usd_per_1k.to_numpy()
    ax.step(x, 100 * d.single_model, where="post", color=S.C_FRONTIER, lw=2.2,
            label="Frontier (best single model)", zorder=5)
    for key, label, color in CLASSES:
        ax.step(x, 100 * d[key], where="post", color=color, lw=1.3, label=label, zorder=6)
    ax.set_xscale("log")
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Error rate (%)")
    ax.grid(True, which="major", color=S.GRID, lw=0.5)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlim(x.min(), x.max())
    ymax = 100 * d.single_model.max()
    ymin = 100 * d[[k for k, *_ in CLASSES]].min().min()
    ax.set_ylim(ymin - 1.5, ymax + 1.5)


def draw_largest_gaps(ax, pk):
    """The largest gap of each class by market on the axes ax."""
    x = pd.to_datetime(pk.day)
    for key, label, color in CLASSES:
        ax.plot(x, pk[key], color=color, lw=1.4, marker="o", ms=4.5, label=label, mfc=color)
    ax.axhline(0, color=S.MUTED, lw=0.6)
    ax.set_xticks(x)
    ax.set_xticklabels([D.TITLES[d].replace(" ", "\n") for d in pk.day])
    ax.set_ylabel("Largest gap over the frontier\n(percentage points)")
    ax.grid(True, axis="y", color=S.GRID, lw=0.5)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_ylim(bottom=min(0, pk[[k for k, *_ in CLASSES]].min().min()) - 0.2)


def plot_main(df, pk, day="2025-01-01"):
    """The figure "Arbitrage gaps" of Section 6.2."""
    plt = S.style()
    fig, (left, right) = plt.subplots(1, 2, figsize=(7.4, 3.2),
                                      gridspec_kw=dict(width_ratios=[1.15, 1], wspace=0.32))
    draw_frontiers(left, df, day,
                   xlabel="Budget ($ per 1,000 questions, log scale;\nevery call costs at most this)")
    draw_largest_gaps(right, pk)
    handles, labels = left.get_legend_handles_labels()
    fig.subplots_adjust(left=0.08, right=0.975, bottom=0.22, top=0.87)
    fig.legend(handles, labels, frameon=False, loc="upper center", ncol=len(labels),
               bbox_to_anchor=(0.5, 1.0), fontsize=7.2)
    S.save(fig, "arbitrage_gaps", f"arbitrage_gaps_{D.TAG[day]}")
    plt.close(fig)


def plot_earlier(df):
    """The left panel of the main figure for each of the four earlier markets (Appendix D.1)."""
    plt = S.style()
    for day in D.DAYS[:-1]:
        fig, ax = plt.subplots(figsize=(6.2, 3.6))
        draw_frontiers(ax, df, day)
        ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=2,
                  fontsize=6.8)
        S.save(fig, "arbitrage_gaps", f"frontiers_{D.TAG[day]}")
        plt.close(fig)


if __name__ == "__main__":
    df = pd.DataFrame([r for day in D.DAYS for r in frontiers(day)])
    D.TABLES.mkdir(parents=True, exist_ok=True)
    df.to_csv(D.TABLES / "frontiers.csv", index=False)
    pk = largest_gaps(df)
    pk.to_csv(D.TABLES / "largest_gaps.csv", index=False)
    print(pk.round(3).to_string())
    plot_main(df, pk)
    plot_earlier(df)
