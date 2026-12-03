# 第 10 章 · IP 服務中心

```
╔═ 第 10 章 · IP 服務中心 ═╗
   NTP · DNS · DHCP · SNMP · Syslog · SSH · FTP/TFTP · NAT · QoS
```

## 故事開場

叮！封包城的線路都通了，可是居民的抱怨清單一天比一天長：時鐘各走各的、名字查不到、新同事要手動打 IP、對外上網的位址不夠分。Rooty 把一把鑰匙丟給你：「這層樓叫 **IP 服務中心**。路由器只負責送，真正讓城市『好用』的是這些服務。從今天起，你值班。」

小交 Switchy 補一句：「別擔心，十幾個服務，我陪你一個一個開張。」

## 學習目標

學完這一章，你能夠：

1. 設定並驗證 **NTP**（client / master / 認證），看懂 stratum 與 `show ntp associations`。
2. 說明 **DNS**、**DHCP**（DORA、relay）的角色，並設定 DHCP server / relay / client。
3. 說明 **SNMP**（NMS、Agent、MIB、Trap / Inform、v1 / v2c / v3）與 **Syslog**（facility、severity、八個 level）。
4. 設定 **SSH** 遠端存取，並分辨 **FTP / TFTP** 的差異與用途（備份設定、升級 IOS）。
5. 設定並驗證 **Static NAT、Dynamic NAT、PAT**，讀懂 `show ip nat translations` 的四個位址欄位。
6. 說明 **QoS** 的分類、標記（CoS / IPP / DSCP）、排隊（FIFO / CBWFQ / LLQ）、丟棄（tail drop / RED / WRED）、policing 與 shaping。

## 對應 CCNA 200-301 v1.1 考綱（4.0 IP Services，佔分 10%）

> **考綱版本說明**：本章對齊 **CCNA 200-301 v1.1** 編號（4.1–4.9）；考試前請至 Cisco 官方確認最新考綱。

| 考綱 | 內容 | 對應 lesson |
|---|---|---|
| 4.1 | Configure and verify inside source NAT using static and pools | 10–13 |
| 4.2 | Configure and verify NTP operating in a client and server mode | 01–02 |
| 4.3 | Explain the role of DHCP and DNS within the network | 03–05 |
| 4.4 | Explain the function of SNMP in network operations | 06 |
| 4.5 | Describe the use of syslog features including facilities and levels | 07 |
| 4.6 | Configure and verify DHCP client and relay | 04–05 |
| 4.7 | Explain the forwarding per-hop behavior (PHB) for QoS, such as classification, marking, queuing, congestion, policing, shaping | 14–17 |
| 4.8 | Configure network devices for remote access using SSH | 08 |
| 4.9 | Describe the capabilities and function of TFTP/FTP in the network | 09 |

（補充：lesson 08 另外標了 5.3，因為 console / VTY 密碼與 `login local` 與裝置存取控制有關。）

## 內容地圖

| 類型 | 檔案 |
|---|---|
| 教學 | `lessons/` 01 到 17（每課含英文 Check-in、Exam Keywords、官方來源） |
| 挑戰 | `challenges/01-service-center-grand-opening`（cli-sim）、`02-syslog-ssh-backup`（cli-sim）、`03-nat-integration`（cli-sim）、`04-qos-marking-matching`（matching）、`05-services-troubleshoot`（troubleshoot）、`06-packet-tracer-ip-services-lab`（**pt-lab**，40 XP） |
| 測驗 | `quiz.md`（15 題，全英文題幹選項＋繁中解析與中文大意） |
| Boss | `boss.md`（4 關 6 小題連續情境） |
| 速查 | `cheatsheet.md` |

## 來源影片

| Day | 主題 | YouTube ID |
|---|---|---|
| 37 | NTP | `qGJaJx7OfUo`（講課 42 分）、`Miys7Ft9wWI`（Lab 19 分） |
| 38 | DNS | `4C6eeQes4cs`（30 分）、`7D_FapNrRUM`（Lab 17 分） |
| 39 | DHCP | `hzkleGAC2_Y`（37 分）、`cgMsoIQB9Wk`（Lab 17 分） |
| 40 | SNMP | `HXu0Ifj0oWU`（29 分）、`v8WxIytUdS4`（Lab 13 分，缺逐字稿） |
| 41 | Syslog | `RaQPSKQ4J5A`（27 分）、`-R_CYM6Wm-Y`（Lab 14 分） |
| 42 | SSH | `AvgYqI2qSD4`（31 分）、`QnHq7iCOtTc`（Lab 15 分） |
| 43 | FTP & TFTP | `50hcfsoBf4Q`（30 分）、`W9PLvA2wZ28`（Lab 15 分） |
| 44 | NAT（Part 1） | `2TZCfTgopeg`（32 分）、`vir6n_NVZFw`（Static NAT Lab 14 分） |
| 45 | NAT（Part 2） | `kILDNs4KjYE`（29 分）、`vNs1xxiwGJs`（Dynamic NAT Lab 15 分） |
| 46 | QoS（Part 1） | `H6FKJMiiL6E`（32 分）、`kGX76QNIjsE`（Voice VLAN Lab 20 分） |
| 47 | QoS（Part 2） | `4vurfhVjcMM`（41 分）、`63tD4t8189k`（Lab 15 分，缺逐字稿） |

影片總長約 534 分鐘（約 9 小時）。

## 預估時間

- 只看教材（lessons + quiz）：約 4–5 小時
- 加上五個挑戰、一個 Packet Tracer Lab 與 Boss：約 8–10 小時
- 搭配原影片：再加約 9 小時

## 前置章節

- **ch03 路由十字路口**：靜態路由與預設路由（NAT、DHCP relay 都要先有路由）。
- **ch04 子網道場**：子網切割、wildcard mask 的概念（NAT 用的 ACL 會用到）。
- **ch05 VLAN 住宅區**：VLAN 與 trunk（Voice VLAN 的基礎）。
- **ch09 ACL 關卡**：標準 ACL（Dynamic NAT / PAT 的「點名」ACL）。

## 事實查核紀錄

**獨立查核**：2026-12-03，由另一個模型對初稿重新審查。以 WebSearch 摘要抽查 Cisco 文件、RFC、IEEE／Ethernet Alliance 資料（超過 30%，優先數字、預設值、IOS 輸出），並以 `python3 -I`（`ipaddress`）驗算所有 IP 規劃、DHCP 可用數（244／57／245／204）、DSCP／ToS／IPP 換算、wildcard、私有位址判斷。

### 修正（實質事實錯誤 9 處）
1. lessons/06 考點 6 把 public／private 說成預設 community，與同課「預設無 community」矛盾 -> 改為範例字串。
2. quiz Q2 PAT 輸出兩個 port 都被改寫（不符 IOS 保留原 port 行為）-> 第一台沿用 49152。
3. quiz Q11 題幹與選項 A（domain-name）有歧義 -> 題幹明講已設，A 換成 `ip ssh version 1`。
4. challenges/01 故障 8 錯誤解釋（R1 不會拒絕，是 R2 認證後不採用無認證來源）。
5. challenges/01 說在 pool 子模式打 `ip dhcp excluded-address` 會 Invalid input -> IOS 會當全域指令執行。
6. lessons/04、05 relay「來源改成 client 側介面 IP」-> 改為 giaddr 欄位。
7. lessons/02 `prefer` 行為描述無依據 -> 改為以官方文件為準。
8. lessons/14 Cisco ILP 約 7 W 無法查證 -> 刪除。
9. challenges/05、boss 的 syslog 行格式與日期（Dec 3 非星期五）-> 改為 `Configured from console by unknown on vty0 (…)`、`Dec  4` 並補 `[localport]`。

### 規格與一致性修正
- challenges/06 pt-lab：步驟改為只給目標；補線材表與 AI-ONLY 常見錯誤診斷；移除「PT 必須加 msec／不支援 ntp source」等未驗證斷言。
- 移除講師名字（講師名字改為通用帳號）、`Lab 發現`、`Day 45` 等逐字稿口吻；lessons/13 與 challenges/03 補 `Dynamic mapping in use`（Cisco Tech Note 13779）。
- quiz 補 `[topic] [難度]` 與 frontmatter；cheatsheet 補易混淆比較與考前 10 秒檢查；README 刪除無來源的「CCNA v2.0 於 2027 年 2 月上線」。

### 已查證
`ntp master` 預設 stratum 8 與 127.127.1.1；NAT timeout 預設（86400／UDP 300／DNS 60／ICMP 60／FIN-RST 60）；PoE 802.3af 15.4/12.95 W、at 30/25.5 W、bt 60/51 W 與 90/71.3 W；`power inline police` 預設 errdisable；考綱 4.1–4.9 與 4.0 佔 10%。

### 仍未能驗證
- cisco.com、rfc-editor.org、IEEE 原文無法直接開啟，僅用搜尋摘要。
- 所有 show 輸出未在實機／Packet Tracer 執行；pool 用完是否回 ICMP、trusted-key 缺失時 `show ntp associations` 精確欄位、static NAT 額外動態條目、「pool 使用中不可重新定義」精確字串皆未驗證。
- Packet Tracer 對 ntp、DHCP、NAT、Syslog、SSH、TFTP 的完整行為與 NTP 同步時間未實測。
- SNMP Lab、QoS Lab 兩支缺逐字稿影片全依官方語法補寫。
