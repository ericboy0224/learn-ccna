---
id: ch12-l12
title: 一個大腦管一千隻手：WLC、CAPWAP 與 Split-MAC
days: [56]
videos: [uX1h0F6wpBY]
exam: [1.1, 2.6, 2.7, 2.8]
xp: 10
---

# 一個大腦管一千隻手：WLC 與 Lightweight AP

## 故事鉤子

叮！封包城的大樓長到 40 層、裝了 800 台 AP（Access Point，無線存取點）。Rooty 遞給你一台設備：「你想一台台登入去改通道嗎？不想的話，認識一下 **WLC（Wireless LAN Controller，無線區域網路控制器）**。」

## 比喻

叮！Autonomous AP 像 800 家**各自為政的小商店**，老闆各自決定營業時間。Lightweight AP + WLC 像**連鎖超商**：店員（AP）只負責收銀與迎客（收發無線訊號），總部（WLC）統一決定促銷、排班、安全規範。

> **比喻在此為止**：超商店員與總部是靠電話與公文聯絡；AP 與 WLC 則是靠 CAPWAP 隧道，而且**所有 client 資料流量**（在 Local 模式下）都要穿過這條隧道送到 WLC，不只是「請示」而已。另外，隧道斷線時還能本地轉發的是 FlexConnect 模式的 AP；商店比喻裡沒有對應的概念。

## 正式說明

### 分離式 MAC 架構（split-MAC）

AP 的工作被**分成兩半**：

| Lightweight AP（即時工作） | WLC（管理工作） |
|---|---|
| 收發 RF（Radio Frequency，無線電頻率）訊號 | RF 管理（通道、功率） |
| 加密／解密 | 安全與 QoS（Quality of Service）管理 |
| 發送 beacon、probe | Client 認證、association、roaming 管理 |

- WLC 也負責**集中設定 AP**，不用再逐台登入 CLI。
- WLC 與 AP **以數位憑證（X.509 標準，與網站使用的憑證同一標準）互相認證**，防止惡意 AP 加入。

### CAPWAP 與兩條隧道（tunnel）

AP 與 WLC 之間用 **CAPWAP（Control And Provisioning of Wireless Access Points）**，它源自舊協定 LWAPP（Lightweight Access Point Protocol）。每台 AP 與 WLC 之間建立兩條隧道：

| 隧道 | UDP（User Datagram Protocol）port | 用途 | 預設加密？ |
|---|---|---|---|
| **Control** | **5246** | 設定與管理 AP | **是** |
| **Data** | **5247** | 傳送所有 wireless client 的資料 | **否**（可用 **DTLS** 加密） |

> **DTLS（Datagram Transport Layer Security）**基本上就是 TLS（Transport Layer Security）的 UDP 版本。

重要特色：所有 client 流量**一定先進隧道送到 WLC**，再由 WLC 送上有線網路；**連同一個 AP 底下的兩個 client 互傳也要繞到 WLC 再回來**。

```
Lightweight（split-MAC）            Autonomous（local-MAC）
 PC ~~ [AP] ══CAPWAP══ [WLC]         PC ~~ [AP] ── trunk ── [SW]
        │ access port    │ trunk              （AP 自己對應 SSID↔VLAN）
        [SW]─────────────┘
```

- Lightweight AP 接**交換器的 access port** 就夠；**WLC** 才需要 **trunk** 連到有線網路（由 WLC 負責 SSID↔VLAN 對應）。

### Split-MAC 的好處

- **擴充性（scalability）**：數千台 AP 也能管。
- **動態通道指派（dynamic channel assignment）**：WLC 自動為每台 AP 選通道。
- **自動設定發射功率（transmit power）**。
- **自我修復覆蓋（self-healing coverage）**：某台 AP 掛了，WLC 提高鄰近 AP 的功率補洞。
- **無縫漫遊（seamless roaming）**、**客戶端負載平衡（client load balancing）**（把 client 分配到負載較輕的 AP）。
- 集中管理安全與 QoS，政策一致。

### 輕量型 AP（lightweight AP）的工作模式

| 模式 | 有提供 BSS 給 client？ | 說明 |
|---|---|---|
| **本地模式（Local）** | 是 | 預設的標準模式 |
| **FlexConnect** | 是 | 與 WLC 的隧道斷線時，可**本地轉發**（像 autonomous AP） |
| **Sniffer** | 否 | 抓 802.11 frame 送給 Wireshark 等軟體 |
| **Monitor** | 否 | 偵測**流氓設備（rogue）**，可送 de-authentication 訊息把它踢掉 |
| **Rogue detector** | 否 | **不使用 radio**，只聽有線網路的 ARP（Address Resolution Protocol），配合 WLC 提供的名單找 rogue |
| **SE-Connect** | 否 | 全頻道 RF 頻譜分析，找干擾源（配合 Cisco Spectrum Expert） |
| **Bridge/Mesh** | 視情況 | 站點間橋接、AP 之間組 mesh |
| **Flex+Bridge** | | Bridge/Mesh 加上 FlexConnect |

> 不必背整個清單，記得每個模式的用途即可。

### WLC 的四種部署模型（deployment model，只用於 split-MAC）

| 模型 | WLC 在哪 | 約可支援 AP 數 | 適用 |
|---|---|---|---|
| **Unified（統一式）** | 獨立硬體設備，放在網路中心 | **約 6000** | 大型企業園區 |
| **Cloud-based** | 跑在伺服器上的 **VM（virtual machine，虛擬機）**（通常是資料中心的私有雲） | 約 3000 | |
| **Embedded（內嵌式）** | 整合在**交換器**內 | 約 200 | 較小園區 |
| **Cisco Mobility Express** | 整合在某台 **AP** 內 | 約 100 | 小型分公司 |

> 陷阱：這裡的「cloud-based」只是**WLC 放在雲端（VM）**，AP 仍是 lightweight；跟上一課 Meraki 的「cloud-based AP」不是同一件事。

## 考試會怎麼考

1. **CAPWAP 的 control / data 埠？** UDP 5246 / UDP 5247；control 預設加密、data 預設不加密（DTLS）。
2. **哪種 AP 使用 CAPWAP？** Lightweight。
3. **FlexConnect 的用途？** WLC 隧道斷線時，AP 還能本地轉發流量。
4. **哪個 WLC 部署支援最多 AP？** Unified（約 6000）。
5. **陷阱**：Lightweight AP 接 access port，WLC 才接 trunk；Cloud-based AP（Meraki）與 Cloud-based WLC 完全不同。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| Split-MAC architecture | 分離式 MAC 架構 | Real-time AP functions stay on the lightweight AP while management functions are handled by the WLC. |
| CAPWAP | 無線存取點控制與配置協定 | The protocol a lightweight AP uses to build a control tunnel (UDP 5246) and a data tunnel (UDP 5247) to the WLC. |
| DTLS | 資料報傳輸層安全 | The UDP version of TLS that can encrypt the CAPWAP data tunnel, which is not encrypted by default. |
| FlexConnect | FlexConnect 模式 | A lightweight AP mode that can switch traffic locally if the tunnels to the WLC go down. |
| Local mode | 本地模式 | The default lightweight AP mode, in which the AP offers a BSS for clients. |
| Unified WLC | 統一式 WLC | A hardware WLC appliance in a central location, supporting up to about 6000 APs. |
| Cloud-based WLC | 雲端部署 WLC | A WLC running as a VM on a server, usually in a private cloud, supporting up to about 3000 APs. |
| Cisco Mobility Express | Cisco Mobility Express | A WLC function embedded in an AP, suited to small branch offices with up to about 100 APs. |

## 記憶口訣

- 5246 = **C**ontrol（先 5246 控制，再 5247 資料，「**二四六控制，二四七資料**」）。
- WLC 容量由大到小：**U-C-E-M**（Unified 6000 → Cloud 3000 → Embedded 200 → Mobility Express 100）。

## Check-in

**Q1.** Which UDP port does the CAPWAP **data** tunnel use between a lightweight AP and a WLC, and is it encrypted by default?
A. UDP 5246; encrypted by default
B. UDP 5247; not encrypted by default (can optionally use DTLS)
C. TCP 5247; encrypted by default
D. UDP 5246; not encrypted by default

**Q2.** Two wireless laptops are associated with the **same** lightweight AP operating in default **Local** mode. When Laptop A sends traffic to Laptop B, what path does the traffic take?
A. Switched locally inside the AP without leaving the AP
B. Sent through the CAPWAP data tunnel to the WLC, and then sent back to the AP for delivery to Laptop B
C. Sent directly from Laptop A to Laptop B over IBSS
D. Dropped unless FlexConnect is enabled

**Q3.** A small branch office wants centralized wireless management for 15 APs with minimal extra hardware (no separate WLC appliance or server). Which WLC deployment model fits best?
A. Unified WLC (up to ~6000 APs)
B. Cloud-based WLC VM (up to ~3000 APs)
C. Cisco Mobility Express (WLC function embedded in an AP, up to ~100 APs)
D. Autonomous APs configured individually

<!-- AI-ONLY -->
**Q1 答案：B。** 中文大意：CAPWAP 資料隧道使用哪個 UDP 埠？預設有加密嗎？依 RFC 5415，CAPWAP Control 隧道用 UDP 5246（預設 DTLS 加密），**Data 隧道用 UDP 5247（預設不加密，可選啟用 DTLS）**。
**Q2 答案：B。** 中文大意：連在同一個 Local 模式 lightweight AP 底下的兩台筆電互傳資料，流量會經過哪裡？在預設的 split-MAC Local 模式下，所有使用者資料都先經 CAPWAP data 隧道送到 WLC，再由 WLC 轉回 AP 送給目的端。
**Q3 答案：C。** 中文大意：小型分公司有 15 台 AP，想用最少額外硬體做到無線集中管理，最適合哪種 WLC 部署？**Cisco Mobility Express**（將 WLC 功能內建在其中一台 AP 內，支援約 100 台 AP）。
<!-- /AI-ONLY -->

## 來源

- IETF RFC 5415：Control And Provisioning of Wireless Access Points (CAPWAP) Protocol Specification（UDP 5246 Control / DTLS、UDP 5247 Data）— https://www.rfc-editor.org/rfc/rfc5415 （經 WebSearch 摘要確認，原文未直接開啟）
- Cisco Wireless LAN Controller 部署模型（Unified ~6000、Cloud ~3000、Embedded ~200、Mobility Express ~100）與 AP 模式（Local、FlexConnect、Monitor、Sniffer、Rogue Detector、SE-Connect、Bridge/Mesh）— https://www.cisco.com/ （經 WebSearch 摘要確認，各型號實際上限依產品型錄為準）。
