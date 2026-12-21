# Smart Agentic Engineering Toolkit

繁體中文 · [English](README.en.md)　　[互動範例](https://phenomenoner.github.io/smart-agentic-engineering-toolkit/#demo) · [安裝說明](docs/installation.md) · [技能目錄](https://phenomenoner.github.io/smart-agentic-engineering-toolkit/#skills) · [MIT](LICENSE)

[![AI 寫好程式了。可以交付了嗎？開啟繁體中文互動指南](docs/assets/share-zh.png)](https://phenomenoner.github.io/smart-agentic-engineering-toolkit/)

**Smart Agentic Engineering Toolkit 是一套給 Codex、Hermes Agent 和其他相容開發工具使用的開源軟體工程技能組。** 17 個 Agent Skills 可以分開用。工程師能用具體案例重現問題、測試修正，帶隊的人則能看出誰負責整合、哪些結果已驗證、還缺什麼證據。

## 你遇到哪個問題？

| 開發情境 | 先用哪個技能 | 團隊能核對的結果 |
| --- | --- | --- |
| 測試都過了，畫面偶爾顯示舊資料 | [除錯與狀態追蹤](skills/engineering-debugging/SKILL.md) | 觸發錯誤的操作順序，以及寫入舊資料的位置 |
| 「匯出目前清單」每個人理解不同 | [規格與驗收](skills/engineering-specification/SKILL.md) | 一份範例輸入、預期檔案及禁止匯出的欄位 |
| API 和介面分頭做，合起來卻不能用 | [PMO 協作](skills/pmo-stance/SKILL.md)與[進度看板](skills/engineering-pm-dashboard/SKILL.md) | 共用的錯誤格式、各自負責的檔案及整合驗收人 |
| 每輪審查都只多找出一個問題 | [整批程式碼審查](skills/batch-complete-independent-review/SKILL.md) | 依根因整理的發現、重現步驟及尚未檢查的路徑 |
| 同一類事故一再發生 | [事故回歸](skills/incident-to-regression/SKILL.md) | 去識別化的事件序列與能攔下同類錯誤的測試 |

[選一個情境，複製可直接使用的提示詞 →](https://phenomenoner.github.io/smart-agentic-engineering-toolkit/#problems)

## 先試一個會漏掉的錯誤

使用者先選 A，再選 B。兩次請求都成功了，畫面卻不一定停在 B。只測每次請求的結果，就會漏掉「哪一次回應最後改了畫面」。

| 回應抵達順序 | 收到回應就寫入 | 核對最新請求編號再寫入 |
| --- | --- | --- |
| A → B | B | B |
| B → A | A，蓋掉使用者最後的選擇 | B |

**[在瀏覽器切換回應順序](https://phenomenoner.github.io/smart-agentic-engineering-toolkit/#demo)**，不需要帳號、模型或專案權限。這是可檢查[原始碼](docs/assets/site.js)的模擬範例。

在有類似畫面且已載入技能的專案中，可以試這段提示詞。

```text
@state-audit 使用者先選 A 再選 B，B 的回應先到。
請沿著請求編號、狀態寫入和畫面更新追查，找出舊回應可能覆蓋新選擇的位置。
列出能重現問題的步驟，以及修正後應通過的測試。先不要改檔。
```

`@state-audit` 是 [engineering-debugging 的提示詞約定](skills/engineering-debugging/references/state-machine-audit.md)。可以只要求盤點，也可以明確授權修正。若要判斷能否交付，再用[測試與完整性檢查](skills/completeness-and-test-synthesis/SKILL.md)對照真實操作。

## 如何安裝

[下載 v0.7.0 正式版](https://github.com/phenomenoner/smart-agentic-engineering-toolkit/releases/tag/v0.7.0)，用同頁的 `SHA256SUMS.txt` 核對 ZIP，解壓縮後進入資料夾。也可以用 Git 取得同一版。

```sh
git clone --branch v0.7.0 https://github.com/phenomenoner/smart-agentic-engineering-toolkit.git
cd smart-agentic-engineering-toolkit
```

### Codex App

需要支援外掛的 Codex CLI。在剛下載的目錄中執行以下指令，透過單一外掛取得 17 個技能。

```sh
codex plugin marketplace add .
codex plugin add smart-agentic-engineering-toolkit@smart-agentic-engineering-toolkit
codex plugin list
```

確認來源指向這份本機目錄，保留該目錄。重新啟動桌面 App，在新任務試用上面的案例。已安裝舊版本或同名技能時，請先看[更新與衝突處理](docs/migration.md)。

### Hermes Agent

以下示範預設設定檔，使用 Python 3.11 以上和 POSIX shell。使用其他設定檔時請換成對應目錄。先預覽 11 個核心技能的變更。

```sh
sh scripts/install.sh "$HOME/.hermes/skills" core
```

確認沒有衝突後再套用，接著開啟新工作階段驗證。

```sh
sh scripts/install.sh "$HOME/.hermes/skills" core --apply
hermes skills list --source local --enabled-only
```

其他相容工具的安裝方式、個別技能和選用套件，請見[完整安裝說明](docs/installation.md)與[安裝組合](profiles)。

## 在日常開發中使用

- **同一批資料要追問好幾次**。已知的問題可以批次跑完。資料穩定、環境允許時，可以在常駐 Node REPL 透過[快照讀取工具](skills/programmatic-tool-composition/references/resident.md)重用已解析的 JSON 或 JSONL。來源變更或工作階段重設後，重新載入並核對。[工具選用指南](docs/tool-selection.md)
- **想讓多個代理分工**。明確要求 PMO 模式，先釐清共用介面和驗收責任。主代理保留整合權。[離線路由工具](skills/pmo-stance/references/route-selection.md)只比較呼叫端提供的角色、可用模型與限制，不會自行呼叫模型。
- **需要控制工作範圍**。新發現要另外判斷是否在授權範圍內。可逆的小變更採聚焦檢查，涉及權限、隱私或不可逆操作時，先取得對應證據與授權。小修改可以直接完成。[技能選用與停止條件](docs/taxonomy.md)

## 驗證與貢獻

```sh
python -m pip install --editable ".[dev]"
python scripts/validate_toolkit.py --release
python -m pytest -q
```

[技能清單](catalog/skills.json) · [測試案例](evals/README.md) · [選用整合](docs/integrations.md) · [更新紀錄](CHANGELOG.md) · [貢獻指南](CONTRIBUTING.md)

請在原始碼庫改善技能，並附一個能看出差異的例子，例如什麼情況應介入、什麼情況直接完成即可。
