"""Validate all intended labels. Does not contact AI."""
import csv
from codeguard.core import ROOT,load_json,source,test_suite
def main():
    manifest=load_json(ROOT/"data/manifest.json")
    basic=load_json(ROOT/"data/basic.json")
    holdout=load_json(ROOT/"data/private/holdout.json")
    labels=load_json(ROOT/"data/private/labels.json")
    rows=[]
    success=True
    for r in manifest:
        code=source(r); pid=r["problem_id"]; sid=r["sample_id"]; lab=labels[sid]
        b=test_suite(r,code,basic[pid],"unit")
        h=test_suite(r,code,holdout[pid],"holdout")
        expected_b="FAIL" if lab["variant"]=="C" else "PASS"
        expected_h=lab["expected"]
        ok=b["status"]==expected_b and h["status"]==expected_h
        success &= ok
        rows.append({"sample_id":sid,"problem_id":pid,"variant":lab["variant"],"expected":lab["expected"],
                     "unit":b["status"],"holdout":h["status"],"validated":ok})
        print(pid,sid,lab["variant"],b["status"],h["status"],"OK" if ok else "MISMATCH",flush=True)
        if not ok:
            for case in b["cases"]+h["cases"]:
                if case["status"]!="PASS":
                    print(str(case)[:350],flush=True)
    path=ROOT/"runs/dataset-validation.csv";path.parent.mkdir(exist_ok=True)
    with path.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print("All labels verified." if success else "Dataset validation FAILED.")
    return 0 if success else 1
if __name__=="__main__":
    raise SystemExit(main())

