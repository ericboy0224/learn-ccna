---
id: ch07-l10
title: OSPF 網路類型與 DR/BDR 選舉
days: [28]
videos: [3ew26ujkiDI]
exam: [3.4]
xp: 10
---

# OSPF 網路類型與 DR/BDR 選舉

## 故事鉤子

機房交換器上插了 6 台路由器，全都在同一個子網。Rooty 問：「如果每台都跟其他 5 台交換 LSA，會怎樣？」你算了一下，每台都要建 5 個完整關係，整個網段像菜市場。「所以 OSPF 發明了『班長』。」

## 比喻

叮！Switchy 說，Ethernet 網段像一間教室：每個同學（路由器）都要交作業（LSA）。為了不要大家互傳，老師指定一個**班長（DR）**與一個**副班長（BDR）**，大家只把作業交給班長和副班長，再由班長發給全班。其他同學叫 **DROther**，同學之間只是「點頭之交」（2-Way），不互傳作業。

但如果教室只有 2 個人（點對點連線），就不必選班長了。

> **比喻在此為止：** 班長是「選出來」的，而且 OSPF 的選舉是**非搶佔**（nonpreemptive）；DROther 之間雖然不交換 LSA，仍然互為鄰居（2-Way），所有路由器的 LSDB 最後還是相同。

## 正式說明

### 先認識 Loopback（再提醒一次）

Loopback 是路由器內部的虛擬介面，**永遠 up/up**（除非手動 `shutdown`）。實體介面可能壞，loopback 不會，所以它的 IP 是穩定標識路由器、可以隨時被連到的位址，也很適合當 router ID。

### OSPF 網路類型（Network Type）

| 類型 | 預設出現在 | 動態找鄰居？ | 選 DR/BDR？ | 預設 Hello / Dead |
|---|---|---|---|---|
| **Broadcast** | **Ethernet**（與 FDDI） | 是（multicast 224.0.0.5） | **要** | 10 / 40 |
| **Point-to-point** | 序列線路 PPP、HDLC | 是（224.0.0.5） | **不選** | 10 / 40 |
| Non-broadcast | Frame Relay、X.25 | 否，要手動指定鄰居 | 要 | 30 / 120 |

考綱 3.4 點名的是 **point-to-point** 與 **broadcast** 兩種。現代網路 Ethernet 為主，所以大多是 Broadcast。可用 `ip ospf network <type>` 手動改。例如兩台路由器用 Ethernet 直連時，不需要 DR/BDR，可以手動改成 point-to-point。

> 不是所有 type 都能用在所有鏈路：序列線路不支援 L2 broadcast，所以不能用 broadcast 類型。

### DR / BDR 選舉（Broadcast 網段，每個子網各選一次）

1. 比 **OSPF 介面 priority**：**最大者贏**（預設 **1**；範圍 0–255；`ip ospf priority <0-255>`）。
2. priority 相同，比 **router ID**：**最大者贏**。
3. 第一名 = **DR**，第二名 = **BDR**，其餘 = **DROther**。
4. priority **0** = **永遠不能**當 DR/BDR。
5. 只有 1 台路由器的網段，它自己就是 DR，沒有 BDR。

**非搶佔（non-preemptive）**：DR、BDR 一旦選出，就算你後來把某台 priority 調成 255，也**不會**換人，要等 OSPF 重置（`clear ip ospf process`）或介面 down 才會重選。

**DR 掛掉時：BDR 直接升為 DR**（不管它 priority 是否最高），然後在剩下的路由器中重選 BDR。

### 誰跟誰變 FULL？

- **DR / BDR** 與**所有**路由器形成 **Full adjacency**。
- **DROther 之間**停在 **2-Way**（這是正常現象）。DROther 只與 DR、BDR 成 Full。
- 好處：LSA 只和 DR/BDR 交換，減少 flood 量。DROther 傳給 DR/BDR 時使用 multicast **224.0.0.6**（所有 DR 路由器），DR 再用 224.0.0.5 轉給大家。

`show ip ospf interface` 會看到：

- `Neighbor Count`：這個介面上的**鄰居總數**
- `Adjacent neighbor count`：其中達 **Full** 的**完整鄰接**數

DROther 的 Neighbor Count 會比 Adjacent 多。

### Point-to-Point 與序列線路速成（只要概念）

- 序列介面兩端：**DCE**（Data Communications Equipment）端要設 `clock rate <bps>` 決定速度；**DTE**（Data Terminal Equipment）端自動跟隨。
- Ethernet 用 `speed` 設速度，序列線路用 `clock rate`。
- 預設封裝 **HDLC**（Cisco 版 cHDLC），可改 `encapsulation ppp`，**兩端要一致**，否則介面 down。HDLC 沒有 MAC 位址欄位。
- 查哪端是 DCE：`show controllers <序列介面>`。
- Point-to-point 的 `show ip ospf neighbor` 在 State 欄是 `FULL/  -`（沒有 DR/BDR/DROTHER）。

## 指令與輸出

```
R5# show ip ospf interface g0/0
GigabitEthernet0/0 is up, line protocol is up
  Internet Address 192.168.2.5/29, Area 0
  Process ID 1, Router ID 5.5.5.5, Network Type BROADCAST, Cost: 1
  Transmit Delay is 1 sec, State DR, Priority 1
  Designated Router (ID) 5.5.5.5, Interface address 192.168.2.5
  Backup Designated Router (ID) 4.4.4.4, Interface address 192.168.2.4
  Timer intervals configured, Hello 10, Dead 40, Wait 40, Retransmit 5
  Neighbor Count is 3, Adjacent neighbor count is 3
```

R3 是 DROther：

```
R3# show ip ospf interface brief
Interface    PID   Area            IP Address/Mask    Cost  State Nbrs F/C
Gi0/0        1     0               192.168.2.3/29     1     DROTH 2/3
```

`Nbrs F/C` 欄位：**F = Full 的鄰居數，C = 鄰居總數**。`2/3` 表示 3 個鄰居（R2、R4、R5）裡，只有 2 個（DR 與 BDR）是 Full。

調整 priority 與網路類型：

```
R2(config)# interface g0/0
R2(config-if)# ip ospf priority 255
R2(config-if)# ip ospf network point-to-point
```

```
R2# show ip ospf neighbor
Neighbor ID     Pri   State           Dead Time   Address         Interface
1.1.1.1           0   FULL/  -        00:00:35    192.168.1.1     Serial2/0
```

## 考試會怎麼考

1. **DR 選舉規則**：先 priority（大贏）再 RID（大贏），priority 0 不參選。
2. **非搶佔**：改 priority 為 255 不會立刻換 DR。要 `clear ip ospf process`。
3. **算 Full adjacency 數**：廣播網段 5 台，DR 有 **4 個** Full（所有鄰居）；DROther 只有 **2 個** Full（DR 和 BDR）。
4. **Point-to-point 無 DR/BDR**；Ethernet 預設 Broadcast；Hello/Dead 都是 10/40（non-broadcast 才是 30/120）。
5. **Hello 224.0.0.5；送給 DR/BDR 是 224.0.0.6**。
6. **兩台 DROther 之間停在 2-Way 是正常，不是 bug**。
7. `ip ospf network` 可改類型；序列線路 `clock rate` 設在 DCE 端。

## Exam Keywords

| English term | 中文 | One-line definition (exam wording) |
|---|---|---|
| DR / BDR | 指定／備用指定路由器 | Designated Router and Backup Designated Router elected on a multi-access segment. |
| DROther | 非 DR/BDR 路由器 | A router on the segment that is neither DR nor BDR. |
| OSPF priority | OSPF 優先權 | Interface value 0-255 (default 1); the highest wins the election; 0 never becomes DR/BDR. |
| nonpreemptive | 非搶佔 | An established DR/BDR keeps its role even if a router with a higher priority joins. |
| broadcast network type | 廣播網路類型 | Default on Ethernet; elects a DR and BDR; Hello 10, Dead 40. |
| point-to-point network type | 點對點網路類型 | No DR/BDR election; the two routers form a full adjacency; Hello 10, Dead 40. |

## 記憶口訣

- 選舉：**「先看分，再看號，大者贏」**（priority → RID，大的贏）。
- **「DR 管全班，DROther 只認班長」**。
- 地址：**5 = 全部 OSPF 路由器、6 = DR/BDR**。

## Check-in

**Q1.** Three routers on the same Ethernet broadcast segment boot simultaneously with default OSPF priority `1`: R1 (`RID 1.1.1.1`), R2 (`RID 2.2.2.2`), and R3 (`RID 3.3.3.3`). Which roles are elected?
- A. DR = R1, BDR = R2, DROther = R3
- B. DR = R3, BDR = R2, DROther = R1
- C. DR = R3, BDR = R1, DROther = R2
- D. No DR/BDR is elected on Ethernet

**Q2.** After the election in Q1 completes, an administrator configures `ip ospf priority 200` on R1's Ethernet interface. What happens immediately?
- A. R1 immediately preempts R3 and becomes the new DR
- B. Nothing changes; R3 remains DR and R2 remains BDR because OSPF DR/BDR election is non-preemptive
- C. R1 becomes BDR and R2 becomes DROther
- D. All neighbors drop to `Init`

**Q3.** Five OSPF routers share a single Ethernet broadcast subnet. For any **DROther** router on that subnet, what values appear for `Neighbor Count` and `Adjacent neighbor count` (Full adjacencies)?
- A. Neighbor Count = `4`, Adjacent neighbor count = `4`
- B. Neighbor Count = `4`, Adjacent neighbor count = `2` (only DR and BDR)
- C. Neighbor Count = `2`, Adjacent neighbor count = `2`
- D. Neighbor Count = `5`, Adjacent neighbor count = `1`

<!-- AI-ONLY -->
**Q1 答案：B。**
中文大意：同乙太網段上三台優先權皆為 1 的路由器同時開機（RID 1.1.1.1 / 2.2.2.2 / 3.3.3.3），誰當 DR、BDR？
解析：Priority 平手時比 Router ID **大者勝**：DR = **R3**（3.3.3.3）、BDR = **R2**（2.2.2.2）、DROther = **R1**。

**Q2 答案：B。**
中文大意：選舉完成後把 R1 priority 調成 200，DR 會立刻換人嗎？
解析：**不會！** OSPF DR/BDR 選舉為**非搶佔式（non-preemptive）**，必須等現任 DR/BDR 失效、介面 down 或執行 `clear ip ospf process` 才會重選。

**Q3 答案：B。**
中文大意：同一個廣播網段有 5 台 OSPF 路由器，其中一台 DROther 的鄰居總數（Neighbor Count）與完整鄰接數（Adjacent neighbor count）各為多少？
解析：網段內除了自己以外有 **4** 個鄰居（Neighbor Count = 4），但 DROther 只與 DR 和 BDR 達 `FULL`（Adjacent = **2**），與另兩台 DROther 維持在正常的 `2-Way`！

**答錯引導：** Q3 若選 A，提醒「只有 DR 與 BDR 才跟大家全部 FULL，DROther 之間只停在 2-Way！」
<!-- /AI-ONLY -->

## 來源

- RFC 2328 — OSPF Version 2（Broadcast / Point-to-Point / NBMA 網路類型、DR/BDR 非搶佔選舉、`224.0.0.5` / `224.0.0.6`、NBMA 30/120）：https://datatracker.ietf.org/doc/html/rfc2328
- Cisco Support — What Does the `show ip ospf interface` Command Reveal?（priority 0–255 預設 1、priority 0 不參選）：https://www.cisco.com/c/en/us/support/docs/ip/open-shortest-path-first-ospf/13689-17.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 3.4）：https://learningnetwork.cisco.com/s/ccna-exam-topics
