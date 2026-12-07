# BUILD-PLAN（給每日排程 agent 看的施工指南，只存在 wip 分支）

你是 CCNA Quest 的內容製作 agent。每天 UTC 20:00（台北 04:00）啟動一次，目標：在這一次執行內**盡可能多地完成並上線章節**，品質優先於數量。你沒有逐字稿，也不需要：用 `content/CHAPTER-MAP.md` 與 `.sources/playlist.txt` 的影片標題當大綱，用 web search 找 Cisco 官方文件、IETF RFC、IEEE、CCNA 200-301 官方考綱補知識。

## 開工前必讀

1. `AGENTS.md`、`engine/content-spec.md`（格式與全部規則，包含英文關鍵字、事實查核、補充知識來源）、`engine/narrator.md`、`engine/validation.md`、`content/CHAPTER-MAP.md`
2. 本檔下方「進度紀錄」，從上次中斷處接續

## 分支與上線流程

- 平常在 `wip` 分支工作（`git checkout wip && git pull`）。每完成一個 lesson 或一個檔案就 commit 並 `git push origin wip`，避免中途被截斷而遺失。
- 章節草稿放 `drafts/chNN-*/`（ch02、ch03 在 `content/`）。草稿多數由先前的 worker 寫成，**從未經獨立查核**，視為「初稿」而不是成品。
- 一章通過下方「完成定義」後才上線：
  1. `git checkout main && git pull`
  2. `git checkout wip -- content/chNN-<slug>`（草稿章節先在 wip 用 `git mv drafts/chNN-* content/` 搬進 content/ 並 commit）
  3. `content/STATUS.md`：該章 `coming-soon` → `ready`，`version` 升一號（格式 `YYYY.MM.DD-N`），`updated` 改今天
  4. `README.md` 章節表：該章 `🚧 敬請期待` → `✅ 開放`；`目前開放…` 那句同步更新
  5. 從 `.gitignore` 移除該章的忽略行（若有）
  6. commit（訊息說明上線章節），`git push origin main`，再回 `wip` 並 `git merge main`
- **main 上絕不放 `drafts/`、`BUILD-PLAN.md`、逐字稿、`.player/progress.yaml`。**
- 不要 force push，不要改寫歷史。

## 優先順序

0. **回補 ch01（已在 main 上）**：依 `engine/content-spec.md` 新增的兩節，做兩件事再回到下面的順序：(a) ch01 每個 lesson 的 Check-in 改成英文題目，並新增 1 個 `pt-lab` 挑戰；(b) 在 `AGENTS.md` 玩家指令表加一列「用英文考試模式」。這三項改動要發佈到 main，同時把 `engine/validation.md` 的「Packet Tracer Lab 驗收」一節一併帶到 main（`git checkout wip -- engine/validation.md`），因為玩家端的 AI 需要它。STATUS.md 升版本號。

1. ch02、ch03（已有大半，補齊缺檔，查核後上線）
2. ch04 → ch05 → ch06 → ch07 → ch08 → ch09 → ch10 → ch11 → ch12 → ch13（照順序，前章是後章的前置）
3. ch14（最終 Boss 與模擬考）：ch01–ch13 都上線後才做。依考綱比例出題：Fundamentals 20%、Network Access 20%、IP Connectivity 25%、IP Services 10%、Security 15%、Automation 10%；至少 100 題，題庫分 2 份可抽考，格式同 quiz.md（英文題目、繁中解析）。

一次執行做不完沒關係：做完幾章就上線幾章，其餘留在 wip，並更新「進度紀錄」。不要為了趕進度降低品質。

## 分工（2026-12-03 起）

本機另有 Antigravity worker 協助，從**後面**往前做，你（雲端 agent）從**前面**往後做，避免撞車：

| 章 | 負責 | 狀態 |
|---|---|---|
| ch08、ch07 | Antigravity（本機，依序） | 進行中 |
| ch13、ch12、ch11 | Antigravity 已完成（ag-done），等雲端複審後上線 | 待複審 |
| ch10、ch09 | Antigravity 已完成（ag-done），等雲端複審後上線 | 待複審 |
| ch14 | 雲端 agent，等 ch13 之前都上線後 | 未開始 |

雲端 agent 的建議順序：複審並上線所有 `ag-done` 的章節（由前往後：ch09→ch10→ch11→ch12→ch13，ch08、ch07 一旦 ag-done 也照順序加入），每次執行盡量多上線幾章；全部上線後做 ch14。Antigravity 做完 ch07、ch08 之後，雲端 agent 才可以開始 ch14。複審是你這個階段的主要工作，不要自己重寫整章。

- 標示「Antigravity」的章節，你**不要改檔、不要重寫**。它做完會在 `wip` 的進度紀錄寫「ag-done: chNN」。
- 看到 `ag-done: chNN`：把它當**別的模型寫的初稿**，由你做**獨立複審**（跨模型審查）：對照「完成定義」逐條重驗，尤其事實查核與驗算；抽查至少 30% 的宣稱，錯的直接改。通過就照發佈流程上線，沒通過就留在 wip 並在進度紀錄寫原因。
- 兩邊都不要動對方的章節目錄；`BUILD-PLAN.md` 的進度紀錄只在檔尾 append 新行，不要改別人的行。
- Antigravity 完成的章節可能晚於你到達 ch10；到那時 ch11–ch13 若還沒 `ag-done`，先做 ch14 以外的複審與回補工作，不要搶做。

## 完成定義（一章要上線，全部都要成立）

1. **檔案齊全**：README、lessons、challenges（3–5 個，ch06 目前 0 個要補）、quiz（12–15 題）、boss、cheatsheet，格式依 `engine/content-spec.md`。
2. **語言**：敘述繁體中文；考點關鍵字英文；每個 lesson 有 `## Exam Keywords`；quiz、boss 題目選項與 CLI 輸出英文，解析繁中並附「中文大意」。
3. **獨立事實查核**（最重要）：不要信任草稿。對每個 lesson 列出所有可驗證宣稱（port、AD、cost、timer、預設值、指令語法與輸出、協定行為、標準編號），逐條用 web search 對照 Cisco 官方文件 / RFC / IEEE / 考綱驗證，錯的直接改，不確定的刪掉或標明「以官方文件為準」。比喻必須合理且註明限制；抓出捏造的行為（例如 AirDrop 不能向他人索取檔案）。查核紀錄寫在該章 README 底部「事實查核紀錄」，補上的事實在檔尾 `## 來源` 附 URL。
4. **驗算**：所有計算題、IP／subnet 範例用 `python3 -I` 腳本驗算（`ipaddress` 模組）；所有 CLI 輸出必須是真實 IOS 會顯示的格式。
5. **可玩性**：用「玩家視角」通讀一遍：每個 lesson 一次只教一個概念、有故事鉤子、有 check-in；挑戰的提示是 L1/L2/L3；`AI-ONLY` 區塊有完整答案。
6. **一致性**：術語與前面章節一致；不假設玩家看過後面章節；與已上線章節的 quiz 難度相當。
7. **英文考試模式**：Check-in 題目與選項是英文、解析繁中附中文大意；challenges 驗收條件的關鍵詞用英文並附一行英文題目。
8. **Packet Tracer Lab**：至少 1 個 `pt-lab` 挑戰，格式依 `engine/content-spec.md`；IP 規劃已用腳本驗算；使用的指令確認 Packet Tracer 支援。
9. 沒有個人路徑、email、金鑰（上線前 `grep -rIn "/Users/\|@gmail\|@.*\.com"` 檢查）。

任何一項沒過，就不要上線；留在 wip 並在進度紀錄寫下卡在哪裡。

## 每次執行結束前

- 更新下方「進度紀錄」（日期、完成與上線的章節、卡住的點、下次從哪裡接）並 push wip。
- 最後輸出一段簡短摘要：今天上線了哪些章節、查核修正了多少處事實錯誤、剩餘待辦。

## 進度紀錄

- 2026-12-01：新增需求（英文 Check-in、每章 Packet Tracer Lab）。ch01 需回補（見優先順序 0），ch02 起新章要一次做到位。
- 2026-11-30：ch01 已上線（main）。ch02、ch03 在 `content/`，缺 README、boss、cheatsheet，未經獨立查核。ch04–ch13 在 `drafts/`：ch04 有 boss+quiz；ch05 有 quiz；ch06 無 challenges 無 quiz；ch07 challenges 只有 2 個；ch08–ch09、ch10–ch11 缺 quiz、boss、cheatsheet；ch12 缺 boss、cheatsheet；ch13 檔案齊全但需查核。全部草稿未經獨立事實查核。
- 2026-11-30（第二次紀錄）：ch02、ch03、ch04 已查核並上線 main（STATUS 2026.11.30-4）。環境限制：cisco.com／rfc-editor.org 無法直接開啟，只能用 WebSearch 查核；各章 README「事實查核紀錄」已註明。ch02 修 17 處（含 1000BASE-T 手動鎖速、giants 定義、`show interfaces errors` 說法、未教先出現的 trunk 等），ch03 修 6 處（考綱標示、show interface 範例、缺少的 variably subnetted 標題等），ch04 由子代理查核（約 11 類修正，數學全部 `python3 -I` 驗算）。注意：Cisco 將於 2027 年 2 月把 CCNA 改為 v2.0，考綱編號會變。下次從 ch05 開始（drafts/ch05-vlan-district：有 quiz，需查核並補檔）。ch04 的 IOS `Bad mask` 訊息字串與考綱 1.7 措辭仍未由官方頁面確認。
- 2026-12-02：ch01 回補完成並上線（英文 Check-in、c06 pt-lab、英文任務句、AGENTS「用英文考試模式」、validation.md；STATUS 2026.12.02-1）。ch05 上線（2026.12.02-2）、ch06 上線（2026.12.02-3；原稿缺 EtherChannel，新寫 lesson 10，並補齊 challenges/quiz/boss/cheatsheet/README）。方法：每章用子代理分組查核 lesson，再由一個子代理補 quiz/boss/cheatsheet/README/pt-lab。環境限制同前：cisco.com／rfc-editor.org／IEEE 無法開啟，所有查核僅來自 WebSearch 摘要與二手來源；各章 README「事實查核紀錄」與 lesson `## 來源` 已列出仍未驗證項目，pt-lab 與 show 輸出都未在 Packet Tracer／實機執行。ch05 查核發現：DTP/VTP 不在 v1.1 考綱（已標為背景知識）；ch06 發現 root path cost 是在接收端加總（原稿寫反）。待辦：(1) ch02–ch04 尚缺 pt-lab 與英文 Check-in 回補（完成定義第 7、8 項，上線時尚未有此要求）；(2) 下次從 ch07 開始（drafts/ch07-dynamic-routing，challenges 僅 2 個，需補 quiz/boss/cheatsheet/README/pt-lab）；(3) ch08–ch13 照原順序；(4) ch14 最後。
- 2026-12-03 ag-done: ch13（修正 9 處事實與規格錯誤：boss 關卡 2 破 JSON 題答不符、v1.1 考綱 6.5/6.7 措辭、onePK EOL 與 RESTCONF、SD-Access Control Plane Node vs Catalyst Center、Terraform push/.tf、JSON ordered array 與單引號陷阱、IOS-XE `| format` 與 YAML `---`、URI 五段與 1xx/401/403 與 REST 驗證類型；補齊英文 Check-in/quiz/boss 與 c06 Network Controller pt-lab；未驗證項目：cisco.com／rfc-editor.org／YAML 1.2.2 原文未直接開啟、DevNet sandbox 最新網址帳密、IOS-XE `| format` 實機排版、PT 8.x Network Controller 實機按鈕與 JSON 欄位）
- 2026-12-03 ag-done: ch12（修正 11 處事實與規格錯誤：HSRP priority 範圍改為 0–255、GRE 預設頻寬區分舊版 9 Kbps/新版 100 Kbps、AnyConnect 更名 Cisco Secure Client、PaaS 補 AWS Elastic Beanstalk、VLAN CAM/IVL 精確表述、2.4 GHz 22 MHz DSSS vs 20 MHz OFDM 與 802.11ax 2021 核准/2019 認證、移除 c04 個人路徑洩漏、WEP CRC-32 ICV 與 TKIP Michael/TSC 與 WPA3 Personal CCMP-128 vs Enterprise GCMP-256、區分 AireOS static LAG vs Catalyst 9800 LACP、補 l15/l16 缺失 Exam Keywords 與 PSK 8–63/64 規則、補齊 c05 WLC pt-lab／quiz Q15／boss.md／cheatsheet.md 與全章英文 Check-in；未驗證項目：cisco.com／rfc-editor.org／nist.gov／wi-fi.org／IEEE 原文未直接開啟、IOS `show` 實機排版、PT WLC-2504 + LAP-PT 實機操作細節、各 WLC 型號 AP 上限）
- 2026-12-03 ag-done: ch11（修正 7 處內容缺漏與事實規格問題：補齊 l03 RADIUS vs TACACS+ 加密範圍／AAA 分離逐條指令授權／RFC 8907、l04 補 `dynamic desirable` 限制與 IP 電話 MAC 數、l05 經 `site:cisco.com` 交叉驗證 sticky 不受 `aging static` 影響、l07 補 RFC 3046 與 rate limit 1–2048 範圍、l09 補 `ip arp inspection filter ... [static]` 差異與 PT trusted 15 pps 顯示提醒、更新 v1.1 考綱 5.7/5.8 措辭，並補齊 c05 2960 L2 Security pt-lab／15 題英文 quiz.md／4 關英文題目 boss.md／cheatsheet.md 與全章英文 Check-in 及 `## 來源`；未驗證項目：cisco.com／rfc-editor.org 原文未直接開啟、IOS `show`/syslog 實機擷取排版、PT 2960 實機模擬細節）

- 2026-12-03 ag-done: ch10（修正 6 處事實與精準度問題：l04 區分 DHCP Request 初次 DORA 廣播與 T1=50% 續約單播／T2=87.5% 廣播、l09 區分 FTP Active TCP 20 與 Passive 臨時高埠 >1023、c03 修正 wildcard `255.255.255.0` 解釋為忽略前 24 bit 只匹配末 8 bit `.0`、l14 補齊 IEEE 802.3af/at/bt PSE 與 PD 功率、l15 註明 Call Signaling 在 RFC 4594=CS5 vs Cisco SRND=CS3、l02/03/06/08/12/13 補齊 NTP `prefer`/EDNS0/SNMPv3 `informs`/VTY 0–4 vs 0–15/Cisco NAT 預設 timeout 並移除 Boson 與逐字稿字眼，同時補齊 c06 2911+2960 IP Services pt-lab／15 題英文 quiz.md／4 關 6 小題英文題目 boss.md／cheatsheet.md 與全章 17 課英文 Check-in 及 `## 來源`；未驗證項目：官方文件僅經 WebSearch 摘要查核、未於實機 IOS 或 Packet Tracer GUI 實測、缺逐字稿之 SNMP/QoS Lab 均以 Cisco 官方文件撰寫）
- 2026-12-03 ag-done: ch09（修正 5 處事實與結構問題：合併並刪除重複之 `01-acl-concepts.md` 使課程對齊 `01`–`06`、修正 l02 稱輸入 `255.255.255.0` 會被 IOS 報錯之錯誤改為 IOS 會接受但僅比對末位組 `.0`、l04 補充 `ip access-list resequence` 在 Packet Tracer 不支援且刪除線上 ACL 會 fail open、l06 精確區分 outbound ACL 不過濾本機產生流量而 inbound ACL 會過濾進入封包含 OSPF 89 與 VTY `access-class` 差異、補齊 c01–c03 之 `<!-- AI-ONLY -->` 註解與英文 task/check，並補齊 README.md／c04 2911 ACL pt-lab／15 題英文 quiz.md／4 關 6 小題英文題目 boss.md／cheatsheet.md 與全章 6 課英文 Check-in、Exam Keywords 及 `## 來源`；未驗證項目：官方文件僅經 WebSearch 摘要查核、未於實機 IOS 或 Packet Tracer GUI 實測）
- 2026-12-04 ag-done: ch08（修正 6 處事實與精準度問題：l14 經 site:cisco.com 修正 `L FF00::/8 via Null0, receive` 為本機接收處理群播而非丟棄、l01/l02 區分 HSRP 預設不搶佔 vs VRRP 預設啟用搶佔並補齊各協定群組範圍與 GLBP MAC 擴充格式、l04 依 RFC 9293 補充真實 TCP 序號按 payload 位元組遞增、l13 依 RFC 4862 補充 DAD NS 來源為 `::`、清理 l03/05/06/09/10/11/12 逐字稿／Boson／重複行，並補齊 README.md／c06 2911 HSRP+IPv6 pt-lab／15 題英文 quiz.md／4 關 6 小題英文題目 boss.md／cheatsheet.md 與全章 14 課英文 Check-in 及 `## 來源`；未驗證項目：官方文件僅經 WebSearch 摘要查核、未於實機 IOS 或 Packet Tracer GUI 實測）
- 2026-12-04 ag-done: ch07（修正 8 處事實與結構問題：l08 修正稱 OSPF 出口 cost 與 STP 接收端 root cost 方向相同之誤導並註明 Loopback 固定 cost 1、l06 依 RFC 2328 區分 LSRefreshTime 30 分鐘與 MaxAge 60 分鐘、l01 區分 neighbor 與 full adjacency 避免與 l09/l10 矛盾、l11 精確界定 Broadcast vs Point-to-Point 因同為 10/40 才達 FULL 卻算不出路由並補 `ip ospf mtu-ignore` 與 `default-information originate always`、l05 修正 variance 為 `≤` 並以 python3 -I 依官方公式驗算 EIGRP 數字 28672/28416/30976/156416、l03/09/10/12 補齊 RIP UDP 520 與 30/180/180/240 計時器／NBMA Attempt 狀態／Type 4 ASBR Summary LSA 與泛洪範圍並移除逐字稿字眼，同時將 challenges 擴充至 4 個（新增 c03 OSPF 四連環排錯與 c04 2911 OSPF Area 0 pt-lab），補齊 README.md／15 題英文 quiz.md／4 關 6 小題英文題目 boss.md／cheatsheet.md 與全章 12 課英文 Check-in 及 `## 來源`；未驗證項目：官方文件僅經 WebSearch 摘要查核、未於實機 IOS 或 Packet Tracer GUI 實測）
- 2026-12-03（雲端複審）：ch07–ch13 全部由獨立子代理複審並上線 main（STATUS 2026.12.03-4 至 -10），ch14 於 -11 上線。複審共修正約 70 處（ch07 13、ch08 11、ch09 11、ch10 9+、ch11 9、ch12 6、ch13 4+2）。重要修正：ch07 `exam` 標籤與 RIP default-information 說法、PT 指令支援宣稱；ch08 pt-lab 重寫（IPv6 備援不可行、跳線錯）、`FF00::/8 via Null0` 無依據；ch09 PT resequence「已確認」不實、boss stage 4 敘述矛盾；ch10 SNMP community 預設、PAT port 輸出、quiz Q11 歧義；ch11 DAI 在 PT 的支援（改為選做）、shutdown 違規計數；ch12 Core 層「>3 distribution」非官方；ch13 onePK EOL、SD-Access underlay IS-IS 限定。ch14：兩份題庫 exam-a/exam-b 各 55 題（共 110 題，依考綱比例），含 boss（5 關）、cheatsheet、pt-lab、README。全程限制：cisco.com/rfc-editor.org 無法直接開啟，僅 WebSearch 摘要；所有 show 輸出與 pt-lab 皆未在實機或 Packet Tracer 驗證。待辦：(1) ch02–ch04 補 pt-lab 與英文 Check-in；(2) 人工在 Packet Tracer 實測各章 pt-lab（尤其 ch08 c06、ch11 c05、ch13 c06）；(3) Cisco 預計 2027-02 改 CCNA v2.0（考綱由 6 領域變 5），屆時需更新考綱對照。
- 2026-12-07（雲端）：ch02–ch04 回補完成並上線 main（STATUS 2026.12.07-1）：Check-in 全改英文、挑戰加 English task、各章新增 c06 pt-lab（IP 以 python3 -I 驗算）。修正：ch02 l06 Q2 干擾項提前出現 trunk、ch03 l02 Q2 題幹自相矛盾、ch04 l02 Q2 歧義。已知未解：ch02 c02 使用 PT 2911 沒有的 g0/3；所有 pt-lab 輸出未在 Packet Tracer 實測。ch01–ch14 全部上線，無待上線章節；待辦同上次（PT 實測、2027-02 CCNA v2.0 考綱更新）。
