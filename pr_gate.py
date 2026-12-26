"""PR demonstration: hash-bound archived AI evidence, fresh local checks.

Only execute immutable, locally authored corpus samples. Unknown candidates
require new review; this is not a sandbox for arbitrary submitted code.
"""
import argparse
import hashlib
import os
from pathlib import Path

from audit import audit
from codeguard.core import (ROOT, decision, identity, load_json, save_json,
                            static_check, test_suite, verify_counterexample)


def gate(candidate):
    content = candidate.read_bytes()
    sha = hashlib.sha256(content).hexdigest()
    pid = "10055"
    run = ROOT / "runs/experiment-v1-live"
    n, total = audit(run)
    if n != total:
        raise RuntimeError("The frozen experiment archive is incomplete.")
    manifest = load_json(ROOT / "data/manifest.json")
    matched = next((r for r in manifest if r["problem_id"] == pid
                    and r["sha256"] == sha), None)
    if not matched:
        return {"candidate_sha256": sha, "problem_id": pid,
                "mode": "archived-ai-replay", "verdict": "REVIEW",
                "reason": "Unknown candidate hash: fresh AI review required; code not executed."}

    code = content.decode("utf-8")
    saved = load_json(run / "records" / (matched["sample_id"] + ".json"))
    basic = load_json(ROOT / "data/basic.json")
    unit = test_suite(matched, code, basic[pid], "unit")
    static = static_check(matched, code)
    ai = saved["ai"]  # Identical candidate + audited archived model evidence.
    counter = verify_counterexample(matched, code, ai)
    evidence = [unit, static, ai]
    traditional = decision(matched, "traditional", evidence)
    alice = decision(matched, "alice", evidence, counter)
    return {"candidate_sha256": sha, "problem_id": pid,
            "sample_id": matched["sample_id"], "mode": "archived-ai-replay",
            "unit": unit, "static": static, "ai": ai, "counterexample": counter,
            "traditional": traditional, "alice": alice,
            "verdict": alice["decision"], "reason": alice["reason"]}


def report(result):
    lines = ["# CodeGuard — PR demonstration", "",
             "Mode: replay archived AI evidence bound to the exact candidate hash; no new API call.",
             "", f"**CodeGuard: {result['verdict']}** — {result['reason']}", "",
             f"SHA-256: `{result['candidate_sha256']}`"]
    if "traditional" in result:
        lines += ["", "| Evidence / decision | Result |", "|---|---|",
                  f"| Basic tests | {result['unit']['status']} |",
                  f"| Static analysis | {result['static']['status']} |",
                  f"| Archived AI review | {result['ai']['status']} |",
                  f"| Fresh counterexample verification | {result['counterexample']['status']} |",
                  f"| Traditional CI | {result['traditional']['decision']} |",
                  f"| CodeGuard governance | {result['verdict']} |"]
        case = result['counterexample'].get('case', {})
        if 'input' in case:
            lines += ["", f"- Input: `{case['input']!r}`",
                      f"- Expected: `{case.get('expected')!r}`",
                      f"- Actual: `{case.get('execution', {}).get('stdout')!r}`"]
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate", type=Path, default=ROOT / "pr_demo/candidate.py")
    parser.add_argument("--output", type=Path, default=ROOT / "runs/pr-demo/decision.json")
    args = parser.parse_args()
    result = gate(args.candidate)
    save_json(args.output, result)
    markdown = report(result)
    args.output.with_suffix(".md").write_text(markdown, encoding="utf-8")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as handle:
            handle.write(markdown)
    print(markdown)
    return {"PASS": 0, "BLOCK": 1, "REVIEW": 2}[result["verdict"]]


if __name__ == "__main__":
    raise SystemExit(main())
