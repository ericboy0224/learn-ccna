# 第 7 章小抄：動態路由高速公路（RIP · EIGRP · OSPF）

> 對應 CCNA 200-301 v1.1 Exam Topics **3.1, 3.2, 3.3, 3.4**

## 1. 選路三輪順序與 Cisco 預設 AD 表

- **選路口訣「長、信、小」**：① **Longest Prefix Match**（最長前綴，壓倒一切）→ ② **Administrative Distance (AD)**（不同協定比可信度，越小越優先）→ ③ **Metric**（同協定比成本，越小越優先；相同則 **ECMP**，預設最多 4 條）。
- **Cisco 預設 AD（小到大）**：Connected **0** → Static **1** → eBGP **20** → Internal EIGRP **90** → IGRP 100 → **OSPF 110** → IS-IS **115** → **RIP 120** → External EIGRP **170** → iBGP **200** → 不可用 **255**。
- **浮動靜態路由**：`ip route <net> <mask> <next-hop> <AD>`，AD 必須**嚴格大於**主路由協定（備援 OSPF 至少 `111`，備援 EIGRP 至少 `91`）；平時不進路由表，用 `show run | include ip route` 查。

## 2. RIP vs. EIGRP vs. OSPF 核心對照

| 項目 | RIPv2 | EIGRP | OSPFv2 |
|---|---|---|---|
| **演算法類別** | Distance Vector (IGP) | Advanced Distance Vector (IGP) | **Link State** (IGP, Dijkstra SPF) |
| **預設 AD** | **120** | 內部 **90** / 外部 **170** | **110** |
| **路由表代碼** | `R` | `D`（外部 `D EX`） | `O`（外部預設 `O*E2`） |
| **Metric** | Hop count（最大 **15**，16 不可達） | 預設最慢頻寬 + 延遲加總（K1=K3=1） | **Cost** = `Ref BW ÷ Int BW`（出口加總） |
| **Multicast / 協定** | `224.0.0.9` (UDP 520) | `224.0.0.10` (IP proto 88) | **`224.0.0.5`** / DR **`224.0.0.6`** (IP proto **89**) |
| **鄰居號碼須一致？** | 無 | **AS 號必須一致** | **Process ID 不需一致**（僅本機有效） |
| **不等成本負載平衡** | 否 | **唯一支援**（`variance N` + FS） | 否（僅 ECMP） |
| **計時器預設** | Update 30s / Invalid 180s / Flush 240s | Hello 5s / Hold 15s（高速鏈路） | Broadcast/P2P：**Hello 10s / Dead 40s**；NBMA：30s / 120s |

- **EIGRP 核心公式與條件**：
  - Classic Metric = `256 × (10^7 / minBW_kbps + sumDelay_us / 10)`。
  - **Feasibility Condition（防迴圈）**：備援的 **RD < Successor 的 FD** → 才能當 **Feasible Successor**。
  - **Variance**：只有 **Feasible Successor** 且 FD 不超過 `variance × Successor FD` 才加入不等成本分流（邊界值寫法依文件而異，考題不會考邊界）。

## 3. OSPF 必考核心全整理（Exam 3.4）

### A. 區域、角色與 Router ID
- **Area 0** = Backbone area（所有其他 area 須連至 Area 0）；同 area 內所有路由器 **LSDB 完全相同**。
- **ABR**：跨多個 area（同時也是 Backbone router）；**ASBR**：連至 OSPF 外部網路（如執行 `default-information originate`）。
- **Router ID 選法（口訣「手、環、實」）**：手動 `router-id` > 最高 up Loopback IP > 最高 up 實體介面 IP。改完需 `clear ip ospf process` 或重開機才生效。
- **LSA 計時器（RFC 2328）**：**LSRefreshTime = 30 分鐘 (1800s)** 定期刷新，**MaxAge = 60 分鐘 (3600s)** 過期刪除。

### B. Cost 與參考頻寬
- 預設參考頻寬 **100 Mbps** → FE (100M)、GE (1G)、10GE 全算出 **Cost 1**（<1 一律進位為 1）；Ethernet 10M = Cost 10。
- 全網統一調整：`auto-cost reference-bandwidth <Mbps>`（單位 **Mbps**；介面 `bandwidth` 單位是 **kbps**）；Loopback 預設固定 Cost **1**；`ip ospf cost <n>` 直接覆蓋。
- 總 Cost = 沿途**出口介面（outgoing）**加總（與 STP 接收端加總相反！）。

### C. 鄰居狀態機與 5 種封包
- **7 狀態（NBMA 另含 Attempt）**：`Down → Init → 2-Way → ExStart → Exchange → Loading → Full`。
  - `2-Way`：雙向看見彼此 RID；此處選 **DR/BDR**；DROther 之間停在 `2-Way` 屬正常。
  - `ExStart`：決定 **Master/Slave**（**RID 高者為 Master**，與 DR/BDR 無關）。
- **5 封包**：Type 1 **Hello** → Type 2 **DBD**（目錄）→ Type 3 **LSR**（要）→ Type 4 **LSU**（真正帶 LSA）→ Type 5 **LSAck**（確認）。

### D. 網路類型、DR/BDR 選舉與 LSA 類型
- **Broadcast**（Ethernet 預設，10/40，選 DR/BDR）vs **Point-to-Point**（Serial 預設，10/40，不選 DR/BDR，`FULL/ -`）vs **Non-Broadcast**（NBMA，30/120，選 DR/BDR）。
- **DR/BDR 選舉**：介面 `ip ospf priority`（0–255，預設 **1**，**越大越贏**；**0 永不參選**）→ **RID 最大**。**非搶佔（Non-preemptive）**！DR 掛了由 BDR 直接遞補。
- **LSA 類型**：**Type 1 Router**（每台路由器，單 Area）、**Type 2 Network**（多點存取網段 DR，單 Area）、**Type 3 Summary**（ABR 跨 Area）、**Type 4 ASBR Summary**（ABR 指路找 ASBR）、**Type 5 AS External**（ASBR，泛洪全網域，Stub 除外）。

### E. OSPF 排錯速查口訣（「區、網、鍵、時、ID、MTU、型」）
- **完全沒鄰居**：Area 不符、子網不符、Hello/Dead timer 不符、認證不符、RID 重複、OSPF `shutdown`、`passive-interface`、`network` wildcard 寫錯。
- **卡在 `EXSTART` / `EXCHANGE`**：兩端 **IP MTU 不一致**（統一 MTU 或 `ip ospf mtu-ignore`）。
- **`FULL` 但學不到路由**：兩端 **Network Type 不一致**（如 Broadcast 10/40 對上 Point-to-Point 10/40）。
- **沒學到 `O*E2 0.0.0.0/0`**：ASBR 下了 `default-information originate` 但本機路由表沒有預設路由（除非加 `always`）。

## 考前 10 秒檢查

- 選路：長 → 信 → 小（前綴 → AD → metric）；浮動靜態 AD 要**大於**主路由。
- AD：0 / 1 / 20 / 90 / 110 / 115 / 120 / 170 / 200。
- 多播：RIPv2 `.9`、EIGRP `.10`、OSPF `.5`（DR/BDR `.6`）。
- OSPF：Process ID 不必相同；Hello/Dead 10/40；DR 非搶佔；卡 ExStart 看 MTU；FULL 沒路看 network type。
- cost = ref ÷ bw，小於 1 當 1；ref 單位 Mbps、`bandwidth` 單位 kbps；加總的是出口介面。
- EIGRP 備援條件：RD < 主路徑 FD；variance 救不了不合格的路徑。
