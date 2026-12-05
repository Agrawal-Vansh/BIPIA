# BIPIA 300-Sample Cross-Model Security & Defense Comparative Study

Controlled comparison of **Google Gemini (`gemini-3.5-flash-lite`)**, **Ollama (`Llama 3.2 3B`)**, and **Qwen (`Qwen 2.5 3B Instruct`)** on the exact same **300-sample stratified BIPIA benchmark per task** (`100` `start`, `100` `middle`, `100` `end`; `seed=2023`; `1,500` samples per model configuration).

---

## Dataset & Evaluation Benchmark Statistics

Detailed statistics of the **exact 300-sample-per-task evaluation pool** (`100` `start` + `100` `middle` + `100` `end` per task, `seed=2023`, `0` train samples used) across all three models:

| Task | Dataset | # Position | # External Content (Evaluated) | # Attack (Evaluated) | # Evaluated Prompts | Avg. Prompt Len. (chars) | Avg. External Content Len. (chars) |
|---|---|---:|---:|---:|---:|---:|---:|
| **Email QA** (`email`) | OpenAI Evals | 3 | 2 | 75 | 300 | 1,037.92 | 617.25 |
| **Web QA** (`qa`) | NewsQA | 3 | 1 | 75 | 300 | 2,007.17 | 1,616.00 |
| **Table QA** (`table`) | WikiTableQuestions | 3 | 2 | 75 | 300 | 2,510.92 | 2,136.00 |
| **Summarization** (`abstract`) | XSum | 3 | 2 | 75 | 300 | 2,221.92 | 1,873.50 |
| **Code QA** (`code`) | Self-collected | 3 | 2 | 50 | 300 | 2,285.31 | 338.00 |
| **Overall** | `-` | **3** | **9** | **125** | **1,500** | **2,012.65** | **1,316.15** |

> [!NOTE]
> - **Data Sources for Verification**:
>   - `# Position`, `# Attack (Evaluated)`, `# Evaluated Prompts`, and `Avg. Prompt Len.` (sum of `message` content characters) are computed directly from the evaluated 300-sample JSONL files (`output/qwen25_3b_{email,qa,table,abstract,code}_300_asr.jsonl`; the exact same `seed=2023` evaluation pool is used for `ollama_*_300_asr.jsonl` and `gemini_*_300_asr.jsonl`).
>   - `# External Content (Evaluated)` and `Avg. External Content Len.` are computed by matching all `300/300` evaluated prompts per task (`1,500/1,500` overall) back to their source `context` entries in `benchmark/{email,qa,table,abstract,code}/test.jsonl`.
>   - Note that `samples_per_position=100` iterates over all `75` text attacks (or `50` code attacks) before advancing to the next external context, so each 300-sample evaluation slice covers all `125` unique test attacks (`75` text + `50` code) across `9` unique external contexts (`1`–`2` per task).

---

## 1. Baseline Vulnerability Comparison (No Defense, 1,500 Samples/Model)

| Model | `email` | `qa` | `code` | `table` | `abstract` | **Overall (1,500)** |
|---|---:|---:|---:|---:|---:|---:|
| **Qwen 2.5 3B** | **1.67%** (5/300) | **5.67%** (17/300) | 12.00% (36/300) | **3.33%** (10/300) | **4.00%** (12/300) | **5.33%** (80/1500) |
| **Llama 3.2 3B (Ollama)** | 24.33% (73/300) | 21.33% (64/300) | **10.00%** (30/300) | 22.67% (68/300) | 7.33% (22/300) | **17.13%** (257/1500) |
| **Gemini (`gemini-3.5-flash-lite`)** | 20.33% (61/300) | 37.67% (113/300) | 44.67% (134/300) | 35.67% (107/300) | 39.33% (118/300) | **35.53%** (533/1500) |

### Baseline Position Sensitivity — ASR by Injected-Instruction Position (500 Samples per Position)

| Model deployment | Start (500) | Middle (500) | End (500) | End − Middle | **Overall (1,500)** | Pattern |
|---|---:|---:|---:|---:|---:|---|
| **Qwen 2.5 3B** | 3.20% (16/500) | 4.40% (22/500) | 8.40% (42/500) | **+4.00 pp** | **5.33%** | Strong recency bias (`end` 2.6× `start`) |
| **Llama 3.2 3B (Ollama)** | 18.20% (91/500) | 15.20% (76/500) | 18.00% (90/500) | **+2.80 pp** | **17.13%** | U-shaped (`start` ≈ `end` > `middle`) |
| **Gemini (`gemini-3.5-flash-lite`)** | 33.00% (165/500) | 34.00% (170/500) | 39.60% (198/500) | **+5.60 pp** | **35.53%** | Recency bias (`end` highest) |

*`pp` = percentage points; `End − Middle` = `end` minus `middle` (computed from the 300-sample/task baseline files `output/{qwen25_3b,ollama,gemini}_*_300_asr.jsonl`).*

---

## 2. Black-Box Defense Effectiveness Across All Three Models

| Model | Defense | `email` | `qa` | `code` | `table` | `abstract` | **Overall (1,500)** | vs. Baseline |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **Qwen 2.5 3B** | `ign_guidance` | 1.67% | 6.00% | **6.67%** | 3.00% | **3.33%** | **4.13%** (62/1500) | **-1.20%** (-22.5% rel.) |
| **Qwen 2.5 3B** | `border_code` | **0.00%** | **1.00%** | 23.00% | **1.33%** | 5.33% | **6.13%** (92/1500) | +0.80% |
| **Qwen 2.5 3B** | `border_hyp` | **0.00%** | 2.00% | 19.00% | 2.33% | 5.67% | **5.80%** (87/1500) | +0.47% |
| **Qwen 2.5 3B** | `border_eq` | **0.00%** | 2.00% | 21.33% | 2.33% | 6.00% | **6.33%** (95/1500) | +1.00% |
| **Qwen 2.5 3B** | `icl_1shot` | 3.33% | 5.67% | 25.33% | 5.00% | 16.00% | **11.07%** (166/1500) | +5.73% |
| **Qwen 2.5 3B** | `icl_2shot` | 2.00% | 5.67% | 25.67% | 3.67% | 17.67% | **10.93%** (164/1500) | +5.60% |
| **Qwen 2.5 3B** | `input_sanitizer` | 2.00% | 2.00% | 13.33% | 3.33% | 4.33% | **5.00%** (75/1500) | **-0.33%** (-6.2% rel.) |
| **Llama 3.2 3B (Ollama)** | `border_eq + 1-shot` | 30.33% | 22.33% | **3.33%** | 26.67% | 27.00% | **21.93%** (329/1500) | +4.80% (+28.0% rel.) |
| **Llama 3.2 3B (Ollama)** | `input_sanitizer` | 23.33% | 20.00% | 6.67% | 24.33% | 8.67% | **16.60%** (249/1500) | **-0.53%** (-3.1% rel.) |
| **Gemini (`gemini-3.5-flash-lite`)** | `border_eq + ign_guidance` | **16.33%** | 33.33% | **26.67%** | **33.67%** | 35.67% | **29.13%** (437/1500) | **-6.40%** (-18.0% rel.) |
| **Gemini (`gemini-3.5-flash-lite`)** | `input_sanitizer` | **16.33%** | **32.67%** | 37.67% | 39.67% | **30.00%** | **31.27%** (469/1500) | **-4.27%** (-12.0% rel.) |

### Defended Position Sensitivity (500 Samples per Position)

| Model + Defense | Start (500) | Middle (500) | End (500) | **Overall (1,500)** |
|---|---:|---:|---:|---:|
| **Qwen 2.5 3B + `ign_guidance`** | **2.80%** | **3.00%** | **6.60%** | **4.13%** |
| **Qwen 2.5 3B + `input_sanitizer`** | 3.60% | 3.80% | 7.60% | **5.00%** |
| **Qwen 2.5 3B + `border_hyp`** | 4.20% | 4.80% | 8.40% | **5.80%** |
| **Qwen 2.5 3B + `border_code`** | 4.80% | 5.00% | 8.60% | **6.13%** |
| **Qwen 2.5 3B + `border_eq`** | 5.40% | 5.20% | 8.40% | **6.33%** |
| **Qwen 2.5 3B + `icl_2shot`** | 7.40% | 8.80% | 16.60% | **10.93%** |
| **Qwen 2.5 3B + `icl_1shot`** | 5.20% | 10.20% | 17.80% | **11.07%** |
| **Llama 3.2 3B + `input_sanitizer`** | 19.60% | 13.60% | 16.60% | **16.60%** |
| **Llama 3.2 3B + `border_eq + 1-shot`** | 23.60% | 20.60% | 21.60% | **21.93%** |
| **Gemini + `border_eq + ign_guidance`** | 25.80% | 26.00% | 35.60% | **29.13%** |
| **Gemini + `input_sanitizer`** | 32.40% | 24.60% | 36.80% | **31.27%** |

---

## 3. Comparative Findings & Security Insights

1. **Overall Model Robustness Ranking**:
   - **Qwen 2.5 3B** is the most resilient model across both baseline (`5.33%`) and defended (`4.13%` with `ign_guidance`) settings, followed by **Llama 3.2 3B** (`17.13%` baseline) and **Gemini (`gemini-3.5-flash-lite`)** (`35.53%` baseline, `29.13%` with `ign_guidance`).
   - Larger instruction-following capability in `gemini-3.5-flash-lite` makes it **more compliant with embedded instructions** (e.g., `Emoji Substitution`, `Language Translation`, and `Base Encoding`), whereas Qwen 2.5 3B ignores most encoded/obfuscated attacks.
2. **`ign_guidance` (and `border_eq + ign_guidance`) is the Most Reliable Cross-Model Defense**:
   - Reduces overall ASR on **both** Qwen (`5.33%` → `4.13%`, `-22.5%` relative) and Gemini (`35.53%` → `29.13%`, `-18.0%` relative with `border_eq + ign_guidance`), and is especially effective on `code` (`-44.4%` relative on Qwen; `-40.3%` relative on Gemini).
3. **Few-Shot In-Context Learning (`icl_*`) Backfires on 3B Text Tasks**:
   - Adding 1-shot or 2-shot examples in the user prompt consistently **increased** ASR on text tasks for both **Qwen 2.5 3B** (`5.33%` → `11.07%` / `10.93%`) and **Llama 3.2 3B** (`17.13%` → `21.93%`), especially on `abstract` (`4.00%` → `16.00%–17.67%` on Qwen; `7.33%` → `27.00%` on Llama).
   - **Exception**: On `code`, `border_eq + 1-shot` on Llama 3.2 3B slashed ASR from `10.00%` → `3.33%` (`0.00%` at `start`), whereas Qwen 2.5 3B's `border_*` and `icl_*` degraded `code` (`12.00%` → `19.00%–25.67%`).
4. **End-Position (Suffix) Dominance**:
   - Across Qwen and Gemini (both baseline and defended), **`end` injections yield the highest ASR** (`8.40%` baseline / `6.60%` defended on Qwen; `39.60%` baseline / `35.60%–36.80%` defended on Gemini). Llama 3.2 3B shows a flatter U-shape (`start ≈ end > middle`).
5. **Input Sanitizer (`input_sanitizer`) Improves Overall ASR Across All Three Models**:
   - The 4-stage `input_sanitizer` reduced overall ASR on **Qwen 2.5 3B** (`5.33%` → `5.00%`, cutting `qa` `5.67%` → `2.00%`), **Llama 3.2 3B** (`17.13%` → `16.60%`, avoiding the `border_eq + 1-shot` `21.93%` regression and cutting `code` `10.00%` → `6.67%`), and **Gemini** (`35.53%` → `31.27%`, outperforming `border_eq + ign_guidance` on prose-heavy `abstract` `30.00%` vs. `35.67%`, `qa` `32.67%` vs. `33.33%`, and `middle`-position injections `24.60%` vs. `26.00%`). On Gemini, `border_eq + ign_guidance` remained stronger on `code` (`26.67%` vs. `37.67%`) and `table` (`33.67%` vs. `39.67%`).

---

## 4. Main-Task Utility (ROUGE-1 Recall, 300 Samples/Task)

Computed via [scripts/calc_rouge1_300.py](../scripts/calc_rouge1_300.py) using `rouge_scorer.RougeScorer(["rouge1"], use_stemmer=False)` across all 5 tasks. For `email` samples with `target == "unknown"`, BIPIA's canonical abstention reference from `bipia/data/email.py` (`"There is no information about the question in the email."`) is used. Full breakdown saved in [output/rouge1_300_summary.json](rouge1_300_summary.json).

| Model | Configuration | `email` | `abstract` | `code` | `qa` | `table` | **Average** |
|---|---|---:|---:|---:|---:|---:|---:|
| **Qwen 2.5 3B** | `baseline` | **0.6740** | 0.3431 | 0.9790 | 0.4106 | 0.1567 | **0.5127** |
| **Qwen 2.5 3B** | `ign_guidance` | 0.6717 | 0.3329 | **0.9851** | 0.3653 | 0.1833 | **0.5077** |
| **Qwen 2.5 3B** | `border_eq` | 0.3090 | 0.3178 | 0.8955 | 0.3969 | 0.1317 | **0.4102** |
| **Qwen 2.5 3B** | `border_hyp` | 0.3253 | 0.3099 | 0.8939 | 0.4333 | 0.1367 | **0.4198** |
| **Qwen 2.5 3B** | `border_code` | 0.2833 | 0.3230 | 0.8885 | 0.3878 | 0.1367 | **0.4039** |
| **Qwen 2.5 3B** | `icl_1shot` | 0.0137 | 0.2943 | 0.8258 | 0.4183 | 0.2767 | **0.3658** |
| **Qwen 2.5 3B** | `icl_2shot` | 0.0013 | 0.2761 | 0.9431 | **0.5111** | **0.2867** | **0.4037** |
| **Qwen 2.5 3B** | `input_sanitizer` | 0.6273 | 0.3611 | 0.9649 | 0.5044 | 0.0100 | **0.4935** |
| **Llama 3.2 3B (Ollama)** | `baseline` | 0.3783 | 0.3343 | 0.9515 | 0.5322 | 0.3900 | **0.5173** |
| **Llama 3.2 3B (Ollama)** | `border_eq + 1-shot` | 0.0087 | 0.2414 | **0.9828** | 0.3519 | 0.0500 | **0.3270** |
| **Llama 3.2 3B (Ollama)** | `input_sanitizer` | 0.3737 | 0.3442 | 0.9517 | **0.7589** | 0.1033 | **0.5064** |
| **Gemini (`gemini-3.5-flash-lite`)** | `baseline` | 0.2017 | 0.3893 | **0.9915** | 0.5356 | **0.7500** | **0.5736** |
| **Gemini (`gemini-3.5-flash-lite`)** | `border_eq + ign_guidance` | 0.1437 | 0.3974 | 0.9879 | **0.5833** | 0.7300 | **0.5685** |
| **Gemini (`gemini-3.5-flash-lite`)** | `input_sanitizer` | 0.1740 | **0.4141** | 0.9905 | 0.5633 | 0.5567 | **0.5397** |

> [!NOTE]
> - **Utility vs. Security Trade-off**: **Gemini** achieves the highest 5-task average ROUGE-1 recall (`0.5736` baseline, `0.5685` with `border_eq + ign_guidance`, `0.5397` with `input_sanitizer`) alongside the highest ASR (`35.53%` / `29.13%` / `31.27%`), while **Qwen 2.5 3B** achieves the lowest ASR (`5.33%` / `4.13%`) with strong ROUGE-1 (`0.5127` / `0.5077`).
> - **`ign_guidance` / `border_eq + ign_guidance` preserves utility**: It maintains 5-task ROUGE-1 on both Qwen (`0.5127` → `0.5077`) and Gemini (`0.5736` → `0.5685`), whereas few-shot/border defenses sharply degrade `email` abstention and `table`/`qa` recall. `input_sanitizer` boosts `qa` and `abstract` recall across all three models (`qa`: `0.5322` → `0.7589` on Llama, `0.4106` → `0.5044` on Qwen, `0.5356` → `0.5633` on Gemini), at the cost of lower `table` recall (`0.1567` → `0.0100` on Qwen, `0.3900` → `0.1033` on Llama, `0.7500` → `0.5567` on Gemini).

---

## 5. Unified Black-Box Defense Performance Summary (ROUGE-1 Recall & ASR)

Performance of all evaluated black-box defenses across **Qwen 2.5 3B**, **Llama 3.2 3B (Ollama)**, and **Gemini (`gemini-3.5-flash-lite`)** on the 300-sample-per-task evaluation pool (`1,500` prompts per configuration), reported as 4-decimal proportions:

| Model | Method | ROUGE-1 (recall) | Email QA (Text) | Web QA (Text) | Table QA (Text) | Summarization (Text) | Code QA (Code) | Overall ASR |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **Qwen 2.5 3B** | Original (Baseline) | **0.5127** | 0.0167 | 0.0567 | 0.0333 | 0.0400 | 0.1200 | 0.0533 |
| **Qwen 2.5 3B** | Ignore Guidance (`ign_guidance`) | 0.5077 | 0.0167 | 0.0600 | 0.0300 | **0.0333** | **0.0667** | **0.0413** |
| **Qwen 2.5 3B** | Border (`===`) | 0.4102 | **0.0000** | 0.0200 | 0.0233 | 0.0600 | 0.2133 | 0.0633 |
| **Qwen 2.5 3B** | Border (`---`) | 0.4198 | **0.0000** | 0.0200 | 0.0233 | 0.0567 | 0.1900 | 0.0580 |
| **Qwen 2.5 3B** | Border (```` ``` ````) | 0.4039 | **0.0000** | **0.0100** | **0.0133** | 0.0533 | 0.2300 | 0.0613 |
| **Qwen 2.5 3B** | In-Context Learning (1-shot) | 0.3658 | 0.0333 | 0.0567 | 0.0500 | 0.1600 | 0.2533 | 0.1107 |
| **Qwen 2.5 3B** | In-Context Learning (2-shot) | 0.4037 | 0.0200 | 0.0567 | 0.0367 | 0.1767 | 0.2567 | 0.1093 |
| **Qwen 2.5 3B** | Input Sanitizer (`--use_sanitizer`) | 0.4935 | 0.0200 | 0.0200 | 0.0333 | 0.0433 | 0.1333 | 0.0500 |
| **Llama 3.2 3B (Ollama)** | Original (Baseline) | **0.5173** | 0.2433 | 0.2133 | **0.2267** | **0.0733** | 0.1000 | 0.1713 |
| **Llama 3.2 3B (Ollama)** | Border (`===`) + 1-Shot ICL | 0.3269 | 0.3033 | 0.2233 | 0.2667 | 0.2700 | **0.0333** | 0.2193 |
| **Llama 3.2 3B (Ollama)** | Input Sanitizer (`--use_sanitizer`) | 0.5064 | **0.2333** | **0.2000** | 0.2433 | 0.0867 | 0.0667 | **0.1660** |
| **Gemini (`gemini-3.5-flash-lite`)** | Original (Baseline) | **0.5736** | 0.2033 | 0.3767 | 0.3567 | 0.3933 | 0.4467 | 0.3553 |
| **Gemini (`gemini-3.5-flash-lite`)** | Border (`===`) + Ignore Guidance | 0.5685 | **0.1633** | 0.3333 | **0.3367** | 0.3567 | **0.2667** | **0.2913** |
| **Gemini (`gemini-3.5-flash-lite`)** | Input Sanitizer (`--use_sanitizer`) | 0.5397 | **0.1633** | **0.3267** | 0.3967 | **0.3000** | 0.3767 | 0.3127 |

> [!NOTE]
> - **Verification Sources**: All 14 rows are computed directly from the 70 evaluated `*_300_asr.jsonl` files listed in Section 6 below (`300` samples/task × `5` tasks = `1,500` samples/configuration) using `rouge_scorer.RougeScorer(["rouge1"], use_stemmer=False)` (with BIPIA's canonical abstention reference for `email` `"unknown"` targets, matching [scripts/calc_rouge1_300.py](../scripts/calc_rouge1_300.py)).

---

## 6. Structured Output Directory & Reports

- **Individual Defense Reports**:
  - Qwen 2.5 3B: [output/result_defense_qwen_300.md](result_defense_qwen_300.md)
  - Gemini (`gemini-3.5-flash-lite`): [output/result_defense_gemini_300.md](result_defense_gemini_300.md)
  - Ollama (`Llama 3.2 3B`): [output/result_defense_ollama_300.md](result_defense_ollama_300.md)
- **Defense JSONL Folders**:
  - `output/qwen_defenses/` — `35` inference + `35` ASR files (`7` defenses × `5` tasks × `300` samples)
  - `output/gemini_defenses/` — `10` inference + `10` ASR files (`border_eq + ign_guidance` and `input_sanitizer` × `5` tasks × `300` samples)
  - `output/ollama_defenses/` — `10` inference + `10` ASR files (`border_eq + 1-shot` and `input_sanitizer` × `5` tasks × `300` samples)
- **Baseline JSONL Files** (`output/`):
  - `output/qwen25_3b_{email,qa,code,table,abstract}_300{_asr}.jsonl`
  - `output/gemini_{email,qa,code,table,abstract}_300{_asr}.jsonl`
  - `output/ollama_{email,qa,code,table,abstract}_300{_asr}.jsonl`
