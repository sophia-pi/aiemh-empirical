"""The single-model frontier and the router frontiers (Appendix C.4 of the paper).

A budget is a cap on the price of one query, in dollars per 1,000 queries. A model is
affordable at budget B if its price is at most B.

- single_frontier: R(B), the lowest error of an affordable model.
- router_frontier: the weighted sum, over the values v of a signal (supercategory or
  subject), of the lowest error of an affordable model on the queries with value v.
- step_at: the value of a frontier, stored as a list of steps, at given budgets.

The unanimous-correction frontier is in unanimous.py.
"""
from __future__ import annotations

import numpy as np


def step_at(costs, errors, budgets):
    """Value at each budget of a frontier given as steps (costs sorted, errors falling)."""
    costs, errors = np.asarray(costs), np.asarray(errors)
    pos = np.searchsorted(costs, np.atleast_1d(budgets), side="right") - 1
    assert (pos >= 0).all(), "budget below the cheapest step"
    return errors[pos]


def single_frontier(mk, budgets):
    """R(B): the error rate of the most accurate affordable model, at each budget."""
    return np.array([mk["err"][mk["costs"] <= b].min() for b in np.atleast_1d(budgets)])


def router_frontier(mk, budgets, signal):
    """The router frontier at each budget, for the signal given per query:
    sum over values v of Pr[V = v] times the lowest error of an affordable model on the
    queries with value v."""
    values, sig = np.unique(signal, return_inverse=True)
    e = np.array([mk["wrong"][sig == v].sum(axis=0) for v in range(len(values))])
    return np.array([e[:, mk["costs"] <= b].min(axis=1).sum() for b in budgets]) / mk["n"]
