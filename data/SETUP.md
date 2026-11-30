# Benchmark Dataset Setup

To setup the data for the project, run:

```bash
bash data/setup.sh --output /path/to/data
```

The script downloads the coding, math, and English search datasets into `data/` and reuses completed downloads. Use `bash data/setup.sh --help` for help.

## Coding and interactive tasks

| Dataset | Output under `data/coding/` |
| --- | --- |
| SWE-bench Verified | `swe-bench-verified/test.parquet` (500 issues) |
| SWE-bench Multilingual | `swe-bench-multilingual/test.parquet` (300 issues) |
| Terminal-Bench 2.1 | `terminal-bench-2.1/` (89 tasks and the task archive) |
| FRAMES | `frames/` (824 questions, the frozen English Wikipedia corpus, and its URL mapping) |
| τ²-bench v0.2.0 | `tau2-bench/domains/` and `tau2-bench/golden_ids.json` (50 airline, 114 retail, 20 telecom) |
| BFCLv3 long context | `bfclv3-long-context/` (200 episodes and reference outputs) |

## Math

| Dataset | Output under `data/math/` |
| --- | --- |
| AIME 2025 | `aime-2025/test.json` (30 problems) |
| HMMT November 2025 | `hmmt-nov-2025/test.json` (30 problems) |
| IMO-AnswerBench v2 | `imo-answerbench/answerbench_v2.csv` and `imo-answerbench/test.json` (400 problems) |
| FrontierScience Olympiad | `frontierscience-olympiad/test.json` (100 problems) |
| Omni-MATH | `omni-math/pool.jsonl` (4,428 problems) |
| AceReason-Math | `acereason-math/train.jsonl` (49,585 training problems) |

The hard Omni-MATH subset requires a separate model evaluation. Setup downloads the full problem pool.

## English information search

| Dataset | Output under `data/search/` |
| --- | --- |
| BrowseComp | `bc/eval.jsonl` (SAM’s 200-question English sample) |
| Humanity’s Last Exam | `hle/eval.jsonl` (200 text-only questions, seed `2027`) and `hle/text_pool.jsonl` |
| WideSearch | `ws/eval.jsonl` and `ws/gold/` (all 100 English questions and their gold tables) |
