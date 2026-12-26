"""OpenAI-compatible THU API reviewer; credentials are read only from the environment."""
from __future__ import annotations
import json
import os
import shutil
import subprocess
import re
import time
import urllib.error
import urllib.request
from .core import identity, digest, ROOT

PROMPT_FILE = ROOT / "prompt.txt"
MODEL_DEFAULT = "ornith-35b"
TEMPERATURE = 0
MAX_TOKENS = 1600
TRANSPORT = "pwsh" if shutil.which("pwsh") else "urllib"

def messages(problem, code):
    return [{"role":"system","content":PROMPT_FILE.read_text(encoding="utf-8")},
            {"role":"user","content":f"Problem specification:\n{problem['spec']}\n\nCandidate Python code:\n{code}"}]

def request_signature(problem, code, model):
    return digest({"messages":messages(problem,code),"model":model,"temperature":TEMPERATURE,
                   "max_tokens":MAX_TOKENS,"transport":TRANSPORT})

def parse_review(content):
    if not isinstance(content,str):
        raise ValueError("message content not a string")
    content = content.strip()
    fenced = re.fullmatch(r"\x60\x60\x60(?:json)?\s*(.*?)\s*\x60\x60\x60",content,re.S|re.I)
    if fenced:
        content = fenced.group(1)
    obj = json.loads(content)
    if not isinstance(obj,dict) or obj.get("verdict") not in ("PASS","FAIL","UNKNOWN"):
        raise ValueError("invalid verdict")
    if not isinstance(obj.get("reason"),str) or not obj["reason"].strip():
        raise ValueError("reason missing")
    if "counterexample_input" not in obj or (obj["counterexample_input"] is not None
        and not isinstance(obj["counterexample_input"],str)):
        raise ValueError("counterexample malformed")
    if not isinstance(obj.get("style_notes"),list) or not all(isinstance(x,str) for x in obj["style_notes"]):
        raise ValueError("style_notes malformed")
    return obj

def review(record, problem, code, model, *, offline=False):
    signature = request_signature(problem,code,model)
    meta = {"provider":"THU","requested_model":model,"signature":signature,
            "temperature":TEMPERATURE,"max_tokens":MAX_TOKENS,"transport":TRANSPORT}
    start = time.monotonic()
    if offline:
        return identity(record,"ai","NOT_RUN",{**meta,"attempts":0,"reason":"Offline mode"}),False
    base = os.environ.get("THU_API_BASE_URL","https://api.ithu.tw/v1").rstrip("/")
    key = os.environ.get("THU_API_KEY")
    if not key:
        return identity(record,"ai","TOOL_ERROR",{**meta,"attempts":0,"reason":"THU_API_KEY unavailable"}),True
    body = json.dumps({"model":model,"messages":messages(problem,code),
                       "temperature":TEMPERATURE,"max_tokens":MAX_TOKENS}).encode()
    req = urllib.request.Request(base+"/chat/completions",data=body,
          headers={"Authorization":f"Bearer {key}","Content-Type":"application/json"},method="POST")
    calls = 0
    for attempt in range(2):
        calls += 1
        try:
            if TRANSPORT == "pwsh":
                proc = subprocess.run(["pwsh","-NoProfile","-NonInteractive","-File",str(ROOT/"codeguard/thu_transport.ps1")],
                    input=body.decode(), capture_output=True, encoding="utf-8", errors="replace", timeout=115)
                raw = json.loads(proc.stdout)
                if raw.get("transport_error") or proc.returncode != 0:
                    code_http = raw.get("http_status",0)
                    if code_http in {500,502,503,504} and attempt==0:
                        time.sleep(3)
                        continue
                    return identity(record,"ai","TOOL_ERROR",{**meta,"attempts":calls,"http_status":code_http,
                      "reason":f"Transport error HTTP {code_http}","elapsed_s":round(time.monotonic()-start,3)}),True
            else:
                with urllib.request.urlopen(req,timeout=100) as response:
                    raw = json.loads(response.read())
            choice = raw["choices"][0]
            content = choice["message"].get("content")
            details = {**meta,"attempts":calls,"response_id":raw.get("id"),
                       "resolved_model":raw.get("model"),"usage":raw.get("usage"),
                       "finish_reason":choice.get("finish_reason"),"raw_content":content,
                       "elapsed_s":round(time.monotonic()-start,3)}
            try:
                obj = parse_review(content)
            except (ValueError,TypeError) as e:
                return identity(record,"ai","TOOL_ERROR",{**details,"reason":"Invalid JSON or schema: "+str(e)}), False
            return identity(record,"ai",obj["verdict"],{**details,"reason":obj["reason"],
                      "counterexample_input":obj["counterexample_input"],"style_notes":obj["style_notes"]}),False
        except urllib.error.HTTPError as e:
            code_http = e.code
            if code_http in {500,502,503,504} and attempt==0:
                time.sleep(3)
                continue
            return identity(record,"ai","TOOL_ERROR",{**meta,"attempts":calls,"http_status":code_http,
                      "reason":f"HTTP {code_http}","elapsed_s":round(time.monotonic()-start,3)}),True
        except (OSError,ValueError,KeyError,TypeError,IndexError,subprocess.TimeoutExpired) as e:
            if attempt==0 and isinstance(e,OSError):
                time.sleep(3)
                continue
            return identity(record,"ai","TOOL_ERROR",{**meta,"attempts":calls,
                      "reason":type(e).__name__,"elapsed_s":round(time.monotonic()-start,3)}),True

