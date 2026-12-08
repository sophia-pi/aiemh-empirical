# Where each model's price comes from

Every model in our markets has, on each market date, either a price per question or no
price at all (it was not on sale that day). MMLU is a multiple-choice benchmark of
four-option questions across 57 subjects. The authors of HELM (a public benchmark project
at Stanford) published the answer of every model to all 14,038 of the test questions that we use.

`RULES.md` in this folder states the four rules that decide every price and every
on-sale date, each with its fallbacks and special cases: when a model goes on sale
(rule 1), when it stops (rule 2), which seller's price counts (rule 3), and how a price
per token becomes a price per question (rule 4). It also lists the models left out of
every market and describes the benchmark. This file prints the result: how many models
are on sale on each market date, every model's price on each date, and the source of
every date and price, model by model.

The prices themselves live in `lib/prices.py`, which is the authority, with a source for
every price and every first and last day on sale. `price_history.csv` (from
`scripts/price_table.py`) holds the same records as a table, one row per model, seller
and price period. If `lib/prices.py` changes, this file has to be updated.

In brief:

1. **First day of an offer.** A seller's offer starts on the first day it charged for the model. Free
   previews start on the first day of the preview, at their first paid price.
2. **Last day of an offer.** An offer ends on the last day a new customer could buy the model from that
   seller. A model is out of a market once no allowed seller sells it.
3. **Seller and price.** The cheaper, on the date, of the list prices of the collection
   service (the service that the HELM authors called to collect the answers of the model)
   and of the developer's own service; Together AI (a company that
   hosts open-weight models) only if neither was selling.
4. **Counting tokens.** The model's own average prompt length over all questions, as the
   HELM authors counted it, plus one output token (characters without whitespace, plus one output
   character, for Google's Vertex AI, which charged per character).

## How many models are on sale

| Market date | Models on sale |
|---|---:|
| 2024-01-01 | 15 |
| 2024-04-01 | 29 |
| 2024-07-01 | 46 |
| 2024-10-01 | 43 |
| 2025-01-01 | 51 |

Of the 79 models, five never make any market: Writer's two Palmyra models (no public price), Gemma 2 9B and 27B (Together sold only the instruction-tuned versions, and nobody sold the base models the HELM authors ran) and OLMo 1.7 7B (nobody sold it). Two more, Gemini 1.5 Pro preview 0409 and Gemini 1.5 Flash preview 0514, went on sale and were withdrawn between two of these dates, so they are in no market.

## Price per 1,000 questions on each market date

Dollars per 1,000 questions. A blank cell means no seller sold the model that day. The seller column names the services the rule picks; a dagger (†) marks a seller other than the collection service on that date (the developer's own, because it was cheaper or the collection service was not selling, or Together as the fallback), and an asterisk (*) a stand-in price for a free preview.

| Model | Seller | Jan 2024 | Apr 2024 | Jul 2024 | Oct 2024 | Jan 2025 |
|---|---|---:|---:|---:|---:|---:|
| `openai/gpt-4-0613` | OpenAI API | 20.93 | 20.93 | 20.93 | 20.93 | 20.93 |
| `openai/gpt-4-1106-preview` | OpenAI API | 6.986 | 6.986 | 6.986 | 6.986 | 6.986 |
| `openai/gpt-4-turbo-2024-04-09` | OpenAI API |  |  | 7.056 | 7.056 | 7.056 |
| `openai/gpt-4o-2024-05-13` | OpenAI API |  |  | 3.512 | 3.512 | 3.512 |
| `openai/gpt-4o-2024-08-06` | OpenAI API |  |  |  | 1.759 | 1.759 |
| `openai/gpt-4o-mini-2024-07-18` | OpenAI API |  |  |  | 0.1055 | 0.1055 |
| `openai/gpt-3.5-turbo-0613` | OpenAI API | 1.045 | 1.045 |  |  |  |
| `openai/gpt-3.5-turbo-0125` | OpenAI API |  | 0.3528 | 0.3528 | 0.3528 | 0.3528 |
| `anthropic/claude-instant-1.2` | Anthropic API | 0.6392 | 0.6392 | 0.6392 | 0.6392 |  |
| `anthropic/claude-2.1` | Anthropic API | 6.392 | 6.392 | 6.392 | 6.392 | 6.392 |
| `anthropic/claude-3-opus-20240229` | Anthropic API |  | 11.04 | 11.04 | 11.04 | 11.04 |
| `anthropic/claude-3-sonnet-20240229` | Anthropic API |  | 2.208 | 2.208 | 2.208 | 2.208 |
| `anthropic/claude-3-haiku-20240307` | Anthropic API |  | 0.184 | 0.184 | 0.184 | 0.184 |
| `anthropic/claude-3-5-sonnet-20240620` | Anthropic API |  |  | 2.235 | 2.235 | 2.235 |
| `anthropic/claude-3-5-sonnet-20241022` | Anthropic API |  |  |  |  | 2.208 |
| `anthropic/claude-3-5-haiku-20241022` | Anthropic API |  |  |  |  | 0.5888 |
| `google/text-bison@001` | Google Vertex AI | 0.6409 | 0.6409 | 0.6409 |  |  |
| `google/text-unicorn@001` | Google Vertex AI | 6.412 | 6.412 | 6.412 | 6.412 |  |
| `google/gemini-1.0-pro-001` | Google Vertex AI | 0.3206* | 0.3206 | 0.3206 | 0.3206 | 0.3206 |
| `google/gemini-1.5-pro-preview-0409` | Google Vertex AI (on sale only between these dates) |  |  |  |  |  |
| `google/gemini-1.5-pro-001` | Google Gemini API, Google Vertex AI |  |  | 2.547† | 0.9109† | 0.8105 |
| `google/gemini-1.5-pro-002` | Google Gemini API, Google Vertex AI |  |  |  | 0.9109† | 0.8105 |
| `google/gemini-1.5-flash-preview-0514` | Google Vertex AI (on sale only between these dates) |  |  |  |  |  |
| `google/gemini-1.5-flash-001` | Google Gemini API, Google Vertex AI |  |  | 0.2547† | 0.04863 | 0.04863 |
| `google/gemini-1.5-flash-002` | Google Vertex AI |  |  |  | 0.04863 | 0.04863 |
| `google/gemini-2.0-flash-exp` | Google Gemini API |  |  |  |  | 0.07287†* |
| `google/gemma-7b` | Together AI |  | 0.1435 | 0.1435 |  |  |
| `google/gemma-2-9b` | none |  |  |  |  |  |
| `google/gemma-2-27b` | none |  |  |  |  |  |
| `amazon/nova-pro-v1:0` | Amazon Bedrock |  |  |  |  | 0.5988 |
| `amazon/nova-lite-v1:0` | Amazon Bedrock |  |  |  |  | 0.04491 |
| `amazon/nova-micro-v1:0` | Amazon Bedrock |  |  |  |  | 0.0262 |
| `cohere/command-r` | Cohere API |  | 0.3715 | 0.3715 | 0.3715 | 0.3715 |
| `cohere/command-r-plus` | Cohere API |  |  | 2.235 | 2.235 | 2.235 |
| `mistralai/mistral-large-2402` | Mistral API |  | 6.399 | 3.199 | 3.199 | 3.199 |
| `mistralai/mistral-large-2407` | Mistral API |  |  |  | 1.62 | 1.62 |
| `mistralai/mistral-small-2402` | Mistral API |  | 1.6 | 0.7999 | 0.7999 | 0.7999 |
| `mistralai/open-mistral-nemo-2407` | Mistral API |  |  |  | 0.1083 | 0.1083 |
| `mistralai/mistral-7b-v0.1` | Mistral API | 0.1237 | 0.1995 | 0.1995 | 0.1995 | 0.1995 |
| `mistralai/mistral-7b-instruct-v0.3` | Together AI |  |  | 0.1614 | 0.1614 | 0.1614 |
| `mistralai/mixtral-8x7b-32kseqlen` | Together AI | 0.4787 | 0.4787 | 0.4787 | 0.4787 | 0.4787 |
| `mistralai/mixtral-8x22b` | Together AI |  |  | 0.9574 |  |  |
| `ai21/jamba-instruct` | AI21 Studio |  |  | 0.2706 | 0.2706 | 0.2706 |
| `ai21/jamba-1.5-large` | AI21 Studio |  |  |  | 1.51 | 1.51 |
| `ai21/jamba-1.5-mini` | AI21 Studio |  |  |  | 0.1506 | 0.1506 |
| `deepseek-ai/deepseek-v3` | DeepSeek API |  |  |  |  | 0.09772† |
| `deepseek-ai/deepseek-llm-67b-chat` | Together AI |  |  | 0.6646 | 0.6646 | 0.6646 |
| `meta/llama-2-7b` | Together AI | 0.1629 | 0.1629 | 0.1629 |  |  |
| `meta/llama-2-13b` | Together AI | 0.1833 | 0.1833 | 0.1833 |  |  |
| `meta/llama-2-70b` | Together AI | 0.7331 | 0.7331 | 0.7331 | 0.7331 | 0.7331 |
| `meta/llama-3-8b` | Together AI |  |  | 0.1393 |  |  |
| `meta/llama-3-70b` | Together AI |  |  | 0.6268 |  |  |
| `meta/llama-3.1-8b-instruct-turbo` | Together AI |  |  |  | 0.1266 | 0.1266 |
| `meta/llama-3.1-70b-instruct-turbo` | Together AI |  |  |  | 0.619 | 0.619 |
| `meta/llama-3.1-405b-instruct-turbo` | Together AI |  |  |  | 2.462 | 2.462 |
| `meta/llama-3.2-11b-vision-instruct-turbo` | Together AI |  |  |  | 0.1266 | 0.1266 |
| `meta/llama-3.2-90b-vision-instruct-turbo` | Together AI |  |  |  | 0.8441 | 0.8441 |
| `meta/llama-3.3-70b-instruct-turbo` | Together AI |  |  |  |  | 0.619 |
| `qwen/qwen1.5-7b` | Together AI |  | 0.1418 | 0.1418 |  |  |
| `qwen/qwen1.5-14b` | Together AI |  | 0.2128 | 0.2128 |  |  |
| `qwen/qwen1.5-32b` | Together AI |  |  | 0.5674 |  |  |
| `qwen/qwen1.5-72b` | Together AI |  | 0.6383 | 0.6383 |  |  |
| `qwen/qwen1.5-110b-chat` | Together AI |  |  | 1.289 | 1.289 |  |
| `qwen/qwen2-72b-instruct` | Together AI |  |  | 0.6446 | 0.6446 | 0.6446 |
| `qwen/qwen2.5-72b-instruct-turbo` | Together AI |  |  |  |  | 0.8594 |
| `qwen/qwen2.5-7b-instruct-turbo` | Together AI |  |  |  |  | 0.2149 |
| `01-ai/yi-6b` | Together AI | 0.1515 | 0.1515 | 0.1515 |  |  |
| `01-ai/yi-34b` | Together AI | 0.6061 | 0.6061 | 0.6061 |  |  |
| `01-ai/yi-large-preview` | 01.AI international API |  |  | 2.312 |  |  |
| `microsoft/phi-2` | Together AI |  | 0.06982 | 0.06982 |  |  |
| `microsoft/phi-3-small-8k-instruct` | Microsoft Azure AI serverless |  |  |  | 0.106† | 0.106† |
| `microsoft/phi-3-medium-4k-instruct` | Microsoft Azure AI serverless |  |  | 0.3714† | 0.3714† | 0.1405† |
| `allenai/olmo-7b` | Together AI |  | 0.1392 | 0.1392 |  |  |
| `allenai/olmo-1.7-7b` | none |  |  |  |  |  |
| `databricks/dbrx-instruct` | Databricks Foundation Model API |  | 1.572† | 0.5239† | 0.5239† | 0.5239† |
| `snowflake/snowflake-arctic-instruct` | Together AI |  |  | 1.955 |  |  |
| `upstage/solar-pro-241126` | Upstage API |  |  |  |  | 0.2059 |
| `writer/palmyra-x-v3` | none |  |  |  |  |  |
| `writer/palmyra-x-004` | none |  |  |  |  |  |

## Sources, model by model

For each model: its public release date and source; the collection service (its deployment name in HELM); and each seller the rule can pick, with the days it was on sale and every price in force from its start to January 2025. Prices are input / output, in dollars per million tokens unless marked per 1,000 characters.

**`openai/gpt-4-0613`**. Released 2023-06-13 (openai.com/index/function-calling-and-other-api-updates (2023-06-13)). Collection service: `openai/gpt-4-0613`.
- OpenAI API (collection service): on sale from 2023-06-13 (launch post 2023-06-13); no withdrawal before 2025-01-02 (OpenAI deprecations page (developers.openai.com/api/docs/deprecations): on sale until 2026-10-23).
  - From 2023-06-13: 30 / 60 per million tokens. openai.com/pricing, Wayback 2023-10-03 (gpt-4 8K); launch post 2023-06-13.

**`openai/gpt-4-1106-preview`**. Released 2023-11-06 (OpenAI changelog (2023-11-06, DevDay)). Collection service: `openai/gpt-4-1106-preview`.
- OpenAI API (collection service): on sale from 2023-11-06 (OpenAI changelog 2023-11-06); no withdrawal before 2025-01-02 (OpenAI deprecations page (developers.openai.com/api/docs/deprecations): on sale until 2026-10-23).
  - From 2023-11-06: 10 / 30 per million tokens. OpenAI DevDay post 2023-11-06; openai.com/pricing, Wayback 2024-04-10.

**`openai/gpt-4-turbo-2024-04-09`**. Released 2024-04-09 (OpenAI changelog (2024-04-09)). Collection service: `openai/gpt-4-turbo-2024-04-09`.
- OpenAI API (collection service): on sale from 2024-04-09 (OpenAI changelog 2024-04-09); no withdrawal before 2025-01-02 (OpenAI deprecations page (developers.openai.com/api/docs/deprecations): on sale until 2026-10-23).
  - From 2024-04-09: 10 / 30 per million tokens. openai.com/pricing, Wayback 2024-04-10.

**`openai/gpt-4o-2024-05-13`**. Released 2024-05-13 (OpenAI GPT-4o launch, 2024-05-13). Collection service: `openai/gpt-4o-2024-05-13`.
- OpenAI API (collection service): on sale from 2024-05-13 (OpenAI GPT-4o launch 2024-05-13); no withdrawal before 2025-01-02 (OpenAI deprecations page (developers.openai.com/api/docs/deprecations): on sale until 2026-10-23).
  - From 2024-05-13: 5 / 15 per million tokens. openai.com/api/pricing, Wayback 2024-07-02 and 2024-12-28.

**`openai/gpt-4o-2024-08-06`**. Released 2024-08-06 (OpenAI Structured Outputs post, 2024-08-06). Collection service: `openai/gpt-4o-2024-08-06`.
- OpenAI API (collection service): on sale from 2024-08-06 (OpenAI post 2024-08-06); no withdrawal before 2025-01-02 (OpenAI deprecations page (developers.openai.com/api/docs/deprecations): on sale until 2027-01-14).
  - From 2024-08-06: 2.5 / 10 per million tokens. OpenAI Structured Outputs post 2024-08-06, Wayback 2024-08-11.

**`openai/gpt-4o-mini-2024-07-18`**. Released 2024-07-18 (OpenAI GPT-4o mini post, 2024-07-18). Collection service: `openai/gpt-4o-mini-2024-07-18`.
- OpenAI API (collection service): on sale from 2024-07-18 (OpenAI post 2024-07-18); no withdrawal before 2025-01-02 (OpenAI deprecations page (developers.openai.com/api/docs/deprecations): on sale until 2027-01-14).
  - From 2024-07-18: 0.15 / 0.6 per million tokens. OpenAI GPT-4o mini post 2024-07-18, Wayback 2024-07-20.

**`openai/gpt-3.5-turbo-0613`**. Released 2023-06-13 (openai.com/index/function-calling-and-other-api-updates (2023-06-13)). Collection service: `openai/gpt-3.5-turbo-0613`.
- OpenAI API (collection service): on sale from 2023-06-13 (OpenAI post 2023-06-13); last day on sale 2024-06-16 (rule 2) (OpenAI deprecations page (developers.openai.com/api/docs/deprecations): 'As of June 17, 2024, only existing users ... will be able to continue'; shut down 2024-09-13).
  - From 2023-06-13: 1.5 / 2 per million tokens. OpenAI post 2023-06-13; openai.com/pricing, Wayback 2024-02-02.

**`openai/gpt-3.5-turbo-0125`**. Released 2024-02-01 (OpenAI changelog (announced 2024-01-25, released 2024-02-01)). Collection service: `openai/gpt-3.5-turbo-0125`.
- OpenAI API (collection service): on sale from 2024-02-01 (OpenAI changelog: released 2024-02-01); no withdrawal before 2025-01-02 (OpenAI deprecations page (developers.openai.com/api/docs/deprecations): on sale until 2026-10-23).
  - From 2024-02-01: 0.5 / 1.5 per million tokens. OpenAI post 2024-01-25; openai.com/pricing, Wayback 2024-02-02.

**`anthropic/claude-instant-1.2`**. Released 2023-08-09 (anthropic.com/news/releasing-claude-instant-1-2 (2023-08-09)). Collection service: `anthropic/claude-instant-1.2`.
- Anthropic API (collection service): on sale from 2023-08-09 (Anthropic post 2023-08-09); last day on sale 2024-11-05 (rule 2) (Anthropic model deprecations page (platform.claude.com/docs/en/resources/model-deprecations): retired 2024-11-06).
  - From 2023-08-09: 1.63 / 5.51 per million tokens. Anthropic model_pricing_july2023.pdf, Wayback 2023-10-07.
  - From 2023-11-21: 0.8 / 2.4 per million tokens. Anthropic model_pricing_dec2023.pdf, Wayback 2023-12-12 (cut between 11-21 and 12-12).

**`anthropic/claude-2.1`**. Released 2023-11-21 (anthropic.com/news/claude-2-1 (2023-11-21)). Collection service: `anthropic/claude-2.1`.
- Anthropic API (collection service): on sale from 2023-11-21 (Anthropic post 2023-11-21); no withdrawal before 2025-01-02 (Anthropic model deprecations page (platform.claude.com/docs/en/resources/model-deprecations): retired 2025-07-21).
  - From 2023-11-21: 8 / 24 per million tokens. Anthropic model_pricing_nov2023.pdf, Wayback 2023-11-21.

**`anthropic/claude-3-opus-20240229`**. Released 2024-03-04 (anthropic.com/news/claude-3-family (2024-03-04)). Collection service: `anthropic/claude-3-opus-20240229`.
- Anthropic API (collection service): on sale from 2024-03-04 (Anthropic post 2024-03-04); no withdrawal before 2025-01-02 (Anthropic model deprecations page (platform.claude.com/docs/en/resources/model-deprecations): retired 2026-01-05).
  - From 2024-03-04: 15 / 75 per million tokens. Anthropic Claude 3 launch post 2024-03-04, Wayback 2024-03-11.

**`anthropic/claude-3-sonnet-20240229`**. Released 2024-03-04 (anthropic.com/news/claude-3-family (2024-03-04)). Collection service: `anthropic/claude-3-sonnet-20240229`.
- Anthropic API (collection service): on sale from 2024-03-04 (Anthropic post 2024-03-04); no withdrawal before 2025-01-02 (Anthropic model deprecations page (platform.claude.com/docs/en/resources/model-deprecations): retired 2025-07-21).
  - From 2024-03-04: 3 / 15 per million tokens. Anthropic Claude 3 launch post 2024-03-04, Wayback 2024-03-11.

**`anthropic/claude-3-haiku-20240307`**. Released 2024-03-13 (anthropic.com/news/claude-3-haiku (2024-03-13)). Collection service: `anthropic/claude-3-haiku-20240307`.
- Anthropic API (collection service): on sale from 2024-03-13 (Anthropic post 2024-03-13); no withdrawal before 2025-01-02 (Anthropic model deprecations page (platform.claude.com/docs/en/resources/model-deprecations): retired 2026-04-20).
  - From 2024-03-13: 0.25 / 1.25 per million tokens. Anthropic Claude 3 launch post; anthropic.com/api, Wayback 2024-04-01.

**`anthropic/claude-3-5-sonnet-20240620`**. Released 2024-06-20 (anthropic.com/news/claude-3-5-sonnet (2024-06-20)). Collection service: `anthropic/claude-3-5-sonnet-20240620`.
- Anthropic API (collection service): on sale from 2024-06-20 (Anthropic post 2024-06-20); no withdrawal before 2025-01-02 (Anthropic model deprecations page (platform.claude.com/docs/en/resources/model-deprecations): retired 2025-10-28).
  - From 2024-06-20: 3 / 15 per million tokens. Anthropic Claude 3.5 Sonnet post, Wayback 2024-06-25.

**`anthropic/claude-3-5-sonnet-20241022`**. Released 2024-10-22 (anthropic.com/news/3-5-models-and-computer-use (2024-10-22)). Collection service: `anthropic/claude-3-5-sonnet-20241022`.
- Anthropic API (collection service): on sale from 2024-10-22 (Anthropic post 2024-10-22); no withdrawal before 2025-01-02 (Anthropic model deprecations page (platform.claude.com/docs/en/resources/model-deprecations): on sale on 2025-01-01).
  - From 2024-10-22: 3 / 15 per million tokens. Anthropic post 2024-10-22; anthropic.com/pricing, Wayback 2024-12-31.

**`anthropic/claude-3-5-haiku-20241022`**. Released 2024-11-04 (anthropic.com/news/3-5-models-and-computer-use (callable from 2024-11-04)). Collection service: `anthropic/claude-3-5-haiku-20241022`.
- Anthropic API (collection service): on sale from 2024-11-04 (Anthropic: first callable 2024-11-04); no withdrawal before 2025-01-02 (Anthropic model deprecations page (platform.claude.com/docs/en/resources/model-deprecations): on sale on 2025-01-01).
  - From 2024-11-04: 1 / 5 per million tokens. anthropic.com/pricing, Wayback 2024-12-03 (price card dated 2024-11-04).
  - From 2024-12-03: 0.8 / 4 per million tokens. Anthropic post 2024-12-03 (trainium2-and-distillation); anthropic.com/pricing, Wayback 2024-12-06.

**`google/text-bison@001`**. Released 2023-06-07 (Vertex AI release notes (docs.cloud.google.com/vertex-ai/generative-ai/docs/release-notes) archive: preview 2023-05-10, general availability (billed) 2023-06-07). Collection service: `google/text-bison@001`.
- Google Vertex AI (collection service): on sale from 2023-06-07 (Vertex AI release notes (docs.cloud.google.com/vertex-ai/generative-ai/docs/release-notes) archive 2023-06-07); last day on sale 2024-07-05 (rule 2) (Vertex AI model versions page (cloud.google.com/vertex-ai/generative-ai/docs/learn/model-versioning), Wayback 2024-06-10: text-bison@001 discontinuation date July 6, 2024).
  - From 2023-06-07: 0.001 / 0.001 per 1,000 characters. ASCII.jp 2023-12-15 (PaLM 2 launch price; secondary).
  - From 2023-09-01: 0.0005 / 0.0005 per 1,000 characters. Vertex AI release notes (docs.cloud.google.com/vertex-ai/generative-ai/docs/release-notes) archive, 2023-09-01: 'reduced to $0.0005 per 1,000 input and output characters'.
  - From 2023-12-13: 0.00025 / 0.0005 per 1,000 characters. cloud.google.com/vertex-ai/generative-ai/pricing, Wayback 2023-12-22 and 2024-06-01 (cut date on or before 2023-12-22).

**`google/text-unicorn@001`**. Released 2023-11-30 (Vertex AI release notes (docs.cloud.google.com/vertex-ai/generative-ai/docs/release-notes) archive (2023-11-30)). Collection service: `google/text-unicorn@001`.
- Google Vertex AI (collection service): on sale from 2023-11-30 (Vertex AI release notes (docs.cloud.google.com/vertex-ai/generative-ai/docs/release-notes) archive 2023-11-30); last day on sale 2024-10-09 (rule 2) (closed to new projects after 2024-10-09 (Google PaLM deprecation notice, quoted on community.deeplearning.ai; secondary); retired 2025-04-09).
  - From 2023-11-30: 0.0025 / 0.0075 per 1,000 characters. cloud.google.com/vertex-ai/generative-ai/pricing, Wayback 2023-12-06 and 2024-06-01 (billed from 2023-12-18).

**`google/gemini-1.0-pro-001`**. Released 2023-12-13 (Vertex AI release notes (docs.cloud.google.com/vertex-ai/generative-ai/docs/release-notes) archive: free preview 2023-12-13 (as gemini-pro); general availability 2024-02-15). Collection service: `google/gemini-1.0-pro-001`.
- Google Vertex AI (collection service): on sale from 2023-12-13 (blog.google 2023-12-13 (free preview on Vertex)); no withdrawal before 2025-01-02 (Vertex AI model versions page (cloud.google.com/vertex-ai/generative-ai/docs/learn/model-versioning), Wayback 2024-06-10: discontinuation 2025-02-15 (later moved to 2025-04)).
  - From 2023-12-13: 0.000125 / 0.000375 per 1,000 characters. stand-in: free preview until 2024-02-15 (blog.google 2023-12-13); priced at its first paid price.
  - From 2024-02-15: 0.000125 / 0.000375 per 1,000 characters. cloud.google.com/vertex-ai/generative-ai/pricing, Wayback 2024-02-23, 2024-06-01 and 2024-10-03.
- Google Gemini API (developer's own service): on sale from 2024-05-14 (ai.google.dev/pricing, Wayback 2024-02-15 to 2024-05-02: free tier only, paid use 'coming soon', then 'Coming on May 14, 2024'); no withdrawal before 2025-01-02 (ai.google.dev/pricing, Wayback 2025-01-01: still listed).
  - From 2024-05-14: 0.5 / 1.5 per million tokens. ai.google.dev/pricing, Wayback 2024-05-02 ('Coming on May 14, 2024') and 2024-05-15 (on sale); unchanged Wayback 2025-01-01.

**`google/gemini-1.5-pro-preview-0409`**. Released 2024-04-09 (Vertex AI release notes (docs.cloud.google.com/vertex-ai/generative-ai/docs/release-notes) (2024-04-09, public preview)). Collection service: `google/gemini-1.5-pro-preview-0409`.
- Google Vertex AI (collection service): on sale from 2024-04-09 (Vertex AI release notes (docs.cloud.google.com/vertex-ai/generative-ai/docs/release-notes) 2024-04-09); last day on sale 2024-06-13 (rule 2) (Vertex AI model versions page (cloud.google.com/vertex-ai/generative-ai/docs/learn/model-versioning), Wayback 2024-06-10: discontinued June 14, 2024).
  - From 2024-04-09: 0.0025 / 0.0075 per 1,000 characters. cloud.google.com/vertex-ai/generative-ai/pricing, Wayback 2024-06-01 ('billed ... at the following rate until the new rate takes effect').

**`google/gemini-1.5-pro-001`**. Released 2024-05-24 (Vertex AI release notes (docs.cloud.google.com/vertex-ai/generative-ai/docs/release-notes) (2024-05-24)). Collection service: `google/gemini-1.5-pro-001`.
- Google Vertex AI (collection service): on sale from 2024-05-24 (Vertex AI release notes (docs.cloud.google.com/vertex-ai/generative-ai/docs/release-notes) 2024-05-24); no withdrawal before 2025-01-02 (Vertex retired-models table: retired 2025-05-24).
  - From 2024-05-24: 0.0025 / 0.0075 per 1,000 characters. cloud.google.com/vertex-ai/generative-ai/pricing, Wayback 2024-06-01 (rate until 2024-06-14).
  - From 2024-06-14: 0.00125 / 0.00375 per 1,000 characters. cloud.google.com/vertex-ai/generative-ai/pricing, Wayback 2024-06-01 ('will take effect June 14, 2024'), 2024-07-27 and 2024-10-03.
  - From 2024-10-07: 0.0003125 / 0.00125 per 1,000 characters. cloud.google.com/vertex-ai/generative-ai/pricing, Wayback 2024-10-03 ('new reduced pricing ... will take effect on Oct 7, 2024').
- Google Gemini API (developer's own service): on sale from 2024-05-30 (ai.google.dev/pricing, Wayback 2024-05-15 and 2024-05-30: paid use ('pay-as-you-go') 'Billing starts May 30, 2024'; free tier only before then; ai.google.dev/gemini-api/docs/models/gemini, Wayback 2024-06-01: stable versions gemini-1.5-pro-001 and gemini-1.5-flash-001); no withdrawal before 2025-01-02 (ai.google.dev/pricing, Wayback 2025-01-01: still listed).
  - From 2024-05-30: 3.5 / 10.5 per million tokens. ai.google.dev/pricing, Wayback 2024-05-15, 2024-05-30 and 2024-06-15 (prompts up to 128K tokens).
  - From 2024-10-01: 1.25 / 5 per million tokens. ai.google.dev/pricing, Wayback 2024-09-29 ('starting October 1st, 2024 it will reduce to $1.25' input, '$5.00' output) and Wayback 2024-10-07 ($1.25 / $5.00).

**`google/gemini-1.5-pro-002`**. Released 2024-09-24 (Vertex AI release notes (docs.cloud.google.com/vertex-ai/generative-ai/docs/release-notes) (2024-09-24)). Collection service: `google/gemini-1.5-pro-002`.
- Google Vertex AI (collection service): on sale from 2024-09-24 (Vertex AI release notes (docs.cloud.google.com/vertex-ai/generative-ai/docs/release-notes) 2024-09-24); no withdrawal before 2025-01-02 (Vertex retired-models table: retired 2025-09-24).
  - From 2024-09-24: 0.00125 / 0.00375 per 1,000 characters. cloud.google.com/vertex-ai/generative-ai/pricing, Wayback 2024-10-03 (Gemini 1.5 Pro price in effect before Oct 7).
  - From 2024-10-07: 0.0003125 / 0.00125 per 1,000 characters. cloud.google.com/vertex-ai/generative-ai/pricing, Wayback 2024-10-03 (effective Oct 7, 2024).
- Google Gemini API (developer's own service): on sale from 2024-09-24 (ai.google.dev/gemini-api/docs/models/gemini, Wayback 2024-09-30: 'On September 24th, we released two new stable Gemini models, gemini-1.5-pro-002 and gemini-1.5-flash-002'); no withdrawal before 2025-01-02 (ai.google.dev/pricing, Wayback 2025-01-01: still listed).
  - From 2024-09-24: 3.5 / 10.5 per million tokens. ai.google.dev/pricing, Wayback 2024-09-29 (Gemini 1.5 Pro, prompts up to 128K tokens; one price for all versions).
  - From 2024-10-01: 1.25 / 5 per million tokens. ai.google.dev/pricing, Wayback 2024-09-29 ('starting October 1st, 2024 it will reduce to $1.25' input, '$5.00' output) and Wayback 2024-10-07 ($1.25 / $5.00).

**`google/gemini-1.5-flash-preview-0514`**. Released 2024-05-14 (Vertex AI release notes (docs.cloud.google.com/vertex-ai/generative-ai/docs/release-notes) (2024-05-14)). Collection service: `google/gemini-1.5-flash-preview-0514`.
- Google Vertex AI (collection service): on sale from 2024-05-14 (Vertex AI release notes (docs.cloud.google.com/vertex-ai/generative-ai/docs/release-notes) 2024-05-14); last day on sale 2024-06-23 (rule 2) (Vertex AI model versions page (cloud.google.com/vertex-ai/generative-ai/docs/learn/model-versioning), Wayback 2024-06-10: discontinued June 24, 2024).
  - From 2024-05-14: 0.000125 / 0.000375 per 1,000 characters. cloud.google.com/vertex-ai/generative-ai/pricing, Wayback 2024-06-01 (listed; 'Gemini 1.5 Flash remains free').

**`google/gemini-1.5-flash-001`**. Released 2024-05-24 (Vertex AI release notes (docs.cloud.google.com/vertex-ai/generative-ai/docs/release-notes) (2024-05-24)). Collection service: `google/gemini-1.5-flash-001`.
- Google Vertex AI (collection service): on sale from 2024-05-24 (Vertex AI release notes (docs.cloud.google.com/vertex-ai/generative-ai/docs/release-notes) 2024-05-24); no withdrawal before 2025-01-02 (Vertex retired-models table: retired 2025-05-24).
  - From 2024-05-24: 0.000125 / 0.000375 per 1,000 characters. cloud.google.com/vertex-ai/generative-ai/pricing, Wayback 2024-06-01 (free until 2024-06-14) and 2024-07-27 (billed).
  - From 2024-08-12: 1.875e-05 / 7.5e-05 per 1,000 characters. Google Cloud blog 2024-08-01 (cut from August 12th); cloud.google.com/vertex-ai/generative-ai/pricing, Wayback 2024-10-03.
- Google Gemini API (developer's own service): on sale from 2024-05-30 (ai.google.dev/pricing, Wayback 2024-05-15 and 2024-05-30: paid use ('pay-as-you-go') 'Billing starts May 30, 2024'; free tier only before then; ai.google.dev/gemini-api/docs/models/gemini, Wayback 2024-06-01: stable versions gemini-1.5-pro-001 and gemini-1.5-flash-001); no withdrawal before 2025-01-02 (ai.google.dev/pricing, Wayback 2025-01-01: still listed).
  - From 2024-05-30: 0.35 / 1.05 per million tokens. ai.google.dev/pricing, Wayback 2024-05-30 and 2024-06-15 (prompts up to 128K tokens).
  - From 2024-08-12: 0.075 / 0.3 per million tokens. ai.google.dev/pricing, Wayback 2024-08-12 and 2024-08-15 ($0.075 / $0.30; still $0.35 in the copy of 2024-08-07).

**`google/gemini-1.5-flash-002`**. Released 2024-09-24 (Vertex AI release notes (docs.cloud.google.com/vertex-ai/generative-ai/docs/release-notes) (2024-09-24)). Collection service: `google/gemini-1.5-flash-002`.
- Google Vertex AI (collection service): on sale from 2024-09-24 (Vertex AI release notes (docs.cloud.google.com/vertex-ai/generative-ai/docs/release-notes) 2024-09-24); no withdrawal before 2025-01-02 (Vertex retired-models table: retired 2025-09-24).
  - From 2024-09-24: 1.875e-05 / 7.5e-05 per 1,000 characters. cloud.google.com/vertex-ai/generative-ai/pricing, Wayback 2024-10-03.
- Google Gemini API (developer's own service): on sale from 2024-09-24 (ai.google.dev/gemini-api/docs/models/gemini, Wayback 2024-09-30: 'On September 24th, we released two new stable Gemini models, gemini-1.5-pro-002 and gemini-1.5-flash-002'); no withdrawal before 2025-01-02 (ai.google.dev/pricing, Wayback 2025-01-01: still listed).
  - From 2024-09-24: 0.075 / 0.3 per million tokens. ai.google.dev/pricing, Wayback 2024-09-29 and 2025-01-01 (Gemini 1.5 Flash, prompts up to 128K tokens).

**`google/gemini-2.0-flash-exp`**. Released 2024-12-11 (blog.google Gemini 2.0 post (2024-12-11); on Vertex the same day). Collection service: `google/gemini-2.0-flash-exp`.
- Google Vertex AI (collection service): on sale from 2024-12-11 (Vertex AI release notes (docs.cloud.google.com/vertex-ai/generative-ai/docs/release-notes) 2024-12-11); no withdrawal before 2025-01-02 (on sale on 2025-01-01).
  - From 2024-12-11: 0.15 / 0.6 per million tokens. stand-in: free while experimental; priced at Gemini 2.0 Flash's Vertex price at general availability, 2025-02-05 (Vertex release notes; pricing page).
- Google Gemini API (developer's own service): on sale from 2024-12-11 (blog.google Gemini 2.0 post (2024-12-11): experimental model in the Gemini API the same day); no withdrawal before 2025-01-02 (ai.google.dev/pricing, Wayback 2025-01-01: still listed).
  - From 2024-12-11: 0.1 / 0.4 per million tokens. stand-in: free while experimental; priced at Gemini 2.0 Flash's Gemini API price at general availability, 2025-02-05 (ai.google.dev/pricing, Wayback 2025-02-07: $0.10 / $0.40 for text).

**`google/gemma-7b`**. Released 2024-02-21 (blog.google Gemma post (2024-02-21)). Collection service: `together/gemma-7b`.
- Together AI (collection service): on sale from 2024-02-23 (Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json): added 2024-02-23); last day on sale 2024-08-21 (rule 2) (Together deprecations page (docs.together.ai/docs/deprecations): removed 2024-08-22).
  - From 2024-02-23: 0.2 / 0.2 per million tokens. Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json): listed as 7B, 0.20.

**`google/gemma-2-9b`**. Released 2024-06-27 (blog.google Gemma 2 post (2024-06-27)). Collection service: `huggingface/gemma-2-9b`.
The HELM authors ran the base model on their own machines. Google sold no per-token access; Together served only the instruct model (from 2024-07-16). Out of every market (not priced at the instruct model's price; it would be beaten on price and accuracy on every date anyway).

**`google/gemma-2-27b`**. Released 2024-06-27 (blog.google Gemma 2 post (2024-06-27)). Collection service: `huggingface/gemma-2-27b`.
As Gemma 2 9B: no seller of the base model. Out of every market.

**`amazon/nova-pro-v1:0`**. Released 2024-12-03 (aws.amazon.com what's new, 2024-12-03). Collection service: `amazon/nova-pro-v1:0`.
- Amazon Bedrock (collection service): on sale from 2024-12-03 (AWS 2024-12-03); no withdrawal before 2025-01-02 (on sale on 2025-01-01 (Bedrock gives at least 45 days' notice)).
  - From 2024-12-03: 0.8 / 3.2 per million tokens. aws.amazon.com/bedrock/pricing, Wayback 2024-12-05 (price data file).

**`amazon/nova-lite-v1:0`**. Released 2024-12-03 (aws.amazon.com what's new, 2024-12-03). Collection service: `amazon/nova-lite-v1:0`.
- Amazon Bedrock (collection service): on sale from 2024-12-03 (AWS 2024-12-03); no withdrawal before 2025-01-02 (on sale on 2025-01-01).
  - From 2024-12-03: 0.06 / 0.24 per million tokens. aws.amazon.com/bedrock/pricing, Wayback 2024-12-05 (price data file).

**`amazon/nova-micro-v1:0`**. Released 2024-12-03 (aws.amazon.com what's new, 2024-12-03). Collection service: `amazon/nova-micro-v1:0`.
- Amazon Bedrock (collection service): on sale from 2024-12-03 (AWS 2024-12-03); no withdrawal before 2025-01-02 (on sale on 2025-01-01).
  - From 2024-12-03: 0.035 / 0.14 per million tokens. aws.amazon.com/bedrock/pricing, Wayback 2024-12-05 (price data file).

**`cohere/command-r`**. Released 2024-03-11 (cohere.com/blog/command-r (2024-03-11)). Collection service: `cohere/command-r`.
- Cohere API (collection service): on sale from 2024-03-11 (Cohere post 2024-03-11); no withdrawal before 2025-01-02 (docs.cohere.com/docs/deprecations; 'command-r' still an alias for command-r-03-2024 in Dec 2024 (Cohere docs source, commit 2024-12-13)).
  - From 2024-03-11: 0.5 / 1.5 per million tokens. cohere.com/pricing, Wayback 2024-03-24; unchanged Wayback 2024-12-31.

**`cohere/command-r-plus`**. Released 2024-04-04 (cohere.com/blog/command-r-plus-microsoft-azure (2024-04-04)). Collection service: `cohere/command-r-plus`.
- Cohere API (collection service): on sale from 2024-04-04 (Cohere post 2024-04-04); no withdrawal before 2025-01-02 ('command-r-plus' still an alias for command-r-plus-04-2024 in Dec 2024 (Cohere docs source)).
  - From 2024-04-04: 3 / 15 per million tokens. cohere.com/pricing, Wayback 2024-04-09; unchanged Wayback 2024-12-31.

**`mistralai/mistral-large-2402`**. Released 2024-02-26 (mistral.ai/news/mistral-large (2024-02-26)). Collection service: `mistralai/mistral-large-2402`.
- Mistral API (collection service): on sale from 2024-02-26 (Mistral post 2024-02-26); no withdrawal before 2025-01-02 (docs.mistral.ai models table: deprecated 2024-11-30, retired 2025-06-16).
  - From 2024-02-26: 8 / 24 per million tokens. docs.mistral.ai/platform/pricing, Wayback 2024-02-27.
  - From 2024-05-05: 4 / 12 per million tokens. mistral.ai/technology, Wayback 2024-05-05 (cut between 2024-04-25 and 2024-05-05).

**`mistralai/mistral-large-2407`**. Released 2024-07-24 (mistral.ai/news/mistral-large-2407 (2024-07-24)). Collection service: `mistralai/mistral-large-2407`.
- Mistral API (collection service): on sale from 2024-07-24 (Mistral post 2024-07-24); no withdrawal before 2025-01-02 (docs.mistral.ai models table: retired 2025-03-30).
  - From 2024-07-24: 3 / 9 per million tokens. mistral.ai/technology, Wayback 2024-07-31.
  - From 2024-09-17: 2 / 6 per million tokens. Mistral post 2024-09-17; mistral.ai/technology, Wayback 2024-09-17.

**`mistralai/mistral-small-2402`**. Released 2024-02-26 (mistral.ai/news/mistral-large (2024-02-26)). Collection service: `mistralai/mistral-small-2402`.
- Mistral API (collection service): on sale from 2024-02-26 (Mistral post 2024-02-26); no withdrawal before 2025-01-02 (docs.mistral.ai models table: deprecated 2024-11-30, retired 2025-06-16).
  - From 2024-02-26: 2 / 6 per million tokens. docs.mistral.ai/platform/pricing, Wayback 2024-02-27.
  - From 2024-05-05: 1 / 3 per million tokens. mistral.ai/technology, Wayback 2024-05-05 (cut between 2024-04-25 and 2024-05-05).

**`mistralai/open-mistral-nemo-2407`**. Released 2024-07-18 (mistral.ai/news/mistral-nemo (2024-07-18)). Collection service: `mistralai/open-mistral-nemo-2407`.
- Mistral API (collection service): on sale from 2024-07-18 (Mistral post 2024-07-18); no withdrawal before 2025-01-02 (docs.mistral.ai models table: retired 2026-07-31).
  - From 2024-07-18: 0.3 / 0.3 per million tokens. mistral.ai/technology, Wayback 2024-07-22.
  - From 2024-09-17: 0.15 / 0.15 per million tokens. mistral.ai/technology, Wayback 2024-09-17.

**`mistralai/mistral-7b-v0.1`**. Released 2023-09-27 (mistral.ai/news/announcing-mistral-7b (weights 2023-09-27)). Collection service: `mistralai/mistral-tiny`.
The answers on HELM came from Mistral's paid service (deployment mistral-tiny), which opened 2023-12-11 and served Mistral 7B Instruct v0.2, not the v0.1 base model that the label on HELM names. So no Together fallback before then: the answers are not v0.1's.
- Mistral API (collection service): on sale from 2023-12-11 (mistral.ai/news/la-plateforme (2023-12-11: API opens; mistral-tiny serves Mistral 7B Instruct v0.2)); no withdrawal before 2025-01-02 (docs.mistral.ai models table: open-mistral-7b retired 2025-03-30).
  - From 2023-12-11: 0.1547 / 0.4641 per million tokens. mistral-tiny EUR 0.14 / 0.42 (copy of docs.mistral.ai/platform/pricing committed 2024-01-12, github.com/Docs2ans/Mixtral), converted at the ECB rate of 2023-12-29 (1.1050 USD per EUR).
  - From 2024-02-26: 0.25 / 0.25 per million tokens. open-mistral-7b USD 0.25 / 0.25 (scrape of docs.mistral.ai/platform/pricing committed 2024-03-31, github.com/wzulfikar/llm-prices); USD billing from 2024-02-26 (docs.mistral.ai changelog).

**`mistralai/mistral-7b-instruct-v0.3`**. Released 2024-05-22 (huggingface.co/mistralai/Mistral-7B-Instruct-v0.3 (2024-05-22)). Collection service: `together/mistral-7b-instruct-v0.3`.
Mistral's own service sold Mistral 7B as open-mistral-7b at $0.25 / $0.25 throughout 2024 (see mistral-7b-v0.1), more than Together's $0.20, so it could never be the cheaper and is not recorded as an offer. When that service moved to version 0.3 was not looked for.
- Together AI (collection service): on sale from 2024-05-24 (Together post on X, 2024-05-24); no withdrawal before 2025-01-02 (Together deprecations page (docs.together.ai/docs/deprecations): still served 2025-01-01).
  - From 2024-05-24: 0.2 / 0.2 per million tokens. together.ai/pricing, Wayback 2024-07-01 (size bands, unchanged late Nov 2023 to Jan 2025): 4.1B-8B band, 0.20.

**`mistralai/mixtral-8x7b-32kseqlen`**. Released 2023-12-08 (weights released 2023-12-08; together.ai/blog/mixtral (2023-12-11)). Collection service: `together/mixtral-8x7b-32kseqlen`.
- Together AI (collection service): on sale from 2023-12-11 (Together blog 2023-12-11); no withdrawal before 2025-01-02 (Together deprecations page (docs.together.ai/docs/deprecations): removed 2025-06-13).
  - From 2023-12-11: 0.6 / 0.6 per million tokens. together.ai/blog/mixtral (2023-12-11): $0.0006 per 1K tokens.

**`mistralai/mixtral-8x22b`**. Released 2024-04-10 (weights released 2024-04-10 (siliconangle 2024-04-10)). Collection service: `together/mixtral-8x22b`.
- Together AI (collection service): on sale from 2024-04-10 (Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json): added 2024-04-10); last day on sale 2024-08-21 (rule 2) (Together deprecations page (docs.together.ai/docs/deprecations): removed 2024-08-22 (base model)).
  - From 2024-04-10: 1.2 / 1.2 per million tokens. together.ai/pricing, Wayback 2024-04-21: mixture-of-experts 56.1B-176B band.

**`ai21/jamba-instruct`**. Released 2024-05-02 (ai21.com/blog/announcing-jamba-instruct (2024-05-02, public preview)). Collection service: `ai21/jamba-instruct`.
- AI21 Studio (collection service): on sale from 2024-05-02 (AI21 post 2024-05-02); no withdrawal before 2025-01-02 (no withdrawal before 2025 found (AI21 deprecation table omits it)).
  - From 2024-05-02: 0.5 / 0.7 per million tokens. ai21.com/pricing, Wayback 2024-04-22 (not yet listed Wayback 2024-04-01).

**`ai21/jamba-1.5-large`**. Released 2024-08-22 (ai21.com/blog/announcing-jamba-model-family (2024-08-22)). Collection service: `ai21/jamba-1.5-large`.
- AI21 Studio (collection service): on sale from 2024-08-22 (AI21 post 2024-08-22); no withdrawal before 2025-01-02 (AI21 deprecation table: 2025-05-06).
  - From 2024-08-22: 2 / 8 per million tokens. ai21.com/pricing, Wayback 2024-08-22; unchanged Wayback 2025-01-01.

**`ai21/jamba-1.5-mini`**. Released 2024-08-22 (ai21.com/blog/announcing-jamba-model-family (2024-08-22)). Collection service: `ai21/jamba-1.5-mini`.
- AI21 Studio (collection service): on sale from 2024-08-22 (AI21 post 2024-08-22); no withdrawal before 2025-01-02 (AI21 deprecation table: 2025-05-06).
  - From 2024-08-22: 0.2 / 0.4 per million tokens. ai21.com/pricing, Wayback 2024-08-22; unchanged Wayback 2025-01-01.

**`deepseek-ai/deepseek-v3`**. Released 2024-12-26 (api-docs.deepseek.com/news/news1226 (2024-12-26)). Collection service: `together/deepseek-v3`.
- Together AI (collection service): on sale from 2025-01-06 (post by a Together engineer, 2025-01-06 ('now available on ... the Together AI API')); no withdrawal before 2025-01-02 (no withdrawal before 2025-01-02 found (data/RULES.md, fallback 2c)).
  - From 2025-01-06: 1.25 / 1.25 per million tokens. together.ai/models/deepseek-v3 and trackers (undated; secondary).
- DeepSeek API (developer's own service): on sale from 2024-12-26 (DeepSeek post 2024-12-26); no withdrawal before 2025-01-02 (no withdrawal before 2025-01-02 found (data/RULES.md, fallback 2c)).
  - From 2024-12-26: 0.14 / 0.28 per million tokens. api-docs.deepseek.com pricing, Wayback 2024-12-27 (offer price, cache-miss input).
  - From 2025-02-08: 0.27 / 1.1 per million tokens. api-docs.deepseek.com pricing, Wayback 2024-12-27 (full price after the offer ends 2025-02-08).

**`deepseek-ai/deepseek-llm-67b-chat`**. Released 2023-11-29 (huggingface.co/deepseek-ai/deepseek-llm-67b-chat (2023-11-29)). Collection service: `together/deepseek-llm-67b-chat`.
DeepSeek's own service is not used, for three reasons. (1) Its 'deepseek-chat' model had a 16K context (platform.deepseek.com/api-docs, Wayback 2024-04-10) while the published 67B chat model has 4K, so it was not plainly the model the HELM authors ran; no DeepSeek source says which model it was. (2) A price per token (CNY 1 / 2 per million) is first seen on 2024-04-25 (one-api commit c317872, citing DeepSeek's pricing page), and by 2024-05-08 'deepseek-chat' served DeepSeek-V2 (api-docs/zh-cn/pricing, Wayback 2024-05-08). (3) Before paying, the platform asked for Chinese real-name identity verification (platform.deepseek.com app code, Wayback 2024-03-25).
- Together AI (collection service): on sale from 2024-04-02 (Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json): added 2024-04-02 19:12 UTC); no withdrawal before 2025-01-02 (not on Together's deprecations page; in third-party copies of Together's model list to 2025-02 (lobe-chat)).
  - From 2024-04-02: 0.9 / 0.9 per million tokens. Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json): 0.90.

**`meta/llama-2-7b`**. Released 2023-07-18 (ai.meta.com/blog/llama-2 (2023-07-18)). Collection service: `together/llama-2-7b`.
- Together AI (collection service): on sale from 2023-07-18 (Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json): added 2023-07-18); last day on sale 2024-08-21 (rule 2) (Together deprecations page (docs.together.ai/docs/deprecations): removed 2024-08-22).
  - From 2023-07-18: 0.2 / 0.2 per million tokens. Together blog 2023-08-11 (3.1B-7B band $0.0002 per 1K); together.ai/pricing, Wayback 2023-10-17; Together blog 2023-11-13 (together-inference-engine-v1): 7B 0.20, 13B 0.225, 70B 0.90.

**`meta/llama-2-13b`**. Released 2023-07-18 (ai.meta.com/blog/llama-2 (2023-07-18)). Collection service: `together/llama-2-13b`.
- Together AI (collection service): on sale from 2023-07-18 (Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json): added 2023-07-18); last day on sale 2024-08-21 (rule 2) (Together deprecations page (docs.together.ai/docs/deprecations): removed 2024-08-22).
  - From 2023-07-18: 0.4 / 0.4 per million tokens. Together blog 2023-08-11 (7.1B-20B band $0.0004 per 1K); together.ai/pricing, Wayback 2023-10-17.
  - From 2023-11-13: 0.225 / 0.225 per million tokens. Together blog 2023-11-13 (together-inference-engine-v1): 7B 0.20, 13B 0.225, 70B 0.90; still 0.225 in a copy of Together's list of 2024-03-18 (Helicone) and 0.22 in Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json).

**`meta/llama-2-70b`**. Released 2023-07-18 (ai.meta.com/blog/llama-2 (2023-07-18)). Collection service: `together/llama-2-70b`.
- Together AI (collection service): on sale from 2023-07-18 (Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json): added 2023-07-18); no withdrawal before 2025-01-02 (not on Together's deprecations page; in third-party copies of Together's model list to 2025-02).
  - From 2023-07-18: 3 / 3 per million tokens. Together blog 2023-08-11 (40.1B-70B band $0.003 per 1K).
  - From 2023-10-01: 1 / 1 per million tokens. together.ai/pricing, Wayback 2023-10-17 ($1.00; the cut from $3.00 came between 2023-08-12 and 2023-10-17, date unknown; assigned to 2023-10-01, the nearer evidence).
  - From 2023-11-13: 0.9 / 0.9 per million tokens. Together blog 2023-11-13 (together-inference-engine-v1): 7B 0.20, 13B 0.225, 70B 0.90.

**`meta/llama-3-8b`**. Released 2024-04-18 (ai.meta.com/blog/meta-llama-3 (2024-04-18)). Collection service: `together/llama-3-8b`.
- Together AI (collection service): on sale from 2024-04-18 (Together blog 2024-04-18); last day on sale 2024-08-21 (rule 2) (Together deprecations page (docs.together.ai/docs/deprecations): removed 2024-08-22 (base model)).
  - From 2024-04-18: 0.2 / 0.2 per million tokens. together.ai/pricing, Wayback 2024-08-12 (Llama 3 8B Reference); Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json).

**`meta/llama-3-70b`**. Released 2024-04-18 (ai.meta.com/blog/meta-llama-3 (2024-04-18)). Collection service: `together/llama-3-70b`.
- Together AI (collection service): on sale from 2024-04-18 (Together blog 2024-04-18); last day on sale 2024-08-21 (rule 2) (Together deprecations page (docs.together.ai/docs/deprecations): removed 2024-08-22 (base model)).
  - From 2024-04-18: 0.9 / 0.9 per million tokens. together.ai/pricing, Wayback 2024-08-12 (Llama 3 70B Reference); Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json).

**`meta/llama-3.1-8b-instruct-turbo`**. Released 2024-07-23 (ai.meta.com/blog/meta-llama-3-1 (2024-07-23)). Collection service: `together/llama-3.1-8b-instruct-turbo`.
- Together AI (collection service): on sale from 2024-07-23 (Together blog 2024-07-23); no withdrawal before 2025-01-02 (Together deprecations page (docs.together.ai/docs/deprecations): still served 2025-01-01).
  - From 2024-07-23: 0.18 / 0.18 per million tokens. Together blog 2024-07-18 (Turbo 8B $0.18); together.ai/pricing, Wayback 2024-08-12 onward (third-party reading).

**`meta/llama-3.1-70b-instruct-turbo`**. Released 2024-07-23 (ai.meta.com/blog/meta-llama-3-1 (2024-07-23)). Collection service: `together/llama-3.1-70b-instruct-turbo`.
- Together AI (collection service): on sale from 2024-07-23 (Together blog 2024-07-23); no withdrawal before 2025-01-02 (Together deprecations page (docs.together.ai/docs/deprecations): still served 2025-01-01).
  - From 2024-07-23: 0.88 / 0.88 per million tokens. Together blog 2024-07-18 (Turbo 70B $0.88); Helicone copy 2024-08-05.

**`meta/llama-3.1-405b-instruct-turbo`**. Released 2024-07-23 (ai.meta.com/blog/meta-llama-3-1 (2024-07-23)). Collection service: `together/llama-3.1-405b-instruct-turbo`.
- Together AI (collection service): on sale from 2024-07-23 (Together blog 2024-07-23); no withdrawal before 2025-01-02 (Together deprecations page (docs.together.ai/docs/deprecations): still served 2025-01-01).
  - From 2024-07-23: 5 / 5 per million tokens. Helicone copy of Together's list 2024-08-05 ($5.00).
  - From 2024-09-27: 3.5 / 3.5 per million tokens. together.ai/pricing, Wayback 2024-10-02 and 2025-01-04 ($3.50; cut between the 2024-09-22 and 2024-09-27 copies).

**`meta/llama-3.2-11b-vision-instruct-turbo`**. Released 2024-09-25 (ai.meta.com/blog/llama-3-2-connect-2024 (2024-09-25)). Collection service: `together/llama-3.2-11b-vision-instruct-turbo`.
- Together AI (collection service): on sale from 2024-09-25 (Together blog 2024-09-25); no withdrawal before 2025-01-02 (Together deprecations page (docs.together.ai/docs/deprecations): removed 2025-08-28).
  - From 2024-09-25: 0.18 / 0.18 per million tokens. together.ai/pricing, Wayback 2024-10-02 and 2025-01-04 (Turbo listed $0.18).

**`meta/llama-3.2-90b-vision-instruct-turbo`**. Released 2024-09-25 (ai.meta.com/blog/llama-3-2-connect-2024 (2024-09-25)). Collection service: `together/llama-3.2-90b-vision-instruct-turbo`.
- Together AI (collection service): on sale from 2024-09-25 (Together blog 2024-09-25); no withdrawal before 2025-01-02 (Together deprecations page (docs.together.ai/docs/deprecations): removed 2025-08-28).
  - From 2024-09-25: 1.2 / 1.2 per million tokens. together.ai/pricing, Wayback 2024-10-02 and 2025-01-04 (Turbo listed $1.20).

**`meta/llama-3.3-70b-instruct-turbo`**. Released 2024-12-06 (together.ai/blog/llama-3-3 (2024-12-06)). Collection service: `together/llama-3.3-70b-instruct-turbo`.
- Together AI (collection service): on sale from 2024-12-06 (Together blog 2024-12-06); no withdrawal before 2025-01-02 (Together deprecations page (docs.together.ai/docs/deprecations): still served 2025-01-01).
  - From 2024-12-06: 0.88 / 0.88 per million tokens. Together model page, Wayback 2025-02-14 ($0.88); Turbo 70B tier.

**`qwen/qwen1.5-7b`**. Released 2024-02-04 (qwenlm.github.io/blog/qwen1.5 (2024-02-04)). Collection service: `together/qwen1.5-7b`.
- Together AI (collection service): on sale from 2024-02-05 (Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json): added 2024-02-05); last day on sale 2024-08-21 (rule 2) (Together deprecations page (docs.together.ai/docs/deprecations): removed 2024-08-22).
  - From 2024-02-05: 0.2 / 0.2 per million tokens. together.ai/pricing, Wayback 2024-03-04: 4.1B-8B band; Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json).

**`qwen/qwen1.5-14b`**. Released 2024-02-04 (qwenlm.github.io/blog/qwen1.5 (2024-02-04)). Collection service: `together/qwen1.5-14b`.
- Together AI (collection service): on sale from 2024-02-05 (Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json): added 2024-02-05); last day on sale 2024-08-21 (rule 2) (Together deprecations page (docs.together.ai/docs/deprecations): removed 2024-08-22).
  - From 2024-02-05: 0.3 / 0.3 per million tokens. together.ai/pricing, Wayback 2024-03-04: 8.1B-21B band; Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json).

**`qwen/qwen1.5-32b`**. Released 2024-04-02 (qwenlm.github.io/blog/qwen1.5-32b (2024-04-02)). Collection service: `together/qwen1.5-32b`.
- Together AI (collection service): on sale from 2024-04-02 (Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json): added 2024-04-02); last day on sale 2024-08-21 (rule 2) (Together deprecations page (docs.together.ai/docs/deprecations): removed 2024-08-22).
  - From 2024-04-02: 0.8 / 0.8 per million tokens. together.ai/pricing, Wayback 2024-04-21: 21.1B-41B band; Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json).

**`qwen/qwen1.5-72b`**. Released 2024-02-04 (qwenlm.github.io/blog/qwen1.5 (2024-02-04)). Collection service: `together/qwen1.5-72b`.
- Together AI (collection service): on sale from 2024-02-05 (Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json): added 2024-02-05); last day on sale 2024-08-21 (rule 2) (Together deprecations page (docs.together.ai/docs/deprecations): removed 2024-08-22 (base model)).
  - From 2024-02-05: 0.9 / 0.9 per million tokens. together.ai/pricing, Wayback 2024-03-04: 41B-80B band; Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json).

**`qwen/qwen1.5-110b-chat`**. Released 2024-04-25 (qwenlm.github.io/blog/qwen1.5-110b (2024-04-25)). Collection service: `together/qwen1.5-110b-chat`.
Alibaba's international service (Alibaba Cloud Model Studio) sold qwen1.5-110b-chat at $4 / $12 per million tokens, more than Together's $1.80, so it matters only after Together removed the model on 2024-10-29. Alibaba's China-region service is not counted (see the module docstring).
- Together AI (collection service): on sale from 2024-05-06 (Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json): added 2024-05-06); last day on sale 2024-10-28 (rule 2) (Together deprecations page (docs.together.ai/docs/deprecations): removed 2024-10-29).
  - From 2024-05-06: 1.8 / 1.8 per million tokens. together.ai/pricing, Wayback 2024-07-01 (size bands, unchanged late Nov 2023 to Jan 2025): 80.1B-110B band; Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json).
- Alibaba Cloud Model Studio (international) (developer's own service): on sale from 2024-09-02 (the same billing page, last updated 2024-09-02 (the earliest dated record of the price; the real start may be earlier)); last day on sale 2024-11-12 (rule 2) (last dated record on sale: the billing page in the Wayback copy of 2024-11-12. By the model list of Wayback 2025-01-30 (alibabacloud.com/help/en/model-studio/getting-started/models) it was a 'time-limited free trial', which is not a sale (rule 1); no copy in between was found).
  - From 2024-09-02: 4 / 12 per million tokens. alibabacloud.com/help/en/model-studio/developer-reference/billing-for-tongyi-qianwen-7b-14b-72b, Wayback 2024-11-12 (page 'Last Updated: Sep 02, 2024'): qwen1.5-110b-chat $0.004 / $0.012 per 1,000 tokens, pay-as-you-go.

**`qwen/qwen2-72b-instruct`**. Released 2024-06-07 (qwenlm.github.io/blog/qwen2 (2024-06-07)). Collection service: `together/qwen2-72b-instruct`.
Alibaba's international service (Alibaba Cloud Model Studio) offered this model only as a 'time-limited free trial' through January 2025 (alibabacloud.com/help/en/model-studio/getting-started/models, Wayback 2025-01-30), so it did not sell it. Alibaba's China-region service sold it in yuan; it is not counted (see the module docstring).
- Together AI (collection service): on sale from 2024-06-07 (Together post on X, 2024-06-07); no withdrawal before 2025-01-02 (Together deprecations page (docs.together.ai/docs/deprecations): removed 2025-08-28).
  - From 2024-06-07: 0.9 / 0.9 per million tokens. together.ai/pricing, Wayback 2025-01-04 (Qwen 2 72B $0.90); 41.1B-80B band.

**`qwen/qwen2.5-72b-instruct-turbo`**. Released 2024-09-19 (qwenlm.github.io/blog/qwen2.5 (2024-09-19)). Collection service: `together/qwen2.5-72b-instruct-turbo`.
Alibaba's international service (Alibaba Cloud Model Studio) offered this model only as a 'time-limited free trial' through January 2025 (alibabacloud.com/help/en/model-studio/getting-started/models, Wayback 2025-01-30), so it did not sell it. Alibaba's China-region service sold it in yuan; it is not counted (see the module docstring).
- Together AI (collection service): on sale from 2024-10-14 (Together post on X, 2024-10-14 (added 2024-10-11 to 2024-10-14)); no withdrawal before 2025-01-02 (Together deprecations page (docs.together.ai/docs/deprecations): removed 2026-02-06).
  - From 2024-10-14: 1.2 / 1.2 per million tokens. together.ai/pricing, Wayback 2025-01-04 (Qwen 2.5 72B $1.20).

**`qwen/qwen2.5-7b-instruct-turbo`**. Released 2024-09-19 (qwenlm.github.io/blog/qwen2.5 (2024-09-19)). Collection service: `together/qwen2.5-7b-instruct-turbo`.
Alibaba's international service (Alibaba Cloud Model Studio) offered this model only as a 'time-limited free trial' through January 2025 (alibabacloud.com/help/en/model-studio/getting-started/models, Wayback 2025-01-30), so it did not sell it. Alibaba's China-region service sold it in yuan; it is not counted (see the module docstring).
- Together AI (collection service): on sale from 2024-10-14 (Together post on X, 2024-10-14 (added 2024-10-11 to 2024-10-14)); no withdrawal before 2025-01-02 (Together deprecations page (docs.together.ai/docs/deprecations): still served 2025-01-01).
  - From 2024-10-14: 0.3 / 0.3 per million tokens. together.ai/pricing, Wayback 2025-01-04 (Qwen 2.5 7B $0.30).

**`01-ai/yi-6b`**. Released 2023-11-02 (github.com/01-ai/Yi (2023-11-02)). Collection service: `together/yi-6b`.
- Together AI (collection service): on sale from 2023-12-06 (Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json): added 2023-12-06); last day on sale 2024-08-21 (rule 2) (Together deprecations page (docs.together.ai/docs/deprecations): removed 2024-08-22).
  - From 2023-12-06: 0.2 / 0.2 per million tokens. together.ai/pricing, Wayback 2023-12-15: 4.1B-8B band; Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json).

**`01-ai/yi-34b`**. Released 2023-11-02 (huggingface.co/01-ai/Yi-34B (2023-11-02)). Collection service: `together/yi-34b`.
- Together AI (collection service): on sale from 2023-12-05 (Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json): added 2023-12-05); last day on sale 2024-08-21 (rule 2) (Together deprecations page (docs.together.ai/docs/deprecations): removed 2024-08-22).
  - From 2023-12-05: 0.8 / 0.8 per million tokens. together.ai/pricing, Wayback 2023-12-15: 21.1B-41B band; Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json).

**`01-ai/yi-large-preview`**. Released 2024-05-13 (01.AI launch post on X (2024-05-13)). Collection service: `01-ai/yi-large-preview`.
- 01.AI international API (collection service): on sale from 2024-05-13 (01.AI launch post 2024-05-13 ('Yi-Large API (global)')); last day on sale 2024-08-24 (rule 2) (platform.01.ai notice: API 'temporarily unavailable starting from August 25th' (no year; 2024 most likely)).
  - From 2024-05-13: 3 / 3 per million tokens. platform.01.ai docs, in USD, Wayback 2024-06-27 and 2024-10-07 (sold as yi-large).

**`microsoft/phi-2`**. Released 2023-12-12 (microsoft.com research blog, phi-2 (2023-12-12)). Collection service: `together/phi-2`.
- Together AI (collection service): on sale from 2024-01-26 (Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json): added 2024-01-26); last day on sale 2024-08-21 (rule 2) (Together deprecations page (docs.together.ai/docs/deprecations): removed 2024-08-22).
  - From 2024-01-26: 0.1 / 0.1 per million tokens. together.ai/pricing, Wayback 2024-03-04: up-to-4B band; Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json).

**`microsoft/phi-3-small-8k-instruct`**. Released 2024-05-21 (azure.microsoft.com blog (2024-05-21)). Collection service: `huggingface/phi-3-small-8k-instruct`.
The HELM authors ran it on their own machines; Together never served it.
- Microsoft Azure AI serverless (developer's own service): on sale from 2024-07-25 (Azure blog 2024-07-25: 'Phi-3-small is now available via a serverless endpoint'); no withdrawal before 2025-01-02 (no withdrawal before 2025-01-02 found (data/RULES.md, fallback 2c)).
  - From 2024-07-25: 0.15 / 0.6 per million tokens. LiteLLM price file, commit d0d29d7 of 2024-11-08 (citing azure.microsoft.com/pricing/details/phi-3); launch price not found (secondary).

**`microsoft/phi-3-medium-4k-instruct`**. Released 2024-05-21 (azure.microsoft.com blog (2024-05-21)). Collection service: `huggingface/phi-3-medium-4k-instruct`.
The HELM authors ran it on their own machines; Together never served it.
- Microsoft Azure AI serverless (developer's own service): on sale from 2024-06-01 (Microsoft post 2024-05-31 (pay-as-you-go from 2024-06-01)); no withdrawal before 2025-01-02 (no withdrawal before 2025-01-02 found (data/RULES.md, fallback 2c)).
  - From 2024-06-01: 0.45 / 1.35 per million tokens. Microsoft Tech Community post 2024-05-31, 'Unveiling the Pricing of Phi-3 SLMs on Models as a Service' (same-day repost on thewindowsupdate.com).
  - From 2024-11-08: 0.17 / 0.68 per million tokens. LiteLLM price file, commit d0d29d7 of 2024-11-08; cut date unknown, between 2024-06-01 and 2024-11-08 (secondary).

**`allenai/olmo-7b`**. Released 2024-02-01 (allenai.org/blog/hello-olmo (2024-02-01)). Collection service: `together/olmo-7b`.
- Together AI (collection service): on sale from 2024-02-28 (Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json): added 2024-02-28); last day on sale 2024-08-21 (rule 2) (Together deprecations page (docs.together.ai/docs/deprecations): removed 2024-08-22).
  - From 2024-02-28: 0.2 / 0.2 per million tokens. together.ai/pricing, Wayback 2024-03-04: 4.1B-8B band; Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json).

**`allenai/olmo-1.7-7b`**. Released 2024-04-17 (allenai.org/blog/olmo-1-7-7b (2024-04-17)). Collection service: `huggingface/olmo-1.7-7b`.
The HELM authors ran it on their own machines. The Allen Institute sold no per-token access and Together never served it. Out of every market.

**`databricks/dbrx-instruct`**. Released 2024-03-27 (databricks.com/blog/introducing-dbrx-new-state-art-open-llm (2024-03-27)). Collection service: `together/dbrx-instruct`.
- Together AI (collection service): on sale from 2024-04-09 (post by a Together product manager, 2024-04-09 ('now available on the Together API'); absent from docs.together.ai/docs/inference-models, Wayback 2024-03-29); no withdrawal before 2025-01-02 (Together deprecations page (docs.together.ai/docs/deprecations): removed 2025-03-13).
  - From 2024-04-09: 1.2 / 1.2 per million tokens. together.ai/pricing, Wayback 2024-04-21: mixture-of-experts 56.1B-176B band; Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json).
- Databricks Foundation Model API (developer's own service): on sale from 2024-03-27 (Databricks post 2024-03-27 (pay-per-token public preview)); no withdrawal before 2025-01-02 (no withdrawal before 2025-01-02 found (data/RULES.md, fallback 2c)).
  - From 2024-03-27: 2.25 / 6.75 per million tokens. databricks.com/product/pricing/foundation-model-serving, Wayback 2024-04-15 (US East, $0.070 per DBU); Berkeley Function Calling Leaderboard cost table, commit of 2024-04-01.
  - From 2024-05-24: 0.75 / 2.25 per million tokens. LiteLLM price file, commit 3ec4d1b of 2024-05-24 (cut date unknown; secondary).

**`snowflake/snowflake-arctic-instruct`**. Released 2024-04-24 (Snowflake press release (businesswire, 2024-04-24)). Collection service: `together/snowflake-arctic-instruct`.
Snowflake's own service (Cortex) is not recorded as an offer. It charged in Snowflake credits: Arctic was 'free of charge for a limited period' in Snowflake's credit table effective 2024-06-10, and cost 0.84 credits per million tokens in the table effective 2024-11-22 (snowflake.com/legal-files/CreditConsumptionTable.pdf, Wayback 2024-07-10 and 2024-11-26). A credit's dollar price depends on the customer's edition, cloud region and contract, and the day charging began was not found. At $2 per credit it would cost $1.68 per million tokens, below Together's $2.40; Arctic is far from the frontier on every date either way.
- Together AI (collection service): on sale from 2024-04-25 (together.ai/blog/snowflake-artic-llm (2024-04-25)); last day on sale 2024-08-21 (rule 2) (Together deprecations page (docs.together.ai/docs/deprecations): removed 2024-08-22).
  - From 2024-04-25: 2.4 / 2.4 per million tokens. together.ai/pricing, Wayback 2024-07-01 (size bands, unchanged late Nov 2023 to Jan 2025): mixture-of-experts 176.1B-480B band; Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json).

**`upstage/solar-pro-241126`**. Released 2024-11-26 (upstage.ai/blog/en/solar-pro (official release 2024-12-05; version dated 2024-11-26)). Collection service: `upstage/solar-pro-241126`.
- Upstage API (collection service): on sale from 2024-12-05 (Upstage blog 2024-12-05 ('the official release')); no withdrawal before 2025-01-02 (console.upstage.ai/docs/models/history: on sale 2025-01-01).
  - From 2024-12-05: 0.25 / 0.25 per million tokens. upstage.ai/pricing, Wayback 2025-01-26 (no earlier copy shows prices).

**`writer/palmyra-x-v3`**. Released 2023-12-01 (HELM metadata only (no public release date found)). Collection service: `writer/palmyra-x-v3`.
Sold to business customers under contract only until 2024-06-05; left out by decision.

**`writer/palmyra-x-004`**. Released 2024-10-09 (Writer press release (businesswire, 2024-10-09)). Collection service: `writer/palmyra-x-004`.
Left out by decision.

## Models that leave the markets

A model is out of a market once no seller that we consider sells it to new customers. These models leave. The first day out is the day after the last day any such seller sold the model to new customers.

| Model | First day out | Markets it is no longer in |
|---|---|---|
| `google/gemini-1.5-pro-preview-0409` | 2024-06-14 | 2024-07-01, 2024-10-01, 2025-01-01 |
| `openai/gpt-3.5-turbo-0613` | 2024-06-17 | 2024-07-01, 2024-10-01, 2025-01-01 |
| `google/gemini-1.5-flash-preview-0514` | 2024-06-24 | 2024-07-01, 2024-10-01, 2025-01-01 |
| `google/text-bison@001` | 2024-07-06 | 2024-10-01, 2025-01-01 |
| `01-ai/yi-34b` | 2024-08-22 | 2024-10-01, 2025-01-01 |
| `01-ai/yi-6b` | 2024-08-22 | 2024-10-01, 2025-01-01 |
| `allenai/olmo-7b` | 2024-08-22 | 2024-10-01, 2025-01-01 |
| `google/gemma-7b` | 2024-08-22 | 2024-10-01, 2025-01-01 |
| `meta/llama-2-13b` | 2024-08-22 | 2024-10-01, 2025-01-01 |
| `meta/llama-2-7b` | 2024-08-22 | 2024-10-01, 2025-01-01 |
| `meta/llama-3-70b` | 2024-08-22 | 2024-10-01, 2025-01-01 |
| `meta/llama-3-8b` | 2024-08-22 | 2024-10-01, 2025-01-01 |
| `microsoft/phi-2` | 2024-08-22 | 2024-10-01, 2025-01-01 |
| `mistralai/mixtral-8x22b` | 2024-08-22 | 2024-10-01, 2025-01-01 |
| `qwen/qwen1.5-14b` | 2024-08-22 | 2024-10-01, 2025-01-01 |
| `qwen/qwen1.5-32b` | 2024-08-22 | 2024-10-01, 2025-01-01 |
| `qwen/qwen1.5-72b` | 2024-08-22 | 2024-10-01, 2025-01-01 |
| `qwen/qwen1.5-7b` | 2024-08-22 | 2024-10-01, 2025-01-01 |
| `snowflake/snowflake-arctic-instruct` | 2024-08-22 | 2024-10-01, 2025-01-01 |
| `01-ai/yi-large-preview` | 2024-08-25 | 2024-10-01, 2025-01-01 |
| `google/text-unicorn@001` | 2024-10-10 | 2025-01-01 |
| `anthropic/claude-instant-1.2` | 2024-11-06 | 2025-01-01 |
| `qwen/qwen1.5-110b-chat` | 2024-11-13 | 2025-01-01 |

## Open questions

These rest on a single secondary source or could not be confirmed. Each says which market dates it can change.

- **`meta/llama-2-70b`**. Price on 2023-10-01: $1.00 (Together's page on 2023-10-17) or $3.00 (Together's post of 2023-08-11); the cut date is unknown. Affects no market date (the markets start on 2024-01-01).
- **`meta/llama-2-13b`**. Price on 2024-07-01 last seen 2024-05-10 (0.22-0.225). Affects 2024-07-01.
- **`microsoft/phi-3-medium-4k-instruct`**. Date of Azure's cut from $0.45 / $1.35 to $0.17 / $0.68 unknown (between 2024-06-01 and 2024-11-08). Affects 2024-10-01.
- **`microsoft/phi-3-small-8k-instruct`**. Launch price on Azure (2024-07-25) not found; $0.15 / $0.60 is the price by 2024-11-08. Affects 2024-10-01.
- **`databricks/dbrx-instruct`**. Together's start (2024-04-09) rests on one staff post plus its absence from Together's model page on 2024-03-29. The Databricks cut to $0.75 / $2.25 is dated only by LiteLLM.
- **`google/gemini-1.5-flash-001`**. The Gemini API's cut from $0.35 to $0.075 per million input tokens is dated by archive copies of 2024-08-07 and 2024-08-12 and by Vertex's cut on 2024-08-12. If it came earlier, the price from 2024-08-08 to 2024-08-11 is lower than recorded; no market date falls in those days.
- **`mistralai/mistral-large-2402`**. Whether Mistral repriced the old 2402 versions on 2024-09-17 is not stated; LiteLLM kept $4 / $12 (Large) and $1 / $3 (Small) through 2024. Affects 2024-10-01 and 2025-01-01.
