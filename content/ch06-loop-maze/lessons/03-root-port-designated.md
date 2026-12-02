---
id: ch06-l03
title: Root Port、Designated Port 與誰被封鎖
days: [20]
videos: [j-bK-EFt9cY, Ev9gy7B5hx0]
exam: [2.5, 2.5.a, 2.5.b]
xp: 10
---

## 故事鉤子

市長（root bridge）選出來了。接下來，Rooty 丟給你一張三角形拓樸：「現在，每台非市長的交換器都要回答一個問題：**我該走哪一條路去見市長？** 然後，每條線上要有且只有一個人負責『轉送』。剩下的那個，去角落站著（blocking）。」

## 比喻

把 root bridge 當成**市政府**，其他交換器是各區公所：

- **Root port（根埠）**：每個區公所「通往市政府、成本最低的那條路」的入口。每台非 root 交換器**剛好一個**。
- **Designated port（指定埠）**：每條道路（每條連線，也就是每個 collision domain）上，**負責把市政府公告帶過去的那一端**，每條線**剛好一個**。
- **Non-designated（Alternate）port**：兩端都想搶，輸的那一端被封鎖，在路邊待命，隨時準備接手。

> 比喻在此為止：市政府／區公所只是幫你記角色；真實判斷只看 cost 與 Bridge ID／Port ID，不看實際距離，也不看跳數（hop count）。

## 正式說明

### 三種 port role

| Role | 狀態 | 誰有 | 一句話 |
|---|---|---|---|
| Root port | Forwarding | 每台**非 root** 交換器各 1 個 | 通往 root 最低 cost 的埠 |
| Designated port | Forwarding | **每個 collision domain**（每條連線）各 1 個 | 該連線上離 root 較近的那一端 |
| Non-designated（Cisco 顯示 **Altn**） | **Blocking** | 其餘的埠 | 防 loop，備援 |

Root bridge 上**沒有** root port、沒有 blocking port，全部是 designated。連到 PC 的埠因為對面不是交換器、沒有其他 STP 設備競爭，也是 designated（會經過 listening／learning 後進入 forwarding，見 L04）。

### Cost 表（必背，short method）

| 介面速度 | STP cost（short） |
|---|---|
| 10 Mbps Ethernet | **100** |
| 100 Mbps FastEthernet | **19** |
| 1 Gbps GigabitEthernet | **4** |
| 10 Gbps TenGigabitEthernet | **2** |

- 這是 STP 的「short」（16-bit，IEEE 802.1D-1998 的舊式）cost 值，也是 CCNA 教材與本教材所有計算使用的數值。
- 另有「long」（32-bit，IEEE 802.1t／802.1D-2004 的新式）cost：10 Mbps = 2,000,000、100 Mbps = 200,000、1 Gbps = 20,000、10 Gbps = 2,000（算法為 20 Tbps ÷ 速度）。
- Cisco IOS 用 `spanning-tree pathcost method {long | short}` 切換。**預設值依平台與版本而異**（傳統 Catalyst 2960／3560 預設 short；部分新平台預設 long，以官方文件與 `show spanning-tree summary` 為準）。同一個網路內各交換器應採用同一種方式，否則比較 cost 會失準。
- 介面 cost 也可以手動改（`spanning-tree cost`），本課不用。

**Root path cost（到 root 的總 cost）**：root bridge 自己在 BPDU 裡宣告 cost 0；每台交換器收到 BPDU 後，把**自己收到那個 BPDU 的介面（也就是面向 root 的那個埠）的 cost** 加上去，再往下游宣告。所以總 cost = 沿路徑上每台交換器 root port 的 cost 加總。簡單記法：**cost 是在「收到 BPDU 的那一端」加上去的**。

### 決定流程（背成一張圖）

1. **選 Root bridge**：BID 最小。
2. **每台非 root 選 Root port**，依序比：
   1. 最低 **root path cost**
   2. 最低的**對面（sender）交換器 Bridge ID**
   3. 最低的**對面（sender）port ID**（注意是**對面**的，不是自己的）
3. **每個 collision domain 選 Designated port**，依序比：
   1. 該端交換器的 root path cost 較低者
   2. Bridge ID 較低者
   3. Port ID 較低者（同一台交換器的兩個埠接在同一個 collision domain 才會用到）
4. 其他的埠 = non-designated，**blocking**。

兩條常用推論：
- **Root port 的對端一定是 designated**（不然會把自己通往 root 的路堵死）。
- **直接連到 root bridge 的埠**，root 這端一定是 designated；對面如果不是 root port 就是 non-designated。

**Port ID** = port priority（預設 128）+ port 編號，在 `show spanning-tree` 顯示成 `128.<編號>`。編號由平台決定：例如 Catalyst 2960 的 Fa0/1 通常是 `128.1`，Gi0/1 是 `128.25`（接在 24 個 FastEthernet 之後）。一般不用改。

### 範例一：三角形

```
        [SW1]  priority 32768, MAC aaaa.0000.0001   ← Root（BID 最小）
        G0/0    G0/1
         |        |
       G0/1      G0/0
       [SW2]─────[SW3]
          G0/0  G0/1
```

- SW2 priority 32768、MAC aaaa.0000.0002；SW3 priority 32768、MAC aaaa.0000.0003。（SW2 G0/0 接 SW3 G0/1；全是 Gigabit，cost 4）
- SW2 root path cost：經 G0/1 直連 SW1 = 4；經 G0/0（繞 SW3）= 4 + 4 = 8 → **G0/1 是 root port**。
- SW3 同理 → **G0/0 是 root port**。
- SW2—SW3 這條線：兩邊 root path cost 都是 4，平手 → 比 Bridge ID，SW2（MAC 較小）贏 → **SW2 G0/0 是 designated，SW3 G0/1 是 Altn（blocking）**。

（已用 `python3 -I` 腳本驗算。）

### 範例二：四台交換器，含 FastEthernet 與 Gigabit

SW3 的 priority 被調成 24576（VLAN 1 顯示 24577）當 root。SW1、SW2、SW4 都是預設 priority 32768，MAC 依序為 0001.4a3b.2c11、2c22、2c44（SW3 是 2c33）。連線清單（以此為準）：

| 連線 | 介面 | 兩端各自的 cost |
|---|---|---|
| SW1—SW3 | SW1 F0/4 ─ SW3 F0/1 | 19 |
| SW1—SW3 | SW1 F0/3 ─ SW3 F0/2 | 19 |
| SW2—SW3 | SW2 F0/3 ─ SW3 F0/3 | 19 |
| SW1—SW2 | SW1 F0/1 ─ SW2 F0/1 | 19 |
| SW1—SW2 | SW1 F0/2 ─ SW2 F0/2 | 19 |
| SW4—SW3 | SW4 G0/2 ─ SW3 G0/1 | 4 |
| SW2—SW4 | SW2 G0/1 ─ SW4 G0/1 | 4 |

已用腳本驗算的結果（root path cost 與各埠角色）：

| 交換器 | root path cost | Root port | 其餘埠 |
|---|---|---|---|
| SW4 | 4 | G0/2 | G0/1 Desg |
| SW2 | 8（4+4） | G0/1 | F0/1、F0/2 Desg；F0/3 Altn |
| SW1 | 19 | F0/4（兩條直連 SW3 的線平手，比**對面 port ID**：SW3 F0/1 < F0/2） | F0/1、F0/2、F0/3 全 Altn |
| SW3（root） | 0 | 無 | 全部 Desg |

注意 SW2 的 root port 不是「直連 root 的 F0/3」：走 F0/3 cost 19，走 G0/1 繞 SW4 只要 8。**cost 最低，不等於跳數最少。**

## 指令與輸出

```
SW1#show spanning-tree

VLAN0001
  Spanning tree enabled protocol ieee
  Root ID    Priority    24577
             Address     0001.4a3b.2c33
             Cost        19
             Port        4 (FastEthernet0/4)
             Hello Time   2 sec  Max Age 20 sec  Forward Delay 15 sec

  Bridge ID  Priority    32769  (priority 32768 sys-id-ext 1)
             Address     0001.4a3b.2c11
             Hello Time   2 sec  Max Age 20 sec  Forward Delay 15 sec
             Aging Time  300 sec

Interface           Role Sts Cost      Prio.Nbr Type
------------------- ---- --- --------- -------- --------------------------------
Fa0/1               Altn BLK 19        128.1    P2p
Fa0/2               Altn BLK 19        128.2    P2p
Fa0/3               Altn BLK 19        128.3    P2p
Fa0/4               Root FWD 19        128.4    P2p
```

（為依常見 Catalyst 輸出整理的示意；欄寬與細節以實機為準。）

怎麼讀：
- **Root ID** = 現任 root；**Bridge ID** = 我自己。兩者不同 → 我不是 root。
- Root ID 的 `Cost 19` 是**到 root 的總 root path cost**；下方介面表的 `Cost` 只是**那個介面本身**的 cost。
- Cisco 把 non-designated 顯示成 **Altn**（alternate），狀態 **BLK**。

要看 root path 總 cost 與其他細節：

```
SW2#show spanning-tree detail | include Root port|Current root|Bridge Identifier
  Bridge Identifier has priority 32768, sysid 1, address 0001.4a3b.2c22
  Current root has priority 24577, address 0001.4a3b.2c33
  Root port is 25 (GigabitEthernet0/1), cost of root path is 8
```

（這幾行的措辭依常見 IOS 輸出整理，未用實機逐字驗證。）

其他好用的：`show spanning-tree vlan 1`（只看某 VLAN）、`show spanning-tree summary`（各 VLAN 有多少埠在 Blocking／Listening／Learning／Forwarding，L04 會看到）。

## 考試會怎麼考

1. 給拓樸與 Bridge ID，要你標出每個埠的 role 與狀態（Root／Designated／Alternate = Blocking）。
2. **陷阱**：root port tiebreaker 看的是**對面鄰居**的 Bridge ID／Port ID，不是自己的。
3. **陷阱**：`show spanning-tree` 介面表的 Cost 是單一介面 cost，不是總 root path cost；總 cost 在 Root ID 區的 `Cost`。
4. 記熟 short cost 表：10M = 100、100M = 19、1G = 4、10G = 2。
5. 每個 collision domain（每條線）恰好一個 designated port；root bridge 上沒有 root port。
6. 考綱 2.5 以 Rapid PVST+ 為主：Rapid 的角色名稱（root、designated、alternate、backup）與這裡的選舉邏輯相同，後面 L09 會補上。

## Exam Keywords

| English term | 中文 | Definition |
|---|---|---|
| Root port | 根埠 | The port on a non-root switch with the lowest root path cost to the root bridge. |
| Designated port | 指定埠 | The single forwarding port on a segment that has the best path to the root bridge. |
| Non-designated (alternate) port | 非指定埠／替代埠 | A port that is blocking to prevent a Layer 2 loop. |
| Root path cost | 到 root 的總 cost | The cumulative cost of the path to the root bridge, built by adding the cost of the receiving port at each switch. |
| Port ID | 埠識別碼 | Port priority (default 128) plus the port number; used as the last tiebreaker. |

## 記憶口訣

「根在上、根路最短；一線一個指定；輸家坐板凳（Altn/BLK）。cost 記 100、19、4、2。」

## Check-in

**Q1.** Refer to Example 1, but the link between SW1 and SW2 is changed to FastEthernet (SW1 F0/1 to SW2 F0/1, cost 19). The other links stay Gigabit and SW1 is still the root. Which port is the root port on SW2, and which SW2 port is blocking?
A. Root port G0/1 (cost 4); G0/0 blocking
B. Root port G0/0 (cost 8); F0/1 blocking
C. Root port F0/1 (cost 19); G0/0 blocking
D. Root port G0/0 (cost 8); no port is blocking

**Q2.** SW1 is the root bridge. SW3 has two Gigabit links to SW1: SW3 G0/0 to SW1 G0/2, and SW3 G0/1 to SW1 G0/1. Which SW3 port becomes the root port, and why?
A. G0/0, because its local port number is lower
B. G0/1, because it connects to the lower port ID (G0/1) on SW1
C. G0/0, because it connects to the higher port ID on SW1
D. Neither; both ports are root ports

**Q3.** What role does the port at the other end of a root port always have?
A. Root port　B. Alternate port　C. Designated port　D. Disabled port

<!-- AI-ONLY -->
**Q1 答案：B。** 中文大意：把 SW1–SW2 換成 FastEthernet 後，SW2 的 root port 與被封鎖的埠？SW2 經 F0/1 cost 19；經 G0/0 繞 SW3 = 4 + 4 = 8 → G0/0 是 root port（cost 8）。SW1—SW2 這條線：SW1 root cost 0 → SW1 F0/1 是 designated；SW2 F0/1 是 Altn／BLK。A 的 G0/1 在新拓樸中已被換成 F0/1，SW2 沒有 cost 4 的上行；C 只看直連、沒比 cost；D 漏掉 SW2 F0/1 被封鎖。（已用 python3 -I 腳本驗算。）
**Q2 答案：B。** 中文大意：SW3 的 root port 是哪個、為什麼？兩條線 root path cost 都是 4，對面 Bridge ID 也相同（同一台 SW1），最後比**對面 port ID**：SW1 G0/1 < SW1 G0/2，所以連到 SW1 G0/1 的 SW3 G0/1 是 root port；SW3 G0/0 是 Altn／BLK。陷阱：SW3 自己的 G0/0 編號較小（A），但要比的是對面。已用腳本驗算。
**Q3 答案：C。** 中文大意：root port 的對端一定是什麼角色？Designated port。若對端不是 designated，會把這條通往 root 的路堵死。A、B、D 皆不成立。
<!-- /AI-ONLY -->

## 來源

- 搜尋摘要（Cisco Community、NetworkAcademy、Manning 等彙整）：root port 比較順序為最低 root path cost、最低 sender bridge ID、最低 sender port ID；cost 在「收到 BPDU 的埠」加上去 — https://www.networkacademy.io/ccna/spanning-tree/the-spanning-tree-algorithm
- short 值（100／19／4）：Network Lessons（第三方）— https://networklessons.com/spanning-tree/spanning-tree-cost-calculation
- long 值與 `pathcost method` 預設因平台而異：Cisco Community 討論（社群，非官方）— https://community.cisco.com/t5/switching/spanning-tree-short-and-long-cost/m-p/5144861
- Catalyst 6500／4500 手冊鏡像（long 範圍 1–200,000,000、short 1–65,535）— https://www.manualslib.com/manual/441979/Cisco-4500m.html?page=471
- CCNA 200-301 Official Cert Guide Vol 1，Chapter 9（2.5.a／2.5.b 範圍）— https://www.oreilly.com/library/view/ccna-200-301-official/9780135768464/ch09.xhtml
- 未能逐條查證：short 值中 10 Gbps = 2 的官方原文（只在第三方與常識中見到）、long 值公式（20 Tbps ÷ 速度）、`show spanning-tree` 與 `show spanning-tree detail` 輸出逐字排版、port 編號 `128.25`（2960 Gi0/1）。
