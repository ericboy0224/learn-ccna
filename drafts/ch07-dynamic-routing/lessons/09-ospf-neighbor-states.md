---
id: ch07-l09
title: OSPF 鄰居三部曲：Hello、七種狀態與五種訊息
days: [27]
videos: [VtzfTA21ht0, UEyQW-EcnY8]
exam: [3.4]
xp: 10
---

# OSPF 鄰居三部曲：Hello、七種狀態與五種訊息

## 故事鉤子

Rooty 說：「OSPF 排錯，九成是在處理『為什麼它們沒變成鄰居』。鄰居只要成了，剩下的路由計算全自動。所以這一課是你的保命符：狀態順序，背熟它。」

## 比喻

叮！Switchy 拿出一個「交朋友」流程：

1. **Down**：對方還沒出現。
2. **Init**：我聽到有人對我喊話，但他的話裡還沒有我的名字。
3. **2-Way**：雙方都在彼此的話裡聽到自己的名字，「認識了！」
4. **ExStart**：決定誰先報告（Master / Slave）。
5. **Exchange**：交換「我有哪些便條」的目錄（DBD）。
6. **Loading**：缺哪張便條就跟對方要（LSR），對方寄來（LSU），收到要回信（LSAck）。
7. **Full**：兩邊的便條櫃完全一樣，建好 adjacency（完全鄰接）。

> **比喻在此為止：** 交朋友的狀態是社交比喻；真正的狀態判斷完全看 Hello 封包裡有沒有**自己的 Router ID**（Init → 2-Way），以及 DBD/LSR/LSU/LSAck 的交換，沒有任何「感覺」成分。

## 正式說明

### Hello 的基本事實

- 啟用 OSPF 的介面會定時送 **Hello** 訊息找鄰居。
- 目的地是 multicast **224.0.0.5**（所有 OSPF 路由器）。對比：RIPv2 = 224.0.0.9、EIGRP = 224.0.0.10。
- OSPF 直接包在 IP 內，IP header 的 **protocol 欄位 = 89**（十六進位 0x59）。
- **Hello timer = 10 秒、Dead timer = 40 秒**（Ethernet 預設）。每收到一次 Hello，Dead timer 重設；倒數到 0 還沒收到 Hello，鄰居就被移除。
- 某些其他鏈路類型預設是 Hello 30 / Dead 120（Day 28 的 lesson 會碰到）。

### 七個狀態（要背順序；NBMA 另有一種 Attempt 狀態）

> 註：RFC 2328 完整狀態機包含第 8 個狀態 **Attempt**（僅用於 NBMA 網路手動設定 `neighbor` 指令時發送單播 Hello 的過渡階段）；CCNA 重點與乙太／點對點鏈路皆走以下 **7 個狀態**：

| # | 狀態 | 發生了什麼 |
|---|---|---|
| 1 | **Down** | 還沒有任何 Hello 往來 |
| 2 | **Init** | 收到對方 Hello，但對方 Hello 裡**沒有我的 RID** |
| 3 | **2-Way** | 雙方 Hello 都有對方 RID：**符合鄰居條件**。某些網路類型會在此時選 DR/BDR（下一課） |
| 4 | **ExStart** | 用 DBD 決定 **Master/Slave**；**RID 較高者當 Master**，由它主導接下來的 DBD 交換 |
| 5 | **Exchange** | 交換 **DBD**（只列出「我有哪些 LSA」的目錄，不含細節） |
| 6 | **Loading** | 送 **LSR** 索取缺少的 LSA；對方用 **LSU** 傳 LSA；收到以 **LSAck** 確認 |
| 7 | **Full** | LSDB 相同，**完整 adjacency** 完成；繼續用 Hello 維持 |

分段記：**Down / Init / 2-Way = 成為鄰居**；**ExStart / Exchange / Loading = 同步 LSDB**；**Full = 搞定，各自算 SPF**。

> Master/Slave 只用在 DBD 交換，**跟 DR/BDR 不是同一件事**。

### 五種 OSPF 訊息

| Type | 名稱 | 用途 |
|---|---|---|
| 1 | **Hello** | 找鄰居、維持鄰居 |
| 2 | **DBD**（Database Description） | 列出 LSDB 內有哪些 LSA（目錄） |
| 3 | **LSR**（Link State Request） | 索取缺少的 LSA |
| 4 | **LSU**（Link State Update） | 真正攜帶 LSA 的封包 |
| 5 | **LSAck**（Link State Acknowledgment） | 確認收到 LSA |

Hello 封包裡還有版本（OSPFv2 填 2）、Router ID、Area ID（用點分十進位表示，area 0 = `0.0.0.0`）、網路遮罩、Hello/Dead timer、DR/BDR、鄰居列表。

### 兩個額外的設定寫法

**1. 直接在介面啟用 OSPF（不用 `network`）：**

```
R1(config)# interface g0/0
R1(config-if)# ip ospf 1 area 0
```

用這種方式時，`show ip protocols` 的 "Routing for Networks" 區塊是空的，介面會列在 `Routing on Interfaces Configured Explicitly (Area 0):` 底下。（Packet Tracer 不一定會這樣顯示，是模擬器的差異。）

**2. 先全部設 passive，再把需要的打開：**

```
R4(config)# router ospf 1
R4(config-router)# passive-interface default
R4(config-router)# no passive-interface f1/0
R4(config-router)# no passive-interface f2/0
```

`passive-interface default` 一下，原本的鄰居立刻掉線（Full → Down），因為 passive 介面不送 Hello。

## 指令與輸出

```
R1# show ip ospf neighbor

Neighbor ID     Pri   State           Dead Time   Address         Interface
3.3.3.3           1   FULL/DR         00:00:34    10.0.13.2       FastEthernet1/0
2.2.2.2           1   FULL/DR         00:00:36    10.0.12.2       GigabitEthernet0/0
```

重複下指令，`Dead Time` 會倒數到 30 然後重設回 40（因為每 10 秒收到一次 Hello）。

```
R1# show ip ospf interface g0/0
GigabitEthernet0/0 is up, line protocol is up
  Internet Address 10.0.12.1/30, Area 0
  Process ID 1, Router ID 1.1.1.1, Network Type BROADCAST, Cost: 1
  Transmit Delay is 1 sec, State BDR, Priority 1
  Designated Router (ID) 2.2.2.2, Interface address 10.0.12.2
  Backup Designated Router (ID) 1.1.1.1, Interface address 10.0.12.1
  Timer intervals configured, Hello 10, Dead 40, Wait 40, Retransmit 5
    Hello due in 00:00:07
  Neighbor Count is 1, Adjacent neighbor count is 1
    Adjacent with neighbor 2.2.2.2  (Designated Router)
```

這裡一次看到：area、RID、network type、cost、timers、DR/BDR、鄰居數。`Neighbor Count` 與 `Adjacent neighbor count` 的差別，下一課說明。

## 考試會怎麼考

1. **狀態順序排列題**：Down → Init → 2-Way → ExStart → Exchange → Loading → Full。
2. **哪個狀態決定 Master/Slave？** ExStart（RID 高者為 Master）。
3. **預設 Hello/Dead = 10/40 秒（Ethernet）**，多播 **224.0.0.5**，IP protocol **89**。
4. **訊息類型配對**：Type 1 Hello、2 DBD、3 LSR、4 LSU、5 LSAck。LSA 本身放在 **LSU** 裡，不是 LSR。
5. **改 router ID 之後鄰居狀態**：RID 改了要 `clear ip ospf process` 才生效，鄰居會短暫重建。
6. 陷阱：2-Way 才是「符合鄰居條件」，Full 才是「完整鄰接」。有些鄰居（DROTHER 之間）會停在 2-Way 是正常的（下一課）。

## Exam Keywords

| English term | 中文 | One-line definition (exam wording) |
|---|---|---|
| Hello timer / Dead timer | Hello／Dead 計時器 | Default 10 and 40 seconds on Ethernet; the neighbor is removed if no Hello arrives within the Dead interval. |
| 224.0.0.5 | 所有 OSPF 路由器 | The multicast address used for OSPF Hello messages. |
| 2-Way | 雙向狀態 | The state in which each router sees its own router ID in the neighbor's Hello. |
| ExStart | 啟動交換狀態 | The state in which Master and Slave are chosen; the higher router ID becomes Master. |
| DBD | 資料庫描述封包 | Database Description packet: lists the LSAs a router has (not the full LSAs). |
| LSR / LSU / LSAck | LSA 請求／更新／確認 | LSR requests missing LSAs, LSU carries them, LSAck acknowledges them. |

## 記憶口訣

- 七狀態：**Down, Init, 2-Way, ExStart, Exchange, Loading, Full**。分三段背：**認識（Down/Init/2-Way）→ 同步（ExStart/Exchange/Loading）→ 完成（Full）**。
- 訊息 1–5：**Hi（Hello）、目錄（DBD）、要（LSR）、給（LSU）、謝（LSAck）**。
- 多播位址：**RIP 9、EIGRP 10、OSPF 5**（224.0.0.**9** / **10** / **5**）。

## Check-in

**Q1.** Which OSPF packet type carries the actual Link State Advertisements (LSAs) during database synchronization?
- A. Type 1 — Hello
- B. Type 2 — DBD
- C. Type 3 — LSR
- D. Type 4 — LSU

**Q2.** During the OSPF `ExStart` state between R1 (`RID 1.1.1.1`) and R2 (`RID 2.2.2.2`), which router becomes Master to control DBD sequence numbers?
- A. R1, because lower Router ID wins
- B. R2, because higher Router ID becomes Master
- C. Whichever router has the higher interface priority
- D. Both routers act as Master simultaneously

**Q3.** On Router R4, an administrator configures `passive-interface default` under `router ospf 1`. What immediately happens to existing OSPF adjacencies, and how can adjacency on `FastEthernet1/0` be restored?
- A. Adjacencies stay `FULL`, only new ones are blocked
- B. All OSPF neighbors drop (`FULL` → `DOWN`) because Hello packets stop; restore `Fa1/0` with `no passive-interface FastEthernet1/0`
- C. `Fa1/0` switches to `2-Way` permanently
- D. Only the DR drops

<!-- AI-ONLY -->
**Q1 答案：D。**
中文大意：哪種 OSPF 封包類型真正攜帶 LSA 內容？
解析：**Type 4 — LSU（Link State Update）** 負責承載完整 LSA（Type 2 DBD 只是目錄、Type 3 LSR 只是索取清單、Type 5 LSAck 是確認）。

**Q2 答案：B。**
中文大意：在 `ExStart` 階段，R1（RID `1.1.1.1`）與 R2（RID `2.2.2.2`）誰當 Master 主導 DBD 序號？
解析：**R2**（`ExStart` 階段一律由 **Router ID 較高者**當 Master，與介面 priority 或 DR/BDR 無關）。

**Q3 答案：B。**
中文大意：在 `router ospf 1` 下 `passive-interface default` 會發生什麼事？如何恢復 `Fa1/0` 的鄰居？
解析：所有介面立刻停止發送 Hello，所有 OSPF 鄰居斷線（`FULL` → `DOWN`）；針對需要建鄰居的介面下 `no passive-interface FastEthernet1/0` 即可恢復。

**答錯引導：** Q1 若選 B（DBD）或 C（LSR），複習口訣「Hi（Hello）、目錄（DBD）、要（LSR）、**給（LSU）**、謝（LSAck）」。
<!-- /AI-ONLY -->

## 來源

- RFC 2328 — OSPF Version 2（§4.3 IP protocol 89、§10 Neighbor State Machine 含 Attempt、5 種封包類型、Hello 10s / Dead 40s、`224.0.0.5`）：https://datatracker.ietf.org/doc/html/rfc2328
- Cisco Support — OSPF Neighbor States：https://www.cisco.com/c/en/us/support/docs/ip/open-shortest-path-first-ospf/13685-13.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 3.4）：https://learningnetwork.cisco.com/s/ccna-exam-topics
