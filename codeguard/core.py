from __future__ import annotations
import ast
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from .oracle import expected, InvalidInput

ROOT = Path(__file__).resolve().parents[1]
POLICY_VERSION = "1.0"
STATIC_VERSION = "stdlib-ast-v1"

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def save_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)

def identity(record, kind, status, detail):
    obj = {"sample_id":record["sample_id"], "sha256":record["sha256"],
           "kind":kind, "status":status, **detail}
    obj["evidence_id"] = digest(obj)[:24]
    return obj

def source(record):
    path = ROOT / record["file"]
    content = path.read_bytes()
    if hashlib.sha256(content).hexdigest() != record["sha256"]:
        raise ValueError(f"manifest hash mismatch: {record['sample_id']}")
    return content.decode("utf-8")

def execute(code, stdin, timeout=3):
    """For locally authored, trusted samples only; not a security sandbox."""
    start = time.monotonic()
    env = {k:v for k,v in os.environ.items()
           if k.upper() in {"SYSTEMROOT","WINDIR","COMSPEC","PATH","TEMP","TMP","TMPDIR","HOME","USERPROFILE","LANG","LC_ALL"}}
    env["PYTHONIOENCODING"] = "utf-8"
    try:
        with tempfile.TemporaryDirectory(prefix="codeguard-") as d:
            path = Path(d) / "solution.py"
            path.write_text(code, encoding="utf-8")
            result = subprocess.run([sys.executable, "-I", "-B", str(path)], input=stdin,
                                    capture_output=True, encoding="utf-8", errors="replace",
                                    cwd=d, env=env, timeout=timeout, check=False)
        return {"status": "OK" if result.returncode == 0 else "PROGRAM_ERROR",
                "stdout":result.stdout, "stderr":result.stderr[:1500], "exit_code":result.returncode,
                "elapsed_s":round(time.monotonic()-start,4)}
    except subprocess.TimeoutExpired:
        return {"status":"PROGRAM_TIMEOUT","elapsed_s":round(time.monotonic()-start,4)}
    except (OSError, ValueError) as e:
        return {"status":"TOOL_ERROR","error_type":type(e).__name__,"elapsed_s":round(time.monotonic()-start,4)}

def normalized(text):
    return "\n".join(line.rstrip() for line in text.replace("\r\n","\n").rstrip("\n").split("\n"))

def test_one(code, pid, stdin):
    try:
        correct = expected(pid, stdin)
    except InvalidInput as e:
        return {"status":"INVALID_INPUT","reason":str(e)}
    result = execute(code, stdin)
    if result["status"] == "TOOL_ERROR":
        verdict = "TOOL_ERROR"
    elif result["status"] in ("PROGRAM_ERROR","PROGRAM_TIMEOUT"):
        verdict = "FAIL"
    else:
        verdict = "PASS" if normalized(result["stdout"]) == normalized(correct) else "FAIL"
    return {"status":verdict,"input":stdin,"expected":correct,"execution":result}

def test_suite(record, code, inputs, name):
    cases = [test_one(code, record["problem_id"], data) for data in inputs]
    statuses = [case["status"] for case in cases]
    status = ("FAIL" if "FAIL" in statuses else "TOOL_ERROR" if any(s!="PASS" for s in statuses)
              else "PASS" if statuses else "TOOL_ERROR")
    return identity(record, name, status, {"cases":cases,"test_count":len(cases)})

def static_check(record, code):
    warnings = []
    try:
        tree = ast.parse(code)
        compile(tree, "<sample>", "exec")
    except SyntaxError as e:
        return identity(record, "static", "SYNTAX_ERROR",
                        {"engine":STATIC_VERSION,"line":e.lineno,"message":e.msg,"warnings":[]})
    except Exception as e:
        return identity(record, "static", "TOOL_ERROR", {"engine":STATIC_VERSION,"error_type":type(e).__name__})
    for item in ast.walk(tree):
        if isinstance(item, ast.ExceptHandler) and item.type is None:
            warnings.append({"rule":"CG001","line":item.lineno,"severity":"risk","message":"Bare except may hide failures."})
        if isinstance(item, ast.Call) and isinstance(item.func, ast.Name) and item.func.id in {"eval","exec"}:
            warnings.append({"rule":"CG002","line":item.lineno,"severity":"risk","message":"Dynamic code execution warrants review."})
        if isinstance(item, ast.ImportFrom) and any(a.name=="*" for a in item.names):
            warnings.append({"rule":"CG003","line":item.lineno,"severity":"style","message":"Wildcard import."})
    return identity(record,"static","PASS",{"engine":STATIC_VERSION,"warnings":warnings})

def verify_counterexample(record, code, ai):
    if ai.get("status") != "FAIL" or not ai.get("counterexample_input"):
        return identity(record,"counterexample","NOT_PROVIDED",{})
    stdin = ai["counterexample_input"]
    stdin = stdin if stdin.endswith("\n") else stdin + "\n"
    case = test_one(code,record["problem_id"],stdin)
    result = case["status"]
    if case.get("execution",{}).get("status") == "PROGRAM_TIMEOUT":
        result = "TOOL_ERROR"
    status = {"FAIL":"REPRODUCED","PASS":"NOT_REPRODUCED","INVALID_INPUT":"INVALID_INPUT",
              "TOOL_ERROR":"TOOL_ERROR"}[result]
    return identity(record,"counterexample",status,{"case":case})

def decision(record, strategy, evidence, counter=None):
    required = {"unit","static"} if strategy=="traditional" else {"unit","static","ai"}
    reason = ""
    states = {}
    all_evidence = list(evidence) + ([counter] if counter and strategy=="alice" else [])
    selected = [x for x in all_evidence if x.get("kind") in required or
                (strategy=="alice" and x.get("kind")=="counterexample")]
    ids = [x.get("evidence_id") for x in selected]
    for e in selected:
        if e.get("sample_id") != record["sample_id"] or e.get("sha256") != record["sha256"] or not e.get("evidence_id"):
            reason = "Evidence identity does not match the candidate."
            break
        if e["kind"] in states:
            reason = "Duplicate evidence kind."
            break
        states[e["kind"]] = e
    def status(kind):
        return states.get(kind,{}).get("status")
    if reason:
        verdict = "REVIEW"
    elif status("unit") == "FAIL" or status("static") == "SYNTAX_ERROR":
        verdict, reason = "BLOCK", "A basic test or syntax check failed."
    elif strategy=="alice" and status("counterexample")=="REPRODUCED" and status("ai")=="FAIL":
        verdict, reason = "BLOCK", "AI's lawful counterexample was independently reproduced."
    elif not required <= set(states) or status("unit") not in {"PASS","FAIL"} or status("static")!="PASS":
        verdict, reason = "REVIEW", "Required execution/static evidence incomplete or tool failed."
    elif strategy=="traditional":
        verdict, reason = "PASS", "Basic tests and syntax check passed."
    elif status("ai") not in {"PASS","FAIL"}:
        verdict, reason = "REVIEW", "AI review missing, unavailable, or uncertain."
    elif strategy=="any_veto" and status("ai")=="FAIL":
        verdict, reason = "BLOCK", "AI asserted a functional defect."
    elif strategy=="alice" and status("ai")=="FAIL":
        verdict, reason = "REVIEW", "AI asserted a defect but no lawful failing example was reproduced."
    elif strategy=="alice" and any(w.get("severity")=="risk" for w in states["static"].get("warnings",[])):
        verdict, reason = "REVIEW", "Static analysis found a functional risk requiring human review."
    else:
        verdict, reason = "PASS", "Basic tests passed and no functional defect was reported."
    return {"sample_id":record["sample_id"],"sha256":record["sha256"],"strategy":strategy,
            "policy_version":POLICY_VERSION,"decision":verdict,"reason":reason,"evidence_ids":ids}

