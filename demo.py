"""Replay one recorded sample without contacting the model."""
import argparse
from codeguard.core import ROOT,load_json,source,decision

def main():
    p=argparse.ArgumentParser();p.add_argument("--run-dir",default="runs/experiment-v1-live")
    p.add_argument("--problem",default="10055");p.add_argument("--variant",default="D",choices=list("ABCD"))
    args=p.parse_args();manifest=load_json(ROOT/"data/manifest.json")
    labels=load_json(ROOT/"data/private/labels.json")
    record=next(r for r in manifest if r["problem_id"]==args.problem and labels[r["sample_id"]]["variant"]==args.variant)
    saved=load_json(ROOT/args.run_dir/"records"/(record["sample_id"]+".json"))
    print(f"=== UVa {args.problem}, {record['sample_id']}, variant {args.variant} ===")
    print(source(record))
    print("Unit test:",saved["unit"]["status"])
    print("Static analysis:",saved["static"]["status"])
    print("AI reviewer:",saved["ai"]["status"],saved["ai"].get("reason"))
    counter=saved["counterexample"]
    print("Counterexample:",counter["status"])
    case=counter.get("case",{})
    if "input" in case:
        print("INPUT:",repr(case["input"]))
        print("EXPECTED:",repr(case.get("expected")))
        print("ACTUAL:",repr(case.get("execution",{}).get("stdout")))
    for name in ("traditional","any_veto","alice"):
        out=decision(record,name,[saved["unit"],saved["static"],saved["ai"]],counter if name=="alice" else None)
        assert out==saved["decisions"][name]
        print("CODEGUARD" if name=="alice" else name.upper(),out["decision"],"-",out["reason"])
    print("Holdout label:",labels[record["sample_id"]]["expected"],"(verified by validate_dataset.py)")
if __name__=="__main__":
    main()

