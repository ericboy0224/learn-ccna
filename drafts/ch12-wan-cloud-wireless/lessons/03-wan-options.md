---
id: ch12-l03
title: 跨城市的路：專線、MPLS 與上網方式
days: [53]
videos: [BW3fQgdf4-w]
exam: [1.2, 5.5]
xp: 10
---

# 跨城市的路：專線、MPLS 與上網方式

## 故事鉤子

叮！封包城要在另一座城市開分公司了。Rooty 問你：「兩棟大樓隔了 300 公里，網路線總不能自己拉過去吧？」今天你要認識**大人們租路的方法**：專線、MPLS，還有直接走網際網路。

## 比喻

叮！把 WAN 想成「宅配物流」：

- **專線（leased line）** = 你自己包下一條專用貨運專線，只有你的貨在跑，安全但超貴。
- **MPLS（Multiprotocol Label Switching）** = 大型物流公司的共用貨運網，每個客戶的貨箱貼不同顏色標籤，彼此不會混到。
- **Internet** = 一般公路，便宜、到處都有，但誰都能走，所以貴重物品要先裝進**上鎖的運鈔車（VPN，Virtual Private Network）**。

> 比喻在此為止：MPLS 的標籤是貼在封包上、在 ISP 內部用來決定轉發路徑，並在各 hop 被替換，不是「顏色分類」本身；專線的「專用」指整條線路只屬於你，並非實際上有一條私人公路貫穿兩地（見下方說明，中間仍經過 ISP）。

## 正式說明

### WAN 是什麼？

- **WAN（Wide Area Network，廣域網路）**：跨越大範圍（城市、國家）、把地理上分開的 LAN 連起來的網路。
- 雖然 Internet 本身也算 WAN，但一般說「公司的 WAN」是指**公司私有的連線**，把分公司、資料中心連起來。
- 這門課從「企業（客戶）」的角度看，不談 ISP 內部（那是 CCNP Service Provider 的範圍）。

### 輻射狀拓樸（hub-and-spoke）

中央站點叫 **hub**，其他分公司叫 **spoke**。優點（相對 full mesh）：容易集中管控，例如分公司之間的流量都送到資料中心的 firewall 檢查。

### 專線（Leased line）

- 兩個站點之間**專用的實體連線**，不共用、不接 Internet。
- 用**序列（serial）連線**，Layer 2 封裝是 **HDLC（High-Level Data Link Control）或 PPP（Point-to-Point Protocol）**，**不是 Ethernet**。
- 規格因地區而異：北美是 **T1、T2、T3**（T1 = 1.544 Mbps），歐洲等地是 **E1、E2、E3**。
- 缺點：**成本高、安裝時間長、速度比 Ethernet WAN 慢**，所以逐漸被 Ethernet 光纖取代。

### MPLS（Multiprotocol Label Switching）

- ISP 的 MPLS 網路是**共用基礎設施**，但用**標籤（label）**把不同客戶的流量隔開 → 形成 **MPLS VPN**。
- 標籤插在 Layer 2 header 與 Layer 3 header **之間**，所以常叫 **Layer 2.5** 協定。
- ISP 內部**依標籤轉發**，不是看目的 IP。

三種角色：

| 縮寫 | 全名 | 說明 |
|---|---|---|
| CE | Customer Edge | 客戶端路由器，**不需要跑 MPLS** |
| PE | Provider Edge | ISP 邊緣，連 CE，會加/拿掉標籤 |
| P | Provider (core) | ISP 核心，不直接連客戶 |

```
 [CE-A]──[PE1]──[P]──[P]──[PE2]──[CE-B]
  客戶     └──── ISP MPLS 網路 ────┘     客戶
```

兩種 MPLS VPN：

- **Layer 3 MPLS VPN**：CE 與 PE 之間做路由（例如 OSPF 鄰居關係，或客戶寫靜態路由指向 PE）。CE 的鄰居是 **PE**。
- **Layer 2 MPLS VPN**：ISP 網路對 CE **完全透明**，像一台大 Switch；兩台 CE 的 WAN 介面在**同一個子網**，CE 之間**直接**成為 OSPF 鄰居。

MPLS 站點的接入方式很多樣：Ethernet 光纖、4G/5G、**CATV（有線電視）**、甚至序列專線都行。

### 上網方式與備援

- **DSL（Digital Subscriber Line，數位用戶線路）**：走**電話線**，需要 **modem**（modulator-demodulator，調變解調器）。
- **有線電視網路（Cable Internet）**：走 **CATV 有線電視線**，需要 cable modem。
- 兩者的 modem 都可能內建在家用路由器。
- 企業重視連線可靠度，向 **ISP（Internet Service Provider，網際網路服務供應商）** 的四種接法：

| 名稱 | 連線方式 |
|---|---|
| Single homed | 1 條線接 1 個 ISP |
| Dual homed | **2 條線**接**同 1 個** ISP |
| Multihomed | **各 1 條線**接 **2 個** ISP |
| Dual multihomed | **各 2 條線**接 2 個 ISP（最強也最貴） |

## 考試會怎麼考

1. **MPLS 靠什麼轉發？** 標籤，不是目的 IP。
2. **哪種路由器不跑 MPLS？** CE。
3. **哪種 MPLS VPN 能讓 CE 之間直接建 OSPF 鄰居？** Layer 2 MPLS VPN（Layer 3 的鄰居對象是 PE）。MPLS 雖被稱為「Layer 2.5」協定（標籤在 L2 與 L3 header 之間），但**沒有**「Layer 2.5 MPLS VPN」這種選項。
4. **DSL 用什麼線？** 電話線；Cable 用 CATV 線。
5. **陷阱**：Dual homed ≠ Multihomed。看「ISP 的數量」：同一個 ISP 兩條線是 dual homed，**兩個 ISP** 才是 multihomed。專線是序列，封裝不是 Ethernet。

## Exam Keywords

| English term | 中文 | 一句英文定義（考試措辭） |
|---|---|---|
| WAN | 廣域網路 | Wide Area Network: a network that extends over a large geographic area to connect geographically separate LANs. |
| leased line | 專線 | A dedicated physical point-to-point link between two sites, using serial connections with HDLC or PPP encapsulation. |
| hub-and-spoke | 輻射狀拓樸 | A topology in which remote sites (spokes) each connect to a central site (hub). |
| MPLS | 多重協定標籤交換 | Multiprotocol Label Switching: forwards traffic in the provider network based on labels instead of the destination IP address. |
| CE / PE / P router | 客戶邊緣／供應商邊緣／供應商核心路由器 | CE is the customer edge router, PE is the provider edge router that connects to customers, and P is a provider core router that does not connect to customers. |
| Layer 3 MPLS VPN | 第三層 MPLS VPN | A service in which CE and PE routers peer using a routing protocol (or static routes pointing to the PE). |
| Layer 2 MPLS VPN | 第二層 MPLS VPN | A service in which the provider network is transparent and acts like a big switch, so CE routers peer directly with each other. |
| single homed / dual homed / multihomed / dual multihomed | 單／雙／多／雙多 homed | Connection options by number of links and ISPs: 1 link to 1 ISP, 2 links to 1 ISP, 1 link to each of 2 ISPs, and 2 links to each of 2 ISPs. |

## 記憶口訣

- 4 個 homed：**「單、雙、多、雙多」**，看「幾條線 × 幾個 ISP」：1×1、2×1、1×2、2×2。
- MPLS 邊緣：**C**ustomer、**P**rovider **E**dge，**P** 在中間不見客。

## Check-in

**Q1.** A company orders two separate WAN links that both connect to the **same** Internet Service Provider (ISP). Which ISP connectivity design is this?
A. Single homed　B. Dual homed　C. Multihomed　D. Dual multihomed

**Q2.** In a Layer 3 MPLS VPN deployment, which router does the Customer Edge (CE) router form an OSPF routing adjacency with?
A. Another CE router directly across a transparent switch
B. The Provider Edge (PE) router
C. The Provider (P) core router
D. The local access switch

**Q3.** What is the bandwidth of a North American T1 leased line?
A. 1.544 Mbps　B. 2.048 Mbps　C. 44.736 Mbps　D. 100 Mbps

<!-- AI-ONLY -->
**Q1 答案：B。** 中文大意：公司向同一家 ISP 租用兩條線路，這屬於哪種連線設計？兩條線接同一個 ISP 稱為 dual homed；接兩個不同 ISP 各一條才叫 multihomed；接兩個 ISP 各兩條叫 dual multihomed。
**Q2 答案：B。** 中文大意：在 Layer 3 MPLS VPN 中，CE 路由器會與誰建立 OSPF 鄰居關係？CE 與 PE（Provider Edge）交換路由；若是 Layer 2 MPLS VPN，ISP 網路對 CE 透明，CE 之間才會直接成為鄰居。
**Q3 答案：A。** 中文大意：北美 T1 專線的速率是多少？T1 為 1.544 Mbps（2.048 Mbps 是歐洲 E1；44.736 Mbps 是 T3）。
<!-- /AI-ONLY -->

## 來源

- CCNA 200-301 v1.1 考綱 1.2.d（WAN）— https://learningnetwork.cisco.com/s/ccna-exam-topics （經 WebSearch 摘要確認）
- Cisco MPLS VPN（CE／PE／P、L2 vs L3 MPLS VPN）與 WAN 基礎（T1/E1、HDLC/PPP、single/dual/multihomed）— https://www.cisco.com/ （經 WebSearch 摘要確認，原文未直接開啟）。
