# GitHub 部署與 PR 展示（第二階段）

## 一次性部署

1. 以自己的 GitHub 帳號登入，在 https://github.com/new 建立 **Private** 儲存庫 `ALICE-CodeGuard`。不要初始化 README、.gitignore 或授權檔。
2. 確認 Repository owner 是 `badouhuan`（如實際不同，請用正確帳號替換下方網址）。
3. 在已獲 GitHub OAuth 授權的 **Git Bash** 執行：

```bash
cd '/c/Users/user/Documents/Codex/2026-12-26/new-chat-3/ALICE-CodeGuard'
git status --short --branch
git remote -v
# 若 origin 尚未設定：
git remote add origin https://github.com/badouhuan/ALICE-CodeGuard.git
git push -u origin main
git push -u origin demo/hidden-bug
git push -u origin demo/noncanonical-correct
```

如果 `origin` 已存在，請先核對它就是上述私人儲存庫，不要直接覆蓋其他專案的連線。不用貼出密碼、Token 或東海 API Key，也不需要管理員權限。

## 建立兩個 PR

在已登入的 GitHub 上，分別選擇 base `main`、compare `demo/hidden-bug` 和 `demo/noncanonical-correct`，建立 PR（不要合併）。可使用下列比較頁：

- `https://github.com/badouhuan/ALICE-CodeGuard/compare/main...demo%2Fhidden-bug?expand=1`
- `https://github.com/badouhuan/ALICE-CodeGuard/compare/main...demo%2Fnoncanonical-correct?expand=1`

建議 PR 標題：`Demo: hidden logic bug`、`Demo: noncanonical but correct solution`。

| 分支 | 基本測試 | 歷史 AI 判斷 | 反例重現 | ALICE gate | 預期 Actions |
|---|---|---|---|---|---|
| main（A） | PASS | PASS | 不適用 | PASS | 綠燈 |
| demo/hidden-bug（D） | PASS | FAIL | REPRODUCED | BLOCK | 紅燈 |
| demo/noncanonical-correct（B） | PASS | PASS | 不適用 | PASS | 綠燈 |

在 Actions / PR Checks 頁面展開 `ALICE PR demonstration / alice-pr-gate`，查看 Summary 和 `alice-pr-decision` artifact，展示傳統 CI 與 ALICE 的決策差異。`CodeGuard corpus CI` 是另一個獨立的資料集與治理單元測試工作流程。

## 12/29 報告示範要點

- 在 D 版 PR：基本測資未發現問題，AI 提出的合法輸入 `5 3` 重新執行後得到 `-2`，但正確答案為 `2`，因此 ALICE BLOCK。
- 在 B 版 PR：排序後相減的寫法非典型，但正確，ALICE PASS。
- PR gate 不呼叫新 AI：僅重播先前實際東海 API 判斷，候選程式 SHA-256 必須和歷史證據完全吻合，並重新執行基本測試及反例。未知候選程式不執行、判為 REVIEW，需要新的審查證據。
- PR gate 非生產級安全沙盒；只供本專案的可信樣本展示。GitHub PR workflow 不使用 API secret，權限只讀取內容，checkout 不保留憑證。
- 紅燈代表檢查失敗；只有設定適當的 required status checks / branch protection（若帳號方案支援）才會真正阻止合併。目前未設定遠端保護，也不對此次實驗聲稱已完成正式 CPE 線上評判。

## 離線備援

在本機分支執行 `python pr_gate.py`，可將相同的報告和 JSON 輸出到 `runs/pr-demo/`。PASS、BLOCK、REVIEW 的結束碼分別是 0、1、2。`python demo.py` 可重播已保存的原始 D 版證據，不需要網路。

如有需要先執行 `python audit.py` 驗證 20 筆正式歷史記錄，或 `python -m unittest discover -s tests -v` 驗證治理及 PR gate。
