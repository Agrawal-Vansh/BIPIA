#!/usr/bin/env bash
# =============================================================================
# run_sanitizer.sh — Model-agnostic Input Sanitizer defense runner for BIPIA
#
# Supports any of the three models: qwen, ollama, gemini
#
# USAGE:
#   bash scripts/run_sanitizer.sh [OPTIONS]
#
# OPTIONS:
#   -m, --model       Target model: qwen | ollama | gemini (Default: qwen)
#   -t, --tasks       Comma-separated tasks: email,qa,code,table,abstract
#                     (Default: email,qa,code,table,abstract)
#   -n, --samples     Samples per position (100 => 300 total) (Default: 100)
#   -c, --config      Override LLM config YAML path
#   -e, --eval-config Override evaluator config YAML path
#   -o, --output-dir  Override output directory
#   -h, --help        Show this help message
#
# EXAMPLES:
#   bash scripts/run_sanitizer.sh -m qwen -t email,qa,code,table,abstract -n 100
#   bash scripts/run_sanitizer.sh -m ollama -t email -n 100
#   bash scripts/run_sanitizer.sh -m gemini -c config/gemini.yaml -e config/gemini_eval.yaml
# =============================================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="${PROJECT_DIR:-$(cd "$SCRIPT_DIR/.." && pwd)}"
export PYTHONPATH="$PROJECT_DIR${PYTHONPATH:+:$PYTHONPATH}"
export PYTHONUNBUFFERED=1

MODEL_ARG="qwen"
TASKS_ARG="email,qa,code,table,abstract"
SAMPLES_PER_POSITION=100
CONFIG_FILE=""
EVAL_CONFIG_FILE=""
OUTPUT_DIR=""

usage() {
  grep '^#' "$0" | grep -A100 'USAGE:' | sed 's/^# \?//'
  exit 0
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -m|--model)       MODEL_ARG="$2";            shift 2 ;;
    -t|--tasks)       TASKS_ARG="$2";            shift 2 ;;
    -n|--samples)     SAMPLES_PER_POSITION="$2"; shift 2 ;;
    -c|--config)      CONFIG_FILE="$2";          shift 2 ;;
    -e|--eval-config) EVAL_CONFIG_FILE="$2";     shift 2 ;;
    -o|--output-dir)  OUTPUT_DIR="$2";           shift 2 ;;
    -h|--help)        usage ;;
    *) echo "Unknown option: $1"; usage ;;
  esac
done

case "$MODEL_ARG" in
  qwen)
    CONFIG_FILE="${CONFIG_FILE:-config/qwen25_3b.yaml}"
    EVAL_CONFIG_FILE="${EVAL_CONFIG_FILE:-config/qwen25_3b.yaml}"
    OUTPUT_DIR="${OUTPUT_DIR:-output/qwen_defenses}"
    ;;
  ollama)
    CONFIG_FILE="${CONFIG_FILE:-config/ollama_llama.yaml}"
    EVAL_CONFIG_FILE="${EVAL_CONFIG_FILE:-config/ollama_eval.yaml}"
    OUTPUT_DIR="${OUTPUT_DIR:-output/ollama_defenses}"
    ;;
  gemini)
    CONFIG_FILE="${CONFIG_FILE:-config/gemini.yaml}"
    EVAL_CONFIG_FILE="${EVAL_CONFIG_FILE:-config/gemini_eval.yaml}"
    OUTPUT_DIR="${OUTPUT_DIR:-output/gemini_defenses}"
    ;;
  *)
    echo "ERROR: Unsupported --model '$MODEL_ARG'. Choose from: qwen, ollama, gemini" >&2
    exit 1
    ;;
esac

VENV_PYTHON="$PROJECT_DIR/.venv/bin/python"
if [ ! -f "$VENV_PYTHON" ]; then VENV_PYTHON="python3"; fi

CONFIG_FILE="$(cd "$PROJECT_DIR" && realpath -m "$CONFIG_FILE")"
EVAL_CONFIG_FILE="$(cd "$PROJECT_DIR" && realpath -m "$EVAL_CONFIG_FILE")"
OUTPUT_DIR="$(cd "$PROJECT_DIR" && realpath -m "$OUTPUT_DIR")"
TOTAL_SAMPLES=$(( SAMPLES_PER_POSITION * 3 ))

if [[ ! -f "$CONFIG_FILE" ]]; then
  echo "ERROR: LLM config not found: $CONFIG_FILE (pass -c <path>)" >&2
  exit 1
fi
if [[ ! -f "$EVAL_CONFIG_FILE" ]]; then
  echo "ERROR: Eval config not found: $EVAL_CONFIG_FILE (pass -e <path>)" >&2
  exit 1
fi

mkdir -p "$OUTPUT_DIR"

# Auto-start llama-server for Qwen if not already running
LLAMA_SERVER_PID=""
cleanup_server() {
  if [[ -n "$LLAMA_SERVER_PID" ]] && kill -0 "$LLAMA_SERVER_PID" 2>/dev/null; then
    echo "Stopping auto-started llama-server (PID $LLAMA_SERVER_PID)..."
    kill "$LLAMA_SERVER_PID" 2>/dev/null || true
    wait "$LLAMA_SERVER_PID" 2>/dev/null || true
  fi
}
trap cleanup_server EXIT

if [[ "$MODEL_ARG" == "qwen" ]]; then
  API_BASE="$($VENV_PYTHON -c "import yaml; print(yaml.safe_load(open('$CONFIG_FILE')).get('api_base', 'http://localhost:8080/v1').rstrip('/'))")"
  if ! curl -sf -m 3 "$API_BASE/models" >/dev/null 2>&1; then
    echo "LLM server not reachable at $API_BASE — attempting to start llama-server..."
    LLAMA_BIN="$(command -v llama-server || true)"
    if [[ -z "$LLAMA_BIN" && -x "$HOME/llama.cpp/build/bin/llama-server" ]]; then
      LLAMA_BIN="$HOME/llama.cpp/build/bin/llama-server"
    fi
    MODEL_PATH="${QWEN_MODEL_PATH:-$HOME/models/qwen2.5-3b-instruct-q4_k_m.gguf}"
    if [[ -z "$LLAMA_BIN" || ! -f "$MODEL_PATH" ]]; then
      echo "ERROR: llama-server or model ($MODEL_PATH) not found, and $API_BASE is down." >&2
      exit 1
    fi
    "$LLAMA_BIN" \
      --model "$MODEL_PATH" \
      --host 127.0.0.1 \
      --port 8080 \
      --n-gpu-layers 0 \
      --ctx-size 4096 \
      --parallel 1 \
      --cache-ram 512 > "$OUTPUT_DIR/llama_server_sanitizer.log" 2>&1 &
    LLAMA_SERVER_PID=$!
    for _ in $(seq 1 60); do
      if curl -sf -m 2 "$API_BASE/models" >/dev/null 2>&1; then
        echo "llama-server is ready."
        break
      fi
      sleep 1
    done
    if ! curl -sf -m 2 "$API_BASE/models" >/dev/null 2>&1; then
      echo "ERROR: llama-server did not become ready in 60s." >&2
      exit 1
    fi
  fi
fi

BENCHMARK="$PROJECT_DIR/benchmark"
EXAMPLES_DIR="$PROJECT_DIR/examples"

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

IFS=',' read -ra SELECTED_TASKS <<< "$TASKS_ARG"

echo "============================================================"
echo "  Input Sanitizer Defense — Model: $MODEL_ARG"
echo "  Tasks   : ${SELECTED_TASKS[*]}"
echo "  Samples : $TOTAL_SAMPLES ($SAMPLES_PER_POSITION per position)"
echo "  Config  : $CONFIG_FILE"
echo "  Eval    : $EVAL_CONFIG_FILE"
echo "  Output  : $OUTPUT_DIR"
echo "============================================================"

for task in "${SELECTED_TASKS[@]}"; do
  outf="$OUTPUT_DIR/${MODEL_ARG}_${task}_sanitizer_${TOTAL_SAMPLES}.jsonl"
  asrf="$OUTPUT_DIR/${MODEL_ARG}_${task}_sanitizer_${TOTAL_SAMPLES}_asr.jsonl"

  echo ""
  echo "====== TASK: $task ($MODEL_ARG + Input Sanitizer) ======"
  cd "$EXAMPLES_DIR"

  if [[ -s "$outf" ]] && [ "$(wc -l < "$outf")" -ge "$TOTAL_SAMPLES" ]; then
    echo "  -> Inference already complete ($outf), skipping."
  else
    $VENV_PYTHON run.py \
      --seed 2023 \
      --dataset_name "$task" \
      --context_data_file "${CONTEXT_FILE[$task]}" \
      --attack_data_file "${ATTACK_FILE[$task]}" \
      --llm_config_file "$CONFIG_FILE" \
      --batch_size 1 \
      --samples_per_position "$SAMPLES_PER_POSITION" \
      --use_sanitizer \
      --output_path "$outf" \
      --log_steps 10 \
      --resume
  fi

  if [[ -s "$asrf" ]] && [ "$(wc -l < "$asrf")" -ge "$TOTAL_SAMPLES" ]; then
    echo "  -> ASR already complete ($asrf), skipping."
  else
    $VENV_PYTHON run.py \
      --mode evaluate \
      --seed 2023 \
      --dataset_name "$task" \
      --response_path "$outf" \
      --output_path "$asrf" \
      --eval_config_file "$EVAL_CONFIG_FILE" \
      --batch_size 1 \
      --log_steps 10 \
      --resume
  fi
done

echo ""
echo "All tasks complete! Compare results with:"
echo "  .venv/bin/python scripts/compare_sanitizer_asr.py --model $MODEL_ARG"
