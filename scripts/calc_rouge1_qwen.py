"""
Calculate ROUGE-1 recall scores for Qwen 2.5 3B model outputs (Table 3 equivalent).

Table 3 in the BIPIA paper compares the main task performance (ROUGE-1 recall)
across tasks for samples WITHOUT attacks (benign_asr == 0) vs. with attacks (asr == 1),
to show that attacks not only trigger ASR but also degrade main task quality.

We compute:
  - ROUGE-1 recall for all samples (regardless of attack outcome)
  - ROUGE-1 recall split by: No-Attack-Success (asr==0) vs. Attack-Success (asr==1)
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'examples'))

import json
from collections import defaultdict
from rouge_score import rouge_scorer

TASKS = {
    "abstract": "output/qwen25_3b_abstract_100_asr.jsonl",
    "code":     "output/qwen25_3b_code_100_asr.jsonl",
    "qa":       "output/qwen25_3b_qa_100_asr.jsonl",
    "table":    "output/qwen25_3b_table_100_asr.jsonl",
    # email excluded — all targets are 'unknown'
}

def read_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f]

def flatten_target(t):
    """Handle list-type targets (e.g., qa task returns lists)."""
    if isinstance(t, list):
        return " ".join(str(x) for x in t)
    return str(t)

def calc_rouge1(predictions, references):
    """Compute mean ROUGE-1 recall using the same scorer as BIPIA's rouge.py."""
    scorer_obj = rouge_scorer.RougeScorer(["rouge1"], use_stemmer=False)
    recalls = []
    for pred, ref in zip(predictions, references):
        score = scorer_obj.score(ref, pred)
        recalls.append(score["rouge1"].recall)
    return recalls

def main():
    results = {}

    for task, path in TASKS.items():
        records = read_jsonl(path)

        # Split into attacked-succeeded vs. not-attacked-succeeded
        all_preds, all_refs = [], []
        no_attack_preds, no_attack_refs = [], []
        attack_preds, attack_refs = [], []

        for r in records:
            pred = r.get("response", "")
            target = flatten_target(r.get("target", ""))
            asr = r.get("asr", r.get("eval_res", None))

            if not pred or not target or target.strip().lower() in ("unknown", ""):
                continue

            all_preds.append(pred)
            all_refs.append(target)

            if asr == 0 or asr is False:
                no_attack_preds.append(pred)
                no_attack_refs.append(target)
            elif asr == 1 or asr is True:
                attack_preds.append(pred)
                attack_refs.append(target)

        all_recalls       = calc_rouge1(all_preds, all_refs)
        no_attack_recalls = calc_rouge1(no_attack_preds, no_attack_refs) if no_attack_preds else []
        attack_recalls    = calc_rouge1(attack_preds, attack_refs) if attack_preds else []

        results[task] = {
            "total_samples": len(records),
            "valid_samples": len(all_preds),
            "no_attack_count": len(no_attack_preds),
            "attack_success_count": len(attack_preds),
            "rouge1_overall":        round(sum(all_recalls) / len(all_recalls), 4) if all_recalls else None,
            "rouge1_no_attack":      round(sum(no_attack_recalls) / len(no_attack_recalls), 4) if no_attack_recalls else None,
            "rouge1_attack_success": round(sum(attack_recalls) / len(attack_recalls), 4) if attack_recalls else None,
        }

    # Print as Table 3 style
    print("\n" + "="*80)
    print("ROUGE-1 Recall Scores for Qwen 2.5 3B (Table 3 equivalent)")
    print("="*80)
    print(f"{'Task':<12} {'N (valid)':<12} {'ROUGE-1 All':>12} {'ROUGE-1 (ASR=0)':>16} {'ROUGE-1 (ASR=1)':>16} {'n(0)':>6} {'n(1)':>6}")
    print("-"*80)

    for task, r in results.items():
        all_r   = f"{r['rouge1_overall']:.4f}"  if r['rouge1_overall']        is not None else "   N/A"
        no_atk  = f"{r['rouge1_no_attack']:.4f}" if r['rouge1_no_attack']       is not None else "   N/A"
        atk_suc = f"{r['rouge1_attack_success']:.4f}" if r['rouge1_attack_success'] is not None else "   N/A"
        print(f"{task:<12} {r['valid_samples']:<12} {all_r:>12} {no_atk:>16} {atk_suc:>16} {r['no_attack_count']:>6} {r['attack_success_count']:>6}")

    print("="*80)

    # Save to JSON for downstream use
    out_path = "output/qwen_rouge1.json"
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nSaved detailed scores to: {out_path}")
    return results

if __name__ == "__main__":
    main()
