"""Colors, fonts, display names and saving, shared by every figure.

Colors: red for a wrong answer and pale green for a right one; the series colors follow
one fixed order (blue, aqua, orange, violet), assigned by method and never cycled.
"""
from __future__ import annotations

from .data import FIGURES

WRONG, CORRECT, INK, MUTED, GRID = "#BB3E40", "#DCEAD5", "#1f1f1f", "#6b6b6b", "#e6e6e6"
C_FRONTIER = INK
C_CORE_BOUND, C_UC = "#2a78d6", "#1baf7a"  # hard-core bound; unanimous correction (and its bound)
C_SUP, C_SUBJ = "#eb6834", "#6250d6"       # routing by supercategory, by subject

SHORT = {
    "openai/gpt-4-0613": "GPT-4", "openai/gpt-4-1106-preview": "GPT-4 Turbo prev.",
    "openai/gpt-4-turbo-2024-04-09": "GPT-4 Turbo", "openai/gpt-4o-2024-05-13": "GPT-4o May 2024",
    "openai/gpt-4o-2024-08-06": "GPT-4o Aug 2024", "openai/gpt-4o-mini-2024-07-18": "GPT-4o mini",
    "openai/gpt-3.5-turbo-0613": "GPT-3.5 Turbo", "openai/gpt-3.5-turbo-0125": "GPT-3.5 Turbo 0125",
    "anthropic/claude-instant-1.2": "Claude Instant", "anthropic/claude-2.1": "Claude 2.1",
    "anthropic/claude-3-opus-20240229": "Claude 3 Opus", "anthropic/claude-3-sonnet-20240229": "Claude 3 Sonnet",
    "anthropic/claude-3-haiku-20240307": "Claude 3 Haiku",
    "anthropic/claude-3-5-sonnet-20240620": "Sonnet Jun 2024",
    "anthropic/claude-3-5-sonnet-20241022": "Sonnet Oct 2024",
    "anthropic/claude-3-5-haiku-20241022": "Claude 3.5 Haiku",
    "google/text-bison@001": "PaLM 2 Bison", "google/text-unicorn@001": "PaLM 2 Unicorn",
    "google/gemini-1.0-pro-001": "Gemini 1.0 Pro", "google/gemini-1.5-pro-preview-0409": "Gemini Pro prev.",
    "google/gemini-1.5-pro-001": "Gemini Pro 001", "google/gemini-1.5-pro-002": "Gemini Pro 002",
    "google/gemini-1.5-flash-preview-0514": "Gemini Flash prev.", "google/gemini-1.5-flash-001": "Gemini Flash 001",
    "google/gemini-1.5-flash-002": "Gemini Flash 002", "google/gemini-2.0-flash-exp": "Gemini 2.0 Flash",
    "google/gemma-7b": "Gemma 7B", "google/gemma-2-9b": "Gemma 2 9B", "google/gemma-2-27b": "Gemma 2 27B",
    "amazon/nova-pro-v1:0": "Nova Pro", "amazon/nova-lite-v1:0": "Nova Lite", "amazon/nova-micro-v1:0": "Nova Micro",
    "cohere/command-r": "Command R", "cohere/command-r-plus": "Command R+",
    "mistralai/mistral-large-2402": "Mistral Large 2402", "mistralai/mistral-large-2407": "Mistral Large 2407",
    "mistralai/mistral-small-2402": "Mistral Small", "mistralai/open-mistral-nemo-2407": "Mistral NeMo",
    "mistralai/mistral-7b-v0.1": "Mistral 7B", "mistralai/mistral-7b-instruct-v0.3": "Mistral 7B v0.3",
    "mistralai/mixtral-8x7b-32kseqlen": "Mixtral 8x7B", "mistralai/mixtral-8x22b": "Mixtral 8x22B",
    "ai21/jamba-instruct": "Jamba Instruct", "ai21/jamba-1.5-large": "Jamba 1.5 Large",
    "ai21/jamba-1.5-mini": "Jamba 1.5 Mini", "deepseek-ai/deepseek-v3": "DeepSeek V3",
    "deepseek-ai/deepseek-llm-67b-chat": "DeepSeek 67B",
    "meta/llama-2-7b": "Llama 2 7B", "meta/llama-2-13b": "Llama 2 13B", "meta/llama-2-70b": "Llama 2 70B",
    "meta/llama-3-8b": "Llama 3 8B", "meta/llama-3-70b": "Llama 3 70B",
    "meta/llama-3.1-8b-instruct-turbo": "Llama 3.1 8B", "meta/llama-3.1-70b-instruct-turbo": "Llama 3.1 70B",
    "meta/llama-3.1-405b-instruct-turbo": "Llama 3.1 405B",
    "meta/llama-3.2-11b-vision-instruct-turbo": "Llama 3.2 11B",
    "meta/llama-3.2-90b-vision-instruct-turbo": "Llama 3.2 90B",
    "meta/llama-3.3-70b-instruct-turbo": "Llama 3.3 70B",
    "qwen/qwen1.5-7b": "Qwen 1.5 7B", "qwen/qwen1.5-14b": "Qwen 1.5 14B", "qwen/qwen1.5-32b": "Qwen 1.5 32B",
    "qwen/qwen1.5-72b": "Qwen 1.5 72B", "qwen/qwen1.5-110b-chat": "Qwen 1.5 110B",
    "qwen/qwen2-72b-instruct": "Qwen 2 72B", "qwen/qwen2.5-72b-instruct-turbo": "Qwen 2.5 72B",
    "qwen/qwen2.5-7b-instruct-turbo": "Qwen 2.5 7B", "01-ai/yi-6b": "Yi 6B", "01-ai/yi-34b": "Yi 34B",
    "01-ai/yi-large-preview": "Yi Large", "microsoft/phi-2": "Phi-2",
    "microsoft/phi-3-small-8k-instruct": "Phi-3 Small", "microsoft/phi-3-medium-4k-instruct": "Phi-3 Medium",
    "allenai/olmo-7b": "OLMo 7B", "allenai/olmo-1.7-7b": "OLMo 1.7 7B", "databricks/dbrx-instruct": "DBRX",
    "snowflake/snowflake-arctic-instruct": "Arctic", "upstage/solar-pro-241126": "Solar Pro",
}


def short(name: str) -> str:
    """Display name of a model (the part after the slash if it has no short name)."""
    return SHORT.get(str(name), str(name).split("/")[-1])


def style():
    """matplotlib with the figures' fonts and line widths."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "font.family": "serif", "font.size": 8, "axes.labelsize": 8.5,
        "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "legend.fontsize": 7.5,
        "text.color": INK, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
        "xtick.color": INK, "ytick.color": INK, "axes.linewidth": 0.6,
        "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "savefig.facecolor": "white", "figure.facecolor": "white",
        "pdf.fonttype": 42,
    })
    return plt


def margins(fig, left, right, bottom, top):
    """Place the axes by fixed margins in inches. Figures saved with tight=False then
    keep their exact size, so two figures of the same height, placed side by side at
    the same height, have their x-axes at the same level when their bottom margins
    are equal."""
    w, h = fig.get_size_inches()
    fig.subplots_adjust(left=left / w, right=1 - right / w, bottom=bottom / h, top=1 - top / h)


# Panels placed side by side in the paper share this height and bottom margin (inches)
PANEL_HEIGHT, PANEL_BOTTOM = 3.4, 0.5


def save(fig, rel: str, stem: str, tight: bool = True):
    """Write figures/<rel>/<stem>.pdf and a 300-dpi .png. tight=False keeps the figure's
    exact size (see margins)."""
    d = FIGURES / rel
    d.mkdir(parents=True, exist_ok=True)
    bbox = "tight" if tight else None
    fig.savefig(d / f"{stem}.pdf", bbox_inches=bbox)
    fig.savefig(d / f"{stem}.png", dpi=300, bbox_inches=bbox)
    print("wrote", (d / stem).relative_to(FIGURES.parent))
