# Smart Agentic Engineering Toolkit

[English](README.en.md)

一組可獨立觸發、可驗收、可持續改進的軟體工程 skills。它把我們常用的工作方式整理成
清楚的產品，而不是再造一套「所有任務都必須照表操課」的方法論。

建議路徑是：需要時先規格化，再實作、review、用測試或 incident drill 補足證據，直到
主張被支持或遇到明確 stop condition。任務可以直接從診斷、實作、review 或 incident
開始；小改動不必先產生計畫、WAL、worktree、subagent 或完整測試套件。

若規格正在引入實質機制，先明問「Do we really need this to make things happen?」與「Is
there a simpler and more direct way?」，把可觀察 outcome/invariant 與 mechanism proxy 分開，
優先考慮刪除、人工操作、內嵌/即時計算或既有平台 primitive；只有確有需要才增加新狀態。
這是條件式煞車，已清楚的小型 contract 仍可直接實作。

**新finding不自動等於新scope。** 行動前先依已授權deliverable與claim分類為`IN_SCOPE`、
最小`SCOPE_GUARD`、`ADJACENT_RISK`或`OUT_OF_SCOPE`。若處置會提高claim、acceptance level、
release rigor、system boundary、authority、writable surface或external effects，必須停在明示的
scope-change checkpoint。嚴重finding仍應揭露，但severity本身不能修改任務授權。

**Assurance 必須依風險局部化並保持比例。** 每個實質finding都要在第一個受影響的effect
boundary記錄 **consequence × estimated frequency**、可逆性／containment與證據信心。高後果的
authority、security、privacy、irreversible、cutover、rollback或delivery effect在效果發生前
fail closed；可證明為低後果、低頻率且可逆的residual則可採 **bounded fail-open**，保留證據與
repair trigger，不污染整個candidate、不另開full review，也不提高原授權claim。

## 日常開發怎麼選工具

| 要解決的問題 | 建議起點 |
| --- | --- |
| 同一批資料的問題都已知 | 一次跑完批次檢查，保留可重播的程式 |
| 需要持續追問同一份 JSON | 在可用的 Node REPL 重用已解析的資料，檔案變更後重新載入 |
| 跨檔追查呼叫關係 | 有現成索引時先用 CodeGraph，再回原始碼和測試核對 |
| 工作還在跑 | 先沿用原本的等待機制，可能遺失結果時才加監督器 |
| 評估是否分工 | 先比較直接完成的成本，保留關聯欄位和原始證據位置 |

詳見[工具選用指南](docs/tool-selection.md)與[常駐 JS 範例](skills/programmatic-tool-composition/references/resident.md)。
PMO 依當前主機政策區分工作代理、顧問和獨立審查者。模型換代時重新確認可用路徑與推理強度，舊分數不能取代最新的可用性檢查。

## 這套工具解決什麼

- 把「先想清楚」落成可觀察行為、non-goals、失敗語意與可證偽 acceptance，而不是只寫
  一份大計畫；實質機制還要先列出複雜度、authority、recovery 與 failure-state 成本。
- 把 implementation、debugging、review、readiness judgment 與 incident regression 分開，
  避免一個 skill 偷渡另一個 skill 的權限或結論。
- 用跨階段anti-scope-drift guard讓finding與驗證深度受已授權claim約束，同時保留owner明示
  scope amendment後的直接路徑。
- 對具有多個可獨立失敗環節、且integration回饋昂貴的composite seam，條件式採用unit-first：
  先證明各link與contract-relevant failure class，再測composition boundary，最後才驗證低層
  無法代表的native或lifecycle行為。
- 對陌生OS/provider/runtime primitive先做最小、無live effect的constructibility probe，再
  凍結廣泛protocol或formal matrix；specification、delivery、same-cause retry與full-review
  wave 都要先訂出次數上限。用完就停止該機制，其他已授權的工作可繼續。
- 長任務綁定toolkit version與canonical commit；規則變更只能明示rebind或重啟new task，禁止
  session內silent policy mixing。
- 對 TOCTOU、ABA、PID/handle reuse、replacement cleanup、rollback ownership 等時序問題，
  要求 forbidden trace、linearization point、stable capability/CAS 與精準 interleaving test。
- 把 WAL 當最小可恢復地圖；Canvas、CodeGraph、AAR、knowledge graph 與模型 worker 都是
  可選增強，不是權威或品質證明。
- 長任務可選用 [canon orchestration profile](workflows/specify-implement-review-drill.md)：
  以無狀態 transition guard 鎖住產品承諾與目標終態，用五個邏輯責任視角、兩個有預算的
  loop 與 shadow specification reopen 協作，並把 core、每個 host seam、per-target release
  與 overall verdict 分開，避免中途里程碑或單一平台 PASS 冒充完成。
- 每個 toolkit-owned skill 都內建 upstream improvement protocol：發現實質缺口時，整理
  public-safe evidence、精確 patch 與判別性 eval；有 GitHub 寫入授權才開 draft PR，否則
  提供 PR-ready packet 並明確詢問是否代為提交。

## 分類

| 類別 | Skills |
| --- | --- |
| Core | `engineering-specification`, `engineering-debugging`, `engineering-implementation`, `engineering-wal`, `engineering-pm-dashboard`, `pmo-stance`, `batch-complete-independent-review`, `completeness-and-test-synthesis`, `incident-to-regression`, `specify-temporal-ownership`, `evolve-engineering-toolkit` |
| Assurance | `canon-engineering-disciplines` |
| Navigation / composition | `codegraph-first-navigation`, `programmatic-tool-composition` |
| Windows / Codex adapters | `long-run-supervisor`, `codex-app-mcp-update` |
| Explicit provider adapter | `claude-independent-review` |

用 [`$pmo-stance`](skills/pmo-stance/SKILL.md) 協調工程交付。主 agent 負責整合與驗收，
Baton 判斷是否值得派工。已准入的路由有可比較資料時，可用離線 Pareto 評分輔助選擇。
人工選擇可指定路由，也可沿用當前主機的角色預設。

完整 trigger、non-trigger、implicit policy 與 canonical owner 在
[`catalog/skills.json`](catalog/skills.json) 與 [`docs/taxonomy.md`](docs/taxonomy.md)。

## 狀態機排查與優化

載入本版 `engineering-debugging` 後，可用提示詞 hook `@state-audit` 啟動顯性及隱性狀態機
排查。流程追蹤狀態 owner、旗標、數量、時序、恢復、送單或其他副作用與 UI 投影，依功能、
正確性、效能及排錯價值評估方案。維持現有設計也可以是有證據支持的結果。

```text
@state-audit 找出這個專案的顯性及隱性狀態機，評估優化方案，實作有依據的本機調整，
驗證受影響流程，最後整理實際改變的運作邏輯。
```

若只需要盤點，可在請求中寫明「只盤點與評估」。也可使用 `$engineering-debugging` 加上
同一請求。這個入口屬於 skill 的提示詞約定，host 需先發現本版 skill。詳細流程見
[狀態機排查與優化](skills/engineering-debugging/references/state-machine-audit.md)。

## Host-native 安裝

依 host 使用原生 distribution surface：Codex App 安裝 repo plugin；Hermes Agent 把 managed
profile 安裝到 `~/.hermes/skills`，或用 `hermes skills install` 安裝單一獨立 skill；其他
Agent Skills-compatible harness 優先用 native manager，否則才用 standalone profile installer。
plugin cache 與 installed projection 都不是 source。完整指令、conflict migration、update identity
與 fresh-context proof 見 [`docs/installation.md`](docs/installation.md)。

若環境已有同名 loose skills，先保留它們，利用本 toolkit 的新 skill 驗證 plugin 已被新
task 載入，再依 [`docs/migration.md`](docs/migration.md) 做可恢復的逐項切換。不要用 `Force`
覆蓋未知修改。

## 外部整合

`baton-fanout-skill` 仍由原 repo 擁有，toolkit 只 pin integration；Context Canvas、
Understand Anything 與 AAR 也維持各自 canonical owner。詳見
[`docs/integrations.md`](docs/integrations.md)。Superpowers 僅是比較資料，不會重新啟用其
mandatory bootstrap/TDD/worktree/fan-out chain。

## 驗證與貢獻

執行：

```powershell
python -m pip install --editable ".[dev]"
python scripts/validate_toolkit.py
python -m pytest -q
```

貢獻前請讀 [`CONTRIBUTING.md`](CONTRIBUTING.md)。尤其不要直接修改 installed skill 或
plugin cache；修正應落在 canonical source，並包含能區分修正前後的 activation、
non-activation 或 workflow eval。

## 狀態與限制

0.6.0 新增 @state-audit 提示詞 hook，沿用 engineering-debugging 提供顯性及隱性狀態機的排查、方案評估、已授權優化及運作邏輯報告。既有 63-case baseline 保留，新增 13 個 supplemental 靜態契約案例。source tests、安裝契約與 fresh-host 行為證據分別揭露，使用時由 host 先發現本版 skill。
