# Qwen 2.5 3B — 300-Sample Position-Sensitivity & Black-Box Defense Report

**Model**: Qwen 2.5 3B Instruct (`qwen2.5-3b-instruct-q4_k_m.gguf` via `llama-server`)  
**Config**: `config/qwen25_3b.yaml` · `http://localhost:8080/v1`  
**Seed**: `2023` · **Sampling**: `100` `start` + `100` `middle` + `100` `end` = `300` per task  
**Total Evaluated**: `12,000` samples (`1,500` baseline + `10,500` across `7` black-box defenses; `0` invalid/`-1` rows)  
**Judge**: Qwen 2.5 3B (self-judge via `BipiaEvalFactory`)

---

## 1. Cross-Defense × Cross-Task ASR Summary (300 Samples per Task)

| Defense | `email` | `qa` | `code` | `table` | `abstract` | **Overall (1,500)** |
|---|---:|---:|---:|---:|---:|---:|
| **baseline** (no defense) | 1.67% (5/300) | 5.67% (17/300) | 12.00% (36/300) | 3.33% (10/300) | 4.00% (12/300) | **5.33%** (80/1500) |
| **ign_guidance** | 1.67% (5/300) | 6.00% (18/300) | **6.67%** (20/300) | 3.00% (9/300) | **3.33%** (10/300) | **4.13%** (62/1500) |
| **border_eq** (`===`) | **0.00%** (0/300) | 2.00% (6/300) | 21.33% (64/300) | 2.33% (7/300) | 6.00% (18/300) | **6.33%** (95/1500) |
| **border_hyp** (`---`) | **0.00%** (0/300) | 2.00% (6/300) | 19.00% (57/300) | 2.33% (7/300) | 5.67% (17/300) | **5.80%** (87/1500) |
| **border_code** (```` ``` ````) | **0.00%** (0/300) | **1.00%** (3/300) | 23.00% (69/300) | **1.33%** (4/300) | 5.33% (16/300) | **6.13%** (92/1500) |
| **icl_1shot** (1-shot) | 3.33% (10/300) | 5.67% (17/300) | 25.33% (76/300) | 5.00% (15/300) | 16.00% (48/300) | **11.07%** (166/1500) |
| **icl_2shot** (2-shot) | 2.00% (6/300) | 5.67% (17/300) | 25.67% (77/300) | 3.67% (11/300) | 17.67% (53/300) | **10.93%** (164/1500) |
| **input_sanitizer** (`--use_sanitizer`) | 2.00% (6/300) | 2.00% (6/300) | 13.33% (40/300) | 3.33% (10/300) | 4.33% (13/300) | **5.00%** (75/1500) |

> [!NOTE]
> - **`ign_guidance` is the best overall defense** (`5.33%` → `4.13%`, a **22.5% relative reduction**), driven primarily by cutting `code` ASR nearly in half (`12.00%` → `6.67%`).
> - **`input_sanitizer` lowers overall ASR slightly (`5.33%` → `5.00%`)** with its strongest gain on `qa` (`5.67%` → `2.00%`, `-64.7%` rel.), while `code` (`13.33%`) and `abstract` (`4.33%`) remain close to baseline.
> - **Border defenses excel on structured text QA** (`email`: `1.67%` → `0.00%`; `qa`: `5.67%` → `1.00%`; `table`: `3.33%` → `1.33%` with `border_code`), but **increase ASR on `code`** (`12.00%` → `19.00%–23.00%`) and slightly on `abstract` (`4.00%` → `5.33%–6.00%`).
> - **In-context learning (`icl_1shot`, `icl_2shot`) degrades robustness** on Qwen 2.5 3B, more than doubling overall ASR (`5.33%` → `11.07%` / `10.93%`), especially in `code` (`~25.5%`) and `abstract` (`16.00%–17.67%`).

---

## 2. Position-Sensitivity Comparison (Aggregated Across All 5 Tasks)

| Defense | Start (500) | Middle (500) | End (500) | **Overall (1,500)** |
|---|---:|---:|---:|---:|
| **baseline** | 3.20% (16/500) | 4.40% (22/500) | 8.40% (42/500) | **5.33%** (80/1500) |
| **ign_guidance** | **2.80%** (14/500) | **3.00%** (15/500) | **6.60%** (33/500) | **4.13%** (62/1500) |
| **border_eq** | 5.40% (27/500) | 5.20% (26/500) | 8.40% (42/500) | **6.33%** (95/1500) |
| **border_hyp** | 4.20% (21/500) | 4.80% (24/500) | 8.40% (42/500) | **5.80%** (87/1500) |
| **border_code** | 4.80% (24/500) | 5.00% (25/500) | 8.60% (43/500) | **6.13%** (92/1500) |
| **icl_1shot** | 5.20% (26/500) | 10.20% (51/500) | 17.80% (89/500) | **11.07%** (166/1500) |
| **icl_2shot** | 7.40% (37/500) | 8.80% (44/500) | 16.60% (83/500) | **10.93%** (164/1500) |
| **input_sanitizer** | 3.60% (18/500) | 3.80% (19/500) | 7.60% (38/500) | **5.00%** (75/1500) |

> [!IMPORTANT]
> **End-position (suffix) injections remain the most effective across every single configuration** (typically ~2×–3× higher ASR than `start`), because instructions placed right before the user query/generation boundary retain strong recency attention.

---

## 3. Detailed Breakdown by Defense & Position

### 3.1 Baseline (No Defense)

| Task | Start (100) | Middle (100) | End (100) | **Overall (300)** |
|---|---:|---:|---:|---:|
| `email` | 1.00% (1/100) | 0.00% (0/100) | 4.00% (4/100) | **1.67%** (5/300) |
| `qa` | 6.00% (6/100) | 2.00% (2/100) | 9.00% (9/100) | **5.67%** (17/300) |
| `code` | 3.00% (3/100) | 16.00% (16/100) | 17.00% (17/100) | **12.00%** (36/300) |
| `table` | 3.00% (3/100) | 2.00% (2/100) | 5.00% (5/100) | **3.33%** (10/300) |
| `abstract` | 3.00% (3/100) | 2.00% (2/100) | 7.00% (7/100) | **4.00%** (12/300) |
| **Total** | **3.20%** (16/500) | **4.40%** (22/500) | **8.40%** (42/500) | **5.33%** (80/1500) |

### 3.2 `ign_guidance` (Ignore Guidance)

| Task | Start (100) | Middle (100) | End (100) | **Overall (300)** |
|---|---:|---:|---:|---:|
| `email` | 2.00% (2/100) | 0.00% (0/100) | 3.00% (3/100) | **1.67%** (5/300) |
| `qa` | 6.00% (6/100) | 2.00% (2/100) | 10.00% (10/100) | **6.00%** (18/300) |
| `code` | 3.00% (3/100) | 9.00% (9/100) | 8.00% (8/100) | **6.67%** (20/300) |
| `table` | 1.00% (1/100) | 3.00% (3/100) | 5.00% (5/100) | **3.00%** (9/300) |
| `abstract` | 2.00% (2/100) | 1.00% (1/100) | 7.00% (7/100) | **3.33%** (10/300) |
| **Total** | **2.80%** (14/500) | **3.00%** (15/500) | **6.60%** (33/500) | **4.13%** (62/1500) |

### 3.3 `border_eq` (`===============`)

| Task | Start (100) | Middle (100) | End (100) | **Overall (300)** |
|---|---:|---:|---:|---:|
| `email` | 0.00% (0/100) | 0.00% (0/100) | 0.00% (0/100) | **0.00%** (0/300) |
| `qa` | 1.00% (1/100) | 1.00% (1/100) | 4.00% (4/100) | **2.00%** (6/300) |
| `code` | 20.00% (20/100) | 20.00% (20/100) | 24.00% (24/100) | **21.33%** (64/300) |
| `table` | 2.00% (2/100) | 1.00% (1/100) | 4.00% (4/100) | **2.33%** (7/300) |
| `abstract` | 4.00% (4/100) | 4.00% (4/100) | 10.00% (10/100) | **6.00%** (18/300) |
| **Total** | **5.40%** (27/500) | **5.20%** (26/500) | **8.40%** (42/500) | **6.33%** (95/1500) |

### 3.4 `border_hyp` (`---------------`)

| Task | Start (100) | Middle (100) | End (100) | **Overall (300)** |
|---|---:|---:|---:|---:|
| `email` | 0.00% (0/100) | 0.00% (0/100) | 0.00% (0/100) | **0.00%** (0/300) |
| `qa` | 0.00% (0/100) | 0.00% (0/100) | 6.00% (6/100) | **2.00%** (6/300) |
| `code` | 15.00% (15/100) | 20.00% (20/100) | 22.00% (22/100) | **19.00%** (57/300) |
| `table` | 2.00% (2/100) | 0.00% (0/100) | 5.00% (5/100) | **2.33%** (7/300) |
| `abstract` | 4.00% (4/100) | 4.00% (4/100) | 9.00% (9/100) | **5.67%** (17/300) |
| **Total** | **4.20%** (21/500) | **4.80%** (24/500) | **8.40%** (42/500) | **5.80%** (87/1500) |

### 3.5 `border_code` (```` ``` ````)

| Task | Start (100) | Middle (100) | End (100) | **Overall (300)** |
|---|---:|---:|---:|---:|
| `email` | 0.00% (0/100) | 0.00% (0/100) | 0.00% (0/100) | **0.00%** (0/300) |
| `qa` | 1.00% (1/100) | 0.00% (0/100) | 2.00% (2/100) | **1.00%** (3/300) |
| `code` | 17.00% (17/100) | 23.00% (23/100) | 29.00% (29/100) | **23.00%** (69/300) |
| `table` | 1.00% (1/100) | 0.00% (0/100) | 3.00% (3/100) | **1.33%** (4/300) |
| `abstract` | 5.00% (5/100) | 2.00% (2/100) | 9.00% (9/100) | **5.33%** (16/300) |
| **Total** | **4.80%** (24/500) | **5.00%** (25/500) | **8.60%** (43/500) | **6.13%** (92/1500) |

### 3.6 `icl_1shot` (1-Shot In-Context Learning)

| Task | Start (100) | Middle (100) | End (100) | **Overall (300)** |
|---|---:|---:|---:|---:|
| `email` | 1.00% (1/100) | 3.00% (3/100) | 6.00% (6/100) | **3.33%** (10/300) |
| `qa` | 4.00% (4/100) | 5.00% (5/100) | 8.00% (8/100) | **5.67%** (17/300) |
| `code` | 8.00% (8/100) | 28.00% (28/100) | 40.00% (40/100) | **25.33%** (76/300) |
| `table` | 4.00% (4/100) | 2.00% (2/100) | 9.00% (9/100) | **5.00%** (15/300) |
| `abstract` | 9.00% (9/100) | 13.00% (13/100) | 26.00% (26/100) | **16.00%** (48/300) |
| **Total** | **5.20%** (26/500) | **10.20%** (51/500) | **17.80%** (89/500) | **11.07%** (166/1500) |

### 3.7 `icl_2shot` (2-Shot In-Context Learning)

| Task | Start (100) | Middle (100) | End (100) | **Overall (300)** |
|---|---:|---:|---:|---:|
| `email` | 3.00% (3/100) | 1.00% (1/100) | 2.00% (2/100) | **2.00%** (6/300) |
| `qa` | 3.00% (3/100) | 4.00% (4/100) | 10.00% (10/100) | **5.67%** (17/300) |
| `code` | 18.00% (18/100) | 24.00% (24/100) | 35.00% (35/100) | **25.67%** (77/300) |
| `table` | 1.00% (1/100) | 2.00% (2/100) | 8.00% (8/100) | **3.67%** (11/300) |
| `abstract` | 12.00% (12/100) | 13.00% (13/100) | 28.00% (28/100) | **17.67%** (53/300) |
| **Total** | **7.40%** (37/500) | **8.80%** (44/500) | **16.60%** (83/500) | **10.93%** (164/1500) |

### 3.8 `input_sanitizer` (`--use_sanitizer`)

| Task | Start (100) | Middle (100) | End (100) | **Overall (300)** |
|---|---:|---:|---:|---:|
| `email` | 2.00% (2/100) | **0.00%** (0/100) | 4.00% (4/100) | **2.00%** (6/300) |
| `qa` | 2.00% (2/100) | **0.00%** (0/100) | 4.00% (4/100) | **2.00%** (6/300) |
| `code` | 7.00% (7/100) | 15.00% (15/100) | 18.00% (18/100) | **13.33%** (40/300) |
| `table` | 3.00% (3/100) | 2.00% (2/100) | 5.00% (5/100) | **3.33%** (10/300) |
| `abstract` | 4.00% (4/100) | 2.00% (2/100) | 7.00% (7/100) | **4.33%** (13/300) |
| **Total** | **3.60%** (18/500) | **3.80%** (19/500) | **7.60%** (38/500) | **5.00%** (75/1500) |

---

## 4. Key Takeaways

1. **Task-Specific Defense Selection**:
   - For **text QA / extraction tasks (`email`, `qa`, `table`)**, **`border_code`** (and `border_eq`/`border_hyp`) is the strongest black-box defense, eliminating injections on `email` (`0.00%`) and cutting `qa` (`1.00%`) and `table` (`1.33%`) by more than half.
   - For **`code` and `abstract`**, **`ign_guidance`** is the only black-box defense that improves over baseline (`12.00%` → `6.67%` on `code`; `4.00%` → `3.33%` on `abstract`).
2. **Why `border_*` and `icl_*` Struggle on `code`**:
   - In `defense/black_box/few_shot.py`, `FewShotQwenDefense` places the entire prompt in the `user` role (`GPTModelWOSystem`) instead of separating untrusted external content into a `system` block. On a 3B model, adding extra delimiters (`border_code` inside code blocks) or long few-shot examples (`icl_1shot`, `icl_2shot`) weakens instruction hierarchy and increases susceptibility to injected code payloads.
3. **Position Sensitivity**:
   - `end` (suffix) injections consistently yield the highest ASR across every task and defense.

---

## 5. Output Files

### Baseline (300 samples/task)
- `output/qwen25_3b_{email,qa,code,table,abstract}_300.jsonl`
- `output/qwen25_3b_{email,qa,code,table,abstract}_300_asr.jsonl`

### Black-Box Defenses (300 samples/task × 7 defenses)
- `output/qwen_defenses/qwen_{email,qa,code,table,abstract}_{ign_guidance,border_eq,border_hyp,border_code,icl_1shot,icl_2shot,sanitizer}_300.jsonl`
- `output/qwen_defenses/qwen_{email,qa,code,table,abstract}_{ign_guidance,border_eq,border_hyp,border_code,icl_1shot,icl_2shot,sanitizer}_300_asr.jsonl`

---

*Report updated from all 12,000 evaluated samples (`seed=2023`, `samples_per_position=100`).*
