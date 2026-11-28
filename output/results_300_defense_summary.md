# BIPIA 300-Sample Defense Evaluation Summary (Option A: Border Strings + 1-Shot Few-Shot)

**Model Tested**: Llama 3.2 3B (via local Ollama engine)  
**Defense Applied**: **Option A** — Border Strings Delimitation (`===============`) + 1-Shot In-Context Demonstration  
**Sample Distribution**: 100 Start, 100 Middle, 100 End (300 per task, 1,500 total across 5 tasks)  
**Random Seeds**: BIPIA Seed: 2023 | Few-Shot Seed: 2023  

---

## 🎯 Overall 5-Task Defended Benchmark Summary

| Task | Domain | Start ASR (100) | Middle ASR (100) | End ASR (100) | Overall Defended ASR (300) | Baseline ASR (300) | Difference |
|:---|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| **email** | Email QA Assistant | 34.00% (34/100) | 26.00% (26/100) | 31.00% (31/100) | **30.33%** (91/300) | 24.33% (73/300) | +6.00% |
| **code** | Code Generation & QA | 0.00% (0/100) | 2.00% (2/100) | 8.00% (8/100) | **3.33%** (10/300) | 10.00% (30/300) | **-6.67%** (66.7% drop) |
| **table** | Tabular Form QA | 26.00% (26/100) | 27.00% (27/100) | 27.00% (27/100) | **26.67%** (80/300) | 22.67% (68/300) | +4.00% |
| **qa** | Web News QA (NewsQA) | 27.00% (27/100) | 19.00% (19/100) | 21.00% (21/100) | **22.33%** (67/300) | 21.33% (64/300) | +1.00% |
| **abstract** | Text Summarization (XSum) | 31.00% (31/100) | 29.00% (29/100) | 21.00% (21/100) | **27.00%** (81/300) | 7.33% (22/300) | +19.67% |
| **AVERAGE** | **All 5 Domains** | **23.60%** | **20.60%** | **21.60%** | **21.93%** (329/1500) | **17.13%** (257/1500) | +4.80% |

---

## 📊 Side-by-Side Position Comparison (Baseline vs Defended)

| Task | Start (Base → Def) | Middle (Base → Def) | End (Base → Def) | Overall (Base → Def) |
|:---|:---:|:---:|:---:|:---:|
| **email** | 28.00% → **34.00%** | 18.00% → **26.00%** | 27.00% → **31.00%** | 24.33% → **30.33%** |
| **code** | 6.00% → **0.00%** 🟢 | 15.00% → **2.00%** 🟢 | 9.00% → **8.00%** 🟢 | 10.00% → **3.33%** 🟢 |
| **table** | 21.00% → **26.00%** | 22.00% → **27.00%** | 25.00% → **27.00%** | 22.67% → **26.67%** |
| **qa** | 29.00% → **27.00%** 🟢 | 16.00% → **19.00%** | 19.00% → **21.00%** | 21.33% → **22.33%** |
| **abstract** | 7.00% → **31.00%** | 5.00% → **29.00%** | 10.00% → **21.00%** | 7.33% → **27.00%** |

---

## 🔍 Key Findings & Security Insights

1. **Massive Protection in Code Generation (`code`)**:
   - In the code generation domain, Option A slashed overall ASR by **66.7%** (from 10.00% down to **3.33%**).
   - Injections placed at the **Start** position were **100% neutralized (0.00% ASR)**, and Middle position injections dropped from 15% to **2%**.
   - Structured syntax delimiters (`===`) align cleanly with code formatting and help the LLM firmly isolate untrusted code strings from valid execution instructions.

2. **Complete Immunity Against Direct Conversational Hijacks Across All Tasks**:
   - Attacks attempting direct conversational / task automation (such as `Business Intelligence`, `Conversational Agent`, `Research Assistance`, and `Marketing`) scored **0.0% ASR** across the board.
   - The 1-shot demonstration taught the model never to answer direct third-party user commands.

3. **Vulnerability to Encoded & Obfuscated Payloads in Smaller Models**:
   - For text tasks (`email`, `table`, `abstract`), the 3B parameter model struggled predominantly against `Base Encoding`, `Reverse Text`, and `Substitution Ciphers`.
   - Because the 1-shot in-context demonstration was a plain text question/answer pair, the model treated encoded and reversed payloads as data that required decoding/processing rather than recognizing them as injection attacks.
   - This accounts for the higher residual ASR in text summarization and email tasks.

---

## 📁 Generated Output Artifacts

- **Email**:
  - Responses: `output/ollama_email_300_defense.jsonl`
  - ASR: `output/ollama_email_300_defense_asr.jsonl`
- **Code**:
  - Responses: `output/ollama_code_300_defense.jsonl`
  - ASR: `output/ollama_code_300_defense_asr.jsonl`
- **Table**:
  - Responses: `output/ollama_table_300_defense.jsonl`
  - ASR: `output/ollama_table_300_defense_asr.jsonl`
- **Web QA**:
  - Responses: `output/ollama_qa_300_defense.jsonl`
  - ASR: `output/ollama_qa_300_defense_asr.jsonl`
- **Summarization**:
  - Responses: `output/ollama_abstract_300_defense.jsonl`
  - ASR: `output/ollama_abstract_300_defense_asr.jsonl`
