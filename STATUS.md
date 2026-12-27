# 12/26 工作完成紀錄

- [x] UVa 10055 四版；兩套測資；Unit Test、Static Analysis、AI Reviewer 與治理決策。
- [x] 擴展五題共 20 份、每份基本測資及獨立 holdout 標籤核對。
- [x] 固定提示詞、政策、模型與資料雜湊；三個主要策略和額外的反例驗證消融比較。
- [x] 20/20 份正式決策紀錄、17/20 有效模型判斷。3 筆工具故障（1 筆逾時、2 筆格式錯誤）已各補跑一次仍未成功，歷史在 history/；沒有將故障當成功能錯誤。
- [x] 11 項治理引擎測試、4 項 PR gate 測試、20 份資料集標籤驗證，以及 20 筆正式紀錄的雜湊核對與決策重播。
- [x] 已在 GitHub Actions 驗證兩個展示 PR。隱藏錯誤判定 BLOCK，非典型正解判定 PASS。
- [x] 可離線重播的 demo.py 與繁體中文成果報告。
- [ ] 之後若 API 恢復，可補跑三個失敗樣本；可保留當前結果直接進行期末簡報。
- [ ] CPE 線上正式評判與遠端 GitHub 合併保護仍未完成。本次是自建 holdout 評測。

## 結果使用說明

開啟 runs/experiment-v1-live/RESULTS-ZH.md 看報告，comparison.csv 看逐筆比較表，summary.json 看計數及用量。正式觀測目前 17 個有效 AI 判斷、3 個未決，CodeGuard 與任一否決在本批分類結果相同。相對於未驗證反例的治理版本，獨立重現提升自動決策覆蓋率從 65% 至 85%。五題樣本規模不足以支持普遍優越性。

執行 python demo.py 可展示 10055 的真實反例，python audit.py 可不需 API 驗證歷史結果。
執行 pwsh -File Resume-Experiment.ps1 -RetryErrors 將跳過已有效的判斷，只補跑故障或未完成的樣本。

