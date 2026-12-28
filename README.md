# CodeGuard

自由開源軟體期末專題 · v1.0 · Python 3.12

## 研究目的

當基本測試通過、AI 卻指出程式有錯，CodeGuard 會驗證 AI 提出的輸入是否合法，並用獨立參考程式計算預期答案，再實際執行候選程式比對結果。一般測試、靜態檢查與反例驗證的證據會用來決定放行（PASS）、人工複審（REVIEW）或阻擋（BLOCK）。完整研究設計見 [CodeGuard-v1.0.md](CodeGuard-v1.0.md)。

## 期末展示與實驗結果

- [PR #1 隱藏錯誤](https://github.com/badouhuan/CodeGuard/pull/1) 通過基本測試，但輸入 `5 3` 時輸出 `-2`，預期是 `2`。[Actions 摘要](https://github.com/badouhuan/CodeGuard/actions/runs/51953926762) 顯示 CodeGuard 判定 BLOCK。
- [PR #2 非典型正解](https://github.com/badouhuan/CodeGuard/pull/2) 採用排序後相減的寫法。[Actions 摘要](https://github.com/badouhuan/CodeGuard/actions/runs/51953984428) 顯示 CodeGuard 判定 PASS。
- 五題各有四種程式版本，共 20 份樣本。原實驗固定同一批 AI 回覆，比較決策規則。CodeGuard 開啟反例驗證後，自動決策覆蓋率從 13/20（65%）提高到 17/20（85%）。見[原實驗結果](runs/experiment-v1-live/RESULTS.md)。

GitHub Actions 使用先前保存的 AI 回應，並重新執行基本測試與反例。紅燈顯示檢查失敗，目前未啟用強制合併保護。

### 補充實驗

同一批 20 份樣本以 `ornith-35b` 分別重跑。直接否決組只接受單一 `PASS`、`FAIL` 或 `REVIEW` 標籤，AI 回 `FAIL` 即依規則阻擋，無須驗證反例。CodeGuard 組使用原提示詞，並在本機執行反例驗證。

| 審查方式 | 正確放行 | 正確阻擋 | 漏放 | 誤擋 | 人工複審 |
| --- | ---: | ---: | ---: | ---: | ---: |
| CI＋AI 直接否決（單一標籤） | 9 | 10 | 0 | 0 | 1 |
| CodeGuard（重跑） | 8 | 9 | 0 | 0 | 3 |
| CodeGuard（原實驗） | 8 | 9 | 0 | 0 | 3 |

直接否決組這輪完成了更多自動決策。CodeGuard 重跑時成功重現 8 筆反例。詳見[補充實驗紀錄](FOLLOW-UP-RESULTS.md)。

## 如何執行

無需額外 Python 套件。在專案根目錄開啟 PowerShell。以下指令可離線重播兩個展示案例、執行測試與核對已保存的證據。

```powershell
python demo.py
python demo.py --variant B
python -m unittest discover -s tests -v
python audit.py
```

需要重跑實驗時，使用新的結果目錄。可先跑第 10055 題，或直接跑五題並產生比較結果。

```powershell
python run_experiment.py --problem 10055 --run-dir runs/pilot-10055
python run_experiment.py --run-dir runs/replication-v1
python evaluate.py --run-dir runs/replication-v1
```

預設使用 THU_API_KEY、THU_API_BASE_URL 環境變數，固定 model=ornith-35b。勿把金鑰寫入程式、紀錄或 Git。已存的樣本結果會跳過，避免重複付費。遇授權、額度、伺服器或連線錯誤自動停止；待恢復後執行 python run_experiment.py --retry-errors，再執行 python evaluate.py。

若只需要本機測試，可執行 python run_experiment.py --offline --run-dir runs/offline-test 和 python evaluate.py --run-dir runs/offline-test。離線的 AI NOT_RUN 不可冒充正式結果。

完整重跑應指定新的 --run-dir，例如 runs/replication-v1。變更程式碼、提示詞或模型也必須另開 run-dir。避免覆蓋已收集的證據。build_dataset.py 為可重現資料集的腳本，現有資料已凍結，正式實驗通常不必再次執行。

## 目錄簡介

- samples/：以雜湊驗證的 20 份匿名 Python 程式。
- data/problems.json：五題規格摘要與原始 UVa 來源。
- data/basic.json：基本測資。
- data/private/：評估階段的保留測資與 A/B/C/D 標籤。模型請求不包含此資料。
- codeguard/：獨立參考計算、執行、靜態分析、AI 審查、治理政策。
- prompt.txt：固定提示詞。
- tests/：治理、錯誤分類、oracle、JSON 及反例重現測試。
- runs/experiment-v1-live/records/：每筆審查原始結果、證據 ID、決策理由、耗時與 API 用量。
- runs/experiment-v1-live/RESULTS.md、comparison.csv、summary.json：獨立評估後的比較摘要。
- .github/workflows/：本機與 GitHub Actions 使用的 CI、PR 展示及手動實驗流程。

## 實驗限制與實作選擇

- 本次以 CPE/UVa 五題作為題目來源。測資及參考答案由本專案自行建立並用獨立演算法驗證，未向官方評判系統提交，不能標示為 CPE 官方 AC/WA。
- 靜態分析暫用 Python AST + compile，實作三條明確規則（bare except、eval/exec、wildcard import）。本機缺少 Ruff，故尚未使用 Ruff；靜態分析不會承諾發現所有邏輯缺陷。
- AI 看題目摘要與單一匿名程式，沒有收到測資、預期標籤、其他程式或保留測資。模型自行提出的反例，用獨立參考計算重現後才能提升為 BLOCK。
- HTTP 500 的 coder 連線測試未成功，ornith-35b 的連線測試成功。正式比較固定同一模型。resolved_model 是伺服器回傳別名，不足以識別精確權重版本。
- 先驗證完整資料集、收集審查與決策、再比對保留測資。相同審查結果用於各策略，避免不同 AI 抽樣影響比較。
- 基本測試和 holdout 使用相同 oracle 與執行器、不同輸入。此設計保持模型盲測，但不是實體隔離的生產級評測服務。
- 只執行本專題自行編寫且可信的樣本。暫存目錄、超時及縮減子行程環境變數不是安全沙箱；禁止把未受信任任意 PR 直接交給此執行器。
- GitHub AI 工作流程由預設分支手動觸發，一般 PR 的檢查與展示可離線執行。API 診斷紀錄見 [API-DIAGNOSTICS.md](runs/API-DIAGNOSTICS.md)。


## 補跑與匯出

- pwsh -File Resume-Experiment.ps1 -RetryErrors：僅補跑未完成或工具故障紀錄（有效 AI 結果不重新呼叫）。
- python report_zh.py：依最新 summary.json 生成繁體中文實驗結果。

## 命名與歷史紀錄

小組專題對外名稱為 CodeGuard。歷史實驗的策略鍵 `alice` / `alice_no_repro` 與原始證據保留不變，以確保已凍結的設定、雜湊與決策可重播。這些是舊版內部識別字，不是現行專題名稱。
