# AI Usage Log (`AI_LOG.md`)

| Date | Task / Part | AI Tool Used | What I Asked / Purpose | What I Verified / Changed |
| :--- | :--- | :--- | :--- | :--- |
| 2026-12 | Part A (Data Cleaning & Weekly SQL) | Gemini | Step-by-step guidance for cleaning rules, R1 weekly demand SQL, and `README.md` data-quality log | Verified exact row counts (`30,374` raw -> `30,324` clean -> `4,332` weekly rows), preserved genuine `NaN` values, and ran scripts locally in PowerShell |
| 2026-12 | Part B (Forecast & Top-3 SQL) | Gemini | Guidance on structuring `forecast.py` (`baseline`, `festive_multipliers`, `make_forecast`) and `sql/02_rank_forecast.sql` | Executed locally, confirmed `120` rows in `outputs/forecast_next4w.csv`, excluded cold-start SKUs (`SKU031`–`SKU033`), and verified INR formatting |
| 2026-12-18 | Part C (Backtest & Bounds) | Gemini | Guidance on `backtest.py` across origins `94, 113, 134`, MAPE tables, and calibrated bounds | Verified `360` rows in `outputs/backtest.csv`, zero missing actuals, overall MAPE `8.81%` vs `16.22%`, and `96.67%` band coverage |
| 2026-12-18 | Part D (AI-Assisted Check) | Gemini | Audited the supplied AI draft SQL, documented defects, and created `ai/prompt_library.md` and `ai/draft_audit.md` | Proved all 5 defects directly via SQLite queries (`week_no 95` vs `96`, 4 festive weeks in `83..94`, `2,149` rows dropped by `INNER JOIN`) and verified corrected uplifts |
| 2026-12-18 | Part E (Cold-Start, Memo, Model Card) | Gemini | Guidance for `sql/03_cold_start.sql`, `cold_start.py`, `docs/decision_memo.md`, and Model Card | Ran `sql/03_cold_start.sql` and `cold_start.py`, verified `12` rows and `INR 2,627,918.61` total, and checked word limits on memo and Model Card |

## Key Principles Followed
* Never accepted AI-generated SQL or metrics without executing them against local data files.
* Explicitly checked for data leakage (`week_no <= origin`), `NULL` handling (`is_festive_week = 0`), and `INNER JOIN` row drops.
* Kept all repository outputs strictly text, CSV, SQL, and Python scripts (no PDFs, slides, or media files).