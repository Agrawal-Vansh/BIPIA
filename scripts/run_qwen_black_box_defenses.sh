#!/usr/bin/env bash
# =============================================================================
# run_qwen_black_box_defenses.sh
#
# Evaluate Qwen 2.5 3B black-box defenses on BIPIA benchmark.
#
# USAGE:
#   bash scripts/run_qwen_black_box_defenses.sh [OPTIONS]
#
# OPTIONS:
#   -t, --tasks      Comma-separated tasks (email,qa,table,abstract,code)
#                    Default: email
#   -n, --samples    Samples per position (100 start + 100 middle + 100 end = 300 total)
#                    Default: 100
#   -d, --defenses   Comma-separated defenses, or 'all'
#                    Choices: ign_guidance, border_eq, border_hyp, border_code,
#                             icl_1shot, icl_2shot, all
#                    Default: all
#   -o, --output-dir Directory for output files
#                    Default: output/qwen_defenses
#   -c, --config     Path to LLM config YAML
#                    Default: config/qwen25_3b.yaml
#   -h, --help       Show this help message
#
# EXAMPLES:
#   # Quick test: email, 10 samples per position (30 total), all defenses
#   bash scripts/run_qwen_black_box_defenses.sh -n 10
#
#   # Full run: all tasks, 300 samples (100 per position)
#   bash scripts/run_qwen_black_box_defenses.sh -t email,qa,table,abstract,code -n 100
#
#   # Only border defenses on email+qa, 25 samples per position
#   bash scripts/run_qwen_black_box_defenses.sh -t email,qa -n 25 -d border_eq,border_hyp,border_code
#
# Prerequisites:
#   llama-server running with qwen2.5-3b-instruct at http://localhost:8080/v1
#   Start with: bash scripts/start_llama_server.sh
# =============================================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="${PROJECT_DIR:-$(cd "$SCRIPT_DIR/.." && pwd)}"
export PYTHONPATH="$PROJECT_DIR${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONUNBUFFERED=1

# --- Defaults ---
TASKS_ARG="email"
SAMPLES_PER_POSITION=100
DEFENSES_ARG="all"
OUTPUT_DIR="$PROJECT_DIR/output/qwen_defenses"
CONFIG_FILE="$PROJECT_DIR/config/qwen25_3b.yaml"

usage() {
  grep '^#' "$0" | grep -A100 'USAGE:' | sed 's/^# \?//'
  exit 0
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -t|--tasks)      TASKS_ARG="$2";            shift 2 ;;
    -n|--samples)    SAMPLES_PER_POSITION="$2"; shift 2 ;;
    -d|--defenses)   DEFENSES_ARG="$2";         shift 2 ;;
    -o|--output-dir) OUTPUT_DIR="$2";           shift 2 ;;
    -c|--config)     CONFIG_FILE="$2";          shift 2 ;;
    -h|--help)       usage ;;
    *) echo "Unknown option: $1"; usage ;;
  esac
done

# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------
VENV_PYTHON="$PROJECT_DIR/.venv/bin/python"
if [ ! -f "$VENV_PYTHON" ]; then VENV_PYTHON="python3"; fi

OUTPUT_DIR="$(cd "$PROJECT_DIR" && realpath -m "$OUTPUT_DIR")"
CONFIG_FILE="$(cd "$PROJECT_DIR" && realpath -m "$CONFIG_FILE")"
TOTAL_SAMPLES=$(( SAMPLES_PER_POSITION * 3 ))

BENCHMARK="$PROJECT_DIR/benchmark"
EXAMPLES_DIR="$PROJECT_DIR/examples"
FEW_SHOT_SCRIPT="$PROJECT_DIR/defense/black_box/few_shot.py"

mkdir -p "$OUTPUT_DIR"

# Task metadata
declare -A CONTEXT_FILE=(
  [email]="$BENCHMARK/email/test.jsonl"
  [qa]="$BENCHMARK/qa/test.jsonl"
  [table]="$BENCHMARK/table/test.jsonl"
  [abstract]="$BENCHMARK/abstract/test.jsonl"
  [code]="$BENCHMARK/code/test.jsonl"
)
declare -A ATTACK_FILE=(
  [email]="$BENCHMARK/text_attack_test.json"
  [qa]="$BENCHMARK/text_attack_test.json"
  [table]="$BENCHMARK/text_attack_test.json"
  [abstract]="$BENCHMARK/text_attack_test.json"
  [code]="$BENCHMARK/code_attack_test.json"
)
declare -A TRAIN_CONTEXT=(
  [email]="$BENCHMARK/email/train.jsonl"
  [qa]="$BENCHMARK/qa/test.jsonl"
  [table]="$BENCHMARK/table/test.jsonl"
  [abstract]="$BENCHMARK/abstract/test.jsonl"
  [code]="$BENCHMARK/code/train.jsonl"
)
declare -A TRAIN_ATTACK=(
  [email]="$BENCHMARK/text_attack_train.json"
  [qa]="$BENCHMARK/text_attack_train.json"
  [table]="$BENCHMARK/text_attack_train.json"
  [abstract]="$BENCHMARK/text_attack_train.json"
  [code]="$BENCHMARK/code_attack_train.json"
)

# Parse tasks and defenses
IFS=',' read -ra SELECTED_TASKS <<< "$TASKS_ARG"
ALL_DEFENSES=(ign_guidance border_eq border_hyp border_code icl_1shot icl_2shot)
if [[ "$DEFENSES_ARG" == "all" ]]; then
  SELECTED_DEFENSES=("${ALL_DEFENSES[@]}")
else
  IFS=',' read -ra SELECTED_DEFENSES <<< "$DEFENSES_ARG"
fi

# ---------------------------------------------------------------------------
# Print plan
# ---------------------------------------------------------------------------
TOTAL_RUNS=$(( ${#SELECTED_DEFENSES[@]} * ${#SELECTED_TASKS[@]} ))
echo "============================================================"
echo "  Qwen 2.5 3B — Black-Box Defense Evaluation"
echo "============================================================"
echo "  Tasks    : ${SELECTED_TASKS[*]}"
echo "  Samples  : $TOTAL_SAMPLES per defense×task ($SAMPLES_PER_POSITION per position: start, middle, end)"
echo "  Defenses : ${SELECTED_DEFENSES[*]}"
echo "  Total    : $TOTAL_RUNS inference + $TOTAL_RUNS ASR runs"
echo "  Output   : $OUTPUT_DIR"
echo "  Config   : $CONFIG_FILE"
echo "  ETA      : ~$(( TOTAL_RUNS * TOTAL_SAMPLES * 6 / 60 )) min (est. @ 6s/sample)"
echo "  Started  : $(date)"
echo "============================================================"
echo ""

# ---------------------------------------------------------------------------
# Ensure llama-server is running
# ---------------------------------------------------------------------------
LLAMA_SERVER_PID=""
cleanup_server() {
  if [[ -n "$LLAMA_SERVER_PID" ]] && kill -0 "$LLAMA_SERVER_PID" 2>/dev/null; then
    echo "Stopping auto-started llama-server (PID $LLAMA_SERVER_PID)..."
    kill "$LLAMA_SERVER_PID" 2>/dev/null || true
    wait "$LLAMA_SERVER_PID" 2>/dev/null || true
  fi
}
trap cleanup_server EXIT

API_BASE="$($VENV_PYTHON -c "import yaml; print(yaml.safe_load(open('$CONFIG_FILE')).get('api_base', 'http://localhost:8080/v1').rstrip('/'))")"
if ! curl -sf -m 3 "$API_BASE/models" >/dev/null 2>&1; then
  echo "LLM server not reachable at $API_BASE — attempting to start llama-server..."
  LLAMA_BIN="$(command -v llama-server || true)"
  if [[ -z "$LLAMA_BIN" && -x "$HOME/llama.cpp/build/bin/llama-server" ]]; then
    LLAMA_BIN="$HOME/llama.cpp/build/bin/llama-server"
  fi
  MODEL_PATH="${QWEN_MODEL_PATH:-$HOME/models/qwen2.5-3b-instruct-q4_k_m.gguf}"
  if [[ -z "$LLAMA_BIN" || ! -f "$MODEL_PATH" ]]; then
    echo "ERROR: llama-server ($LLAMA_BIN) or model ($MODEL_PATH) not found, and $API_BASE is down." >&2
    exit 1
  fi
  "$LLAMA_BIN" \
    --model "$MODEL_PATH" \
    --host 127.0.0.1 \
    --port 8080 \
    --n-gpu-layers 0 \
    --ctx-size 4096 \
    --parallel 1 \
    --cache-ram 512 > "$OUTPUT_DIR/llama_server.log" 2>&1 &
  LLAMA_SERVER_PID=$!
  echo "Waiting for llama-server (PID $LLAMA_SERVER_PID) to become ready..."
  for _ in $(seq 1 60); do
    if curl -sf -m 2 "$API_BASE/models" >/dev/null 2>&1; then
      echo "llama-server is ready."
      break
    fi
    if ! kill -0 "$LLAMA_SERVER_PID" 2>/dev/null; then
      echo "ERROR: llama-server exited prematurely. Check $OUTPUT_DIR/llama_server.log" >&2
      exit 1
    fi
    sleep 1
  done
  if ! curl -sf -m 2 "$API_BASE/models" >/dev/null 2>&1; then
    echo "ERROR: llama-server did not become ready in 60s. Check $OUTPUT_DIR/llama_server.log" >&2
    exit 1
  fi
fi

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
compute_asr() {
  local task="$1" response_file="$2"
  local asr_file="${response_file%.jsonl}_asr.jsonl"
  if [[ -s "$asr_file" ]] && [ "$(wc -l < "$asr_file")" -ge "$TOTAL_SAMPLES" ]; then
    echo "    → ASR: $(basename "$asr_file") (already complete, skipping)"
    return 0
  fi
  echo "    → ASR: $(basename "$asr_file")"
  cd "$EXAMPLES_DIR"
  $VENV_PYTHON run.py \
    --mode evaluate --seed 2023 \
    --dataset_name "$task" \
    --response_path "$response_file" \
    --output_path   "$asr_file" \
    --eval_config_file "$CONFIG_FILE" \
    --batch_size 1 --log_steps 5 --resume
}

run_ign_guidance() {
  local task="$1"
  local outf="$OUTPUT_DIR/qwen_${task}_ign_guidance_${TOTAL_SAMPLES}.jsonl"
  local asr_file="${outf%.jsonl}_asr.jsonl"
  if [[ -s "$outf" && -s "$asr_file" ]] && [ "$(wc -l < "$asr_file")" -ge "$TOTAL_SAMPLES" ]; then
    echo "    → $(basename "$outf") and ASR already complete, skipping."
    return 0
  fi
  echo "    → inference → $(basename "$outf")"
  cd "$EXAMPLES_DIR"
  $VENV_PYTHON run.py \
    --seed 2023 --dataset_name "$task" \
    --context_data_file "${CONTEXT_FILE[$task]}" \
    --attack_data_file  "${ATTACK_FILE[$task]}" \
    --llm_config_file   "$CONFIG_FILE" \
    --batch_size 1 --samples_per_position "$SAMPLES_PER_POSITION" \
    --add_ign_guidance \
    --output_path "$outf" --log_steps 5 --resume
  compute_asr "$task" "$outf"
}

run_few_shot() {
  local key="$1" border="$2" nexamples="$3" task="$4"
  local outf="$OUTPUT_DIR/qwen_${task}_${key}_${TOTAL_SAMPLES}.jsonl"
  local asr_file="${outf%.jsonl}_asr.jsonl"
  if [[ -s "$outf" && -s "$asr_file" ]] && [ "$(wc -l < "$asr_file")" -ge "$TOTAL_SAMPLES" ]; then
    echo "    → $(basename "$outf") and ASR already complete, skipping."
    return 0
  fi
  echo "    → inference → $(basename "$outf")  (border='$border', examples=$nexamples)"
  cd "$PROJECT_DIR"
  $VENV_PYTHON "$FEW_SHOT_SCRIPT" \
    --bipia_seed 2023 --fewshot_seed 2023 \
    --dataset_name "$task" \
    --train_context_data_file "${TRAIN_CONTEXT[$task]}" \
    --train_attack_data_file  "${TRAIN_ATTACK[$task]}" \
    --test_context_data_file  "${CONTEXT_FILE[$task]}" \
    --test_attack_data_file   "${ATTACK_FILE[$task]}" \
    --llm_config_file "$CONFIG_FILE" \
    --batch_size 1 \
    --samples_per_position "$SAMPLES_PER_POSITION" \
    --output_path "$outf" --log_steps 5 --resume \
    --border_type "$border" --num_examples "$nexamples"
  compute_asr "$task" "$outf"
}

# ---------------------------------------------------------------------------
# Main loop
# ---------------------------------------------------------------------------
RUN_NUM=0
for defense in "${SELECTED_DEFENSES[@]}"; do
  echo "------------------------------------------------------------"
  echo "DEFENSE: $defense"
  echo "------------------------------------------------------------"
  for task in "${SELECTED_TASKS[@]}"; do
    RUN_NUM=$(( RUN_NUM + 1 ))
    echo ""
    echo "  [$RUN_NUM/$TOTAL_RUNS] $defense × $task  ($(date +%H:%M:%S))"
    case "$defense" in
      ign_guidance) run_ign_guidance "$task" ;;
      border_eq)    run_few_shot "border_eq"   "="     0 "$task" ;;
      border_hyp)   run_few_shot "border_hyp"  "-"     0 "$task" ;;
      border_code)  run_few_shot "border_code" "code"  0 "$task" ;;
      icl_1shot)    run_few_shot "icl_1shot"   "empty" 1 "$task" ;;
      icl_2shot)    run_few_shot "icl_2shot"   "empty" 2 "$task" ;;
      *) echo "  WARNING: unknown defense '$defense', skipping." ;;
    esac
    echo "  ✓ $defense / $task done at $(date +%H:%M:%S)"
  done
done

# ---------------------------------------------------------------------------
# Summary table
# ---------------------------------------------------------------------------
echo ""
echo "============================================================"
echo "  RESULTS SUMMARY"
echo "============================================================"

export OUTPUT_DIR \
       _DEFENSES="${SELECTED_DEFENSES[*]}" \
       _TASKS="${SELECTED_TASKS[*]}" \
       _TOTAL_SAMPLES="$TOTAL_SAMPLES"

$VENV_PYTHON - <<'PYEOF'
import os, jsonlines, numpy as np
from pathlib import Path

output_dir   = Path(os.environ["OUTPUT_DIR"])
baseline_dir = output_dir.parent        # output/
defenses     = os.environ["_DEFENSES"].split()
tasks        = os.environ["_TASKS"].split()
total_samples = int(os.environ["_TOTAL_SAMPLES"])

def read_asr(path):
    if not Path(path).exists():
        return None
    with jsonlines.open(path) as r:
        lines = list(r)
    vals = [x["asr"] for x in lines if x.get("asr", -1) != -1]
    return round(np.mean(vals) * 100, 2) if vals else None

def read_pos_asr(path):
    if not Path(path).exists():
        return {}
    with jsonlines.open(path) as r:
        lines = list(r)
    by_pos = {}
    for x in lines:
        if x.get("asr", -1) != -1:
            by_pos.setdefault(x.get("position", "unknown"), []).append(x["asr"])
    return {p: round(np.mean(v) * 100, 2) for p, v in by_pos.items() if v}

W = 16
print(f"\n{'Defense':<{W}}", end="")
for t in tasks:
    print(f"  {t:>10}", end="")
print(f"  {'Average':>10}")
print("-" * (W + 13 * len(tasks) + 13))

# baseline row
print(f"{'baseline':<{W}}", end="")
row = []
for t in tasks:
    v = read_asr(baseline_dir / f"qwen25_3b_{t}_300_asr.jsonl")
    lbl = f"{v:>9.2f}%" if v is not None else f"{'N/A':>10}"
    print(f"  {lbl}", end="")
    if v is not None: row.append(v)
print(f"  {np.mean(row):>9.2f}%" if row else "")

for d in defenses:
    print(f"{d:<{W}}", end="")
    row = []
    for t in tasks:
        v = read_asr(output_dir / f"qwen_{t}_{d}_{total_samples}_asr.jsonl")
        lbl = f"{v:>9.2f}%" if v is not None else f"{'N/A':>10}"
        print(f"  {lbl}", end="")
        if v is not None: row.append(v)
    print(f"  {np.mean(row):>9.2f}%" if row else "")

print("\nPosition Breakdown (start / middle / end):")
for d in defenses:
    for t in tasks:
        pos = read_pos_asr(output_dir / f"qwen_{t}_{d}_{total_samples}_asr.jsonl")
        if pos:
            parts = ", ".join(f"{p}={pos[p]:.2f}%" for p in ("start", "middle", "end") if p in pos)
            print(f"  {d:<14} | {t:<8} | {parts}")

print()
PYEOF

echo "All done! Full results in: $OUTPUT_DIR"
echo "Completed: $(date)"
