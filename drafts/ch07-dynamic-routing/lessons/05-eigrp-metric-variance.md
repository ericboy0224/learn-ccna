---
id: ch07-l05
title: EIGRP metric、Successor 與 Variance
days: [25]
videos: [ffnJ5oBIObY]
exam: [3.2]
xp: 10
---

# EIGRP metric、Successor 與 Variance

## 故事鉤子

R1 去 192.168.4.0/24 有兩條路，一條走快速的 R2，一條走慢一點的 R3。Rooty 說：「快的那條當主角，慢的那條放著當備胎。但如果我說『備胎也一起用』呢？」這就是 EIGRP 獨門絕技：**不等成本負載平衡**。

## 比喻

叮！Switchy 說，EIGRP 像「叫車 App」：

- **Successor**：現在叫來的那台車（最快路線）。
- **Feasible Successor**：路邊待命、**保證不會把你載去繞圈**的備用車。
- **Variance**：你說「只要價錢不超過最便宜那台的 N 倍，我都願意搭」。

> **比喻在此為止：** EIGRP 比的是 metric 數字（FD / RD），不是金額；feasibility condition（RD < 主路徑 FD）是演算法保證無迴圈的數學條件，不是「靠不靠譜」的主觀判斷。叫車 App 也有隨機性，EIGRP 沒有。

## 正式說明

### metric 怎麼算（只要概念，不用背公式）

預設只用兩個因素：

- **bandwidth**：只取**路徑上最慢那條鏈路**的頻寬（K1 = 1）
- **delay**：路徑上**所有鏈路的延遲加總**（K3 = 1）

K2、K4、K5 預設是 0，不參與。口語上：**metric ≈ 最慢頻寬 + 全程延遲**。delay 不是真的量測，而是依介面類型給的預設值。

> 想知道細節的人：classic metric = 256 × (10⁷ ÷ 最慢頻寬(kbps) + 延遲總和(以 10µs 為單位))。考試不會叫你算，但對照看過可以更懂。

### 四個專有名詞（常考配對題）

| 名詞 | 意義 |
|---|---|
| **Feasible Distance (FD)** | **本機**到目的地的 metric（整條路徑） |
| **Reported Distance (RD)**，也叫 **Advertised Distance (AD)** | **鄰居**到目的地的 metric（鄰居告訴我的） |
| **Successor** | 到目的地 FD 最小的路由（最佳路徑），進路由表 |
| **Feasible Successor (FS)** | 備援路徑，且滿足 **feasibility condition**（RD < Successor 的 FD） |

> 注意：EIGRP 這裡的 "Advertised Distance" 與「Administrative Distance」縮寫都叫 AD，但完全不同，不要搞混。

**Feasibility condition**：備援路由的 **RD 必須小於** 主路由的 **FD**。滿足條件的備援路徑**保證沒有迴圈**，這是 EIGRP 的防迴圈機制。

### Variance：不等成本負載平衡

預設 `variance 1`：只有 FD **等於** successor 的路徑才能分攤（就是 ECMP）。

設 `variance N`：FD 小於 N × Successor 的 FD，**而且是 Feasible Successor** 的路徑，也能進路由表並按 metric 比例分流（metric 低的多走一點）。

重點：**不滿足 feasibility condition 的路徑，variance 再大也不會被用**。

### 實際範例（用實驗拓樸的數字，可用腳本驗算）

R1 要去 `192.168.4.0/24`：

| 路徑 | FD | RD |
|---|---|---|
| 經 R2（G + FE + G）| 28672 | 28416 |
| 經 R3（FE + FE + G）| 30976 | 28416 |

- Successor = 經 R2（FD 28672 最小）。
- 經 R3：RD 28416 < 28672 → 滿足條件 → **Feasible Successor**。
- 預設 variance 1：30976 ≠ 28672，不分攤。
- `variance 2`：28672 × 2 = 57344，30976 < 57344 → 兩條都進路由表，不等成本負載平衡。

## 指令與輸出

```
R1# show ip eigrp topology
EIGRP-IPv4 Topology Table for AS(100)/ID(1.1.1.1)
Codes: P - Passive, A - Active, U - Update, Q - Query, R - Reply,
       r - reply Status, s - sia Status

P 192.168.4.0/24, 1 successors, FD is 28672
        via 10.0.12.2 (28672/28416), GigabitEthernet0/0
        via 10.0.13.2 (30976/28416), FastEthernet1/0
```

每個 `via` 括號是 `(FD/RD)`。

```
R1(config)# router eigrp 100
R1(config-router)# variance 2

R1# show ip route eigrp
D     192.168.4.0/24 [90/28672] via 10.0.12.2, 00:00:09, GigabitEthernet0/0
                     [90/30976] via 10.0.13.2, 00:00:09, FastEthernet1/0
```

兩條 metric 不同卻都進了路由表。流量不是平均分，metric 小（比較快）的那條分到比較多。

`show ip protocols` 底部可看到 `maximum metric variance 1`（預設）。

## 考試會怎麼考

1. **配對題**：FD / RD(AD) / Successor / Feasible Successor 的定義。口訣：兩個「distance」是**數字**（metric），兩個「successor」是**路由**。
2. **Feasibility condition**：備援的 **RD < 主路徑 FD**。常見陷阱是拿備援的 FD 去比。
3. **Variance 的條件**：只有 Feasible Successor 才能被 variance 拉進來；不滿足條件的路由不能用。
4. **EIGRP metric 的元素**：最慢頻寬 + 延遲總和，**不是**加總頻寬。
5. **AD 縮寫雙關**：題目裡的 "AD" 若在 EIGRP 拓樸脈絡，可能是 Advertised Distance，要看上下文。

## Exam Keywords

| English term | 中文 | One-line definition (exam wording) |
|---|---|---|
| feasible distance (FD) | 可行距離 | The metric of the best route to a destination, as calculated by the local router. |
| reported distance (RD) | 通告距離 | The metric to a destination as reported by the neighbor; also called advertised distance. |
| successor | 後繼路由 | The route with the lowest metric to the destination; installed in the routing table. |
| feasible successor | 可行後繼路由 | A backup route whose reported distance is lower than the successor's feasible distance. |
| variance | 變異倍數 | A multiplier that lets feasible successors with a higher metric be used for unequal-cost load balancing. |
| K values | K 值 | Constants in the EIGRP metric formula; by default K1 and K3 are 1 and K2, K4, K5 are 0. |

## 記憶口訣

- **FD 是「我」，RD 是「他」**：Feasible Distance 是我的總距離；Reported Distance 是鄰居的。
- **「他比我主路徑還近，才算安全備胎」**：RD(他) < FD(我的最佳)。

## Check-in

**Q1.** Successor 的 FD = 20000。某備援路徑 FD = 35000、RD = 18000。它是 Feasible Successor 嗎？

**Q2.** 承上題，要讓它也進路由表，variance 最少設多少？

**Q3.** 另一條路徑 FD = 25000、RD = 22000，variance 設 10，它能進路由表嗎？

<!-- AI-ONLY -->
**A1.** 是。RD 18000 < 主路徑 FD 20000，滿足 feasibility condition。

**A2.** 2。35000 / 20000 = 1.75，variance 取整數並要求 FD 小於 variance × 20000，所以最少 2（variance 1 → 20000 不夠；2 → 40000 > 35000）。

**A3.** 不能。RD 22000 不小於 20000，不是 Feasible Successor，不管 variance 多大都不會被使用。
<!-- /AI-ONLY -->

## 來源

- Cisco, "Troubleshoot EIGRP Common Issues"（metric 公式、預設 K 值、delay 單位為 10 微秒）：https://www.cisco.com/c/en/us/support/docs/ip/enhanced-interior-gateway-routing-protocol-eigrp/118974-technote-eigrp-00.html
- 本課「只取最慢頻寬 + 全程 delay」「Successor / Feasible Successor / variance」出自逐字稿 ffnJ5oBIObY；介面 delay 預設（Gigabit 10 µs、FastEthernet 100 µs）Cisco 該頁未列，是用逐字稿的實驗數字（28672、30976、28416）反推驗證的，**實際數值以官方文件／設備輸出為準**。
