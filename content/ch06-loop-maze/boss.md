---
id: ch06-boss
title: Boss 戰：迴圈迷宮的深夜
xp: 150
pass: 全部 4 關通過
---

# ★ Boss 戰：迴圈迷宮的深夜 ★

> 橫幅：`╔═ 第 6 章 · 迴圈迷宮 · 最終試煉 ═╗`

週一清晨，封包城的 NOC 螢幕上全是紅燈：慢、斷斷續續、有人說「整層樓像在爬」。Rooty 把四份 `show` 輸出丟到你桌上，語氣比平常更短：「Hex 昨晚進過機房。他沒有刪設定，他**搬了路障**。」

小交縮在你的口袋裡：「叮……他說，要從『誰是市長』開始，一關一關查。路障擺錯，備援線就是擺設。」
Rooty：「每一關都有驗算。答案不對，我會直接退回。」

**題目與選項為英文（模擬考試）；你的解說可以用中文或英文。**

## 總拓樸

設備：SW1、SW2 為**分配層**交換器（Gi0/1–Gi0/6）；SW3、SW4 為 **2960-24** 接入層交換器（Fa0/1–24、Gi0/1–2）；SW-LAB 是一台**舊實驗室交換器**（Fa0/1–24，預設設定，MAC 最小）。VLAN 10（工程）與 VLAN 20（業務）都跑在這些 trunk 上；STP mode 為 PVST+（classic 802.1D 計時器），cost 使用 short 值（1G = 4、100M = 19）。

```
              ┌────── Gi0/1 ══════ Gi0/1 ──────┐
            [SW1]                             [SW2]
           Gi0/3 Gi0/4                     Gi0/4 Gi0/3
             │     └───── Fa0/1 [SW4] Fa0/2 ─────┘  │
             │                    │ Fa0/24          │
             │              （Hex 會在這裡插一台交換器）
           Gi0/1 ────────────── [SW3] ───────────── Gi0/2
                                  │ Fa0/23
                               [SW-LAB]
```

連線清單（以此為準，已用 `python3 -I` 腳本驗算）：

| 連線 | 速度（cost） |
|---|---|
| SW1 Gi0/1 ─ SW2 Gi0/1 | 1G（4） |
| SW1 Gi0/3 ─ SW3 Gi0/1 | 1G（4） |
| SW2 Gi0/3 ─ SW3 Gi0/2 | 1G（4） |
| SW1 Gi0/4 ─ SW4 Fa0/1 | 100M（19） |
| SW2 Gi0/4 ─ SW4 Fa0/2 | 100M（19） |
| SW3 Fa0/23 ─ SW-LAB Fa0/1 | 100M（19） |

MAC 位址（Port ID 沿用 2960 習慣：Fa0/n = 128.n、Gi0/1 = 128.25、Gi0/2 = 128.26；分配層的 Gi0/n = 128.n）：SW1 0000.0C00.0011、SW2 0000.0C00.0012、SW3 0000.0C00.0013、SW4 0000.0C00.0014、SW-LAB 0000.0C00.0001。**目前全部都是預設 priority 32768。**

---

## 第 1 關：誰當了市長？（Root bridge election）

SW1 上的證據：

```
SW1# show spanning-tree vlan 10

VLAN0010
  Spanning tree enabled protocol ieee
  Root ID    Priority    32778
             Address     0000.0C00.0001
             Cost        23
             Port        3 (GigabitEthernet0/3)
             Hello Time   2 sec  Max Age 20 sec  Forward Delay 15 sec

  Bridge ID  Priority    32778  (priority 32768 sys-id-ext 10)
             Address     0000.0C00.0011
             Hello Time   2 sec  Max Age 20 sec  Forward Delay 15 sec
             Aging Time  300 sec
```

**1-1.** Which switch is the root bridge for VLAN 10, and why?

A. SW1, because it is the distribution switch
B. SW3, because it has the most uplinks
C. SW-LAB, because all switches use the default priority and SW-LAB has the lowest MAC address
D. SW2, because SW1 has no root port

**1-2.** (Task) The design goal: SW1 is the **primary** root for VLAN 10 and the **secondary** root for VLAN 20; SW2 is the primary root for VLAN 20 and the secondary root for VLAN 10. Write the commands for both switches.

**1-3.** After your commands, what priority does `show spanning-tree vlan 20` display on SW1 and on SW2? If SW1 fails, which switch becomes the root bridge for VLAN 10?

<!-- AI-ONLY -->
**答案：1-1 C；1-2、1-3 如下**

1-1 解析：預設 priority 全部相同（VLAN 10 顯示 32778），平手後比 MAC，SW-LAB 的 0000.0C00.0001 最小，所以老舊的實驗室交換器成了 VLAN 10 的 root（Root ID 的 Address 就是證據；`Cost 23` = SW1 Gi0/3 的 4 + SW3 Fa0/23 的 19，已用腳本驗算，root port 是 Gi0/3）。A、B、D 都不是 BID 比較的依據。
中文大意：VLAN 10 的 root 是誰？為什麼？

1-2 標準答案：
```
SW1(config)# spanning-tree vlan 10 root primary
SW1(config)# spanning-tree vlan 20 root secondary
SW2(config)# spanning-tree vlan 20 root primary
SW2(config)# spanning-tree vlan 10 root secondary
```
等效寫法：`spanning-tree vlan 10 priority 24576`／`28672`（running-config 實際存的是 priority）。priority 必須是 4096 的倍數。若玩家寫 `spanning-tree root primary`（沒有 `vlan N`），指出 PVST+ 是 per-VLAN。
中文大意：寫出讓 SW1／SW2 互為 primary／secondary 的指令。

1-3 解析（腳本驗算）：

| VLAN | SW1 顯示 | SW2 顯示 | SW3／SW4／SW-LAB 顯示 | Root |
|---|---|---|---|---|
| 10 | 24586（24576 + 10） | 28682（28672 + 10） | 32778 | SW1 |
| 20 | 28692（28672 + 20） | 24596（24576 + 20） | 32788 | SW2 |

SW1 在 VLAN 20 顯示 **28692**，SW2 在 VLAN 20 顯示 **24596**。SW1 故障時，VLAN 10 的新 root 是 **SW2**（28682 < 32778）。（`root primary` 在其他交換器都是預設 priority 時設成 24576；已有更低 priority 時的調整演算法，lesson 05 標註以官方文件為準，本關不考。）
中文大意：設定後各 VLAN 顯示的 priority，以及 SW1 掛掉後誰接班。
<!-- /AI-ONLY -->

---

## 第 2 關：路障擺在哪裡？（Port roles and load balancing）

root 設好之後（VLAN 10 的 root 是 SW1、VLAN 20 的 root 是 SW2），SW3 上的證據：

```
SW3# show spanning-tree vlan 10

VLAN0010
  Spanning tree enabled protocol ieee
  Root ID    Priority    24586
             Address     0000.0C00.0011
             Cost        4
             Port        25 (GigabitEthernet0/1)
  Bridge ID  Priority    32778  (priority 32768 sys-id-ext 10)
             Address     0000.0C00.0013
             ...
Interface        Role Sts Cost      Prio.Nbr Type
---------------- ---- --- --------- -------- ------------------------
Fa0/23           Desg FWD 19        128.23   P2p
Gi0/1            Root FWD 4         128.25   P2p
Gi0/2            Altn BLK 4         128.26   P2p
```

**2-1.** Why is SW3 Gi0/2 blocking in VLAN 10?

A. Its cost is higher than Gi0/1.
B. Gi0/2 connects to a device that does not run STP.
C. Through SW2 its root path cost is 8 (4 + 4), which is higher than the cost of 4 through Gi0/1, so Gi0/2 is an alternate port.
D. PortFast is enabled on Gi0/2.

**2-2.** (Task) List every blocking port (Altn) in VLAN 10 and in VLAN 20 across SW1–SW4 and SW-LAB, and state SW4's root path cost in each VLAN.

**2-3.** Which statement describes the result for the two VLANs?

A. All traffic uses the same links in both VLANs because there is only one root bridge in PVST+.
B. The blocked ports are different in VLAN 10 and VLAN 20, so both uplinks of SW3 and SW4 carry traffic for one of the VLANs.
C. SW3 Gi0/1 and SW3 Gi0/2 are both blocked in VLAN 20.
D. SW-LAB becomes the root bridge in VLAN 20.

<!-- AI-ONLY -->
**答案：2-1 C；2-2 如下；2-3 B**

2-1 解析：SW3 經 Gi0/1 直連 SW1（root path cost 4）；經 Gi0/2 先到 SW2（SW2 的 root path cost 是 4）再加上 SW3 自己收 BPDU 的 Gi0/2 cost 4 = **8**，較高。另外，Gi0/2 這條線 SW2 端（rc 4，Bridge ID 28682）優於 SW3（rc 4，Bridge ID 32778），所以 SW2 Gi0/3 是 designated、SW3 Gi0/2 是 Altn／BLK。A 錯：兩個埠的介面 cost 都是 4，差別在 root path cost（經 SW2 要 8）；B 錯：對面是 SW2，會跑 STP；D 錯：PortFast 與封鎖無關。
中文大意：SW3 Gi0/2 為什麼 blocking？

2-2 腳本驗算結果：

| VLAN | root | Altn（blocking）埠 | 其他重點 |
|---|---|---|---|
| 10 | SW1 | **SW3 Gi0/2**、**SW4 Fa0/2** | SW2 root path cost 4（Gi0/1 Root）；SW3 cost 4（Gi0/1 Root）；**SW4 cost 19**（Fa0/1 Root）；SW-LAB cost 23（Fa0/1 Root）；SW3 Fa0/23 Desg |
| 20 | SW2 | **SW3 Gi0/1**、**SW4 Fa0/1** | SW1 cost 4（Gi0/1 Root）；SW3 cost 4（Gi0/2 Root）；**SW4 cost 19**（Fa0/2 Root）；SW-LAB cost 23（Fa0/1 Root） |

SW4 在兩個 VLAN 的 root path cost 都是 **19**（只有一條 FastEthernet 直連該 VLAN 的 root）。SW-LAB 在兩個 VLAN 都是 23（19 + 4）。
中文大意：每個 VLAN 被封鎖的埠，以及 SW4 的 root path cost。

2-3 解析：B。兩個 VLAN 的 root 不同，被封鎖的埠也不同，SW3 與 SW4 的兩條上行線各被其中一個 VLAN 使用，這就是 PVST+ per-VLAN load balancing。A 錯（PVST+ 每 VLAN 一個 instance）；C 錯（每台非 root 只有一個 root port，只有一個上行被封鎖）；D 錯（SW-LAB 是預設 priority，已輸）。
中文大意：兩個 VLAN 的結果有什麼特徵？

評分提示：玩家若沒有說出「被封鎖的是對面較近 root 的另一條線」，追問「為什麼 SW3 Gi0/2 在 VLAN 10 被封鎖，在 VLAN 20 反而是 root port？」
<!-- /AI-ONLY -->

---

## 第 3 關：門口的保全（PortFast, BPDU Guard, Root Guard）

Hex 在 SW4 的 Fa0/24（一個沒有任何保護的使用者孔）插了一台自己的交換器 SW-HEX，priority 設成 **0**，MAC 0000.0C00.0DAD。Rooty 要你說明如果沒擋住會發生什麼事，再把保護設好。

**3-1.** With no protection on Fa0/24, which switch becomes the root bridge for VLAN 10 and VLAN 20, and what priority values does `show spanning-tree` display for it? Which port becomes SW1's root port in VLAN 10, and what is SW1's root path cost?

**3-2.** Which two commands protect the access ports of SW3 and SW4 that connect to end devices, so that PCs forward immediately and an unauthorized switch is shut down? (Choose two.)

A. `spanning-tree portfast`
B. `spanning-tree guard root`
C. `spanning-tree bpduguard enable`
D. `spanning-tree bpdufilter enable`
E. `spanning-tree guard loop`

**3-3.** SW3 Fa0/23 connects to SW-LAB, a switch that you do not fully control. SW3 must always keep the root bridge elsewhere, but the link must come back automatically when SW-LAB stops sending superior BPDUs. Which command do you configure on SW3 Fa0/23, and why must you NOT use PortFast and BPDU Guard on that port?

**3-4.** After you apply the protection, Hex plugs SW-HEX into SW4 Fa0/24 again. Write (a) the log message that appears and (b) the state of Fa0/24, then (c) the steps to restore the port after the switch is removed, and (d) the command that makes recovery automatic with a 60-second interval.

<!-- AI-ONLY -->
**答案：3-1 如下；3-2 A、C；3-3 如下；3-4 如下**

3-1 解析（腳本驗算）：priority 0 + VLAN ID，SW-HEX 在 VLAN 10 顯示 **10**，在 VLAN 20 顯示 **20**，都小於任何 24586／24596，於是 **SW-HEX 成為兩個 VLAN 的 root**（即使 SW1／SW2 已設 root primary——priority 24576 贏不了 0）。VLAN 10 中，SW1 原本是 root（沒有 root port），現在 SW-HEX 才是 root，SW1 的 root port 變成 **Gi0/4**（經 SW4 的兩段 FastEthernet：19 + 19），**SW1 的 root path cost = 38**。SW2 也以 Gi0/4 為 root port，cost 38；SW2 Gi0/1 變成 Altn（VLAN 10）。教學點：使用者孔上的一台交換器就能把全城流量導去一條 100 Mbps 的路。
中文大意：沒保護時誰搶到 root、顯示值、SW1 的 root port 與 cost。

3-2 解析：A（PortFast，讓 PC 直接 forwarding）與 C（BPDU Guard，收到 BPDU 就 err-disabled）。B、E 是 Root Guard、Loop Guard，用途不同；D（BPDU Filter，介面版）不送也不收 BPDU，等於關掉 STP，反而讓 Hex 的交換器無聲接入，也不會被 BPDU Guard 抓到。全域版本：`spanning-tree portfast default` + `spanning-tree portfast bpduguard default`（前者只對 access 埠、後者只對已啟用 PortFast 的埠）。
中文大意：選兩個保護終端埠的指令。

3-3 解析：
```
SW3(config)# interface fa0/23
SW3(config-if)# spanning-tree guard root
```
Root Guard 設在**面向不受控交換器的 designated 埠**（SW3 Fa0/23 在 VLAN 10／20 都是 Desg）；收到 superior BPDU 時埠進入 root-inconsistent，對方不再送 superior BPDU 後**自動恢復**。不能對 Fa0/23 用 PortFast + BPDU Guard：那條線的另一端是**交換器**，PortFast 只能用在終端（可能造成暫時的 bridging loop），BPDU Guard 一收到 BPDU 就 err-disabled，會把正常的實驗室交換器也關掉。
中文大意：對不受控交換器的埠用什麼，為什麼不能用 PortFast／BPDU Guard。

3-4 解析：
(a) `%SPANTREE-2-BLOCK_BPDUGUARD: Received BPDU on port Fa0/24 with BPDU Guard enabled. Disabling port.` 並跟著 `%PM-4-ERR_DISABLE: bpduguard error detected on Fa0/24, putting Fa0/24 in err-disable state`。
(b) **err-disabled**（`show interfaces fa0/24` 顯示 `down, line protocol is down (err-disabled)`）。
(c) 先**拔掉 SW-HEX**（根本原因），再 `shutdown` → `no shutdown`。
(d) `errdisable recovery cause bpduguard` 與 `errdisable recovery interval 60`（ErrDisable Recovery 預設關閉；啟用後預設間隔 300 秒；若 SW-HEX 還插著，每個週期都會再被關一次）。
中文大意：Hex 再插一次時的 log、狀態、恢復步驟與自動恢復指令。

（以上 log 與輸出為依 lesson 06 常見輸出整理的示意；排版以實機為準。）
<!-- /AI-ONLY -->

---

## 第 4 關：兩條線變一條路，再快一點（EtherChannel and Rapid PVST+）

NOC 在 SW1—SW2 之間**多拉了第二條 Gigabit 線**（SW1 Gi0/2 ─ SW2 Gi0/2，cost 4），想用 EtherChannel 綁成一條，並把整個網路升級成 Rapid PVST+。第一次嘗試的證據：

```
SW1(config-if-range)# channel-group 1 mode active       ← Gi0/1–2
SW2(config-if-range)# channel-group 1 mode desirable     ← Gi0/1–2

SW1# show etherchannel summary
Group  Port-channel  Protocol    Ports
------+-------------+-----------+-----------------------------------------------
1      Po1(SD)         LACP      Gi0/1(I)    Gi0/2(I)
```

**4-1.** Before the links are bundled, STP sees two parallel links between SW1 and SW2. Which port is blocking on that pair of links in VLAN 10, and which in VLAN 20?

**4-2.** Why does Po1 not come up, and which change on SW2 fixes it while keeping the standard open protocol?

A. Both ends are LACP, but the port-channel numbers differ.
B. `active` is LACP and `desirable` is PAgP, which cannot negotiate with each other; change SW2 to `channel-group 1 mode passive` (or `active`).
C. `desirable` cannot be used on 1 Gbps ports.
D. Change SW1 to `mode on` so that it ignores the mismatch.

**4-3.** After Po1 is up, which two statements are true? (Choose two.)

A. STP treats Po1 as one logical link, so neither member port is blocked individually.
B. In VLAN 10, Po1 is the root port on SW2 and a designated port on SW1.
C. In VLAN 10, Po1 is the root port on SW1.
D. A single flow between two hosts can use the bandwidth of both member links at the same time.

**4-4.** (Task) Enable Rapid PVST+ on every switch, name the line in `show spanning-tree` that proves it, and compare how long classic STP and Rapid PVST+ need to notice that a neighbor has stopped sending BPDUs (default timers).

<!-- AI-ONLY -->
**答案：4-1 如下；4-2 B；4-3 A、B；4-4 如下**

4-1 解析（腳本驗算）：兩條 Gigabit 平行線 cost 相同（4），比對面 port ID：
- **VLAN 10**（root SW1）：SW2 的 root port 是 Gi0/1（對面 SW1 Gi0/1，port ID 較小），**SW2 Gi0/2 是 Altn**。
- **VLAN 20**（root SW2）：SW1 的 root port 是 Gi0/1（對面 SW2 Gi0/1），**SW1 Gi0/2 是 Altn**。
所以多拉的線在兩個 VLAN 都有一端被封鎖，只當備援，沒有增加頻寬。
中文大意：綁起來之前，每個 VLAN 被擋的是哪個埠。

4-2 解析：B。`active` 是 LACP、`desirable` 是 PAgP（Cisco 專有），協定不同無法互通；成員顯示 `I`（stand-alone）。改 SW2 為 `passive`（或 `active`）即可。A 錯，編號只在本機有意義；C 錯，與速度無關；D 錯，`on` 不協商，只能對 `on`，且 Cisco 文件不建議。成員與 trunk 設定也要兩端一致（native／allowed VLAN）。
中文大意：為什麼綁不起來，怎麼改。

4-3 解析：A、B。Po1 對 STP 是一條邏輯連線，成員不會被各自封鎖；在 VLAN 10 的 root 是 SW1，所以 SW1 的 Po1 是 designated、SW2 的 Po1 是 root port（腳本檢查：只要 Po1 的 cost 不高於單一 Gigabit 的 4，結果就成立；Po1 的實際 cost 依平台與 STP 版本，lesson 10 標註以 `show spanning-tree` 為準）。C 錯，SW1 是 VLAN 10 的 root，沒有 root port；D 錯，負載平衡是 per-flow 雜湊，同一條 flow 固定走同一條成員線。
中文大意：選兩個 Po1 綁好後正確的敘述。

4-4 標準答案：
```
SW1(config)# spanning-tree mode rapid-pvst
（SW2、SW3、SW4 同樣執行）
SW1# show spanning-tree vlan 10
VLAN0010
  Spanning tree enabled protocol rstp
```
關鍵行：`Spanning tree enabled protocol rstp`（classic 是 `ieee`；Sts 欄仍寫 BLK，意思是 discarding）。時間：classic 802.1D 要等 max age = **20 秒**（10 個 hello 沒收到）才判定上游失效，加上 Listening 15 + Learning 15，最壞情況共 **50 秒**才轉送；Rapid PVST+ 連續漏 **3 個 hello（3 × 2 = 6 秒）** 即判定與鄰居失聯，alternate port 可立即接手（Cisco 文件的說法；lesson 08），不必再等 max age 與兩個過渡狀態。接 PC 的埠在 RSTP 下仍用 `spanning-tree portfast`（edge port）。BPDU Guard、Root Guard 在 Rapid PVST+ 下同樣要手動設定。
中文大意：啟用 Rapid PVST+ 的指令與驗證行，以及 classic 與 Rapid 的偵測時間差。
<!-- /AI-ONLY -->

---

## 最終驗收（全部通過才算打倒 Hex）

| 關卡 | 必過項目 |
|---|---|
| 1 | 說出 SW-LAB 為 VLAN 10 root 的原因；寫對 4 行 root primary／secondary；SW1／SW2 在 VLAN 20 顯示 28692／24596；SW1 掛掉時 VLAN 10 的 root 是 SW2 |
| 2 | 找出 VLAN 10 的 Altn 埠（SW3 Gi0/2、SW4 Fa0/2）與 VLAN 20 的 Altn 埠（SW3 Gi0/1、SW4 Fa0/1）；SW4 root path cost 19；說出 per-VLAN load balancing |
| 3 | SW-HEX 顯示 10／20 搶 root；SW1 root port Gi0/4、cost 38；選 A、C；Fa0/23 用 `spanning-tree guard root` 並解釋；err-disabled 恢復步驟 |
| 4 | 綁定前的 blocking 埠（SW2 Gi0/2 於 VLAN 10；SW1 Gi0/2 於 VLAN 20）；active／desirable 協定不匹配與修正；Po1 的 A、B；`rapid-pvst` 與 `protocol rstp`、6 秒與 50 秒 |

<!-- AI-ONLY -->
**評分**：每關過關給 30 XP，全過再加 30 XP，共 150 XP。失敗可重試，每次重試前請玩家回顧弱點（`root-election`、`port-roles`、`bpdu-guard`、`etherchannel-modes`、`rapid-pvst`）。通關時印出 `★ BOSS DEFEATED ★`，Rooty 只說：「還行。」

**驗算說明**：所有 Bridge ID 顯示值、root path cost、blocking 埠、SW-HEX 搶 root 後的 cost 38、平行線的 Altn 位置、Po1 在 cost 1–7 之間的角色穩定性，皆由 `python3 -I` 腳本驗算（STP 角色計算器已用 lesson 03、05、09 的範例拓樸做過回歸比對）。
<!-- /AI-ONLY -->
