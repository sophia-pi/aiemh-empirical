"""Strip pictures: one row per model, one column per question, in the same order in
every row; red = wrong or no-parse, green = right. No title and no
explanatory notes: the paper's captions carry both.

Every strip picture follows the same rules:
  - the set being measured (the union of the models' errors, or a hard core) comes
    first, starting at the left edge, so the x-axis reads directly as its size;
  - the set's size is a dashed dark line; each bound or ceiling is a dotted line;
  - every line's value appears once, as a tick on the x-axis; the legend names the
    lines without numbers.
For a hard core, the line is at the mass of the hard core (its average weight); questions
with fractional weight sit just before and after it.
"""
from __future__ import annotations

from matplotlib.colors import ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from . import style as S

EPS = 1e-6
SET_LS = dict(color=S.INK, ls=(0, (4, 2)), lw=1.4)          # the set's size
DOT = (0, (1.2, 2.0))                                         # bounds and ceilings
DOT_LEGEND = (0, (1.2, 1.2))


def set_handle():
    return Line2D([], [], **SET_LS)


def dot_handle(color):
    return Line2D([], [], color=color, ls=DOT_LEGEND, lw=1.8)


def draw_lines(ax, size, dotted):
    """size: the set's size in percent (dashed line). dotted: list of (percent, color);
    values of 100 or more are not drawn. Returns the values to show as ticks."""
    ax.axvline(size, zorder=6, **SET_LS)
    shown = [size]
    for v, color in dotted:
        if v < 100:
            ax.axvline(v, color=color, ls=DOT, lw=1.8, zorder=7)
            shown.append(v)
    return shown


def set_ticks(ax, values, close=6.0):
    """Ticks at 0, 100 and each value (in percent). Two labels closer than `close`
    points are pushed apart: the lower one right-aligned, the higher one left-aligned."""
    vals = sorted(set(round(v, 1) for v in values if 0 < v < 100))
    # 0 and 100 win near the ends, except that a value between 97 and 100 replaces the
    # 100 tick, so every line's value is still shown (January 2024's bound is 99.4)
    near_end = [v for v in vals if v >= 97]
    ticks = [0] + [v for v in vals if 3 < v < 97] + (near_end[-1:] or [100])
    text = [f"{t:.0f}" if t in (0, 100) else f"{t:.1f}" for t in ticks]
    align = ["center"] * len(ticks)
    for i in range(len(ticks) - 1):
        if 0 < ticks[i] and ticks[i + 1] < 100 and ticks[i + 1] - ticks[i] < close:
            align[i], align[i + 1] = "right", "left"
            text[i], text[i + 1] = text[i] + "\u2009", "\u2009" + text[i + 1]   # thin spaces
    ax.set_xticks(ticks)
    ax.set_xticklabels(text)
    for lab, a in zip(ax.get_xticklabels(), align):
        lab.set_horizontalalignment(a)


def strip_axes(ax, rows, labels):
    ax.imshow(rows.astype(int), aspect="auto", interpolation="nearest",
              cmap=ListedColormap([S.CORRECT, S.WRONG]), vmin=0, vmax=1,
              extent=(0, 100, len(rows) - 0.5, -0.5), rasterized=True)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(labels)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("Questions, same order in every row (% of 14,038)")
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)


def base_handles():
    return ([Rectangle((0, 0), 1, 1, color=S.CORRECT), Rectangle((0, 0), 1, 1, color=S.WRONG)],
            ["right", "wrong (or no readable answer)"])


def draw(mk, G, order, size, set_label, rel, stem, dotted=()):
    """Strip picture of the eight models G (least accurate at the top). order must put
    the set's questions first; size is the set's size as a fraction of the questions.
    dotted: list of (fraction, color, legend label) for bounds and ceilings."""
    plt = S.style()
    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    draw_ax(ax, mk, G, order, size, dotted)
    handles, labels = base_handles()
    handles.append(set_handle())
    labels.append(set_label)
    for v, c, lab in dotted:
        handles.append(dot_handle(c))
        labels.append(lab)
    ax.legend(handles, labels, frameon=False, ncol=2, loc="lower center",
              bbox_to_anchor=(0.5, 1.01), fontsize=7.5)
    S.save(fig, rel, stem)
    plt.close(fig)


def draw_ax(ax, mk, G, order, size, dotted=()):
    """The strip picture of draw() on the axes ax, without a legend."""
    G = list(G)[::-1]                          # least accurate at the top
    wrong = mk["wrong"][:, G][order].T
    strip_axes(ax, wrong, [f"{S.short(mk['models'][h])}   {100 * mk['err'][h]:.1f}%" for h in G])
    for r in range(1, len(G)):                 # thin white gaps between rows
        ax.axhline(r - 0.5, color="white", lw=2.2)
    shown = draw_lines(ax, 100 * size, [(100 * v, c) for v, c, *_ in dotted])
    set_ticks(ax, shown)
    ax.text(-0.005, -0.075, "model and its error", transform=ax.transAxes, ha="right",
            va="top", fontsize=6.8, color=S.MUTED)


def stagger_overlapping_ticks(fig, ax):
    """Call after the layout is final. Any x tick label that still overlaps the label to
    its left moves down one line, so close values stay readable in narrow panels."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    labels = ax.get_xticklabels()
    texts = [lab.get_text() for lab in labels]
    align = [lab.get_horizontalalignment() for lab in labels]
    prev = None
    for i, lab in enumerate(labels):
        box = lab.get_window_extent(r)
        if prev is not None and box.x0 < prev.x1 + 1:
            texts[i] = "\n" + texts[i].strip("\u2009")     # moved down, centered on its tick
            align[i] = "center"
            continue                      # a moved label does not block the next one
        prev = box
    ax.set_xticks(ax.get_xticks())
    ax.set_xticklabels(texts)
    for lab, a in zip(ax.get_xticklabels(), align):
        lab.set_horizontalalignment(a)
