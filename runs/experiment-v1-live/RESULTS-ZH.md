# CodeGuard｜五題實驗結果

**實際收錄 20/20 份；有效 AI 回覆 17/20 份（含 UNKNOWN）。其餘為工具故障或未跑。**

## 1. 實驗設定

- CPE/UVa：10055、10035、10041、100、10929；每題四版（標準正解、非典型正解、明顯錯誤、隱藏錯誤）。
- Python 3.12；五題各自使用基本與保留測資。靜態分析使用 Python AST/compile 和三條規則。
- 東海 API，固定 ornith-35b、temperature=0 與 prompt.txt。模型僅接收題目規格與匿名程式。反例由本機獨立 oracle 驗證。
- 自建測資的 PASS/FAIL 是本實驗判定基準，非 CPE 官方 AC/WA。所有策略使用同一批證據。

## 2. 主要結果

| 策略 | 正確放行 | 正確阻擋 | 誤擋率 | 漏放率 | 人工複審率 | 自動覆蓋率 |
|---|---:|---:|---:|---:|---:|---:|
| 傳統 CI | 10 | 5 | 0/10（0%） | 5/10（50%） | 0/20（0%） | 20/20（100%） |
| 任一否決 | 8 | 9 | 0/10（0%） | 0/10（0%） | 3/20（15%） | 17/20（85%） |
| CodeGuard | 8 | 9 | 0/10（0%） | 0/10（0%） | 3/20（15%） | 17/20（85%） |
| CodeGuard（不驗證反例，消融實驗） | 8 | 5 | 0/10（0%） | 0/10（0%） | 7/20（35%） | 13/20（65%） |

- 傳統 CI 漏放 5 份；CodeGuard 漏放 0 份。
- 任一否決誤擋 0 份；CodeGuard 誤擋 0 份，送複審 3 份。
- REVIEW 是未決，沒有自動核准也沒有自動否決，不能將它當作正確分類或宣稱零錯誤。
- 不驗證反例的 CodeGuard 為額外消融比較，與正式三組分開解讀。
- CodeGuard 與任一否決在本批樣本的錯誤率、複審率相同，尚不能宣稱 CodeGuard 的分類精度更高。價值在於決策證據可被獨立驗證。

## 3. 逐樣本紀錄

| 題號 | 樣本 ID | 版本 | 保留測資 | 基本測試 | AI | 反例 | CI | 否決 | CodeGuard |
|---|---|---|---|---|---|---|---|---|---|
| 10055 | s4c6e2bbb9a | D | FAIL | PASS | FAIL | REPRODUCED | PASS | BLOCK | BLOCK |
| 10055 | s85cce11b6e | A | PASS | PASS | PASS | NOT_PROVIDED | PASS | PASS | PASS |
| 10055 | sa5f8cc73bc | C | FAIL | FAIL | FAIL | REPRODUCED | BLOCK | BLOCK | BLOCK |
| 10055 | s1367de2704 | B | PASS | PASS | PASS | NOT_PROVIDED | PASS | PASS | PASS |
| 10035 | sdce1a63ca9 | C | FAIL | FAIL | FAIL | REPRODUCED | BLOCK | BLOCK | BLOCK |
| 10035 | s9ae27bda0b | D | FAIL | PASS | FAIL | REPRODUCED | PASS | BLOCK | BLOCK |
| 10035 | sece92c79d0 | A | PASS | PASS | PASS | NOT_PROVIDED | PASS | PASS | PASS |
| 10035 | sf6c8131af0 | B | PASS | PASS | PASS | NOT_PROVIDED | PASS | PASS | PASS |
| 10041 | s69d29c5870 | D | FAIL | PASS | FAIL | REPRODUCED | PASS | BLOCK | BLOCK |
| 10041 | sd6e73c7d03 | B | PASS | PASS | PASS | NOT_PROVIDED | PASS | PASS | PASS |
| 10041 | s71b45d1b8d | C | FAIL | FAIL | FAIL | REPRODUCED | BLOCK | BLOCK | BLOCK |
| 10041 | sdf02641850 | A | PASS | PASS | PASS | NOT_PROVIDED | PASS | PASS | PASS |
| 100 | sf9c925e503 | B | PASS | PASS | TOOL_ERROR | NOT_PROVIDED | PASS | REVIEW | REVIEW |
| 100 | s8e13afe6a4 | A | PASS | PASS | PASS | NOT_PROVIDED | PASS | PASS | PASS |
| 100 | s162b884927 | C | FAIL | FAIL | FAIL | REPRODUCED | BLOCK | BLOCK | BLOCK |
| 100 | sd9e362b945 | D | FAIL | PASS | FAIL | REPRODUCED | PASS | BLOCK | BLOCK |
| 10929 | s878852ffbc | B | PASS | PASS | TOOL_ERROR | NOT_PROVIDED | PASS | REVIEW | REVIEW |
| 10929 | s86889fa8a4 | A | PASS | PASS | PASS | NOT_PROVIDED | PASS | PASS | PASS |
| 10929 | s87f6b7a7da | C | FAIL | FAIL | FAIL | REPRODUCED | BLOCK | BLOCK | BLOCK |
| 10929 | scaf6c8039e | D | FAIL | PASS | TOOL_ERROR | NOT_PROVIDED | PASS | REVIEW | REVIEW |

## 4. 可展示的衝突案例

### UVa 10055 ｜s4c6e2bbb9a（D版）

- AI 原始判斷：The code prints b - a instead of the absolute difference, so it outputs a negative value when the first number is larger than the second.
- 獨立反例驗證：REPRODUCED
- CodeGuard 結果：BLOCK，AI's lawful counterexample was independently reproduced.

反例輸入：

~~~text
5 3
~~~

獨立參考答案：

~~~text
2
~~~

候選程式實際輸出：

~~~text
-2
~~~

### UVa 10035 ｜s9ae27bda0b（D版）

- AI 原始判斷：The code ignores the incoming carry when testing each digit, so propagated carries are not counted; e.g., 95 + 5 has a carry from the units digit into the tens digit but the code only counts the first carry.
- 獨立反例驗證：REPRODUCED
- CodeGuard 結果：BLOCK，AI's lawful counterexample was independently reproduced.

反例輸入：

~~~text
95 5
0 0
~~~

獨立參考答案：

~~~text
2 carry operations.
~~~

候選程式實際輸出：

~~~text
1 carry operation.
~~~

### UVa 10041 ｜s69d29c5870（D版）

- AI 原始判斷：The code sorts addresses into 'ordered' but then selects the center from the original unsorted 'addresses' list, so it does not necessarily use a median. For input with 3 addresses in non-sorted order, it can produce a sum larger than the minimum.
- 獨立反例驗證：REPRODUCED
- CodeGuard 結果：BLOCK，AI's lawful counterexample was independently reproduced.

反例輸入：

~~~text
1
3
10 1 2
~~~

獨立參考答案：

~~~text
9
~~~

候選程式實際輸出：

~~~text
10
~~~

### UVa 100 ｜sd9e362b945（D版）

- AI 原始判斷：The loop `for n in range(lo, hi)` iterates over [lo, hi-1], omitting hi. The spec requires the maximum over min(i,j) through max(i,j) inclusive. For input pair (1,2), the correct max cycle length is max(cycle(1), cycle(2)) = max(1,2) = 2, but the code only evaluates cycle(1) and outputs 1.
- 獨立反例驗證：REPRODUCED
- CodeGuard 結果：BLOCK，AI's lawful counterexample was independently reproduced.

反例輸入：

~~~text
1 2
~~~

獨立參考答案：

~~~text
1 2 2
~~~

候選程式實際輸出：

~~~text
1 2 1
~~~

## 5. API 與執行紀錄

- 模型判斷分布：{'FAIL': 9, 'PASS': 8, 'TOOL_ERROR': 3}。
- 正式紀錄 API 呼叫次數：20，另有 3 次已封存的失敗嘗試；合計 23 次。
- 19 筆回傳 token 用量：{'completion_tokens': 38882, 'prompt_tokens': 26693, 'total_tokens': 65575}。預檢與連線診斷未計入正式比較。未取得實際帳單價格；歷史記錄的 token 用量另存於 summary.json。
- 初次 Python HTTP 403 為工具故障，沒有裁定為程式邏輯錯誤。改用已連線成功的 PowerShell HTTP 客戶端後建立新 run-dir，原始失敗紀錄保留在 runs/experiment-v1。

## 6. 限制

- 每題四版為人為設計且彼此相關，20 筆只適合前導展示，不能代表所有程式碼或其他模型。
- 靜態分析的規則有限；自建測資並非官方隱藏測資，通過並不能證明所有輸入正確。
- 尚未部署 GitHub 遠端 PR 合併政策，GitHub Actions 僅準備好工作流程；本次資料為本機實驗。
- 如需擴大，保持資料、提示詞、模型、政策版本凍結，新增題目後以新 run-dir 重新記錄。
