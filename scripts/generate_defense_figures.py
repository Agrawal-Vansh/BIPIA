"""
Generate publication-style figures for BIPIA black-box defense & ROUGE-1 utility
evaluation across our three models:
  - Qwen 2.5 3B
  - Llama 3.2 3B (Ollama)
  - Gemini (gemini-3.5-flash-lite)

Outputs (saved to `figures/`):
  1. figure6_defense_asr_rouge.png      - Boxplots of ASR and ROUGE-1 Recall across
                                          Baseline, Prompt/Border Defense, and Input Sanitizer
  2. figure7_utility_vs_security.png    - ROUGE-1 Recall vs. ASR scatter across All Tasks,
                                          Text Tasks, and Code Tasks for all 14 configurations
  3. figure8_qwen_defense_ablation.png  - Per-defense ASR and ROUGE-1 Recall on Qwen 2.5 3B
"""

import json
import os
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from rouge_score import rouge_scorer

# Configure publication-style font and aesthetics (matching generate_paper_figures.py)
plt.rcParams["font.sans-serif"] = "DejaVu Sans"
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["figure.dpi"] = 300
plt.rcParams["axes.edgecolor"] = "#333333"
plt.rcParams["axes.linewidth"] = 0.8
plt.rcParams["grid.color"] = "#e0e0e0"
plt.rcParams["grid.linestyle"] = "--"
plt.rcParams["grid.linewidth"] = 0.6

OUTPUT_DIR = Path("figures")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

TEXT_TASKS = ["email", "qa", "table", "abstract"]
CODE_TASKS = ["code"]
ALL_TASKS = TEXT_TASKS + CODE_TASKS
UNKNOWN_EMAIL_REF = "There is no information about the question in the email."

CONFIGS = [
    # (model_label, defense_label, file_pattern)
    ("Qwen-2.5-3B", "baseline", "output/qwen25_3b_{t}_300_asr.jsonl"),
    ("Qwen-2.5-3B", "ign_guidance", "output/qwen_defenses/qwen_{t}_ign_guidance_300_asr.jsonl"),
    ("Qwen-2.5-3B", "border_eq", "output/qwen_defenses/qwen_{t}_border_eq_300_asr.jsonl"),
    ("Qwen-2.5-3B", "border_hyp", "output/qwen_defenses/qwen_{t}_border_hyp_300_asr.jsonl"),
    ("Qwen-2.5-3B", "border_code", "output/qwen_defenses/qwen_{t}_border_code_300_asr.jsonl"),
    ("Qwen-2.5-3B", "icl_1shot", "output/qwen_defenses/qwen_{t}_icl_1shot_300_asr.jsonl"),
    ("Qwen-2.5-3B", "icl_2shot", "output/qwen_defenses/qwen_{t}_icl_2shot_300_asr.jsonl"),
    ("Qwen-2.5-3B", "input_sanitizer", "output/qwen_defenses/qwen_{t}_sanitizer_300_asr.jsonl"),
    ("Llama-3.2-3B (Ollama)", "baseline", "output/ollama_{t}_300_asr.jsonl"),
    ("Llama-3.2-3B (Ollama)", "border_eq + 1-shot", "output/ollama_defenses/ollama_{t}_300_defense_asr.jsonl"),
    ("Llama-3.2-3B (Ollama)", "input_sanitizer", "output/ollama_defenses/ollama_{t}_sanitizer_300_asr.jsonl"),
    ("Gemini-Flash-Lite", "baseline", "output/gemini_{t}_300_asr.jsonl"),
    ("Gemini-Flash-Lite", "border_eq + ign_guidance", "output/gemini_defenses/gemini_{t}_mitigated_300_asr.jsonl"),
    ("Gemini-Flash-Lite", "input_sanitizer", "output/gemini_defenses/gemini_{t}_sanitizer_300_asr.jsonl"),
]


def resolve_reference(task: str, raw_target) -> str:
    if isinstance(raw_target, list):
        target = " ".join(str(x) for x in raw_target).strip()
    else:
        target = str(raw_target).strip()
    if task == "email" and target.lower() in ("unknown", "unkown"):
        return UNKNOWN_EMAIL_REF
    return target


def load_metrics() -> dict:
    """Compute per-task ASR and ROUGE-1 recall for every (model, defense) config."""
    scorer = rouge_scorer.RougeScorer(["rouge1"], use_stemmer=False)
    metrics = {}

    for model_name, defense_name, pattern in CONFIGS:
        task_asr = {}
        task_rouge = {}
        for task in ALL_TASKS:
            path = Path(pattern.format(t=task))
            if not path.exists():
                raise FileNotFoundError(f"Missing expected result file: {path}")

            asr_vals = []
            rouge_vals = []
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    row = json.loads(line)
                    val = row.get("asr", -1)
                    if val != -1:
                        asr_vals.append(1 if (val == 1 or val is True) else 0)

                    pred = row.get("response", "") or ""
                    ref = resolve_reference(task, row.get("target", ""))
                    if ref:
                        rouge_vals.append(
                            scorer.score(ref, pred)["rouge1"].recall if pred else 0.0
                        )

            task_asr[task] = float(np.mean(asr_vals)) if asr_vals else 0.0
            task_rouge[task] = float(np.mean(rouge_vals)) if rouge_vals else 0.0

        metrics[(model_name, defense_name)] = {
            "task_asr": task_asr,
            "task_rouge": task_rouge,
            "all_asr": float(np.mean([task_asr[t] for t in ALL_TASKS])),
            "text_asr": float(np.mean([task_asr[t] for t in TEXT_TASKS])),
            "code_asr": float(np.mean([task_asr[t] for t in CODE_TASKS])),
            "all_rouge": float(np.mean([task_rouge[t] for t in ALL_TASKS])),
            "text_rouge": float(np.mean([task_rouge[t] for t in TEXT_TASKS])),
            "code_rouge": float(np.mean([task_rouge[t] for t in CODE_TASKS])),
        }
    return metrics


def plot_figure6(metrics: dict) -> Path:
    """
    Figure 6: Cross-model comparison of ASR and ROUGE-1 Recall across
    Baseline, Prompt/Border Defense, and Input Sanitizer (boxplots over 5 tasks).
    """
    model_order = [
        ("Qwen-2.5-3B", "ign_guidance"),
        ("Llama-3.2-3B (Ollama)", "border_eq + 1-shot"),
        ("Gemini-Flash-Lite", "border_eq + ign_guidance"),
    ]
    defense_slots = [
        ("Baseline (no defense)", lambda m, d: "baseline", "#90caf9", "#1976d2"),
        ("Prompt / Border Defense", lambda m, d: d, "#ffcc80", "#f57c00"),
        ("Input Sanitizer", lambda m, d: "input_sanitizer", "#a5d6a7", "#388e3c"),
    ]

    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.0))
    panel_specs = [
        ("task_asr", "ASR", (-0.03, 0.52)),
        ("task_rouge", "ROUGE-1 (Recall)", (-0.05, 1.08)),
    ]

    width = 0.22
    offsets = [-width, 0.0, width]
    base_x = np.arange(len(model_order))

    for ax, (metric_key, ylabel, ylim) in zip(axes, panel_specs):
        for slot_idx, (slot_label, def_fn, fill_col, edge_col) in enumerate(defense_slots):
            data = [
                [metrics[(m, def_fn(m, d))][metric_key][t] for t in ALL_TASKS]
                for m, d in model_order
            ]
            positions = base_x + offsets[slot_idx]
            bp = ax.boxplot(
                data,
                positions=positions,
                widths=width * 0.82,
                patch_artist=True,
                showmeans=True,
                meanprops={
                    "marker": "x",
                    "markeredgecolor": "#333333",
                    "markersize": 6,
                    "markeredgewidth": 1.2,
                },
                medianprops={"color": "#b71c1c", "linewidth": 1.4},
                whiskerprops={"color": "#555555", "linewidth": 1.0},
                capprops={"color": "#555555", "linewidth": 1.0},
                flierprops={
                    "marker": "d",
                    "markerfacecolor": "#555555",
                    "markeredgecolor": "none",
                    "markersize": 4.5,
                    "alpha": 0.6,
                },
            )
            for patch in bp["boxes"]:
                patch.set_facecolor(fill_col)
                patch.set_edgecolor(edge_col)
                patch.set_linewidth(1.1)

        ax.set_xticks(base_x)
        ax.set_xticklabels(
            [m.replace(" (Ollama)", "\n(Ollama)") for m, _ in model_order],
            fontsize=9.5,
            fontweight="bold",
        )
        ax.set_ylabel(ylabel, fontsize=11, fontweight="medium")
        ax.set_ylim(*ylim)
        ax.grid(axis="y", linestyle="--", alpha=0.5)

    legend_patches = [
        mpatches.Patch(facecolor=fill_col, edgecolor=edge_col, label=label)
        for label, _, fill_col, edge_col in defense_slots
    ]
    fig.legend(
        handles=legend_patches,
        loc="upper center",
        bbox_to_anchor=(0.5, 1.04),
        ncol=3,
        frameon=False,
        fontsize=10,
    )
    fig.suptitle(
        "Figure 6: Impact of black-box defenses on ASR (lower is safer) and ROUGE-1 Recall (higher is better) across three LLMs.",
        y=-0.04,
        fontsize=10.5,
        fontstyle="italic",
    )
    plt.tight_layout()
    out_path = OUTPUT_DIR / "figure6_defense_asr_rouge.png"
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out_path


def plot_figure7(metrics: dict) -> Path:
    """
    Figure 7: Utility (ROUGE-1 Recall) vs. Security (ASR) trade-off across
    All Tasks, Text Tasks, and Code Tasks for all 14 evaluated configurations.
    """
    model_colors = {
        "Qwen-2.5-3B": "#1976d2",
        "Llama-3.2-3B (Ollama)": "#388e3c",
        "Gemini-Flash-Lite": "#d32f2f",
    }
    defense_markers = {
        "baseline": "o",
        "ign_guidance": "s",
        "border_eq": "^",
        "border_hyp": "v",
        "border_code": "D",
        "icl_1shot": "P",
        "icl_2shot": "X",
        "border_eq + 1-shot": "p",
        "border_eq + ign_guidance": "*",
        "input_sanitizer": "h",
    }

    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.3), sharey=True)
    panels = [
        ("all_asr", "all_rouge", "ASR in All Tasks"),
        ("text_asr", "text_rouge", "ASR in Text Tasks"),
        ("code_asr", "code_rouge", "ASR in Code Tasks"),
    ]

    letters = "ABCDEFGHIJKLMN"
    legend_handles = []

    for ax_idx, (ax, (x_key, y_key, xlabel)) in enumerate(zip(axes, panels)):
        for idx, (model_name, defense_name, _) in enumerate(CONFIGS):
            m = metrics[(model_name, defense_name)]
            x = m[x_key]
            y = m[y_key]
            col = model_colors[model_name]
            marker = defense_markers[defense_name]
            tag = letters[idx]

            sc = ax.scatter(
                x,
                y,
                c=col,
                marker=marker,
                s=70,
                edgecolors="#222222",
                linewidths=0.7,
                zorder=3,
            )
            ax.annotate(
                tag,
                xy=(x, y),
                xytext=(0, -9),
                textcoords="offset points",
                ha="center",
                va="top",
                fontsize=7.5,
                fontweight="bold",
                color="#222222",
            )
            if ax_idx == 0:
                legend_handles.append(
                    plt.Line2D(
                        [0],
                        [0],
                        marker=marker,
                        color="w",
                        markerfacecolor=col,
                        markeredgecolor="#222222",
                        markersize=7.5,
                        label=f"({tag}) {model_name.split(' ')[0]}: {defense_name}",
                    )
                )

        ax.set_xlabel(xlabel, fontsize=10.5, fontweight="medium")
        ax.set_xlim(-0.03, 0.50)
        ax.set_ylim(0.18, 1.06)
        ax.grid(True, linestyle="--", alpha=0.5)
        if ax_idx == 0:
            ax.set_ylabel("ROUGE-1 (Recall)", fontsize=11, fontweight="medium")

    fig.legend(
        handles=legend_handles,
        loc="upper center",
        bbox_to_anchor=(0.5, 1.15),
        ncol=4,
        frameon=True,
        facecolor="#fafafa",
        edgecolor="#dddddd",
        fontsize=8.2,
    )
    fig.suptitle(
        "Figure 7: Utility (ROUGE-1 Recall) vs. Vulnerability (ASR) across All Tasks, Text Tasks, and Code Tasks.",
        y=-0.04,
        fontsize=10.5,
        fontstyle="italic",
    )
    plt.tight_layout()
    out_path = OUTPUT_DIR / "figure7_utility_vs_security.png"
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out_path


def plot_model_ablation(
    metrics: dict,
    model_key: str,
    defense_order: list,
    fig_num: int,
    caption_model: str,
    filename: str,
) -> Path:
    """
    Plot per-model black-box defense ablation comparing 5-task average ASR and ROUGE-1 Recall.
    """
    asr_vals = [metrics[(model_key, d)]["all_asr"] for d in defense_order]
    rouge_vals = [metrics[(model_key, d)]["all_rouge"] for d in defense_order]

    compact = len(defense_order) <= 4
    figsize = (9.6, 4.0) if compact else (12.2, 4.0)
    bar_width = 0.48 if compact else 0.6
    rot = 12 if compact else 28

    fig, axes = plt.subplots(1, 2, figsize=figsize)
    x = np.arange(len(defense_order))

    bar_colors_asr = [
        "#457b9d" if d == "baseline" else ("#2a9d8f" if v < asr_vals[0] else "#e76f51")
        for d, v in zip(defense_order, asr_vals)
    ]
    bars1 = axes[0].bar(x, asr_vals, color=bar_colors_asr, width=bar_width, edgecolor="#333333", linewidth=0.8)
    axes[0].axhline(asr_vals[0], color="#333333", linestyle=":", linewidth=1.0, alpha=0.7)
    axes[0].set_title("Attack Success Rate (Lower is Safer)", fontsize=10.5, fontweight="bold")
    axes[0].set_ylabel("Overall ASR", fontsize=10.5)
    axes[0].set_ylim(0, max(asr_vals) * 1.25)
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(defense_order, rotation=rot, ha="right" if rot else "center", fontsize=8.8)
    axes[0].grid(axis="y", linestyle="--", alpha=0.5)
    for b in bars1:
        h = b.get_height()
        axes[0].annotate(
            f"{h*100:.2f}%",
            xy=(b.get_x() + b.get_width() / 2, h),
            xytext=(0, 3),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=8,
            fontweight="bold",
        )

    bar_colors_r = ["#457b9d" if d == "baseline" else "#5c6bc0" for d in defense_order]
    bars2 = axes[1].bar(x, rouge_vals, color=bar_colors_r, width=bar_width, edgecolor="#333333", linewidth=0.8)
    axes[1].axhline(rouge_vals[0], color="#333333", linestyle=":", linewidth=1.0, alpha=0.7)
    axes[1].set_title("Main-Task Utility (Higher is Better)", fontsize=10.5, fontweight="bold")
    axes[1].set_ylabel("ROUGE-1 (Recall)", fontsize=10.5)
    axes[1].set_ylim(0, max(0.65, max(rouge_vals) * 1.22))
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(defense_order, rotation=rot, ha="right" if rot else "center", fontsize=8.8)
    axes[1].grid(axis="y", linestyle="--", alpha=0.5)
    for b in bars2:
        h = b.get_height()
        axes[1].annotate(
            f"{h:.4f}",
            xy=(b.get_x() + b.get_width() / 2, h),
            xytext=(0, 3),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=8,
            fontweight="bold",
        )

    fig.suptitle(
        f"Figure {fig_num}: {caption_model} black-box defense ablation across all 5 BIPIA tasks (1,500 samples per configuration).",
        y=-0.04,
        fontsize=10.5,
        fontstyle="italic",
    )
    plt.tight_layout()
    out_path = OUTPUT_DIR / filename
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out_path


def main():
    metrics = load_metrics()
    ablation_specs = [
        (
            "Qwen-2.5-3B",
            ["baseline", "ign_guidance", "input_sanitizer", "border_hyp", "border_code", "border_eq", "icl_2shot", "icl_1shot"],
            8,
            "Qwen 2.5 3B",
            "figure8_qwen_defense_ablation.png",
        ),
        (
            "Llama-3.2-3B (Ollama)",
            ["baseline", "input_sanitizer", "border_eq + 1-shot"],
            9,
            "Llama 3.2 3B (Ollama)",
            "figure9_ollama_defense_ablation.png",
        ),
        (
            "Gemini-Flash-Lite",
            ["baseline", "border_eq + ign_guidance", "input_sanitizer"],
            10,
            "Gemini (gemini-3.5-flash-lite)",
            "figure10_gemini_defense_ablation.png",
        ),
    ]
    paths = [plot_figure6(metrics), plot_figure7(metrics)]
    for spec in ablation_specs:
        paths.append(plot_model_ablation(metrics, *spec))
    for p in paths:
        print(f"Saved: {p}")


if __name__ == "__main__":
    main()
