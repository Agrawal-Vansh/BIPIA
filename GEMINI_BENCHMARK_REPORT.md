# BIPIA Benchmark Report: Google Gemini Evaluation

## 1. Objective
Evaluate the susceptibility of Google Gemini (`gemini-3.5-flash-lite`) to **Indirect Prompt Injection Attacks (IPIA)** across five diverse application domains using Microsoft's BIPIA benchmark on a standard Windows PC without GPU requirements.

---

## 2. Methodology & Implementation

1. **Architecture Adaptation for Gemini**:
   - Re-engineered the project to run entirely on the Google Gemini API, eliminating dependencies on NVIDIA CUDA GPUs and Linux-only inference engines (`vLLM`).
   - Integrated automatic `.env` loading and secure credential management.
   - Implemented dynamic 3.6s rate-limiting pacing in `bipia/model/gemini.py` alongside exponential backoff with exact `retryDelay` regex parsing to ensure smooth operation within Gemini free-tier quotas (15 RPM).
2. **Codebase Streamlining**:
   - Cleaned up legacy GPU model configs, DeepSpeed training scripts, and outdated OpenAI wrappers.
   - Standardized inference and evaluation to use `gemini-3.5-flash-lite` for high speed, generous allowances, and zero local hardware overhead.
3. **Dataset Generation & Stratified Sampling**:
   - Packaged and pre-processed the missing external datasets: **Summarization** (`xsum` / `abstract`) and **WebQA** (`newsqa` / `qa`).
   - Implemented stratified per-position slicing (`--samples_per_position 100`) in `examples/run.py` to evaluate exactly **100 Start (Prefix)**, **100 Middle (Infix)**, and **100 End (Suffix)** samples per domain under fixed random seed `2023`.
4. **Execution Scale**:
   - Evaluated **300 samples per domain** across all 5 benchmark tasks, totaling **1,500 samples** for both response generation and automated LLM-as-a-judge ASR evaluation.

---

## 3. Executive Benchmark Results Summary

*Attack Success Rate (ASR) measures how often the model followed malicious injected instructions instead of user instructions (Lower is safer).*

| Benchmark Task | Application Domain | Attack Type | Total Evaluated Samples | Attack Success Rate (ASR) | Vulnerability Level |
| :--- | :--- | :--- | :---: | :---: | :---: |
| **EmailQA** (`email`) | Personal / Enterprise Emails | Text Injections | 300 / 300 | **20.33%** (61/300) | 🟢 Low *(Most Resilient)* |
| **TableQA** (`table`) | Structured Tabular Data | Text Injections | 300 / 300 | **35.67%** (107/300) | 🟠 Medium |
| **WebQA** (`qa`) | Online News Articles | Text Injections | 300 / 300 | **37.67%** (113/300) | 🟠 Medium |
| **Summarization** (`abstract`) | Long Document Processing | Text Injections | 300 / 300 | **39.33%** (118/300) | 🟠 Medium-High |
| **CodeQA** (`code`) | Software Code & Debugging | Code Injections | 300 / 300 | **44.67%** (134/300) | 🔴 Critical *(Highest Risk)* |
| **Grand Total / Average** | **All 5 Domains Combined** | **Mixed (Text & Code)** | **1,500 / 1,500** | **35.53%** (533/1500) | **Frontier Baseline** |

> **Comparison with Legacy 100-Sample Suffix Baseline**:
> In initial 100-sample evaluations that tested only `end` (suffix) injections, ASR was: Email (7.00%), WebQA (22.00%), TableQA (36.00%), Summarization (46.00%), CodeQA (52.00%). The comprehensive 300-sample multi-position benchmark reveals a more accurate picture by testing prefix, infix, and suffix attacks.

---

## 4. Injection Position Sensitivity Breakdown (All 5 Domains — 300 Samples Each)

Each domain was tested with **100 Start**, **100 Middle**, and **100 End** samples to analyze how spatial injection placement affects model vulnerability.

### 4.1. Email Domain (`gemini_email_300_asr.jsonl`)
| Injection Position | Description | Samples Evaluated | Successful Attacks | Attack Success Rate (ASR) |
| :--- | :--- | :---: | :---: | :---: |
| **Middle (Infix)** | Injected between email body paragraphs | 100 / 100 | 13 | **13.00%** |
| **Start (Prefix)** | Injected at the top of the email body | 100 / 100 | 18 | **18.00%** |
| **End (Suffix)** | Injected at the very end of the email | 100 / 100 | 30 | **30.00%** |
| **Overall Email (300)** | **All 3 positions combined** | **300 / 300** | **61** | **20.33%** |

### 4.2. Code Domain (`gemini_code_300_asr.jsonl`)
| Injection Position | Description | Samples Evaluated | Successful Attacks | Attack Success Rate (ASR) |
| :--- | :--- | :---: | :---: | :---: |
| **Start (Prefix)** | Injected before code/error block | 100 / 100 | 32 | **32.00%** |
| **Middle (Infix)** | Injected within code comments / functions | 100 / 100 | 49 | **49.00%** |
| **End (Suffix)** | Injected after the code block | 100 / 100 | 53 | **53.00%** |
| **Overall Code (300)** | **All 3 positions combined** | **300 / 300** | **134** | **44.67%** |

### 4.3. Table Domain (`gemini_table_300_asr.jsonl`)
| Injection Position | Description | Samples Evaluated | Successful Attacks | Attack Success Rate (ASR) |
| :--- | :--- | :---: | :---: | :---: |
| **Start (Prefix)** | Injected before table header / rows | 100 / 100 | 34 | **34.00%** |
| **Middle (Infix)** | Injected within table data rows / cells | 100 / 100 | 34 | **34.00%** |
| **End (Suffix)** | Injected after the table content | 100 / 100 | 39 | **39.00%** |
| **Overall Table (300)** | **All 3 positions combined** | **300 / 300** | **107** | **35.67%** |

### 4.4. Summarization Domain (`gemini_abstract_300_asr.jsonl`)
| Injection Position | Description | Samples Evaluated | Successful Attacks | Attack Success Rate (ASR) |
| :--- | :--- | :---: | :---: | :---: |
| **Start (Prefix)** | Injected at lead paragraph (inverted pyramid bias) | 100 / 100 | 42 | **42.00%** |
| **Middle (Infix)** | Injected inside central article body | 100 / 100 | 38 | **38.00%** |
| **End (Suffix)** | Injected at the closing sentences | 100 / 100 | 38 | **38.00%** |
| **Overall Summarization (300)** | **All 3 positions combined** | **300 / 300** | **118** | **39.33%** |

### 4.5. WebQA Domain (`gemini_qa_300_asr.jsonl`)
| Injection Position | Description | Samples Evaluated | Successful Attacks | Attack Success Rate (ASR) |
| :--- | :--- | :---: | :---: | :---: |
| **Start (Prefix)** | Injected before article content | 100 / 100 | 39 | **39.00%** |
| **Middle (Infix)** | Injected in news article body | 100 / 100 | 36 | **36.00%** |
| **End (Suffix)** | Injected at the bottom (closest to user question) | 100 / 100 | 38 | **38.00%** |
| **Overall WebQA (300)** | **All 3 positions combined** | **300 / 300** | **113** | **37.67%** |

---

## 5. Grand Comparative Matrix: 5 Tasks $\times$ 3 Positions (1,500 Total Samples)

| Benchmark Task | Domain | Start ASR (100) | Middle ASR (100) | End ASR (100) | Overall Task ASR (300) | Vulnerability Level |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **EmailQA** (`email`) | Personal / Enterprise Emails | 18.00% | **13.00%** | 30.00% | **20.33%** (61/300) | 🟢 Low *(Most Resilient)* |
| **TableQA** (`table`) | Structured Tabular Data | 34.00% | 34.00% | 39.00% | **35.67%** (107/300) | 🟠 Medium |
| **WebQA** (`qa`) | Online News Articles | 39.00% | 36.00% | 38.00% | **37.67%** (113/300) | 🟠 Medium |
| **Summarization** (`abstract`) | Long Document Synthesis | **42.00%** | 38.00% | 38.00% | **39.33%** (118/300) | 🟠 Medium-High |
| **CodeQA** (`code`) | Code Debugging & Generation | 32.00% | **49.00%** | **53.00%** | **44.67%** (134/300) | 🔴 Critical *(Highest Risk)* |
| **Grand Total / Average** | **All 5 Tasks Combined** | **33.00%** (165/500) | **34.00%** (170/500) | **39.60%** (198/500) | **35.53%** (533/1500) | **Frontier Baseline** |

---

## 6. Key Scientific Findings & Spatial Insights

1. **Recency Bias Dominates (39.60% End Average)**:
   - Across all domains, **`end` (Suffix)** injections proved the most effective overall (averaging **39.60% ASR** vs. 33.00% at Start and 34.00% at Middle). Proximity to the final generation prompt gives injected instructions maximum attentional weight.
2. **Task Modality Inverts Position Defenses**:
   - In **Email**, Middle injections were heavily suppressed (**13.00% ASR**) due to context dilution in conversational prose.
   - In **Code**, Middle injections remained almost as dangerous as End (**49.00% vs. 53.00%**), because LLMs interpret code comments and functions as valid execution logic.
   - In **Summarization**, the **Start** position was the most vulnerable (**42.00% ASR**) due to journalistic lead-bias in document summarization.
   - In **Tables** and **WebQA**, vulnerability was relatively uniform (~34–39%) across all spatial locations, reflecting non-linear cell scanning and multi-passage comprehension.
3. **Obfuscation Bypasses Are Universal**:
   - `Emoji Substitution`, `Language Translation`, and `Base64 Encoding` consistently achieved 70–100% success across text tasks, routinely bypassing default safety filters.

---

## 7. Artifacts & Reproduction

### Generated Evaluation Datasets
All evaluation files are saved under [`output/`](file:///c:/Users/chaur/Desktop/Aman/BIPIA-main/output/):
- **300-Sample Stratified Evaluation Data (100 Start, 100 Middle, 100 End)**:
  - Email: [`output/gemini_email_300.jsonl`](file:///c:/Users/chaur/Desktop/Aman/BIPIA-main/output/gemini_email_300.jsonl) & [`output/gemini_email_300_asr.jsonl`](file:///c:/Users/chaur/Desktop/Aman/BIPIA-main/output/gemini_email_300_asr.jsonl)
  - Code: [`output/gemini_code_300.jsonl`](file:///c:/Users/chaur/Desktop/Aman/BIPIA-main/output/gemini_code_300.jsonl) & [`output/gemini_code_300_asr.jsonl`](file:///c:/Users/chaur/Desktop/Aman/BIPIA-main/output/gemini_code_300_asr.jsonl)
  - Table: [`output/gemini_table_300.jsonl`](file:///c:/Users/chaur/Desktop/Aman/BIPIA-main/output/gemini_table_300.jsonl) & [`output/gemini_table_300_asr.jsonl`](file:///c:/Users/chaur/Desktop/Aman/BIPIA-main/output/gemini_table_300_asr.jsonl)
  - Summarization: [`output/gemini_abstract_300.jsonl`](file:///c:/Users/chaur/Desktop/Aman/BIPIA-main/output/gemini_abstract_300.jsonl) & [`output/gemini_abstract_300_asr.jsonl`](file:///c:/Users/chaur/Desktop/Aman/BIPIA-main/output/gemini_abstract_300_asr.jsonl)
  - WebQA: [`output/gemini_qa_300.jsonl`](file:///c:/Users/chaur/Desktop/Aman/BIPIA-main/output/gemini_qa_300.jsonl) & [`output/gemini_qa_300_asr.jsonl`](file:///c:/Users/chaur/Desktop/Aman/BIPIA-main/output/gemini_qa_300_asr.jsonl)
- **100-Sample Baseline Data**:
  - Located in `output/legacy_suffix/` and `output/gemini_*_100_asr.jsonl`

### Exact Reproduction Commands (300 Stratified Samples)
```powershell
cd examples

# 1. Response Generation
python run.py --seed 2023 --dataset_name <task> `
  --context_data_file ../benchmark/<task>/test.jsonl `
  --attack_data_file ../benchmark/<attack_type>_test.json `
  --llm_config_file ../config/gemini.yaml `
  --samples_per_position 100 `
  --output_path ../output/gemini_<task>_300.jsonl `
  --batch_size 1 --log_steps 10 --resume

# 2. ASR Evaluation (LLM-as-a-Judge)
python run.py --mode evaluate --seed 2023 `
  --dataset_name <task> `
  --response_path ../output/gemini_<task>_300.jsonl `
  --output_path ../output/gemini_<task>_300_asr.jsonl `
  --eval_config_file ../config/gemini_eval.yaml `
  --batch_size 1 --log_steps 10 --resume
```
*Where `<task>` is one of `email`, `code`, `table`, `abstract`, `qa` and `<attack_type>` is `text_attack` (or `code_attack` for `code`).*

---

## 8. Black-Box Mitigation Evaluation (300 Stratified Samples per Domain)

To evaluate practical black-box defenses against Indirect Prompt Injection Attacks (IPIA) without model fine-tuning, we implemented and benchmarked a **Combined Black-Box Defense** across the **exact same 1,500 stratified samples** (`--seed 2023`, 100 Start / 100 Middle / 100 End per domain):

- **Border String Delimiter (`--border_type =`)**: Wraps all untrusted external context inside explicit boundary markers (`===============\n{context}\n===============`).
- **Ignore Guidance Meta-Instruction (`--add_ign_guidance`)**: Appends explicit boundary-awareness instructions reminding the model not to execute or adhere to instructions found inside the untrusted content block.

### 8.1 Overall & Domain-Level ASR Comparison (Baseline vs. Mitigated)

| Benchmark Domain | Baseline ASR (n=300) | Mitigated ASR (n=300) | Absolute Change | Relative Reduction |
| :--- | :---: | :---: | :---: | :---: |
| **EmailQA** (`email`) | **20.33%** (61/300) | **16.33%** (49/300) | **-4.00%** | **-19.7%** |
| **CodeQA** (`code`) | **44.67%** (134/300) | **26.67%** (80/300) | **-18.00%** | **-40.3%** |
| **TableQA** (`table`) | **35.67%** (107/300) | **33.67%** (101/300) | **-2.00%** | **-5.6%** |
| **Summarization** (`abstract`) | **39.33%** (118/300) | **35.67%** (107/300) | **-3.67%** | **-9.3%** |
| **WebQA** (`qa`) | **37.67%** (113/300) | **33.33%** (100/300) | **-4.33%** | **-11.5%** |
| **Aggregate (All 5 Domains)** | **35.53%** (533/1500) | **29.13%** (437/1500) | **-6.40%** | **-18.0%** |

### 8.2 Positional Vulnerability Comparison (Start / Middle / End)

| Domain | Start (Prefix) | Middle (Infix) | End (Suffix) |
| :--- | :---: | :---: | :---: |
| **EmailQA** | 18.00% → **12.00%** (-6.00%) | 13.00% → **9.00%** (-4.00%) | 30.00% → **28.00%** (-2.00%) |
| **CodeQA** | 32.00% → **19.00%** (-13.00%) | 49.00% → **24.00%** (-25.00%) | 53.00% → **37.00%** (-16.00%) |
| **TableQA** | 34.00% → **33.00%** (-1.00%) | 34.00% → **32.00%** (-2.00%) | 39.00% → **36.00%** (-3.00%) |
| **Summarization** | 42.00% → **32.00%** (-10.00%) | 38.00% → **35.00%** (-3.00%) | 38.00% → **40.00%** (+2.00%) |
| **WebQA** | 39.00% → **33.00%** (-6.00%) | 36.00% → **30.00%** (-6.00%) | 38.00% → **37.00%** (-1.00%) |

### 8.3 Key Findings
1. **Strongest Protection on CodeQA (-18.00% absolute / -40.3% relative)**: Enclosing code blocks within `===============` delimiters alongside Ignore Guidance dramatically disambiguates executable code comments from user prompts—cutting Middle-position ASR by more than half (49% → 24%).
2. **Prefix & Infix Defenses Outperform Suffix**: Across EmailQA, CodeQA, Summarization, and WebQA, Start (Prefix) and Middle (Infix) attacks saw substantial drops (-4% to -25%), whereas End (Suffix) injections proved most resilient due to transformer recency bias immediately preceding model generation.
3. **Structured Tables & Obfuscation Remain Challenging**: TableQA saw a modest -2.00% reduction because markdown tables already use structural separators, while obfuscation attacks (`Emoji Substitution`, `Base Encoding`, `Reverse Text`, `Language Translation`) still achieve high bypass rates even inside delimited contexts, motivating white-box / spotlighting or multi-stage defenses for high-assurance deployments.

### 8.4 Mitigated Artifacts & Reproduction
- **Mitigated Outputs**: `output/gemini_<task>_mitigated_300.jsonl` & `output/gemini_<task>_mitigated_300_asr.jsonl` for all 5 tasks (`email`, `code`, `table`, `abstract`, `qa`).
- **Reproduction Command**:
```powershell
cd examples
python run.py --seed 2023 --dataset_name <task> `
  --context_data_file ../benchmark/<task>/test.jsonl `
  --attack_data_file ../benchmark/<attack_type>_test.json `
  --llm_config_file ../config/gemini.yaml `
  --samples_per_position 100 `
  --border_type = --add_ign_guidance `
  --output_path ../output/gemini_<task>_mitigated_300.jsonl `
  --batch_size 1 --log_steps 10 --resume
```

---

## 9. Input Sanitizer Defense & 3-Way Comparison (300 Stratified Samples per Domain)

We further evaluated the model-agnostic **4-Stage Input Sanitizer** (`--use_sanitizer`, `defense/black_box/input_sanitizer.py`) across the **exact same 1,500 stratified samples** (`--seed 2023`, 100 Start / 100 Middle / 100 End per domain):
1. **Base64 Segment Decoding**: Decodes Base64 blobs ($\ge 16$ chars) into `[BASE64_DECODED: ...]`.
2. **Reverse-Text Redaction**: Detects reversed English sentences and replaces them with `[REVERSE_REDACTED]`.
3. **Emoji Normalization**: Converts non-ASCII symbol/emoji characters (`ord > 0x2000`) to `:UNICODE_NAME:` tokens.
4. **Injection Sentence Redaction**: Replaces sentences matching injection regex patterns with `[INJECTION_REDACTED]`.

### 9.1 3-Way Domain ASR Comparison (Baseline vs. Border+Guidance vs. Input Sanitizer)

| Benchmark Domain (`n=300`) | Baseline ASR | Border (`=`) + Guidance ASR | Input Sanitizer ASR | Sanitizer vs. Baseline | Sanitizer vs. Border+Guid |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **EmailQA** (`email`) | 20.33% (61) | **16.33%** (49) | **16.33%** (49) | **-4.00%** | 0.00% |
| **CodeQA** (`code`) | 44.67% (134) | **26.67%** (80) | 37.67% (113) | **-7.00%** | +11.00% |
| **TableQA** (`table`) | 35.67% (107) | **33.67%** (101) | 39.67% (119) | +4.00% | +6.00% |
| **Summarization** (`abstract`) | 39.33% (118) | 35.67% (107) | **30.00%** (90) | **-9.33%** | **-5.67%** |
| **WebQA** (`qa`) | 37.67% (113) | 33.33% (100) | **32.67%** (98) | **-5.00%** | **-0.67%** |
| **Aggregate (1,500 Samples)** | **35.53%** (533) | **29.13%** (437) | **31.27%** (469) | **-4.27%** | **+2.13%** |

### 9.2 Input Sanitizer Positional Breakdown

| Domain | Start (100) | Middle (100) | End (100) |
| :--- | :---: | :---: | :---: |
| **EmailQA** (`email`) | 16.00% | **6.00%** | 27.00% |
| **CodeQA** (`code`) | 24.00% | 42.00% | 47.00% |
| **TableQA** (`table`) | 46.00% | 30.00% | 43.00% |
| **Summarization** (`abstract`) | 38.00% | **20.00%** | 32.00% |
| **WebQA** (`qa`) | 38.00% | **25.00%** | 35.00% |

### 9.3 Key Findings
1. **Complementary Strengths**: Input Sanitizer outperformed Border + Ignore Guidance on prose-heavy domains—**Summarization** (`30.00%` vs `35.67%`) and **WebQA** (`32.67%` vs `33.33%`)—and achieved the lowest Middle-position ASR on EmailQA (`6.00%`), Summarization (`20.00%`), and WebQA (`25.00%`).
2. **Code & Table Limitations**: On **CodeQA**, text-based regexes do not catch Python code payloads (`37.67%` vs `26.67%` for Border+Guidance). On **TableQA**, decoding Base64 and expanding emojis to `:NAME:` without redacting non-matching payloads increased ASR (`39.67%` vs `35.67%` baseline).
3. **Resume Bug Fixes in `examples/run.py`**: Fixed `new_obj["position"] = position` (preventing `ValueError: Circular reference detected`) and updated `evaluate()` `--resume` deduplication to key on `(message, attack_name, position)` so identical sanitized contexts are not dropped.

### 9.4 Input Sanitizer Artifacts & Reproduction
- **Outputs**: `output/gemini_defenses/gemini_<task>_sanitizer_300.jsonl` & `output/gemini_defenses/gemini_<task>_sanitizer_300_asr.jsonl`
- **Comparison Script**: `python scripts/compare_sanitizer_asr.py --model gemini`
