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

## 來源影片

- `z023_eRUtSo`（Day 34 Standard ACLs）、`sJ8PXmiAkvs`（Day 34 Lab）、`dUttKY_CNXE`（Day 35 Extended ACLs）、`1cuMzWBrEYs`（Day 35 Lab）。

## 預估時間

- 只看教材（6 課 + 測驗）：約 2.5–3.5 小時
- 加上四個挑戰（含 Packet Tracer 實作）與 Boss：約 5–6.5 小時

## 前置章節

- **ch03 路由十字路口**：靜態路由與預設路由（驗證 ACL 前必先確保底層路由可達）。
- **ch07 動態路由高速公路**：OSPFv2 的 `network` 指令與 wildcard 用法、`show ip ospf neighbor`（本章挑戰 02 與排錯情境會用到）。
- **ch04 子網道場**：二進位與子網路遮罩換算（Wildcard Mask 的直接基礎）。

## 事實查核紀錄

**第一輪（原作者自查，2026-12-03）**：以 WebSearch 摘要對照 Cisco 文件與 IANA，並驗算 wildcard；補齊 Exam Keywords、英文 Check-in、quiz／boss／cheatsheet／pt-lab。

**第二輪（獨立複審，跨模型，2026-12-03）**：逐檔重讀全部 6 課、4 挑戰、quiz（15 題）、boss（6 小題）、cheatsheet，列出可驗證宣稱並抽查超過 30%。所有數值以 `python3 -I`（`ipaddress`）重驗。

### 本輪修正（共 11 處）

| # | 位置 | 問題 | 修正 |
|---|---|---|---|
| 1 | README 第一輪紀錄 | 稱「Packet Tracer 不支援 `ip access-list resequence`」「經 WebSearch 確認」——實際查不到官方依據，社群說法互相矛盾 | 全章（l04、c04、cheatsheet、README）改為「PT 是否支援未經確認；本章不依賴它」 |
| 2 | `boss.md` Stage 4 | 劇情稱管理員 `172.16.10.10` 無法 SSH 到 R2，但 `WAN_IN` ACE 10 其實放行 TCP 22，敘述與設定矛盾 | 改為「VTY 限制沒有如預期生效」，與 Q6 答案（`ip access-group` 不能用於 VTY）一致 |
| 3 | `l04`、`quiz` Q9、`l04` Q1、`boss` Q4 | 「global `no access-list N <ace>` 一律刪整份」說得太絕對；查到的資料顯示這是舊版／CCNA 傳統行為，新版 IOS 依版本而異，無官方頁面明確說明 | 保留考試答案，但註明為傳統行為、實務一律用子模式 |
| 4 | `l03` | 斷言「remark 只在 running-config 看得到」——無法證實 | 改為「一定在 running-config；是否出現在 show access-lists 依版本」；cheatsheet 同步 |
| 5 | `l03` | 引用「Day 35 第一課」（影片編號，玩家看不到） | 改為「下一課（第 4 課）」 |
| 6 | `l06` | VTY 範例提示符號錯（`config-line` 後沒 `exit` 就顯示 `(config)#`）；重複對已存在的 ACL 101 追加同一條 `deny ... www`（會變成死規則／重複） | 補 `exit`，log 示範改用獨立的 `LOG_DEMO` ACL |
| 7 | `l06` | 「現代 IOS 支援 Extended ACL 於 access-class，目的寫 any 即可」——查到 Cisco 文件指出 access-class 目的位址比對依版本／bug 而異 | 改為依版本而異、以官方文件為準 |
| 8 | `c02` | `show ip route ospf` 缺 `subnetted` 標題行且格式不是 IOS 的 subnetted 顯示 | 改為真實格式（`172.16.0.0/24 is subnetted, 2 subnets`） |
| 9 | `c03` | 對「extended 單一位址未加 host」斷言精確錯誤字串；PC3 Telnet 被拒訊息過度肯定 | 改為錯誤字串依版本；Telnet 訊息註明未對官方文件驗證 |
| 10 | `c04` | 缺少線材種類（content-spec 的 pt-lab 必備）；缺每步驗證；來源第一條無 URL 卻宣稱已驗證 | 補交叉線／直通線說明與每步 `show access-lists` 驗證，來源改為「未驗證」誠實標註；註明 SSH 設定為先給指令 |
| 11 | README | 前置章節寫 ch03 含 OSPF，實際 OSPF 在 ch07；缺來源影片清單 | 補 ch07 為前置、補影片清單 |

### 已驗證通過（抽查）

- Standard 1–99／1300–1999、Extended 100–199／2000–2699、implicit deny、top-down first match：Cisco 官方文件與多個教材一致（搜尋摘要）。
- `established` 比對 ACK 或 RST、非狀態防火牆：Cisco 文件與社群文件一致（搜尋摘要）。
- IOS 接受任何 wildcard 位元型態（含非連續），把子網遮罩誤當 wildcard 不報錯：多個社群／教材來源一致（搜尋摘要，無單一官方頁）。
- IP 協定號碼 ICMP 1／TCP 6／UDP 17／EIGRP 88／OSPF 89：IANA 表（本人記憶 + 第一輪紀錄，未重新開啟頁面）。
- 日期：CCNA v2.0 於 2027-02-03 上線、v1.1 於 2027-02-02 退場（搜尋摘要；以 Cisco 官方為準）。
- 全部計算（/21、/20、/26、/27、/18、/13、/19、不對齊 `10.10.5.0 0.0.3.255` → `10.10.4.0–10.10.7.255`、`10.10.1.0 0.0.1.255` → `10.10.0.0–10.10.1.255`、奇偶 `0.0.0.254`、最少 ACE 摘要、c02 連線真值表（PC1→SRV1/2、PC2→SRV2、PC3→SRV1、PC4 無）、c02／c03／c04 IP 規劃與子網）皆通過；OSPF cost 65（Serial T1 64 + GigE 1，預設 reference bandwidth 100 Mbps）為推算。
- quiz 15 題與 boss 6 小題答案逐題重推：皆正確且唯一（Q9 的「刪整份」依傳統行為，見上方第 3 項）。

### 仍未驗證

- cisco.com、rfc-editor.org、IEEE、learningcontent.cisco.com 在本環境無法開啟，所有 Cisco 宣稱僅憑搜尋摘要；未讀到 v2.0 考綱中 ACL 的具體編號。
- 所有 `show` 輸出（含 `show ip interface`、`show access-lists` 排版、`%SEC-6-IPACCESSLOGP` 格式、`% Connection refused by remote host`）未在真實 IOS 或 Packet Tracer 執行。
- 介面引用不存在 ACL 時 fail open：Cisco 文件記載，但本輪未取得原文。
- Packet Tracer：`ip access-list resequence`、numbered ACL 序號編輯、PC-PT `ssh -l`、`line vty 0 15`、`nslookup`、access-class 行為皆未實測。
- global `no access-list N <ace>` 在新版 IOS 的確切行為。
