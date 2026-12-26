"""Audit saved evidence and replay policy decisions without new API calls."""
import argparse
from codeguard.core import ROOT, digest, load_json, source, decision
from codeguard.reviewer import messages, TEMPERATURE, MAX_TOKENS

def audit(run):
    manifest=load_json(ROOT/"data/manifest.json")
    problems=load_json(ROOT/"data/problems.json")
    config=load_json(run/"config.json")
    assert config["manifest_hash"]==digest(manifest)
    assert config["problem_hash"]==digest(problems)
    assert config["basic_hash"]==digest(load_json(ROOT/"data/basic.json"))
    assert config["prompt_hash"]==digest((ROOT/"prompt.txt").read_text(encoding="utf-8"))
    frozen=["codeguard/core.py","codeguard/reviewer.py","codeguard/oracle.py","codeguard/thu_transport.ps1","run_experiment.py"]
    assert config["implementation_hash"]==digest({f:(ROOT/f).read_text(encoding="utf-8") for f in frozen})
    count=0
    for r in manifest:
        f=run/"records"/(r["sample_id"]+".json")
        if not f.exists(): continue
        data=load_json(f); assert data["sample"]==r
        evidence=[data[k] for k in ("unit","static","ai","counterexample")]
        for e in evidence:
            assert e["sample_id"]==r["sample_id"] and e["sha256"]==r["sha256"]
            actual=digest({k:v for k,v in e.items() if k!="evidence_id"})[:24]
            assert e["evidence_id"]==actual, (r["sample_id"],e["kind"])
        assert data["ai"]["signature"]==digest({"messages":messages(problems[r["problem_id"]],source(r)),"model":config["model"],"temperature":TEMPERATURE,"max_tokens":MAX_TOKENS,"transport":config["transport"]})
        for s in ("traditional","any_veto","alice","alice_no_repro"):
            replay=decision(r,"alice" if s=="alice_no_repro" else s,evidence[:3],evidence[3] if s=="alice" else None)
            replay["strategy"]=s
            assert replay==data["decisions"][s],(r["sample_id"],s)
        count+=1
    return count,len(manifest)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--run-dir", default="runs/experiment-v1-live")
    args=p.parse_args();n,total=audit(ROOT/args.run_dir)
    print(f"Audit passed: {n}/{total} records; identities, evidence hashes, prompt signatures and decision replay verified.")

