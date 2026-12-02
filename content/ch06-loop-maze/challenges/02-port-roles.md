---
id: ch06-c02
type: calc
xp: 30
topics: [stp, root-port, designated-port, alternate-port, backup-port, root-path-cost, port-id, tiebreaker, rapid-pvst]
---

# 挑戰 2：誰該站板凳？（Port Roles and Path Cost）

## 任務

Rooty 在牆上貼了一張交換器連線清單，並用紅筆把 Root Bridge 圈起來：「市長已經選好了。現在給每個埠標上角色：**Root、Designated、Alternate（或 Backup）**，並算出每台交換器到市長的 root path cost。標錯一個，備援線就擺在錯的地方。」

*Task: For each topology, calculate the root path cost of every non-root switch, then label every port as Root, Designated, Alternate (blocking/discarding) or Backup. Use the short (802.1D) cost values: 10 Mbps = 100, 100 Mbps = 19, 1 Gbps = 4, 10 Gbps = 2.*

## 拓樸

沒有設備，純計算。每題給：每台交換器的 Bridge ID 條件（priority、MAC）、**連線清單**（兩端介面與速度）。所有題目都在 VLAN 1，priority 沒寫就是預設 32768（顯示 32769）。Cost 一律用 short 值：10M = 100、100M = 19、1G = 4、10G = 2。

驗算用的「連線清單」就是本挑戰 AI-ONLY 區的題目表，主持人把它轉成玩家可讀的表格（兩端介面、速度）。介面編號沿用 Catalyst 2960 的習慣（Fa0/n 的 Port ID 為 `128.n`、Gi0/1 為 `128.25`、Gi0/2 為 `128.26`，lesson 03 標註「通常」，以實機為準）。

## 驗收條件

- 每題玩家要交出：(1) 每台非 root 的 **root path cost**；(2) 每個埠的 **role**（Root／Desg／Altn／Back）；(3) 哪些埠是 **blocking**（Rapid PVST+ 題寫 discarding）。
- 玩家要說出判斷順序：先 root bridge（BID 最小）→ 各 switch 的 root port（最低 root path cost → 鄰居 Bridge ID → **鄰居** Port ID）→ 每個 segment 一個 designated port（root path cost → Bridge ID → Port ID）→ 其餘為 non-designated。
- 回合通過：5 題至少 4 題全對。玩家可要求「無限題庫」。

English check: *Each segment has exactly one designated port; every non-root switch has exactly one root port; the root bridge has no root port; the remaining ports are alternate (or backup) and do not forward.*

## 題目產生規則（給主持人）

1. 交換器 3 台（難度 1）、4 台（難度 2–3）。先指定 root（用 priority 24576 或 4096）。
2. 連線：先做一棵連通的樹，再補 1–3 條冗餘線形成環。速度從 {10M, 100M, 1G, 10G} 抽，**至少讓一條冗餘線的跳數較少但 cost 較高**（例如 root 直連 100M，繞兩條 1G 反而更便宜），考「cost 最低 ≠ 跳數最少」。
3. 難度 2：加一組「兩台之間有兩條平行線」，root port 要靠**對面 Port ID** 決定；或讓兩台非 root 的 root path cost 相同，靠 Bridge ID 決定 designated。
4. 難度 3：加一個 hub（Rapid PVST+ 題），讓同一台交換器的兩個埠接在同一個 hub 上，出現 **Backup**。hub 不跑 STP、不加 cost。
5. 答案一律以小程式驗算：先 Dijkstra 算 root path cost，再依 tiebreaker 逐個 segment 與逐台交換器決定角色；並檢查 (a) 每台非 root 恰好 1 個 Root；(b) 每個 segment 恰好 1 個 Desg；(c) root 的 Root port 數為 0；(d) Root port 的對端是 Desg。

## 提示

**L1（方向）**：先找 root bridge，再從 root 往外算，每經過一個「收到 BPDU 的埠」就加上那個埠的 cost。

**L2（具體）**：對每台非 root 的交換器，把它的每一條上行路徑的總 cost 列出來（把沿路每台交換器收到 BPDU 的那個埠的 cost 加起來），最小者就是 root port。每條線（segment）上比較兩端：誰的 root path cost 低誰是 designated；平手比 Bridge ID。

**L3（近乎答案）**：給出單一交換器的候選清單，例如「SW3 的路徑有 A：直連 root，cost 19；B：經 SW4，cost 4 + 4 = 8」，讓玩家選出 root port 並完成其餘埠。Port ID 平手的題，提示：「要比的是**對面**那個埠的編號。」

## AI-ONLY

<!-- AI-ONLY -->
以下 6 題與 1 個後續題，角色與 root path cost 全部已用 `python3 -I` 腳本驗算（Dijkstra 求 root path cost，再依 tiebreaker 決定每個 segment 的 designated port 與每台的 root port；腳本同時用 lesson 03、05、09 的範例拓樸做過回歸比對，結果與各 lesson 一致）。腳本未放入專案。

### 題 1：三角形，一條 FastEthernet

SW1 priority 24576；MAC：SW1 0001.4A00.0003、SW2 0001.4A00.0022、SW3 0001.4A00.0011（SW3 的 MAC 比 SW2 小）。

| 連線 | 速度（cost） |
|---|---|
| SW1 Gi0/1 ─ SW2 Gi0/1 | 1G（4） |
| SW1 Gi0/2 ─ SW3 Gi0/1 | 1G（4） |
| SW2 Fa0/2 ─ SW3 Fa0/2 | 100M（19） |

| 交換器 | root path cost | 角色 |
|---|---|---|
| SW1（root） | 0 | Gi0/1 Desg、Gi0/2 Desg |
| SW2 | 4 | Gi0/1 **Root**；Fa0/2 **Altn（BLK）** |
| SW3 | 4 | Gi0/1 **Root**；Fa0/2 **Desg** |

解析：SW2—SW3 這條線兩端 root path cost 都是 4，平手比 Bridge ID：SW3 的 MAC 較小 → SW3 是 designated，SW2 被封鎖。陷阱：玩家若以為「慢的線一定被擋」是對的結果，但理由不是速度，是 tiebreaker。

### 題 2：四台環，cost 最低 ≠ 跳數最少

SW1 priority 24576；MAC：SW2 0000.1111.0002、SW3 …0003、SW4 …0004（SW1 為 0000.1111.0001）。

| 連線 | 速度（cost） |
|---|---|
| SW1 Fa0/1 ─ SW2 Fa0/1 | 100M（19） |
| SW2 Gi0/1 ─ SW3 Gi0/1 | 1G（4） |
| SW1 Fa0/2 ─ SW3 Fa0/2 | 100M（19） |
| SW3 Gi0/2 ─ SW4 Gi0/2 | 1G（4） |
| SW1 Gi0/1 ─ SW4 Gi0/1 | 1G（4） |

| 交換器 | root path cost | 角色 |
|---|---|---|
| SW4 | 4 | Gi0/1 **Root**；Gi0/2 Desg |
| SW3 | 8（4 + 4） | Gi0/2 **Root**；Gi0/1 Desg；Fa0/2 **Altn** |
| SW2 | 12（8 + 4） | Gi0/1 **Root**；Fa0/1 **Altn** |
| SW1（root） | 0 | 全部 Desg |

解析：SW3 與 SW2 都「不走直連 root 的 FastEthernet」，而是繞道 Gigabit：SW3 繞 SW4 = 8 < 直連 19；SW2 繞 SW3、SW4 = 12 < 19。blocking 的是 SW3 Fa0/2 與 SW2 Fa0/1。

**題 2 後續（故障）**：SW1 Gi0/1 ─ SW4 Gi0/1 斷線。新結果：SW2 root path cost 19（Fa0/1 Root）、SW3 cost 19（Fa0/2 Root）、SW4 cost 23（Gi0/2 Root，23 = 19 + 4）；SW2—SW3 這條 Gigabit 線兩端 cost 都是 19，比 Bridge ID：SW2 較小 → SW2 Gi0/1 Desg、**SW3 Gi0/1 Altn**；SW3 Gi0/2 Desg。（教學點：故障前的 blocking 埠與故障後的 blocking 埠完全不同。）

### 題 3：兩條平行線，比「對面」的 Port ID

SW1 priority 4096；MAC：SW1 00D0.AAAA.0001、SW2 …0002、SW3 …0003。

| 連線 | 速度 |
|---|---|
| SW1 Fa0/1 ─ SW2 Fa0/2 | 100M（19） |
| SW1 Fa0/2 ─ SW2 Fa0/1 | 100M（19） |
| SW1 Fa0/3 ─ SW3 Fa0/3 | 100M（19） |
| SW2 Fa0/5 ─ SW3 Fa0/5 | 100M（19） |

| 交換器 | root path cost | 角色 |
|---|---|---|
| SW2 | 19 | **Fa0/2 Root**（對面是 SW1 Fa0/1，Port ID 128.1 較小）；Fa0/1 **Altn**（對面是 SW1 Fa0/2，128.2）；Fa0/5 Desg |
| SW3 | 19 | Fa0/3 **Root**；Fa0/5 **Altn** |

解析：SW2 的兩個上行 cost 相同（19）、對面 Bridge ID 相同（都是 SW1），最後一關比**對面** Port ID。SW2 自己的 Fa0/1（128.1）編號較小是陷阱，但不是比它。SW2—SW3 這條線：兩端 root path cost 都是 19，比 Bridge ID，SW2 較小 → SW2 Fa0/5 Desg、SW3 Fa0/5 Altn。

### 題 4：預設 priority，全 Gigabit，root 由 MAC 決定

全部預設 priority；MAC：SW1 0C00.0000.0003、SW2 0C00.0000.0001、SW3 0C00.0000.0002。

| 連線 |
|---|
| SW1 Gi0/1 ─ SW2 Gi0/1 |
| SW2 Gi0/2 ─ SW3 Gi0/2 |
| SW1 Gi0/2 ─ SW3 Gi0/1 |

結果：Root = **SW2**（MAC 最小）。SW1 與 SW3 的 root path cost 都是 4：SW1 Gi0/1 Root、SW3 Gi0/2 Root。SW1—SW3 這條線兩端 cost 都是 4，比 Bridge ID：SW3（…0002）< SW1（…0003）→ **SW3 Gi0/1 Desg、SW1 Gi0/2 Altn**。

### 題 5：Rapid PVST+ 與 hub（出現 Backup）

SW1 priority 24576；MAC：SW1 0000.0C00.0001、SW2 …0002、SW3 …0003。連線：SW1 Fa0/1 ─ SW2 Fa0/1；SW1 Fa0/2 ─ SW3 Fa0/1；**SW2 Fa0/3、SW2 Fa0/4、SW3 Fa0/3 三個埠接在同一個 hub**。全部 100M（19）。hub 不跑 STP，不加 cost。

| 交換器 | root path cost | 角色 |
|---|---|---|
| SW2 | 19 | Fa0/1 **Root**；Fa0/3 **Desg**；Fa0/4 **Backup（discarding）** |
| SW3 | 19 | Fa0/1 **Root**；Fa0/3 **Alternate（discarding）** |

解析：hub 這個 collision domain 上，SW2 與 SW3 的 root path cost 都是 19，比 Bridge ID：SW2 較小 → SW2 的埠是 designated，同一台的兩個埠（Fa0/3 的 Port ID 128.3 較小）Fa0/3 Desg。SW2 Fa0/4 收到的 superior BPDU 來自**自己**的 Fa0/3 → **Backup**；SW3 Fa0/3 收到的 BPDU 來自**別台**（SW2）→ **Alternate**。在 classic STP 兩者都只是 non-designated／blocking。

### 題 6：10 Mbps 陷阱

SW1 priority 24576；MAC：SW1 0000.2222.0001、SW2 …0002、SW3 …0003。

| 連線 | 速度（cost） |
|---|---|
| SW1 Fa0/1 ─ SW2 Fa0/1 | 10M（100） |
| SW1 Fa0/2 ─ SW3 Fa0/2 | 100M（19） |
| SW2 Gi0/1 ─ SW3 Gi0/1 | 1G（4） |

| 交換器 | root path cost | 角色 |
|---|---|---|
| SW3 | 19 | Fa0/2 **Root**；Gi0/1 **Desg** |
| SW2 | 23（19 + 4） | Gi0/1 **Root**；Fa0/1 **Altn** |

解析：SW2 直連 root 的那條只有 10 Mbps（cost 100），走 SW3 繞行 23 低很多。

### 常見錯誤

| 玩家的錯誤 | 錯在哪裡 | 引導 |
|---|---|---|
| 以「跳數」選 root port（題 2、題 6） | 看的是 cost 總和 | 「把每條路徑每個收到 BPDU 的埠的 cost 加起來」 |
| 比 Port ID 時比自己的埠（題 3） | 要比**對面（sender）**的 Port ID | 「BPDU 是誰送的？它從哪個埠送出？」 |
| Port ID 的 tiebreaker 看自己的 Bridge ID | root port 的 tiebreaker 是**鄰居**的 Bridge ID | 同上 |
| cost 在「送出端」加（少算一個埠） | cost 是在**收到 BPDU 的埠**加上去 | 回到 lesson 03 的簡單記法 |
| root bridge 標了 Root 埠 | root bridge 沒有 root port | 「誰是市長？市長要去見誰？」 |
| hub 題把 Backup 標成 Alternate（題 5） | 看 superior BPDU 來自別台（Alternate）還是自己（Backup） | 「這個 BPDU 是從哪台送來的？」 |
| 把角色與 link type 混淆 | Root／Desg／Altn／Back 是 role；P2p／Shr／Edge 是 link type | 回 lesson 09 |

**評分**：5 題至少 4 題全對過關，給 30 XP。部分對要指出「你標對了其中 X 個埠」。
<!-- /AI-ONLY -->
