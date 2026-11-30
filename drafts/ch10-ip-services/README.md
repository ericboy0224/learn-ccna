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

## 對應 CCNA 200-301 考綱（4.0 IP Services）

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
| 教學 | `lessons/` 01 到 17 |
| 挑戰 | `challenges/01-service-center-grand-opening`（cli-sim）、`02-syslog-ssh-backup`（cli-sim）、`03-nat-integration`（cli-sim）、`04-qos-marking-matching`（matching）、`05-services-troubleshoot`（troubleshoot） |
| 測驗 | `quiz.md`（15 題，英文） |
| Boss | `boss.md`（4 關連續情境） |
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

依 `engine/content-spec.md` 規定，本章完成後抽查事實宣稱。以下 14 條對照逐字稿（`.sources/text/<ID>.txt`），另有 5 條補充自外部官方來源。

### 對照逐字稿（抽查）

| # | 宣稱 | 依據影片 ID | 結果 |
|---|---|---|---|
| 1 | NTP 使用 UDP port 123 | `qGJaJx7OfUo` | 相符 |
| 2 | `ntp master` 預設 stratum 是 8；`ntp master` 後 association 顯示 127.127.1.1（loopback） | `qGJaJx7OfUo` | 相符 |
| 3 | DNS 一般用 UDP，超過 512 bytes 改用 TCP，port 都是 53；AAAA 念作 quad-A | `4C6eeQes4cs` | 相符 |
| 4 | DHCP server 用 UDP 67、client 用 UDP 68；Offer / Ack 是否 broadcast 取決於 broadcast flag | `hzkleGAC2_Y` | 相符 |
| 5 | `ip helper-address` 設在面向 DHCP client 的介面（例如 R1 的 G0/1），填 DHCP server IP | `cgMsoIQB9Wk` | 相符 |
| 6 | SNMP Agent 聽 UDP 161、Manager（NMS）聽 UDP 162；Trap 沒有確認所以不可靠；預設 community `public`（RO）、`private`（RW） | `HXu0Ifj0oWU` | 相符 |
| 7 | Syslog server 聽 UDP 514；level 5 RFC 名稱 Notice、Cisco CLI 名稱 Notification；buffer 預設收 level 0–7；VTY 要 `terminal monitor` 且每次連線都要輸入 | `RaQPSKQ4J5A` | 相符 |
| 8 | SSH 用 TCP 22、Telnet 用 TCP 23；SSH v2 的 RSA key 至少 768 bits；1.99 代表同時支援 v1 與 v2；K9 映像檔支援 SSH | `AvgYqI2qSD4` | 相符 |
| 9 | TFTP 用 UDP 69；FTP 控制連線 TCP 21；client 在防火牆後面時用 passive mode（client 發起資料連線）；TFTP 是 lock-step | `50hcfsoBf4Q` | 相符 |
| 10 | RFC 1918 的 172.16.0.0/12；outside local 是外部主機從內部看到的位址 | `2TZCfTgopeg` | 相符 |
| 11 | Dynamic NAT 的對應預設逾時 24 小時；ACL 只用來辨識要翻譯的流量，不是用來丟棄；ACL 要用 wildcard mask | `kILDNs4KjYE` | 相符 |
| 12 | 互動式語音建議：one-way delay ≤ 150 ms、jitter ≤ 30 ms、loss ≤ 1% | `H6FKJMiiL6E` | 相符 |
| 13 | EF 的 DSCP 是 46（二進位 101110）；AF41 是最高等級且最低丟棄優先度；互動視訊 AF4x、串流視訊 AF3x、高優先資料 AF2x | `4vurfhVjcMM` | 相符 |
| 14 | LLQ 指定一個或多個 strict priority queue；shaping 超速時把封包放進 queue；客戶買 300 Mbps、ISP 在入口 police、客戶在出口 shape | `4vurfhVjcMM` | 相符 |

### 來自外部官方來源（逐字稿沒有或不確定）

| # | 宣稱 | 來源 | 備註 |
|---|---|---|---|
| 15 | Cisco IOS DHCP pool 預設租期為 1 天；`lease days [hours [minutes]]` | Cisco IOS DHCP Configuration Guide（`https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/ipaddr_dhcp/configuration/12-4/dhcp-12-4-book/config-dhcp-server.html`） | `hzkleGAC2_Y` 逐字稿只說「租約通常不是永久」，沒有提預設值 |
| 16 | 找不到 DHCP server 時 Windows 自行指派 169.254.0.0/16（IPv4 link-local，APIPA） | RFC 3927（`https://datatracker.ietf.org/doc/html/rfc3927`） | 逐字稿沒提到 |
| 17 | AF 與 EF 的 DSCP 值：AF11 = 001010（10）、AF12 = 12、AF13 = 14；EF = 101110（46） | RFC 2597（`https://datatracker.ietf.org/doc/html/rfc2597`）、RFC 3246 | 與逐字稿相符；DSCP = 8x + 2y 的換算已用 `python3 -I` 驗算 |
| 18 | 開啟 `ntp authenticate` 後，只有帶 `ntp trusted-key` 所列 key 的時間來源才會被同步；`show ntp status` 未同步時顯示 stratum 16 | Cisco 文件與 Cisco Community 討論串（`https://www.cisco.com/c/en/us/support/docs/ip/syslog/222538-loss-of-network-time-impacts-pki.html`） | 逐字稿只示範認證流程，沒有示範少 trusted-key 的現象；挑戰 05 的錯誤輸出屬模擬 |
| 19 | `show ip nat statistics` 的欄位（Outside / Inside interfaces、Hits / Misses、Dynamic mappings）；`show policy-map interface` 內的 `Match: dscp ef (46)`、`Priority:` | Cisco NAT Configuration Guide（`https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/ipaddr_nat/configuration/12-4t/nat-12-4t-book/iadnat-monmain.html`）、Cisco IOS Interface Command Reference | 缺逐字稿的 QoS Lab（`63tD4t8189k`）內容以此與 MQC 通用知識補上；計數與時間為示意 |
| 20 | 考綱 4.1–4.9 條目文字 | Cisco 官方考綱 `https://learningcontent.cisco.com/documents/marketing/exam-topics/200-301-CCNA-v1.1.pdf` | 以官方為準 |

### 審稿備註

- 缺逐字稿的 `v8WxIytUdS4`（SNMP Lab）與 `63tD4t8189k`（QoS Lab）：本章對應內容以相鄰講課影片（`HXu0Ifj0oWU`、`4vurfhVjcMM`）與官方文件補足。
- 本章 quiz、boss、challenge 04/05 的計算（DSCP ↔ ToS byte、stratum 推算、DHCP 第一個發放位址、wildcard 比對）均以 `python3 -I` 腳本驗算。
- 挑戰 05 與 boss 的「故障輸出」是依真實 IOS 輸出格式模擬；計時、序號、MAC、byte 數等數字僅示意，驗收以指令與狀態為準。
- 所有 `show` 輸出格式依 IOS 版本會有小差異；考試只考判讀重點行。
