# CodeGuard

自由開源軟體期末專題 · v1.0 · Python 3.12

## 研究目的

針對程式碼審查中的衝突，將執行證據、靜態規則與 AI 推理證據交給治理引擎，分別輸出 PASS、REVIEW、BLOCK。原始架構與完整研究設計見 CodeGuard-v1.0.md。

## 如何執行

無需額外 Python 套件。在專案根目錄開啟 PowerShell。

1. 驗證引擎：python -m unittest discover -s tests -v
2. 驗證資料集：python validate_dataset.py
3. 10055 前導實驗：python run_experiment.py --problem 10055
4. 五題完整實驗：python run_experiment.py
5. 獨立評測和比較：python evaluate.py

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
- .github/workflows/：可重現 GitHub Actions 範例，尚未推送或在 GitHub 主機實際執行。

## 實驗限制與實作選擇

- 本次以 CPE/UVa 五題作為題目來源。測資及參考答案由本專案自行建立並用獨立演算法驗證，未向官方評判系統提交，不能標示為 CPE 官方 AC/WA。
- 靜態分析暫用 Python AST + compile，實作三條明確規則（bare except、eval/exec、wildcard import）。本機缺少 Ruff，故尚未使用 Ruff；靜態分析不會承諾發現所有邏輯缺陷。
- AI 看題目摘要與單一匿名程式，沒有收到測資、預期標籤、其他程式或保留測資。模型自行提出的反例，用獨立參考計算重現後才能提升為 BLOCK。
- HTTP 500 的 coder 連線測試未成功，ornith-35b 的連線測試成功。正式比較固定同一模型。resolved_model 是伺服器回傳別名，不足以識別精確權重版本。
- 先驗證完整資料集、收集審查與決策、再比對保留測資。相同審查結果用於各策略，避免不同 AI 抽樣影響比較。
- 基本測試和 holdout 使用相同 oracle 與執行器、不同輸入。此設計保持模型盲測，但不是實體隔離的生產級評測服務。
- 只執行本專題自行編寫且可信的樣本。暫存目錄、超時及縮減子行程環境變數不是安全沙箱；禁止把未受信任任意 PR 直接交給此執行器。
- GitHub AI 工作流程只允許預設分支手動觸發，AI secret 僅在該步驟提供。一般 PR 使用離線 CI。尚未真正設定 branch protection 或阻擋合併；三種決策都屬實驗中的模擬。
- 使用者要求留意工作額度。API 端若回傳錯誤即保存每筆紀錄並停止，沒有自動切換金鑰。ChatGPT 的五小時配額不由本程式控制。

- THU 首次 urllib 請求 HTTP 403，改用已測試成功的 PowerShell HTTP 客戶端，維持同一金鑰與模型；失敗紀錄在 runs/experiment-v1，正式紀錄在 runs/experiment-v1-live。可用 python audit.py 不呼叫 API 驗證證據雜湊及重播決策。


## 報告時離線展示

- python demo.py：重播 10055 D 版的實際反例與三策略決策。
- python demo.py --variant B：重播非典型正解。
- python audit.py：核對所有正式證據雜湊、固定組態與決策重播，不呼叫 API。
- pwsh -File Resume-Experiment.ps1 -RetryErrors：僅補跑未完成或工具故障紀錄（有效 AI 結果不重新呼叫）。
- python report_zh.py：依最新 summary.json 生成繁體中文實驗結果。

## 命名與歷史紀錄

小組專題對外名稱為 CodeGuard。歷史實驗的策略鍵 `alice` / `alice_no_repro` 與原始證據保留不變，以確保已凍結的設定、雜湊與決策可重播。這些是舊版內部識別字，不是現行專題名稱。
