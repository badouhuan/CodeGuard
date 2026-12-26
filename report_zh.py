"""Make a human-readable Traditional Chinese report from saved results."""
import argparse,csv
from codeguard.core import ROOT,load_json
def frac(n,d):
    return f"{n}/{d}（{n/d:.0%}）" if d else "N/A"
def main():
    p=argparse.ArgumentParser();p.add_argument("--run-dir",default="runs/experiment-v1-live");arg=p.parse_args()
    run=ROOT/arg.run_dir;m=load_json(run/"summary.json")
    with (run/"comparison.csv").open(encoding="utf-8-sig",newline="") as f:
        rows=list(csv.DictReader(f))
    names={"traditional":"傳統 CI","any_veto":"任一否決","alice":"CodeGuard","alice_no_repro":"CodeGuard（不驗證反例，消融實驗）"}
    valid_ai=sum(m["ai_status"].get(k,0) for k in ("PASS","FAIL","UNKNOWN"))
    lines=["# CodeGuard｜五題實驗結果",
           "",f"**實際收錄 {m['records']}/{m['planned']} 份；有效 AI 回覆 {valid_ai}/{m['records']} 份（含 UNKNOWN）。其餘為工具故障或未跑。**",
           "", "## 1. 實驗設定",
           "", "- CPE/UVa：10055、10035、10041、100、10929；每題四版（標準正解、非典型正解、明顯錯誤、隱藏錯誤）。",
           "- Python 3.12；五題各自使用基本與保留測資。靜態分析使用 Python AST/compile 和三條規則。",
           "- 東海 API，固定 ornith-35b、temperature=0 與 prompt.txt。模型僅接收題目規格與匿名程式。反例由本機獨立 oracle 驗證。",
           "- 自建測資的 PASS/FAIL 是本實驗判定基準，非 CPE 官方 AC/WA。所有策略使用同一批證據。",
           "", "## 2. 主要結果",
           "", "| 策略 | 正確放行 | 正確阻擋 | 誤擋率 | 漏放率 | 人工複審率 | 自動覆蓋率 |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    for s,met in m["metrics"].items():
        lines.append(f"| {names[s]} | {met['correct_pass']} | {met['incorrect_block']} | {frac(met['false_block'],met['correct'])} | {frac(met['false_pass'],met['incorrect'])} | {frac(met['reviews'],met['n'])} | {frac(met['n']-met['reviews'],met['n'])} |")
    ci=m["metrics"]["traditional"];v=m["metrics"]["any_veto"];a=m["metrics"]["alice"]
    lines+=["",f"- 傳統 CI 漏放 {ci['false_pass']} 份；CodeGuard 漏放 {a['false_pass']} 份。",
            f"- 任一否決誤擋 {v['false_block']} 份；CodeGuard 誤擋 {a['false_block']} 份，送複審 {a['reviews']} 份。",
            "- REVIEW 是未決，沒有自動核准也沒有自動否決，不能將它當作正確分類或宣稱零錯誤。",
            "- 不驗證反例的 CodeGuard 為額外消融比較，與正式三組分開解讀。"]
    if all(a[k]==v[k] for k in ["false_block","false_pass","reviews"]):
        lines.append("- CodeGuard 與任一否決在本批樣本的錯誤率、複審率相同，尚不能宣稱 CodeGuard 的分類精度更高。價值在於決策證據可被獨立驗證。")
    lines+=["", "## 3. 逐樣本紀錄", "",
            "| 題號 | 樣本 ID | 版本 | 保留測資 | 基本測試 | AI | 反例 | CI | 否決 | CodeGuard |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        lines.append("| "+" | ".join(r[k] for k in ["problem_id","sample_id","variant","ground_truth","unit","ai","counterexample","traditional","any_veto","alice"])+" |")
    lines+=["","## 4. 可展示的衝突案例",""]
    chosen=[r for r in rows if r["unit"]=="PASS" and r["ai"]=="FAIL"]
    if not chosen:
        lines.append("本次未觀察到基本測試通過而 AI 判 FAIL 的案例。")
    for row in chosen[:5]:
        rec=load_json(run/"records"/(row["sample_id"]+".json"))
        lines+= [f"### UVa {row['problem_id']} ｜{row['sample_id']}（{row['variant']}版）",
                  "",f"- AI 原始判斷：{rec['ai'].get('reason','')}",
                  f"- 獨立反例驗證：{rec['counterexample']['status']}",
                  f"- CodeGuard 結果：{rec['decisions']['alice']['decision']}，{rec['decisions']['alice']['reason']}"]
        case=rec["counterexample"].get("case",{})
        if case.get("execution",{}).get("status")=="OK":
            inp=case.get("input","");out=case["execution"].get("stdout","");exp=case.get("expected","")
            if max(len(inp),len(exp),len(out))<250:
                lines+=["","反例輸入：","","~~~text",inp.rstrip(),"~~~","",
                        "獨立參考答案：","","~~~text",exp.rstrip(),"~~~","",
                        "候選程式實際輸出：","","~~~text",out.rstrip(),"~~~"]
        lines.append("")
    lines+=["## 5. API 與執行紀錄","",
            f"- 模型判斷分布：{m['ai_status']}。",
            f"- 正式紀錄 API 呼叫次數：{m['attempts_current_records']}，另有 {m.get('archived_attempts',0)} 次已封存的失敗嘗試；合計 {m.get('attempts_total_including_archives',m['attempts_current_records'])} 次。",
            f"- {m['usage_records']} 筆回傳 token 用量：{m['api_usage_reported']}。預檢與連線診斷未計入正式比較。未取得實際帳單價格；歷史記錄的 token 用量另存於 summary.json。",
            "- 初次 Python HTTP 403 為工具故障，沒有裁定為程式邏輯錯誤。改用已連線成功的 PowerShell HTTP 客戶端後建立新 run-dir，原始失敗紀錄保留在 runs/experiment-v1。",
            "", "## 6. 限制", "",
            "- 每題四版為人為設計且彼此相關，20 筆只適合前導展示，不能代表所有程式碼或其他模型。",
            "- 靜態分析的規則有限；自建測資並非官方隱藏測資，通過並不能證明所有輸入正確。",
            "- 尚未部署 GitHub 遠端 PR 合併政策，GitHub Actions 僅準備好工作流程；本次資料為本機實驗。",
            "- 如需擴大，保持資料、提示詞、模型、政策版本凍結，新增題目後以新 run-dir 重新記錄。"]
    (run/"RESULTS-ZH.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(run/"RESULTS-ZH.md")
if __name__=="__main__":
    main()

