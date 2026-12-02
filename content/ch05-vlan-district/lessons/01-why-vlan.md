---
id: ch05-l01
title: 為什麼需要 VLAN：LAN、廣播域與「隔牆不隔音」
days: [16]
videos: [cjFzOnm6u1g]
exam: [1.13, 2.1]
xp: 10
---

## 故事鉤子

封包城新蓋的「住宅區」一棟大樓住了工程部、人資部、業務部。結果工程部有人喊一聲「誰有 10.0.0.5？」（其實就是 ARP 廣播），整棟樓的電腦全被吵醒，人資部連薪資系統都開始卡。Rooty 一臉無奈：「他們共用同一個走廊，什麼都聽得到。」叮！Switchy 舉手：「那我們幫每個部門砌一道『看不見的牆』吧！」

## 比喻

把交換器想成一間**大通鋪宿舍**：有人在走廊大喊（廣播），全宿舍都聽到。VLAN 就是在宿舍裡用**隔音布幕**把房間分成三區——喊話只在自己那一區傳開。人還是睡同一棟樓（同一台實體交換器），但聲音不再亂竄。

（比喻在此為止：真實的 VLAN 不是實體布幕，而是交換器軟體裡「每個埠屬於哪個 VLAN」的對照表；而且宿舍的聲音是大家都聽得到，交換器對「已知目的地的單播」本來就只轉給單一埠，只有廣播與未知單播才會洪水式擴散。）

## 正式說明

先釐清兩個詞（括號為第一次出現的英文考試用語）：

- **區域網路（LAN, Local Area Network）**：本課沿用考試常見的精確說法：「**一個廣播域（broadcast domain）**」。
- **廣播域（broadcast domain）**：一個裝置送出廣播 frame（目的 MAC 為 `FFFF.FFFF.FFFF`）後，所有會收到它的裝置集合。

判斷方式很簡單：

- **交換器（switch）**收到廣播 → 從**除了進來那個以外的所有埠**洪水式轉發（flood）。
- **路由器（router）**不會把 Layer 2 廣播轉發出去。所以**路由器的每個介面各自是一個廣播域的邊界**。

```
 PC1 ─┐                       PC3 ─┐
 PC2 ─┴─ SW1 ── R1 Gi0/0     PC4 ─┴─ SW2 ── R1 Gi0/1
      [廣播域 A]                    [廣播域 B]

 R1 Gi0/2 ════ R2 Gi0/0    ← 兩台路由器之間的連線：[廣播域 C]
```

（一台路由器的每個介面，連同它後面接的所有設備，各自構成一個廣播域；兩台路由器之間的點對點連線也算一個。）

**為什麼不能全部塞在同一個 LAN？**

1. **效能**：廣播與「未知單播（unknown unicast）」（交換器的 MAC 位址表裡找不到目的 MAC，只好 flood）會打擾所有人。
2. **安全**：同一個 LAN 的 PC 可以**直接**互通，不經路由器，路由器上的存取控制管不到它們。

**只切子網（IP 層）夠嗎？** 不夠。就算把工程/人資/業務切成三個子網，只要它們接在同一台沒設 VLAN 的交換器上，廣播還是會洪水式到處跑——因為**交換器轉發 frame 時只看 Layer 2（MAC），不會因為你規劃了不同子網就分開轉發**。

**虛擬區域網路（VLAN, Virtual LAN）** 的解法：在交換器上，**以「介面」為單位**指定 VLAN。

- 同一個 VLAN 的埠 = 一個獨立的廣播域。
- 廣播與未知單播只會在**同 VLAN 的埠**之間轉發。
- Layer 2 交換器不會把 frame 從 VLAN 10 直接轉到 VLAN 30，即使兩台 PC 在同一個子網也一樣。
- 不同 VLAN 要互通，**必須經過 Layer 3 裝置（路由器或 Layer 3 交換器）**，這叫 **VLAN 間路由（inter-VLAN routing）**（後面 lesson 會教）。
- 每個 VLAN 在交換器上各自有獨立的 MAC 位址學習（MAC address table 的每筆紀錄都帶有 VLAN）。

典型規劃：一個 VLAN 對應一個子網，例如（已用 `python3 -I` 驗算）：

| VLAN | 部門 | 子網 | 閘道（最後一個可用 IP） |
|---|---|---|---|
| 10 | ENGINEERING | 10.0.0.0/26 | 10.0.0.62 |
| 20 | HR | 10.0.0.64/26 | 10.0.0.126 |
| 30 | SALES | 10.0.0.128/26 | 10.0.0.190 |

「一個 VLAN 對應一個子網」是最常見的設計慣例，不是協定強制。

## 考試會怎麼考

1. 「LAN 的精確定義」＝一個廣播域；數圖中有幾個廣播域（路由器每個介面、每個 VLAN 各算一個，兩台路由器之間的連線也算一個）。
2. VLAN 的兩大目的：**效能（減少廣播）** 與 **安全（隔離流量）**。
3. 陷阱：**切了子網 ≠ 切了廣播域**。沒有 VLAN，同一台交換器上的三個子網仍是同一個 Layer 2 廣播域。
4. 陷阱：交換器**不會**在不同 VLAN 之間轉發 frame；VLAN 之間一定要靠 Layer 3 設備。
5. VLAN 是「**以介面為單位**」設定在交換器上的，不是設在 PC 上。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| broadcast domain | 廣播域 | The group of devices that receive a broadcast frame sent by any one member. |
| LAN (Local Area Network) | 區域網路 | A single broadcast domain. |
| VLAN (Virtual LAN) | 虛擬區域網路 | A logical Layer 2 broadcast domain created on switch interfaces. |
| flood | 洪水式轉發 | A switch sends a frame out all ports except the one it arrived on. |
| unknown unicast | 未知單播 | A unicast frame whose destination MAC is not in the MAC address table, so it is flooded. |
| inter-VLAN routing | VLAN 間路由 | Forwarding traffic between different VLANs using a Layer 3 device. |

## 記憶口訣

**「路由器擋廣播，VLAN 切廣播。」** —— 一條 VLAN = 一個廣播域 = 通常一個子網。

## Check-in

**Q1.** A switch has 12 ports: 4 in VLAN 10, 4 in VLAN 20 and 4 in VLAN 30. No other devices or trunks are connected. A PC in VLAN 20 sends a broadcast. How many switch ports (excluding the sending port) forward that broadcast to an attached device?

A. 3　B. 4　C. 11　D. 12

**Q2.** An engineer places the Engineering and Sales departments in different IP subnets, but both connect to the same switch with all ports in the default VLAN. Which statement is true?

A. Broadcasts from Engineering are not seen by Sales because the subnets differ
B. Engineering and Sales are still in the same Layer 2 broadcast domain
C. The switch routes traffic between the two subnets automatically
D. Each subnet becomes its own collision domain and broadcast domain

**Q3.** Which two are benefits of using VLANs? (Choose two.)

A. The switch can route between VLANs without any Layer 3 function
B. Unnecessary broadcast traffic is reduced
C. Traffic from different departments is separated, improving security
D. Each switch needs fewer physical ports

<!-- AI-ONLY -->
**Q1 答案**：A。VLAN 20 共 4 個埠，扣掉送出者自己的埠 = 3 個。其他 VLAN 的埠不會收到。
中文大意：12 埠交換器分成三個 VLAN，VLAN 20 的 PC 送廣播，有幾個埠會轉發？

**Q2 答案**：B。子網是 Layer 3 的概念；沒有 VLAN 時所有埠在同一個廣播域，廣播照樣 flood 到所有埠。A 錯（交換器不看 IP 子網）；C 錯（Layer 2 交換器不做路由）；D 錯（沒有 VLAN 時整台交換器是同一個廣播域）。
中文大意：兩個部門用不同子網但都在預設 VLAN，哪個敘述正確？

**Q3 答案**：B、C。A 錯（跨 VLAN 要 Layer 3 設備）；D 無關（VLAN 不會減少實體埠需求，是用同一台交換器分隔多個 LAN）。
中文大意：VLAN 的兩個好處（選兩個）。

答錯補救：先問「廣播 frame 的目的 MAC 是什麼？交換器轉發時看 IP 嗎？」再用「通鋪宿舍加隔音布幕」重講，並提醒比喻的限制。
<!-- /AI-ONLY -->

## 來源

- 廣播域、VLAN 的定義與兩個目的、考試用語：逐字稿 cjFzOnm6u1g；考綱 1.13（Describe switching concepts：MAC learning and aging、frame switching、frame flooding、MAC address table）與 2.1、2.2 的編號來自 Cisco Press 官方認證指南章節目錄與 Cisco 學習內容的 CCNA 考綱 PDF（只能從搜尋結果確認標題，細項編號以官方考綱頁面為準）— https://learningcontent.cisco.com/documents/200-301-CCNA-v1.0.pdf ；https://www.oreilly.com/library/view/ccna-200-301-official/9780138229856/ch08.xhtml
- 子網計算：以 `python3 -I` 與 `ipaddress` 驗算。
