# 第 9 章 · ACL 關卡（Access Control Lists）

```
╔═ 第 9 章 · ACL 關卡 ═╗
   Wildcard Mask · Standard ACL · Extended ACL · 序號熱修 · VTY access-class
```

## 故事開場

叮！封包城的路由全部打通了，但太暢通反而出了事：不該碰伺服器的網段四處串門子、可疑掃描封包在城裡亂竄。Rooty 把你帶到城門口：「路由器預設是『有路就送』，不管來者是誰。想讓它挑人放行、精準攔截，得請城門守衛——**ACL（Access Control List）**。」

Switchy 舉手：「叮！我來幫你把 0 和 1 的暗號（wildcard mask）練到閉著眼睛都能算！」

## 學習目標

學完這一章，你能夠：

1. 掌握 ACL 四大核心規則：先建再套、由上而下（top-down first match）、結尾隱含拒絕（implicit deny）、每介面每方向最多一份 IPv4 ACL，以及介面 outbound ACL 不過濾本機路由器產生流量的特性。
2. 熟練換算 **Wildcard Mask**（包含 `host`、`any`、連續區塊、非對齊起點歸零與非連續奇偶匹配）。
3. 設定並驗證 **Standard ACL**（編號 `1–99` / `1300–1999` 與命名）並套用於**靠近目的地**的位置。
4. 使用 named 子模式依**序號**插入或單刪既有編號 ACL（避免在 global 模式誤刪整份 ACL），並理解 `ip access-list resequence` 的用途與 Packet Tracer 限制。
5. 設定並驗證 **Extended ACL**（編號 `100–199` / `2000–2699` 與命名，含協定、來源/目的 IP、來源/目的 port、`established`、`log`），並套用於**靠近來源**的位置。
6. 使用 `access-class` 保護 VTY 遠端管理線路，並透過 `show access-lists` 與 `show ip interface` 診斷 ACL 故障（包含 inbound ACL 誤擋 OSPF 鄰居）。

## 對應 CCNA 200-301 v1.1 考綱（5.0 Security Fundamentals）

> **考綱版本說明**：本章對齊現行 **CCNA 200-301 v1.1** 編號（5.6）；Cisco 已公告 CCNA 200-301 **v2.0** 預計於 **2027 年 2 月**上線，考試前請至 Cisco 官方確認最新考綱變動。

| 考綱 | 內容 | 對應 lesson |
|---|---|---|
| 5.6 | Configure and verify access control lists | 01–06 |

## 內容地圖

| 類型 | 檔案 |
|---|---|
| 教學 | `lessons/01-what-is-acl.md`、`02-wildcard-mask.md`、`03-standard-acl.md`、`04-editing-acl.md`、`05-extended-acl-syntax.md`、`06-extended-placement-troubleshoot.md`（每課含英文 Check-in、Exam Keywords、官方來源） |
| 挑戰 | `challenges/01-wildcard-calc`（calc）、`02-standard-acl-lab`（cli-sim）、`03-extended-acl-lab`（cli-sim）、`04-packet-tracer-acl-lab`（**pt-lab**，40 XP） |
| 測驗 | `quiz.md`（15 題，全英文題幹選項＋繁中解析與中文大意） |
| Boss | `boss.md`（4 關 6 小題連續情境） |
| 速查 | `cheatsheet.md` |

## 預估時間

- 只看教材（6 課 + 測驗）：約 2.5–3.5 小時
- 加上四個挑戰（含 Packet Tracer 實作）與 Boss：約 5–6.5 小時

## 前置章節

- **ch03 路由十字路口**：靜態路由與 OSPF 基礎（驗證 ACL 前必先確保底層路由可達）。
- **ch04 子網道場**：二進位與子網路遮罩換算（Wildcard Mask 的直接基礎）。

## 事實查核紀錄

**獨立查核日期**：2026-12-03（以 WebSearch 對照 Cisco 官方文件、IANA 協定號碼表與 CCNA 200-301 v1.1 考綱，並以 `python3 -I` 腳本驗算所有 wildcard mask、不對齊起點、非連續奇偶比對與拓樸 IP 規劃）。

### 查核發現並修正之事實錯誤與缺漏（共 5 處實質修正）

| # | 位置 | 原草稿問題 | 修正後內容與依據 |
|---|---|---|---|
| 1 | `lessons/01-acl-concepts.md` 與 `01-what-is-acl.md` | 目錄內同時存在兩份 `id: ch09-l01` 的重複課程檔，且 `01-what-is-acl.md` 遺漏「本機路由器產生流量不受 outbound ACL 影響」規則 | 將該規則合併進 `01-what-is-acl.md`，移除重複的 `01-acl-concepts.md`，使課程編號乾淨對齊 `01`–`06` |
| 2 | `lessons/02-wildcard-mask.md` | 開場故事稱輸入 `access-list 1 deny 192.168.1.0 255.255.255.0`「IOS 會罵你」，與同課後半部及真實 Cisco IOS 行為自相矛盾 | 修正為 Cisco IOS **不會報錯**，而是接受 `255.255.255.0` 作為非連續 wildcard（忽略前 24 bit、僅強制末位組為 `.0`），導致規則完全比對錯對象 |
| 3 | `lessons/04-editing-acl.md` | 未說明 `ip access-list resequence` 在 Packet Tracer 的支援限制，且對「介面套用已刪除／不存在 ACL」的資安後果描述過於模糊 | 註明真實 IOS/IOS-XE 支援 `ip access-list resequence`，但 **Packet Tracer 不支援**（回 `% Invalid input detected`）；同時補充介面引用不存在 ACL 時 Cisco IOS 會 **fail open（不過濾、全數放行）** |
| 4 | `lessons/06-extended-placement-troubleshoot.md` | 簡稱「ACL 不過濾路由器自己發出的封包」，未區分 inbound 與 outbound，易讓新手誤以為 inbound ACL 不會影響 OSPF | 精確修正為：介面 **outbound** ACL 不過濾本機路由器產生的流量，但 **inbound** ACL 會過濾進入該介面、目的地為路由器本身的封包（故漏放 OSPF 協定 89 會斷鄰居）；同時補充 VTY `0 4` vs `0 15` 及 `access-class` 支援 Standard／Extended ACL 差異 |
| 5 | `lessons/01`–`06` 與 `challenges/01`–`03` | `l02`–`l06` 缺少 `## Exam Keywords`、`## 來源` 與 `比喻在此為止`，全 6 課 Check-in 為中文；`c01`–`c03` 缺少 `<!-- AI-ONLY -->` 註解標籤與英文任務／驗收句；整章缺 `README.md`、`pt-lab`、`quiz.md`、`boss.md`、`cheatsheet.md` | 全數依 `engine/content-spec.md` 補齊並清除 `逐字稿` 字樣 |

### 核心查核通過項目（官方文件／標準對照）

| # | 主題 | 驗證結果與依據 |
|---|---|---|
| 1 | Standard（`1–99`、`1300–1999`）與 Extended（`100–199`、`2000–2699`）編號範圍、隱含拒絕 `deny any`、由上而下首次比對、每介面每方向僅一份 IPv4 ACL | 相符（Cisco Support — Configuring IP Access Lists） |
| 2 | `ip access-list resequence <acl> <start> <increment>` 語法與子模式序號編輯 numbered ACL | 相符（Cisco IOS XE Security Configuration Guide） |
| 3 | Extended ACL `established` 關鍵字比對 TCP **ACK 或 RST** 旗標、`access-class` 適用於 VTY 線路（非 `ip access-group`） | 相符（Cisco IOS Security Docs） |
| 4 | IP 協定號碼：ICMP = 1、TCP = 6、UDP = 17、EIGRP = 88、OSPF = 89 | 相符（IANA Protocol Numbers） |
| 5 | Packet Tracer 2911 支援範圍：`ip access-list standard/extended`、`ip access-group`、`access-class`、子模式序號插刪支援；`ip access-list resequence` 不支援 | 經 WebSearch 確認 |

### 未能直接驗證之項目（誠實註記）

- **官方網頁原文抓取限制**：本環境僅能透過 WebSearch 摘要查核 Cisco 官方文件與 IANA 規範，無法直接以瀏覽器開啟逐行核對全部 IOS 版本細節。
- **未於實機 IOS 或 Packet Tracer GUI 實際執行**：所有 `show access-lists`、`show ip interface` 輸出與 `challenges/04` Packet Tracer Lab 皆依 Cisco IOS 15.x / Packet Tracer 2911 已知規格設計，未在真實路由器或 Packet Tracer 視窗現場執行驗證（計數器數值與部分錯誤提示為教學模擬）。
- **所有數值驗算**：本章全部 wildcard mask 換算（`/13`、`/18`、`/19`、`/21`、`/22`、`/25`、`/26`、`/27`）、不對齊起點（`10.10.5.0 0.0.3.255` → `.4.0–.7.255`）、非連續奇偶比對（`0.0.0.254`）與拓樸 IP 規劃均已透過 `python3 -I` 腳本驗證無誤。
