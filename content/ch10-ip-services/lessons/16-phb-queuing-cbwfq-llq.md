---
id: ch10-l16
title: PHB 與排隊：FIFO、WFQ、CBWFQ、LLQ
days: [47]
videos: [4vurfhVjcMM, 63tD4t8189k]
exam: [4.7]
xp: 10
---

# PHB 與排隊：FIFO、WFQ、CBWFQ、LLQ

╔═ 第 10 章 · IP 服務中心 ═╗

## 故事鉤子

昨天你教全公司的電話標了 EF。今天客服主管又來敲門：「我們標了，電話還是一頓一頓。」Rooty 把你拉到機櫃前：「**標記只是貼標籤。**路由器出口那個佇列如果還是『先到先出』，EF 和一般下載還是排同一隊。要讓標籤『有用』，得有人在每一跳看標籤、**決定怎麼處理**。」

## 比喻

叮！Switchy 說：想像一間醫院的急診櫃台（路由器出口）。

- **FIFO**：一條隊伍，先掛號先看，大家平等，骨折和流鼻水一樣等。
- **多個佇列 + 排程器**：分成「急診、門診、領藥」三條隊，護理師（scheduler）輪流叫號，急診每輪多叫幾個（weighted）。
- **CBWFQ**：每條隊保證至少分到若干診間（頻寬保證）。
- **LLQ**：救護車專用通道（strict priority）：有救護車進來就**立刻先處理**，但不能無限放行，否則其他人永遠沒得看。

> 比喻在此為止：路由器不會「診斷」封包，只看分類結果；排程是逐封包、以微秒計的，而且 LLQ 的上限是頻寬百分比（塞車時才強制），不是人數。

> 小鉤子：救護車專用通道要是被一直占用，一般病人會怎麼樣？（先想想，後面有答案。）

## 正式說明

### PHB：每一跳的待遇

**PHB（Per-Hop Behavior，逐跳行為）**：封包經過的**每一台**網路設備，各自依封包上的標記（DSCP 等），套用自己設定的 QoS 待遇。標記隨封包一路帶著走（途中仍可能被改寫），但「怎麼對待」是**每一跳自己決定**，這就是 **DiffServ（Differentiated Services，區分服務）** 的核心概念。

一台設備上的 QoS 處理流程：

```
進來（ingress）→ 路由（決定出哪個介面）→ 分類 → 放進對應佇列 → 排程器挑下一個 → 送出（egress）
```

- **分類（classification）**：辨識封包屬於哪個流量類別。可用 ACL、**NBAR**（Network Based Application Recognition，深度封包檢查，看到 Layer 7）、或直接看 CoS／DSCP 欄位。
- ACL 在 QoS 裡一樣只是「點名」，不是 permit/deny 流量（和 dynamic NAT 的用法相同）。

### 佇列（queue）與排程器（scheduler）

設備收進封包的速度比送出去快時，封包就在**出口介面的佇列**排隊。

| 機制 | 做法 | 優缺點 |
|---|---|---|
| **FIFO**（First In, First Out） | **預設**。一條佇列，先進先出 | 簡單，但沒有任何優先權；語音與下載混排 |
| **WFQ**（Weighted Fair Queuing） | 依「流（flow）」自動公平分配，小流量不被大流量壓死 | 自動、免分類設定；Cisco 文件：E1（2.048 Mbps）及以下的序列介面預設用 WFQ，其他介面預設 FIFO |
| **多佇列 + Weighted Round-Robin** | 排程器依序從每個佇列取封包；權重高的佇列每輪取得較多 | 高優先佇列仍要「等輪到自己」，會有延遲與 jitter |
| **CBWFQ**（Class-Based WFQ） | 分類後進不同佇列，每個類別**保證**最低頻寬比例（塞車時也保證） | 可靠，但仍可能因輪流而有延遲 |
| **LLQ**（Low Latency Queuing） | 在 CBWFQ 上加一個（或多個）**strict priority queue**：只要佇列有封包，排程器**永遠先送它** | 最適合語音/視訊；風險是**餓死（starve）**其他佇列 |

**LLQ 的餓死問題與解法：** 如果優先佇列一直有封包，其他佇列永遠輪不到。所以優先佇列要搭配 **policing（限速）**：只允許它最多使用某個頻寬，超過就丟（見下一課）。在 IOS，`priority` 這個指令自帶這種上限（Cisco 文件：只在**壅塞時**才計量，超過分配頻寬的優先流量被丟棄）。

**重要觀念：** 把封包標成 EF，**本身不會做任何事**；必須有設備設定 CBWFQ / LLQ 等工具去「辨識這個標記並給待遇」才有用。

## 指令與輸出

> 設定 QoS **不在 CCNA 考試範圍**（只考概念）；以下是 Lab 的實作，讓你「看見」概念怎麼對應到指令。IOS 採用 **MQC（Modular QoS CLI）** 三步驟：`class-map`（分類）→ `policy-map`（對每個類別下動作）→ `service-policy`（套到介面方向）。

```
R1(config)# class-map match-all VOICE
R1(config-cmap)# match dscp ef
R1(config-cmap)# exit
R1(config)# class-map match-any VIDEO
R1(config-cmap)# match dscp af41 af42 af43
R1(config-cmap)# exit
R1(config)# policy-map WAN-OUT
R1(config-pmap)# class VOICE
R1(config-pmap-c)# priority percent 20
R1(config-pmap-c)# class VIDEO
R1(config-pmap-c)# bandwidth percent 30
R1(config-pmap-c)# class class-default
R1(config-pmap-c)# fair-queue
R1(config-pmap-c)# exit
R1(config-pmap)# exit
R1(config)# interface g0/0
R1(config-if)# service-policy output WAN-OUT
```

逐行意思：

- `class-map match-all VOICE` / `match dscp ef`：符合「DSCP 是 EF」的封包屬於 VOICE 類別。`match-all`＝所有條件都要符合；`match-any`＝符合其中一個即可。
- `match dscp af41 af42 af43`：一行可以列多個 DSCP。
- `priority percent 20`：**LLQ**，VOICE 是 strict priority 佇列，最多佔 20% 頻寬。
- `bandwidth percent 30`：**CBWFQ**，VIDEO 塞車時保證至少 30%。
- `class class-default`：所有沒被其他類別抓到的封包；這裡用 `fair-queue`（WFQ）。
- `service-policy output WAN-OUT`：套在 G0/0 **出方向**（排隊是出口的事）。

```
R1# show running-config | section policy-map
policy-map WAN-OUT
 class VOICE
  priority percent 20
 class VIDEO
  bandwidth percent 30
 class class-default
  fair-queue
```

驗證套用情況：`show policy-map interface g0/0` 會列出每個類別「符合的封包數」、佇列狀況與丟棄數（輸出很長，欄位依版本而異；考試只要知道它用來看政策是否生效）。

## 考試會怎麼考

1. **預設的出口轉送方式？** FIFO（不是 CBWFQ；RED/WRED 是「丟棄」機制，不是轉送方式）。CCNA 題目的預設答案是 FIFO。
2. **哪個機制有 strict priority queue？** LLQ。
3. **CBWFQ 與 LLQ 差在哪？** CBWFQ 保證頻寬、用加權輪流；LLQ 再加上「嚴格優先」佇列，延遲與 jitter 最低。
4. **標成 EF 就會變快嗎？** 不會，還要設定排隊/排程工具。
5. 陷阱：LLQ 的缺點是可能**餓死**其他佇列；解法是配合 policing 限制優先佇列的流量。
6. 陷阱：**分類**是「辨識」，**排隊/排程**才是「對待」；考題常把 classification/marking/queuing 的順序混在一起。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| PHB (Per-Hop Behavior) | 逐跳行為 | The externally observable forwarding behavior applied at a DiffServ node to a class of traffic. |
| DiffServ | 區分服務 | A QoS model in which packets are marked (DSCP) and each hop applies its own PHB. |
| queue | 佇列 | A buffer where packets wait when they arrive faster than they can be forwarded out an interface. |
| scheduler | 排程器 | The component that decides which queue to forward the next packet from. |
| FIFO | 先進先出 | The default queueing method: packets are forwarded in the order they arrive, with no prioritization. |
| weighted round-robin | 加權輪詢 | A scheduler that takes packets from each queue in turn, taking more from higher-priority queues. |
| CBWFQ | 類別式加權公平佇列 | Class-Based Weighted Fair Queuing; guarantees each class a minimum share of bandwidth during congestion. |
| LLQ | 低延遲佇列 | Low Latency Queuing; adds a strict priority queue to CBWFQ for delay-sensitive traffic such as voice. |
| strict priority queue | 嚴格優先佇列 | A queue the scheduler always serves first whenever it contains packets. |
| starvation | 餓死 | Lower-priority queues never get a turn because the priority queue is never empty. |

## 記憶口訣

- 流程：**分 → 放 → 排 → 送**（分類、放進佇列、排程、傳送）。
- **FIFO＝沒有 VIP；CBWFQ＝每隊有保障；LLQ＝VIP 專用車道。**
- 「**Low Latency = Strict Priority**」，看到 strict priority 就想 LLQ。

## Check-in

**Q1.** What is the default queuing mechanism on most high-speed Cisco router interfaces (above E1), and why is it problematic for voice traffic during congestion?
- A. LLQ; it drops voice packets first
- B. FIFO; voice packets wait behind large bulk data transfers, causing high delay and jitter
- C. CBWFQ; it cannot guarantee bandwidth
- D. WRED; it rearranges packet order

**Q2.** Which queuing mechanism adds a strict priority queue to CBWFQ, and what mechanism prevents the priority queue from starving lower-priority queues during congestion?
- A. WFQ; tail drop
- B. LLQ; built-in policing (rate limiting the priority queue)
- C. FIFO; traffic shaping
- D. RED; weighted round-robin

**Q3.** What is the correct three-step order of Cisco MQC (Modular QoS CLI) configuration?
- A. `service-policy` → `policy-map` → `class-map`
- B. `policy-map` → `class-map` → `service-policy`
- C. `class-map` → `policy-map` → `service-policy`
- D. `class-map` → `service-policy` → `policy-map`

<!-- AI-ONLY -->
**Q1 答案：B。**
中文大意：多數高速 Cisco 路由器介面預設的排隊機制是什麼？為何在壅塞時不利語音？
預設是 **FIFO**（先進先出）；沒有優先權區分，語音封包被迫排在大檔案下載後面，造成嚴重延遲與 jitter。

**Q2 答案：B。**
中文大意：哪種排隊機制在 CBWFQ 上加入嚴格優先佇列？靠什麼防止其他低優先佇列被餓死？
**LLQ（Low Latency Queuing）** 加入 strict priority queue，並透過內建的 **policing（限速）** 在壅塞時限制優先佇列最高頻寬，避免餓死（starvation）其他佇列。

**Q3 答案：C。**
中文大意：Cisco MQC 設定的正確三步驟順序為何？
依序為：`class-map`（定義分類條件）→ `policy-map`（對各類別指定動作如 `priority`/`bandwidth`）→ `service-policy`（套用到介面入/出方向）。

**答錯引導：** Q2 若忘記怎麼防餓死，提醒「救護車通道如果無限放行會怎樣？要替它設上限，超過就丟——這叫 policing。」
<!-- /AI-ONLY -->

## 來源

- RFC 2475 — An Architecture for Differentiated Services（PHB 與 DiffServ 定義）：https://datatracker.ietf.org/doc/html/rfc2475
- Cisco IOS XE QoS Congestion Management Configuration Guide（預設 FIFO/WFQ、MQC `class-map` / `policy-map` / `service-policy`、CBWFQ、LLQ `priority percent` 內建壅塞 policer）：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/qos_conmgt/configuration/xe-3s/qos-conmgt-xe-3s-book/qos-conmgt-oview.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 4.7）：https://learningnetwork.cisco.com/s/ccna-exam-topics
