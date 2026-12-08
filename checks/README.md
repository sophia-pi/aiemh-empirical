# Checks

Each script checks one part of the results by a second route. Run them from the repository
root after `scripts/build_all.py`, or all at once with `python scripts/build_all.py --checks`.

| Script | What it checks |
|---|---|
| `check_unanimous_small.py` | The search for the unanimous-correction frontier (`lib/unanimous.py`, Appendix C.3) against checking every group directly from the rule, on two random sets of 11 models from each market. The two frontiers must agree at every budget. |
| `check_constant_rules.py` | What the zero-price constant rules change. It recomputes every frontier on the commercial models alone and compares it with the frontier of the full market. The single-model frontier and the largest arbitrage gap of every class must be the same in every market; it reports the largest change of each frontier at any budget (at most 0.4 percentage points). Takes a few minutes. |
| `check_gw_vote_bound.py` | The mixed-integer program for the best generalized weighted vote (`lib/gw_vote.py`, Appendix C.6) bounds every weight and offset by L = 100. This reruns it with L = 10, 1,000 and 10,000 for each plotted group of three models; alpha(G) must be the same every time. |
| `check_saved_hard_cores.py` | The solutions saved in `tables/hard_cores/`, without solving anything. For each market and each plotted group, it rebuilds the weights and the alternative key of the largest hard core from the file and rechecks every condition of the definition with plain numpy; the mass must equal the value in the tables. It also applies the saved weights of each best generalized weighted vote to every query and recounts the errors, which must equal alpha(G). |
| `check_group_costs.py` | Every cost per 1,000 queries in `data/prices_by_market.csv` and `data/price_history.csv` (over all queries, each supercategory and each subject), recomputed from the prompt length of each single query (`data/prompt_lengths_by_question.npz`) instead of the rounded averages; and the price of every model in each market file against the table. |
| `check_markets_on_any_date.py` | Each of the five market files, built in two independent ways: from `data/helm_answers.npz` and the price records in `lib/prices.py`, and from the HELM downloads by `scripts/build_markets.py`. All five arrays must be identical. Needs `data/raw/` (`python scripts/fetch_helm.py`). |

Checks that run inside the result scripts, on every build:

- **Hard cores.** Every hard core is rechecked constraint by constraint with plain numpy
  (`verify_hard_core` in `lib/cores.py`). The hard core of each group is at most the hard
  core of its most accurate member on its own.
- **Theoretical bounds.** The error spread of the eight models is at most the bound of the
  theorem "Error concentration", and the largest hard core of each group of three is at
  least (5/4) alpha(G).
- **Recounting.** The best generalized weighted vote and every group on the
  unanimous-correction frontier are applied to every query and their errors recounted
  from the rule.
- **Frontiers.** Every class has a frontier at or below the single-model frontier at every
  budget.
