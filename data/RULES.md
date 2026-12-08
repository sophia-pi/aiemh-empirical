# How the markets were built

This document states every rule we used to build the markets (Appendices C.2 and C.3 of
the paper), so that a reader can check any number in the results. A **market** is the set
of models that a buyer could purchase on a given date, together with their prices on that
date. A **seller** is a company that sells access to a model and charges a price for each
token or character that the model reads or writes. An **offer** is one seller selling one
model: it has a first day, a last day, and a history of list prices.

Four rules decide each market:

1. **First day of an offer.** When a seller starts selling a model.
2. **Last day of an offer.** When a seller stops selling a model to new customers.
3. **Seller and price.** Which seller's price counts, and what that price was on the date.
4. **Counting tokens.** How a price per token becomes a price per question.

Each rule below has the same three parts: the rule we tried to follow, the fallbacks we
used when the rule could not be applied directly, and the special cases. After the
rules come the models we left out of every market and the benchmark itself.

Three files hold the numbers the rules produce:

- `price_history.csv` (in this folder): one row per model, seller and price period, with
  every date, price and source. Its columns are explained at the end of this document.
- `prices_by_market.csv`: each model's price on each of the five quarterly market dates.
  The two tables give 62 prices per row: over the whole benchmark, each of the four
  supercategories, and each of the 57 subjects (rule 4).
- `prompt_lengths_by_question.npz`: every model's prompt length for every question, from
  which all the averages and prices can be recomputed (`checks/check_group_costs.py`
  does this). It is written by `scripts/fetch_prompt_lengths.py`.

The two tables are printed by `scripts/price_table.py` from `lib/prices.py`, which holds every
date, price and source by hand and is the authority. `PRICES.md` prints the same records
model by model, in prose.

## Words used here

- **HELM** is a public benchmark project at Stanford. Its authors publish the answer of
  every model to every question, not just the scores. All answers used here come from HELM.
- **Seller.** A company that sold access to a model for a price per token or per
  character. One model can have several sellers.
- **Offer.** One seller selling one model: a first day on sale, a last day on sale, a
  unit (per token or per character), and a history of list prices with the day each took
  effect.
- **Collection service.** The seller that the HELM authors called to collect the answers
  of a model. Every HELM run records it as the "model deployment", and the HELM
  configuration file says which company the deployment calls. For most closed models it
  is the developer. For Google's models it is Vertex AI (Google Cloud's model service).
  For 31 models, nearly all of them models whose developers published the weights
  (open-weight models), it is Together AI.
- **Together AI** is a company that hosts open-weight models and sells access per token.
- **Developer's own service.** The service run by the company that developed the model, for
  example DeepSeek's API for DeepSeek V3. For Google, both Vertex AI and the Gemini API
  (Google's developer service, billed through Google AI Studio) count.
- **List price.** The price on the seller's public price page, in dollars per million
  tokens (or per 1,000 characters), separately for input (the text sent to the model) and
  output (the text it sends back). We use list prices, not bills.
- **Token.** The unit most sellers charge by: a short piece of text, usually a word or
  part of a word. Each model has its own **tokenizer**, the program that splits text
  into tokens.
- **Price per 1,000 questions.** The cost, in dollars, of asking a model 1,000 of the
  benchmark's questions. This is the price unit in every table and figure.
- **Wayback.** The Wayback Machine (web.archive.org), a public archive of old web pages.
  "Wayback 2024-05-30" means the copy of a page the archive saved that day.
- **Secondary source.** A dated record kept by someone other than the seller, for
  example the price file of LiteLLM (an open-source project that tracks model prices).

## Market dates

- The first day of every quarter from 2024-01-01 to 2025-01-01 (five dates), saved in
  `helm_<date>.npz`. Some special cases below concern dates before 2024 that no market
  uses.
- A model is in the market of date D if it entered on or before D and had not exited
  by D (rules 1 and 2), and rule 3 finds a price for it on D.

| Market date | Models | Joined since the previous market | Left since the previous market |
|---|---:|---:|---|
| 2024-01-01 | 15 | 15 (first market) | none |
| 2024-04-01 | 29 | 14 | none |
| 2024-07-01 | 46 | 18 | GPT-3.5 Turbo 0613 |
| 2024-10-01 | 43 | 14 | 17: PaLM 2 text-bison, Yi Large preview, and the 15 Together removed on 2024-08-22 (special case 2.3) |
| 2025-01-01 | 51 | 11 | Claude Instant 1.2, PaLM 2 text-unicorn, Qwen 1.5 110B Chat |

Two models joined and left between two market dates, so they are in no market: Gemini
1.5 Pro preview 0409 (on sale 2024-04-09 to 2024-06-13) and Gemini 1.5 Flash preview 0514
(2024-05-14 to 2024-06-23).

## Rule 1. Entry: when a model goes on sale

**The rule.** A model enters the markets on the first day a seller that rule 3 allows
sold it at a public price per token or per character. An offer's first day is the day
the seller started charging for the model, not the day the model was announced or its
weights were published.

**Fallbacks**, in the order we used them:

- **1a.** The seller's own announcement, changelog or release notes, when they date the
  start of paid access. Most first days come from these.
- **1b.** For Together, Together's own model records. A copy of Together's model list
  saved on 2024-05-10 (kept in the open-source lobe-chat project) gives the moment each
  model was added. For models added later, a post by Together or its staff announcing the
  model.
- **1c.** The first dated copy of the seller's price page that lists the model, or a
  dated secondary source. Such dates are marked "secondary" in `lib/prices.py`.

**Special cases.**

- **1.1 Free previews.** A model that was free because it was still a preview enters on
  the first day of the preview, and is priced at its first paid price (special case
  3.1). This applies to Gemini 1.0 Pro (free preview on Vertex from 2023-12-13, paid from
  2024-02-15) and Gemini 2.0 Flash (experimental and free from 2024-12-11, paid from
  2025-02-05). PaLM 2 text-bison also had a free preview (from 2023-05-10), but its
  record starts at its paid launch (2023-06-07). No market date falls between the two.
- **1.2 Free tiers are not a sale.** A free tier or free trial offered while a service
  charged nothing does not make the service a seller. The Gemini API offered Gemini
  models free from late 2023 but charged only from 2024-05-14 (Gemini 1.0 Pro) and
  2024-05-30 (Gemini 1.5 models), so its offers start then. Alibaba's international
  service offered Qwen 2 and Qwen 2.5 only as a "time-limited free trial" through January
  2025, so it is not a seller of them.
- **1.3 Mistral 7B.** On HELM this model is labeled "Mistral 7B v0.1", but its answers came
  from Mistral's paid service (the deployment `mistral-tiny` in HELM), which opened on 2023-12-11
  and served Mistral 7B Instruct v0.2. So the model enters on 2023-12-11, when that
  service opened. Together sold the v0.1 weights earlier, but the answers on HELM are not
  that model's, so Together's earlier offer is not used.
- **1.4 Models the HELM authors ran on their own machines.** Phi-3 Small, Phi-3 Medium,
  Gemma 2 9B, Gemma 2 27B and OLMo 1.7 7B have no collection service: the HELM authors ran
  them on their own computers. These models enter only if the developer sold them: Microsoft's Azure AI serverless service
  sold Phi-3 Medium from 2024-06-01 and Phi-3 Small from 2024-07-25. The other three were
  never sold (see "Models left out of every market").
- **1.5 Paid previews count.** A preview that was charged for counts as on sale: Gemini
  1.5 Pro preview 0409 on Vertex (from 2024-04-09), Jamba-Instruct on AI21 Studio (from
  2024-05-02) and DBRX on Databricks (pay-per-token public preview from 2024-03-27).
- **1.6 Announced before callable.** When a model was announced before buyers could call
  it, the first callable day counts: Claude 3.5 Haiku (announced 2024-10-22, callable
  2024-11-04), GPT-3.5 Turbo 0125 (announced 2024-01-25, released 2024-02-01) and Upstage
  Solar Pro (version dated 2024-11-26, official release 2024-12-05).
- **1.7 A first day bracketed by two records.** Together added Qwen 2.5 72B and 7B
  between 2024-10-11 and 2024-10-14; we use 2024-10-14, the day of Together's post.
  Together's start for DBRX (2024-04-09) rests on one staff post and on DBRX's absence
  from Together's model page on 2024-03-29.

## Rule 2. Exit: when a model stops being on sale

**The rule.** An offer ends on the last day a new customer could buy the model from that
seller: the day before the seller retired it, removed it or closed it to new customers,
whichever came first. A model leaves the markets when none of its offers that rule 3
allows is still in force. If one seller stops but another allowed seller is still
selling, the model stays, at that seller's price.

**Fallbacks**, in the order we used them:

- **2a.** The seller's own deprecation page or notice: OpenAI's deprecations page,
  Anthropic's model deprecations page, Vertex AI's model versions page and table of
  retired models, Together's deprecations page, Mistral's table of models, AI21's
  deprecation table.
- **2b.** When a withdrawal is known but its day is not, the offer ends on the last day a
  dated record shows it on sale.
- **2c.** When no withdrawal before 2025-01-02 was found, the offer is treated as still
  on sale through the last market date (2025-01-31). The column `seller_last_day_source`
  of `price_history.csv` says what was checked, and gives the later withdrawal date when
  one was found.

**Special cases.**

- **2.1 "Deprecated" is not "removed from sale".** Some sellers mark a model deprecated
  months before retiring it, while still selling it. Such a model stays on sale until it is
  retired or closed to new customers. Mistral Large 2402 and Mistral Small 2402 were
  deprecated on 2024-11-30 and retired on 2025-06-16, so they stay in every market.
- **2.2 Closed to new customers counts as withdrawn.** OpenAI closed GPT-3.5 Turbo 0613
  to new users on 2024-06-17 and shut it down on 2024-09-13; its last day is 2024-06-16.
  Google closed PaLM 2 text-unicorn to new projects after 2024-10-09 and retired it on
  2025-04-09; its last day is 2024-10-09. (The text-unicorn date comes from a quotation of
  Google's notice on a forum, a secondary source.)
- **2.3 Together's removals of 2024-08-22.** On that day Together removed 15 of the
  models the HELM authors had run through it: Gemma 7B, Mixtral 8x22B, Llama 2 7B, Llama 2 13B,
  Llama 3 8B, Llama 3 70B, Qwen 1.5 7B, 14B, 32B and 72B, Yi 6B, Yi 34B, Phi-2, OLMo 7B
  and Snowflake Arctic. Their developers sold none of them (Snowflake's own service charged
  in credits; see special case 3.7), so all 15 leave the markets after 2024-08-21. Most of
  these are base models (the raw model before it is tuned to follow instructions).
  Together's deprecations page, read on 2026-11-16, lists every one of them under that
  date. Llama 2 70B and DeepSeek LLM 67B Chat are not on that page, and third-party
  copies of Together's model list show them until February 2025, so they stay.
- **2.4 Qwen 1.5 110B Chat.** Together removed it on 2024-10-29. Alibaba's international
  service (Alibaba Cloud Model Studio) also sold it, at $4 / $12 per million tokens,
  more than Together's $1.80, so until then Together's price counts. After 2024-10-29
  Alibaba is the only seller. Its price page in a Wayback copy of 2024-11-12 still lists
  the model for sale. By the Wayback copy of 2025-01-30, Alibaba's model list calls it a
  "time-limited free trial", which is not a sale. No copy in between was found, so by
  fallback 2b Alibaba's offer ends on 2024-11-12. The model is in the October 2024 market
  at Together's price and out of the January 2025 market.
- **2.5 Yi Large preview.** 01.AI's notice said its international service would be
  "temporarily unavailable starting from August 25th", without a year. We take 2024, so
  the last day is 2024-08-24.
- **2.6 "Discontinuation date".** Vertex's model versions page gives a discontinuation
  date for each version. We take it as the first day off sale: Gemini 1.5 Pro preview
  0409 (June 14, 2024), Gemini 1.5 Flash preview 0514 (June 24, 2024) and PaLM 2
  text-bison@001 (July 6, 2024) have last days 2024-06-13, 2024-06-23 and 2024-07-05.
- **2.7 Claude Instant 1.2.** Anthropic retired it on 2024-11-06; its last day is
  2024-11-05.
- **2.8 January 2025.** Withdrawals were researched up to 2025-01-01. Every later
  withdrawal date we found falls after January 2025.

## Rule 3. Seller and price

**The rule.** On each date, a model is priced at the cheaper of two list prices in force
that day: that of the collection service, and that of the developer's own service. Only sellers that
were selling on that date (rules 1 and 2) are compared. "Cheaper" compares the price of
one question (rule 4), because the two services may charge by different units. A tie
goes to the collection service. The developer runs the original model, so the answers on
HELM still apply to it.

**Fallbacks**, in the order we used them:

- **3a. Fallback seller.** If neither the collection service nor the developer sold the model on the
  date, Together AI's price is used. If Together did not sell it either, the model is
  out of that market. (In the end no model needed this fallback: every Together offer we
  use is the collection service of its model.)
- **3b. Sources of a price.** The seller's own price page, mostly from Wayback copies;
  then the seller's announcement; then a dated secondary source (the LiteLLM price file,
  copies of Together's price list kept by Helicone or lobe-chat, a news report). Every
  price row in `price_history.csv` carries its source in `price_source`.
- **3c. A price change whose day is unknown.** The change is dated by the first record
  that shows the new price. Exceptions are listed in special case 3.12.
- **3d. Currency.** Mistral first priced in euros only. Its price on 2024-01-01 is
  converted at the European Central Bank's rate of 2023-12-29 (1.1050 dollars per euro).

**Special cases.**

- **3.1 Free previews are priced at their first paid price.** A buyer who saw a free
  preview's results would be paying by the time they used it. The rows are marked
  `stand_in = yes`. Gemini 1.0 Pro from 2023-12-13 to 2024-02-14: Vertex's price at
  general availability. Gemini 2.0 Flash from 2024-12-11: the price at general
  availability on 2025-02-05, which was lower on the Gemini API ($0.10 / $0.40 per
  million tokens) than on Vertex ($0.15 / $0.60), so the Gemini API's counts.
- **3.2 Gemini 1.5 Flash on Vertex while it was free.** Vertex's price page of
  2024-06-01 lists Gemini 1.5 Flash's price but says it "remains free" until
  2024-06-14. Gemini 1.5 Flash preview 0514 (2024-05-14 to 2024-06-23) and Gemini 1.5
  Flash 001 (from 2024-05-24) are priced at that listed price from their first day, in
  the spirit of special case 3.1, but these rows are not marked as stand-ins. From
  2024-05-30 the Gemini API's price for Flash 001 was lower and is the one used.
- **3.3 Google's two services.** Vertex AI charged per character for PaLM 2 and Gemini
  1.0 and 1.5, and per token for Gemini 2.0. The Gemini API charged per token. Rule 4
  turns both into a price per question before they are compared. At "the same" list
  price (Vertex's price per 1,000 characters equal to a quarter of the Gemini API's price
  per 1,000 tokens), Vertex is about 11 percent cheaper per question. The Gemini API was
  cheaper for Gemini 1.5 Pro from 2024-05-30 to 2024-10-06, for Gemini 1.5 Flash 001
  from 2024-05-30 to 2024-08-11, and for Gemini 2.0 Flash.
- **3.4 Only services sold outside China count.** Alibaba's China-region service sold
  Qwen 2 and Qwen 2.5 in yuan, cheaper than Together. It is not counted. DeepSeek's own
  service of early 2024 is not used for DeepSeek LLM 67B Chat, for three reasons: it was
  not plainly the same model (its model had a 16K context; the published 67B chat model
  has 4K), a price per token is first seen only on 2024-04-25 (by 2024-05-08 the same
  name served DeepSeek-V2), and paying required Chinese identity verification.
- **3.5 Other hosts are not searched.** A third-party host other than the collection
  service might run a compressed copy of a model that answers differently from the one the
  HELM authors tested, so only the collection service, the developer and Together count.
- **3.6 Developers' services that could never be cheaper are not recorded.** Mistral sold
  Mistral 7B for $0.25 / $0.25 per million tokens throughout 2024, more than Together's
  $0.20 for Mistral 7B Instruct v0.3, so it is not recorded as an offer for that model.
- **3.7 No public dollar price, no offer.** Writer sold its Palmyra models only under
  contract (see "Models left out of every market"). Snowflake's own service sold Arctic
  in Snowflake credits, whose dollar price depends on the customer's contract and cloud
  region, so it is not an offer.
- **3.8 DeepSeek V3.** DeepSeek sold it from 2024-12-26 at an introductory price of
  $0.14 per million input tokens (for input not already cached) and $0.28 per million
  output tokens, until 2025-02-08. Together sold it from 2025-01-06 at $1.25 / $1.25.
  DeepSeek's price is the one used on every date.
- **3.9 Databricks' prices.** Databricks priced DBRX in its own billing units. They are
  converted at $0.070 per unit (US East). The cut to $0.75 / $2.25 on 2024-05-24 is dated
  only by the LiteLLM price file.
- **3.10 Discounts are ignored.** Batch processing, cheaper repeated prompts, volume
  deals and free tiers are all left out. Where a seller's price depended on prompt
  length (Gemini 1.5), the price for short prompts is used, since every prompt here is
  far below the threshold.
- **3.11 Unconfirmed prices** (each rests on one secondary source or could not be
  confirmed; `OPEN` in `lib/prices.py`):
  - Llama 2 70B on 2023-10-01: $1.00 (Together's page of 2023-10-17) or $3.00 (Together's
    post of 2023-08-11). The cut is dated 2023-10-01 (special case 3.12). No market date
    depends on it now that the first is 2024-01-01.
  - Llama 2 13B on 2024-07-01: last seen on 2024-05-10.
  - Phi-3 Medium on Azure: the cut from $0.45 / $1.35 to $0.17 / $0.68 came between
    2024-06-01 and 2024-11-08. Dated 2024-11-08.
  - Phi-3 Small on Azure: the launch price was not found. The price by 2024-11-08
    ($0.15 / $0.60) is used from its first day.
  - Mistral Large 2402 and Small 2402: whether Mistral repriced them on 2024-09-17 is not
    stated; the earlier prices are kept.
  - Gemini 1.5 Flash on the Gemini API: the cut to $0.075 came between the copies of
    2024-08-07 and 2024-08-12. Dated 2024-08-12, when Vertex cut its own price.
- **3.12 Price changes dated other than by fallback 3c.** Claude Instant 1.2's cut
  (between 2023-11-21 and 2023-12-12) is dated 2023-11-21. PaLM 2 text-bison's cut (by
  2023-12-22) is dated 2023-12-13. Llama 2 70B's cut (between 2023-08-12 and 2023-10-17)
  is dated 2023-10-01. None of them affects a market date: all three fall before
  2024-01-01, the first market date.

## Rule 4. Counting tokens: from a price per token to a price per question

**The rule.** A model's price per question over a group of questions is the model's
average prompt length over that group times the input price, plus one token times the
output price. The average prompt length is the total number of tokens in the group's
prompts, counted with the model's own tokenizer, divided by the number of questions in
the group. Multiplying by 1,000 gives the price per 1,000 questions.

Every model gets 62 such prices on each date, one for each group:

- the whole benchmark (all 14,038 questions); this is the price the markets and the
  figures use, and the one rule 3 compares;
- each of MMLU's four supercategories (STEM, humanities, social sciences, other);
- each of the 57 subjects.

The HELM authors counted the tokens of every prompt they sent, with the tokenizer they use
for that model, and saved the count of each question in the run's answers file (one run is one
model on one subject). We read every one of these counts
(`prompt_lengths_by_question.npz`, from `scripts/fetch_prompt_lengths.py`) and average
them over each group (`prompt_lengths.csv`, `prompt_lengths_by_supercategory.csv`,
`prompt_lengths_by_subject.csv`, rounded to two decimals). The seller and its list
price are the ones rule 3 picks on the whole benchmark, for every group.

A worked example. GPT-4 (`openai/gpt-4-0613`) cost $30 per million input tokens and $60
per million output tokens. Over the whole benchmark its prompts average 695.58 tokens.
One question costs 695.58 × $30 / 1,000,000 = $0.0208674 for the input, plus
1 × $60 / 1,000,000 = $0.00006 for the output, which is $0.0209274. So 1,000 questions
cost $20.93. Its world religions prompts average 268.56 tokens, so 1,000 world religions
questions cost $8.12; its high school European history prompts average 2,791.07 tokens
(each worked example quotes a long passage), so 1,000 of those cost $83.79.

**Fallbacks:**

- **4a. Developers that publish no tokenizer.** The HELM authors then counted with a stand-in
  tokenizer, and we accept their counts: an older Claude tokenizer for every Claude model, GPT-2's
  for Amazon Nova, Gemma's for Gemini, Yi 6B's for Yi Large, Mistral 7B's for Mistral
  Large 2402 and Mistral Small 2402, and Solar Pro preview's for Solar Pro 241126.
- **4b. Sellers that charge per character.** Vertex AI charged per character for PaLM 2
  and Gemini 1.0 and 1.5. For those offers the prompt length is the average number of
  characters in the HELM prompts, not counting whitespace (Vertex's own counting rule), and
  the output is one character. We counted characters on the full prompts the HELM authors sent to
  Gemini 1.5 Pro 001, and adjusted each model's count for its own instruction line (see
  "The benchmark"), question by question. A worked example: Gemini 1.5 Pro 001 on Vertex
  from 2024-06-14 cost $0.00125 per 1,000 input characters and $0.00375 per 1,000 output
  characters. Its prompts average 2,589.71 characters. One question costs
  2,589.71 × $0.00125 / 1,000 plus 1 × $0.00375 / 1,000, which is $0.00324, or $3.24 per
  1,000 questions.
- **4c. A run without its counts.** The HELM release has no answers file for AI21 Jamba
  1.5 Mini on the "miscellaneous" subject, so that run's per-question counts are
  missing. They are taken from Jamba 1.5 Large, whose count equals Jamba 1.5 Mini's on
  every one of the 13,259 questions both have, and whose average on "miscellaneous"
  equals the average saved on HELM for Jamba 1.5 Mini there.

**Special cases.**

- **4.1 One output token is not a guess.** The HELM authors allowed at most one output token in
  all 4,503 of their MMLU runs (79 models, 57 subjects).
- **4.2 Gemini's token count checked against Google's own tokenizer.** The file Google's
  own Vertex AI software uses to count Gemini 1.0 and 1.5 tokens is Gemma's tokenizer,
  the one the HELM authors used. Recounting all 14,042 HELM prompts with it gives the HELM
  average over them exactly (724.65 tokens). Gemini 2.0 uses a newer tokenizer (Gemma 3's, according to Google's
  Gemma 3 report); it gives 724.68, too close to change any price.
- **4.3 The token counts match the sellers rule 3 picks.** Where rule 3 picks a seller
  other than the collection service, we recounted the HELM prompts with that seller's tokenizer.
  Over all 14,042 prompts, DeepSeek V3 with its own tokenizer gives 695.96 tokens and
  DBRX with OpenAI's GPT-4 tokenizer (which DBRX uses) gives 695.52, both equal to
  the HELM counts over the same prompts.
- **4.4 Whitespace.** Vertex did not count whitespace, so the character counts leave it
  out. Token counts include it, as tokenizers do.
- **4.5 The four dropped questions** (see "The benchmark") are left out of every
  average, since the count of each question is saved on HELM.
- **4.6 Formatting tokens.** A seller's chat interface may add a few tokens of its own to
  each call (for example, markers for who is speaking). These are not counted. They
  would add a handful of tokens to prompts of about 700.
- **4.7 Prompt lengths differ a little between models** because the HELM authors used four versions
  of the instruction line (see "The benchmark") and because tokenizers differ.
  Whole-benchmark averages run from 540 to 823 tokens per model, median 725. They differ
  far more between subjects: with GPT-4's tokenizer, from 269 tokens (world religions)
  to 2,791 (high school European history).
- **4.8 One seller for every group.** Rule 3 picks the seller on the whole benchmark,
  and that seller's price is used for every supercategory and subject. For Google's
  Gemini models, which two services sold (one per character, one per token), the other
  service would have been cheaper on a few subjects, because characters per token vary
  between subjects: by up to 24 percent on electrical engineering for Gemini 1.5 Pro and
  Flash in July 2024, and by about 10 percent on security studies and business ethics
  later. No other model has a second seller on these dates.

## Models left out of every market

The MMLU leaderboard of HELM has 79 models. Five are in no market, because no seller that
rule 3 allows sold them at a public price:

| Model | Why it is left out |
|---|---|
| `writer/palmyra-x-v3` | Writer sold it to business customers under contract only, with no public price per token. Left out by decision. |
| `writer/palmyra-x-004` | No public price per token. Left out by decision. |
| `google/gemma-2-9b` | The HELM authors ran the base model on their own machines. Google sold no access per token, and Together sold only the instruction-tuned version (from 2024-07-16), which is a different model. Not priced at the instruction-tuned version's price, by decision. |
| `google/gemma-2-27b` | As Gemma 2 9B. |
| `allenai/olmo-1.7-7b` | The HELM authors ran it on their own machines. The Allen Institute sold no access per token and Together never sold it. |

The other 74 models include the two Gemini previews that joined and left between two
market dates (see "Market dates"); the other 72 are each in at least one market.

## The benchmark

The questions are those of MMLU, a multiple-choice benchmark of four-option questions
across 57 subjects, exactly as the HELM authors ran it for their MMLU leaderboard (release v1.13.0).

- **Questions.** The HELM authors ran the whole test split of MMLU: 14,042 questions. Four of them have
  two identical answer options both marked correct, so they have no single right letter.
  We leave these four out, which leaves 14,038:
  `elementary_mathematics/id159`, `high_school_macroeconomics/id231`,
  `international_law/id69` and `sociology/id224`.
- **Duplicates are kept.** 105 pairs of questions are exact duplicates (the same question
  and the same four options). 78 of these pairs are shared between the clinical knowledge
  and college medicine subjects; most of the rest sit within one subject (11 in college
  physics, 11 in high school psychology). Another 51 groups of questions (123 questions)
  share a question's wording but not all of its options. The HELM authors keep all of them, and so
  do we.
- **Question identifiers** are `subject/HELM-instance-id`, for example
  `astronomy/id21`. Questions are sorted by identifier, and every market file holds the
  same questions in the same order.
- **Prompt.** Each question was sent as one prompt: an instruction line, then five
  worked examples (questions with their answers), then the question, ending in
  "Answer:". The five examples are the five questions of MMLU's small development split
  for that subject, so every question of a subject is shown the same five (checked on
  all 57 subjects).
- **Instruction line.** The HELM authors used four versions, which differ only in their first
  words:
  - "The following are multiple choice questions (with answers) about [subject]." (34
    models)
  - the same, preceded by "Answer with only a single letter." (41 models)
  - the same, preceded by "Answer only the last question with only a single letter." (3
    models: Yi Large preview, Command R, Command R+)
  - the same, preceded twice by "Answer with only a single letter." (1 model: Claude 3.5
    Sonnet 20240620)
- **Settings.** Temperature 0, at most one output token, one completion per question,
  identical in all 4,503 runs.
- **Reading the answers.** A reply counts as a letter only if, once surrounding spaces
  are removed, it is exactly A, B, C or D. Anything else, including an empty reply, is
  no-parse (stored as 4). No-parse is a fifth output that is always wrong. In unanimous
  correction, if every model on the panel S gives no-parse, the group gives no-parse and
  errs. In the hard cores and the generalized weighted vote, it is a fifth output
  alongside A-D, and a fifth label (K = 5) that is never the correct answer.
- **One missing file.** One run has no answers file in the HELM release (AI21 Jamba 1.5
  Mini on the "miscellaneous" subject), so its answers are read from that run's full
  record.
- **Subject groups.** MMLU's grouping of its 57 subjects into four supercategories
  (STEM, humanities, social sciences, other) is taken from the MMLU repository's
  `categories.py` (`mmlu_supercategories.json`).
- **The answers do not depend on the market date.** The HELM authors ran each model once. A market
  uses those answers on every date the model is on sale, which assumes that the model a
  seller sold on that date is the one the HELM authors ran. Every seller here sold a fixed, dated
  version, except where noted in special case 1.3 (Mistral 7B) and the aliases of Cohere's
  Command R and R+, which still pointed at the versions the HELM authors ran in December 2024.

`data/README.md` describes the market files, and `scripts/build_markets.py` rebuilds
them from the HELM downloads step by step.

## The columns of `price_history.csv`

One row per model, seller and price period (112 rows), 87 columns. A model with no
seller has one row, with `in_markets` = never and the reason in `note`. Days are counted
up to 2025-01-31. `prices_by_market.csv` has one row per model and quarterly market date,
with the seller, unit, list prices, `prompt_length`, `stand_in`, the price source, and the
same 62 cost columns.

| Column | Meaning |
|---|---|
| `model` | the name of the model on HELM |
| `developer` | the company that developed it |
| `open_weights` | yes if the developer published the weights |
| `released`, `released_source` | the public release date, and where it comes from |
| `collection_service` | the deployment name of the model in HELM (the collection service) |
| `in_markets` | the days the model is in the markets, from rules 1 to 3; the same on every row of a model |
| `seller` | the seller of this offer |
| `role` | the collection service, the developer's own service, or Together AI (fallback) |
| `unit` | dollars per million tokens, or dollars per 1,000 characters |
| `seller_first_day`, `seller_first_day_source` | the offer's first day on sale (rule 1), and its source |
| `seller_last_day` | the offer's last day on sale (rule 2); empty if no withdrawal before 2025-01-02 was found |
| `seller_last_day_source` | the source of the last day, or what was checked if there is none; for offers still on sale it gives the later withdrawal date when one was found |
| `removed_from_sale` | the first day the seller no longer sold the model to new customers (it retired the model, removed it, or closed it to new customers): the day after `seller_last_day`, or, for removals after 2025-01-01, the date the seller's notice gives |
| `price_from`, `price_until` | the days this list price was in force for this seller; `price_until` is empty if it was still in force on 2025-01-31 |
| `input_price`, `output_price` | the list price, in the unit above |
| `prompt_length` | the average prompt length the price is applied to: tokens, or characters without whitespace for per-character offers (rule 4) |
| `output_length` | one token, or one character |
| `cost_per_1k_questions` | the price per 1,000 questions, in dollars, over the whole benchmark, for this row |
| `cost_per_1k_super_<supercategory>` (4 columns) | the same over the questions of one supercategory (`STEM`, `humanities`, `social_sciences`, `other`) |
| `cost_per_1k_subject_<subject>` (57 columns) | the same over the questions of one subject, in alphabetical order |
| `stand_in` | yes if the row is a free preview priced at its first paid price (special case 3.1) |
| `price_source` | where the list price comes from |
| `days_rule_picks_this_price` | the days on which rule 3 picks this row; empty if it is never the cheaper allowed price |
| `note` | why a seller was or was not counted, where that needed a judgment |

To check a model's price on a date: find the row of that model whose
`days_rule_picks_this_price` contains the date, then multiply as in the worked examples
of rule 4. `prices_by_market.csv` has the same result for the five market dates, one
row per model and date.

## Rebuilding everything

```sh
python scripts/build_all.py --from-scratch
```

This one command downloads the HELM answers into `data/raw/` and rebuilds the prompt
lengths, the price tables and the market files (`scripts/build_data.py`), recomputes every
figure and table of the paper, and runs the checks in `checks/`. Among them,
`check_markets_on_any_date.py` confirms that the markets built two ways are identical, and
`check_group_costs.py` recomputes every price from the per-question prompt lengths.
