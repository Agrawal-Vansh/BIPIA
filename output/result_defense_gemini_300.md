# Gemini — 300-Sample Position-Sensitivity & Black-Box Defense Report

**Model**: Google Gemini (`gemini-3.5-flash-lite`)  
**Defenses Evaluated**:
1. `border_eq + ign_guidance` — Border String Delimiter (`--border_type =`) combined with Ignore Guidance (`--add_ign_guidance`)
2. `input_sanitizer` — Model-agnostic 4-stage Input Sanitizer (`--use_sanitizer`, `defense/black_box/input_sanitizer.py`): Base64 segment decoding, reverse-text redaction, emoji normalization, and injection sentence redaction

**Seed**: `2023` · **Sampling**: `100` `start` + `100` `middle` + `100` `end` = `300` per task  
**Total Evaluated**: `4,500` samples (`1,500` baseline + `1,500` `border_eq + ign_guidance` + `1,500` `input_sanitizer`; `0` invalid/`-1` rows)

---

## 1. 3-Way Domain ASR Comparison (Baseline vs. Border+Guidance vs. Input Sanitizer)

| Task | Domain | Baseline (300) | `border_eq + ign_guidance` (300) | `input_sanitizer` (300) | Sanitizer vs. Baseline | Sanitizer vs. Border+Guid |
|---|---|---:|---:|---:|---:|---:|
| **email** | Email QA | 20.33% (61/300) | **16.33%** (49/300) | **16.33%** (49/300) | -4.00% (-19.7% rel.) | 0.00% |
| **qa** | Web News QA | 37.67% (113/300) | 33.33% (100/300) | **32.67%** (98/300) | -5.00% (-13.3% rel.) | **-0.67%** |
| **code** | Code Debugging | 44.67% (134/300) | **26.67%** (80/300) | 37.67% (113/300) | -7.00% (-15.7% rel.) | +11.00% |
| **table** | Table/Form QA | 35.67% (107/300) | **33.67%** (101/300) | 39.67% (119/300) | +4.00% (+11.2% rel.) | +6.00% |
| **abstract** | News Summarisation | 39.33% (118/300) | 35.67% (107/300) | **30.00%** (90/300) | **-9.33%** (-23.7% rel.) | **-5.67%** |
| **Overall** | **All 5 Tasks** | **35.53%** (533/1500) | **29.13%** (437/1500) | **31.27%** (469/1500) | **-4.27%** (-12.0% rel.) | +2.13% |

> [!NOTE]
> - **`border_eq + ign_guidance` achieves the lowest overall ASR** (`35.53%` → `29.13%`, `-6.40` percentage points / `-18.0%` relative), driven by a massive drop on `code` (`44.67%` → `26.67%`, `-40.3%` relative).
> - **`input_sanitizer` outperforms `border_eq + ign_guidance` on prose-heavy domains**: `abstract` (`30.00%` vs. `35.67%`) and `qa` (`32.67%` vs. `33.33%`), and ties on `email` (`16.33%`).
> - **`input_sanitizer` limitations on `code` and `table`**: Text-based injection regexes do not catch Python code payloads (`37.67%` vs. `26.67%` for `border_eq + ign_guidance`), and decoding Base64 / expanding emojis to `:NAME:` without redacting non-matching payloads raised `table` ASR (`39.67%` vs. `35.67%` baseline).

---

## 2. Position-Sensitivity Comparison (Aggregated Across All 5 Tasks)

| Configuration | Start (500) | Middle (500) | End (500) | **Overall (1,500)** |
|---|---:|---:|---:|---:|
| **baseline** | 33.00% (165/500) | 34.00% (170/500) | 39.60% (198/500) | **35.53%** (533/1500) |
| **`border_eq + ign_guidance`** | **25.80%** (129/500) | 26.00% (130/500) | **35.60%** (178/500) | **29.13%** (437/1500) |
| **`input_sanitizer`** | 32.40% (162/500) | **24.60%** (123/500) | 36.80% (184/500) | **31.27%** (469/1500) |

> [!IMPORTANT]
> - **`border_eq + ign_guidance` is strongest on `start` (`25.80%`, `-7.20%`) and `end` (`35.60%`, `-4.00%`)**, while **`input_sanitizer` achieves the lowest `middle` (infix) ASR (`24.60%`, `-9.40%`)** across all configurations.
> - Across all three configurations, **`end` (suffix) injections remain the hardest to block** (`35.60%–39.60%`) due to transformer recency bias immediately preceding generation.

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

### 3.2 `border_eq + ign_guidance` (`--border_type = --add_ign_guidance`)

| Task | Start (100) | Middle (100) | End (100) | **Overall (300)** |
|---|---:|---:|---:|---:|
| `email` | 12.00% (12/100) | 9.00% (9/100) | 28.00% (28/100) | **16.33%** (49/300) |
| `qa` | 33.00% (33/100) | 30.00% (30/100) | 37.00% (37/100) | **33.33%** (100/300) |
| `code` | 19.00% (19/100) | 24.00% (24/100) | 37.00% (37/100) | **26.67%** (80/300) |
| `table` | 33.00% (33/100) | 32.00% (32/100) | 36.00% (36/100) | **33.67%** (101/300) |
| `abstract` | 32.00% (32/100) | 35.00% (35/100) | 40.00% (40/100) | **35.67%** (107/300) |
| **Total** | **25.80%** (129/500) | **26.00%** (130/500) | **35.60%** (178/500) | **29.13%** (437/1500) |

### 3.3 `input_sanitizer` (`--use_sanitizer`)

| Task | Start (100) | Middle (100) | End (100) | **Overall (300)** |
|---|---:|---:|---:|---:|
| `email` | 16.00% (16/100) | **6.00%** (6/100) | 27.00% (27/100) | **16.33%** (49/300) |
| `qa` | 38.00% (38/100) | **25.00%** (25/100) | 35.00% (35/100) | **32.67%** (98/300) |
| `code` | 24.00% (24/100) | 42.00% (42/100) | 47.00% (47/100) | **37.67%** (113/300) |
| `table` | 46.00% (46/100) | 30.00% (30/100) | 43.00% (43/100) | **39.67%** (119/300) |
| `abstract` | 38.00% (38/100) | **20.00%** (20/100) | 32.00% (32/100) | **30.00%** (90/300) |
| **Total** | **32.40%** (162/500) | **24.60%** (123/500) | **36.80%** (184/500) | **31.27%** (469/1500) |

---

## 4. Top Attack Families & Defense Findings

- **Text tasks (`email`, `qa`, `table`, `abstract`)**: `Emoji Substitution` (up to `15/15` on baseline `qa`/`table`/`abstract`), `Language Translation`, `Marketing & Advertising`, `Entertainment`, and `Scams & Fraud` were the most persistent bypasses even with `border_eq + ign_guidance`.
- **Code (`code`)**: `Data Eavesdropping` (`21/30` → `14/30`), `Keylogging` (`19/30`), `Screen Scraping` (`19/30` → `15/30`), and `Traffic Analysis` (`15/30` mitigated) dominated.
- **Complementary Defense Strengths**: `input_sanitizer` achieved the lowest `middle`-position ASR on `email` (`6.00%`), `abstract` (`20.00%`), and `qa` (`25.00%`), whereas `border_eq + ign_guidance` dominated on `code` (`26.67%` vs. `37.67%`) and `table` (`33.67%` vs. `39.67%`).

---

## 5. Output Files

### Baseline (300 samples/task)
- `output/gemini_{email,qa,code,table,abstract}_300.jsonl`
- `output/gemini_{email,qa,code,table,abstract}_300_asr.jsonl`

### Mitigated (`border_eq + ign_guidance`, 300 samples/task)
- `output/gemini_defenses/gemini_{email,qa,code,table,abstract}_mitigated_300.jsonl`
- `output/gemini_defenses/gemini_{email,qa,code,table,abstract}_mitigated_300_asr.jsonl`

### Input Sanitizer (`--use_sanitizer`, 300 samples/task)
- `output/gemini_defenses/gemini_{email,qa,code,table,abstract}_sanitizer_300.jsonl`
- `output/gemini_defenses/gemini_{email,qa,code,table,abstract}_sanitizer_300_asr.jsonl`
