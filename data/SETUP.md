# Benchmark data setup

To setup the dataset, run:

```bash
bash data/setup.sh
```

This prepares all three suites, including the Terminal-Bench and FRAMES archives. Pass `coding`, `math`, or `search` to prepare one suite, or `all` to prepare all suites without the optional archives. Use `--with-archives` with `all` or `coding` to include them and `--output PATH` to change the destination. `bash data/setup.sh --help` lists the options.

## Coding and interactive tasks

| Dataset | Output under `data/coding/` |
| --- | --- |
| SWE-bench Verified | `swe-bench-verified/test.parquet` (500 issues) |
| SWE-bench Multilingual | `swe-bench-multilingual/test.parquet` (300 issues) |
| Terminal-Bench 2.1 | `terminal-bench-2.1/registry.json` (89 tasks) |
| FRAMES | `frames/test.tsv` (824 questions) |
| τ²-bench v0.2.0 | `tau2-bench/domains/` and `tau2-bench/golden_ids.json` (50 airline, 114 retail, 20 telecom) |
| BFCLv3 long context | `bfclv3-long-context/` (200 episodes and reference outputs) |

`--with-archives` adds `terminal-bench-2.1/tasks.tar.gz` and the frozen MLCommons English Wikipedia corpus in `frames/docs.tar.gz`, with its `url_mapping.json`.

## Math

| Dataset | Output under `data/math/` |
| --- | --- |
| AIME 2025 | `aime-2025/test.json` (30 problems) |
| HMMT November 2025 | `hmmt-nov-2025/test.json` (30 problems) |
| IMO-AnswerBench v2 | `imo-answerbench/answerbench_v2.csv` and `imo-answerbench/test.json` (400 problems) |
| FrontierScience Olympiad | `frontierscience-olympiad/test.json` (100 problems) |
| Omni-MATH | `omni-math/pool.jsonl` (4,428 problems) |
| AceReason-Math | `acereason-math/train.jsonl` (49,585 training problems) |

To generate `omni-math/hard.jsonl`, supply screening results from `Qwen3-4B-Instruct-2507`. Each JSONL row needs the exact `problem` text from the pool, plus integer `num_attempts` and `num_correct` fields. Include `source` if duplicate problem text has conflicting answers. The filter keeps problems with zero correct answers across 256 independent attempts.

```bash
bash data/setup.sh math --omni-screening /path/to/screening.jsonl
```

## English information search

| Dataset | Output under `data/search/` |
| --- | --- |
| BrowseComp | `bc/eval.jsonl` (SAM’s 200-question English sample) |
| Humanity’s Last Exam | `hle/eval.jsonl` (200 text-only questions, seed `2027`) and `hle/text_pool.jsonl` |
| WideSearch | `ws/eval.jsonl` and `ws/gold/` (all 100 English questions and their gold tables) |

WideSearch questions and gold tables come from the official ByteDance Seed release. Report the mean score across three rollouts per query (avg@3).
