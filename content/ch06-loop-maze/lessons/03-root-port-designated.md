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

- **Root port（根埠）**：每個區公所「通往市政府、車程最短的那條路」的入口。每台非 root 交換器**剛好一個**。
- **Designated port（指定埠）**：每條道路（每個 collision domain，也就是每條連線）上，**負責把市政府公告帶過去的那一端**，每條線**剛好一個**。
- **Non-designated（Alternate）port**：兩端都想搶，輸的那一端被封鎖，在路邊待命，隨時準備接手。

> 比喻在此為止：市政府／區公所只是幫你記角色；真實判斷只看 cost 與 Bridge ID／Port ID，不看實際距離。

## 正式說明

### 三種 port role

| Role | 狀態 | 誰有 | 一句話 |
|---|---|---|---|
| Root port | Forwarding | 每台**非 root** 交換器各 1 個 | 通往 root 最低 cost 的埠 |
| Designated port | Forwarding | **每個 collision domain**（每條連線）各 1 個 | 該連線上離 root 較近的那一端 |
| Non-designated（Cisco 顯示 **Altn**） | **Blocking** | 其餘的埠 | 防 loop，備援 |

Root bridge 上**沒有** root port、沒有 blocking port，全部是 designated。連到 PC 的埠因為收不到 BPDU，也是 designated（forwarding）。

### Cost 表（必背，short method）

| 介面速度 | STP cost |
|---|---|
| 10 Mbps Ethernet | **100** |
| 100 Mbps FastEthernet | **19** |
| 1 Gbps GigabitEthernet | **4** |
| 10 Gbps TenGigabitEthernet | **2** |

**Root cost** = 沿路徑上所有「**送出**介面」cost 的總和。只算**往 root 方向送出的那一端**，接收的那端不算。root bridge 自己宣告 cost 0；每台交換器收到 BPDU 後，加上自己收到那個介面的 cost，再往下游宣告。

### 決定流程（背成一張圖）

1. **選 Root bridge**：BID 最小。
2. **每台非 root 選 Root port**，依序比：
   1. 最低 **root cost**
   2. 最低的**鄰居 Bridge ID**
   3. 最低的**鄰居端 Port ID**（注意是**對面**的，不是自己的）
3. **每個 collision domain 選 Designated port**，依序比：
   1. 該端交換器的 root cost 較低者
   2. Bridge ID 較低者
   3. （Port ID，同一台交換器兩個埠在同一個 collision domain 才會用到）
4. 其他的埠 = non-designated，**blocking**。

兩條常用推論：
- **Root port 的對端一定是 designated**（不然會把自己通往 root 的路堵死）。
- **直接連到 root bridge 的埠**，對 root 這端一定是 designated；對面如果不是 root port 就是 non-designated。

**Port ID** = port priority（預設 128）+ port 編號，例如 `128.1` 是 G0/0、`128.2` 是 G0/1（編號依介面順序，一般不用去改）。

### 範例一：三角形

```
        [SW1] 32769 / aaaa.0001   ← Root（MAC 最小）
        G0/0   G0/1
         |       |
      G0/1       G0/0
      [SW2]──────[SW3]
          G0/0  G0/1
```
（SW2 G0/0 接 SW3 G0/1；全是 Gigabit，cost 4）

- SW2 root cost：經 G0/1 = 4；經 G0/0（繞 SW3）= 4 + 4 = 8 → **G0/1 是 root port**。
- SW3 同理 → **G0/0 是 root port**。
- SW2—SW3 這條線：兩邊 root cost 都是 4，平手 → 比 Bridge ID，SW2（MAC 較小）贏 → **SW2 G0/0 是 designated，SW3 G0/1 是 Altn（blocking）**。

### 範例二：含 FastEthernet 的四台交換器

SW3 的 priority 被調成 24576（顯示 24577）當 root，SW1—SW2 之間、SW1/SW2—SW3 之間有 FastEthernet（19）也有 Gigabit（4）：

```
   SW1 ─(FE x2)─ SW2 ─(G0/1)─ SW4
    │              │            │
   (FE x2)       (FE F0/3)    (G0/2)
    └─────────── SW3 (Root) ─────┘
```

連線清單（以此為準）：

| 連線 | 介面 | cost |
|---|---|---|
| SW1—SW3 | SW1 F0/4 ─ SW3 F0/1 | 19 |
| SW1—SW3 | SW1 F0/3 ─ SW3 F0/2 | 19 |
| SW2—SW3 | SW2 F0/3 ─ SW3 F0/3 | 19 |
| SW1—SW2 | F0/1 ─ F0/1、F0/2 ─ F0/2 | 19 |
| SW4—SW3 | SW4 G0/2 ─ SW3 G0/1 | 4 |
| SW2—SW4 | SW2 G0/1 ─ SW4 G0/1 | 4 |

已用腳本驗算的結果：

| 交換器 | root cost | Root port | 其餘 |
|---|---|---|---|
| SW4 | 4 | G0/2 | G0/1 Desg |
| SW2 | 8（4+4） | G0/1 | F0/1、F0/2 Desg；F0/3 Altn |
| SW1 | 19 | F0/4（兩條直連 SW3 的線平手，比**鄰居 port ID**：SW3 F0/1 < F0/2） | F0/1、F0/2、F0/3 全 Altn |

注意 SW2 的 root port 不是「直連 root 的 F0/3」：走 F0/3 cost 19，走 G0/1 繞 SW4 只要 8。**最短不等於跳數最少。**

## 指令與輸出

```
SW1#show spanning-tree

VLAN0001
  Spanning tree enabled protocol ieee
  Root ID    Priority    24577
             Address     0001.4A3B.2C33
             Cost        19
             Port        4 (FastEthernet0/4)
             Hello Time   2 sec  Max Age 20 sec  Forward Delay 15 sec

  Bridge ID  Priority    32769  (priority 32768 sys-id-ext 1)
             Address     0001.4A3B.2C11
             Hello Time   2 sec  Max Age 20 sec  Forward Delay 15 sec
             Aging Time  300 sec

Interface        Role Sts Cost      Prio.Nbr Type
---------------- ---- --- --------- -------- --------------------------------
Fa0/1            Altn BLK 19        128.1    P2p
Fa0/2            Altn BLK 19        128.2    P2p
Fa0/3            Altn BLK 19        128.3    P2p
Fa0/4            Root FWD 19        128.4    P2p
```

怎麼讀：
- **Root ID** = 現任 root；**Bridge ID** = 我自己。兩者不同 → 我不是 root。
- Root ID 的 `Cost 19` 是**到 root 的總 cost**；下方介面表的 `Cost` 只是**那個介面本身**的 cost。
- Cisco 把 non-designated 顯示成 **Altn**（alternate），狀態 **BLK**。

要看 root path 總 cost 與其他細節：

```
SW2#show spanning-tree detail | include Root port|Current root|Bridge Identifier
  Bridge Identifier has priority 32768, sysid 1, address 0001.4A3B.2C22
  Current root has priority 24577, address 0001.4A3B.2C33
  Root port is 25 (GigabitEthernet0/1), cost of root path is 8
```

其他好用的：`show spanning-tree vlan 1`（只看某 VLAN）、`show spanning-tree summary`（各 VLAN 有多少埠在 Blocking/Listening/Learning/Forwarding）。

## 考試會怎麼考

1. 給拓樸與 Bridge ID，要你標出每個埠的 role 與狀態（Root / Designated / Alternate=Blocking）。
2. **陷阱**：root port tiebreaker 看的是**對面鄰居**的 Bridge ID / Port ID，不是自己的。
3. **陷阱**：`show spanning-tree` 介面表的 Cost 是單一介面 cost，不是總 root cost。
4. 記熟 cost 表：10M=100、100M=19、1G=4、10G=2。
5. 每個 collision domain（每條線）恰好一個 designated port；root bridge 上沒有 root port。

## Exam Keywords

| English term | 中文 | Definition |
|---|---|---|
| Root port | 根埠 | The port on a non-root switch with the lowest root path cost to the root bridge. |
| Designated port | 指定埠 | The single forwarding port on a segment that has the best path to the root bridge. |
| Non-designated (alternate) port | 非指定埠／替代埠 | A port that is blocking to prevent a Layer 2 loop. |
| Root path cost | 到 root 的總 cost | The sum of the outgoing interface costs along the path to the root bridge. |
| Port ID | 埠識別碼 | Port priority (default 128) plus the port number; used as the last tiebreaker. |

## 記憶口訣

「根在上、根路最短；一線一個指定；輸家坐板凳（Altn/BLK）。cost 記 100、19、4、2。」

## Check-in

**Q1.** 拓樸同範例一，但 SW1 G0/0—SW2 G0/1 這條線換成 FastEthernet（SW1 F0/1—SW2 F0/1，cost 19），其餘不變（SW1 仍是 root）。SW2 的 root port 是哪個？哪個埠會被 blocking？

**Q2.** SW1 是 root；SW3 有兩條線接 SW1：SW3 G0/0—SW1 G0/2、SW3 G0/1—SW1 G0/1，全是 Gigabit。SW3 的 root port 是哪一個？為什麼？

**Q3.** 「root port 的對端」一定是什麼角色？

<!-- AI-ONLY -->
**Q1 答案**：SW2 經 F0/1 root cost = 19；經 G0/0（繞 SW3）= 4 + 4 = 8 → **G0/0 為 root port**（cost 8）。SW1—SW2 這條線：SW1 root cost 0 → SW1 F0/1 designated；SW2 F0/1 為 **Altn / BLK**（被 blocking 的是 SW2 F0/1）。SW2—SW3 這條線：SW3 root cost 4 < 8，SW3 G0/1 是 designated；SW2 G0/0 是 root port 的對端。已用腳本驗算。
**Q2 答案**：SW3 **G0/1**。兩條線 root cost 都是 4，鄰居 Bridge ID 也相同（同一台 SW1），最後比**鄰居端 Port ID**：SW1 G0/1 < SW1 G0/2，所以連到 SW1 G0/1 的 SW3 G0/1 當 root port；SW3 G0/0 為 Altn/BLK。陷阱：SW3 自己的 G0/0 編號較小，但要比的是對面。已用腳本驗算。
**Q3 答案**：Designated port（forwarding）。
<!-- /AI-ONLY -->
