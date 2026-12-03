---
id: ch12-l01
title: 城市怎麼蓋？Two-Tier、Three-Tier 與 Spine-Leaf
days: [52]
videos: [PvyEcLhmNBk]
exam: [1.2]
xp: 10
---

# 城市怎麼蓋？LAN 架構三大流派

## 故事鉤子

叮！實習生，封包城的分公司越開越多，Rooty 把一張空白的城市規劃圖拍在你桌上：「接下來不用你設定指令，我要你先學會『看懂別人怎麼蓋』。路徑，永遠要先問下一跳在哪；但蓋城市，要先問**分幾層**。」

## 比喻

叮！把整個園區網路想成一棟大型購物中心：

- **接入層（Access layer）** = 每間店面的收銀台，客人（PC、印表機、AP）直接在這裡刷卡進場。
- **分發層（Distribution layer）** = 每一層樓的服務台，收攏整層店面的人流，還負責「這是室內還是要走到馬路上」的分界。
- **核心層（Core layer）** = 購物中心外圍的高速環狀道路，只管車子（封包）飛快過去，不停下來檢查任何人的包包。

> 比喻在此為止：真實網路的三層是「設備角色」，不是樓層高低；小型網路可以只有兩層，Core 的工作由 Distribution 兼任。

## 正式說明

### 先學三個「連線形狀」名詞

| 名詞 | 意思 | 例子 |
|---|---|---|
| 星狀（star topology） | 很多設備連到**同一台**中央設備 | 一堆 PC 插同一台 Switch |
| 全網狀（full mesh） | **每台**都跟**每台**直連 | 6 台路由器兩兩互連 |
| 部分網狀（partial mesh） | 有些直連、有些沒有 | 兩台 Distribution 各連所有 Access，但 Access 之間不互連 |

真實網路常常把它們混在一起，叫混合拓樸（hybrid topology）。

### 兩層式（Two-tier）= 收合核心（Collapsed Core）

只有 **Access + Distribution** 兩層。因為把 Core 的工作「收」進 Distribution，所以叫 **collapsed core**，這時 Distribution 有時也叫 core-distribution。適合中小型園區。

```
              (Internet / WAN)
              |            |
           [ D1 ]=======[ D2 ]      D1─D2：Layer 3
           /    \      /    \
      [ A1 ]     \    /     [ A2 ]   Access↔Distribution：Layer 2
       |  |       X          |  |
      PC  AP    (交叉連線)    PC  AP
```

重點特性：

- **Access 層**：終端裝置接這裡。常做 **QoS（Quality of Service，服務品質）** marking（越早標記越好）、port security、**DHCP snooping**、**DAI（Dynamic ARP Inspection）** 等安全功能；若接 **AP（Access Point，無線基地台）** 或 IP 電話，連接埠會開 **PoE（Power over Ethernet，乙太網路供電）**。
- **Distribution 層**：匯聚（aggregate）所有 Access 的上行線路，**通常是 Layer 2 與 Layer 3 的分界**。Access↔Distribution 通常是 Layer 2（所以有 **STP**，Spanning Tree Protocol），終端的預設閘道通常是 Distribution 上的 **SVI**（Switch Virtual Interface），並常搭配 **FHRP（First Hop Redundancy Protocol）** 如 **HSRP（Hot Standby Router Protocol）** / **VRRP（Virtual Router Redundancy Protocol）** 做備援。Distribution 之間、Distribution 到 Internet/WAN 是 Layer 3（跑 **OSPF**〈Open Shortest Path First〉之類）。「通常」是因為這是常見設計，不是絕對規則。Distribution 又叫 **aggregation layer**。

### 三層式（Three-tier）

當 Distribution 一多（例如園區有很多棟大樓／很多個 Distribution 區塊；多少個才該加 Core 沒有 Cisco 官方硬性門檻，常見經驗是超過 3 個左右），彼此全連的線路會暴增，不好擴充。解法：在 Distribution 上方加一個 **核心層（Core layer）**，每個 Distribution 只要連到 Core 就好。

- Core 的目標是 **速度**（fast transport）：只做快速轉發，**避免** QoS marking/classification、安全功能等耗 CPU 的操作。
- Core 的連線**全部是 Layer 3**，**絕對沒有 STP**。
- Core 是骨幹，**設備與線路都要備援**。
- Core 連 Internet 路由器；其他 Distribution/Access 區塊也都接到 Core。

```
                  [ C1 ]====[ C2 ]            ← Core（全 L3，只求快）
                 /  |  \    /  |  \
             [D1] [D2] [D3] ...                ← Distribution（L2/L3 分界）
              |    |    |
            [A1]  [A2]  [A3]                   ← Access（終端、QoS、安全、PoE）
```

### 脊葉式（Spine-leaf，又叫 Clos architecture）

專為 **資料中心（data center，放一堆伺服器與網路設備的專用機房）** 設計。

為什麼不再用傳統三層？因為虛擬化讓應用程式散在多台伺服器上，**east-west（東西向，伺服器之間）** 流量暴增；傳統三層偏向 **north-south（南北向，往上到 Core/Internet）**，東西向會塞車、延遲還會因路徑不同而忽大忽小。

四條鐵則：

1. **每台 Leaf 連每台 Spine**（所以每台 Spine 也連到每台 Leaf）。
2. **Leaf 不連 Leaf**，**Spine 不連 Spine**。
3. **終端（伺服器）只接 Leaf**。
4. 流量路徑在多個 Spine 之間隨機分擔負載；接在不同 Leaf 的任兩台伺服器之間，hop 數相同（接同一台 Leaf 的 hop 更少）→ **延遲一致**。

```
      [S1]    [S2]    [S3]
      / | \  / | \  / | \
   [L1]  [L2]  [L3]  [L4]
    |      |     |     |
  Server Server Server Server
```

要擴充？多加一台 Leaf 連上所有 Spine 就好。

> ECMP、VXLAN 等 Spine-Leaf 的進階細節不在本課範圍。

### 小型辦公室／家庭辦公室（SOHO，Small Office / Home Office）

小公司或你家的網路。一台 **wireless router（家用路由器）** 全包：Router + Switch + 簡易 Firewall + Wireless AP，有時連 modem 也包。企業則是把這些功能拆成獨立設備。

## 考試會怎麼考

1. **L2/L3 分界在哪？** → Distribution。
2. **Core 層不該有什麼？** → STP、QoS marking、複雜安全功能（Core 全是 L3、只求快）。
3. **PoE 在哪一層？** → Access（AP、IP 電話、IP 攝影機接這裡）。
4. **Spine-Leaf 哪個連線是錯的？** → Leaf 連 Leaf、Spine 連 Spine 都不對。
5. **陷阱**：Two-tier = collapsed core，**不是**「沒有 Core 所以少了功能」，而是 Distribution 身兼二職；「north-south vs east-west」別搞反：伺服器對伺服器是 east-west。

## Exam Keywords

| English term | 中文 | 一句英文定義（考試措辭） |
|---|---|---|
| access layer | 接入層 | The layer that end hosts connect to; typically provides QoS marking, port security, DHCP snooping, DAI and PoE. |
| distribution layer | 分發層／匯聚層 | The layer that aggregates access layer connections and serves as the boundary between Layer 2 and Layer 3. |
| core layer | 核心層 | The high-speed backbone that connects distribution layers; all connections are Layer 3 with no STP, and it avoids CPU-intensive features. |
| collapsed core | 收合核心（兩層式） | A two-tier design in which the core and distribution layers are combined into one layer. |
| spine-leaf | 脊葉式（Clos） | A two-tier data center design in which every leaf connects to every spine, leaves never connect to leaves, and servers connect only to leaves. |
| east-west traffic | 東西向流量 | Traffic between servers within the data center, as opposed to north-south traffic that goes up toward the core or Internet. |
| SOHO | 小型／家庭辦公室 | A small network in which a single wireless router provides routing, switching, firewall and wireless access functions. |
| PoE | 乙太網路供電 | Power over Ethernet: delivers power to devices such as IP phones and access points over the Ethernet cable. |

## 記憶口訣

- 三層：**A-D-C = 「愛(A)地(D)球(C)」**，由下往上。
- Spine-Leaf：**「脊不連脊、葉不連葉、葉葉連脊、伺服器掛葉」**。
- Core 只有一個字：**快**。

## Check-in

**Q1.** An organization deploys 12 IP phones and 4 wireless access points on a new floor. Which campus LAN layer typically provides Power over Ethernet (PoE) ports for these endpoints?
A. Core layer　B. Distribution layer　C. Access layer　D. WAN edge

**Q2.** Which function should be **avoided** in the core layer of a three-tier enterprise campus architecture?
A. High-speed Layer 3 routing
B. Spanning Tree Protocol (STP)
C. Redundant links and devices
D. Fast packet forwarding

**Q3.** In a data center spine-leaf topology, which statement is true?
A. Leaf switches connect directly to adjacent leaf switches
B. Spine switches connect in a full mesh with each other
C. Every leaf connects to every spine, and servers connect only to leaf switches
D. Servers connect directly to spine switches for lower latency

<!-- AI-ONLY -->
**Q1 答案：C。** 中文大意：新樓層要接 12 支 IP 電話與 4 台 AP，哪一層通常負責提供 PoE 供電？終端設備（PC、IP 電話、AP）皆接在 Access 層，因此 PoE、port security、QoS marking 等都部署在 Access 層。
**Q2 答案：B。** 中文大意：三層式架構的 Core 層應該避免哪一項功能？Core 層只追求高速轉送，全部採 Layer 3 連線，不應跑 STP，也應避免 QoS marking 或複雜安全過濾等耗資源的工作。
**Q3 答案：C。** 中文大意：在資料中心 spine-leaf 拓樸中，哪項敘述正確？鐵則為每台 leaf 連到每台 spine、leaf 不連 leaf、spine 不連 spine、伺服器只接在 leaf 上。
<!-- /AI-ONLY -->

## 來源

- CCNA 200-301 v1.1 考綱 1.2（Two-tier、Three-tier、Spine-leaf、SOHO）與 1.1.h（PoE）— https://learningnetwork.cisco.com/s/ccna-exam-topics （經 WebSearch 摘要確認）
- Cisco Campus LAN and Wireless LAN Design Guide（Three-tier、Collapsed Core 概念；「>3 個 Distribution 區塊才加 Core」未找到官方硬性規定，僅作經驗法則）與 Cisco Data Center Spine-and-Leaf Architecture 白皮書 — https://www.cisco.com/ （經 WebSearch 摘要確認，原文未直接開啟）。
