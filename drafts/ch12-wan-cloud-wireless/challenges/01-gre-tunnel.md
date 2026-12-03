---
id: ch12-c01
type: cli-sim
xp: 30
topics: [gre, tunnel, ospf, wan]
---

# 挑戰 01：在 Internet 上拉一條「假」專線（GRE Tunnel）

## 任務

Rooty：「兩個分公司只靠 ISP 相連，但老闆要它們看起來像『直接接一條線』，還要能跑 OSPF。給我建一條 GRE 隧道，然後讓兩邊 LAN 的 PC 互 ping 得到。」

English task: *Configure a GRE tunnel (`Tunnel0`) between R1 and R2 over the ISP network, add default routes to reach the remote tunnel endpoints, enable OSPF process 1 area 0 across the tunnel and LANs (with passive LAN interfaces), and verify end-to-end connectivity between PC1 and PC2.*

（GRE 本身**不加密**，這裡只是用最簡單的隧道體驗「封裝」。）

## 拓樸

```
 PC1──[R1]──g0/0/0 ───(ISP 雲)─── g0/0/0──[R2]──PC2
10.0.1.100 g0/0 =10.0.1.1             g0/0 =10.0.2.1  10.0.2.100

 R1 g0/0/0 = 100.0.0.2/30  (ISP 端 100.0.0.1)
 R2 g0/0/0 = 200.0.0.2/30  (ISP 端 200.0.0.1)
 Tunnel0   : R1 192.168.1.1/30  ↔  R2 192.168.1.2/30
```

初始狀態：兩台路由器的實體介面、LAN 介面 IP 已設定完成；**尚未**有隧道、路由或 OSPF。ISP 路由器只負責互連 100.0.0.0/30 與 200.0.0.0/30 兩個網段（ISP 內部路由已通）。

## 驗收條件

1. R1 與 R2 之間建好 `Tunnel0`，`show ip interface brief` 兩邊 Tunnel0 皆 `up/up`。
2. 從 R1 `ping 192.168.1.2` 成功。
3. R1、R2 在 Tunnel0 與 LAN 介面跑 **OSPF process 1、area 0**，LAN 介面設為 passive，兩邊成為 OSPF 鄰居。
4. `show ip route` 在 R1 上看到 `10.0.2.0/24` 經 `Tunnel0` 學到（O），R2 對稱。
5. PC1 ping PC2 成功（前一兩個封包可能因 ARP 失敗）。

English check: *`Tunnel0` is `up/up` on both R1 and R2, `show ip ospf neighbor` shows `FULL/  -` over `Tunnel0`, `show ip route` displays the remote `/24` LAN via `Tunnel0`, and PC1 successfully pings PC2.*

## 提示

- **L1**：隧道需要三個基本元素：從哪個介面出去、對端是誰、隧道自己的 IP。還有：路由器要先「到得了」對端的實體 IP，才能建隧道。
- **L2**：`interface tunnel 0` → `tunnel source` / `tunnel destination` / `ip address`。Tunnel0 若是 `up/down`，用 `show ip route` 檢查有沒有到 `tunnel destination` 的路由。
- **L3**：兩邊各加一條預設路由指向各自 ISP 端（R1 → 100.0.0.1，R2 → 200.0.0.1）。OSPF 用 `network <IP> 0.0.0.0 area 0` 精準宣告 Tunnel0 與 g0/0 的 IP，再 `passive-interface g0/0`。

## AI-ONLY

### 標準答案（完整參考設定）

```
R1(config)# interface tunnel 0
R1(config-if)# tunnel source g0/0/0
R1(config-if)# tunnel destination 200.0.0.2
R1(config-if)# ip address 192.168.1.1 255.255.255.252
R1(config-if)# exit
R1(config)# ip route 0.0.0.0 0.0.0.0 100.0.0.1
R1(config)# router ospf 1
R1(config-router)# network 192.168.1.1 0.0.0.0 area 0
R1(config-router)# network 10.0.1.1 0.0.0.0 area 0
R1(config-router)# passive-interface g0/0

R2(config)# interface tunnel 0
R2(config-if)# tunnel source g0/0/0
R2(config-if)# tunnel destination 100.0.0.2
R2(config-if)# ip address 192.168.1.2 255.255.255.252
R2(config-if)# exit
R2(config)# ip route 0.0.0.0 0.0.0.0 200.0.0.1
R2(config)# router ospf 1
R2(config-router)# network 192.168.1.2 0.0.0.0 area 0
R2(config-router)# network 10.0.2.1 0.0.0.0 area 0
R2(config-router)# passive-interface g0/0
```

### 預期驗證輸出

```
R1# show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0     10.0.1.1        YES manual up                    up
GigabitEthernet0/0/0   100.0.0.2       YES manual up                    up
Tunnel0                192.168.1.1     YES manual up                    up

R1# ping 192.168.1.2
Type escape sequence to abort.
Sending 5, 100-byte ICMP Echos to 192.168.1.2, timeout is 2 seconds:
!!!!!
Success rate is 100 percent (5/5), round-trip min/avg/max = 1/2/4 ms

R1# show ip ospf neighbor
Neighbor ID     Pri   State           Dead Time   Address         Interface
200.0.0.2         0   FULL/  -        00:00:36    192.168.1.2     Tunnel0

R1# show ip route ospf
      10.0.0.0/8 is variably subnetted, 3 subnets, 2 masks
O        10.0.2.0/24 [110/1001] via 192.168.1.2, 00:00:21, Tunnel0
```

> 說明：OSPF 在 Tunnel 上預設為 point-to-point，故 Pri 0、State `FULL/  -`；Neighbor ID 是對端 router-id（沒設 router-id/loopback 時取最高的介面 IP：R2 的 200.0.0.2；R1 在 R2 上則是 192.168.1.1）。Tunnel 預設頻寬依 IOS 版本而異：新版 IOS 15.x／IOS-XE 常為 **100 Kbps**（OSPF cost = 100,000 / 100 = 1000，加 LAN 介面 cost 1 = **1001**）；傳統舊版 IOS 預設 **9 Kbps**（OSPF cost = 100,000 / 9 = 11111，加 LAN 1 = **11112**），以實機為準。

### 故障注入與常見錯誤

| 故障 | 現象（錯誤輸出） | 原因與解法 |
|---|---|---|
| R2 沒有到 100.0.0.2 的路由 | `Tunnel0  192.168.1.2  YES manual up  down`（up/down） | Tunnel destination 不可達 → 補預設路由或靜態路由 |
| R1 的 `tunnel destination` 打成 200.0.0.1（ISP 端） | Tunnel0 雖 up/up，但 `ping 192.168.1.2` 失敗，R2 沒收到 | destination 必須是對端路由器的 WAN IP：200.0.0.2 |
| 兩邊 Tunnel IP 不同網段（例 192.168.1.1/30 與 192.168.2.2/30） | ping 失敗；OSPF 鄰居起不來 | Tunnel 兩端要在同一子網 |
| OSPF network 宣告漏掉 Tunnel0 | `show ip ospf neighbor` 為空 | 補 `network 192.168.1.x 0.0.0.0 area 0` |
| 忘了 `passive-interface g0/0` | 可運作，但會往 LAN 送 Hello（不扣分，只是不佳實務） | 補上 passive |
| 隧道建好但預設路由沒設，PC 互 ping 失敗 | PC1 ping PC2 `Request timed out` | 檢查 OSPF 是否學到 LAN 路由 |

### 封裝觀念（可口頭考玩家）

從 R1 送往 R2 Tunnel 的 ping：內層 IP header 為 `192.168.1.1 → 192.168.1.2`（ICMP），外面加 **GRE header**，再外面是**新的 IP header** `100.0.0.2 → 200.0.0.2`（ISP 網路只看得到這一層）。
<!-- /AI-ONLY -->
