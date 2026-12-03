```
╔═ 第 11 章 · 駭客攻防戰 ═╗
```

# 第 11 章：駭客攻防戰（Hacker Defense）

## 故事開場

NOC 大螢幕跳出一行字：`I was here. — Hex`。沒有警報、沒有當機，只有一個人影在公告欄後面晃過。Switchy 的天線抖個不停：「叮！從第 1 章就一直有人留彩蛋，原來是他！」Rooty 把咖啡放下：「今天起，Hex 正式登場。你不能再只問『怎麼通』，還要問『誰能通、通過的是不是我該放行的』。」

## 學習目標

學完這章你能：

1. 用 CIA（Confidentiality、Integrity、Availability）與 vulnerability / exploit / threat / mitigation 描述任何資安事件。
2. 分辨常見攻擊（DoS/DDoS、spoofing、ARP poisoning、reconnaissance、malware、social engineering、密碼攻擊）打的是 CIA 的哪一塊。
3. 說明 MFA 的三類因素、AAA 三個 A 的差別、RADIUS 與 TACACS+ 的完整差異，以及 user awareness / training / physical access control 三種資安計畫要素。
4. 設定並驗證 Port Security（maximum、violation mode、sticky、aging、err-disabled 恢復）。
5. 設定並驗證 DHCP Snooping（trusted/untrusted、binding table、rate limit、Option 82）。
6. 設定並驗證 Dynamic ARP Inspection（trust、validate、rate limit、ARP ACL）；並在 Packet Tracer 2960 上實作 Port Security + DHCP Snooping（DAI 因 PT 版本支援不一，列為選做／cli-sim）。

## 對應 CCNA 200-301 考綱（v1.1 編號）

**5.0 Security Fundamentals（本章涵蓋條目）**：

- 5.1 Define key security concepts (threats, vulnerabilities, exploits, and mitigation techniques)（lesson 01–02）
- 5.2 Describe security program elements (user awareness, training, and physical access control)（lesson 03）
- 5.4 Describe security password policies elements, such as management, complexity, and password alternatives (multifactor authentication, certificates, and biometrics)（lesson 03）
- 5.7 Configure Layer 2 security features (DHCP snooping, dynamic ARP inspection, and port security)（lesson 04–09）
- 5.8 Differentiate authentication, authorization, and accounting concepts（lesson 03）

（註：5.0 其餘條目 5.3、5.5、5.6、5.9、5.10 不在本章，由其他章節處理。）

> 注意：Cisco 公告 CCNA 200-301 將由 v1.1 改版為 v2.0（預計 2027 年 2 月生效，確切日期與條目請以 Cisco Learning Network 公告為準），條目編號與措辭可能變動；本章沿用現有 v1.1 編號。

## 章節內容

| 類型 | 檔案 |
|---|---|
| Lessons（9） | `01-security-concepts`、`02-attack-types`、`03-aaa-mfa-program`、`04-port-security-basics`、`05-port-security-sticky-recovery`、`06-dhcp-snooping-concepts`、`07-dhcp-snooping-config`、`08-dai-concepts`、`09-dai-config` |
| Challenges（5） | `01-dhcp-exhaustion-observe`（scenario）、`02-port-security-lab`（cli-sim）、`03-dhcp-snooping-dai-lab`（cli-sim）、`04-attack-defense-matching`（matching）、`05-packet-tracer-l2-security-lab`（pt-lab） |
| 測驗與 Boss | `quiz.md`（15 題）、`boss.md`（4 關）、`cheatsheet.md` |

## 來源影片

| Day | 影片 | YouTube ID | 長度 |
|---|---|---|---|
| 48 | Security Fundamentals | `VvFuieyTTSw` | 38 分 |
| 48 Lab | Kali Linux Demo（DHCP exhaustion 示範） | `EBs47-0ZD-A` | 10 分 |
| 49 | Port Security | `sHN3jOJIido` | 34 分 |
| 49 Lab | Port Security Lab | `zZwhrxKeGj8` | 17 分 |
| 50 | DHCP Snooping | `qYYeg2kz1yE` | 28 分 |
| 50 Lab | DHCP Snooping Lab | `YMom_e545H4` | 15 分 |
| 51 | Dynamic ARP Inspection | `HwbTKaIvL6s` | 32 分 |
| 51 Lab | Dynamic ARP Inspection Lab | `oLF2mbmYMAk` | 20 分 |

## 預估時間與前置

- 原影片合計約 3 小時 14 分（194 分鐘）；含閱讀、英文 Check-in、挑戰（含 Packet Tracer L2 安全整合實作）與 Boss，約 5.5～7 小時。
- 前置章節：ch02（MAC、ARP）、ch05（VLAN、access / trunk 與 DTP）、ch10（DHCP、Syslog；本章大量用到 DHCP DORA 與 `show ip dhcp binding`）。
- 建議安裝 **Cisco Packet Tracer**（挑戰 05 在 2960 + 2911 上實作 Port Security + DHCP Snooping，DAI 選做）；沒有的話可改由 AI 以 `cli-sim` 模式陪練（XP 減半）。

## 事實查核紀錄

查核方式：本環境無法直接開啟 cisco.com、rfc-editor.org 與 community.cisco.com 原文，外部事實皆來自 WebSearch 摘要（部分摘要指向 Cisco 文件的鏡像或測試副本，已標註）；未在實機 IOS 或 Packet Tracer 執行任何設定。所有 IP 規劃與題目計算以 `python3 -I`（`ipaddress`）重新驗算：`192.168.11.0/24` 排除 .1–.10 後動態池 244 個位址（.11–.254）、`192.168.10.0/24` 範例（.10、.11、.100 皆在網段內）、`192.168.1.0/24` 共 254 個可用位址（排除 1 個後 253 個租出）、`169.254.0.0/16` 遮罩 255.255.0.0、範例 syslog 日期 2026-11-27 確為星期五、通過門檻 27 題的 80% = 21.6（須答對 22 題）。

**已查核（外部來源支持）**

- Port Security 三種 violation mode：protect 不通知也不增加計數；restrict 記 syslog、SNMP trap 並增加計數；shutdown 進入 err-disabled、記 syslog、SNMP trap，**且計數也增加**。預設 aging time 0；關閉 sticky 時 sticky 位址轉為 dynamic；err-disabled 可用 `errdisable recovery cause psecure-violation` 或手動恢復。
- DAI：untrusted 口預設 15 pps、trusted 口不限速、burst interval 預設 1 秒（範圍 1–15 秒）；指令語法 `ip arp inspection limit {rate pps [burst interval seconds] | none}`。
- DHCP snooping 在 Packet Tracer 2960 可設定（社群回報），預設全部 untrusted。
- 範圍內已熟知、與多個教材一致、但本次未取得原文的項目：RADIUS（UDP 1812/1813、只加密密碼）與 TACACS+（TCP 49、加密整個本文、RFC 8907）、DHCP snooping 預設插入 Option 82 並丟棄 untrusted 口帶 Option 82 的封包、`ip dhcp snooping limit rate` 範圍 1–2048、`validate` 分行會覆蓋、`filter ... static` 差異、`errdisable recovery` 預設關閉且 300 秒、各 syslog／show 輸出格式。

**本次修正（共 9 處）**

1. lesson 04 與 cheatsheet：原稿稱 shutdown 模式的違規計數「設為 1」、與其他模式不同；Cisco 文件表格顯示 shutdown 同樣是「增加計數」，已改。
2. **challenge 05（pt-lab）**：原稿宣稱 PT 2960 支援 `ip arp inspection`，但社群回報部分 PT 版本沒有該指令；已把 DAI 改為選做步驟並加偵測方式（`ip arp ?`），驗收條件 4 改為條件式，移除未經證實的「trusted 口顯示 15」說法。
3. lesson 09：同上，刪除「PT trusted 口顯示 15 pps」的未證實說法，改為指出 PT 可能不支援 DAI。
4. challenge 04：通過門檻「至少 21 題」不足 80%（27 題需 22 題），已改為 22；並將第一部分 #1 的答案 B／A 雙重答案說明改為明確「B 或 A 皆算對」，移除「影片」字樣。
5. challenge 02：SW2 參考設定先下 violation／maximum／sticky、最後才開 `switchport port-security`，順序有風險，改為先開功能；L3 提示同步。
6. challenge 03：T2 範例 syslog 的 target IP 改為 192.168.10.10（PC1 實際 IP），原稿 .11 是攻擊者自己的位址。
7. lesson 07 Q2 選項 C 與正解語意重疊，改為明確錯誤的選項。
8. lesson 08：刪除「GARP 使交換器更新 MAC 位址表」的不精確說法，改為「是否更新 ARP 表依作業系統而異」。
9. 本紀錄移除「逐字稿」字樣，並補上 quiz／boss／cheatsheet 的 `## 來源`。

**仍未驗證**

1. 所有 Cisco、RFC、考綱頁面原文（僅見摘要）；Cisco 摘要中有鏡像或測試副本網址，細節以官方當前文件為準。
2. 各 `show` 輸出與 syslog 字串（`%SW_DAI-4-*`、`%DHCP_SNOOPING-5-*`、`%PM-4-ERR_DISABLE` 等）格式只憑記憶與摘要對照，未在實機擷取。
3. RELEASE／DECLINE 的 binding table 比對欄位（來源 IP 與介面）僅取自教材慣用說法，Cisco 文件措辭可能是 MAC 與 port，未能確認。
4. Packet Tracer：DHCP snooping、port security、`no ip dhcp snooping information option`、`errdisable recovery` 各版本是否支援均未實測；DAI 多半不支援。
5. CCNA v1.1 考綱 5.x 條目措辭（僅摘要）；v2.0 於 2027 年 2 月改版後編號可能變動。

## 來源影片

| Day | 影片 | YouTube ID | 長度 |
|---|---|---|---|
| 48 | Security Fundamentals | `VvFuieyTTSw` | 38 分 |
| 48 Lab | Kali Linux Demo（DHCP exhaustion 示範） | `EBs47-0ZD-A` | 10 分 |
| 49 | Port Security | `sHN3jOJIido` | 34 分 |
| 49 Lab | Port Security Lab | `zZwhrxKeGj8` | 17 分 |
| 50 | DHCP Snooping | `qYYeg2kz1yE` | 28 分 |
| 50 Lab | DHCP Snooping Lab | `YMom_e545H4` | 15 分 |
| 51 | Dynamic ARP Inspection | `HwbTKaIvL6s` | 32 分 |
| 51 Lab | Dynamic ARP Inspection Lab | `oLF2mbmYMAk` | 20 分 |

## 預估時間與前置

- 原影片合計約 3 小時 14 分（194 分鐘）；含閱讀、英文 Check-in、挑戰（含 Packet Tracer L2 安全整合實作）與 Boss，約 5.5～7 小時。
- 前置章節：ch02（MAC、ARP）、ch05（VLAN、access / trunk 與 DTP）、ch10（DHCP、Syslog；本章大量用到 DHCP DORA 與 `show ip dhcp binding`）。
- 建議安裝 **Cisco Packet Tracer**（挑戰 05 在 2960 + 2911 上實作 Port Security + DHCP Snooping，DAI 選做）；沒有的話可改由 AI 以 `cli-sim` 模式陪練（XP 減半）。

## 事實查核紀錄

查核方式：本環境**無法直接開啟** cisco.com 與 rfc-editor.org 原文，所有外部事實皆透過 WebSearch 查詢 Cisco 官方技術文件摘要、IETF RFC 摘要與 CCNA v1.1 官方考綱摘要進行獨立驗證；本機無影片逐字稿。所有 IP 規劃（`192.168.11.0/24`、`192.168.10.0/24`、`10.0.0.0/24` 與 DHCP 池人數驗算）皆以 `python3 -I` 腳本驗證（腳本未放入專案）。

| 宣稱 | 依據 |
|---|---|
| CCNA 200-301 v1.1 考綱 5.1、5.2、5.4、5.7、5.8 條目與措辭 | WebSearch 查詢 Cisco Learning Network CCNA v1.1 考綱摘要（官方頁面未直接開啟） |
| RADIUS（開放標準 RFC 2865/2866、UDP 1812/1813、只加密密碼、合併 Auth+Authz）vs TACACS+（Cisco 開發／RFC 8907、TCP 49、加密整個封包本文、分離 AAA 支援逐條指令授權） | WebSearch 查詢 Cisco TACACS+ vs RADIUS 官方文件與 RFC 8907／2865 摘要 |
| Port Security 預設值（max 1、violation shutdown、aging 0、absolute）、`dynamic auto`/`desirable` 介面拒絕啟用、shutdown／restrict／protect 三種違規模式差異 | WebSearch 查詢 Cisco Catalyst 9300 Port Security Configuration Guide 摘要 |
| Sticky secure MAC 寫入 running-config、需存檔才保留過重開機、**即使啟用 `aging static` 也不會老化**（Cisco 文件明言不支援 sticky aging）；`errdisable recovery cause psecure-violation` 預設關閉、間隔預設 300 秒 | WebSearch 以 `site:cisco.com` 交叉驗證 Cisco Catalyst Port Security 官方文件摘要 |
| DHCP Snooping（RFC 2131 / RFC 3046）：預設全部 untrusted、untrusted 口丟棄 OFFER／ACK／NAK、DISCOVER／REQUEST 比對來源 MAC 與 CHADDR、RELEASE／DECLINE 比對 binding table、Option 82 預設插入與 `no ip dhcp snooping information option`、rate limit 1–2048 pps 與 `dhcp-rate-limit` | WebSearch 查詢 Cisco Operate and Troubleshoot DHCP Snooping（217055）、Catalyst 9300 DHCP Guide 與 RFC 2131／3046 摘要 |
| Dynamic ARP Inspection（DAI）：無全域啟用指令、預設全部 untrusted、untrusted 預設 15 pps（trusted `None`）、`burst interval`、`ip arp inspection validate` 分行覆蓋必須單行輸入、`ip arp inspection filter ... [static]` 行為差異、`arp-inspection` 恢復 cause | WebSearch 查詢 Cisco Catalyst DAI Configuration Guide 摘要 |
| Packet Tracer 2960 支援 `port-security`、`ip dhcp snooping`、`ip arp inspection` 指令，以及 PT trusted 口顯示 15 pps 的已知模擬器差異 | WebSearch 查詢 Cisco NetAcad 與教學實驗摘要；IP 規劃與 DHCP 位址池以 `python3 -I` 驗算 |

**本次查核修正摘要（共修正 7 處內容缺漏、事實細節與規格問題）**

1. `lesson 03`（重要考點補齊）：原稿對 RADIUS vs TACACS+ 僅列出標準與埠號，遺漏 CCNA 最常考的三大差異——**加密範圍**（RADIUS 只加密密碼 vs TACACS+ 加密整個封包本文）、**AAA 分離與逐條指令授權**（RADIUS 合併 Auth+Authz vs TACACS+ 分離三個 A）以及 **TACACS+ RFC 8907** 與 RADIUS 舊埠 1645/1646；另補上密碼政策與現代 NIST 建議的簡短註記。
2. `lesson 04`：原稿只提 `dynamic auto` 不能啟用 port security，已補明 `dynamic desirable` 同樣被拒絕，並補充 IP 電話 + PC 情境實務上可能設 `maximum 2` 或 `3`。
3. `lesson 05`：經 `site:cisco.com` 獨立查證確認 Cisco Catalyst 官方文件確實明言「sticky 位址即使啟用 `aging static` 也不會老化」，保留原論述並強化來源標註。
4. `lesson 07`：補上 `ip dhcp snooping limit rate` 常見範圍（1–2048 pps）與 Option 82 的 **RFC 3046** 編號。
5. `lesson 09`：補上 `ip arp inspection filter <ACL> vlan <id> [static]` 中 **`static` 關鍵字的關鍵差異**（加 `static` 會跳過 DHCP snooping binding table），以及 Packet Tracer trusted 口顯示 15 pps 的模擬器差異提醒。
6. `README.md` 與全章缺檔補齊：原稿目錄宣稱已有 `quiz.md`、`boss.md`、`cheatsheet.md` 卻實際全缺，亦無 `pt-lab`；現已補齊 **15 題英文 `quiz.md`**、**4 關英文題目 `boss.md`**、**`cheatsheet.md`**，以及 **`05-packet-tracer-l2-security-lab.md`（`pt-lab`）**，並更新考綱 5.7／5.8 為 v1.1 措辭。
7. 全章英文考試模式與清潔度：將全部 9 課 Check-in 改為英文題目選項 + 繁中解析附中文大意；為 4 個既有挑戰補上英文任務句與英文驗收詞；為缺漏的 6 篇 lesson 補齊 `## 來源`；清除玩家可見文本中的「逐字稿」字樣。

**仍未能直接開啟官方原文驗證的項目**

1. Cisco 官方文件頁面（CCNA v1.1 考綱、TACACS+ vs RADIUS、Catalyst Port Security、DHCP Snooping 217055、DAI Configuration Guide）與 RFC 2131／2865／3046／8907 原文無法直接開啟，皆透過 WebSearch 摘要驗證。
2. 各 lesson、challenge、quiz 與 boss 中的 IOS `show` 輸出與 syslog 字串（如 `%SW_DAI-4-PACKET_RATE_EXCEEDED`、`%SW_DAI-4-DHCP_SNOOPING_DENY`、`%DHCP_SNOOPING-5-DHCP_SNOOPING_UNTRUSTED_PORT`）未在實機 IOS 逐一擷取，實際欄位與排版依 IOS 版本為準。
3. Packet Tracer 2960 整合實驗（`challenges/05`）：未在實機 Packet Tracer 執行，各 PT 小版本對 `no ip dhcp snooping information option`、`errdisable recovery` 與 `show ip arp inspection interfaces` 的模擬細節可能略有差異。

## 來源

- Cisco Learning Network CCNA 200-301 v1.1 Exam Topics — https://learningnetwork.cisco.com/s/ccna-exam-topics （經 WebSearch 摘要確認）
- Cisco：TACACS+ and RADIUS Comparison — https://www.cisco.com/c/en/us/support/docs/security-protocols/tacacs/1648-tacacsplus-vs-radius.html ；RFC 8907 — https://www.rfc-editor.org/rfc/rfc8907 ；RFC 2865 — https://www.rfc-editor.org/rfc/rfc2865 （經 WebSearch 摘要確認）
- Cisco Catalyst 9300 Port Security Configuration Guide — https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-9/configuration_guide/sec/b_179_sec_9300_cg/port_security.html （經 WebSearch 摘要確認）
- Cisco：Operate and Troubleshoot DHCP Snooping — https://www.cisco.com/c/en/us/support/docs/ip/dynamic-host-configuration-protocol-dhcp-dhcpv6/217055-operate-and-troubleshoot-dhcp-snooping.html ；RFC 2131 — https://www.rfc-editor.org/rfc/rfc2131 ；RFC 3046 — https://www.rfc-editor.org/rfc/rfc3046 （經 WebSearch 摘要確認）
- Cisco Catalyst DAI Configuration Guide 與 Cisco 社群 SW_DAI 訊息說明 — https://community.cisco.com/t5/networking-documents/the-quot-sw-dai-4-dhcp-snooping-deny-quot-error-message-is/ta-p/3132652 （經 WebSearch 摘要確認）。
