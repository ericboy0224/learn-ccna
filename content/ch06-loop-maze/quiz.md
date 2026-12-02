---
id: ch06-quiz
title: 迴圈迷宮 章節測驗
chapter: ch06-loop-maze
questions: 15
pass: 80%
xp: 50
---

# 第 6 章測驗：迴圈迷宮（Dr. Dot 主考）

> Dr. Dot：「題目與選項一律英文，這是考場的規矩。解析才是中文。標示 Choose two 的題目要兩個都對才算對。」
> 通過標準：80% 以上（15 題中答對 12 題）。配分依考綱 2.5（Rapid PVST+ 與 STP 工具箱）為主，共 12 題；考綱 2.4（EtherChannel）共 3 題（Q12–Q14）。其中 Q3、Q8、Q11、Q13 為 CLI 輸出判讀，Q4、Q14 為情境題。Choose two 題：Q5、Q7、Q10、Q12、Q14。

---

### Q1 [root-election] [難度 2]
Three switches in VLAN 20 are configured as follows. Which switch becomes the root bridge for VLAN 20?

```
SW-A   no STP configuration           MAC 0000.0C00.0001
SW-B   spanning-tree vlan 20 priority 28672   MAC 0000.0C00.0FFF
SW-C   spanning-tree vlan 20 root primary     MAC FFFF.FFFF.FFFF
```

A. SW-A, because it has the lowest MAC address
B. SW-B, because its priority is a multiple of 4096
C. SW-C, because it has the lowest bridge priority
D. No switch; the election ends in a tie

<!-- AI-ONLY -->
答案：C
中文大意：VLAN 20 裡三台交換器，誰會當選 root bridge？
解析：先比 bridge priority（含 extended system ID = VLAN 20），小的贏。SW-C 的 `root primary` 在其他交換器都沒有更低 priority 時設成 24576，顯示 24596；SW-B 是 28672 + 20 = 28692；SW-A 是預設 32768 + 20 = 32788。MAC 只有在 priority 相同時才比，所以 A 錯（MAC 最小但 priority 最大）；B 的「4096 的倍數」是合法值而非勝出條件；D 錯，BID 含 MAC，不會平手。（已用 python3 -I 驗算。）
<!-- /AI-ONLY -->

### Q2 [bridge-priority] [難度 1]
An engineer wants to set the bridge priority for VLAN 5 with `spanning-tree vlan 5 priority <value>`. Which value does the switch accept?

A. 20000
B. 28000
C. 36864
D. 40000

<!-- AI-ONLY -->
答案：C
中文大意：哪一個 priority 值能被設定？
解析：priority 必須是 4096 的倍數（0–61440）。36864 = 9 × 4096 合法；20000、28000、40000 都不是 4096 的倍數，IOS 會回覆 `% Bridge Priority must be in increments of 4096.`（確切文字以實機為準）。原因：Bridge priority 欄位 16 bit 中，低 12 bit 是 extended system ID（VLAN ID），管理者只能動前 4 bit。（已用腳本驗算。）
<!-- /AI-ONLY -->

### Q3 [show-spanning-tree] [難度 2]
Refer to the exhibit. Both Gi0/1 and Gi0/2 on SW2 connect to the root bridge SW1 over Gigabit links. Why is Gi0/2 not forwarding?

```
SW2# show spanning-tree

VLAN0001
  Spanning tree enabled protocol ieee
  Root ID    Priority    24577
             Address     0001.4A3B.2C11
             Cost        4
             Port        25 (GigabitEthernet0/1)
             Hello Time   2 sec  Max Age 20 sec  Forward Delay 15 sec

  Bridge ID  Priority    32769  (priority 32768 sys-id-ext 1)
             Address     0001.4A3B.2C22
             Hello Time   2 sec  Max Age 20 sec  Forward Delay 15 sec
             Aging Time  300 sec

Interface        Role Sts Cost      Prio.Nbr Type
---------------- ---- --- --------- -------- ------------------------
Fa0/5            Desg FWD 19        128.5    P2p
Gi0/1            Root FWD 4         128.25   P2p
Gi0/2            Altn BLK 4         128.26   P2p
```

A. Gi0/2 is administratively shut down.
B. Both uplinks have the same root path cost, and the tie was broken in favor of Gi0/1, so Gi0/2 is an alternate port.
C. Gi0/2 is the root port and Gi0/1 is blocked.
D. PortFast moved Gi0/2 into the blocking state.

<!-- AI-ONLY -->
答案：B
中文大意：SW2 的 Gi0/2 為什麼不轉送？
解析：兩條上行 cost 都是 4（介面表）、對面都是 root SW1，所以比對面的 port ID：Gi0/1 接 SW1 較小的 port ID，勝出成為 root port；Gi0/2 是 Altn／BLK。A 錯，被 shutdown 的埠不會出現在這張表；C 與 Role 欄矛盾；D 錯，PortFast 不會讓埠 blocking。另外注意 Root ID 區的 `Cost 4` 是「到 root 的總 cost」，介面表的 Cost 是單一介面 cost（兩者剛好相同，因為 root 直連）。（已用腳本驗算角色。）
<!-- /AI-ONLY -->

### Q4 [root-port-cost] [難度 3]
Refer to the topology. SW1 is the root bridge (priority 24576). SW2 has MAC 0000.0C00.00AA and SW3 has MAC 0000.0C00.00BB; both use the default priority. All STP costs use the default short method.

```
SW1 Fa0/1 ─── 100 Mbps ─── Fa0/1 SW2
SW1 Fa0/2 ─── 100 Mbps ─── Fa0/2 SW3
SW2 Gi0/1 ─── 1 Gbps   ─── Gi0/1 SW3
```

Which port is in the blocking state?

A. SW1 Fa0/1
B. SW2 Gi0/1
C. SW3 Gi0/1
D. SW3 Fa0/2

<!-- AI-ONLY -->
答案：C
中文大意：根據拓樸，哪個埠被封鎖？
解析：SW2 與 SW3 的 root port 都是直連 root 的 FastEthernet（root path cost 19）；若改走 Gigabit 繞對方，需 19 + 4 = 23，較差。SW2—SW3 這條 Gigabit 線兩端 root path cost 都是 19，平手後比 Bridge ID：SW2 的 MAC 較小 → SW2 Gi0/1 是 designated、SW3 Gi0/1 是 Alternate（blocking）。陷阱：「Gigabit 比較快，所以不會被擋」是錯的；這裡決定角色的是 root path cost 與 Bridge ID。A、D 是 root port 或 designated port，均為 forwarding。（已用腳本驗算。）
<!-- /AI-ONLY -->

### Q5 [stp-states] [難度 2]
Which two statements about 802.1D STP port states are true? (Choose two.)

A. A port in the listening state sends and receives BPDUs but does not learn MAC addresses.
B. A port in the blocking state learns MAC addresses but does not forward frames.
C. A port in the learning state forwards data frames while it builds the MAC address table.
D. A port in the forwarding state learns MAC addresses and forwards data frames.

<!-- AI-ONLY -->
答案：A、D
中文大意：選兩個關於 802.1D 狀態的正確敘述。
解析：A：Listening 收送 BPDU，不學 MAC、不轉送。D：Forwarding 學 MAC 並轉送資料。B 錯：Blocking 不學 MAC、不轉送（只收 BPDU）；C 錯：Learning 只建立 MAC table，不轉送資料。若玩家只選一個，指出「你抓到其中 1 個」。
<!-- /AI-ONLY -->

### Q6 [stp-timers] [難度 1]
With default 802.1D timers, a port that is transitioning to forwarding enters the listening state and then the learning state. How many seconds pass before the port forwards data frames?

A. 2
B. 20
C. 30
D. 50

<!-- AI-ONLY -->
答案：C
中文大意：進入 listening 之後，預設計時器下多久開始轉送資料？
解析：Listening 15 秒 + Learning 15 秒（forward delay 各一次）= 30 秒。A 是 hello；B 是 max age；D（20 + 15 + 15）是間接失效、必須先等 max age 的最壞情況，不是從 Listening 開始算。
<!-- /AI-ONLY -->

### Q7 [portfast-scope] [難度 2]
An engineer enters the following commands in global configuration mode on an access switch:

```
spanning-tree portfast default
spanning-tree portfast bpduguard default
```

Which two statements are true? (Choose two.)

A. PortFast is enabled on all access ports.
B. PortFast is enabled on all trunk ports.
C. BPDU Guard is enabled on all ports that have PortFast enabled.
D. BPDU Guard is enabled on every port, including trunks.

<!-- AI-ONLY -->
答案：A、C
中文大意：兩條全域指令各自的範圍是什麼？
解析：`portfast default` 只對 access 埠生效（trunk 要用介面指令 `spanning-tree portfast trunk`）；`portfast bpduguard default` 套用在所有已啟用 PortFast 的埠，不是所有 access 埠或所有埠。B、D 範圍太大。
<!-- /AI-ONLY -->

### Q8 [bpdu-guard] [難度 2]
Refer to the exhibit. A user connected an unmanaged switch to the access port Gi0/1.

```
%SPANTREE-2-BLOCK_BPDUGUARD: Received BPDU on port Gi0/1 with BPDU Guard enabled. Disabling port.
%PM-4-ERR_DISABLE: bpduguard error detected on Gi0/1, putting Gi0/1 in err-disable state
%LINK-3-UPDOWN: Interface GigabitEthernet0/1, changed state to down
```

Which statement is true?

A. Gi0/1 is in the err-disabled state and stays down until the cause is removed and the port is re-enabled, or until ErrDisable Recovery re-enables it.
B. Gi0/1 is in the root-inconsistent state and recovers automatically when the BPDUs stop.
C. Gi0/1 moved to the listening state and will forward after 15 seconds.
D. Gi0/1 became a trunk port to the new switch.

<!-- AI-ONLY -->
答案：A
中文大意：BPDU Guard 觸發後，Gi0/1 的狀態是什麼？
解析：BPDU Guard 收到任何 BPDU 就把介面 err-disabled（等同被關掉）。處理順序：先拔掉非法交換器，再 `shutdown` / `no shutdown`，或啟用 ErrDisable Recovery（預設關閉；啟用後預設間隔 300 秒）。B 描述的是 Root Guard 的行為（自動恢復）；C、D 與 BPDU Guard 無關。
<!-- /AI-ONLY -->

### Q9 [root-guard] [難度 2]
A service provider connects customer switches to its own switched network. The provider must keep its own switch as the root bridge, even if a customer switch advertises a better bridge ID, and the customer link must remain usable when the customer stops sending superior BPDUs. Which feature should the provider enable on the ports that face the customers?

A. BPDU Guard
B. Root Guard
C. Loop Guard
D. PortFast

<!-- AI-ONLY -->
答案：B
中文大意：服務商要避免客戶交換器搶走 root，且客戶不再送 superior BPDU 後鏈路要能恢復，該用哪個功能？
解析：Root Guard 設在面向不受控交換器的 designated 埠；收到 superior BPDU 時埠進入 root-inconsistent 並封鎖資料，對方不再送 superior BPDU 後自動恢復。A（BPDU Guard）收到任何 BPDU 就 err-disabled，需要人工或 recovery，且客戶的交換器本來就會送 BPDU；C（Loop Guard）防的是 BPDU 消失造成的 loop，設在 root／alternate 埠，且與 Root Guard 不能同時用在同一個埠；D（PortFast）沒有防護功能。
<!-- /AI-ONLY -->

### Q10 [rapid-pvst] [難度 2]
Which two statements describe differences between 802.1D STP and Rapid PVST+? (Choose two.)

A. In Rapid PVST+, switches other than the root bridge also generate BPDUs from their designated ports.
B. Rapid PVST+ uses five port states, including a listening state.
C. Rapid PVST+ combines the 802.1D disabled, blocking and listening states into the discarding state.
D. Rapid PVST+ elects the root bridge by the highest bridge priority.

<!-- AI-ONLY -->
答案：A、C
中文大意：選兩個 802.1D 與 Rapid PVST+ 的差異。
解析：A：Rapid 的所有交換器都從自己的 designated port 產生 BPDU（802.1D 收斂後只有 root 產生）。C：狀態由五種簡化為 Discarding／Learning／Forwarding。B 錯，Listening 不再使用；D 錯，選舉規則不變，仍是 bridge ID 最小者當選。
<!-- /AI-ONLY -->

### Q11 [rstp-roles] [難度 3]
Refer to the exhibit. SW2 runs Rapid PVST+. Fa0/3 and Fa0/4 on SW2 connect to the same hub. What does the output indicate about Fa0/4?

```
SW2# show spanning-tree

VLAN0001
  Spanning tree enabled protocol rstp
  ...
Interface        Role Sts Cost      Prio.Nbr Type
---------------- ---- --- --------- -------- ------------------------
Fa0/1            Root FWD 19        128.1    P2p
Fa0/3            Desg FWD 19        128.3    Shr
Fa0/4            Back BLK 19        128.4    Shr
```

A. Fa0/4 is an alternate port because it received a superior BPDU from another switch.
B. Fa0/4 is a backup port because it received a superior BPDU from another port on SW2; it is in the discarding state.
C. Fa0/4 is an edge port that moves immediately to forwarding.
D. Fa0/4 is a root port that is waiting for the listening timer.

<!-- AI-ONLY -->
答案：B
中文大意：SW2 的 Fa0/4 是什麼角色？
解析：`Back` = Backup port，Sts 欄的 `BLK` 在 Rapid PVST+ 代表 discarding。Backup 的 superior BPDU 來自**同一台交換器**的另一個埠（Fa0/3 是這個 segment 的 designated port）；Type `Shr` 表示 shared（接 hub，半雙工）。A 描述的是 Alternate（來自別台）；C 錯，edge 要用 PortFast，且此埠並未 forwarding；D 錯，role 是 Back，且 Rapid PVST+ 沒有 listening 狀態。（拓樸已用腳本驗算：SW2 的 Fa0/3 較小 Port ID 為 designated，Fa0/4 為 Backup。）
<!-- /AI-ONLY -->

### Q12 [etherchannel-modes] [難度 2]
Which two configurations form a working EtherChannel between two switches? (Choose two.)

A. SW1 `channel-group 1 mode active`; SW2 `channel-group 1 mode passive`
B. SW1 `channel-group 1 mode passive`; SW2 `channel-group 1 mode passive`
C. SW1 `channel-group 1 mode desirable`; SW2 `channel-group 1 mode auto`
D. SW1 `channel-group 1 mode active`; SW2 `channel-group 1 mode auto`
E. SW1 `channel-group 1 mode on`; SW2 `channel-group 1 mode passive`

<!-- AI-ONLY -->
答案：A、C
中文大意：選兩個能成功組成 EtherChannel 的設定。
解析：A：LACP 一端主動、一端被動，成功。C：PAgP 的 desirable／auto，成功（Cisco 專有）。B：兩端都被動，沒人先發協商封包。D：active 是 LACP，auto 是 PAgP，協定不同不能互通。E：`on` 不協商，只能對 `on`。口訣：至少一邊主動，且兩邊同協定；`on` 只配 `on`。（配對表已用腳本逐格驗算。）
<!-- /AI-ONLY -->

### Q13 [etherchannel-summary] [難度 2]
Refer to the exhibit. Which statement is true?

```
SW1# show etherchannel summary
Flags:  D - down        P - bundled in port-channel
        I - stand-alone s - suspended
        H - Hot-standby (LACP only)
        R - Layer3      S - Layer2
        U - in use      f - failed to allocate aggregator

Number of channel-groups in use: 2
Number of aggregators:           2

Group  Port-channel  Protocol    Ports
------+-------------+-----------+-----------------------------------------------
1      Po1(SU)         LACP      Gi0/1(P)    Gi0/2(P)
2      Po2(SD)         LACP      Gi0/3(s)    Gi0/4(s)
```

A. Po1 is a working Layer 2 EtherChannel, and the member ports of Po2 are suspended, which commonly indicates inconsistent member configuration or a mode mismatch.
B. Po1 is a Layer 3 EtherChannel, and Po2 is in use.
C. Both Po1 and Po2 are working because LACP is listed for both.
D. The member ports of Po2 are hot-standby ports that will replace failed members of Po1.

<!-- AI-ONLY -->
答案：A
中文大意：這個 `show etherchannel summary` 輸出代表什麼？
解析：`Po1(SU)`：S = Layer 2、U = in use，成員 `(P)` 是 bundled，正常。`Po2(SD)`：Layer 2、down；成員 `(s)` 是 suspended，常見原因是兩端 mode 配對錯或成員設定不一致（speed、duplex、switchport mode、native／allowed VLAN）。B 錯，Layer 3 會顯示 `R`；C 錯，Po2 是 down；D 錯，hot-standby 的旗標是 `H`，而且屬於同一個 channel-group。
<!-- /AI-ONLY -->

### Q14 [etherchannel-troubleshoot] [難度 3]
SW1 uses `channel-group 1 mode active` and SW2 uses `channel-group 1 mode passive` on Gi0/1 and Gi0/2. `show etherchannel summary` on SW1 shows `Po1(SD)` with both members flagged `(s)`. On SW1, both members are trunks with native VLAN 99. On SW2, Gi0/1 has native VLAN 99, and Gi0/2 has the default native VLAN 1. Which two actions should the engineer take? (Choose two.)

A. Configure the same native VLAN on all member ports of both switches.
B. Change SW1 to `channel-group 1 mode passive`.
C. Verify that speed and duplex settings match on all member ports.
D. Configure different channel-group numbers on the two switches.
E. Enable PortFast on the member ports.

<!-- AI-ONLY -->
答案：A、C
中文大意：兩端 mode 配對正確但成員被 suspended，應該做哪兩件事？
解析：`active/passive` 已是合法配對，問題在成員埠不一致：同一個 channel 的成員 speed、duplex、switchport mode、native VLAN、allowed VLAN 都要相同，且兩端互相對得上。所以 A（統一 native VLAN）與 C（檢查 speed／duplex）正確。B 會變成 `passive/passive`，反而讓 EtherChannel 無法成形；D：channel-group 編號只在本機有意義，與是否成形無關；E：PortFast 與 EtherChannel 無關，也不該用在交換器之間的連線。
<!-- /AI-ONLY -->

### Q15 [root-secondary] [難度 2]
An engineer enters `spanning-tree vlan 20 root secondary` on SW2. No other switch has a bridge priority lower than the default. What priority does `show spanning-tree vlan 20` display on SW2?

A. 28672
B. 28692
C. 24596
D. 32788

<!-- AI-ONLY -->
答案：B
中文大意：在 SW2 執行 `root secondary`，`show spanning-tree vlan 20` 顯示的 priority 是多少？
解析：`root secondary` 把 priority 設成 28672；顯示值再加上 VLAN ID：28672 + 20 = 28692。A 忘了加 VLAN ID；C 是 `root primary`（24576 + 20）；D 是預設 32768 + 20。running-config 裡存的是 `spanning-tree vlan 20 priority 28672`。
<!-- /AI-ONLY -->
