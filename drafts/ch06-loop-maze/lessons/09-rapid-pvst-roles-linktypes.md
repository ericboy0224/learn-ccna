---
id: ch06-l09
title: Rapid PVST+ 實戰：角色判讀與 Link Type
days: [22]
videos: [EpazNsLlPps, YG7r4XHy2JU]
exam: [2.5, 2.5.a, 2.5.b, 2.5.c]
xp: 10
---

## 故事鉤子

Rooty 在牆上貼了一張怪拓樸：一個老舊的 **hub** 把幾台交換器的埠黏在一起。「現代城市早就不用 hub 了，」他敲敲圖，「但考官會用它考你 **Backup port**。看懂這張圖，Rapid PVST+ 的角色你就全會了。」

## 比喻

把 Rapid PVST+ 的每條連線想成**不同類型的道路**：

- **Edge**：社區私人車道，只通你家（接 PC），不會有別的路口，可以直接開進去。
- **Point-to-point**：兩個路口之間的專用雙向道（交換器對交換器、full-duplex），兩邊可以直接協調。
- **Shared**：一條共用廣場（hub、half-duplex），好多人擠在同一個 collision domain，沒辦法一對一協調。

> 比喻在此為止：link type 看的是**雙工與連線對象**，不是道路寬窄；而且「edge」跟「point-to-point」可以同時成立（下面會看到）。

## 正式說明

### 1. 設定 Rapid PVST+

```
SW3(config)#spanning-tree mode rapid-pvst
```

- 現代 Cisco 交換器多半預設就是 rapid-pvst，所以平常不需要打；但打一次確認不會錯。
- 用 `show spanning-tree` 確認：`Spanning tree enabled protocol rstp`（classic 是 `ieee`）。
- 其他選項還有 `pvst`、`mst`（MST 不在 CCNA 範圍）。
- `Sts` 欄位仍顯示 `BLK`，但在 RSTP 的意思是 **Discarding**。

### 2. 看一張有 hub 的拓樸

Day 22 Lab 的拓樸（Packet Tracer）如下，全部 VLAN 1、priority 都是 32769（32768 + 1），**SW1 的 MAC 最小，當 root**：

```
                  ┌─────── Hub ───────┐
          SW1 F0/2, F0/3         SW3 F0/2
              ...                     │
   SW1 F0/1 ── SW2 F0/1       SW2 G0/1 ── SW3 G0/1 (Gigabit)
                  SW2 F0/2 ── SW4 F0/2
                              SW3 F0/1 ── SW4 F0/1
```

重點：SW1 的 F0/2、F0/3 與 SW3 的 F0/2 **接到同一個 hub**（同一個 collision domain），其他連線都是交換器之間的直連線，hub 本身**不跑 STP**，不會增加 cost、只是把 frame 複製到所有埠。

**Root bridge 的角色**

- 平常我們說「root bridge 上全部是 designated port」。更精確的說法：**root bridge 在它所連的每個 collision domain 上，都有一個 designated port**。
- 這張圖裡 SW1 的 F0/2、F0/3 在同一個 collision domain：**F0/2（Port ID 較小）是 designated，F0/3 是 Backup port（Discarding）**。這是 root bridge 上出現非 designated 埠的罕見例子。
- 在 classic STP，F0/3 會是 non-designated。

**其他交換器的角色（全部 FastEthernet cost 19，Gigabit cost 4 除外 SW2—SW3 那條）**

| 交換器 | 角色判斷 |
|---|---|
| SW2 | **F0/1 = Root**（直連 SW1，cost 19） |
| SW3 | **F0/2 = Root**（透過 hub 收到 SW1 的 BPDU，hub 不加 cost，所以 cost 也是 19） |
| SW4 | F0/1 與 F0/2 的 root cost 相同，比**鄰居 Bridge ID**：SW3 的 MAC 比 SW2 小 → **F0/1 = Root** |
| SW3 F0/1 | 對面是 SW4 的 root port → **Designated** |
| SW2—SW3（Gigabit）| 兩邊 root cost 都是 19，比 Bridge ID，SW3 較小 → **SW3 G0/1 = Designated，SW2 G0/1 = Alternate** |
| SW2 F0/2—SW4 F0/2 | SW2 root cost 19 < SW4 的 38 → **SW2 F0/2 = Designated，SW4 F0/2 = Alternate** |

連到 PC 的埠都是 designated，不用特別標。

**Alternate vs Backup 一次看懂**

- **Alternate**：superior BPDU 來自**別台交換器**。（SW2 G0/1、SW4 F0/2）
- **Backup**：superior BPDU 來自**自己這台**的另一個介面，只會發生在接 hub 的情境。（SW1 F0/3）

### 3. Link Type：三種道路

| Link type | 是什麼 | 對應雙工 | 怎麼來 |
|---|---|---|---|
| **Edge** | 接到終端（PC、server）的埠；直接 forwarding，不需協商 | 無 | 在埠上打 `spanning-tree portfast`（RSTP 的 edge port = PortFast） |
| **Point-to-point** | 交換器對交換器的直連線 | **full-duplex** | 自動偵測，預設即是；也可 `spanning-tree link-type point-to-point` |
| **Shared** | 連到 hub 的 collision domain | **half-duplex** | 自動偵測；也可 `spanning-tree link-type shared`（現實幾乎看不到） |

```
SW4(config)#interface range f0/1 - 2
SW4(config-if-range)#spanning-tree link-type point-to-point
SW4(config-if-range)#interface f0/24
SW4(config-if)#spanning-tree portfast
```

- **沒有** `spanning-tree link-type edge` 這個指令。設定 edge 就是打 **`spanning-tree portfast`**（跟 classic STP 同一個指令）。
- 其實**不用手動設** point-to-point 與 shared：交換器看雙工自動判斷（full → point-to-point；half → shared）。真正一定要自己設的只有 **edge**，因為 PortFast 預設不會開。
- **Edge 與 P2P/Shared 可以同時成立**：接 PC 的埠通常 full-duplex，所以它既是 edge 也是 point-to-point；在真實交換器上 `show spanning-tree` 的 Type 欄位會顯示 `P2p Edge`。接在 hub 後面的終端埠則是 `Shr Edge`。（Packet Tracer 不顯示 Edge。）
- 與 role/state 不要混淆：link type 只是在描述**雙工（P2P/shared）**與**是否 PortFast（edge）**。

```
SW1#show spanning-tree        （示意：Type 欄位的樣子）
Interface        Role Sts Cost      Prio.Nbr Type
---------------- ---- --- --------- -------- --------------------------------
Fa0/1            Desg FWD 19        128.1    P2p
Fa0/2            Desg FWD 19        128.2    Shr
Fa0/3            Back BLK 19        128.3    Shr
Fa0/24           Desg FWD 19        128.24   Shr Edge
```

Cisco 把角色縮寫成 `Root`、`Desg`、`Altn`、`Back`。

### 4. 速度之外的順手知識

- 有 802.1D 的舊交換器接進來時，那個埠退回 classic 模式，其餘埠繼續快。
- 只有 **edge 埠與 point-to-point 埠**可以完整使用 RSTP 的快速握手；shared 埠因為無法握手，會退回計時器流程。

## 考試會怎麼考

1. 給你一張拓樸（可能有 hub），要你標出每個埠的 **Root / Designated / Alternate / Backup**，並標每條連線的 link type（**edge / point-to-point / shared**）。
2. **陷阱**：「edge」不用 `link-type` 指令設定，用 `spanning-tree portfast`。（官方練習題原題：選 `spanning-tree portfast`，不是 `link-type edge`。）
3. **陷阱**：root bridge 不一定「所有埠都是 designated」，在 hub 情境下可能有 Backup port。
4. **陷阱**：Hub 不跑 STP，不會增加 root cost。
5. 「哪個選配功能讓接終端的埠立刻 forwarding？」→ **PortFast**（RSTP 稱 edge port），不是 BPDU Guard、Root Guard、Loop Guard、BPDU Filter。

## Exam Keywords

| English term | 中文 | Definition |
|---|---|---|
| Edge port | 邊緣埠 | A port connected to an end host that moves directly to forwarding. It is configured with PortFast. |
| Point-to-point link | 點對點連線 | A full-duplex link directly between two switches. |
| Shared link | 共享連線 | A half-duplex link connected to a hub. |
| spanning-tree mode rapid-pvst | 啟用 Rapid PVST+ | Global command that enables Rapid PVST+. |
| Collision domain (segment) | 碰撞網域 | A network segment where devices can cause frame collisions. Each segment has exactly one designated port. |
| Superior BPDU | 較優 BPDU | A BPDU that advertises a better (lower) root, cost, or bridge ID than the receiving port would send. |

## 記憶口訣

「Alternate 來自別人、Backup 來自自己；Edge 靠 PortFast，P2P 看全雙工，Shared 才是 hub。」

## Check-in

**Q1.** 在 RSTP 要把接 PC 的埠設成 edge port，應該下哪個指令？
A. `spanning-tree link-type edge`　B. `spanning-tree mode edge`　C. `spanning-tree link-type portfast`　D. `spanning-tree portfast`

**Q2.** SW1 是 root bridge，它的 F0/2 與 F0/3 接到同一個 hub，兩個埠 Port ID 分別是 128.2 與 128.3。這兩個埠的 role 是什麼？

**Q3.** 一個接 PC 的 full-duplex 埠已經打了 `spanning-tree portfast`，它的 link type 是 edge 還是 point-to-point？

<!-- AI-ONLY -->
**Q1 答案**：D。沒有 link-type edge 這個指令；edge = PortFast。
**Q2 答案**：F0/2 = Designated（Port ID 較小）；F0/3 = Backup（Discarding），因為 superior BPDU 來自同一台交換器的另一個介面。
**Q3 答案**：兩者都是。full-duplex = point-to-point；PortFast = edge。真實交換器的 Type 欄位顯示 `P2p Edge`。
<!-- /AI-ONLY -->

## 來源

- 逐字稿：Day 22（EpazNsLlPps）與 Day 22 Lab（YG7r4XHy2JU）：角色判讀、link type、portfast = edge、Alternate／Backup 差異。
- Cisco, *Understand Rapid Spanning Tree Protocol (802.1w)*：full-duplex 視為 point-to-point、half-duplex 視為 shared、edge 對應 PortFast。https://www.cisco.com/c/en/us/support/docs/lan-switching/spanning-tree-protocol/24062-146.html
