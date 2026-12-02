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

> 比喻在此為止：link type 看的是**雙工**（自動偵測）與**是否設了 PortFast**，不是道路寬窄或連線對象；而且「edge」跟「point-to-point」可以同時成立（下面會看到）。

## 正式說明

### 1. 設定 Rapid PVST+

```
SW3(config)#spanning-tree mode rapid-pvst
```

- 預設因機型而異：Catalyst 2960 的官方文件寫預設是 PVST+（要自己打 `spanning-tree mode rapid-pvst`）；較新的 Catalyst 9000 系列文件提到預設 rapid-pvst。以 `show spanning-tree` 確認。
- `spanning-tree mode` 是全域指令。Cisco 文件指出 NetAcad 的 Packet Tracer 練習使用此指令切換為 rapid PVST；PT 的 STP 模擬有不完整處，不確定時用 `?` 查看。
- 用 `show spanning-tree` 確認：`Spanning tree enabled protocol rstp`（classic 是 `ieee`）。
- 其他選項還有 `pvst`、`mst`（MST 不在 CCNA 範圍）。
- `Sts` 欄位仍顯示 `BLK`，但在 RSTP 的意思是 **Discarding**。

### 2. 看一張有 hub 的拓樸

Day 22 Lab 的拓樸（Packet Tracer）如下，全部 VLAN 1、priority 都是 32769（32768 + 1），**SW1 的 MAC 最小，當 root**（Bridge ID 大小順序為 SW1 < SW3 < SW2 < SW4，是課堂 lab 的給定條件）：

```
 連線清單（共 5 條交換器間連線 + 1 個 hub 區段）：
  1. SW1 F0/1 ── SW2 F0/1
  2. SW2 G0/1 ── SW3 G0/1   （Gigabit，cost 4）
  3. SW2 F0/2 ── SW4 F0/2
  4. SW3 F0/1 ── SW4 F0/1
  5. Hub：SW1 F0/2、SW1 F0/3、SW3 F0/2 三個埠接在同一個 hub
```
（原先的 ASCII 圖不易讀，改為連線清單；拓樸沿用 Day 22 Lab，已用 `python3 -I` 腳本重新驗算下表的 root port 與 blocking 埠。）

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
| **Edge** | 接到終端（PC、server）的埠；直接 forwarding，不需協商 | 與雙工無關（edge 看是否設了 PortFast，雙工另外決定 P2p／Shr） | 在埠上打 `spanning-tree portfast`（RSTP 的 edge port = PortFast） |
| **Point-to-point** | 交換器對交換器的直連線 | **full-duplex** | 自動偵測，預設即是；也可 `spanning-tree link-type point-to-point` |
| **Shared** | 連到 hub 的 collision domain | **half-duplex** | 自動偵測（接 hub 時介面通常協商成半雙工）；也可 `spanning-tree link-type shared`（現實幾乎看不到） |

```
SW4(config)#interface range f0/1 - 2
SW4(config-if-range)#spanning-tree link-type point-to-point
SW4(config-if-range)#interface f0/24
SW4(config-if)#spanning-tree portfast
```

- **沒有** `spanning-tree link-type edge` 這個指令。設定 edge 就是打 **`spanning-tree portfast`**（跟 classic STP 同一個指令）。
- 其實**不用手動設** point-to-point 與 shared：交換器看雙工自動判斷（full → point-to-point；half → shared）。真正一定要自己設的只有 **edge**，因為 PortFast 預設不會開。
- **Edge 與 P2P/Shared 可以同時成立**：接 PC 的埠通常 full-duplex，所以它既是 edge 也是 point-to-point；在真實交換器上 `show spanning-tree` 的 Type 欄位會顯示 `P2p Edge`。接在 hub 後面的終端埠則是 `Shr Edge`。（Packet Tracer 是否顯示 Edge 未查證，以你的 PT 版本為準。）
- 與 role/state 不要混淆：link type 只是在描述**雙工（P2P/shared）**與**是否 PortFast（edge）**。

```
SW1#show spanning-tree        （示意：Type 欄位的樣子；Back 角色在 Sts 欄位仍顯示 BLK）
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
- Cisco 文件：只有 **edge 埠與 point-to-point 埠**可以快速轉換到 forwarding；shared 埠無法使用快速握手，會用傳統 802.1D 的計時器流程。

## 考試會怎麼考

1. 給你一張拓樸（可能有 hub），要你標出每個埠的 **Root / Designated / Alternate / Backup**，並標每條連線的 link type（**edge / point-to-point / shared**）。
2. **陷阱**：「edge」不用 `link-type` 指令設定，用 `spanning-tree portfast`（Cisco 的 `spanning-tree link-type` 只有 `point-to-point` 與 `shared` 兩個選項）。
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

**Q1.** Which command configures an access port that connects to a PC as an edge port in Rapid PVST+?
A. `spanning-tree link-type edge`　B. `spanning-tree mode edge`　C. `spanning-tree link-type portfast`　D. `spanning-tree portfast`

**Q2.** SW1 is the root bridge. Its F0/2 (port ID 128.2) and F0/3 (port ID 128.3) connect to the same hub. All other values are equal. Which roles do these ports have?
A. F0/2 designated, F0/3 backup
B. F0/2 backup, F0/3 designated
C. Both designated
D. F0/2 root, F0/3 alternate

**Q3.** A full-duplex port connected to a PC has `spanning-tree portfast` configured. How does Rapid PVST+ classify the link?
A. Edge only
B. Point-to-point only
C. Both edge and point-to-point
D. Shared

<!-- AI-ONLY -->
**Q1 答案：D。** 中文大意：Rapid PVST+ 中把接 PC 的埠設成 edge port 用哪個指令？沒有 `link-type edge`；edge = PortFast（`spanning-tree portfast`）。A、B、C 都不是有效指令（link-type 只有 point-to-point 與 shared）。
**Q2 答案：A。** 中文大意：root bridge 的兩個埠接同一個 hub，角色為何？同一台交換器、同一個 collision domain：Port ID 較小的 F0/2 是 designated，F0/3 收到來自自己 F0/2 的 superior BPDU，成為 backup（discarding）。B 反了；C 一個 segment 只能有一個 designated；D root bridge 沒有 root port。
**Q3 答案：C。** 中文大意：接 PC 的全雙工 PortFast 埠，link type 為何？全雙工 → point-to-point；有 PortFast → edge；兩者可同時成立，真機 Type 欄位顯示 `P2p Edge`。A、B 只講一半；D shared 需半雙工。
答錯補救：請玩家說明「link type 由雙工與 PortFast 決定，不是由 role 決定」。
<!-- /AI-ONLY -->

## 來源

- Cisco, Understand Rapid Spanning Tree Protocol (802.1w)：link type 由雙工決定（full → point-to-point、half → shared）、edge 對應 PortFast、只有 edge 與 point-to-point 可快速轉換、port roles／Backup — https://www.cisco.com/c/en/us/support/docs/lan-switching/spanning-tree-protocol/24062-146.html
- Cisco Catalyst 2960 Software Configuration Guide（預設 PVST+）— https://www.manualsonline.com/manuals/mfg/cisco_systems/2960_12.html?p=285
- Cisco NetAcad Packet Tracer：Configuring Rapid PVST+（`spanning-tree mode`）— https://cisco.tu-sofia.bg/wp-content/uploads/courses/CCNA3/course/files/2.3.2.2%20Packet%20Tracer%20-%20Configuring%20Rapid%20PVST%20Instructions.pdf
- 考綱 2.5.a／2.5.b／2.5.c：CCNA 200-301 Official Cert Guide 章節 — https://www.oreilly.com/library/view/ccna-200-301-official/9780138229856/ch10.xhtml
- 逐字稿：Day 22 與 Lab（EpazNsLlPps、YG7r4XHy2JU）：拓樸與角色判讀（已腳本驗算）。
- 未能逐條查證：`P2p Edge`／`Shr Edge` 的逐字輸出格式（依常見輸出）、PT 的 2960 是否顯示 Edge 或支援 `spanning-tree link-type`、hub 介面是否一定協商為半雙工。
