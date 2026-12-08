"""Who sold each of the 79 models on the MMLU leaderboard of HELM, when, and at what price
(Appendices C.2 and C.3 of the paper).

Used by scripts/build_markets.py to decide which models were on sale on each market date
and what one query cost with each. data/RULES.md states the four rules in plain words,
each with its fallbacks and special cases, numbered as below; data/PRICES.md prints these
records model by model; scripts/price_table.py writes them as data/price_history.csv and
data/prices_by_market.csv.

The rules:
  1. First day of an offer. An offer starts on the first day the seller charged for the
     model. A free tier or free trial is not a sale. A model that was free because it was
     a preview starts on the first day of the preview, priced at its first paid price.
  2. Last day of an offer. An offer ends on the last day a new customer could buy the
     model from that seller: the day before the seller retired it, removed it or closed it
     to new customers, whichever came first. When a withdrawal is known but not its day,
     the offer ends on the last day a dated record shows it on sale. "end" is None if no
     withdrawal before 2025-01-02 was found; for offers still on sale, the source gives the
     later withdrawal date when one was found. A model is out of a market once none of its
     offers is in force.
  3. Seller and price. A model is priced at the cheaper, on the date, of the offers from
     the service the HELM authors used to collect its responses (the collection service)
     and from the developer of the model. "Cheaper" compares the cost of one query (rule 4). For Google models, the
     developer's services are Vertex AI and the Gemini API. Ties go to the service the
     HELM authors used. Fallback: if neither sold the model on the date, Together AI;
     otherwise the model is out of that market. A seller with no public dollar price per
     token or per character is not an offer (Writer's Palmyra models; Snowflake's credits).
     Only services that sold to buyers outside China count.
  4. Cost per query. The average number of prompt tokens over all queries, as the HELM
     authors counted it (data/prompt_lengths.csv, from scripts/fetch_prompt_lengths.py),
     times the input rate, plus one output token times the output rate. For services that
     charged per character (Vertex AI for PaLM 2 and Gemini 1.0 and 1.5), the average
     number of characters in the prompts, not counting whitespace, plus one output
     character.

Each model has a list of offers: the service the HELM authors used first, then the
developer's own service(s), then Together AI. An offer has a seller, its first and last
day (rules 1 and 2), a unit ("token": dollars per million tokens; "char": dollars per
1,000 characters) and a price history [(effective from, input, output, source), ...].
Every price row and every first and last day carries a source. "Wayback <date>" means a
copy of the page saved by the Internet Archive's Wayback Machine on that date. Findings
that rest on a single secondary source, or that could not be confirmed, are listed in
OPEN.
"""
from __future__ import annotations

import csv
from datetime import date
from pathlib import Path

D = date
DATA = Path(__file__).resolve().parents[1] / "data"
WB = "Wayback"

# The five market dates: the first day of every quarter from January 2024 to January 2025.
MARKET_DATES = [D(2024, 1, 1), D(2024, 4, 1), D(2024, 7, 1), D(2024, 10, 1), D(2025, 1, 1)]


def offer(seller, role, unit, start, rows, end=None, start_src="", end_src=""):
    return dict(seller=seller, role=role, unit=unit, start=start, end=end, prices=rows,
                start_src=start_src, end_src=end_src)


def model(release, release_src, developer, open_weights, collection_service, offers, note=""):
    return dict(release=release, release_src=release_src, developer=developer,
                open=open_weights, collection_service=collection_service, offers=offers, note=note)


# Sellers and source shorthands.
OPENAI, ANTHROPIC, VERTEX = "OpenAI API", "Anthropic API", "Google Vertex AI"
BEDROCK, COHERE, MISTRAL, AI21 = "Amazon Bedrock", "Cohere API", "Mistral API", "AI21 Studio"
DEEPSEEK, YI, UPSTAGE, TOGETHER = "DeepSeek API", "01.AI international API", "Upstage API", "Together AI"
DATABRICKS, AZURE = "Databricks Foundation Model API", "Microsoft Azure AI serverless"
ALIBABA = "Alibaba Cloud Model Studio (international)"
GEMINI_API = "Google Gemini API"   # Google's developer service, billed through Google AI Studio

OAI_DEP = "OpenAI deprecations page (developers.openai.com/api/docs/deprecations)"
ANT_DEP = "Anthropic model deprecations page (platform.claude.com/docs/en/resources/model-deprecations)"
VTX_NOTES = "Vertex AI release notes (docs.cloud.google.com/vertex-ai/generative-ai/docs/release-notes)"
VTX_VERSIONS = f"Vertex AI model versions page (cloud.google.com/vertex-ai/generative-ai/docs/learn/model-versioning), {WB} 2024-06-10"
VTX_PRICE = "cloud.google.com/vertex-ai/generative-ai/pricing"
TG_PRICE = "together.ai/pricing"
TG_RECORD = "Together's model records captured 2024-05-10 (copy in github.com/lobehub/lobe-chat, togetherai/fixtures/models.json)"
TG_DEP = "Together deprecations page (docs.together.ai/docs/deprecations)"
TG_REMOVED = (D(2024, 8, 21), f"{TG_DEP}: removed 2024-08-22")
TG_NOV23 = "Together blog 2023-11-13 (together-inference-engine-v1): 7B 0.20, 13B 0.225, 70B 0.90"
TG_BANDS = f"{TG_PRICE}, {WB} 2024-07-01 (size bands, unchanged late Nov 2023 to Jan 2025)"
MIS_PRICE = "docs.mistral.ai/platform/pricing"
GAPI = "ai.google.dev/pricing"
GAPI_START = (f"{GAPI}, {WB} 2024-05-15 and 2024-05-30: paid use ('pay-as-you-go') 'Billing starts May 30, 2024'; "
              "free tier only before then")
GAPI_001 = f"ai.google.dev/gemini-api/docs/models/gemini, {WB} 2024-06-01: stable versions gemini-1.5-pro-001 and gemini-1.5-flash-001"
GAPI_002 = (f"ai.google.dev/gemini-api/docs/models/gemini, {WB} 2024-09-30: 'On September 24th, we released two new "
            "stable Gemini models, gemini-1.5-pro-002 and gemini-1.5-flash-002'")
GAPI_PRO_CUT = (f"{GAPI}, {WB} 2024-09-29 ('starting October 1st, 2024 it will reduce to $1.25' input, '$5.00' output) "
                f"and {WB} 2024-10-07 ($1.25 / $5.00)")
GAPI_FLASH_CUT = f"{GAPI}, {WB} 2024-08-12 and 2024-08-15 ($0.075 / $0.30; still $0.35 in the copy of 2024-08-07)"


QWEN_NOTE = ("Alibaba's international service (Alibaba Cloud Model Studio) offered this model only as a 'time-limited "
             "free trial' through January 2025 (alibabacloud.com/help/en/model-studio/getting-started/models, "
             f"{WB} 2025-01-30), so it did not sell it. Alibaba's China-region service sold it in yuan; it is not counted "
             "(see the module docstring).")


def gemini_api(start, rows, start_src):
    return offer(GEMINI_API, "developer", "token", start, rows, start_src=start_src,
                 end_src=f"{GAPI}, {WB} 2025-01-01: still listed")


def tg_band(price, band):
    return f"{TG_BANDS}: {band} band, {price:.2f}"


MODELS = {
    # ---------------------------------------------------------------- OpenAI (collection service: OpenAI API)
    "openai/gpt-4-0613": model(D(2023, 6, 13), "openai.com/index/function-calling-and-other-api-updates (2023-06-13)",
        "openai", False, "openai/gpt-4-0613", [
        offer(OPENAI, "collection", "token", D(2023, 6, 13), [
            (D(2023, 6, 13), 30.0, 60.0, f"openai.com/pricing, {WB} 2023-10-03 (gpt-4 8K); launch post 2023-06-13")],
            start_src="launch post 2023-06-13", end_src=f"{OAI_DEP}: on sale until 2026-10-23")]),
    "openai/gpt-4-1106-preview": model(D(2023, 11, 6), "OpenAI changelog (2023-11-06, DevDay)",
        "openai", False, "openai/gpt-4-1106-preview", [
        offer(OPENAI, "collection", "token", D(2023, 11, 6), [
            (D(2023, 11, 6), 10.0, 30.0, f"OpenAI DevDay post 2023-11-06; openai.com/pricing, {WB} 2024-04-10")],
            start_src="OpenAI changelog 2023-11-06", end_src=f"{OAI_DEP}: on sale until 2026-10-23")]),
    "openai/gpt-4-turbo-2024-04-09": model(D(2024, 4, 9), "OpenAI changelog (2024-04-09)",
        "openai", False, "openai/gpt-4-turbo-2024-04-09", [
        offer(OPENAI, "collection", "token", D(2024, 4, 9), [
            (D(2024, 4, 9), 10.0, 30.0, f"openai.com/pricing, {WB} 2024-04-10")],
            start_src="OpenAI changelog 2024-04-09", end_src=f"{OAI_DEP}: on sale until 2026-10-23")]),
    "openai/gpt-4o-2024-05-13": model(D(2024, 5, 13), "OpenAI GPT-4o launch, 2024-05-13",
        "openai", False, "openai/gpt-4o-2024-05-13", [
        offer(OPENAI, "collection", "token", D(2024, 5, 13), [
            (D(2024, 5, 13), 5.0, 15.0, f"openai.com/api/pricing, {WB} 2024-07-02 and 2024-12-28")],
            start_src="OpenAI GPT-4o launch 2024-05-13", end_src=f"{OAI_DEP}: on sale until 2026-10-23")]),
    "openai/gpt-4o-2024-08-06": model(D(2024, 8, 6), "OpenAI Structured Outputs post, 2024-08-06",
        "openai", False, "openai/gpt-4o-2024-08-06", [
        offer(OPENAI, "collection", "token", D(2024, 8, 6), [
            (D(2024, 8, 6), 2.5, 10.0, f"OpenAI Structured Outputs post 2024-08-06, {WB} 2024-08-11")],
            start_src="OpenAI post 2024-08-06", end_src=f"{OAI_DEP}: on sale until 2027-01-14")]),
    "openai/gpt-4o-mini-2024-07-18": model(D(2024, 7, 18), "OpenAI GPT-4o mini post, 2024-07-18",
        "openai", False, "openai/gpt-4o-mini-2024-07-18", [
        offer(OPENAI, "collection", "token", D(2024, 7, 18), [
            (D(2024, 7, 18), 0.15, 0.60, f"OpenAI GPT-4o mini post 2024-07-18, {WB} 2024-07-20")],
            start_src="OpenAI post 2024-07-18", end_src=f"{OAI_DEP}: on sale until 2027-01-14")]),
    "openai/gpt-3.5-turbo-0613": model(D(2023, 6, 13), "openai.com/index/function-calling-and-other-api-updates (2023-06-13)",
        "openai", False, "openai/gpt-3.5-turbo-0613", [
        offer(OPENAI, "collection", "token", D(2023, 6, 13), [
            (D(2023, 6, 13), 1.5, 2.0, f"OpenAI post 2023-06-13; openai.com/pricing, {WB} 2024-02-02")],
            end=D(2024, 6, 16), start_src="OpenAI post 2023-06-13",
            end_src=f"{OAI_DEP}: 'As of June 17, 2024, only existing users ... will be able to continue'; shut down 2024-09-13")]),
    "openai/gpt-3.5-turbo-0125": model(D(2024, 2, 1), "OpenAI changelog (announced 2024-01-25, released 2024-02-01)",
        "openai", False, "openai/gpt-3.5-turbo-0125", [
        offer(OPENAI, "collection", "token", D(2024, 2, 1), [
            (D(2024, 2, 1), 0.5, 1.5, f"OpenAI post 2024-01-25; openai.com/pricing, {WB} 2024-02-02")],
            start_src="OpenAI changelog: released 2024-02-01", end_src=f"{OAI_DEP}: on sale until 2026-10-23")]),
    # ---------------------------------------------------------------- Anthropic (collection service: Anthropic API)
    "anthropic/claude-instant-1.2": model(D(2023, 8, 9), "anthropic.com/news/releasing-claude-instant-1-2 (2023-08-09)",
        "anthropic", False, "anthropic/claude-instant-1.2", [
        offer(ANTHROPIC, "collection", "token", D(2023, 8, 9), [
            (D(2023, 8, 9), 1.63, 5.51, f"Anthropic model_pricing_july2023.pdf, {WB} 2023-10-07"),
            (D(2023, 11, 21), 0.80, 2.40, f"Anthropic model_pricing_dec2023.pdf, {WB} 2023-12-12 (cut between 11-21 and 12-12)")],
            end=D(2024, 11, 5), start_src="Anthropic post 2023-08-09", end_src=f"{ANT_DEP}: retired 2024-11-06")]),
    "anthropic/claude-2.1": model(D(2023, 11, 21), "anthropic.com/news/claude-2-1 (2023-11-21)",
        "anthropic", False, "anthropic/claude-2.1", [
        offer(ANTHROPIC, "collection", "token", D(2023, 11, 21), [
            (D(2023, 11, 21), 8.0, 24.0, f"Anthropic model_pricing_nov2023.pdf, {WB} 2023-11-21")],
            start_src="Anthropic post 2023-11-21", end_src=f"{ANT_DEP}: retired 2025-07-21")]),
    "anthropic/claude-3-opus-20240229": model(D(2024, 3, 4), "anthropic.com/news/claude-3-family (2024-03-04)",
        "anthropic", False, "anthropic/claude-3-opus-20240229", [
        offer(ANTHROPIC, "collection", "token", D(2024, 3, 4), [
            (D(2024, 3, 4), 15.0, 75.0, f"Anthropic Claude 3 launch post 2024-03-04, {WB} 2024-03-11")],
            start_src="Anthropic post 2024-03-04", end_src=f"{ANT_DEP}: retired 2026-01-05")]),
    "anthropic/claude-3-sonnet-20240229": model(D(2024, 3, 4), "anthropic.com/news/claude-3-family (2024-03-04)",
        "anthropic", False, "anthropic/claude-3-sonnet-20240229", [
        offer(ANTHROPIC, "collection", "token", D(2024, 3, 4), [
            (D(2024, 3, 4), 3.0, 15.0, f"Anthropic Claude 3 launch post 2024-03-04, {WB} 2024-03-11")],
            start_src="Anthropic post 2024-03-04", end_src=f"{ANT_DEP}: retired 2025-07-21")]),
    "anthropic/claude-3-haiku-20240307": model(D(2024, 3, 13), "anthropic.com/news/claude-3-haiku (2024-03-13)",
        "anthropic", False, "anthropic/claude-3-haiku-20240307", [
        offer(ANTHROPIC, "collection", "token", D(2024, 3, 13), [
            (D(2024, 3, 13), 0.25, 1.25, f"Anthropic Claude 3 launch post; anthropic.com/api, {WB} 2024-04-01")],
            start_src="Anthropic post 2024-03-13", end_src=f"{ANT_DEP}: retired 2026-04-20")]),
    "anthropic/claude-3-5-sonnet-20240620": model(D(2024, 6, 20), "anthropic.com/news/claude-3-5-sonnet (2024-06-20)",
        "anthropic", False, "anthropic/claude-3-5-sonnet-20240620", [
        offer(ANTHROPIC, "collection", "token", D(2024, 6, 20), [
            (D(2024, 6, 20), 3.0, 15.0, f"Anthropic Claude 3.5 Sonnet post, {WB} 2024-06-25")],
            start_src="Anthropic post 2024-06-20", end_src=f"{ANT_DEP}: retired 2025-10-28")]),
    "anthropic/claude-3-5-sonnet-20241022": model(D(2024, 10, 22), "anthropic.com/news/3-5-models-and-computer-use (2024-10-22)",
        "anthropic", False, "anthropic/claude-3-5-sonnet-20241022", [
        offer(ANTHROPIC, "collection", "token", D(2024, 10, 22), [
            (D(2024, 10, 22), 3.0, 15.0, f"Anthropic post 2024-10-22; anthropic.com/pricing, {WB} 2024-12-31")],
            start_src="Anthropic post 2024-10-22", end_src=f"{ANT_DEP}: on sale on 2025-01-01")]),
    "anthropic/claude-3-5-haiku-20241022": model(D(2024, 11, 4), "anthropic.com/news/3-5-models-and-computer-use (callable from 2024-11-04)",
        "anthropic", False, "anthropic/claude-3-5-haiku-20241022", [
        offer(ANTHROPIC, "collection", "token", D(2024, 11, 4), [
            (D(2024, 11, 4), 1.0, 5.0, f"anthropic.com/pricing, {WB} 2024-12-03 (price card dated 2024-11-04)"),
            (D(2024, 12, 3), 0.8, 4.0, "Anthropic post 2024-12-03 (trainium2-and-distillation); anthropic.com/pricing, Wayback 2024-12-06")],
            start_src="Anthropic: first callable 2024-11-04", end_src=f"{ANT_DEP}: on sale on 2025-01-01")]),
    # ---------------------------------------------------------------- Google (collection service: Vertex AI)
    "google/text-bison@001": model(D(2023, 6, 7), f"{VTX_NOTES} archive: preview 2023-05-10, general availability (billed) 2023-06-07",
        "google", False, "google/text-bison@001", [
        offer(VERTEX, "collection", "char", D(2023, 6, 7), [
            (D(2023, 6, 7), 0.001, 0.001, "ASCII.jp 2023-12-15 (PaLM 2 launch price; secondary)"),
            (D(2023, 9, 1), 0.0005, 0.0005, f"{VTX_NOTES} archive, 2023-09-01: 'reduced to $0.0005 per 1,000 input and output characters'"),
            (D(2023, 12, 13), 0.00025, 0.0005, f"{VTX_PRICE}, {WB} 2023-12-22 and 2024-06-01 (cut date on or before 2023-12-22)")],
            end=D(2024, 7, 5), start_src=f"{VTX_NOTES} archive 2023-06-07",
            end_src=f"{VTX_VERSIONS}: text-bison@001 discontinuation date July 6, 2024")]),
    "google/text-unicorn@001": model(D(2023, 11, 30), f"{VTX_NOTES} archive (2023-11-30)",
        "google", False, "google/text-unicorn@001", [
        offer(VERTEX, "collection", "char", D(2023, 11, 30), [
            (D(2023, 11, 30), 0.0025, 0.0075, f"{VTX_PRICE}, {WB} 2023-12-06 and 2024-06-01 (billed from 2023-12-18)")],
            end=D(2024, 10, 9), start_src=f"{VTX_NOTES} archive 2023-11-30",
            end_src="closed to new projects after 2024-10-09 (Google PaLM deprecation notice, quoted on community.deeplearning.ai; secondary); retired 2025-04-09")]),
    "google/gemini-1.0-pro-001": model(D(2023, 12, 13), f"{VTX_NOTES} archive: free preview 2023-12-13 (as gemini-pro); general availability 2024-02-15",
        "google", False, "google/gemini-1.0-pro-001", [
        offer(VERTEX, "collection", "char", D(2023, 12, 13), [
            (D(2023, 12, 13), 0.000125, 0.000375, "stand-in: free preview until 2024-02-15 (blog.google 2023-12-13); priced at its first paid price"),
            (D(2024, 2, 15), 0.000125, 0.000375, f"{VTX_PRICE}, {WB} 2024-02-23, 2024-06-01 and 2024-10-03")],
            start_src="blog.google 2023-12-13 (free preview on Vertex)", end_src=f"{VTX_VERSIONS}: discontinuation 2025-02-15 (later moved to 2025-04)"),
        gemini_api(D(2024, 5, 14), [
            (D(2024, 5, 14), 0.50, 1.50, f"{GAPI}, {WB} 2024-05-02 ('Coming on May 14, 2024') and 2024-05-15 (on sale); unchanged {WB} 2025-01-01")],
            start_src=f"{GAPI}, {WB} 2024-02-15 to 2024-05-02: free tier only, paid use 'coming soon', then 'Coming on May 14, 2024'")]),
    "google/gemini-1.5-pro-preview-0409": model(D(2024, 4, 9), f"{VTX_NOTES} (2024-04-09, public preview)",
        "google", False, "google/gemini-1.5-pro-preview-0409", [
        offer(VERTEX, "collection", "char", D(2024, 4, 9), [
            (D(2024, 4, 9), 0.0025, 0.0075, f"{VTX_PRICE}, {WB} 2024-06-01 ('billed ... at the following rate until the new rate takes effect')")],
            end=D(2024, 6, 13), start_src=f"{VTX_NOTES} 2024-04-09", end_src=f"{VTX_VERSIONS}: discontinued June 14, 2024")]),
    "google/gemini-1.5-pro-001": model(D(2024, 5, 24), f"{VTX_NOTES} (2024-05-24)",
        "google", False, "google/gemini-1.5-pro-001", [
        offer(VERTEX, "collection", "char", D(2024, 5, 24), [
            (D(2024, 5, 24), 0.0025, 0.0075, f"{VTX_PRICE}, {WB} 2024-06-01 (rate until 2024-06-14)"),
            (D(2024, 6, 14), 0.00125, 0.00375, f"{VTX_PRICE}, {WB} 2024-06-01 ('will take effect June 14, 2024'), 2024-07-27 and 2024-10-03"),
            (D(2024, 10, 7), 0.0003125, 0.00125, f"{VTX_PRICE}, {WB} 2024-10-03 ('new reduced pricing ... will take effect on Oct 7, 2024')")],
            start_src=f"{VTX_NOTES} 2024-05-24", end_src="Vertex retired-models table: retired 2025-05-24"),
        gemini_api(D(2024, 5, 30), [
            (D(2024, 5, 30), 3.50, 10.50, f"{GAPI}, {WB} 2024-05-15, 2024-05-30 and 2024-06-15 (prompts up to 128K tokens)"),
            (D(2024, 10, 1), 1.25, 5.00, GAPI_PRO_CUT)],
            start_src=f"{GAPI_START}; {GAPI_001}")]),
    "google/gemini-1.5-pro-002": model(D(2024, 9, 24), f"{VTX_NOTES} (2024-09-24)",
        "google", False, "google/gemini-1.5-pro-002", [
        offer(VERTEX, "collection", "char", D(2024, 9, 24), [
            (D(2024, 9, 24), 0.00125, 0.00375, f"{VTX_PRICE}, {WB} 2024-10-03 (Gemini 1.5 Pro price in effect before Oct 7)"),
            (D(2024, 10, 7), 0.0003125, 0.00125, f"{VTX_PRICE}, {WB} 2024-10-03 (effective Oct 7, 2024)")],
            start_src=f"{VTX_NOTES} 2024-09-24", end_src="Vertex retired-models table: retired 2025-09-24"),
        gemini_api(D(2024, 9, 24), [
            (D(2024, 9, 24), 3.50, 10.50, f"{GAPI}, {WB} 2024-09-29 (Gemini 1.5 Pro, prompts up to 128K tokens; one price for all versions)"),
            (D(2024, 10, 1), 1.25, 5.00, GAPI_PRO_CUT)],
            start_src=GAPI_002)]),
    "google/gemini-1.5-flash-preview-0514": model(D(2024, 5, 14), f"{VTX_NOTES} (2024-05-14)",
        "google", False, "google/gemini-1.5-flash-preview-0514", [
        offer(VERTEX, "collection", "char", D(2024, 5, 14), [
            (D(2024, 5, 14), 0.000125, 0.000375, f"{VTX_PRICE}, {WB} 2024-06-01 (listed; 'Gemini 1.5 Flash remains free')")],
            end=D(2024, 6, 23), start_src=f"{VTX_NOTES} 2024-05-14", end_src=f"{VTX_VERSIONS}: discontinued June 24, 2024")]),
    "google/gemini-1.5-flash-001": model(D(2024, 5, 24), f"{VTX_NOTES} (2024-05-24)",
        "google", False, "google/gemini-1.5-flash-001", [
        offer(VERTEX, "collection", "char", D(2024, 5, 24), [
            (D(2024, 5, 24), 0.000125, 0.000375, f"{VTX_PRICE}, {WB} 2024-06-01 (free until 2024-06-14) and 2024-07-27 (billed)"),
            (D(2024, 8, 12), 0.00001875, 0.000075, f"Google Cloud blog 2024-08-01 (cut from August 12th); {VTX_PRICE}, {WB} 2024-10-03")],
            start_src=f"{VTX_NOTES} 2024-05-24", end_src="Vertex retired-models table: retired 2025-05-24"),
        gemini_api(D(2024, 5, 30), [
            (D(2024, 5, 30), 0.35, 1.05, f"{GAPI}, {WB} 2024-05-30 and 2024-06-15 (prompts up to 128K tokens)"),
            (D(2024, 8, 12), 0.075, 0.30, GAPI_FLASH_CUT)],
            start_src=f"{GAPI_START}; {GAPI_001}")]),
    "google/gemini-1.5-flash-002": model(D(2024, 9, 24), f"{VTX_NOTES} (2024-09-24)",
        "google", False, "google/gemini-1.5-flash-002", [
        offer(VERTEX, "collection", "char", D(2024, 9, 24), [
            (D(2024, 9, 24), 0.00001875, 0.000075, f"{VTX_PRICE}, {WB} 2024-10-03")],
            start_src=f"{VTX_NOTES} 2024-09-24", end_src="Vertex retired-models table: retired 2025-09-24"),
        gemini_api(D(2024, 9, 24), [
            (D(2024, 9, 24), 0.075, 0.30, f"{GAPI}, {WB} 2024-09-29 and 2025-01-01 (Gemini 1.5 Flash, prompts up to 128K tokens)")],
            start_src=GAPI_002)]),
    "google/gemini-2.0-flash-exp": model(D(2024, 12, 11), "blog.google Gemini 2.0 post (2024-12-11); on Vertex the same day",
        "google", False, "google/gemini-2.0-flash-exp", [
        offer(VERTEX, "collection", "token", D(2024, 12, 11), [
            (D(2024, 12, 11), 0.15, 0.60, "stand-in: free while experimental; priced at Gemini 2.0 Flash's Vertex price at general availability, 2025-02-05 (Vertex release notes; pricing page)")],
            start_src=f"{VTX_NOTES} 2024-12-11", end_src="on sale on 2025-01-01"),
        gemini_api(D(2024, 12, 11), [
            (D(2024, 12, 11), 0.10, 0.40, f"stand-in: free while experimental; priced at Gemini 2.0 Flash's Gemini API price at general "
                                          f"availability, 2025-02-05 ({GAPI}, {WB} 2025-02-07: $0.10 / $0.40 for text)")],
            start_src="blog.google Gemini 2.0 post (2024-12-11): experimental model in the Gemini API the same day")]),
    "google/gemma-7b": model(D(2024, 2, 21), "blog.google Gemma post (2024-02-21)",
        "google", True, "together/gemma-7b", [
        offer(TOGETHER, "collection", "token", D(2024, 2, 23), [
            (D(2024, 2, 23), 0.20, 0.20, f"{TG_RECORD}: listed as 7B, 0.20")],
            end=TG_REMOVED[0], start_src=f"{TG_RECORD}: added 2024-02-23", end_src=TG_REMOVED[1])]),
    "google/gemma-2-9b": model(D(2024, 6, 27), "blog.google Gemma 2 post (2024-06-27)",
        "google", True, "huggingface/gemma-2-9b", [],
        note="The HELM authors ran the base model on their own machines. Google sold no per-token access; Together served only "
             "the instruct model (from 2024-07-16). Out of every market (not priced at "
             "the instruct model's price; it would be beaten on price and accuracy on every date anyway)."),
    "google/gemma-2-27b": model(D(2024, 6, 27), "blog.google Gemma 2 post (2024-06-27)",
        "google", True, "huggingface/gemma-2-27b", [],
        note="As Gemma 2 9B: no seller of the base model. Out of every market."),
    # ---------------------------------------------------------------- Amazon (collection service: Bedrock)
    "amazon/nova-pro-v1:0": model(D(2024, 12, 3), "aws.amazon.com what's new, 2024-12-03",
        "amazon", False, "amazon/nova-pro-v1:0", [
        offer(BEDROCK, "collection", "token", D(2024, 12, 3), [
            (D(2024, 12, 3), 0.8, 3.2, f"aws.amazon.com/bedrock/pricing, {WB} 2024-12-05 (price data file)")],
            start_src="AWS 2024-12-03", end_src="on sale on 2025-01-01 (Bedrock gives at least 45 days' notice)")]),
    "amazon/nova-lite-v1:0": model(D(2024, 12, 3), "aws.amazon.com what's new, 2024-12-03",
        "amazon", False, "amazon/nova-lite-v1:0", [
        offer(BEDROCK, "collection", "token", D(2024, 12, 3), [
            (D(2024, 12, 3), 0.06, 0.24, f"aws.amazon.com/bedrock/pricing, {WB} 2024-12-05 (price data file)")],
            start_src="AWS 2024-12-03", end_src="on sale on 2025-01-01")]),
    "amazon/nova-micro-v1:0": model(D(2024, 12, 3), "aws.amazon.com what's new, 2024-12-03",
        "amazon", False, "amazon/nova-micro-v1:0", [
        offer(BEDROCK, "collection", "token", D(2024, 12, 3), [
            (D(2024, 12, 3), 0.035, 0.14, f"aws.amazon.com/bedrock/pricing, {WB} 2024-12-05 (price data file)")],
            start_src="AWS 2024-12-03", end_src="on sale on 2025-01-01")]),
    # ---------------------------------------------------------------- Cohere (collection service: Cohere API)
    "cohere/command-r": model(D(2024, 3, 11), "cohere.com/blog/command-r (2024-03-11)",
        "cohere", False, "cohere/command-r", [
        offer(COHERE, "collection", "token", D(2024, 3, 11), [
            (D(2024, 3, 11), 0.5, 1.5, f"cohere.com/pricing, {WB} 2024-03-24; unchanged {WB} 2024-12-31")],
            start_src="Cohere post 2024-03-11",
            end_src="docs.cohere.com/docs/deprecations; 'command-r' still an alias for command-r-03-2024 in Dec 2024 (Cohere docs source, commit 2024-12-13)")]),
    "cohere/command-r-plus": model(D(2024, 4, 4), "cohere.com/blog/command-r-plus-microsoft-azure (2024-04-04)",
        "cohere", False, "cohere/command-r-plus", [
        offer(COHERE, "collection", "token", D(2024, 4, 4), [
            (D(2024, 4, 4), 3.0, 15.0, f"cohere.com/pricing, {WB} 2024-04-09; unchanged {WB} 2024-12-31")],
            start_src="Cohere post 2024-04-04",
            end_src="'command-r-plus' still an alias for command-r-plus-04-2024 in Dec 2024 (Cohere docs source)")]),
    # ---------------------------------------------------------------- Mistral
    "mistralai/mistral-large-2402": model(D(2024, 2, 26), "mistral.ai/news/mistral-large (2024-02-26)",
        "mistral", False, "mistralai/mistral-large-2402", [
        offer(MISTRAL, "collection", "token", D(2024, 2, 26), [
            (D(2024, 2, 26), 8.0, 24.0, f"{MIS_PRICE}, {WB} 2024-02-27"),
            (D(2024, 5, 5), 4.0, 12.0, f"mistral.ai/technology, {WB} 2024-05-05 (cut between 2024-04-25 and 2024-05-05)")],
            start_src="Mistral post 2024-02-26", end_src="docs.mistral.ai models table: deprecated 2024-11-30, retired 2025-06-16")]),
    "mistralai/mistral-large-2407": model(D(2024, 7, 24), "mistral.ai/news/mistral-large-2407 (2024-07-24)",
        "mistral", False, "mistralai/mistral-large-2407", [
        offer(MISTRAL, "collection", "token", D(2024, 7, 24), [
            (D(2024, 7, 24), 3.0, 9.0, f"mistral.ai/technology, {WB} 2024-07-31"),
            (D(2024, 9, 17), 2.0, 6.0, f"Mistral post 2024-09-17; mistral.ai/technology, {WB} 2024-09-17")],
            start_src="Mistral post 2024-07-24", end_src="docs.mistral.ai models table: retired 2025-03-30")]),
    "mistralai/mistral-small-2402": model(D(2024, 2, 26), "mistral.ai/news/mistral-large (2024-02-26)",
        "mistral", False, "mistralai/mistral-small-2402", [
        offer(MISTRAL, "collection", "token", D(2024, 2, 26), [
            (D(2024, 2, 26), 2.0, 6.0, f"{MIS_PRICE}, {WB} 2024-02-27"),
            (D(2024, 5, 5), 1.0, 3.0, f"mistral.ai/technology, {WB} 2024-05-05 (cut between 2024-04-25 and 2024-05-05)")],
            start_src="Mistral post 2024-02-26", end_src="docs.mistral.ai models table: deprecated 2024-11-30, retired 2025-06-16")]),
    "mistralai/open-mistral-nemo-2407": model(D(2024, 7, 18), "mistral.ai/news/mistral-nemo (2024-07-18)",
        "mistral", False, "mistralai/open-mistral-nemo-2407", [
        offer(MISTRAL, "collection", "token", D(2024, 7, 18), [
            (D(2024, 7, 18), 0.3, 0.3, f"mistral.ai/technology, {WB} 2024-07-22"),
            (D(2024, 9, 17), 0.15, 0.15, f"mistral.ai/technology, {WB} 2024-09-17")],
            start_src="Mistral post 2024-07-18", end_src="docs.mistral.ai models table: retired 2026-07-31")]),
    "mistralai/mistral-7b-v0.1": model(D(2023, 9, 27), "mistral.ai/news/announcing-mistral-7b (weights 2023-09-27)",
        "mistral", True, "mistralai/mistral-tiny", [
        offer(MISTRAL, "collection", "token", D(2023, 12, 11), [
            (D(2023, 12, 11), 0.1547, 0.4641, "mistral-tiny EUR 0.14 / 0.42 (copy of docs.mistral.ai/platform/pricing committed 2024-01-12, "
                                              "github.com/Docs2ans/Mixtral), converted at the ECB rate of 2023-12-29 (1.1050 USD per EUR)"),
            (D(2024, 2, 26), 0.25, 0.25, "open-mistral-7b USD 0.25 / 0.25 (scrape of docs.mistral.ai/platform/pricing committed 2024-03-31, "
                                         "github.com/wzulfikar/llm-prices); USD billing from 2024-02-26 (docs.mistral.ai changelog)")],
            start_src="mistral.ai/news/la-plateforme (2023-12-11: API opens; mistral-tiny serves Mistral 7B Instruct v0.2)",
            end_src="docs.mistral.ai models table: open-mistral-7b retired 2025-03-30")],
        note="The answers on HELM came from Mistral's paid service (deployment mistral-tiny), which opened 2023-12-11 and "
             "served Mistral 7B Instruct v0.2, not the v0.1 base model that the label on HELM names. So no Together fallback "
             "before then: the answers are not v0.1's."),
    "mistralai/mistral-7b-instruct-v0.3": model(D(2024, 5, 22), "huggingface.co/mistralai/Mistral-7B-Instruct-v0.3 (2024-05-22)",
        "mistral", True, "together/mistral-7b-instruct-v0.3", [
        offer(TOGETHER, "collection", "token", D(2024, 5, 24), [
            (D(2024, 5, 24), 0.20, 0.20, tg_band(0.20, "4.1B-8B"))],
            start_src="Together post on X, 2024-05-24", end_src=f"{TG_DEP}: still served 2025-01-01")],
        note="Mistral's own service sold Mistral 7B as open-mistral-7b at $0.25 / $0.25 throughout 2024 (see mistral-7b-v0.1), "
             "more than Together's $0.20, so it could never be the cheaper and is not recorded as an offer. When that "
             "service moved to version 0.3 was not looked for."),
    "mistralai/mixtral-8x7b-32kseqlen": model(D(2023, 12, 8), "weights released 2023-12-08; together.ai/blog/mixtral (2023-12-11)",
        "mistral", True, "together/mixtral-8x7b-32kseqlen", [
        offer(TOGETHER, "collection", "token", D(2023, 12, 11), [
            (D(2023, 12, 11), 0.60, 0.60, "together.ai/blog/mixtral (2023-12-11): $0.0006 per 1K tokens")],
            start_src="Together blog 2023-12-11", end_src=f"{TG_DEP}: removed 2025-06-13")]),
    "mistralai/mixtral-8x22b": model(D(2024, 4, 10), "weights released 2024-04-10 (siliconangle 2024-04-10)",
        "mistral", True, "together/mixtral-8x22b", [
        offer(TOGETHER, "collection", "token", D(2024, 4, 10), [
            (D(2024, 4, 10), 1.20, 1.20, f"{TG_PRICE}, {WB} 2024-04-21: mixture-of-experts 56.1B-176B band")],
            end=TG_REMOVED[0], start_src=f"{TG_RECORD}: added 2024-04-10", end_src=TG_REMOVED[1] + " (base model)")]),
    # ---------------------------------------------------------------- AI21 (collection service: AI21 API)
    "ai21/jamba-instruct": model(D(2024, 5, 2), "ai21.com/blog/announcing-jamba-instruct (2024-05-02, public preview)",
        "ai21", False, "ai21/jamba-instruct", [
        offer(AI21, "collection", "token", D(2024, 5, 2), [
            (D(2024, 5, 2), 0.5, 0.7, f"ai21.com/pricing, {WB} 2024-04-22 (not yet listed {WB} 2024-04-01)")],
            start_src="AI21 post 2024-05-02", end_src="no withdrawal before 2025 found (AI21 deprecation table omits it)")]),
    "ai21/jamba-1.5-large": model(D(2024, 8, 22), "ai21.com/blog/announcing-jamba-model-family (2024-08-22)",
        "ai21", False, "ai21/jamba-1.5-large", [
        offer(AI21, "collection", "token", D(2024, 8, 22), [
            (D(2024, 8, 22), 2.0, 8.0, f"ai21.com/pricing, {WB} 2024-08-22; unchanged {WB} 2025-01-01")],
            start_src="AI21 post 2024-08-22", end_src="AI21 deprecation table: 2025-05-06")]),
    "ai21/jamba-1.5-mini": model(D(2024, 8, 22), "ai21.com/blog/announcing-jamba-model-family (2024-08-22)",
        "ai21", False, "ai21/jamba-1.5-mini", [
        offer(AI21, "collection", "token", D(2024, 8, 22), [
            (D(2024, 8, 22), 0.2, 0.4, f"ai21.com/pricing, {WB} 2024-08-22; unchanged {WB} 2025-01-01")],
            start_src="AI21 post 2024-08-22", end_src="AI21 deprecation table: 2025-05-06")]),
    # ---------------------------------------------------------------- DeepSeek
    "deepseek-ai/deepseek-v3": model(D(2024, 12, 26), "api-docs.deepseek.com/news/news1226 (2024-12-26)",
        "deepseek", False, "together/deepseek-v3", [
        offer(TOGETHER, "collection", "token", D(2025, 1, 6), [
            (D(2025, 1, 6), 1.25, 1.25, "together.ai/models/deepseek-v3 and trackers (undated; secondary)")],
            start_src="post by a Together engineer, 2025-01-06 ('now available on ... the Together AI API')", end_src="no withdrawal before 2025-01-02 found (data/RULES.md, fallback 2c)"),
        offer(DEEPSEEK, "developer", "token", D(2024, 12, 26), [
            (D(2024, 12, 26), 0.14, 0.28, f"api-docs.deepseek.com pricing, {WB} 2024-12-27 (offer price, cache-miss input)"),
            (D(2025, 2, 8), 0.27, 1.10, f"api-docs.deepseek.com pricing, {WB} 2024-12-27 (full price after the offer ends 2025-02-08)")],
            start_src="DeepSeek post 2024-12-26", end_src="no withdrawal before 2025-01-02 found (data/RULES.md, fallback 2c)")]),
    "deepseek-ai/deepseek-llm-67b-chat": model(D(2023, 11, 29), "huggingface.co/deepseek-ai/deepseek-llm-67b-chat (2023-11-29)",
        "deepseek", True, "together/deepseek-llm-67b-chat", [
        offer(TOGETHER, "collection", "token", D(2024, 4, 2), [
            (D(2024, 4, 2), 0.90, 0.90, f"{TG_RECORD}: 0.90")],
            start_src=f"{TG_RECORD}: added 2024-04-02 19:12 UTC",
            end_src="not on Together's deprecations page; in third-party copies of Together's model list to 2025-02 (lobe-chat)")],
        note="DeepSeek's own service is not used, for three reasons. (1) Its 'deepseek-chat' model had a 16K context "
             f"(platform.deepseek.com/api-docs, {WB} 2024-04-10) while the published 67B chat model has 4K, so it was not "
             "plainly the model the HELM authors ran; no DeepSeek source says which model it was. (2) A price per token (CNY 1 / 2 per "
             "million) is first seen on 2024-04-25 (one-api commit c317872, citing DeepSeek's pricing page), and by "
             f"2024-05-08 'deepseek-chat' served DeepSeek-V2 (api-docs/zh-cn/pricing, {WB} 2024-05-08). (3) Before paying, "
             f"the platform asked for Chinese real-name identity verification (platform.deepseek.com app code, {WB} 2024-03-25)."),
    # ---------------------------------------------------------------- Meta (collection service: Together)
    "meta/llama-2-7b": model(D(2023, 7, 18), "ai.meta.com/blog/llama-2 (2023-07-18)",
        "meta", True, "together/llama-2-7b", [
        offer(TOGETHER, "collection", "token", D(2023, 7, 18), [
            (D(2023, 7, 18), 0.20, 0.20, f"Together blog 2023-08-11 (3.1B-7B band $0.0002 per 1K); {TG_PRICE}, {WB} 2023-10-17; {TG_NOV23}")],
            end=TG_REMOVED[0], start_src=f"{TG_RECORD}: added 2023-07-18", end_src=TG_REMOVED[1])]),
    "meta/llama-2-13b": model(D(2023, 7, 18), "ai.meta.com/blog/llama-2 (2023-07-18)",
        "meta", True, "together/llama-2-13b", [
        offer(TOGETHER, "collection", "token", D(2023, 7, 18), [
            (D(2023, 7, 18), 0.40, 0.40, f"Together blog 2023-08-11 (7.1B-20B band $0.0004 per 1K); {TG_PRICE}, {WB} 2023-10-17"),
            (D(2023, 11, 13), 0.225, 0.225, f"{TG_NOV23}; still 0.225 in a copy of Together's list of 2024-03-18 (Helicone) and 0.22 in {TG_RECORD}")],
            end=TG_REMOVED[0], start_src=f"{TG_RECORD}: added 2023-07-18", end_src=TG_REMOVED[1])]),
    "meta/llama-2-70b": model(D(2023, 7, 18), "ai.meta.com/blog/llama-2 (2023-07-18)",
        "meta", True, "together/llama-2-70b", [
        offer(TOGETHER, "collection", "token", D(2023, 7, 18), [
            (D(2023, 7, 18), 3.00, 3.00, "Together blog 2023-08-11 (40.1B-70B band $0.003 per 1K)"),
            (D(2023, 10, 1), 1.00, 1.00, f"{TG_PRICE}, {WB} 2023-10-17 ($1.00; the cut from $3.00 came between 2023-08-12 and 2023-10-17, "
                                         "date unknown; assigned to 2023-10-01, the nearer evidence)"),
            (D(2023, 11, 13), 0.90, 0.90, TG_NOV23)],
            start_src=f"{TG_RECORD}: added 2023-07-18",
            end_src="not on Together's deprecations page; in third-party copies of Together's model list to 2025-02")]),
    "meta/llama-3-8b": model(D(2024, 4, 18), "ai.meta.com/blog/meta-llama-3 (2024-04-18)",
        "meta", True, "together/llama-3-8b", [
        offer(TOGETHER, "collection", "token", D(2024, 4, 18), [
            (D(2024, 4, 18), 0.20, 0.20, f"{TG_PRICE}, {WB} 2024-08-12 (Llama 3 8B Reference); {TG_RECORD}")],
            end=TG_REMOVED[0], start_src="Together blog 2024-04-18", end_src=TG_REMOVED[1] + " (base model)")]),
    "meta/llama-3-70b": model(D(2024, 4, 18), "ai.meta.com/blog/meta-llama-3 (2024-04-18)",
        "meta", True, "together/llama-3-70b", [
        offer(TOGETHER, "collection", "token", D(2024, 4, 18), [
            (D(2024, 4, 18), 0.90, 0.90, f"{TG_PRICE}, {WB} 2024-08-12 (Llama 3 70B Reference); {TG_RECORD}")],
            end=TG_REMOVED[0], start_src="Together blog 2024-04-18", end_src=TG_REMOVED[1] + " (base model)")]),
    "meta/llama-3.1-8b-instruct-turbo": model(D(2024, 7, 23), "ai.meta.com/blog/meta-llama-3-1 (2024-07-23)",
        "meta", True, "together/llama-3.1-8b-instruct-turbo", [
        offer(TOGETHER, "collection", "token", D(2024, 7, 23), [
            (D(2024, 7, 23), 0.18, 0.18, f"Together blog 2024-07-18 (Turbo 8B $0.18); {TG_PRICE}, {WB} 2024-08-12 onward (third-party reading)")],
            start_src="Together blog 2024-07-23", end_src=f"{TG_DEP}: still served 2025-01-01")]),
    "meta/llama-3.1-70b-instruct-turbo": model(D(2024, 7, 23), "ai.meta.com/blog/meta-llama-3-1 (2024-07-23)",
        "meta", True, "together/llama-3.1-70b-instruct-turbo", [
        offer(TOGETHER, "collection", "token", D(2024, 7, 23), [
            (D(2024, 7, 23), 0.88, 0.88, "Together blog 2024-07-18 (Turbo 70B $0.88); Helicone copy 2024-08-05")],
            start_src="Together blog 2024-07-23", end_src=f"{TG_DEP}: still served 2025-01-01")]),
    "meta/llama-3.1-405b-instruct-turbo": model(D(2024, 7, 23), "ai.meta.com/blog/meta-llama-3-1 (2024-07-23)",
        "meta", True, "together/llama-3.1-405b-instruct-turbo", [
        offer(TOGETHER, "collection", "token", D(2024, 7, 23), [
            (D(2024, 7, 23), 5.00, 5.00, "Helicone copy of Together's list 2024-08-05 ($5.00)"),
            (D(2024, 9, 27), 3.50, 3.50, f"{TG_PRICE}, {WB} 2024-10-02 and 2025-01-04 ($3.50; cut between the 2024-09-22 and 2024-09-27 copies)")],
            start_src="Together blog 2024-07-23", end_src=f"{TG_DEP}: still served 2025-01-01")]),
    "meta/llama-3.2-11b-vision-instruct-turbo": model(D(2024, 9, 25), "ai.meta.com/blog/llama-3-2-connect-2024 (2024-09-25)",
        "meta", True, "together/llama-3.2-11b-vision-instruct-turbo", [
        offer(TOGETHER, "collection", "token", D(2024, 9, 25), [
            (D(2024, 9, 25), 0.18, 0.18, f"{TG_PRICE}, {WB} 2024-10-02 and 2025-01-04 (Turbo listed $0.18)")],
            start_src="Together blog 2024-09-25", end_src=f"{TG_DEP}: removed 2025-08-28")]),
    "meta/llama-3.2-90b-vision-instruct-turbo": model(D(2024, 9, 25), "ai.meta.com/blog/llama-3-2-connect-2024 (2024-09-25)",
        "meta", True, "together/llama-3.2-90b-vision-instruct-turbo", [
        offer(TOGETHER, "collection", "token", D(2024, 9, 25), [
            (D(2024, 9, 25), 1.20, 1.20, f"{TG_PRICE}, {WB} 2024-10-02 and 2025-01-04 (Turbo listed $1.20)")],
            start_src="Together blog 2024-09-25", end_src=f"{TG_DEP}: removed 2025-08-28")]),
    "meta/llama-3.3-70b-instruct-turbo": model(D(2024, 12, 6), "together.ai/blog/llama-3-3 (2024-12-06)",
        "meta", True, "together/llama-3.3-70b-instruct-turbo", [
        offer(TOGETHER, "collection", "token", D(2024, 12, 6), [
            (D(2024, 12, 6), 0.88, 0.88, f"Together model page, {WB} 2025-02-14 ($0.88); Turbo 70B tier")],
            start_src="Together blog 2024-12-06", end_src=f"{TG_DEP}: still served 2025-01-01")]),
    # ---------------------------------------------------------------- Qwen (collection service: Together)
    "qwen/qwen1.5-7b": model(D(2024, 2, 4), "qwenlm.github.io/blog/qwen1.5 (2024-02-04)",
        "qwen", True, "together/qwen1.5-7b", [
        offer(TOGETHER, "collection", "token", D(2024, 2, 5), [
            (D(2024, 2, 5), 0.20, 0.20, f"{TG_PRICE}, {WB} 2024-03-04: 4.1B-8B band; {TG_RECORD}")],
            end=TG_REMOVED[0], start_src=f"{TG_RECORD}: added 2024-02-05", end_src=TG_REMOVED[1])]),
    "qwen/qwen1.5-14b": model(D(2024, 2, 4), "qwenlm.github.io/blog/qwen1.5 (2024-02-04)",
        "qwen", True, "together/qwen1.5-14b", [
        offer(TOGETHER, "collection", "token", D(2024, 2, 5), [
            (D(2024, 2, 5), 0.30, 0.30, f"{TG_PRICE}, {WB} 2024-03-04: 8.1B-21B band; {TG_RECORD}")],
            end=TG_REMOVED[0], start_src=f"{TG_RECORD}: added 2024-02-05", end_src=TG_REMOVED[1])]),
    "qwen/qwen1.5-32b": model(D(2024, 4, 2), "qwenlm.github.io/blog/qwen1.5-32b (2024-04-02)",
        "qwen", True, "together/qwen1.5-32b", [
        offer(TOGETHER, "collection", "token", D(2024, 4, 2), [
            (D(2024, 4, 2), 0.80, 0.80, f"{TG_PRICE}, {WB} 2024-04-21: 21.1B-41B band; {TG_RECORD}")],
            end=TG_REMOVED[0], start_src=f"{TG_RECORD}: added 2024-04-02", end_src=TG_REMOVED[1])]),
    "qwen/qwen1.5-72b": model(D(2024, 2, 4), "qwenlm.github.io/blog/qwen1.5 (2024-02-04)",
        "qwen", True, "together/qwen1.5-72b", [
        offer(TOGETHER, "collection", "token", D(2024, 2, 5), [
            (D(2024, 2, 5), 0.90, 0.90, f"{TG_PRICE}, {WB} 2024-03-04: 41B-80B band; {TG_RECORD}")],
            end=TG_REMOVED[0], start_src=f"{TG_RECORD}: added 2024-02-05", end_src=TG_REMOVED[1] + " (base model)")]),
    "qwen/qwen1.5-110b-chat": model(D(2024, 4, 25), "qwenlm.github.io/blog/qwen1.5-110b (2024-04-25)",
        "qwen", True, "together/qwen1.5-110b-chat", [
        offer(TOGETHER, "collection", "token", D(2024, 5, 6), [
            (D(2024, 5, 6), 1.80, 1.80, f"{TG_BANDS}: 80.1B-110B band; {TG_RECORD}")],
            end=D(2024, 10, 28), start_src=f"{TG_RECORD}: added 2024-05-06", end_src=f"{TG_DEP}: removed 2024-10-29"),
        offer(ALIBABA, "developer", "token", D(2024, 9, 2), [
            (D(2024, 9, 2), 4.0, 12.0, "alibabacloud.com/help/en/model-studio/developer-reference/billing-for-tongyi-qianwen-7b-14b-72b, "
                                       f"{WB} 2024-11-12 (page 'Last Updated: Sep 02, 2024'): qwen1.5-110b-chat $0.004 / $0.012 "
                                       "per 1,000 tokens, pay-as-you-go")],
            end=D(2024, 11, 12),
            start_src="the same billing page, last updated 2024-09-02 (the earliest dated record of the price; the real start may be earlier)",
            end_src=f"last dated record on sale: the billing page in the {WB} copy of 2024-11-12. By the model list of "
                    f"{WB} 2025-01-30 (alibabacloud.com/help/en/model-studio/getting-started/models) it was a 'time-limited "
                    "free trial', which is not a sale (rule 1); no copy in between was found")],
        note="Alibaba's international service (Alibaba Cloud Model Studio) sold qwen1.5-110b-chat at $4 / $12 per million "
             "tokens, more than Together's $1.80, so it matters only after Together removed the model on 2024-10-29. "
             "Alibaba's China-region service is not counted (see the module docstring)."),
    "qwen/qwen2-72b-instruct": model(D(2024, 6, 7), "qwenlm.github.io/blog/qwen2 (2024-06-07)",
        "qwen", True, "together/qwen2-72b-instruct", [
        offer(TOGETHER, "collection", "token", D(2024, 6, 7), [
            (D(2024, 6, 7), 0.90, 0.90, f"{TG_PRICE}, {WB} 2025-01-04 (Qwen 2 72B $0.90); 41.1B-80B band")],
            start_src="Together post on X, 2024-06-07", end_src=f"{TG_DEP}: removed 2025-08-28")],
        note=QWEN_NOTE),
    "qwen/qwen2.5-72b-instruct-turbo": model(D(2024, 9, 19), "qwenlm.github.io/blog/qwen2.5 (2024-09-19)",
        "qwen", True, "together/qwen2.5-72b-instruct-turbo", [
        offer(TOGETHER, "collection", "token", D(2024, 10, 14), [
            (D(2024, 10, 14), 1.20, 1.20, f"{TG_PRICE}, {WB} 2025-01-04 (Qwen 2.5 72B $1.20)")],
            start_src="Together post on X, 2024-10-14 (added 2024-10-11 to 2024-10-14)", end_src=f"{TG_DEP}: removed 2026-02-06")],
        note=QWEN_NOTE),
    "qwen/qwen2.5-7b-instruct-turbo": model(D(2024, 9, 19), "qwenlm.github.io/blog/qwen2.5 (2024-09-19)",
        "qwen", True, "together/qwen2.5-7b-instruct-turbo", [
        offer(TOGETHER, "collection", "token", D(2024, 10, 14), [
            (D(2024, 10, 14), 0.30, 0.30, f"{TG_PRICE}, {WB} 2025-01-04 (Qwen 2.5 7B $0.30)")],
            start_src="Together post on X, 2024-10-14 (added 2024-10-11 to 2024-10-14)", end_src=f"{TG_DEP}: still served 2025-01-01")],
        note=QWEN_NOTE),
    # ---------------------------------------------------------------- 01.AI
    "01-ai/yi-6b": model(D(2023, 11, 2), "github.com/01-ai/Yi (2023-11-02)",
        "01ai", True, "together/yi-6b", [
        offer(TOGETHER, "collection", "token", D(2023, 12, 6), [
            (D(2023, 12, 6), 0.20, 0.20, f"{TG_PRICE}, {WB} 2023-12-15: 4.1B-8B band; {TG_RECORD}")],
            end=TG_REMOVED[0], start_src=f"{TG_RECORD}: added 2023-12-06", end_src=TG_REMOVED[1])]),
    "01-ai/yi-34b": model(D(2023, 11, 2), "huggingface.co/01-ai/Yi-34B (2023-11-02)",
        "01ai", True, "together/yi-34b", [
        offer(TOGETHER, "collection", "token", D(2023, 12, 5), [
            (D(2023, 12, 5), 0.80, 0.80, f"{TG_PRICE}, {WB} 2023-12-15: 21.1B-41B band; {TG_RECORD}")],
            end=TG_REMOVED[0], start_src=f"{TG_RECORD}: added 2023-12-05", end_src=TG_REMOVED[1])]),
    "01-ai/yi-large-preview": model(D(2024, 5, 13), "01.AI launch post on X (2024-05-13)",
        "01ai", False, "01-ai/yi-large-preview", [
        offer(YI, "collection", "token", D(2024, 5, 13), [
            (D(2024, 5, 13), 3.0, 3.0, f"platform.01.ai docs, in USD, {WB} 2024-06-27 and 2024-10-07 (sold as yi-large)")],
            end=D(2024, 8, 24), start_src="01.AI launch post 2024-05-13 ('Yi-Large API (global)')",
            end_src="platform.01.ai notice: API 'temporarily unavailable starting from August 25th' (no year; 2024 most likely)")]),
    # ---------------------------------------------------------------- Microsoft, AllenAI, Databricks, Snowflake, Upstage
    "microsoft/phi-2": model(D(2023, 12, 12), "microsoft.com research blog, phi-2 (2023-12-12)",
        "microsoft", True, "together/phi-2", [
        offer(TOGETHER, "collection", "token", D(2024, 1, 26), [
            (D(2024, 1, 26), 0.10, 0.10, f"{TG_PRICE}, {WB} 2024-03-04: up-to-4B band; {TG_RECORD}")],
            end=TG_REMOVED[0], start_src=f"{TG_RECORD}: added 2024-01-26", end_src=TG_REMOVED[1])]),
    "microsoft/phi-3-small-8k-instruct": model(D(2024, 5, 21), "azure.microsoft.com blog (2024-05-21)",
        "microsoft", True, "huggingface/phi-3-small-8k-instruct", [
        offer(AZURE, "developer", "token", D(2024, 7, 25), [
            (D(2024, 7, 25), 0.15, 0.60, "LiteLLM price file, commit d0d29d7 of 2024-11-08 (citing azure.microsoft.com/pricing/details/phi-3); "
                                         "launch price not found (secondary)")],
            start_src="Azure blog 2024-07-25: 'Phi-3-small is now available via a serverless endpoint'", end_src="no withdrawal before 2025-01-02 found (data/RULES.md, fallback 2c)")],
        note="The HELM authors ran it on their own machines; Together never served it."),
    "microsoft/phi-3-medium-4k-instruct": model(D(2024, 5, 21), "azure.microsoft.com blog (2024-05-21)",
        "microsoft", True, "huggingface/phi-3-medium-4k-instruct", [
        offer(AZURE, "developer", "token", D(2024, 6, 1), [
            (D(2024, 6, 1), 0.45, 1.35, "Microsoft Tech Community post 2024-05-31, 'Unveiling the Pricing of Phi-3 SLMs on Models as a Service' "
                                        "(same-day repost on thewindowsupdate.com)"),
            (D(2024, 11, 8), 0.17, 0.68, "LiteLLM price file, commit d0d29d7 of 2024-11-08; cut date unknown, between 2024-06-01 and 2024-11-08 (secondary)")],
            start_src="Microsoft post 2024-05-31 (pay-as-you-go from 2024-06-01)", end_src="no withdrawal before 2025-01-02 found (data/RULES.md, fallback 2c)")],
        note="The HELM authors ran it on their own machines; Together never served it."),
    "allenai/olmo-7b": model(D(2024, 2, 1), "allenai.org/blog/hello-olmo (2024-02-01)",
        "allenai", True, "together/olmo-7b", [
        offer(TOGETHER, "collection", "token", D(2024, 2, 28), [
            (D(2024, 2, 28), 0.20, 0.20, f"{TG_PRICE}, {WB} 2024-03-04: 4.1B-8B band; {TG_RECORD}")],
            end=TG_REMOVED[0], start_src=f"{TG_RECORD}: added 2024-02-28", end_src=TG_REMOVED[1])]),
    "allenai/olmo-1.7-7b": model(D(2024, 4, 17), "allenai.org/blog/olmo-1-7-7b (2024-04-17)",
        "allenai", True, "huggingface/olmo-1.7-7b", [],
        note="The HELM authors ran it on their own machines. The Allen Institute sold no per-token access and Together never "
             "served it. Out of every market."),
    "databricks/dbrx-instruct": model(D(2024, 3, 27), "databricks.com/blog/introducing-dbrx-new-state-art-open-llm (2024-03-27)",
        "databricks", True, "together/dbrx-instruct", [
        offer(TOGETHER, "collection", "token", D(2024, 4, 9), [
            (D(2024, 4, 9), 1.20, 1.20, f"{TG_PRICE}, {WB} 2024-04-21: mixture-of-experts 56.1B-176B band; {TG_RECORD}")],
            start_src="post by a Together product manager, 2024-04-09 ('now available on the Together API'); "
                      f"absent from docs.together.ai/docs/inference-models, {WB} 2024-03-29",
            end_src=f"{TG_DEP}: removed 2025-03-13"),
        offer(DATABRICKS, "developer", "token", D(2024, 3, 27), [
            (D(2024, 3, 27), 2.25, 6.75, "databricks.com/product/pricing/foundation-model-serving, Wayback 2024-04-15 (US East, "
                                         "$0.070 per DBU); Berkeley Function Calling Leaderboard cost table, commit of 2024-04-01"),
            (D(2024, 5, 24), 0.75, 2.25, "LiteLLM price file, commit 3ec4d1b of 2024-05-24 (cut date unknown; secondary)")],
            start_src="Databricks post 2024-03-27 (pay-per-token public preview)", end_src="no withdrawal before 2025-01-02 found (data/RULES.md, fallback 2c)")]),
    "snowflake/snowflake-arctic-instruct": model(D(2024, 4, 24), "Snowflake press release (businesswire, 2024-04-24)",
        "snowflake", True, "together/snowflake-arctic-instruct", [
        offer(TOGETHER, "collection", "token", D(2024, 4, 25), [
            (D(2024, 4, 25), 2.40, 2.40, f"{TG_BANDS}: mixture-of-experts 176.1B-480B band; {TG_RECORD}")],
            end=TG_REMOVED[0], start_src="together.ai/blog/snowflake-artic-llm (2024-04-25)", end_src=TG_REMOVED[1])],
        note="Snowflake's own service (Cortex) is not recorded as an offer. It charged in Snowflake credits: Arctic was "
             "'free of charge for a limited period' in Snowflake's credit table effective 2024-06-10, and cost 0.84 credits "
             f"per million tokens in the table effective 2024-11-22 (snowflake.com/legal-files/CreditConsumptionTable.pdf, "
             f"{WB} 2024-07-10 and 2024-11-26). A credit's dollar price depends on the customer's edition, cloud region and "
             "contract, and the day charging began was not found. At $2 per credit it would cost $1.68 per million tokens, "
             "below Together's $2.40; Arctic is far from the frontier on every date either way."),
    "upstage/solar-pro-241126": model(D(2024, 11, 26), "upstage.ai/blog/en/solar-pro (official release 2024-12-05; version dated 2024-11-26)",
        "upstage", False, "upstage/solar-pro-241126", [
        offer(UPSTAGE, "collection", "token", D(2024, 12, 5), [
            (D(2024, 12, 5), 0.25, 0.25, f"upstage.ai/pricing, {WB} 2025-01-26 (no earlier copy shows prices)")],
            start_src="Upstage blog 2024-12-05 ('the official release')", end_src="console.upstage.ai/docs/models/history: on sale 2025-01-01")]),
    # ---------------------------------------------------------------- Writer: no public price per token
    "writer/palmyra-x-v3": model(D(2023, 12, 1), "HELM metadata only (no public release date found)",
        "writer", False, "writer/palmyra-x-v3", [],
        note="Sold to business customers under contract only until 2024-06-05; left out by decision."),
    "writer/palmyra-x-004": model(D(2024, 10, 9), "Writer press release (businesswire, 2024-10-09)",
        "writer", False, "writer/palmyra-x-004", [],
        note="Left out by decision."),
}

# Findings that rest on one secondary source or could not be confirmed. Each says which
# market dates it can affect.
OPEN = {
    "meta/llama-2-70b": "Price on 2023-10-01: $1.00 (Together's page on 2023-10-17) or $3.00 (Together's post of 2023-08-11); "
                        "the cut date is unknown. Affects no market date (the markets start on 2024-01-01).",
    "meta/llama-2-13b": "Price on 2024-07-01 last seen 2024-05-10 (0.22-0.225). Affects 2024-07-01.",
    "microsoft/phi-3-medium-4k-instruct": "Date of Azure's cut from $0.45 / $1.35 to $0.17 / $0.68 unknown (between 2024-06-01 and "
                                          "2024-11-08). Affects 2024-10-01.",
    "microsoft/phi-3-small-8k-instruct": "Launch price on Azure (2024-07-25) not found; $0.15 / $0.60 is the price by 2024-11-08. "
                                         "Affects 2024-10-01.",
    "databricks/dbrx-instruct": "Together's start (2024-04-09) rests on one staff post plus its absence from Together's model page "
                                "on 2024-03-29. The Databricks cut to $0.75 / $2.25 is dated only by LiteLLM.",
    "google/gemini-1.5-flash-001": "The Gemini API's cut from $0.35 to $0.075 per million input tokens is dated by archive copies of "
                                   "2024-08-07 and 2024-08-12 and by Vertex's cut on 2024-08-12. If it came earlier, the price from "
                                   "2024-08-08 to 2024-08-11 is lower than recorded; no market date falls in those days.",
    "mistralai/mistral-large-2402": "Whether Mistral repriced the old 2402 versions on 2024-09-17 is not stated; LiteLLM kept "
                                    "$4 / $12 (Large) and $1 / $3 (Small) through 2024. Affects 2024-10-01 and 2025-01-01.",
}

ROLES = ("collection", "developer", "together")


def _check():
    for m, s in MODELS.items():
        for o in s["offers"]:
            assert o["role"] in ROLES and o["unit"] in ("token", "char"), m
            assert o["start_src"], f"{m}: offer without a start source"
            for row in o["prices"]:
                assert len(row) == 4 and row[3], f"{m}: price row without a source"
                assert row[0] >= o["start"], f"{m}: price row before the offer starts"
            assert o["end"] is None or o["end"] >= o["start"], f"{m}: offer ends before it starts"
        roles = [o["role"] for o in s["offers"]]
        assert roles == sorted(roles, key=ROLES.index), f"{m}: offers out of rule order"


_check()


def _lengths():
    """model -> group -> average prompt length per question, dict(tokens=, chars=), where
    group is "all" (the whole benchmark), "super:<supercategory>" or "subject:<subject>".
    Each average is the total over the group's questions divided by their number, with
    the model's own tokenizer (rule 4; scripts/fetch_prompt_lengths.py). chars are
    characters without whitespace, for sellers that charged per character."""
    out = {}
    for name, key in (("prompt_lengths.csv", None), ("prompt_lengths_by_supercategory.csv", "supercategory"),
                      ("prompt_lengths_by_subject.csv", "subject")):
        with open(DATA / name) as f:
            for r in csv.DictReader(f):
                group = "all" if key is None else f"{'super' if key == 'supercategory' else 'subject'}:{r[key]}"
                out.setdefault(r["model"], {})[group] = dict(tokens=float(r["prompt_tokens"]),
                                                             chars=float(r["chars_no_space"]))
    return out


GROUP_LENGTHS = _lengths()
LENGTHS = {m: g["all"] for m, g in GROUP_LENGTHS.items()}      # the whole benchmark
SUPERCATEGORIES = ["STEM", "humanities", "social_sciences", "other"]
SUBJECTS = sorted(k.split(":", 1)[1] for k in next(iter(GROUP_LENGTHS.values())) if k.startswith("subject:"))
GROUPS = ["all"] + [f"super:{c}" for c in SUPERCATEGORIES] + [f"subject:{s_}" for s_ in SUBJECTS]
OUTPUT_TOKENS = 1        # the HELM authors allowed one output token for every model
OUTPUT_CHARS = 1         # one output letter, for services that bill per character


def _in_force(o, when: date):
    """The price row of offer o in force on a date, or None if the offer was not on sale then."""
    if o["start"] <= when and (o["end"] is None or when <= o["end"]):
        rows = [r for r in o["prices"] if r[0] <= when]
        if rows:
            return max(rows, key=lambda r: r[0])
    return None


def seller_on(model_id: str, when: date):
    """The offer the rule picks on a date, and the price row in force: (offer, row), or None.

    Rule 3: the cheaper per question of the collection service and the developer's own
    service(s), among those selling that day; otherwise Together. Ties go to the earlier
    offer in the list, so the collection service wins a tie."""
    picks = [(o, row) for o in MODELS[model_id]["offers"] if (row := _in_force(o, when)) is not None]
    if not picks:
        return None
    first = [pk for pk in picks if pk[0]["role"] in ("collection", "developer")] or picks
    return min(first, key=lambda pk: _cost(model_id, pk))


def cost_per_query(model_id: str, when: date, group: str = "all"):
    """Dollars per question on a date, averaged over a group of questions ("all", the whole
    benchmark, by default; or "super:<supercategory>", "subject:<subject>"), or None if no
    seller sold the model then. The seller is the one rule 3 picks on the whole benchmark,
    whatever the group."""
    picked = seller_on(model_id, when)
    if picked is None:
        return None
    return _cost(model_id, picked, group)


def _cost(model_id: str, picked, group: str = "all"):
    """Dollars per question for an (offer, price row) pair (rule 4), averaged over a group."""
    o, (_, p_in, p_out, _) = picked
    n = GROUP_LENGTHS[model_id][group]
    if o["unit"] == "token":
        return (n["tokens"] * p_in + OUTPUT_TOKENS * p_out) / 1e6
    return (n["chars"] * p_in + OUTPUT_CHARS * p_out) / 1e3


def menu(when: date) -> list[str]:
    """The models on sale on a date, in the order of MODELS."""
    return [m for m in MODELS if cost_per_query(m, when) is not None]
