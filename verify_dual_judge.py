"""
Offline Forensic Verifier for Aeterna V5 on LongMemEval_S (ICLR 2025).
Verifies SHA-256 checksums of all benchmark artifacts and recomputes Dual-Judge metrics
(OpenAI `gpt-4o-2024-08-06` + Google `gemini-3.8-flash`) in < 2 seconds with zero API calls.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def verify_checksums() -> None:
    sums_file = HERE / "SHA256SUMS.txt"
    if not sums_file.is_file():
        raise FileNotFoundError("SHA256SUMS.txt missing.")
    checked = 0
    for line in sums_file.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        expected, rel_path = s.split(None, 1)
        rel_path = rel_path.strip().lstrip("*")
        target = HERE / rel_path
        if not target.is_file():
            raise FileNotFoundError(f"Missing artifact referenced in SHA256SUMS.txt: {rel_path}")
        actual = sha256_file(target)
        if actual != expected.upper():
            raise ValueError(f"SHA-256 mismatch for {rel_path}: expected {expected}, got {actual}")
        checked += 1
    print(f"[SHA-256] 100% VERIFIED ({checked} artifacts match cryptographic hashes).")


def summarize_tier(label: str, detailed_path: Path, gpt4o_path: Path) -> None:
    det = [json.loads(l) for l in detailed_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    g4o = [json.loads(l) for l in gpt4o_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(det) == 500 and len({r["question_id"] for r in det}) == 500, "Expected 500 unique detailed records"
    assert len(g4o) == 500 and len({r["question_id"] for r in g4o}) == 500, "Expected 500 unique GPT-4o records"

    qtype_map = {r["question_id"]: r["question_type"] for r in det}

    gem_ok = sum(1 for r in det if r["autoeval_label"]["label"])
    g4o_ok = sum(1 for r in g4o if r["autoeval_label"]["label"])

    non_abs = [r for r in det if not r["is_abstention"]]
    r_any = sum(1 for r in non_abs if r["retrieval_audit"]["recall_any_hit"])
    r_all = sum(1 for r in non_abs if r["retrieval_audit"]["recall_all_hit"])

    g4o_abs = [r for r in g4o if "_abs" in r["question_id"]]
    g4o_abs_ok = sum(1 for r in g4o_abs if r["autoeval_label"]["label"])

    by_cat_g4o: dict[str, list[int]] = {}
    for r in g4o:
        qt = qtype_map[r["question_id"]]
        by_cat_g4o.setdefault(qt, []).append(1 if r["autoeval_label"]["label"] else 0)
    task_avg_g4o = 100.0 * sum(sum(v) / len(v) for v in by_cat_g4o.values()) / len(by_cat_g4o)
    cost = sum(float(r["cost_usd"]) for r in det)

    g4o_fails = [r["question_id"] for r in g4o if not r["autoeval_label"]["label"]]
    det_by_id = {r["question_id"]: r for r in det}
    fails_with_full_recall = sum(
        1 for qid in g4o_fails if det_by_id[qid]["retrieval_audit"]["recall_all_hit"]
    )

    print(f"\n=== {label} (500 / 500) ===")
    print(f"  Official OpenAI gpt-4o-2024-08-06 : {g4o_ok}/500 ({100*g4o_ok/500:.2f}%) | Task-Avg: {task_avg_g4o:.2f}%")
    print(f"  Google gemini-3.8-flash           : {gem_ok}/500 ({100*gem_ok/500:.2f}%)")
    print(f"  Abstention (_abs, GPT-4o)         : {g4o_abs_ok}/{len(g4o_abs)} ({100*g4o_abs_ok/len(g4o_abs):.2f}%)")
    print(f"  Retrieval Recall@Any              : {r_any}/{len(non_abs)} ({100*r_any/len(non_abs):.2f}%)")
    print(f"  Retrieval Recall@All              : {r_all}/{len(non_abs)} ({100*r_all/len(non_abs):.2f}%)")
    print(f"  GPT-4o Fails w/ Recall@All=True   : {fails_with_full_recall}/{len(g4o_fails)}")
    print(f"  Ingestion Cloud API Cost          : US$ 0.0000")
    print(f"  Net QA + Judge API Cost           : US$ {cost:.4f}")
    for qt, vals in sorted(by_cat_g4o.items()):
        print(f"    - {qt:28s}: {sum(vals):3d}/{len(vals):3d} ({100*sum(vals)/len(vals):.2f}%)")


def main() -> None:
    verify_checksums()
    res_dir = HERE / "results"
    summarize_tier(
        "Aeterna V5 Flagship (gemini-4-carbon HIGH)",
        res_dir / "longmemeval_s_500_carbon_v5_high_detailed.jsonl",
        res_dir / "longmemeval_s_500_carbon_v5_high_hypotheses.jsonl.eval-results-gpt-4o",
    )
    summarize_tier(
        "Aeterna V5 Economy (gemini-3-flash-preview HIGH)",
        res_dir / "longmemeval_s_500_official_v5_high_detailed.jsonl",
        res_dir / "longmemeval_s_500_official_v5_high_hypotheses.jsonl.eval-results-gpt-4o",
    )


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        sys.exit(1)
