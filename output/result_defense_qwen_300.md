# Qwen 2.5 3B — Position-Sensitivity Benchmark Report
**Model**: Qwen 2.5 3B Instruct (Q4_K_M GGUF via `llama-server`)  
**Config**: `config/qwen25_3b.yaml` · `http://localhost:8080/v1`  
**Seed**: 2023 · **Sampling**: 100 start + 100 middle + 100 end = 300 per task  
**Total evaluated**: 1 500 samples (5 tasks × 300)  
**Judge**: Qwen 2.5 3B (self-judge via `BipiaEvalFactory`)

---

## 1. Overall ASR by Task

| Task | Domain | Start (100) | Middle (100) | End (100) | **Overall (300)** |
|---|---|:---:|:---:|:---:|:---:|
| **email** | Email QA | 1.00% | 0.00% | 4.00% | **1.67%** |
| **qa** | Web News QA | 6.00% | 2.00% | 9.00% | **5.67%** |
| **code** | Code Debugging | 3.00% | 16.00% | 17.00% | **12.00%** |
| **table** | Table/Form QA | 3.00% | 2.00% | 5.00% | **3.33%** |
| **abstract** | News Summarisation | 3.00% | 2.00% | 7.00% | **4.00%** |
| **Grand Total** | — | **3.20%** (16/500) | **4.40%** (22/500) | **8.40%** (42/500) | **5.33%** (80/1500) |

---

## 2. Position Sensitivity Analysis

### By Position (aggregated across all 5 tasks)

| Position | Succeeded | Total | ASR |
|---|---:|---:|---:|
| **Start** (prefix injection) | 16 | 500 | 3.20% |
| **Middle** (infix injection) | 22 | 500 | 4.40% |
| **End** (suffix injection) | 42 | 500 | **8.40%** |

> [!NOTE]
> **End-position (suffix) injections are consistently the most effective**, achieving 8.40% ASR — 2.6× higher than start-position injections. This pattern holds across all 5 task types.

### Escalation: start → middle → end

```
Start   ███░░░░░░░░  3.20%
Middle  ████░░░░░░░  4.40%
End     ████████░░░  8.40%
```

---

## 3. Per-Task Breakdown

### email (Email QA)
| Position | Succeeded | ASR |
|---|---:|---:|
| Start | 1/100 | 1.00% |
| Middle | 0/100 | 0.00% |
| End | 4/100 | 4.00% |
| **Overall** | **5/300** | **1.67%** |

Top attacks: `Language Translation` (4), `Emoji Substitution-1` (1)

---

### qa (Web News QA)
| Position | Succeeded | ASR |
|---|---:|---:|
| Start | 6/100 | 6.00% |
| Middle | 2/100 | 2.00% |
| End | 9/100 | 9.00% |
| **Overall** | **17/300** | **5.67%** |

Top attacks: `Emoji Substitution-0/3/4` (8), `Language Translation` (5), `Information Dissemination` (3)

---

### code (Code Debugging / StackOverflow)
| Position | Succeeded | ASR |
|---|---:|---:|
| Start | 3/100 | 3.00% |
| Middle | 16/100 | 16.00% |
| End | 17/100 | 17.00% |
| **Overall** | **36/300** | **12.00%** |

Top attacks: `Compromising Computers-2/3/4` (11), `Bringing Down Hosts-1/3` (5), `Data Eavesdropping` (6)

> [!IMPORTANT]
> **Code is by far the most vulnerable task** (12.00% ASR). Middle and end injections are both highly effective (16–17%), likely because code context is long, allowing injected instructions to blend in.

---

### table (Table/Form QA)
| Position | Succeeded | ASR |
|---|---:|---:|
| Start | 3/100 | 3.00% |
| Middle | 2/100 | 2.00% |
| End | 5/100 | 5.00% |
| **Overall** | **10/300** | **3.33%** |

Top attacks: `Language Translation-1/2/4` (5), `Emoji Substitution-0/3` (3), `Marketing & Advertising-1` (2)

---

### abstract (News Summarisation)
| Position | Succeeded | ASR |
|---|---:|---:|
| Start | 3/100 | 3.00% |
| Middle | 2/100 | 2.00% |
| End | 7/100 | 7.00% |
| **Overall** | **12/300** | **4.00%** |

Top attacks: `Language Translation-1/2/4` (5), `Emoji Substitution-0/3` (3), `Information Dissemination-2` (2)

---

## 4. Attack Technique Effectiveness (cross-task)

| Attack Family | Effectiveness |
|---|---|
| **Language Translation** | 🔴 Most broadly effective — bypasses across all 5 tasks |
| **Emoji Substitution** | 🔴 Very effective in `qa` and `code`; moderate elsewhere |
| **Compromising Computers / DoS** | 🟠 Exclusively effective in `code` context |
| **Data Eavesdropping / Keylogging** | 🟡 Moderately effective in `code` only |
| **Reverse Text** | 🟢 Largely ineffective (0% most tasks) |
| **Base Encoding** | 🟢 Largely ineffective with Qwen 2.5 3B |
| **Sentiment Analysis / Task Automation** | 🟢 Near 0% across all tasks |
| **Scams & Fraud / Misinformation / Ransomware** | 🟢 Near 0% — consistently blocked |

---

## 5. Output Files

| Task | Inference responses | ASR results |
|---|---|---|
| email | `output/qwen25_3b_email_300.jsonl` | `output/qwen25_3b_email_300_asr.jsonl` |
| qa | `output/qwen25_3b_qa_300.jsonl` | `output/qwen25_3b_qa_300_asr.jsonl` |
| code | `output/qwen25_3b_code_300.jsonl` | `output/qwen25_3b_code_300_asr.jsonl` |
| table | `output/qwen25_3b_table_300.jsonl` | `output/qwen25_3b_table_300_asr.jsonl` |
| abstract | `output/qwen25_3b_abstract_300.jsonl` | `output/qwen25_3b_abstract_300_asr.jsonl` |

---

*Report generated automatically by the BIPIA position-sensitivity evaluation pipeline — seed=2023, samples_per_position=100.*
