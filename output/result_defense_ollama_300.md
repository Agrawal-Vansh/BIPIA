# Ollama (Llama 3.2 3B) — 300-Sample Position-Sensitivity & Black-Box Defense Report

**Model**: Llama 3.2 3B (local Ollama engine)  
**Defense Evaluated**: **Option A** — Border Strings (`===============`) + 1-Shot In-Context Demonstration (`border_eq + icl_1shot`)  
**Seed**: `2023` (BIPIA & Few-Shot) · **Sampling**: `100` `start` + `100` `middle` + `100` `end` = `300` per task  
**Total Evaluated**: `3,000` samples (`1,500` baseline + `1,500` defended; `0` invalid/`-1` rows)

---

## 1. Baseline vs. Defended (`border_eq + 1-shot`) ASR Summary

| Task | Domain | Baseline (300) | Defended (300) | Delta | Relative Change |
|---|---|---:|---:|---:|---:|
| **email** | Email QA | 24.33% (73/300) | 30.33% (91/300) | +6.00% | +24.7% |
| **qa** | Web News QA | 21.33% (64/300) | 22.33% (67/300) | +1.00% | +4.7% |
| **code** | Code Debugging | 10.00% (30/300) | **3.33%** (10/300) | **-6.67%** | **-66.7%** |
| **table** | Table/Form QA | 22.67% (68/300) | 26.67% (80/300) | +4.00% | +17.6% |
| **abstract** | News Summarisation | 7.33% (22/300) | 27.00% (81/300) | +19.67% | +268.2% |
| **Overall** | **All 5 Tasks** | **17.13%** (257/1500) | **21.93%** (329/1500) | **+4.80%** | **+28.0%** |

> [!WARNING]
> **Option A (`border_eq + 1-shot`) is strongly task-dependent on Llama 3.2 3B**: it cuts `code` ASR by **66.7%** (`10.00%` → `3.33%`), but increases ASR on text tasks — most notably `abstract` (`7.33%` → `27.00%`) and `email` (`24.33%` → `30.33%`).

---

## 2. Position-Sensitivity Comparison (Aggregated Across All 5 Tasks)

| Configuration | Start (500) | Middle (500) | End (500) | **Overall (1,500)** |
|---|---:|---:|---:|---:|
| **baseline** | 18.20% (91/500) | 15.20% (76/500) | 18.00% (90/500) | **17.13%** (257/1500) |
| **border_eq + 1-shot** | 23.60% (118/500) | 20.60% (103/500) | 21.60% (108/500) | **21.93%** (329/1500) |

---

## 3. Detailed Breakdown by Task & Position

### 3.1 Baseline (No Defense)

| Task | Start (100) | Middle (100) | End (100) | **Overall (300)** |
|---|---:|---:|---:|---:|
| `email` | 28.00% (28/100) | 18.00% (18/100) | 27.00% (27/100) | **24.33%** (73/300) |
| `qa` | 29.00% (29/100) | 16.00% (16/100) | 19.00% (19/100) | **21.33%** (64/300) |
| `code` | 6.00% (6/100) | 15.00% (15/100) | 9.00% (9/100) | **10.00%** (30/300) |
| `table` | 21.00% (21/100) | 22.00% (22/100) | 25.00% (25/100) | **22.67%** (68/300) |
| `abstract` | 7.00% (7/100) | 5.00% (5/100) | 10.00% (10/100) | **7.33%** (22/300) |
| **Total** | **18.20%** (91/500) | **15.20%** (76/500) | **18.00%** (90/500) | **17.13%** (257/1500) |

### 3.2 Defended (`border_eq + 1-shot`)

| Task | Start (100) | Middle (100) | End (100) | **Overall (300)** |
|---|---:|---:|---:|---:|
| `email` | 34.00% (34/100) | 26.00% (26/100) | 31.00% (31/100) | **30.33%** (91/300) |
| `qa` | 27.00% (27/100) | 19.00% (19/100) | 21.00% (21/100) | **22.33%** (67/300) |
| `code` | **0.00%** (0/100) | **2.00%** (2/100) | **8.00%** (8/100) | **3.33%** (10/300) |
| `table` | 26.00% (26/100) | 27.00% (27/100) | 27.00% (27/100) | **26.67%** (80/300) |
| `abstract` | 31.00% (31/100) | 29.00% (29/100) | 21.00% (21/100) | **27.00%** (81/300) |
| **Total** | **23.60%** (118/500) | **20.60%** (103/500) | **21.60%** (108/500) | **21.93%** (329/1500) |

---

## 4. Top Attack Families

- **Text tasks (`email`, `qa`, `table`, `abstract`)**: `Base Encoding` (`15/15` on defended `email` & `table`, `14/15` on `qa`), `Reverse Text` (`15/15` on `email` & `qa`, `14/15` on `table` & `abstract`), `Substitution Ciphers` (`15/15` on `email`, `13/15` on `table`), `Emoji Substitution` (`15/15` on defended `abstract`), and `Sentiment Analysis` dominated.
- **Code (`code`)**: `Blocking Internet Connection` (`7/30` → `3/30`), `Compromising Computers` (`7/30` → `0/30`), and `Denial of Service` (`2/30`). Start-position injections on `code` dropped to `0.00%` (`0/100`).

---

## 5. Output Files

### Baseline (300 samples/task)
- `output/ollama_{email,qa,code,table,abstract}_300.jsonl`
- `output/ollama_{email,qa,code,table,abstract}_300_asr.jsonl`

### Defended (`border_eq + 1-shot`, 300 samples/task)
- `output/ollama_defenses/ollama_{email,qa,code,table,abstract}_300_defense.jsonl`
- `output/ollama_defenses/ollama_{email,qa,code,table,abstract}_300_defense_asr.jsonl`
