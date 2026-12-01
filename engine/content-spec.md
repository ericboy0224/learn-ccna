# 內容格式規格（給編寫教材的人與 AI 看）

每一章放在 `content/chNN-<slug>/`，全部用繁體中文（zh-Hant-TW）撰寫，技術名詞、指令、縮寫保留英文。
內容是對影片大綱的**改寫與再創作**，不要逐字抄逐字稿；用自己的話、生活比喻、新的例子。

## 目錄

```
chNN-<slug>/
├── README.md        章節總覽
├── lessons/         NN-<topic>.md   一個 Day 的內容拆成 1–3 個 lesson
├── challenges/      NN-<name>.md    實作／計算／排錯挑戰（每章 3–5 個）
├── quiz.md          章節測驗，12–15 題
├── boss.md          Boss 戰
└── cheatsheet.md    一頁速查表（考前複習用）
```

## README.md

- 章節橫幅、故事開場（Switchy/Rooty 的口吻，150 字內）
- 學習目標（玩家學完能做到什麼，3–6 點）
- 對應 CCNA 200-301 考綱條目（例如 `1.1 Explain the role and function of network components`）
- 來源影片：Day 編號與 YouTube ID 清單（見 `content/CHAPTER-MAP.md`）
- 預估時間、前置章節

## lessons/NN-topic.md

固定結構（用 `##` 小標）：

1. `## 故事鉤子`：2–4 句，接劇情
2. `## 比喻`：一個生活化比喻
3. `## 正式說明`：條列重點、定義、縮寫全名；需要時用 ASCII 圖或表格
4. `## 指令與輸出`（有 CLI 的才有）： 完整可複製的 IOS 指令與真實輸出
5. `## 考試會怎麼考`：3–5 個考點，含常見陷阱
6. `## 記憶口訣`：能用就用
7. `## Check-in`：2–3 題小測驗，附 `AI-ONLY` 解答區

每個 lesson 開頭加 frontmatter：

```yaml
---
id: ch05-l02
title: ...
days: [16]          # 對應影片 Day
videos: [cjFzOnm6u1g]
exam: [2.1, 2.2]    # 考綱條目
xp: 10
---
```

## challenges/NN-name.md

frontmatter：`id`、`type`（`cli-sim` / `calc` / `troubleshoot` / `matching` / `scenario`）、`xp: 30`、`topics: [...]`。

內文：

- `## 任務`：劇情化的情境與要完成的事
- `## 拓樸`：ASCII 圖與初始設定（IP、介面）
- `## 驗收條件`：玩家要做到什麼，怎麼用 show/ping 檢查
- `## 提示`：L1 / L2 / L3 三級（見 `engine/rules.md`）
- `## AI-ONLY`：標準答案、完整參考設定、故障注入清單、常見錯誤與對應的「錯誤輸出」

`calc` 類型要提供「題目產生規則」與至少 5 組已驗算的範例題。

## quiz.md

12–15 題，混合 CCNA 題型。每題：

```
### Q1 [topic-tag] [難度 1-3]
題目…
A. … B. … C. … D. …
<!-- AI-ONLY -->
答案：B
解析：為什麼 B 對、其他為什麼錯。
<!-- /AI-ONLY -->
```

涵蓋該章所有考點；至少 3 題是 CLI 輸出判讀或情境題；多選題要明寫「選兩個」。

## boss.md

3–5 個連續關卡的情境（有劇情、有拓樸、有故障），最後要求玩家整合本章所有概念。附完整驗收條件與 AI-ONLY 解答。

## cheatsheet.md

一頁內：關鍵表格、公式、指令清單、易混淆比較、考前 10 秒檢查項。

## 品質檢查（寫完自查）

- 技術事實必須對照逐字稿；逐字稿沒有但你確定的 CCNA 知識可補，不確定就不寫。
- 所有 IOS 指令與輸出要真實可用；所有計算題要實際驗算。
- 小白友善：第一次出現的縮寫必須展開並說明；不要假設玩家看過後面的章節。
- 每個 lesson 有至少一個比喻、一個考試陷阱、一個 check-in。


## 語言規則（考試是英文，教材要讓玩家兩種語言都會）

- 敘述與解釋用繁體中文；**所有考點關鍵字用英文**，第一次出現寫成 `中文（English term）`，之後以英文為主。例如：交換器（switch）、廣播網域（broadcast domain）、最長前綴匹配（longest prefix match）。
- 每個 lesson 的「考試會怎麼考」之後加 `## Exam Keywords` 小表：English term ｜ 中文 ｜ 一句英文定義（用考試會出現的措辭）。
- quiz.md 與 boss.md 的題目、選項、CLI 輸出一律用**英文**（模擬真實考試的措辭，如 "Which command…", "Which two statements are true?"）；解析（AI-ONLY）用繁體中文，並附上題目的中文大意（`中文大意：…`）。
- Check-in 小測驗可中英混用，但選項裡的專有名詞用英文。
- 縮寫第一次出現要展開並說明：`OSPF（Open Shortest Path First）`。

## 事實查核規則（內容必須合理、正確）

- 所有比喻與例子都必須在技術上站得住腳。不要為了好玩捏造不存在的行為（反例：AirDrop 只能由寄件者「推送」，不能向他人「索取」檔案，所以不能拿來當 client 請求 server 的例子）。例子優先用瀏覽器開網頁、DNS 查詢、共用資料夾、郵局、捷運等行為明確的情境。
- 比喻必須註明限制（「比喻在此為止」），避免玩家把比喻當成技術事實。
- 每個數字、預設值、AD 值、timer、port、cost、指令語法都要能在逐字稿或 Cisco 文件找到依據；不確定就不寫，或標示「以官方文件為準」。
- 與 CCNA 200-301 考綱無關的細節不要硬塞；與考綱相關的重要細節（例如 AD、預設 timer、Well-known ports、狀態機）不可遺漏。
- 寫完一章後做自我審查：逐個 lesson 列出「本檔所有可驗證的事實宣稱」，抽查至少 10 條對照逐字稿。

## 補充知識來源（逐字稿不足時）

- 逐字稿缺漏、含糊或與你的認知衝突時，用 web search 查**可信來源**再寫：Cisco 官方文件（cisco.com）、IETF RFC、IEEE 標準、CCNA 200-301 官方考綱（Cisco Learning Network）。避免部落格與論壇當唯一依據。
- 每個靠 web search 補上的事實，在該檔案結尾加 `## 來源` 列出 URL；章節 README 的「事實查核紀錄」註明哪些來自逐字稿、哪些來自外部來源。
- 逐字稿與官方文件衝突時，以官方文件為準，並在審稿紀錄註明差異。


## 英文考試模式（2026-12-01 新增）

- lesson 的 `## Check-in` 題目與選項用**英文**（解析用繁中並附中文大意），讓玩家從第一章就習慣考試措辭。
- challenges 的 `## 任務` 保留繁中劇情，但**驗收條件與提示的關鍵動詞、指令、術語用英文**，並附一行英文版題目（"Task: Configure ..."）。
- 玩家隨時可以說「用英文考試模式」：AI 之後出題、問答全用英文，只有解析回到繁中。這條規則寫在 `AGENTS.md` 的玩家指令表。

## Packet Tracer Lab（2026-12-01 新增）

每章（ch01 回補，ch02 起新增）在 `challenges/` 放至少 1 個 `type: pt-lab` 的挑戰，格式：

- frontmatter：`id`、`type: pt-lab`、`xp: 40`、`topics`。
- `## 目標`：劇情化的一句話。
- `## 拓樸`：ASCII 圖、設備型號（Packet Tracer 內建的 2911 Router、2960 Switch、PC、Server）、線材種類（直通／交叉／Console）、IP 規劃表（hostname、介面、IP/mask、gateway）。
- `## 步驟`：分步驟、不給完整指令（只給目標，如「讓 PC1 能 ping 通 PC2」），標明每步完成後要執行哪個 show／ping 指令驗證。
- `## 驗收條件`：玩家要貼回對話的輸出（例如 `show ip interface brief`、`show running-config | section ospf`、`ping`），以及每個輸出裡必須出現的關鍵行。
- `## 提示`：L1/L2/L3。
- `## AI-ONLY`：標準答案的完整設定與預期輸出、常見錯誤輸出（例如 interface 沒 `no shutdown`、網段打錯、cable 接錯）及對應的診斷方向。

所有 IP 規劃用 `python3 -I`（`ipaddress`）驗算；設定必須在 Packet Tracer 實際可行，使用的指令不得超出 Packet Tracer 支援範圍；不確定某指令 PT 是否支援就換方案。不要提供 `.pkt` 檔（專有格式），玩家照拓樸自己建。
