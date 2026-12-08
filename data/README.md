# Data

This folder holds everything the results are computed from (Appendices C.1 to C.3 of the
paper). The five market files are built from public downloads of HELM by the scripts in
this repository (see "Rebuilding the market files" below). We keep them here so that the
results can be rebuilt without downloading anything.

## The five markets: `helm_<date>.npz`

A market is the set of models that a buyer could purchase on a given date, together with
their prices on that date. Each file is one market. It holds the answer of every model in
the market to every query, and the price of each model on that date.

| File | Date | Models | Queries | Cheapest model | Most expensive model |
|---|---|---|---|---|---|
| `helm_2024-01-01.npz` | January 2024 | 15 | 14,038 | $0.1237 | $20.93 |
| `helm_2024-04-01.npz` | April 2024 | 29 | 14,038 | $0.06982 | $20.93 |
| `helm_2024-07-01.npz` | July 2024 | 46 | 14,038 | $0.06982 | $20.93 |
| `helm_2024-10-01.npz` | October 2024 | 43 | 14,038 | $0.04863 | $20.93 |
| `helm_2025-01-01.npz` | January 2025 | 51 | 14,038 | $0.02619 | $20.93 |

Prices are in dollars per 1,000 queries.

Each file holds five arrays:

| Array | Shape | Contents |
|---|---|---|
| `pred` | queries by models | the answer of each model: 0-3 for A-D, 4 for no-parse |
| `truth` | queries | the correct answer, 0-3 |
| `costs` | models | the price, in millionths of a dollar per 1,000 queries (1,000,000 = $1 per 1,000 queries) |
| `models` | models | model names, as written on the HELM leaderboard (`company/model`) |
| `qids` | queries | query identifiers, `subject/id`; the same queries in the same order in every file |

The market files hold only the commercial models. Every market also contains, at price
zero, the four constant rules that give the same letter on every query; `lib/data.py`
adds them when it loads a market (Section 6.1 of the paper).

`helm_answers.npz` holds the same arrays (without `costs`) for all 79 models on the
leaderboard. `lib/data.py` can rebuild any market from it and the price records in
`lib/prices.py`; `checks/check_markets_on_any_date.py` confirms that this gives the saved
files.

**Responses (Appendix C.1).** We use the responses published on the MMLU leaderboard of
HELM (release v1.13.0). HELM is a public benchmark project at Stanford that publishes the
individual response of every evaluated model to every query, not only the scores. Each
prompt begins with five example questions from the same subject, with their correct
answers, followed by the test question. The responses were generated at temperature zero,
with at most one output token. After trimming the whitespace around a response, we count
it as an answer only if it is exactly one of the letters A, B, C or D. Every other
response is coded 4, no-parse, which is always an error.

**Queries.** The test split of MMLU has 14,042 questions. In four of them, two identical
answer options are both marked correct. We drop these four, which leaves 14,038 queries.

**Dates and models (Appendix C.2).** The markets are on the first day of each quarter from
January 2024 to January 2025. We include a model in a market if at least one offer that we
consider is available on the market date. `RULES.md` states which sellers and offers we
consider and how we find the first and last day of each offer, and it lists the five
models on the leaderboard that we leave out of every market.

**Prices (Appendix C.3).** These are historical list prices, not measured bills. On each
market date, we price each model at the cheaper of two offers: the offer from the service
that the HELM authors used to collect its responses, and the offer from its developer. If
neither sells the model on that date, we fall back to Together AI, a company that hosts
open-weight models. The cost of one query is the average number of prompt tokens over all
14,038 queries, as the HELM authors counted it, times the input rate, plus one output
token times the output rate. For offers charged per character, we count the characters in
each prompt excluding whitespace and add one output character.

## The price files

| File | Contents |
|---|---|
| `RULES.md` | Every rule for sellers, offers, first and last days, prices and token counts, with its fallbacks and special cases |
| `price_history.csv` | One row for each model, seller and period during which a price was in force: the first and last day of the offer, the list prices, the average prompt length, the cost per 1,000 queries (over all queries, each supercategory and each subject), and the source of every date and price. `RULES.md` explains every column |
| `prices_by_market.csv` | One row for each model and market: the offer we use, its list prices, the average prompt length, the cost per 1,000 queries, and the source of the price |
| `PRICES.md` | The same records, printed model by model, with every source |
| `prompt_lengths.csv` | For each model: the tokenizer behind its token counts, the average number of prompt tokens, and the average number of characters with and without whitespace |
| `prompt_lengths_by_supercategory.csv`, `prompt_lengths_by_subject.csv` | The same averages over the queries of each supercategory and each subject |
| `prompt_lengths_by_question.npz` | The prompt length of every model on every query (arrays `tokens`, `chars` and `chars_no_space`, queries by models, with `models` and `qids`) |

`lib/prices.py` holds the price records with their sources. `scripts/price_table.py`
writes `price_history.csv` and `prices_by_market.csv` from it, and
`scripts/fetch_prompt_lengths.py` writes the prompt-length files.

## `mmlu_supercategories.json`

The grouping of the 57 subjects of MMLU into four supercategories: STEM (18 subjects),
humanities (13), social sciences (12) and other (14).

We take it from the file [`categories.py`](https://github.com/hendrycks/test/blob/1668818d3b9730255f587f72792441528b991b80/categories.py) in the MMLU repository. The MMLU authors
define the grouping there in two tables. The table `subcategories` assigns each subject to
one of 17 subcategories (for example, `college_mathematics` to `math`). The table
`categories` assigns each subcategory to one of four categories: "STEM", "humanities",
"social sciences" and "other (business, health, misc.)". We combine the two tables, so that
each subject gets one category. We call the four categories supercategories, and we write
the last two names as `social_sciences` and `other`. Within each supercategory, the
subjects are in the order in which `categories.py` lists them.

## Rebuilding the market files

```sh
python scripts/build_data.py
```

This runs four steps in order: `fetch_helm.py` (downloads the HELM responses to
`data/raw/`, about 650 MB with the next step), `fetch_prompt_lengths.py` (prompt lengths
for every model and query), `price_table.py` (`price_history.csv` and
`prices_by_market.csv`) and `build_markets.py --write` (the five market files and
`helm_answers.npz`). It then reports, file by file, whether each rebuilt file is identical
to the copy that was here before. Run on its own, `build_markets.py` compares its result
with the files here, array by array, without overwriting them. The HELM release has no responses file for AI21
Jamba 1.5 Mini on the subject "miscellaneous", so its answers there are read from the full
record of that run.
