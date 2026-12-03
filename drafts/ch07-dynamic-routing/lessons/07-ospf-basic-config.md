---
id: ch07-l07
title: OSPF 基本設定：network、passive、default route、Router ID
days: [26]
videos: [pvuaoJ9YzoI, LeLRWjfylcs]
exam: [3.4]
xp: 10
---

# OSPF 基本設定：network、passive、default route、Router ID

## 故事鉤子

地圖看懂了，輪到動手。Rooty 丟給你四台還沒開機的路由器：「R1 接外網，R2、R3、R4 在內部。三十分鐘內讓它們全部學會彼此的路，而且 R2、R3、R4 要自動學到出口。」

## 比喻

叮！Switchy 說，設定 OSPF 就像「報名參加共用地圖大會」：

- `router ospf 1`：領一張**號碼牌**（process ID，只有你自己看得懂）。
- `network ... area 0`：告訴櫃台「**我家哪幾個門（介面）要開去參加大會**」，並登記進哪一個會場（area）。
- `passive-interface`：某個門外面全是「普通住戶」（LAN，沒有路由器），就不用一直對著那個門喊話「有人嗎」。

> **比喻在此為止：** `network` 指令並不是「宣告我家有哪些門」的清單，而是用 wildcard 範圍去**比對介面 IP**；process ID 也不是「號碼牌」發給對方看的，鄰居之間根本不交換它。

## 正式說明

### 基本骨架

```
router ospf <process-id>
 network <ip> <wildcard> area <area-id>
 passive-interface <介面>
 default-information originate
 router-id <x.x.x.x>
```

**Process ID vs EIGRP AS 號碼（高頻陷阱）：**

| | EIGRP AS | OSPF process ID |
|---|---|---|
| 鄰居之間要一致嗎？ | **要** | **不用**，只有本機有意義（locally significant） |
| 與 area 有關嗎？ | 無 | **無關**（area 在 `network` 指令另外指定） |

R1 用 process 1、R2 用 process 2，一樣可以成為鄰居。

### `network` 指令要點

- 必須指定 **area**，漏掉會看到 `% Incomplete command.`。
- 使用 **wildcard mask**（跟 EIGRP 一樣）。
- 一樣是「選介面」：只要介面 IP 落在這個範圍就啟用 OSPF，並把該介面所屬的網段放進 LSA。
- 單 area 可以用任意 area 號，**最佳實務是 area 0**。

同一台路由器上有好幾種寫法，效果可以一樣：

| 寫法 | 說明 |
|---|---|
| `network 0.0.0.0 255.255.255.255 area 0` | 所有有 IP 的介面（實驗室偷懶用，現實不建議） |
| `network 10.0.0.0 0.0.255.255 area 0` | 一個範圍涵蓋多個介面 |
| `network 10.0.12.0 0.0.0.3 area 0` | 剛好等於介面所在的子網 |
| `network 10.0.13.2 0.0.0.0 area 0` | 精確指定介面 IP（/32 wildcard） |

### passive-interface

在 OSPF 模式內下 `passive-interface <介面>`：停止在該介面送 **hello** 訊息（hello 是 OSPF 用來找鄰居與維持鄰居關係的封包）。但該介面的網段仍然會透過 LSA 被通知給其他鄰居。接 LAN 的介面與 loopback 介面都應該設成 passive。

### 對外預設路由

在有靜態預設路由（`ip route 0.0.0.0 0.0.0.0 <ISP>`）的那台輸入：

```
router ospf 1
 default-information originate
```

這會建立新的 Type 5 LSA 並 flood 出去，其他路由器就會自動學到預設路由。輸入這個指令後，這台路由器就成為 **ASBR**（連到 OSPF 外面的網路），`show ip protocols` 會顯示 `It is an autonomous system boundary router`。**連接 ISP 的那條鏈路不一定要加入 OSPF**，因為其他路由器只需要知道「去外面請找 R1」。（補充：若在指令末尾加上 `always`——即 `default-information originate always`——即使本機路由表裡沒有預設路由，也會強制通告出去。）

### Router ID

選法與 EIGRP 一樣：**手動 > 最高 loopback IP > 最高實體介面 IP**。差別在指令：

- OSPF：`router-id 1.1.1.1`（直接寫）
- EIGRP：`eigrp router-id 1.1.1.1`

改了 RID 不會立即生效，會看到 `Reload or use "clear ip ospf process" command, for this to take effect`。`clear ip ospf process` 會暫時重置 OSPF（路由會消失一下），所以**正式環境不要隨便下**。

### 其他共通指令

- `maximum-paths <n>`：ECMP 最大條數，OSPF 預設 **4**。**OSPF 不支援不等成本負載平衡**（EIGRP 才有）。
- `distance <1-255>`：改該協定的 AD（OSPF 預設 110）。

## 指令與輸出

R1（接外網）：

```
R1(config)# interface loopback 0
R1(config-if)# ip address 1.1.1.1 255.255.255.255
R1(config-if)# router ospf 1
R1(config-router)# network 10.0.12.0 0.0.0.3 area 0
R1(config-router)# network 10.0.13.0 0.0.0.3 area 0
R1(config-router)# network 1.1.1.1 0.0.0.0 area 0
R1(config-router)# passive-interface loopback 0
R1(config-router)# default-information originate
R1(config-router)# exit
R1(config)# ip route 0.0.0.0 0.0.0.0 203.0.113.2
```

```
R1# show ip protocols
Routing Protocol is "ospf 1"
  Router ID 1.1.1.1
  It is an autonomous system boundary router
  Number of areas in this router is 1. 1 normal 0 stub 0 nssa
  Maximum path: 4
  Routing for Networks:
    10.0.12.0 0.0.0.3 area 0
    10.0.13.0 0.0.0.3 area 0
    1.1.1.1 0.0.0.0 area 0
  Passive Interface(s):
    Loopback0
  Routing Information Sources:
    Gateway         Distance      Last Update
    4.4.4.4              110      00:03:12
    3.3.3.3              110      00:03:12
    2.2.2.2              110      00:03:12
  Distance: (default is 110)

R1# show ip ospf neighbor

Neighbor ID     Pri   State           Dead Time   Address         Interface
3.3.3.3           1   FULL/BDR        00:00:33    10.0.13.2       FastEthernet1/0
2.2.2.2           1   FULL/DR         00:00:31    10.0.12.2       GigabitEthernet0/0
```

`FULL/DR` 這類後綴 Day 27 的 lesson 會解釋。R2 上看預設路由：

```
R2# show ip route ospf
...
Gateway of last resort is 10.0.12.1 to network 0.0.0.0

O*E2  0.0.0.0/0 [110/1] via 10.0.12.1, 00:02:10, GigabitEthernet0/0
```

`O*E2`：`O` = OSPF、`*` = 候選預設路由、`E2` = external type 2（外部路由，來自 `default-information originate`）。

其他實用檢查：

```
R1# show ip ospf database      ! 看 LSDB 裡的 LSA（Router / Net / AS External）
R1# show ip ospf interface     ! 看介面的 area、cost、timers、network type
```

## 考試會怎麼考

1. **process ID 要不要一致？不用。** 與 area 號碼也無關。
2. **`network` 要選對範圍**：給你兩個介面 IP 和一個 `network ... wildcard area` 指令，問會不會啟用。
3. **Router ID 設定指令**：OSPF 是 `router-id`，EIGRP 是 `eigrp router-id`。
4. **ASBR 的觸發**：`default-information originate`（需先有預設路由）讓路由器成為 ASBR，並 advertise 預設路由。**不會**讓它變 ABR。
5. **passive-interface 的作用**：停止送 hello，但網段仍被宣告。
6. **OSPF 不支援不等成本負載平衡**，只做 ECMP（預設最多 4 條）。

## Exam Keywords

| English term | 中文 | One-line definition (exam wording) |
|---|---|---|
| process ID | 程序編號 | Locally significant OSPF identifier; it does not have to match on neighbors. |
| network command (OSPF) | network 指令 | Activates OSPF on interfaces whose IP falls in the wildcard range and assigns them to an area. |
| ip ospf <pid> area <id> | 介面層級啟用 | Enables OSPF directly on an interface without the network command. |
| passive-interface | 被動介面 | Stops OSPF Hello messages on an interface while the network is still advertised. |
| router-id | 路由器 ID | Manually sets the OSPF router ID; requires clear ip ospf process or a reload to take effect. |
| maximum-paths | 最大等價路徑數 | Sets the number of equal-cost paths installed; the default is 4. |

## 記憶口訣

- **「OSPF 領號碼牌，EIGRP 要對暗號」**：process ID 各自為政，EIGRP 的 AS 要對上。
- **「ID 不改不生效」**：手改 router-id 後要 `clear ip ospf process` 或 reload。

## Check-in

**Q1.** Router R1 has `G0/1 = 10.0.12.1/28` and `G0/2 = 10.0.13.1/26`. Which single OSPF `network` statement activates OSPF Area 0 on BOTH interfaces?
- A. `network 10.0.12.0 0.0.0.255 area 0`
- B. `network 10.0.12.0 0.0.1.255 area 0`
- C. `network 10.0.12.0 255.255.254.0 area 0`
- D. `network 10.0.13.0 0.0.0.63 area 0`

**Q2.** Router R1 runs `router ospf 1` and directly connected Router R2 runs `router ospf 99`. Both interfaces are in Area 0 on the same subnet with default timers. Will they form an OSPF adjacency?
- A. No, OSPF Process IDs must match just like EIGRP AS numbers
- B. Yes, because the OSPF Process ID is locally significant only and does not need to match
- C. No, Process IDs must equal the Area ID
- D. Yes, only if both routers use `router-id 1.1.1.1`

**Q3.** Which command advertises R1's existing static default route (`0.0.0.0/0`) into OSPF, and what OSPF router role does R1 assume as a result?
- A. `ip route 0.0.0.0 0.0.0.0 ospf`; ABR
- B. `default-information originate` under `router ospf`; ASBR
- C. `passive-interface default`; DR
- D. `auto-cost default-route`; Backbone router

<!-- AI-ONLY -->
**Q1 答案：B。**
中文大意：R1 有 `10.0.12.1/28` 與 `10.0.13.1/26`，哪條單一 `network` 指令能同時在兩個介面啟用 OSPF Area 0？
解析：`network 10.0.12.0 0.0.1.255 area 0` 涵蓋 `10.0.12.0`–`10.0.13.255`，兩個介面 IP 都在範圍內。C 寫成子網遮罩而非 wildcard；A/D 只蓋到其中一個。

**Q2 答案：B。**
中文大意：R1 用 `router ospf 1`、R2 用 `router ospf 99`，其他條件一致，能成為鄰居嗎？
解析：**會！** OSPF Process ID 僅具本機意義（locally significant），不需要兩端相同（不像 EIGRP AS 號必須相同）。

**Q3 答案：B。**
中文大意：哪個指令讓 R1 把現有靜態預設路由通告給 OSPF 鄰居？R1 因此成為什麼角色？
解析：在 `router ospf` 下輸入 **`default-information originate`**，R1 會產生 Type 5 外部預設路由（鄰居看到 `O*E2`），角色變成 **ASBR**。

**答錯引導：** Q2 若選 A，提醒口訣「OSPF 領號碼牌（各自為政），EIGRP 要對暗號（AS 必同）」。
<!-- /AI-ONLY -->

## 來源

- Cisco IOS IP Routing: OSPF Configuration Guide — Configuring OSPF（`router ospf`、`network`、`passive-interface`、`default-information originate [always]`、`router-id`、`clear ip ospf process`）：https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/iproute_ospf/configuration/15-mt/iro-15-mt-book/iro-cfg.html
- Cisco CCNA 200-301 v1.1 Exam Topics（Exam 3.4）：https://learningnetwork.cisco.com/s/ccna-exam-topics
