"""The review phase does not access the holdout tests or labels."""
import argparse
import datetime
import platform
import sys
from codeguard.core import ROOT, load_json, save_json, source, test_suite, static_check, decision, digest, verify_counterexample
from codeguard.reviewer import MODEL_DEFAULT, TRANSPORT, review

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--run-dir",default="runs/experiment-v1-live")
    p.add_argument("--model",default=MODEL_DEFAULT)
    p.add_argument("--problem",choices=["10055","10035","10041","100","10929"])
    p.add_argument("--offline",action="store_true")
    p.add_argument("--retry-errors",action="store_true")
    args=p.parse_args()
    run=ROOT/args.run_dir
    manifest=load_json(ROOT/"data/manifest.json")
    problems=load_json(ROOT/"data/problems.json")
    basic=load_json(ROOT/"data/basic.json")
    config={"model":args.model,"transport":TRANSPORT,"offline":args.offline,"policy_version":"1.0",
            "manifest_hash":digest(manifest),"basic_hash":digest(basic),"problem_hash":digest(problems),
            "prompt_hash":digest((ROOT/"prompt.txt").read_text(encoding="utf-8")),
            "implementation_hash":digest({f:(ROOT/f).read_text(encoding="utf-8") for f in
                ["codeguard/core.py","codeguard/reviewer.py","codeguard/oracle.py","codeguard/thu_transport.ps1","run_experiment.py"]}),
            "python":platform.python_version()}
    cp=run/"config.json"
    if cp.exists() and load_json(cp)!=config:
        sys.exit("Frozen configuration differs. Start a new run directory.")
    save_json(cp,config)
    selected=[r for r in manifest if not args.problem or r["problem_id"]==args.problem]
    stopped=False
    for i,r in enumerate(selected,1):
        f=run/"records"/(r["sample_id"]+".json")
        code=source(r)
        old=load_json(f) if f.exists() else None
        if old and not(args.retry_errors and old["ai"]["status"] in {"TOOL_ERROR","NOT_RUN"}):
            print(f"[{i}/{len(selected)}] {r['problem_id']} {r['sample_id']} cached: {old['ai']['status']}",flush=True)
            continue
        unit=test_suite(r,code,basic[r["problem_id"]],"unit")
        static=static_check(r,code)
        ai,halt=review(r,problems[r["problem_id"]],code,args.model,offline=args.offline)
        counter=verify_counterexample(r,code,ai)
        evidence=[unit,static,ai]
        decisions={s:decision(r,s,evidence,counter if s=="alice" else None)
                   for s in ["traditional","any_veto","alice"]}
        decisions["alice_no_repro"]=decision(r,"alice",evidence,None)
        decisions["alice_no_repro"]["strategy"]="alice_no_repro"
        record={"sample":r,"unit":unit,"static":static,"ai":ai,"counterexample":counter,
                "timestamp_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "decisions":decisions}
        if old:
            history=run/"history"/(r["sample_id"]+"-"+str(len(list((run/"history").glob(r["sample_id"]+"-*.json"))))+".json")
            save_json(history,old)
        save_json(f,record)
        print(f"[{i}/{len(selected)}] {r['problem_id']} {r['sample_id']} unit={unit['status']} static={static['status']} AI={ai['status']} counter={counter['status']} ALICE={record['decisions']['alice']['decision']} ({ai.get('elapsed_s',0)}s)",flush=True)
        if halt:
            print("API unavailable / rate limit / quota. Checkpoint saved. Resume with --retry-errors after recovery.",flush=True)
            stopped=True
            break
    records=list((run/"records").glob("*.json"))
    save_json(run/"progress.json",{"total":len(manifest),"saved_records":len(records),
            "halted":stopped,"updated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat()})
    print(f"Saved {len(records)}/{len(manifest)} review records; halted={stopped}",flush=True)
    return 2 if stopped else 0
if __name__=="__main__":
    raise SystemExit(main())

