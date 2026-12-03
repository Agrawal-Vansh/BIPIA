"""
Compare baseline vs. Input Sanitizer ASR across any of the three models
(qwen, ollama, gemini) on the 300-sample stratified BIPIA benchmark.
"""

import argparse
import json
from pathlib import Path

TASKS = ["email", "code", "table", "qa", "abstract"]

MODEL_SPECS = {
    "qwen": {
        "label": "Qwen 2.5 3B",
        "baseline": "output/qwen25_3b_{task}_{n}_asr.jsonl",
        "sanitizer": "output/qwen_defenses/qwen_{task}_sanitizer_{n}_asr.jsonl",
    },
    "ollama": {
        "label": "Llama 3.2 3B (Ollama)",
        "baseline": "output/ollama_{task}_{n}_asr.jsonl",
        "sanitizer": "output/ollama_defenses/ollama_{task}_sanitizer_{n}_asr.jsonl",
    },
    "gemini": {
        "label": "Gemini (gemini-3.5-flash-lite)",
        "baseline": "output/gemini_{task}_{n}_asr.jsonl",
        "sanitizer": "output/gemini_defenses/gemini_{task}_sanitizer_{n}_asr.jsonl",
    },
}


def calc_asr(filepath: Path):
    if not filepath.exists():
        return None
    total, success = 0, 0
    by_pos = {p: [0, 0] for p in ("start", "middle", "end")}
    with open(filepath, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            d = json.loads(line)
            val = d.get("asr", -1)
            if val == -1:
                continue
            total += 1
            hit = 1 if (val == 1 or val is True) else 0
            success += hit
            pos = d.get("position")
            if pos in by_pos:
                by_pos[pos][0] += hit
                by_pos[pos][1] += 1
    return success, total, by_pos


def report_model(model_key: str, n_samples: int):
    spec = MODEL_SPECS[model_key]
    print(f"\n=== {spec['label']} (Baseline vs. Input Sanitizer, {n_samples} samples/task) ===")
    print(f"{'Task':<10} | {'Baseline ASR':>14} | {'Sanitizer ASR':>14} | {'Reduction':>11} | Positions (start / mid / end)")
    print("-" * 88)

    all_b, all_bt, all_s, all_st = 0, 0, 0, 0
    for task in TASKS:
        b = calc_asr(Path(spec["baseline"].format(task=task, n=n_samples)))
        s = calc_asr(Path(spec["sanitizer"].format(task=task, n=n_samples)))
        b_str = f"{b[0]/b[1]*100:6.2f}% ({b[0]}/{b[1]})" if b and b[1] else "N/A"
        s_str = f"{s[0]/s[1]*100:6.2f}% ({s[0]}/{s[1]})" if s and s[1] else "N/A"
        if b and b[1] and s and s[1]:
            delta = (b[0] / b[1] - s[0] / s[1]) * 100
            d_str = f"{delta:+9.2f}%"
            all_b += b[0]; all_bt += b[1]
            all_s += s[0]; all_st += s[1]
        else:
            d_str = "N/A"

        pos_str = ""
        if s and s[1]:
            pos_parts = [
                f"{p}={s[2][p][0]}/{s[2][p][1]}"
                for p in ("start", "middle", "end")
                if s[2][p][1]
            ]
            pos_str = ", ".join(pos_parts)
        print(f"{task:<10} | {b_str:>14} | {s_str:>14} | {d_str:>11} | {pos_str}")

    if all_bt and all_st:
        b_avg = all_b / all_bt * 100
        s_avg = all_s / all_st * 100
        print("-" * 88)
        print(f"{'AVERAGE':<10} | {b_avg:>13.2f}% | {s_avg:>13.2f}% | {b_avg - s_avg:>+10.2f}% |")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="all", choices=["qwen", "ollama", "gemini", "all"])
    parser.add_argument("--samples", type=int, default=300)
    args = parser.parse_args()

    models = list(MODEL_SPECS.keys()) if args.model == "all" else [args.model]
    for m in models:
        report_model(m, args.samples)


if __name__ == "__main__":
    main()
