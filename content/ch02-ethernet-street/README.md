```
╔═ 第 2 章 · 乙太街 ═╗
```

# 第 2 章：乙太街（Ethernet Street）

## 故事開場

網路接上了，但乙太街的郵局亂成一團：兩台電腦互相 ping 不到。Rooty 把一疊「信封」拍在你桌上：「先搞懂信封長什麼樣、郵差怎麼記住誰住哪，再來談地址、介面、封包貨運單。」叮！Switchy 舉手：「我負責冷笑話，你負責找出那條打結的線！」

## 學習目標

學完這章，你能：

1. 說出 Ethernet frame 每個欄位的大小與用途，並從 MAC 位址找出 OUI。
2. 描述交換器的 learning、flooding、forwarding，並判讀 MAC address table。
3. 說明 ARP 與 ping（ICMP Echo）的完整訊息流程。
4. 完成 IPv4 二進位轉換、classful 範圍、網路／廣播／可用位址與主機數計算，認得 private 與 APIPA。
5. 替路由器介面設定 IP、`no shutdown`，並用 `show ip interface brief` 判讀 Status／Protocol。
6. 設定交換器介面的 speed／duplex／description／shutdown，判讀 `show interfaces` 計數器，辨識 duplex mismatch。
7. 說出 IPv4 header 主要欄位、分片（DF／MF／offset）與常見 Protocol 編號。

## 對應 CCNA 200-301 考綱（v1.1 編號）

- 1.3 Compare physical interface and cabling types／1.4 Identify interface and cable issues（collisions、errors、duplex、speed）
- 1.6 Configure and verify IPv4 addressing and subnetting（本章只到 classful）
- 1.7 Describe private IPv4 addressing
- 1.10 Verify IP parameters for client OS（ping、arp -a）
- 1.13 Describe switching concepts（MAC learning and aging、frame switching、frame flooding、MAC address table）

> 注意：Cisco 公告 CCNA 200-301 將由 v1.1 改版為 v2.0（網路搜尋顯示預計 2027 年 2 月生效，確切日期請以 Cisco Learning Network 公告為準）。v2.0 的條目編號與措辭會改變，本章以 v1.1 編號標示，概念內容不受影響。

## 章節內容

| 類型 | 檔案 |
|---|---|
| Lessons（7） | `01-ethernet-frame-mac`、`02-mac-learning-flooding`、`03-arp-ping-mac-table`、`04-ipv4-binary-classes`、`05-ipv4-calc-router-config`、`06-switch-interfaces`、`07-ipv4-header` |
| Challenges（6） | `01-who-sent-what`（cli-sim）、`02-address-the-gates`（cli-sim）、`03-tune-the-switch-ports`（cli-sim）、`04-binary-and-borders`（calc）、`05-three-tickets`（troubleshoot）、`06-packet-tracer-gateway-lab`（pt-lab） |
| 測驗與 Boss | `quiz.md`（15 題）、`boss.md`（4 關）、`cheatsheet.md` |

## 來源影片

| Day | 影片 | YouTube ID |
|---|---|---|
| Day 5 | Ethernet LAN Switching (Part 1) | `u2n762WG0Vo` |
| Day 6 | Ethernet LAN Switching (Part 2) | `5q1pqdmdPjo` |
| Day 6 Lab | Analyzing Ethernet Switching | `Ig0dSaOQDI8` |
| Day 7 | IPv4 Addressing (Part 1) | `3ROdsfEUuhs` |
| Day 8 | IPv4 Addressing (Part 2) | `FiAatRd84XI` |
| Day 8 Lab | Configuring IP Addresses | `e1jbvyMeS5I` |
| Day 9 | Switch Interfaces | `cCqluocfQe0` |
| Day 9 Lab | Configuring Interfaces | `rzDb5DoBKRk` |
| Day 10 | IPv4 Header | `aQB22y4liXA` |

## 預估時間與前置

- 原影片約 3 小時 45 分；含閱讀、Check-in、挑戰與 Boss，約 7～9 小時。
- 前置章節：ch01（設備、TCP/IP 分層、CLI 基礎）。

## 事實查核紀錄

查核方式：本次環境無法直接開啟 cisco.com／rfc-editor.org，改以 web search 對照官方文件摘要與標準說明；無法在搜尋結果找到依據的宣稱，已刪除或改成保守說法。來源 URL 見各 lesson 檔尾。**外部**＝web search 查得。

| # | 宣稱 | 結果 |
|---|---|---|
| 1 | Preamble 7 B + SFD 1 B；Dest 6、Src 6、Type/Length 2、Payload 46–1500、FCS 4；最小 frame 64 B（不含 Preamble/SFD） | 通過（**外部**：IEEE 802.3 說明；46＋18＝64） |
| 2 | Type ≥ 1536（0x0600）、Length ≤ 1500 | 通過（**外部**）；補註 1501–1535 兩種解讀都不合法 |
| 3 | 0x0800 IPv4、0x0806 ARP、0x86DD IPv6 | 通過；十進位以 `python3 -I` 驗算（2048／2054／34525） |
| 4 | MAC address table 預設老化 300 秒 | 通過（**外部**：Cisco IOS XE 設定指南：預設 300 秒，指令 `mac address-table aging-time`）；Nexus 平台預設不同，教材僅限 Catalyst／考試語境 |
| 5 | ARP request broadcast、reply unicast；ICMP Echo 為 unicast | 通過（RFC 826／792） |
| 6 | IOS ping 預設 5 個 100-byte、timeout 2 秒；Windows 4 個 | 通過 |
| 7 | 自動協商：本機 auto、對端手動時速度可偵測、duplex 無法偵測，10／100 預設 half | 通過（**外部**：Cisco 文件 *Configure and Verify Ethernet 10/100/1000Mb Half/Full Duplex Auto-Negotiation*） |
| 8 | **修正**：原稿寫「偵測不到速度就用最低速度」，搜尋找不到依據 → 已刪除 | 已修 |
| 9 | **補充**：1000BASE-T 依標準必須 autoneg，duplex 猜測問題實務上限於 10／100 | 新增（**外部**） |
| 10 | **修正**：原稿稱 `show interfaces errors` 無效；實際 Catalyst 有 `show interfaces counters errors` → 改寫 | 已修 |
| 11 | **修正**：giants「>1518 B」門檻各平台定義不同（MTU、VLAN tag）→ 改為「標準 1518，實際依平台」 | 已修 |
| 12 | **修正**：duplex mismatch 在 half 端常見為 late collision，並伴隨 CRC 錯誤 → 補上 | 已修 |
| 13 | **修正**：lesson 05 範例 `Hardware is iGbE` 不是 ISR 常見字串 → 改為 `CN Gigabit Ethernet` | 已修 |
| 14 | **修正**：lesson 02、06 在尚未教 VLAN／trunk 前出現 `trunk` → 改為一般描述 | 已修 |
| 15 | **修正**：challenge 03 原要求 `speed 1000`／`duplex full` 手動鎖 Gigabit 銅線；因 1000BASE-T 需 autoneg，改為 `speed 100`／`duplex full` | 已修 |
| 16 | **刪除**：Packet Tracer 專屬行為的斷言（無法由官方文件驗證）改為「以實際設備／模擬器為準」 | 已修 |
| 17 | **修正**：quiz Q2 選項 C 的解析錯誤 | 已修 |
| 18 | RFC 1918 私有範圍；APIPA 169.254.0.0/16（RFC 3927）；127.0.0.0/8 loopback | 通過 |
| 19 | IPv4 header 欄位大小（合計 160 bits）、IHL 單位 4 B、Fragment offset 單位 8 B、Protocol 1／6／17／89 | 通過（RFC 791、IANA）；`python3 -I` 驗算 |
| 20 | 分片範例：10000 B、MTU 1500 → 7 片，offset 0/185/370/555/740/925/1110，末片 1120 B | `python3 -I` 驗算通過 |
| 21 | 所有 challenge 04 的二進位、網路／廣播／可用位址、PRIV 判斷；lesson 05 範例 | `ipaddress` 模組驗算通過 |
| 22 | 考綱條目編號 | v1.1 的 1.13 子項（MAC learning and aging、frame switching、frame flooding、MAC address table）由搜尋確認；1.7、1.10 的措辭未能由官方頁面取得，僅標示編號，請以官方 PDF 為準 |
| 23 | **回補（英文考試模式／PT Lab）**：7 個 lesson 的 Check-in 改為英文題目與選項（解析繁中＋`中文大意`）；5 個 challenge 加 `English task:` 並將驗收條件關鍵字改英文；新增 `06-packet-tracer-gateway-lab`（pt-lab）。所有 check-in 計算以 `python3 -I` 重驗（143／11001111、155.200.0.0/16、192.168.1.255、172.20.1.1 為 private、172.32.1.1 非 private），未發現事實錯誤；僅替換 lesson 06 Q2 中尚未教過的 `trunk` 干擾選項。PT lab 的 IP 規劃以 `ipaddress` 驗算；`show arp` 欄位來自 Cisco 文件（**外部**），PT 專屬輸出標明以實際顯示為準 | 已修 |

**審稿備註**

- 原稿三個「Packet Tracer 限制」段落無法驗證，已刪除或降級為「以實際設備為準」。
- IOS 輸出（`show arp`、`show mac address-table`、`show ip interface brief`、`show interfaces description`／`status`）的欄位與格式依一般 Catalyst／ISR 輸出撰寫；介面型號、MAC 位址皆為示意。
