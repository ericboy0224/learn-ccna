```
╔═ 第 4 章 · 子網道場 ═╗
```

# 第 4 章：子網道場（Subnet Dojo）

## 故事開場

封包城地政局宣布：「城市地址不夠用了。」可是帳本顯示，有人拿一整個 `/24` 只為了接兩台路由器。Rooty 把你帶進道場，只說一句：「先學會怎麼把地皮切小，再來談重新規劃。」叮！Switchy 抱著計算機發抖：「別怕，今天教你魔術數字，連紙都不用拿！」

## 學習目標

學完這章，你能：

1. 在 prefix length（`/n`）與 subnet mask 之間互換，並算出可用主機數（2^h − 2）與子網數（2^x）。
2. 用魔術數字（block size）求任一 IP 的網路位址、廣播位址與可用範圍，包含跨 octet 的 `/9`–`/23`。
3. 判斷兩台主機是否在同一子網，並找出 IP／mask／gateway 設定錯誤。
4. 依需求用 VLSM 由大到小分配位址空間，並說明為什麼大的先放。
5. 在 Cisco router 介面設定 `ip address`（點分十進位 mask）與 static route，並用 `show ip interface brief`、`show ip route` 驗證。
6. 說出 /31（RFC 3021）與 /32 的用途與限制。

## 對應 CCNA 200-301 考綱（v1.1 編號）

- 1.6 Configure and verify IPv4 addressing and subnetting
- 3.1 Interpret the components of a routing table（lesson 05 讀 `show ip route`）
- （前置：1.7 Describe private IPv4 addressing 在 ch02 已教，本章不重複）

> 注意：Cisco 公告 CCNA 200-301 將由 v1.1 改版為 v2.0，條目編號與措辭可能改變，確切內容請以 Cisco Learning Network 公告為準；本章概念不受影響。

## 章節內容

| 類型 | 檔案 |
|---|---|
| Lessons（5） | `01-cidr-and-masks`、`02-magic-number`、`03-cross-octet-same-subnet`、`04-vlsm`、`05-vlsm-lab` |
| Challenges（6） | `01-subnet-speedrun`（calc）、`02-vlsm-planner`（calc）、`03-router-ip-lab`（cli-sim）、`04-mask-mystery`（troubleshoot）、`05-slash24-30-flashcards`（calc）、`06-vlsm-two-router-pt-lab`（pt-lab，40 XP） |
| 測驗與 Boss | `quiz.md`（15 題）、`boss.md`（5 關）、`cheatsheet.md` |

## 來源影片

| Day | 影片 | YouTube ID |
|---|---|---|
| Day 13 | Subnetting (Part 1) | `bQ8sdpGQu8c` |
| Day 14 | Subnetting (Part 2) | `IGhd-0di0Qo` |
| Day 15 | Subnetting (Part 3 - VLSM) | `z-JqCedc9EI` |
| Day 15 Lab | Subnetting (VLSM) | `Rn_E1Qv8--I` |

## 預估時間與前置

- 原影片約 1 小時 29 分；含閱讀、Check-in、挑戰與 Boss，約 6～9 小時（subnetting 需要大量練習）。
- 前置章節：ch02（二進位、Class A/B/C、2^N − 2、private／APIPA、介面設定）、ch03（routing table、static route）。

## 事實查核紀錄

查核方式：本環境無法直接開啟 cisco.com／rfc-editor.org，所有外部事實以 web search 對照；所有計算以 `python3 -I` + `ipaddress` 模組驗算。**外部**＝web search 查得；**計算**＝腳本驗算。逐字稿不在本環境，教材不依賴「影片說」這類無法驗證的說法。

| # | 宣稱 | 結果 |
|---|---|---|
| 1 | 所有 mask／prefix 對照、可用主機數、block size 表（/8–/32） | 通過（**計算**） |
| 2 | lesson 01：4 個 /26 切分、各網路／廣播位址；lesson 02 例題；lesson 03 例 1–5 與 Class B 反推（80／500／250 子網）；同子網比對表 | 通過（**計算**） |
| 3 | lesson 04／05、challenge 02／03、boss 的全部 VLSM 配置（共 10 組需求，含起點、廣播、剩餘空間） | 通過（**計算**）；以演算法重新生成並逐列比對 |
| 4 | challenge 01 的 A（8 題）、B（5 題）、C（6 題）、D（3 題）、E，challenge 05 範例 | 通過（**計算**） |
| 5 | challenge 04 的位址歸屬與故障症狀（`.62` 屬 `.0/26`、`.140` 屬 `.128/26`、`.20/27` 不含 `.62`） | 通過（**計算**） |
| 6 | quiz 15 題與 boss 5 關的答案、干擾選項 | 通過（**計算**）；見 #14 的 1 處修正 |
| 7 | `show ip route` 標題 `is variably subnetted, 8 subnets, 5 masks`（lesson 05）與 `8 subnets, 6 masks`（challenge 03） | 通過；計數以 C／L／S 條目與不同 mask 數核對（含 /32 的 L 路由）。標題格式與 ch03 一致；未能找到官方文件逐字範例，標示「以實機為準」 |
| 8 | RFC 3021：/31 的兩個位址在點對點連線上都是主機位址；directed broadcast 不適用 | 通過（**外部**：RFC 3021） |
| 9 | CIDR：1993 年提出（RFC 1519），後由 RFC 4632（BCP 122）取代 | 通過（**外部**） |
| 10 | Cisco IOS 允許在點對點介面設定 /31 | 以 Cisco Community 二手來源支持；「12.2(2)T」版本號未能在官方文件確認，已不寫入正文 |
| 11 | `ip address` 需點分十進位 mask；`ip route <網路> <mask> <next-hop>` | 通過（IOS 語法；與 ch03 一致） |
| 12 | `Bad mask /N for address ...`（把網路／廣播位址設給介面）、`%Inconsistent address and mask`、`% Invalid input detected` | 前者由 Cisco Community 多篇討論串佐證，非官方文件，確切格式依版本，已標註「以實機為準」；其餘為標準 IOS 訊息 |
| 13 | Class A 第一 octet 範圍 | **修正**：草稿寫 `0–127` 且「約 128 個網路」，與 ch02 的 1–126（127 為 loopback）不一致 → 改為 1–126、126 個網路 |
| 14 | **修正**：boss 4-2 的干擾選項 C 解析寫「192 不是 /28 的邊界」，事實上 `172.16.80.192/28` 是合法網路（只是 mask 太長，漏掉 `.208–.223`）；選項 E（/24 整段）其實也能涵蓋兩個 LAN，使題目有歧義 → 改寫解析，E 換成 next hop 不在直連網段的路由 | 已修 |
| 15 | **修正**：quiz Q6 干擾選項 D（`172.16.63.255`）解析寫「下一個 block 之後」，實為 `172.16.48.0/20` 的廣播位址 | 已修 |
| 16 | **修正**：boss 2-1 解析「C、D 也不是」說法含糊（/19、/20 的子網數也夠，只是主機數不是最大）| 已修 |
| 17 | **修正**：lesson 04「小的先放」反例敘述不精確 → 改為逐段位址（`/30 .0–.3`、`/28 .16`、`/27 .32`、`/26 .64`、`/25 .128`，`.4–.15` 與 `.244–.255` 的碎片量以腳本驗算） | 已修 |
| 18 | **刪除**：「Cisco 路由器設定 /31 會跳出警告」（lesson 01、quiz Q4）無法驗證 | 已刪 |
| 19 | **刪除**：多處「影片建議考試答 /30」「影片提醒…」→ 改成不依賴影片的說法：/30 是傳統答案，題目明說 RFC 3021 才用 /31（lesson 01／04、quiz Q4／Q11、boss 3-1） | 已刪／改 |
| 20 | **刪除**：lesson 05 的 directed broadcast 說法與 `Broadcast address is 255.255.255.255` 細節（本章範圍外且無法驗證）；以及 Packet Tracer 專屬行為（PC 自動帶 classful mask） | 已刪 |
| 21 | **修正**：lesson 01 對 /32「不能設定一般介面」說法無法驗證 → 改為「代表單一位址，用於 loopback／host route」 | 已修 |
| 22 | **刪除**：「IANA 依公司大小發整個 Class」的歸屬說法 → 改為「位址依組織大小整塊配發」 | 已改 |
| 23 | **修正**：challenge 03／04、boss 5、quiz Q13 的 PC 輸出原為模擬器格式（`PC-B> ipconfig`）→ 改為 Windows 命令提示字元格式，並註明 TTL 起始值依 OS 而異 | 已修 |
| 24 | 考綱條目 1.6、1.7 | 標題由搜尋確認（Odom, CCNA 200-301 Official Cert Guide 與 Cisco 考綱 PDF 摘要）；官方頁面無法直接開啟，1.7 措辭在不同版本略有差異，請以 Cisco Learning Network 官方公告為準 |
| 25 | **回補（2026-12-07）**：lesson 01–05 Check-in 改為英文題幹與選項（解析維持繁中並加中文大意）；challenge 01–05 補 `English task:` 行並把驗收條件關鍵字改英文；新增 challenge 06（pt-lab）。全部 Check-in 答案與 pt-lab 的 IP 規劃以 `python3 -I` + `ipaddress` 重新驗算，原答案**皆無錯誤**；改題時補強兩處選項歧義（lesson 02 Q2 明寫「保留最多主機」）。pt-lab 的 `ip route` 語法來自 Cisco 指令參考（**外部**，見 challenge 06 `## 來源`）；2911／2960 的介面名稱與 Router 對 Router 線材未在官方文件逐字查到，標示「以 Packet Tracer 實機為準」 | 通過（**計算**／**外部**） |

**審稿備註**

- 在 #1–#7 的計算中**沒有發現數字錯誤**；錯誤集中在解析文字、與 ch02 的一致性及無法驗證的說法（共 #13–#23，約 11 類、十餘處）。
- 比喻（切大樓、壽司卷、地址層級、行李箱、門牌）都已加註「比喻在此為止」。
- 本章 static route 內容只用到 ch03 已教的語法；不涉及 OSPF／EIGRP、VLAN、ACL。
- 未能驗證的項目：IOS 各版本 `Bad mask` 訊息的逐字格式、「12.2(2)T」支援版本；兩者皆已降級為「以實機／官方文件為準」。

## 來源

- RFC 3021 — https://www.rfc-editor.org/rfc/rfc3021
- RFC 4632（BCP 122）— https://www.rfc-editor.org/rfc/rfc4632 ；RFC 1519 — https://www.rfc-editor.org/rfc/rfc1519
- Cisco IOS Configuring IPv4 Addresses — https://www.cisco.com/en/US/docs/ios-xml/ios/ipaddr_ipv4/configuration/15-1s/config-ipv4-addr.html
- Cisco Community（/31、Bad mask，二手來源）— https://community.cisco.com/t5/switching/when-and-why-we-use-31-subnet/m-p/1642783 、https://community.cisco.com/t5/switching/bad-mask/m-p/1972424
