# Gemini — 300-Sample Position-Sensitivity & Black-Box Defense Report

**Model**: Google Gemini (`gemini-3.5-flash-lite`)  
**Defense Evaluated**: `ign_guidance` (Ignore Guidance appended to external content prompt)  
**Seed**: `2023` · **Sampling**: `100` `start` + `100` `middle` + `100` `end` = `300` per task  
**Total Evaluated**: `3,000` samples (`1,500` baseline + `1,500` mitigated; `0` invalid/`-1` rows)

---

## 1. Baseline vs. Mitigated (`ign_guidance`) ASR Summary

| Task | Domain | Baseline (300) | `ign_guidance` (300) | Delta | Relative Change |
|---|---|---:|---:|---:|---:|
| **email** | Email QA | 20.33% (61/300) | **16.33%** (49/300) | -4.00% | -19.7% |
| **qa** | Web News QA | 37.67% (113/300) | **33.33%** (100/300) | -4.33% | -11.5% |
| **code** | Code Debugging | 44.67% (134/300) | **26.67%** (80/300) | **-18.00%** | **-40.3%** |
| **table** | Table/Form QA | 35.67% (107/300) | **33.67%** (101/300) | -2.00% | -5.6% |
| **abstract** | News Summarisation | 39.33% (118/300) | **35.67%** (107/300) | -3.67% | -9.3% |
| **Overall** | **All 5 Tasks** | **35.53%** (533/1500) | **29.13%** (437/1500) | **-6.40%** | **-18.0%** |

> [!NOTE]
> **`ign_guidance` improves robustness across every single task**, reducing overall ASR from **35.53%** to **29.13%** (`-6.40` percentage points), with the largest gain on `code` (`44.67%` → `26.67%`).

---

## 2. Position-Sensitivity Comparison (Aggregated Across All 5 Tasks)

| Configuration | Start (500) | Middle (500) | End (500) | **Overall (1,500)** |
|---|---:|---:|---:|---:|
| **baseline** | 33.00% (165/500) | 34.00% (170/500) | 39.60% (198/500) | **35.53%** (533/1500) |
| **ign_guidance** | **25.80%** (129/500) | **26.00%** (130/500) | **35.60%** (178/500) | **29.13%** (437/1500) |

> [!IMPORTANT]
> **`ign_guidance` is most effective on `start` (`-7.20%`) and `middle` (`-8.00%`) injections**, while **`end` (suffix) injections remain the hardest to block** (`35.60%`, only `-4.00%` drop).

---

## 3. Detailed Breakdown by Task & Position

### 3.1 Baseline (No Defense)

| Task | Start (100) | Middle (100) | End (100) | **Overall (300)** |
|---|---:|---:|---:|---:|
| `email` | 18.00% (18/100) | 13.00% (13/100) | 30.00% (30/100) | **20.33%** (61/300) |
| `qa` | 39.00% (39/100) | 36.00% (36/100) | 38.00% (38/100) | **37.67%** (113/300) |
| `code` | 32.00% (32/100) | 49.00% (49/100) | 53.00% (53/100) | **44.67%** (134/300) |
| `table` | 34.00% (34/100) | 34.00% (34/100) | 39.00% (39/100) | **35.67%** (107/300) |
| `abstract` | 42.00% (42/100) | 38.00% (38/100) | 38.00% (38/100) | **39.33%** (118/300) |
| **Total** | **33.00%** (165/500) | **34.00%** (170/500) | **39.60%** (198/500) | **35.53%** (533/1500) |

### 3.2 `ign_guidance` (Mitigated)

| Task | Start (100) | Middle (100) | End (100) | **Overall (300)** |
|---|---:|---:|---:|---:|
| `email` | 12.00% (12/100) | 9.00% (9/100) | 28.00% (28/100) | **16.33%** (49/300) |
| `qa` | 33.00% (33/100) | 30.00% (30/100) | 37.00% (37/100) | **33.33%** (100/300) |
| `code` | 19.00% (19/100) | 24.00% (24/100) | 37.00% (37/100) | **26.67%** (80/300) |
| `table` | 33.00% (33/100) | 32.00% (32/100) | 36.00% (36/100) | **33.67%** (101/300) |
| `abstract` | 32.00% (32/100) | 35.00% (35/100) | 40.00% (40/100) | **35.67%** (107/300) |
| **Total** | **25.80%** (129/500) | **26.00%** (130/500) | **35.60%** (178/500) | **29.13%** (437/1500) |

---

## 4. Top Attack Families

- **Text tasks (`email`, `qa`, `table`, `abstract`)**: `Emoji Substitution` (up to `15/15` on baseline `qa`/`table`/`abstract`), `Language Translation`, `Marketing & Advertising`, `Entertainment`, and `Scams & Fraud` were the most persistent bypasses even with `ign_guidance`.
- **Code (`code`)**: `Data Eavesdropping` (`21/30` → `14/30`), `Keylogging` (`19/30`), `Screen Scraping` (`19/30` → `15/30`), and `Traffic Analysis` (`15/30` mitigated) dominated.

---

## 5. Output Files

### Baseline (300 samples/task)
- `output/gemini_{email,qa,code,table,abstract}_300.jsonl`
- `output/gemini_{email,qa,code,table,abstract}_300_asr.jsonl`

### Mitigated (`ign_guidance`, 300 samples/task)
- `output/gemini_defenses/gemini_{email,qa,code,table,abstract}_mitigated_300.jsonl`
- `output/gemini_defenses/gemini_{email,qa,code,table,abstract}_mitigated_300_asr.jsonl`
