---
id: ch03-c06
type: pt-lab
xp: 40
topics: [static-route, default-route, floating-static, host-route, longest-prefix-match, show-ip-route, traceroute]
---

## 目標

Rooty：「十字路口的三盞路燈接好電線了，可是它們還不認識彼此的街區。你在 Packet Tracer 把三台 router 接起來，用 static route 與 default route 通車，再用一條 floating static 備援道路，證明主幹道封閉時封包會自己改道。」

English task: *Build a three-router Packet Tracer topology, configure static routes and default routes so PC1 and PC2 can reach each other, add floating static backup routes (AD 5), and prove longest prefix match with a temporary /32 host route.*

## 拓樸

```
                    10.0.12.0/30                10.0.23.0/30
 PC1──SW1──Gi0/0[R1]Gi0/1────────Gi0/0[R2]Gi0/1────────Gi0/1[R3]Gi0/0──SW3──PC2
 192.168.10.0/24     Gi0/2─────────────────────────────────Gi0/2      192.168.30.0/24
                                 10.0.13.0/30 (backup)
```

（R1 Gi0/2 接 R3 Gi0/2＝備援線；R2 Gi0/1 接 R3 Gi0/1＝主幹道的第二段；R1 Gi0/1 接 R2 Gi0/0＝主幹道的第一段。以下表為準。）

| 設備 | Packet Tracer 型號 | 介面 | 連到 | 線材 |
|---|---|---|---|---|
| PC1 | PC | FastEthernet0 | SW1 `FastEthernet0/1` | Copper Straight-Through |
| SW1 | 2960 Switch | GigabitEthernet0/1 | R1 `GigabitEthernet0/0` | Copper Straight-Through |
| R1 | 2911 Router | Gi0/1 | R2 `Gi0/0` | Copper Cross-Over |
| R1 | 2911 Router | Gi0/2 | R3 `Gi0/2` | Copper Cross-Over |
| R2 | 2911 Router | Gi0/1 | R3 `Gi0/1` | Copper Cross-Over |
| R3 | 2911 Router | Gi0/0 | SW3 `GigabitEthernet0/1` | Copper Straight-Through |
| SW3 | 2960 Switch | FastEthernet0/1 | PC2 `FastEthernet0` | Copper Straight-Through |

Router 與 router 是同類設備，用 Cross-Over；PC／Router 對 Switch 是不同類，用 Straight-Through。Switch 全部用預設設定，不必設定。

**IP 規劃表**

| 網段 | 用途 |
|---|---|
| 192.168.10.0/24 | LAN1（PC1） |
| 192.168.30.0/24 | LAN3（PC2） |
| 10.0.12.0/30 | R1—R2 |
| 10.0.23.0/30 | R2—R3 |
| 10.0.13.0/30 | R1—R3（備援） |

| Hostname | 介面 | IP / mask | Default gateway |
|---|---|---|---|
| PC1 | Fa0 | 192.168.10.10 / 255.255.255.0 | 192.168.10.1 |
| PC2 | Fa0 | 192.168.30.10 / 255.255.255.0 | 192.168.30.1 |
| R1 | Gi0/0 | 192.168.10.1 / 255.255.255.0 | — |
| R1 | Gi0/1 | 10.0.12.1 / 255.255.255.252 | — |
| R1 | Gi0/2 | 10.0.13.1 / 255.255.255.252 | — |
| R2 | Gi0/0 | 10.0.12.2 / 255.255.255.252 | — |
| R2 | Gi0/1 | 10.0.23.1 / 255.255.255.252 | — |
| R3 | Gi0/0 | 192.168.30.1 / 255.255.255.0 | — |
| R3 | Gi0/1 | 10.0.23.2 / 255.255.255.252 | — |
| R3 | Gi0/2 | 10.0.13.2 / 255.255.255.252 | — |

## 步驟

1. **接線與基本設定**：照表放設備、接線；三台 router 設 hostname、`no ip domain-lookup`、介面 IP、`no shutdown`；兩台 PC 設 IP 與 gateway。
   驗證：每台 router `show ip interface brief`，用到的介面 `up/up`；`show ip route` 只有 C 與 L。
2. **主幹道的 static route（next-hop）**：讓 R1 知道 192.168.30.0/24 要交給 R2、R2 知道去 LAN1 與 LAN3 各要交給誰。Target：R1、R2 的去程。
   驗證：R1、R2 `show ip route` 出現 `S` 路由。
3. **R3 當 stub，只用 default route**：R3 不寫 LAN1 的 static，改用一條 default route 交給 R2。
   驗證：R3 `show ip route` 的 Gateway of last resort 與 `S*` 行；然後 `PC1> ping 192.168.30.10`（第一個可能 timeout，之後要通）。
4. **加 floating static（AD 5）**：R1 加一條去 192.168.30.0/24、經 R3 的備援 static；R3 加一條經 R1 的備援 default route。兩條的 AD 都要比預設 static 大，但不要大到 255。
   驗證：R1、R3 的 `show ip route` **看不到**備援路由（主路由還在）；用 `show running-config | include ip route` 確認兩條都在設定檔裡。
5. **最長前綴比對（LPM）檢驗**：在 R1 暫時加一條 host route：192.168.30.10/32 經 R3（10.0.13.2）。從 PC1 做 `tracert 192.168.30.10`，與加之前的結果比較；再把 host route 用 `no` 移除。
   驗證：加之前 4 跳、加之後 3 跳；說明為什麼 /32 贏過 /24（AD 兩者都是 1）。
6. **模擬主幹道故障**：把 R1 Gi0/1 與 R3 Gi0/1 都 `shutdown`（R2 離線）。
   驗證：R1 與 R3 的 `show ip route`，備援路由出現且 AD 為 5；`PC1> ping 192.168.30.10` 仍然通。結束後 `no shutdown` 還原，備援路由消失。

## 驗收條件

把下列輸出以文字貼回對話：

1. 三台 router `show ip interface brief`：Gi0/0、Gi0/1、Gi0/2 中有接線的介面皆 `up up`，且 IP 與 IP 規劃表一致。
2. 正常狀態 `R1# show ip route`：有 `S 192.168.30.0/24 [1/0] via 10.0.12.2`，且**沒有** `[5/0]` 那一行。
3. 正常狀態 `R3# show ip route`：有 `Gateway of last resort is 10.0.23.1 to network 0.0.0.0` 與 `S* 0.0.0.0/0 [1/0] via 10.0.23.1`。
4. `R2# show ip route`：兩條 `S`（192.168.10.0/24 via 10.0.12.1、192.168.30.0/24 via 10.0.23.2）。
5. `PC1> ping 192.168.30.10`：最後 3 個以上 `Reply from 192.168.30.10`；以及 `PC1> tracert 192.168.30.10` 加 host route 前後的輸出（跳數 4 → 3，且加了 host route 後經過 `10.0.13.2`）。
6. 故障模擬狀態：`R1# show ip route` 有 `S 192.168.30.0/24 [5/0] via 10.0.13.2`；`R3# show ip route` 有 `S* 0.0.0.0/0 [5/0] via 10.0.13.1`；PC1 仍能 ping 通 PC2。
7. 口頭回答：floating static 為什麼平常看不到？

English check: *The backup routes must show administrative distance 5 (`[5/0]`) only while the primary path is down, and the /32 host route must win over the /24 route because of the longest prefix match.*

## 提示

**L1（方向）：** 每台 router 只需要「不是直連的網段」的路由：R2 兩邊都不連 LAN，需要兩條；R3 只有一條出路，想想有沒有比寫一條更省事的路由。Floating static 的關鍵是**讓它比主路由「不受歡迎」**。

**L2（具體）：** 指令格式 `ip route <network> <mask> <next-hop>`；Default route 的網路與 mask 都是 `0.0.0.0`。Floating static 是在指令最後多加一個數字（administrative distance）。Host route 的 mask 是 `255.255.255.255`。`tracert` 是在 PC 的 Command Prompt 輸入。

**L3（近乎答案）：** 備援路由的 AD 設 5（大於預設 static 的 1）。R1 的備援 next hop 是 R3 的 Gi0/2 IP；R3 的備援 default route 的 next hop 是 R1 的 Gi0/2 IP。故障模擬時，兩端都要關（關一端時，另一端的 static 不會知道對面出事）。

## AI-ONLY

### 參考設定

```
! R1
hostname R1
no ip domain-lookup
interface g0/0
 ip address 192.168.10.1 255.255.255.0
 no shutdown
interface g0/1
 ip address 10.0.12.1 255.255.255.252
 no shutdown
interface g0/2
 ip address 10.0.13.1 255.255.255.252
 no shutdown
ip route 192.168.30.0 255.255.255.0 10.0.12.2
ip route 192.168.30.0 255.255.255.0 10.0.13.2 5

! R2
hostname R2
no ip domain-lookup
interface g0/0
 ip address 10.0.12.2 255.255.255.252
 no shutdown
interface g0/1
 ip address 10.0.23.1 255.255.255.252
 no shutdown
ip route 192.168.10.0 255.255.255.0 10.0.12.1
ip route 192.168.30.0 255.255.255.0 10.0.23.2

! R3
hostname R3
no ip domain-lookup
interface g0/0
 ip address 192.168.30.1 255.255.255.0
 no shutdown
interface g0/1
 ip address 10.0.23.2 255.255.255.252
 no shutdown
interface g0/2
 ip address 10.0.13.2 255.255.255.252
 no shutdown
ip route 0.0.0.0 0.0.0.0 10.0.23.1
ip route 0.0.0.0 0.0.0.0 10.0.13.1 5
```

步驟 5（host route）：`R1(config)# ip route 192.168.30.10 255.255.255.255 10.0.13.2`；移除：`no ip route 192.168.30.10 255.255.255.255 10.0.13.2`。
步驟 6：`R1(config)# interface g0/1` → `shutdown`；`R3(config)# interface g0/1` → `shutdown`；還原用 `no shutdown`。

### 預期輸出（正常狀態）

```
R1# show ip route
Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
       D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area
       N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
       E1 - OSPF external type 1, E2 - OSPF external type 2
       i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
       ia - IS-IS inter area, * - candidate default, U - per-user static route
       o - ODR, P - periodic downloaded static route, H - NHRP, l - LISP
       a - application route
       + - replicated route, % - next hop override, p - overrides from PfR

Gateway of last resort is not set

      10.0.0.0/8 is variably subnetted, 4 subnets, 2 masks
C        10.0.12.0/30 is directly connected, GigabitEthernet0/1
L        10.0.12.1/32 is directly connected, GigabitEthernet0/1
C        10.0.13.0/30 is directly connected, GigabitEthernet0/2
L        10.0.13.1/32 is directly connected, GigabitEthernet0/2
      192.168.10.0/24 is variably subnetted, 2 subnets, 2 masks
C        192.168.10.0/24 is directly connected, GigabitEthernet0/0
L        192.168.10.1/32 is directly connected, GigabitEthernet0/0
S     192.168.30.0/24 [1/0] via 10.0.12.2
```

```
R2# show ip route
...
Gateway of last resort is not set

      10.0.0.0/8 is variably subnetted, 4 subnets, 2 masks
C        10.0.12.0/30 is directly connected, GigabitEthernet0/0
L        10.0.12.2/32 is directly connected, GigabitEthernet0/0
C        10.0.23.0/30 is directly connected, GigabitEthernet0/1
L        10.0.23.1/32 is directly connected, GigabitEthernet0/1
S     192.168.10.0/24 [1/0] via 10.0.12.1
S     192.168.30.0/24 [1/0] via 10.0.23.2
```

```
R3# show ip route
...
Gateway of last resort is 10.0.23.1 to network 0.0.0.0

S*    0.0.0.0/0 [1/0] via 10.0.23.1
      10.0.0.0/8 is variably subnetted, 4 subnets, 2 masks
C        10.0.13.0/30 is directly connected, GigabitEthernet0/2
L        10.0.13.2/32 is directly connected, GigabitEthernet0/2
C        10.0.23.0/30 is directly connected, GigabitEthernet0/1
L        10.0.23.2/32 is directly connected, GigabitEthernet0/1
      192.168.30.0/24 is variably subnetted, 2 subnets, 2 masks
C        192.168.30.0/24 is directly connected, GigabitEthernet0/0
L        192.168.30.1/32 is directly connected, GigabitEthernet0/0
```

注意：Packet Tracer 的行序可能與真實 IOS 略有不同，驗收只看有無該行，不看行序。

**測試重點（驗收 5）：** `PC1> tracert 192.168.30.10`

```
加 host route 前（4 跳）：
  1   0 ms   0 ms   0 ms   192.168.10.1
  2   0 ms   0 ms   0 ms   10.0.12.2
  3   0 ms   0 ms   0 ms   10.0.23.2
  4   0 ms   0 ms   0 ms   192.168.30.10

加 host route 後（3 跳；R1 的 192.168.30.10/32 比 /24 更具體）：
  1   0 ms   0 ms   0 ms   192.168.10.1
  2   0 ms   0 ms   0 ms   10.0.13.2
  3   0 ms   0 ms   0 ms   192.168.30.10
```

（時間欄位以實際為準，只驗證跳數與每跳的 IP。）加 host route 後 R1 的路由表：

```
      192.168.30.0/24 is variably subnetted, 2 subnets, 2 masks
S        192.168.30.0/24 [1/0] via 10.0.12.2
S        192.168.30.10/32 [1/0] via 10.0.13.2
```

回程不受 host route 影響：R3 仍用 default route 經 R2 回 PC1（不對稱路徑，ping 仍通；`ping` 回覆的 TTL 兩種情況相同）。

### 預期輸出（故障模擬，R1 Gi0/1 與 R3 Gi0/1 都 shutdown）

```
R1# show ip route
...
Gateway of last resort is not set

      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
C        10.0.13.0/30 is directly connected, GigabitEthernet0/2
L        10.0.13.1/32 is directly connected, GigabitEthernet0/2
      192.168.10.0/24 is variably subnetted, 2 subnets, 2 masks
C        192.168.10.0/24 is directly connected, GigabitEthernet0/0
L        192.168.10.1/32 is directly connected, GigabitEthernet0/0
S     192.168.30.0/24 [5/0] via 10.0.13.2

R3# show ip route
...
Gateway of last resort is 10.0.13.1 to network 0.0.0.0

S*    0.0.0.0/0 [5/0] via 10.0.13.1
      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
C        10.0.13.0/30 is directly connected, GigabitEthernet0/2
L        10.0.13.2/32 is directly connected, GigabitEthernet0/2
      192.168.30.0/24 is variably subnetted, 2 subnets, 2 masks
C        192.168.30.0/24 is directly connected, GigabitEthernet0/0
L        192.168.30.1/32 is directly connected, GigabitEthernet0/0
```

此時 `PC1> ping 192.168.30.10` 通；`tracert` 為 3 跳（192.168.10.1 → 10.0.13.2 → 192.168.30.10）。還原後（兩端 `no shutdown`）主路由回到表中、`[5/0]` 消失。

### 為什麼只關一端會失敗（玩家問起時說明）

Static route 不會偵測遠端故障，只在「next hop 所在的本機介面」消失時才撤回路由。只關 R1 Gi0/1：R1 改走 R3，但 R3 的主 default route 的 next hop 10.0.23.1 仍可達（R3 Gi0/1 還是 up），回程仍送向 R2；R2 因 Gi0/0 down 失去去 LAN1 的路由，回程被丟掉，所以 ping 單向失敗。這也說明 floating static 只有「本機」的 AD 判斷，生產環境會搭配 IP SLA tracking（超出 CCNA 範圍，不用深入）。

### 預期 ping 輸出

```
C:\> ping 192.168.30.10

Pinging 192.168.30.10 with 32 bytes of data:

Request timed out.
Reply from 192.168.30.10: bytes=32 time<1ms TTL=125
Reply from 192.168.30.10: bytes=32 time<1ms TTL=125
Reply from 192.168.30.10: bytes=32 time<1ms TTL=125
```

第一個 timeout 為 ARP 所致，屬正常；TTL 125＝128 − 3 台 router（以 Windows 風格 PC 的初始值 128 計；Packet Tracer 實際顯示以畫面為準，不作為驗收依據）。

### 常見錯誤與診斷方向

| 現象 | 原因／反應 |
|---|---|
| Router 之間的線兩端紅色或 `up/down` | 線材用成 Straight-Through，或對端沒 `no shutdown`；叫玩家檢查線材種類與兩端介面狀態 |
| `S 192.168.30.0/24 [1/0] via 10.0.12.2` 沒出現在 R1 | next hop 打錯，或 R1 Gi0/1 沒 up（next hop 不在直連網段時 static 不會安裝）；叫玩家看 `show ip interface brief` |
| PC1 ping 得到 R3 的 LAN gateway 但 ping 不到 PC2 | PC2 的 gateway 設錯或 R3 Gi0/0 未啟用；看 `show ip interface brief` 與 PC2 的 IP 設定 |
| PC1 ping 不通，R1／R2／R3 路由看起來都對 | 回程缺路由：R2 沒有去 192.168.10.0/24 的 static，或 R3 沒有 default route；請玩家從 PC2 反方向 ping 或逐台檢查回程 |
| R1 的 `show ip route` 同時看到 `[1/0]` 與 `[5/0]` | 玩家把備援 AD 寫成 1（沒加 AD），變成兩條等價的 static，負載平衡；提醒備援要比預設 AD 1 大，並用 `no ip route ...` 刪掉錯的 |
| 備援路由永遠不出現（故障後也沒有） | AD 設成 255（不安裝）、備援 next hop 不可達（R1 Gi0/2 或 R3 Gi0/2 沒 up），或 R1 Gi0/1 沒關 |
| 故障模擬後 ping 不通 | 只關一端；見上節 |
| `tracert` 加了 host route 後仍 4 跳 | host route 的 mask 寫成 255.255.255.0，或 next hop 錯；看 `show ip route` 是否有 `192.168.30.10/32` |
| `ip route 0.0.0.0/0 ...` | `% Invalid input detected at '^' marker.`：要用點分十進位 mask |

**評分**：七項驗收全過給 40 XP；缺 1 項扣 5 XP 並指出缺哪個輸出（最多扣至 20 XP）；玩家沒有 Packet Tracer 時改用 cli-sim，XP 減半。

## 來源

- Floating static route 定義（AD 大於主路由時才會安裝）與 `ip route ... <AD>` 語法、AD 255 不安裝：Cisco, Floating Static Route 技術文件 — https://www.cisco.com/c/en/us/support/docs/dial-access/floating-static-route/118263-technote-nexthop-00.html
- Static route 預設 AD 1、default route 與 `ip route` 設定：Cisco IP Routing Configuration Guide — https://www.cisco.com/c/en/us/td/docs/routers/ios/config/17-x/ip-routing/b-ip-routing/m_iri-ip-prot-indep-0.html
- AD 預設值與選路順序：Cisco, Understand Administrative Distance — https://www.cisco.com/c/en/us/support/docs/ip/border-gateway-protocol-bgp/15986-admin-distance.html
- Packet Tracer 中 router 對 router 使用 cross-over 線：Cisco Learning Network 討論串（非官方文件，僅供參考；網路搜尋未找到 2911 預設介面名稱的官方頁面，Gi0/0–Gi0/2 請玩家以 `show ip interface brief` 確認）— https://community.cisco.com/t5/other-network-architecture/packet-tracer-why-is-a-crossover-cable-used-here/m-p/4050031
- Packet Tracer 實際輸出的行序與時間欄位可能與真實 IOS 不同；TTL、`tracert` 時間以畫面為準，驗收只看跳數、IP、路由代碼與 AD。
