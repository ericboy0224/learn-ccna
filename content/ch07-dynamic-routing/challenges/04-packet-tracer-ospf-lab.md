---
id: ch07-c04
type: pt-lab
xp: 40
topics: [ospf, dr-bdr, reference-bandwidth, passive-interface, default-information-originate, point-to-point, packet-tracer]
---

# 挑戰 4：Packet Tracer 實機演練 — OSPF Area 0 企業骨幹（DR/BDR + Cost + 預設路由）

╔═ 第 7 章 · 動態路由高速公路 ═╗

## 任務

**English task:** Build a single-area OSPFv2 network in Cisco Packet Tracer (three 2911 core routers sharing a 2960 Ethernet broadcast segment, plus an ISP 2911 router and two LAN PCs) featuring deterministic DR/BDR election (`ip ospf priority`), `auto-cost reference-bandwidth 10000`, `passive-interface`, and `default-information originate`.

Rooty 把三台 Cisco 2911 核心路由器、一台 2960 交換器與一台 ISP 路由器放到你的工作台：「打開 **Cisco Packet Tracer**，親手把整個 OSPF Area 0 骨幹架起來！我要你精準控制誰當 DR/BDR、把參考頻寬調成 10 Gbps 讓 OSPF 分得出快慢、把 LAN 設成 passive，並讓全網自動學到 ISP 的預設路由。」

## 拓樸與 IP 規劃（已以 Python 驗算）

```
[PC1: 192.168.10.10/24] ── G0/1 [R1: 2911] G0/0 ──┐
                            Lo0: 1.1.1.1/32       │
                                                  ├── [SW-CORE: 2960] ── G0/0 [R2: 2911] G0/1 ══ 203.0.113.0/30 ══ G0/0 [ISP: 2911]
[PC3: 192.168.30.10/24] ── G0/1 [R3: 2911] G0/0 ──┘     10.0.123.0/29          Lo0: 2.2.2.2/32    .1                .2   Lo0: 8.8.8.8/32
                            Lo0: 3.3.3.3/32
```

| 設備 | Packet Tracer 型號 | 介面 | IP / 遮罩 | OSPF 設定重點 |
|---|---|---|---|---|
| **R1** | `2911` | `G0/0` | `10.0.123.1 /29` | Area 0、Priority **`200`**（指定為 **DR**） |
| **R1** | `2911` | `G0/1` | `192.168.10.1 /24` | Area 0、**`passive-interface`** |
| **R1** | `2911` | `Lo0` | `1.1.1.1 /32` | Area 0、RID `1.1.1.1`、passive |
| **R2** | `2911` | `G0/0` | `10.0.123.2 /29` | Area 0、Priority **`100`**（指定為 **BDR**） |
| **R2** | `2911` | `G0/1` | `203.0.113.1 /30` | 接 ISP（不加入 OSPF）；設靜態預設路由 + `default-information originate` |
| **R2** | `2911` | `Lo0` | `2.2.2.2 /32` | Area 0、RID `2.2.2.2`、passive |
| **R3** | `2911` | `G0/0` | `10.0.123.3 /29` | Area 0、Priority **`0`**（永遠 **DROther**，絕不參選 DR/BDR） |
| **R3** | `2911` | `G0/1` | `192.168.30.1 /24` | Area 0、**`passive-interface`** |
| **R3** | `2911` | `Lo0` | `3.3.3.3 /32` | Area 0、RID `3.3.3.3`、passive |
| **ISP** | `2911` | `G0/0` / `Lo0` | `203.0.113.2 /30` / `8.8.8.8 /32` | 設回程靜態路由指向 `203.0.113.1`（涵蓋 `192.168.10.0/24`、`192.168.30.0/24`、`10.0.123.0/29`） |
| **PC1 / PC3** | `PC-PT` | `Fa0` | `192.168.10.10 /24` / `192.168.30.10 /24` | GW 分別為 `192.168.10.1` / `192.168.30.1` |

線材（Packet Tracer 的 Connections 裡選對的種類）：

| 連線 | 線材 | 原因 |
|---|---|---|
| R1 G0/0、R2 G0/0、R3 G0/0 ↔ SW-CORE（Fa0/1、Fa0/2、Fa0/3） | Copper Straight-Through | 路由器與交換器是不同類設備 |
| PC1 Fa0 ↔ R1 G0/1；PC3 Fa0 ↔ R3 G0/1 | Copper Cross-Over | PC 與路由器介面是同類設備（若 PT 版本會自動協商，直通線也可能通，仍請照規範選） |
| R2 G0/1 ↔ ISP G0/0 | Copper Cross-Over | 路由器與路由器是同類設備 |

> **Packet Tracer 版本提醒**：以下指令依 Cisco IOS 15.x 語法與 NetAcad 教材整理，**尚未在每個 PT 版本逐一實測**。已知 `show ip ospf interface brief` 在部分舊版 PT（如 7.x）會回 `% Invalid input`，8.2 之後的實驗教材有使用。若你的版本不支援，改用 `show ip ospf interface GigabitEthernet0/0` 看 `Cost:` 欄位；其他指令不確定時，用 `?` 查看。

## 實作步驟

1. **設定所有介面 IP、Loopback 與基礎路由**
   - 依上表設定 R1、R2、R3、ISP 的實體介面與 Loopback0，並執行 `no shutdown`。
   - R2 設靜態預設路由：`ip route 0.0.0.0 0.0.0.0 203.0.113.2`。
   - ISP 設回程路由指向 `203.0.113.1`（讓 PC1、PC3 能 ping 通 `8.8.8.8`）。
2. **先設定 OSPF Interface Priority（避免非搶佔陷阱！）**
   - 在 `G0/0` 上：R1 下 `ip ospf priority 200`、R2 下 `ip ospf priority 100`、R3 下 `ip ospf priority 0`。
3. **在 R1、R2、R3 啟用 OSPFv2 Area 0**
   - 刻意在三台使用**不同 Process ID**（例如 R1 用 `router ospf 1`、R2 用 `router ospf 2`、R3 用 `router ospf 3`），親眼驗證 Process ID 不需一致！
   - 三台全部設定 **`auto-cost reference-bandwidth 10000`**（讓 GigabitEthernet 的 cost 變成 `10`）。
   - 用精確 wildcard `network`（或介面下 `ip ospf <pid> area 0`）啟用 `10.0.123.0 0.0.0.7`、各自 LAN 與 Loopback0。
   - 把 LAN（`G0/1`）與 `Loopback0` 設成 **`passive-interface`**。
   - 在 **R2** 下 **`default-information originate`**。
4. **若已先啟動 OSPF 才調 Priority**
   - 在三台路由器特權模式執行 **`clear ip ospf process`**（輸入 `yes`）觸發重選，確認 R1 = DR、R2 = BDR、R3 = DROther。
5. **進階實驗（選做）**
   - 觀察三台 `show ip ospf database`：應看到 **3 筆 Type 1（Router）**、**1 筆 Type 2（Network，Link ID = `10.0.123.1`，ADV Router = `1.1.1.1`）**、**1 筆 Type 5（AS External，Link ID = `0.0.0.0`，ADV Router = `2.2.2.2`）**！

## 驗收條件

**English check:** Verify DR/BDR roles (`show ip ospf neighbor`, `show ip ospf interface brief`), Gigabit cost = `10` under `auto-cost reference-bandwidth 10000`, passive interfaces (`show ip protocols`), `O*E2 0.0.0.0/0` on R1/R3 (`show ip route ospf`), Type 1/2/5 LSAs (`show ip ospf database`), and end-to-end `ping` from PC1 to PC3 and `8.8.8.8`.

請在 Packet Tracer 跑完並回報以下 6 項驗證輸出：

1. **DR/BDR 選舉**：R3 `show ip ospf neighbor` 顯示 `1.1.1.1` 為 `FULL/DR`（Pri 200）、`2.2.2.2` 為 `FULL/BDR`（Pri 100）；R1 與 R2 看到 `3.3.3.3` 為 `FULL/DROTHER`（Pri 0）。
2. **參考頻寬與 Cost**：R1 `show ip ospf interface brief`（舊版 PT 不支援時改 `show ip ospf interface GigabitEthernet0/0` 等逐一查看）顯示 `Gi0/0` 與 `Gi0/1` 的 Cost 為 **`10`**、`Lo0` 的 Cost 為 **`1`**；R1 `show ip route ospf` 顯示到 `192.168.30.0/24` 的 metric 為 **`20`**（R1 `G0/0` 10 + R3 `G0/1` 10），到 `3.3.3.3/32` 為 **`11`**（10 + 1）。
3. **Passive Interface**：R1、R3 的 `show ip protocols` 在 `Passive Interface(s)` 列出 `GigabitEthernet0/1` 與 `Loopback0`。
4. **ASBR 與預設路由**：R2 `show ip protocols` 顯示 `It is an autonomous system boundary router`；R1 與 R3 `show ip route ospf` 出現 `O*E2 0.0.0.0/0 [110/1] via 10.0.123.2`。
5. **LSDB 驗證**：任一台 `show ip ospf database` 顯示 **3 筆 Router LSA (Type 1)**、**1 筆 Net LSA (Type 2, DR `1.1.1.1`)**、**1 筆 Type-5 AS External (`0.0.0.0`, ASBR `2.2.2.2`)**。
6. **端對端連通**：PC1 `ping 192.168.30.10`（PC3）與 `ping 8.8.8.8` 皆 100% 成功。

## 提示

**L1（方向）**
- 為什麼 R3（RID `3.3.3.3` 最大）不會搶走 DR？因為你先設了 `ip ospf priority 0`；如果已經先選完了才改 priority，記得 OSPF 非搶佔，要 `clear ip ospf process`。
- `10.0.123.0/29` 的 wildcard mask 是多少？（`255.255.255.255 - 255.255.255.248 = 0.0.0.7`）

**L2（具體）**
- R2 成為 ASBR 兩件套：`ip route 0.0.0.0 0.0.0.0 203.0.113.2` ＋ `router ospf 2` 下 `default-information originate`。
- 檢查指令：`show ip ospf neighbor`、`show ip ospf interface brief`、`show ip ospf database`、`show ip protocols`、`show ip route ospf`。

**L3（近乎答案，用了這級 XP 減半）**
- R1 核心設定：
  `interface g0/0` → `ip ospf priority 200`；`router ospf 1` → `auto-cost reference-bandwidth 10000`、`network 10.0.123.0 0.0.0.7 area 0`、`network 192.168.10.0 0.0.0.255 area 0`、`network 1.1.1.1 0.0.0.0 area 0`、`passive-interface g0/1`、`passive-interface lo0`。

## AI-ONLY

<!-- AI-ONLY -->

### 完整參考設定

```
! ---- R1 ----
interface Loopback0
 ip address 1.1.1.1 255.255.255.255
interface GigabitEthernet0/0
 ip address 10.0.123.1 255.255.255.248
 ip ospf priority 200
 no shutdown
interface GigabitEthernet0/1
 ip address 192.168.10.1 255.255.255.0
 no shutdown
router ospf 1
 router-id 1.1.1.1
 auto-cost reference-bandwidth 10000
 network 10.0.123.0 0.0.0.7 area 0
 network 192.168.10.0 0.0.0.255 area 0
 network 1.1.1.1 0.0.0.0 area 0
 passive-interface GigabitEthernet0/1
 passive-interface Loopback0

! ---- R2 ----
interface Loopback0
 ip address 2.2.2.2 255.255.255.255
interface GigabitEthernet0/0
 ip address 10.0.123.2 255.255.255.248
 ip ospf priority 100
 no shutdown
interface GigabitEthernet0/1
 ip address 203.0.113.1 255.255.255.252
 no shutdown
ip route 0.0.0.0 0.0.0.0 203.0.113.2
router ospf 2
 router-id 2.2.2.2
 auto-cost reference-bandwidth 10000
 network 10.0.123.0 0.0.0.7 area 0
 network 2.2.2.2 0.0.0.0 area 0
 passive-interface Loopback0
 default-information originate

! ---- R3 ----
interface Loopback0
 ip address 3.3.3.3 255.255.255.255
interface GigabitEthernet0/0
 ip address 10.0.123.3 255.255.255.248
 ip ospf priority 0
 no shutdown
interface GigabitEthernet0/1
 ip address 192.168.30.1 255.255.255.0
 no shutdown
router ospf 3
 router-id 3.3.3.3
 auto-cost reference-bandwidth 10000
 network 10.0.123.0 0.0.0.7 area 0
 network 192.168.30.0 0.0.0.255 area 0
 network 3.3.3.3 0.0.0.0 area 0
 passive-interface GigabitEthernet0/1
 passive-interface Loopback0

! ---- ISP ----
interface GigabitEthernet0/0
 ip address 203.0.113.2 255.255.255.252
 no shutdown
interface Loopback0
 ip address 8.8.8.8 255.255.255.255
ip route 192.168.10.0 255.255.255.0 203.0.113.1
ip route 192.168.30.0 255.255.255.0 203.0.113.1
```

（`router-id` 不是必要；沒下時 Loopback0 的最高 IP 本來就會被選為 RID。R2 的 `G0/1`／ISP 網段刻意不加入 OSPF。）

### 預期輸出（關鍵行）

```
R3# show ip ospf neighbor
Neighbor ID     Pri   State           Dead Time   Address         Interface
1.1.1.1         200   FULL/DR         00:00:3x    10.0.123.1      GigabitEthernet0/0
2.2.2.2         100   FULL/BDR        00:00:3x    10.0.123.2      GigabitEthernet0/0

R1# show ip route ospf
O        192.168.30.0/24 [110/20] via 10.0.123.3, 00:xx:xx, GigabitEthernet0/0
O        3.3.3.3 [110/11] via 10.0.123.3, 00:xx:xx, GigabitEthernet0/0
O*E2  0.0.0.0/0 [110/1] via 10.0.123.2, 00:xx:xx, GigabitEthernet0/0

R3# ping 8.8.8.8
!!!!!   （Success rate is 100 percent (5/5)；PT 第一個封包常因 ARP 逾時顯示 `.!!!!`，80% 再 ping 一次即可）
```

（Uptime、Dead Time 數字僅示意。）

### 常見錯誤輸出與診斷方向

| 現象 | 診斷方向 |
|---|---|
| R1 看到 `192.168.30.0/24 [110/2]` 而非 `[110/20]` | 漏設 `auto-cost reference-bandwidth 10000`（三台都要設） |
| R3 變成 DR 或 BDR | 先啟動 OSPF 才設 priority，且沒 `clear ip ospf process`；或 R3 漏設 `ip ospf priority 0` |
| 鄰居列表空白 | 介面沒 `no shutdown`、`network` wildcard 寫錯、G0/0 被誤設 passive、SW-CORE 接線錯 |
| PC 能 ping 通對方但不通 8.8.8.8 | ISP 缺回程路由，或 R2 缺 `default-information originate` |
| R1/R3 沒有 `O*E2` | R2 缺 `ip route 0.0.0.0 0.0.0.0 203.0.113.2`，或 G0/1 未 up |

### 評分與常見錯誤

- 6 項驗收全過且未用 L3：+40 XP；用到 L3：+20 XP，並依卡關項目記錄 `weak_topics`（`ospf-dr-bdr`、`ospf-cost` 或 `ospf-default-route`）。
- 常見錯誤提醒：
  - 若 `show ip route ospf` 顯示 `192.168.30.0/24` metric 是 `2` 而不是 `20`：代表漏設了 `auto-cost reference-bandwidth 10000`（還停在預設 100 Mbps）。
  - 若 PC1 ping 不到 `8.8.8.8` 但看得到 `O*E2 0.0.0.0/0`：檢查 ISP 路由器有沒有回程靜態路由指向 `203.0.113.1`！

<!-- /AI-ONLY -->

## 來源

- Packet Tracer 對上述 OSPF 指令的支援：**本次查核未能由官方來源確認**（僅知 PT 為 IOS 模擬器，部分指令未實作；8.2+ 的 Cisco Learning 實驗有使用 `show ip ospf interface brief`）。玩家請以 `?` 在自己的 PT 版本確認。
- Cisco IOS IP Routing: OSPF Configuration Guide：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/iproute_ospf/configuration/15-mt/iro-15-mt-book/iro-cfg.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 3.2, 3.4）：https://learningnetwork.cisco.com/s/ccna-exam-topics
