---
id: ch12-l11
title: 連上 Wi-Fi 的那一瞬間：802.11 訊息、Association 與三種 AP 架構
days: [56]
videos: [uX1h0F6wpBY]
exam: [1.1, 2.6, 2.7]
xp: 10
---

# 連上 Wi-Fi 的那一瞬間

## 故事鉤子

叮！你滑開手機點「連線」，不到一秒就上網了。但在那一瞬間，手機和 AP（Access Point，無線存取點）其實已經你來我往交換了好幾種訊息。Rooty 說：「看懂這些訊息，你就懂為什麼 Wi-Fi 跟有線網路不一樣。」

## 比喻

叮！連上 Wi-Fi 像**進入公司大樓**：先在大廳看有哪些公司的招牌（beacon / probe）→ 到櫃台出示證件（authentication）→ 領訪客證、登記樓層（association）→ 才能搭電梯上樓（傳送資料）。

> **比喻在此為止**：為了幫助理解，此處簡化了認證順序。實務上現代 WPA2／WPA3 網路的 802.11 authentication 只是形式上的 open 步驟，真正驗證密碼（PSK）或帳號憑證（802.1X）發生在 association 之後的 4-way handshake／EAP（見 L13、L14）。比喻中的「證件先查、再領訪客證」順序不要當成真實封包時序。

## 正式說明

### 802.11 訊框（frame）格式（高階概覽）

比 802.3 Ethernet frame 複雜，欄位會依 802.11 版本與訊息類型而有不同。

| 欄位 | 用途 |
|---|---|
| Frame Control（2 bytes） | 訊息類型與子類型 |
| Duration / ID | 通道預計被佔用多久，或 association 的識別 |
| Address 1–4 | 最多 4 個位址，**不是每種 frame 都用滿**：DA（Destination Address，最終目的）、SA（Source Address，原始來源）、RA（Receiver Address，直接接收者）、TA（Transmitter Address，直接傳送者） |
| Sequence Control | 重組分片（fragment）、移除重複 frame |
| QoS Control | QoS（Quality of Service，服務品質）優先順序 |
| HT Control | 802.11n 起新增（High Throughput；Wi-Fi 4 = HT，Wi-Fi 5 = VHT） |
| Frame Body | 被封裝的封包 |
| FCS（Frame Check Sequence） | 錯誤檢查（在 trailer） |

### 連線三階段（關聯流程，association）

要送資料前，客戶端（client／station）必須同時 **authenticated（已認證）+ associated（已關聯）**。

```
狀態 1：未認證、未關聯
   │  掃描（scanning）：找 AP
   │   ├ Active：client 送 Probe Request → AP 回 Probe Response
   │   └ Passive：client 聽 AP 定期廣播的 Beacon
   ▼
   Authentication（802.11 Open System 認證，形式上的步驟）
狀態 2：已認證、未關聯
   ▼
   Association Request → Association Response
狀態 3：已認證 + 已關聯 → 可以透過 AP 傳資料
```

> **實務補充**：Cisco 文件指出 open authentication 本質上是 NULL 認證，現代 WPA2／WPA3 真正的加密驗證發生在 association 之後（802.1X／EAP 或 4-way handshake）；完成前 AP 會阻擋除 802.1X 以外的 data frame。理解這點可避免實務抓封包時困惑，考試概念仍依三階段狀態作答。

### 三種 802.11 訊息類型

| 類型 | 用途 | 例子 |
|---|---|---|
| 管理訊框（**Management**） | 管理 BSS | Beacon（AP 定期廣播）、Probe（掃描）、Authentication、Association |
| 控制訊框（**Control**） | 控制對無線媒介的存取 | RTS（Request to Send）、CTS（Clear to Send）、ACK（Acknowledgement） |
| 資料訊框（**Data**） | 傳送真正的資料 | 資料 frame |

### 三種 AP 部署架構

#### 1. 自主型 AP（Autonomous AP）

- 每台 AP 是**獨立完整的系統**，不需要 **WLC（Wireless LAN Controller，無線區域網路控制器）**。
- **逐台設定**：console、Telnet/SSH、HTTP/HTTPS GUI。要設管理 IP。
- 無線電頻率（RF，Radio Frequency）參數（通道、發射功率）、安全政策、QoS 都**每台自己設**，沒有集中監控。
- 與交換器之間要用 **trunk**：一個 SSID（Service Set ID）對應一個 VLAN（Virtual LAN），管理流量也建議放在獨立 VLAN（例如 VLAN 99）。
- 流量路徑直接：同一 AP 的客戶之間，資料不用進有線網路。
- 缺點：VLAN 得拉過整個 LAN → 大型廣播網域（broadcast domain）、STP（Spanning Tree Protocol）會擋掉鏈路、增刪 VLAN 工作量大。**只適合小型網路。**
- 也可以操作 repeater、outdoor bridge、workgroup bridge 模式。

#### 2. 雲端管理型 AP（Cloud-based AP）

- 介於 autonomous 與 lightweight 之間：**仍是 autonomous AP，但由雲端集中管理**。代表：**Cisco Meraki**（用 Meraki dashboard 網站設定、監控）。
- 雲端只收**管理/控制流量**（RF、設定資訊）；使用者資料流量**直接**走有線網路，**不上雲**。

#### 3. 輕量型 AP（Lightweight AP，詳見下一課）

- 與 WLC 搭配，採**分離式 MAC 架構（split-MAC）**。

## 考試會怎麼考

1. **Probe Request 是哪種類型？** Management。RTS/CTS/ACK 是 Control。
2. **哪些 AP 類型是集中管理？（選兩個）** Lightweight（由 WLC 管）與 Cloud-based（由雲端管，如 Meraki）。
3. **Autonomous AP 與交換器之間用什麼連線？** Trunk（SSID 對應 VLAN，加管理 VLAN）。
4. **Cloud-based AP 的使用者資料會送到雲端嗎？** 不會，只有管理流量。
5. **陷阱**：Active scanning 是 client 送 Probe；Passive scanning 是 client 聽 Beacon。Authentication 完還不能傳資料，還要 association。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| Management frame | 管理訊框 | An 802.11 message type used to manage the BSS, such as beacon, probe, authentication and association. |
| Control frame | 控制訊框 | An 802.11 message type that controls access to the wireless medium, such as RTS, CTS and ACK. |
| Probe request | 探測請求 | A management frame a client sends during active scanning to discover available APs. |
| Beacon | 信標訊框 | A management frame an AP sends periodically to advertise its BSS; clients listen to it in passive scanning. |
| Association | 關聯 | The exchange after authentication that lets a station send traffic through the AP. |
| Autonomous AP | 自主型 AP | A self-contained AP that does not rely on a WLC and is configured individually. |
| Cloud-based AP | 雲端管理型 AP | An autonomous AP centrally managed from the cloud (for example Cisco Meraki); user data does not go to the cloud. |
| Lightweight AP | 輕量型 AP | An AP managed by a WLC using a split-MAC architecture and CAPWAP tunnels. |

## 記憶口訣

連線三部曲：**「找（Probe/Beacon）→ 認（Auth）→ 關（Assoc）」**。

## Check-in

**Q1.** Who sends an 802.11 Beacon frame, and which frame type does it belong to?
A. The client; Control frame
B. The AP periodically; Management frame
C. The WLC only; Data frame
D. The switch; Management frame

**Q2.** Why is a switch port connected to an autonomous AP typically configured as an 802.1Q trunk even if the AP advertises only one SSID?
A. Because CAPWAP requires a trunk port on every AP
B. To separate AP management traffic (for example, VLAN 99) from wireless client data traffic (for example, VLAN 10)
C. Because autonomous APs cannot use access ports at all
D. To disable Spanning Tree Protocol

**Q3.** In a Cisco Meraki cloud-based AP deployment, does normal user data traffic travel through the Meraki cloud servers?
A. Yes, all user traffic is tunneled to the cloud
B. No, only management and control traffic goes to the cloud; user data is forwarded directly onto the local wired network
C. Yes, unless FlexConnect is disabled
D. No, cloud-based APs do not connect to the cloud at all

<!-- AI-ONLY -->
**Q1 答案：B。** 中文大意：Beacon 訊框是誰送的？屬於哪種 802.11 訊框類型？由 AP 定期廣播給範圍內 client（供 passive scanning 探索用），屬於 **Management frame**。
**Q2 答案：B。** 中文大意：為什麼 autonomous AP 即使只有一個 SSID 也通常建議接 trunk？因為安全實務上會把 AP 的管理流量（如 VLAN 99）與無線使用者的資料流量（如 VLAN 10）分開在不同 VLAN，所以需要 trunk。
**Q3 答案：B。** 中文大意：Cisco Meraki 雲端管理型 AP 的使用者資料會送到 Meraki 雲端嗎？不會；只有設定、監控與 RF 管理控制流量上雲，使用者資料直接由 AP 轉送至本地有線網路。
<!-- /AI-ONLY -->

## 來源

- Cisco, Ascertain Methods for 802.11 WLAN and Fast-Secure Roaming on CUWN（open authentication 為 NULL 認證、association 後才進行 802.1X/EAP 與 4-way handshake） — https://www.cisco.com/c/en/us/support/docs/wireless-mobility/wireless-lan-wlan/116493-technote-technology-00.html （經 WebSearch 摘要確認）
- CCNA 200-301 v1.1 考綱 2.6（Cisco wireless architectures）、2.7（WLAN physical connections）— https://learningnetwork.cisco.com/s/ccna-exam-topics （經 WebSearch 摘要確認）。
