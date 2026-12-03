---
id: ch07-l06
title: OSPF 總覽：LSA、LSDB 與 Area
days: [26]
videos: [pvuaoJ9YzoI]
exam: [3.4]
xp: 10
---

# OSPF 總覽：LSA、LSDB 與 Area

## 故事鉤子

Rooty 在牆上拉下一張巨大的城市地圖：「前面你聽到的是『謠言式路由』，現在換成『每台路由器都握有同一張全市地圖』。這是 CCNA 唯一點名要你**設定**的動態路由協定：OSPF。」Switchy 小聲說：「所以這章接下來三天都是 OSPF 啦。」

## 比喻

叮！Switchy 說，OSPF 像全市「共用地圖大會」：每個路口警察把自己路口的資訊（我連到哪些路、路況如何）寫在便條紙上（**LSA**），傳給所有人。大家把便條貼到同一份地圖（**LSDB**）上，最後每個人手上的地圖一模一樣。然後各自拿出尺（Dijkstra 演算法）自己算最短路。

> **比喻在此為止：** 便條（LSA）只在同一個 area 內 flood，不是傳給「全市」；SPF 是演算法而不是一把尺，每台路由器算出的是「以自己為根」的最短路徑樹，結果不一定相同，但 LSDB 內容一定相同。

## 正式說明

**OSPF（Open Shortest Path First）**：

- **Link State** IGP，使用 **SPF（Shortest Path First）演算法**，又叫 **Dijkstra 演算法**（作者是荷蘭電腦科學家 Edsger Dijkstra，這個名字可能考）。
- 版本：**OSPFv2**（1998，用於 IPv4，**考綱考這個**）、**OSPFv3**（為 IPv6 設計，也可跑 IPv4）。v1 已不用。
- AD = **110**。

### 核心名詞

| 名詞 | 意義 |
|---|---|
| **LSA**（Link State Advertisement） | 路由器寫的「便條」，含 router ID、介面網段、cost 等資訊 |
| **LSDB**（Link State Database） | 一個 area 內所有 LSA 的集合；同 area 的路由器 LSDB **完全相同** |
| **Flood（泛洪）** | 把 LSA 傳給所有 OSPF 鄰居，鄰居再往外傳，直到每台都收到 |
| **SPF 計算** | 每台路由器用 LSDB + Dijkstra 算出到每個目的地的最佳路徑，放進路由表 |

每筆 LSA 都有計時器控制新鮮度（依 RFC 2328）：預設每 **30 分鐘（1800 秒，LSRefreshTime）**由原發路由器重新泛洪（flood）刷新一次；若累積老化達 **60 分鐘（3600 秒，MaxAge）**仍未收到更新，才會從 LSDB 中過期刪除。

### OSPF 三步驟

```
1. 成為鄰居 (Neighbor)  →  2. 交換 LSA (同步 LSDB)  →  3. 各自用 SPF 算路、寫進路由表
```

> 步驟 1、2 的細節（狀態、DR/BDR、LSA 類型）在 Day 27 的 lesson 再深入。

### Area（區域）

小網路用單一 area 就好；大網路（假設 500 台路由器、上千個子網）單 area 會出問題：

- SPF 要算更久，吃更多 CPU
- LSDB 太大，吃更多記憶體
- 任何小變動都要 flood 到全部 500 台，全部重算

解法：切成多個小 area。**CCNA 只要你會設定單 area**，但要懂以下名詞：

| 名詞 | 定義 |
|---|---|
| **Area** | 共享同一份 LSDB 的一群路由器和鏈路 |
| **Backbone area** | **area 0**；所有其他 area 都必須連到它 |
| **Internal router** | 所有介面都在同一個 area 的路由器 |
| **ABR**（Area Border Router） | 介面分屬**多個 area** 的路由器；為每個 area 各維護一份 LSDB。建議最多連 2 個 area |
| **Backbone router** | 至少有一個介面在 area 0（ABR 也算） |
| **ASBR**（Autonomous System Boundary Router） | 連接 OSPF 網路與外部網路（如 Internet）的路由器 |
| **Intra-area route** | 目的地和路由器在同一個 area |
| **Interarea route** | 目的地在不同 area |

```
         Area 1              Area 0 (backbone)            Area 2
   [R5]──[R6=ABR]──────────[R1]──[R2]──────────[R7=ABR]──[R8]
                              │
                           [R3=ASBR]──(Internet)
```

### 三條 area 設計規則

1. 每個 area 必須**連續（contiguous）**，不能被切成兩半。
2. 每個 area 至少要有一個 **ABR 連到 area 0**，不能「area 1 只接 area 2」。
3. **同一子網上的 OSPF 介面必須在同一個 area**，否則無法成為鄰居。

## 考試會怎麼考

1. **名詞對應**：Dijkstra = SPF；LSA 裝在 LSDB 裡；flood 的是 LSA。
2. **看拓樸圖數 ABR / ASBR / backbone router**。有 area 0 介面的都算 backbone router，**ABR 也算**；ASBR 看誰連到 OSPF 外面。
3. **同 area 內所有路由器的 LSDB 相同**；不同 area 的 LSDB 不同（ABR 持有多份）。
4. **OSPFv2 → IPv4；OSPFv3 → IPv6**。
5. 陷阱：「單 area OSPF 一定要用 area 0」不是強制，只是最佳實務。

## Exam Keywords

| English term | 中文 | One-line definition (exam wording) |
|---|---|---|
| OSPF | 開放最短路徑優先 | Open Shortest Path First, a link-state IGP that uses the SPF (Dijkstra) algorithm. |
| LSA | 鏈路狀態通告 | Link State Advertisement: a unit of OSPF routing information flooded to neighbors. |
| LSDB | 鏈路狀態資料庫 | Link State Database: the set of LSAs; identical on all routers in an area. |
| area 0 / backbone | 骨幹區域 | The special area that all other OSPF areas must connect to. |
| ABR | 區域邊界路由器 | Area Border Router: has interfaces in multiple areas and keeps a separate LSDB for each. |
| ASBR | 自治系統邊界路由器 | Autonomous System Boundary Router: connects the OSPF domain to an external network. |

## 記憶口訣

- **ABR = Area Border（兩區交界）；ASBR = AS Boundary（國界/對外）**。ASBR 多了一個 S，像 System 外面的世界。
- OSPF 三步：**認鄰居 → 換便條 → 各自算**。

## Check-in

**Q1.** A Cisco OSPF router has one interface in Area 0 and another interface in Area 2. Which two OSPF router roles apply to it? (Choose two.)
- A. Internal router
- B. Area Border Router (ABR)
- C. Backbone router
- D. Autonomous System Boundary Router (ASBR)

**Q2.** Which two scalability problems arise when placing 500 routers into a single OSPF area? (Choose two.)
- A. Larger LSDB consuming more memory and longer SPF calculations consuming more CPU
- B. Any single link flap triggers LSA flooding and SPF recalculation across all 500 routers
- C. OSPF cannot support more than 15 hops in a single area
- D. Routers in the same area cannot share the same LSDB

**Q3.** Two routers are directly connected on subnet `192.168.1.0/29`. Router A configures the interface in `Area 0`, while Router B configures its interface in `Area 1`. Can they form an OSPF neighbor adjacency?
- A. Yes, they automatically become ABRs
- B. No, interfaces on the same subnet must belong to the same OSPF area to become neighbors
- C. Yes, as long as their Process IDs match
- D. Yes, if they use OSPFv3

<!-- AI-ONLY -->
**Q1 答案：B、C。**
中文大意：一台 OSPF 路由器同時擁有 Area 0 與 Area 2 的介面，它具備哪兩種 OSPF 角色？（複選兩項）
解析：跨多個 area → **ABR**；至少有一個介面在 Area 0 → **Backbone router**（ABR 同時也是 Backbone router；ASBR 則是連向 OSPF 外部網路）。

**Q2 答案：A、B。**
中文大意：把 500 台路由器全塞進單一 OSPF area 會造成哪兩個擴充性問題？（複選兩項）
解析：LSDB 過大耗記憶體、SPF 計算耗 CPU（A），且任何一條鏈路閃斷都會讓 LSA 泛洪全網 500 台一起重算 SPF（B）。C 的 15 hop 是 RIP 的限制。

**Q3 答案：B。**
中文大意：同一個 `192.168.1.0/29` 子網兩端分別設 Area 0 與 Area 1，能成為 OSPF 鄰居嗎？
解析：**不能**！同一鏈路／子網兩端必須在同一個 OSPF area，否則 Hello 的 Area ID 不符，無法建立鄰居。

**答錯引導：** Q1 若漏選 C，提醒「只要有任何介面連到 Area 0，就同時擁有 Backbone router 的身分！」
<!-- /AI-ONLY -->

## 來源

- RFC 2328 — OSPF Version 2（LSRefreshTime 1800s / MaxAge 3600s、Area 0 Backbone、ABR/ASBR、Dijkstra SPF）：https://datatracker.ietf.org/doc/html/rfc2328
- Cisco Support — OSPF Design Guide：https://www.cisco.com/c/en/us/support/docs/ip/open-shortest-path-first-ospf/7039-1.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 3.4）：https://learningnetwork.cisco.com/s/ccna-exam-topics
