#!/usr/bin/env python3
"""Prepare the coding, math, and English information-search datasets for SPUR."""

import argparse
import csv
import hashlib
import json
import shutil
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from urllib.request import Request, urlopen


DATA_DIR = Path(__file__).resolve().parent
HF = "https://huggingface.co/datasets"
GH = "https://raw.githubusercontent.com"
RC = "c1ce61e7c027992c2c049cfaa1416a252d92baf4"
SAM = "e09fa68381e74636e5706e5f2090c6d70d80dde3"
TAU = "f8de30c298689cbe0117d76a378e7315a17e5bd8"
BFCL = "069792401e40006bfd99008cfb176c2e3d341f71"
HLE_SAMPLE_SEED = 2027
WIDESEARCH_RELEASE = "6531a7e5b497d44c8912407e0cb3dc95bd98cc09"


@contextmanager
def atomic_file(path, mode, **kwargs):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode, dir=path.parent, delete=False, **kwargs) as out:
        temporary = Path(out.name)
        try:
            yield out
            out.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def download(url, path, *, etag=None):
    if path.is_file() and path.stat().st_size > 0:
        return path
    print(f"Downloading {path.parent.name}/{path.name}", flush=True)
    request = Request(url, headers={"User-Agent": "SPUR benchmark data setup"})
    with urlopen(request, timeout=90) as response, atomic_file(path, "wb") as out:
        if etag and response.headers.get("ETag", "").strip('"') != etag:
            raise ValueError(f"The upstream snapshot changed for {url}")
        shutil.copyfileobj(response, out)
        length = response.headers.get("Content-Length")
        if out.tell() == 0 or (length is not None and out.tell() != int(length)):
            raise ValueError(f"Incomplete download from {url}")
    return path


def hf(repo, revision, filename, path):
    return download(f"{HF}/{repo}/resolve/{revision}/{filename}?download=true", path)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_jsonl(path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def write_json(path, value):
    with atomic_file(path, "w", encoding="utf-8") as out:
        json.dump(value, out, ensure_ascii=False, indent=2)
        out.write("\n")


def write_jsonl(path, rows):
    with atomic_file(path, "w", encoding="utf-8") as out:
        for row in rows:
            out.write(json.dumps(row, ensure_ascii=False) + "\n")


def expect_count(rows, count, name):
    if len(rows) != count:
        raise ValueError(f"{name}: expected {count} rows, found {len(rows)}")


def index_rows(rows, key):
    indexed = {str(row[key]): row for row in rows}
    if len(indexed) != len(rows):
        raise ValueError(f"Duplicate values in {key}")
    return indexed


def setup_tau2(root):
    domains = {
        "airline": ("tasks.json", 50, ("db.json", "policy.md")),
        "retail": ("tasks.json", 114, ("db.json", "policy.md")),
        "telecom": (
            "tasks_small.json", 20,
            ("tasks.json", "db.toml", "user_db.toml", "main_policy.md",
             "tech_support_manual.md", "tech_support_workflow.md"),
        ),
    }
    golden_ids = {}
    for domain, (task_file, count, assets) in domains.items():
        url = f"{GH}/sierra-research/tau2-bench/{TAU}/data/tau2/domains/{domain}"
        folder = root / "domains" / domain
        tasks = read_json(download(f"{url}/{task_file}", folder / task_file))
        expect_count(tasks, count, f"tau2-bench {domain}")
        golden_ids[domain] = list(index_rows(tasks, "id"))
        for name in assets:
            download(f"{url}/{name}", folder / name)
    write_json(root / "golden_ids.json", golden_ids)


def setup_coding(root, with_archives):
    swe = {
        "Verified": "78f471bf655a3137b2e8a75af1501690ec009ec3",
        "Multilingual": "846e647b9f33c0b51b739d005d13d85493c9af09",
    }
    for name, revision in swe.items():
        hf(f"SWE-bench/SWE-bench_{name}", revision, "data/test-00000-of-00001.parquet",
           root / f"swe-bench-{name.lower()}" / "test.parquet")

    terminal = root / "terminal-bench-2.1"
    registry = hf("harborframework/terminal-bench-2.1", "3e235dff6880252a587fa479c09bcb1e16edf2eb",
                  "registry.json", terminal / "registry.json")
    expect_count(read_json(registry)[0]["tasks"], 89, "Terminal-Bench 2.1")

    frames = root / "frames"
    questions = hf("google/frames-benchmark", "58d9fb6330f3ab1316d1eca12e5e8ef23dcc22ef",
                   "test.tsv", frames / "test.tsv")
    with questions.open(encoding="utf-8", newline="") as stream:
        expect_count(list(csv.DictReader(stream, delimiter="\t")), 824, "FRAMES")

    if with_archives:
        revision = "7131e4375048a0e408a8fb404b5f499d726b695b"
        download(f"https://codeload.github.com/harbor-framework/terminal-bench-2-1/tar.gz/{revision}",
                 terminal / "tasks.tar.gz")
        corpus = "https://inference.mlcommons-storage.org/frames-benchmark-dataset/doc_html"
        download(f"{corpus}/docs.tar.gz", frames / "docs.tar.gz", etag="994551fd1a8455f22fa3b5f68f0d8d40")
        download(f"{corpus}/url_mapping.json", frames / "url_mapping.json",
                 etag="abe078da480c5f3014f7f375dc9d396c")

    setup_tau2(root / "tau2-bench")
    bfcl = root / "bfclv3-long-context"
    filename = "BFCL_v3_multi_turn_long_context.json"
    repo = "gorilla-llm/Berkeley-Function-Calling-Leaderboard"
    tasks = read_jsonl(hf(repo, BFCL, filename, bfcl / filename))
    answers = read_jsonl(hf(repo, BFCL, f"possible_answer/{filename}", bfcl / "possible_answer" / filename))
    expect_count(tasks, 200, "BFCLv3 long-context")
    if index_rows(tasks, "id").keys() != index_rows(answers, "id").keys():
        raise ValueError("BFCLv3 task and reference IDs differ")


def setup_omni_subset(pool, screening, out):
    problems = defaultdict(list)
    for row in read_jsonl(pool):
        problems[row["problem"]].append(row)
    screened = index_rows(read_jsonl(screening), "problem")
    unknown = screened.keys() - problems.keys()
    if unknown:
        raise ValueError(f"{len(unknown)} screening rows do not match the pinned Omni-MATH pool")
    selected = []
    for problem, row in screened.items():
        attempts, correct = row["num_attempts"], row["num_correct"]
        if type(attempts) is not int or type(correct) is not int or not 0 <= correct <= attempts:
            raise ValueError("Omni-MATH screening counts must be nonnegative integers with correct <= attempts")
        if attempts != 256 or correct != 0:
            continue
        matches = problems[problem]
        if "source" in row:
            matches = [match for match in matches if match["source"] == row["source"]]
        if not matches or len({match["answer"] for match in matches}) != 1:
            raise ValueError(f"Supply the matching source for the ambiguous Omni-MATH problem {problem[:80]!r}")
        selected.append(matches[0])
    if not selected:
        raise ValueError("Omni-MATH screening includes no problems with zero correct answers in 256 attempts")
    write_jsonl(out, selected)


def setup_math(root, omni_screening):
    for dataset, filename in (
        ("aime-2025", "aime.json"),
        ("hmmt-nov-2025", "hmmt_2025_nov.json"),
    ):
        path = download(f"{GH}/IanYHWu/rc/{RC}/inference/datasets/{filename}", root / dataset / "test.json")
        expect_count(read_json(path), 30, dataset)

    olympiad = root / "frontierscience-olympiad" / "test.json"
    if not olympiad.is_file() or olympiad.stat().st_size == 0:
        with TemporaryDirectory() as scratch:
            release = hf("openai/frontierscience", "25ed67db7da8f4591484e764008ff585544f5a30",
                         "olympiad/test.jsonl", Path(scratch) / "olympiad.jsonl")
            rows = read_jsonl(release)
        expect_count(rows, 100, "FrontierScience Olympiad")
        write_json(olympiad, [
            {"problem": row["problem"], "answer": row["answer"], "subject": row["subject"], "id": str(index)}
            for index, row in enumerate(rows)
        ])
    else:
        expect_count(read_json(olympiad), 100, "FrontierScience Olympiad")

    imo = root / "imo-answerbench"
    version = "955558ad67ef24dccd27545c326988bdad1b4471"
    path = download(f"{GH}/google-deepmind/superhuman/{version}/imobench/answerbench_v2.csv",
                    imo / "answerbench_v2.csv")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = [
            {"id": row["Problem ID"], "problem": row["Problem"], "answer": row["Short Answer"],
             "details": {key.lower(): row[key] for key in ("Category", "Subcategory", "Source")}}
            for row in csv.DictReader(stream)
        ]
    expect_count(rows, 400, "IMO-AnswerBench v2")
    write_json(imo / "test.json", rows)

    hf("nvidia/AceReason-Math", "a5cc41c5ecfc1d4a6571f98ade92d7fec100b2a8", "math.jsonl",
       root / "acereason-math" / "train.jsonl")
    omni = root / "omni-math"
    pool = hf("KbsdJames/Omni-MATH", "40ba231d8f16e29ecd40e6407e2c8640145a8f62", "test.jsonl",
              omni / "pool.jsonl")
    if omni_screening:
        setup_omni_subset(pool, omni_screening, omni / "hard.jsonl")


def setup_widesearch(root):
    repo = "ByteDance-Seed/WideSearch"
    evaluation = root / "eval.jsonl"
    if evaluation.is_file() and evaluation.stat().st_size > 0:
        rows = read_jsonl(evaluation)
    else:
        with TemporaryDirectory() as scratch:
            release = hf(repo, WIDESEARCH_RELEASE, "widesearch.jsonl", Path(scratch) / "widesearch.jsonl")
            rows = [
                {"id": row["instance_id"], "question": row["query"], "golden_answers": row["evaluation"]}
                for row in read_jsonl(release) if row["language"] == "en"
            ]

    by_id = index_rows(rows, "id")
    if by_id.keys() != {f"ws_en_{number:03d}" for number in range(1, 101)}:
        raise ValueError("WideSearch requires the 100 English task IDs")

    def download_gold(task_id):
        filename = f"{task_id}.csv"
        return hf(repo, WIDESEARCH_RELEASE, f"widesearch_gold/{filename}", root / "gold" / filename)

    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(download_gold, by_id))
    write_jsonl(evaluation, rows)


def setup_search(root):
    sam = f"{GH}/namespace-ERI/SAM/{SAM}/SAM/data"
    browsecomp = download(f"{sam}/BrowseComp/eval_bc_200.jsonl", root / "bc" / "eval.jsonl")
    expect_count(read_jsonl(browsecomp), 200, "BrowseComp")

    hle = root / "hle"
    pool = read_jsonl(download(f"{sam}/HLE/eval_full.jsonl", hle / "text_pool.jsonl"))
    expect_count(pool, 2158, "HLE text pool")
    by_id = index_rows(pool, "id")
    ranked = sorted(by_id, key=lambda key: hashlib.sha256(f"{HLE_SAMPLE_SEED}:{key}".encode()).digest())
    write_jsonl(hle / "eval.jsonl", (by_id[key] for key in ranked[:200]))

    setup_widesearch(root / "ws")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", choices=("all", "coding", "math", "search"))
    parser.add_argument("--output", type=Path, default=DATA_DIR, help="dataset root (default: beside dataset.py)")
    parser.add_argument("--with-archives", action="store_true",
                        help="include Terminal-Bench task files and the frozen FRAMES corpus")
    parser.add_argument("--omni-screening", type=Path,
                        help="JSONL with problem, num_attempts, and num_correct from the RC base-model screen")
    args = parser.parse_args()
    if args.with_archives and args.suite not in {"all", "coding"}:
        parser.error("--with-archives requires the all or coding suite")
    if args.omni_screening and args.suite not in {"all", "math"}:
        parser.error("--omni-screening requires the all or math suite")
    if args.omni_screening and not args.omni_screening.is_file():
        parser.error(f"Cannot read Omni-MATH screening file {args.omni_screening}")

    try:
        if args.suite in {"all", "coding"}:
            setup_coding(args.output / "coding", args.with_archives)
        if args.suite in {"all", "math"}:
            setup_math(args.output / "math", args.omni_screening)
        if args.suite in {"all", "search"}:
            setup_search(args.output / "search")
    except (OSError, ValueError, KeyError) as exc:
        print(f"Data setup failed: {exc}", file=sys.stderr)
        return 1
    print(f"Prepared {args.suite} data in {args.output.resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
