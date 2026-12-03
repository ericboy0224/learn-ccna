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

> **考綱版本說明**：本章對齊現行 **CCNA 200-301 v1.1** 編號（4.1–4.9）；Cisco 已公告 CCNA 200-301 **v2.0** 預計於 **2027 年 2 月**上線，考試前請至 Cisco 官方確認最新考綱變動。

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
- 加上五個挑戰與 Boss：約 8–10 小時
- 搭配原影片：再加約 9 小時

## 前置章節

- **ch03 路由十字路口**：靜態路由與預設路由（NAT、DHCP relay 都要先有路由）。
- **ch04 子網道場**：子網切割、wildcard mask 的概念（NAT 用的 ACL 會用到）。
- **ch05 VLAN 住宅區**：VLAN 與 trunk（Voice VLAN 的基礎）。
- **ch09 ACL 關卡**：標準 ACL（Dynamic NAT / PAT 的「點名」ACL）。

## 事實查核紀錄

**獨立查核日期**：2026-12-03（以 WebSearch 對照 Cisco 官方文件、IETF RFC、IEEE 標準與 CCNA 200-301 v1.1 考綱，並以 `python3 -I` 驗算所有 IP 規劃、DHCP 池、DSCP/ToS/IPP 與 wildcard 計算）。

### 查核發現並修正之事實錯誤與精準度強化（共 6 處實質修正）

| # | 位置 | 原草稿問題 | 修正後內容與依據 |
|---|---|---|---|
| 1 | `lessons/04-dhcp-dora.md` | 宣稱 DHCP `Request`「一定 broadcast」，未區分初次 DORA 與續約階段 | 修正為：**初次 DORA（及 T2 = 87.5% rebinding）** 時 `DHCPREQUEST` 必為 broadcast；但租約過半 **T1 = 50%** 正常續約時為 **unicast** 直接送往原 server（RFC 2131） |
| 2 | `lessons/09-ftp-tftp.md` | 表格與內文未區分 FTP Active / Passive 的資料埠，暗示兩者皆用 TCP 20 | 修正為：**TCP 20 僅為 Active 模式**由 server 主動連向 client 的來源埠；**Passive 模式（`PASV`）** 由 server 告知**臨時高埠（>1023）**並由 client 主動連線（RFC 959） |
| 3 | `challenges/03-nat-integration.md` | AI-ONLY 表格誤稱 wildcard `255.255.255.0`「只比對前 8 bit 之外的位元」 | 修正並以 `python3 -I` 驗證：`255.255.255.0`（`11111111.11111111.11111111.00000000`）代表**忽略前 24 bit、僅強制最後 8 bit 必須為 `.0`**，因此 `.21`/`.22`/`.23` 完全無法比對 |
| 4 | `lessons/14-qos-why-and-four-metrics.md` | 表格殘留「影片說 100 W」且未區分 PSE 與 PD 功率 | 清理口語並依 IEEE 802.3af/at/bt 與 Cisco PoE 官方指南補齊 PSE／PD 功率：802.3af (15.4W / 12.95W)、802.3at (30W / 25.5W)、802.3bt Type 3 (60W / 51W) & Type 4 (90W / 71.3W) |
| 5 | `lessons/15-classification-marking-trust.md` | 未說明 Call Signaling 在 RFC 4594 與 Cisco SRND 的標記差異（且殘留影片字幕口誤敘述） | 移除字幕口誤字眼，明確註記 Call Signaling 在 **RFC 4594 為 CS5 (40)**，而 **Cisco Enterprise QoS SRND 傳統上為 CS3 (24)** |
| 6 | `lessons/02`、`03`、`06`、`08`、`12`、`13` | 補充精準度與去商業/去逐字稿化 | `l02` 說明 `ntp server ... prefer` 僅為平手加權不覆蓋明顯較低 stratum；`l03` 註明 512 bytes 為 RFC 1035 基準（現代有 EDNS0 RFC 6891）；`l06` 補齊 SNMPv3 `informs` 語法（SNMP Lab 逐字稿缺失，全依 Cisco 文件）；`l08` 註明舊路由器 VTY `0 4` vs `0 15`；`l12` 以 Cisco 官方預設 timeout（86400s / UDP 300s / DNS 60s / ICMP 60s）取代「影片說約一分鐘」；`l13` 移除付費題庫名稱（Boson） |

### 核心查核通過項目（官方文件／標準對照）

| # | 主題 | 驗證結果與依據 |
|---|---|---|
| 1 | NTP（UDP 123、Stratum 0–15/16、`ntp master` 預設 8、`127.127.1.1`、認證四件套 `ntp trusted-key`） | 相符（RFC 5905、Cisco IOS Network Management Guide） |
| 2 | DNS（UDP/TCP 53、A/AAAA/CNAME、`ip dns server` vs `ip name-server`、`show hosts`） | 相符（RFC 1035、RFC 6891、Cisco IOS DNS Configuration Guide） |
| 3 | DHCP（UDP 67/68、DORA、T1 50% / T2 87.5%、APIPA `169.254.0.0/16`、`ip helper-address` 設在面向 client 介面、預設租期 1 天） | 相符（RFC 2131、RFC 3927、Cisco IOS DHCP Configuration Guide） |
| 4 | SNMP（UDP 161 Agent / 162 NMS、Get/GetNext/GetBulk/Set/Trap/Inform、SNMPv3 `noauth`/`auth`/`priv`、`snmp-server group`/`user`/`host [informs]`） | 相符（RFC 3416、Cisco IOS SNMP Command Reference；缺逐字稿之 SNMP Lab 以官方語法補齊） |
| 5 | Syslog（UDP 514、`%FACILITY-SEVERITY-MNEMONIC`、Severity 0–7、`logging trap` 預設 6 informational、`terminal monitor`） | 相符（RFC 5424、Cisco Catalyst 9300 System Message Logs Guide） |
| 6 | SSH（TCP 22 vs Telnet TCP 23、RSA 768 min / 2048 recommended、K9 image、1.99、`login local`、`transport input ssh`、`access-class`） | 相符（RFC 4251、Cisco IOS SSH Configuration Guide） |
| 7 | FTP / TFTP（FTP TCP 21 + Active 20 / Passive ephemeral、TFTP UDP 69 + lock-step、`copy tftp: running-config` 合併 vs `startup-config` 覆蓋） | 相符（RFC 959、RFC 1350、Cisco Catalyst 9500 Sys Mgmt Guide） |
| 8 | NAT / PAT（RFC 1918、四名稱、Static 雙向、`clear ip nat translation *` 保留 static、Dynamic pool exhaustion、`overload`） | 相符（RFC 1918、RFC 3022、Cisco IOS NAT Configuration Guide） |
| 9 | QoS（VoIP 150ms/30ms/1%、CoS/PCP 3-bit、DSCP 6-bit EF=46 / AF=8x+2y / CS=8n、MQC `class-map`/`policy-map`/`service-policy`、FIFO/CBWFQ/LLQ、Tail Drop/WRED、Policing vs Shaping） | 相符（RFC 2474/2597/3246/4594、Cisco IOS XE QoS Configuration Guides；缺逐字稿之 QoS Lab 以 Cisco MQC 官方文件撰寫） |
| 10 | Packet Tracer 2911 / 2960 / Server-PT 指令支援範圍 | 經 WebSearch 確認 `ip nat inside source ... overload`、`ip dhcp pool`、`logging host`、`ntp server`、`copy running-config tftp:` 與 SSH 皆支援 |

### 未能直接驗證之項目（誠實註記）

- **官方網頁原文抓取限制**：本環境僅能透過 WebSearch 摘要查證 Cisco 官方文件、RFC 與 IEEE 標準，無法直接以瀏覽器開啟或逐行比對所有 Cisco IOS 版本指令參考原文。
- **未於實機 IOS 或 Packet Tracer GUI 實際執行**：所有 CLI 輸出（含 `challenges/05` 故障輸出與 `challenges/06` Packet Tracer Lab）均依 Cisco IOS 15.x / Packet Tracer 2911 已知格式編寫，未在真實設備或 Packet Tracer 視窗中實際跑過；細部計數器、MAC、時間戳記與部分錯誤字串（如重定義使用中 NAT pool 之提示）僅供模擬教學參考。
- **缺逐字稿的兩支 Lab 影片**：`v8WxIytUdS4`（SNMP Lab）與 `63tD4t8189k`（QoS Lab）缺乏逐字稿，相關 CLI 設定均以 Cisco 官方文件語法補齊。
- **所有數值驗算**：IP 規劃、DHCP 排除後可用數（`192.168.10.0/24` 排除 `.1`–`.50` 得 204 個、首發 `.51`）、`/29` pool（6 個位址）、DSCP `8x+2y` 與 wildcard `255.255.255.0` 行為皆已以 `python3 -I` 驗算無誤。
