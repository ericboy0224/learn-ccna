# 第 11 章 · 駭客攻防戰（Hacker Defense）

```
╔═ 第 11 章 · 駭客攻防戰 ═╗
        Hex 入侵封包城
╚═════════════════════════╝
```

## 故事開場

NOC 大螢幕跳出一行字：`I was here. — Hex`。沒有警報、沒有當機，只有一個人影在公告欄後面晃過。Switchy 的天線抖個不停：「叮！從第 1 章就一直有人留彩蛋，原來是他！」Rooty 把咖啡放下：「今天起，Hex 正式登場。你不能再只問『怎麼通』，還要問『誰能通、通過的是不是我該放行的』。」

## 學習目標

學完這章你能：

1. 用 CIA（Confidentiality、Integrity、Availability）與 vulnerability / exploit / threat / mitigation 描述任何資安事件。
2. 分辨常見攻擊（DoS/DDoS、spoofing、ARP poisoning、reconnaissance、malware、social engineering、密碼攻擊）打的是 CIA 的哪一塊。
3. 說明 MFA 的三類因素、AAA 三個 A 的差別、RADIUS 與 TACACS+ 的差異，以及 user awareness / training / physical access control 三種資安計畫要素。
4. 設定並驗證 port security（maximum、violation mode、sticky、aging、err-disabled 恢復）。
5. 設定並驗證 DHCP snooping（trusted/untrusted、binding table、rate limit、Option 82）。
6. 設定並驗證 Dynamic ARP Inspection（trust、validate、rate limit、ARP ACL），並看懂三種 err-disable 恢復原因。

## 對應 CCNA 200-301 考綱

編號採用 Cisco 公告的 200-301 v1.0 考綱（Security Fundamentals）；實際考試以 Cisco 官方最新版考綱為準。

- 5.1 Define key security concepts (threats, vulnerabilities, exploits, and mitigation techniques)
- 5.2 Describe security program elements (user awareness, training, and physical access control)
- 5.4 Describe security password policies elements, such as management, complexity, and password alternatives (multifactor authentication, certificates, and biometrics)
- 5.7 Configure and verify Layer 2 security features (DHCP snooping, dynamic ARP inspection, and port security)
- 5.8 Compare authentication, authorization, and accounting concepts

（各 lesson 的 `exam` 欄位：l01–l02 為 5.1；l03 為 5.2、5.4、5.8；l04–l09 為 5.7。5.3、5.5、5.6、5.9、5.10 分別在 ch10、ch09、ch12 等章處理。）

## 來源影片

| Day | 影片 ID | 標題 |
|---|---|---|
| 48 | `VvFuieyTTSw` | Security Fundamentals |
| 48 Lab | `EBs47-0ZD-A` | Kali Linux Demo（DHCP exhaustion 示範） |
| 49 | `sHN3jOJIido` | Port Security |
| 49 Lab | `zZwhrxKeGj8` | Port Security Lab |
| 50 | `qYYeg2kz1yE` | DHCP Snooping |
| 50 Lab | `YMom_e545H4` | DHCP Snooping Lab |
| 51 | `HwbTKaIvL6s` | Dynamic ARP Inspection |
| 51 Lab | `oLF2mbmYMAk` | Dynamic ARP Inspection Lab |

## 內容清單

- lessons/：01 CIA 與四個關鍵詞、02 攻擊類型地圖、03 密碼 / MFA / AAA / 資安計畫、04 Port Security 基礎、05 Port Security 進階、06 DHCP Snooping 概念、07 DHCP Snooping 設定、08 DAI 概念、09 DAI 設定
- challenges/：4 個（01 DHCP 位址池被吃光、02 Port Security 實作、03 DHCP Snooping + DAI 實作、04 攻擊與防禦配對）
- quiz.md：15 題
- boss.md：4 關（Hex 入侵）
- cheatsheet.md

## 預估時間

約 4–5 小時（lessons 約 2.5 小時、challenges 約 1.5 小時、quiz + boss 約 1 小時）。

## 前置章節

建議先完成 ch02（MAC、ARP）、ch05（VLAN、access / trunk 與 DTP）、ch10（DHCP、Syslog；本章大量用到 DHCP 的 DORA 流程與 `show ip dhcp binding`）。

## 事實查核紀錄

抽查 16 條宣稱。「逐字稿」指 `.sources/text/<影片ID>.txt`；「外部」指 web search 取得的 Cisco 官方文件。

| # | 宣稱 | 出處 |
|---|---|---|
| 1 | CIA 三項定義；沒有任何系統 100% 安全；window / rock / robber 比喻對應 vulnerability / exploit / threat | 逐字稿 `VvFuieyTTSw` |
| 2 | Worm 不需宿主程式、能自行擴散；virus 依附宿主程式；Trojan 偽裝成合法軟體；分類看「如何感染與擴散」 | 逐字稿 `VvFuieyTTSw` |
| 3 | RADIUS 為開放標準、UDP 1812/1813；TACACS+ 為 Cisco 專有、TCP 49；Cisco 的 AAA 伺服器是 ISE | 逐字稿 `VvFuieyTTSw` |
| 4 | 視網膜 + 指紋都屬 something you are，所以不是 MFA；徽章 + 密碼鎖是 have + know | 逐字稿 `VvFuieyTTSw` |
| 5 | DHCP 耗盡實驗：R1 位址池 254 中 253 被租走、每筆 binding 的 MAC 皆不同；受害 PC 自動取得 169.254.0.0/16，遮罩 255.255.0.0；`clear ip dhcp binding *` 後恢復 | 逐字稿 `EBs47-0ZD-A` |
| 6 | Port security 預設 max 1、violation shutdown、aging 0；`dynamic auto` 不能啟用，需先 `switchport mode access` | 逐字稿 `sHN3jOJIido`、`zZwhrxKeGj8` |
| 7 | 三種 violation mode：shutdown 關介面且只發一次訊息；restrict 每個違規 frame 記 log 並計數；protect 無 log 無計數 | 逐字稿 `sHN3jOJIido` |
| 8 | errdisable recovery 預設全部關閉，間隔預設 300 秒，cause 名稱 `psecure-violation`；先拔掉違規裝置再 `shutdown` / `no shutdown` | 逐字稿 `sHN3jOJIido` |
| 9 | Sticky 位址寫入 running-config、不會 age out、需存檔；MAC 表中顯示 static；Total 4 / Configured 1 / Sticky 3 時動態學到者為 3 | 逐字稿 `sHN3jOJIido` |
| 10 | Lab 中 SW2 Gi0/1 的 maximum 設 4，因為除了 3 台 PC 還會學到 SW1 的 MAC（CDP 訊息） | 逐字稿 `zZwhrxKeGj8` |
| 11 | DHCP snooping：預設全 untrusted；untrusted 口收到 OFFER / ACK / NAK 一律丟棄；DISCOVER / REQUEST 比對來源 MAC 與 CHADDR；RELEASE / DECLINE 比對 binding table | 逐字稿 `qYYeg2kz1yE` |
| 12 | Binding table 欄位含 MAC、IP、lease、VLAN、介面，不含預設閘道；rate limit 超標 err-disable，recovery cause 為 `dhcp-rate-limit` | 逐字稿 `qYYeg2kz1yE` |
| 13 | Option 82：啟用 snooping 後 Cisco 交換器預設會插入；untrusted 口收到帶 Option 82 的訊息預設丟棄；解法 `no ip dhcp snooping information option`（Lab 中實測 PC 拿不到 IP） | 逐字稿 `qYYeg2kz1yE`、`YMom_e545H4` |
| 14 | DAI：用 sender MAC + sender IP 比對 binding table（或 ARP ACL）；沒有全域啟用指令；untrusted 預設 15 pps、trusted 預設不限速；burst interval；`validate` 分行下會被覆蓋，要寫成同一行 | 逐字稿 `HwbTKaIvL6s` |
| 15 | Packet Tracer 在 trusted 口也顯示 15 pps，與 Cisco 文件及作者實機不符，屬模擬器差異，本教材以實機行為為準 | 逐字稿 `oLF2mbmYMAk` |
| 16 | 考綱 5.1、5.2、5.4、5.7、5.8 原文；DHCP snooping 的 syslog 格式 `%DHCP_SNOOPING-5-DHCP_SNOOPING_UNTRUSTED_PORT`、`%DHCP_SNOOPING-4-DHCP_SNOOPING_ERRDISABLE_WARNING`，以及 `show ip dhcp snooping` 的欄位文字 | 外部：Cisco 考綱 PDF、Cisco 文件 217055（見下） |

補充說明：

- 逐字稿沒有明講、但 challenge / boss 使用的 IOS syslog（`%SW_DAI-4-PACKET_RATE_EXCEEDED`、`%SW_DAI-4-DHCP_SNOOPING_DENY`、`%PM-4-ERR_DISABLE`）格式取自 Cisco 系統訊息文件的格式說明與社群文件實例；各平台與 IOS 版本的數字與細節可能略有不同，已在題目中避免依賴細節數值。
- MAC flooding（MAC 位址表被灌滿後交換器 flood 所有 frame）在影片 `sHN3jOJIido` 是以「耗盡攻擊的副作用」說明，並以 port security 限制 MAC 數量防禦；本章配對題採同樣說法。

### 外部來源

- Cisco CCNA 200-301 v1.0 考綱：https://learningcontent.cisco.com/documents/200-301-CCNA-v1.0.pdf
- Cisco：Operate and Troubleshoot DHCP Snooping：https://www.cisco.com/c/en/us/support/docs/ip/dynamic-host-configuration-protocol-dhcp-dhcpv6/217055-operate-and-troubleshoot-dhcp-snooping.html
- Cisco 系統訊息文件（SW_DAI PACKET_RATE_EXCEEDED 格式，第三方鏡像）：https://manualslib.com/manual/1506205/Cisco-3110.html?page=112
- Cisco 社群：SW_DAI-4-DHCP_SNOOPING_DENY 說明：https://community.cisco.com/t5/networking-documents/the-quot-sw-dai-4-dhcp-snooping-deny-quot-error-message-is/ta-p/3132652
