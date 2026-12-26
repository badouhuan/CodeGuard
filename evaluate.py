"""Independent holdout phase. Call after review records have been saved."""
import argparse
import csv
from collections import Counter
from codeguard.core import ROOT,load_json,source,test_suite,save_json

STRATEGIES=("traditional","any_veto","alice","alice_no_repro")
def summarize(rows,strategy):
    valid=[r for r in rows if r["ground_truth"] in {"PASS","FAIL"}]
    pos=sum(r["ground_truth"]=="PASS" for r in valid)
    neg=sum(r["ground_truth"]=="FAIL" for r in valid)
    count=Counter((r["ground_truth"],r[strategy]) for r in valid)
    blocked=count["PASS","BLOCK"]; leaked=count["FAIL","PASS"]
    reviews=sum(r[strategy]=="REVIEW" for r in valid)
    n=len(valid)
    return {"n":n,"correct":pos,"incorrect":neg,"correct_pass":count["PASS","PASS"],
            "incorrect_block":count["FAIL","BLOCK"],"false_block":blocked,
            "false_pass":leaked,"reviews":reviews,"correct_review":count["PASS","REVIEW"],
            "incorrect_review":count["FAIL","REVIEW"],
            "false_block_rate":blocked/pos if pos else None,
            "false_pass_rate":leaked/neg if neg else None,
            "review_rate":reviews/n if n else None,"coverage":(n-reviews)/n if n else None}
def pct(a,b):
    return f"{a}/{b} ({a/b:.1%})" if b else "N/A"
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--run-dir",default="runs/experiment-v1-live");args=ap.parse_args()
    run=ROOT/args.run_dir
    manifest=load_json(ROOT/"data/manifest.json")
    labels=load_json(ROOT/"data/private/labels.json")
    holdout=load_json(ROOT/"data/private/holdout.json")
    rows=[]; details={}
    for r in manifest:
        f=run/"records"/(r["sample_id"]+".json")
        if not f.exists(): continue
        rec=load_json(f); lab=labels[r["sample_id"]]
        if rec["sample"]!=r:
            raise ValueError("Recorded sample identity differs from manifest")
        h=test_suite(r,source(r),holdout[r["problem_id"]],"holdout")
        status=h["status"]
        if status not in {"PASS","FAIL"} or status!=lab["expected"]:
            status="UNRESOLVED"
        details[r["sample_id"]]=h
        row={"sample_id":r["sample_id"],"problem_id":r["problem_id"],"variant":lab["variant"],
             "planned_label":lab["expected"],"ground_truth":status,
             "unit":rec["unit"]["status"],"static":rec["static"]["status"],"ai":rec["ai"]["status"],
             "counterexample":rec["counterexample"]["status"],"resolved_model":rec["ai"].get("resolved_model",""),
             "review_s":rec["ai"].get("elapsed_s",0),"attempts":rec["ai"].get("attempts",0)}
        row.update({s:rec["decisions"][s]["decision"] for s in STRATEGIES})
        rows.append(row)
    if not rows:
        raise SystemExit("No review records.")
    save_json(run/"holdout_evidence.json",details)
    with (run/"comparison.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    summary={s:summarize(rows,s) for s in STRATEGIES}
    ai_counts=dict(Counter(r["ai"] for r in rows))
    usage=Counter(); coverage=[]
    for r in rows:
        rec=load_json(run/"records"/(r["sample_id"]+".json"))
        u=rec["ai"].get("usage")
        if isinstance(u,dict):
            usage.update({k:v for k,v in u.items() if k in {"prompt_tokens","completion_tokens","total_tokens"} and isinstance(v,int)})
            coverage.append(r["sample_id"])
    history=[load_json(f) for f in (run/"history").glob("*.json")]
    history_attempts=sum(r["ai"].get("attempts",0) for r in history)
    history_usage=Counter()
    for old in history:
        u=old["ai"].get("usage")
        if isinstance(u,dict): history_usage.update({k:v for k,v in u.items() if k in {"prompt_tokens","completion_tokens","total_tokens"} and isinstance(v,int)})
    complete=len(rows)==len(manifest) and not any(r["ai"] in {"TOOL_ERROR","NOT_RUN"} for r in rows)
    save_json(run/"summary.json",{"complete":complete,"records":len(rows),"planned":len(manifest),
            "ai_status":ai_counts,"metrics":summary,"api_usage_reported":dict(usage),
            "usage_records":len(coverage),"attempts_current_records":sum(r["attempts"] for r in rows),
            "archived_attempts":history_attempts,"archived_usage_reported":dict(history_usage),
            "attempts_total_including_archives":sum(r["attempts"] for r in rows)+history_attempts})
    lines=["# CodeGuard — Experiment Results", "",
           f"Review records: **{len(rows)}/{len(manifest)}**. AI statuses: {ai_counts}.",
           f"Run fully collected: **{complete}**. Results use original self-built holdout tests for CPE/UVa problems; no official AC/WA submission was made.",
           "", "| Policy | False block | False pass | Review | Automated coverage |",
           "|---|---:|---:|---:|---:|"]
    display={"traditional":"Traditional CI","any_veto":"Any veto","alice":"CodeGuard","alice_no_repro":"CodeGuard (no reproduction)"}
    for s,m in summary.items():
        lines.append(f"| {display[s]} | {pct(m['false_block'],m['correct'])} | {pct(m['false_pass'],m['incorrect'])} | {pct(m['reviews'],m['n'])} | {pct(m['n']-m['reviews'],m['n'])} |")
    lines+=["", "REVIEW is undecided, and is counted separately. CodeGuard without reproduction is an ablation, not a fourth primary comparison.",
            f"API usage available for {len(coverage)} records: {dict(usage)}. Calls in current records: {sum(r['attempts'] for r in rows)}. Actual charges not measured.",
            "", "| Problem | Sample | Variant | Holdout | Unit | AI | Counterexample | CI | Veto | CodeGuard |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append("| "+" | ".join(str(r[k]) for k in ["problem_id","sample_id","variant","ground_truth","unit","ai","counterexample","traditional","any_veto","alice"])+" |")
    lines+=["", "Limitations: five related problem families; intentionally balanced synthetic bugs; static checks limited to syntax and three AST rules; one model and prompt; no proof of correctness or official judge verdict. REVIEW is not assumed to be resolved.",
            "Raw AI replies, validated counterexamples, policy reasons and case outputs are in the records directory. No credentials are saved."]
    (run/"RESULTS.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print("\n".join(lines[:13]),flush=True)
if __name__=="__main__":
    main()

