---
id: ch04-c06
type: pt-lab
xp: 40
topics: [vlsm, point-to-point-30, ip-address-config, static-routes, show-ip-route, ping]
---

# 挑戰 6：Packet Tracer 實作，兩台 Router 的 VLSM 與靜態路由

## 目標

Rooty：「地政局批了 `172.16.40.0/24`，總部要 100 台、分部要 50 台，兩台 Router 之間只要 2 個位址。規劃寫在紙上不算數，把它接起來，讓 PC1 ping 得到 PC3。」

English task: *Using VLSM, subnet 172.16.40.0/24 for two LANs and one point-to-point link, configure R1 and R2 with IP addresses and static routes in Packet Tracer, and verify end-to-end connectivity with ping.*

## 拓樸

```
 [PC1]──Fa0────Fa0/1──┐
                      [SW1]──Fa0/24────Gi0/0──[R1]──Gi0/1════Gi0/1──[R2]──Gi0/0────Fa0/24──[SW2]──Fa0/1────Fa0 [PC3]
 [PC2]──Fa0────Fa0/2──┘      LAN-A                    WAN (/30)                  LAN-B
```

（SW1 接 PC1、PC2；SW2 接 PC3。SW 的 Fa0/24 接 Router 的 Gi0/0。以下表為準。）

| 設備 | Packet Tracer 型號 | 介面 | 連到 | 線材 |
|---|---|---|---|---|
| R1 | 2911 Router | Gi0/0 | SW1 `FastEthernet0/24` | Copper Straight-Through |
| R1 | 2911 Router | Gi0/1 | R2 `GigabitEthernet0/1` | Copper Cross-Over |
| R2 | 2911 Router | Gi0/0 | SW2 `FastEthernet0/24` | Copper Straight-Through |
| SW1 | 2960 Switch | Fa0/1、Fa0/2 | PC1、PC2 的 `FastEthernet0` | Copper Straight-Through |
| SW2 | 2960 Switch | Fa0/1 | PC3 的 `FastEthernet0` | Copper Straight-Through |

IP 規劃表（先自己規劃，再核對；VLSM 由大到小分配）：

| 網路 | 需求 | 子網 | Mask | 設備 | 介面 | IP | Gateway |
|---|---|---|---|---|---|---|---|
| LAN-A | 100 台 | `172.16.40.0/25` | 255.255.255.128 | R1 | Gi0/0 | 172.16.40.126 | — |
| | | | | PC1 | Fa0 | 172.16.40.1 | 172.16.40.126 |
| | | | | PC2 | Fa0 | 172.16.40.2 | 172.16.40.126 |
| LAN-B | 50 台 | `172.16.40.128/26` | 255.255.255.192 | R2 | Gi0/0 | 172.16.40.190 | — |
| | | | | PC3 | Fa0 | 172.16.40.129 | 172.16.40.190 |
| WAN | 2 台 | `172.16.40.192/30` | 255.255.255.252 | R1 | Gi0/1 | 172.16.40.193 | — |
| | | | | R2 | Gi0/1 | 172.16.40.194 | — |

未使用空間：`172.16.40.196` – `172.16.40.255`（留作日後成長）。交換器不需要 IP（本實驗不設管理位址）。

## 步驟

1. **接線**：照拓樸表放好 2 台 2911、2 台 2960、3 台 PC 並接線。想一想：Router 對 Router 為什麼選這種線？
   驗證：Router 介面此時是紅色（shutdown），之後設定完會轉綠。
2. **自己做 VLSM 規劃**：寫下（想自己挑戰就先遮住上面 IP 規劃表的子網／IP 欄，只看需求欄）三個子網的 prefix 與網路位址，貼給主持人核對。
   驗證：口頭／文字核對，不需指令。
3. **設定 R1**：hostname、`GigabitEthernet0/0` 與 `GigabitEthernet0/1` 的 IP、啟用介面。LAN 介面用該子網最後一個可用位址，WAN 用第一個可用位址。
   驗證：`show ip interface brief`。
4. **設定 R2**：同上，LAN 用最後一個可用位址，WAN 用第二個（最後一個）可用位址。
   驗證：`show ip interface brief`；並從 R1 `ping 172.16.40.194` 驗證 WAN 通。
5. **設定 PC**：在 PC1、PC2、PC3 的 Desktop → IP Configuration 填入靜態 IP、mask、gateway。
   驗證：PC1 `ping 172.16.40.126`（自己的 gateway）成功。
6. **加靜態路由**：讓 R1 知道 LAN-B 在哪、R2 知道 LAN-A 在哪（各一條）。
   驗證：`show ip route`。
7. **端對端測試**：PC1 ping PC3，PC3 ping PC2。
   驗證：`ping`；並用 `show ip route` 說明封包走了哪一條路由。

## 驗收條件

把輸出用文字貼回對話：

1. `R1# show ip interface brief`：`GigabitEthernet0/0  172.16.40.126  ... up  up`、`GigabitEthernet0/1  172.16.40.193  ... up  up`。
2. `R2# show ip interface brief`：`GigabitEthernet0/0  172.16.40.190 ... up  up`、`GigabitEthernet0/1  172.16.40.194 ... up  up`。
3. `R1# show ip route`：要有 `S    172.16.40.128/26 [1/0] via 172.16.40.194`，以及 `C`／`L` 路由（`C 172.16.40.0/25`、`C 172.16.40.192/30`）。
4. `R2# show ip route`：要有 `S    172.16.40.0/25 [1/0] via 172.16.40.193`。
5. `PC1> ping 172.16.40.129`（PC3）：Packet Tracer 顯示 `Reply from 172.16.40.129` 
6. 口頭說明：為什麼 WAN 用 `/30` 而不是 `/24`？分配時為什麼最大的 LAN-A 排第一？

English check: *Both routers must show up/up interfaces with the planned IPs, each router must have one static route (S) to the remote LAN, and PC1 must ping PC3 successfully.*

## 提示

- **L1**：先把需求由大到小排好，各自算最小夠用的 prefix（記得 +2）。Router 介面預設是關的；PC 要同時填 IP、mask、gateway。
- **L2**：介面設定在 `interface gigabitEthernet 0/0` 底下用 `ip address <ip> <mask>`（點分十進位 mask）加 `no shutdown`；靜態路由是全域指令 `ip route <遠端網路> <mask> <next-hop>`，next-hop 是**對面 Router 在 WAN 上的位址**。
- **L3**：R1 的 LAN-A 是 `172.16.40.0/25`（mask `255.255.255.128`），R1 Gi0/0 設 `172.16.40.126`；LAN-B 從 `172.16.40.128` 開始、prefix 是 /26；R1 要去 LAN-B，next-hop 是 R2 的 WAN IP。其餘請自己排。

## AI-ONLY

**VLSM 驗算（`python3 -I` + `ipaddress`）**：`172.16.40.0/25`（.1–.126，廣播 .127，126 台）、`172.16.40.128/26`（.129–.190，廣播 .191，62 台）、`172.16.40.192/30`（.193–.194，廣播 .195，2 台）；三者互不重疊且都在 `172.16.40.0/24` 內；剩餘 `.196`–`.255`。

**參考設定**

R1：

```
Router>enable
Router#configure terminal
Router(config)#hostname R1
R1(config)#no ip domain-lookup
R1(config)#interface gigabitEthernet 0/0
R1(config-if)#ip address 172.16.40.126 255.255.255.128
R1(config-if)#no shutdown
R1(config-if)#exit
R1(config)#interface gigabitEthernet 0/1
R1(config-if)#ip address 172.16.40.193 255.255.255.252
R1(config-if)#no shutdown
R1(config-if)#exit
R1(config)#ip route 172.16.40.128 255.255.255.192 172.16.40.194
R1(config)#end
R1#write memory
```

R2：

```
Router>enable
Router#configure terminal
Router(config)#hostname R2
R2(config)#no ip domain-lookup
R2(config)#interface gigabitEthernet 0/0
R2(config-if)#ip address 172.16.40.190 255.255.255.192
R2(config-if)#no shutdown
R2(config-if)#exit
R2(config)#interface gigabitEthernet 0/1
R2(config-if)#ip address 172.16.40.194 255.255.255.252
R2(config-if)#no shutdown
R2(config-if)#exit
R2(config)#ip route 172.16.40.0 255.255.255.128 172.16.40.193
R2(config)#end
R2#write memory
```

PC：PC1 `172.16.40.1 / 255.255.255.128 / gw 172.16.40.126`；PC2 `172.16.40.2 / 255.255.255.128 / gw 172.16.40.126`；PC3 `172.16.40.129 / 255.255.255.192 / gw 172.16.40.190`。

**預期輸出（節錄；Packet Tracer 的格式與時間戳可能略有差異，以實機為準）**

```
R1#show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0     172.16.40.126   YES manual up                    up
GigabitEthernet0/1     172.16.40.193   YES manual up                    up
GigabitEthernet0/2     unassigned      YES unset  administratively down down
Vlan1                  unassigned      YES unset  administratively down down

R1#show ip route
...
      172.16.0.0/16 is variably subnetted, 5 subnets, 4 masks
C        172.16.40.0/25 is directly connected, GigabitEthernet0/0
L        172.16.40.126/32 is directly connected, GigabitEthernet0/0
S        172.16.40.128/26 [1/0] via 172.16.40.194
C        172.16.40.192/30 is directly connected, GigabitEthernet0/1
L        172.16.40.193/32 is directly connected, GigabitEthernet0/1
```

R2 的 `show ip route` 對稱：`C 172.16.40.128/26`、`L 172.16.40.190/32`、`C 172.16.40.192/30`、`L 172.16.40.194/32`、`S 172.16.40.0/25 [1/0] via 172.16.40.193`。

```
C:\>ping 172.16.40.129
Pinging 172.16.40.129 with 32 bytes of data:
Request timed out.          <- 第一個包可能因 ARP 掉包
Reply from 172.16.40.129: bytes=32 time<1ms TTL=126
Reply from 172.16.40.129: bytes=32 time<1ms TTL=126
Reply from 172.16.40.129: bytes=32 time<1ms TTL=126
```

（PC 預設 TTL 128，經過 R1、R2 兩個 router 各減 1，故 TTL=126；Packet Tracer 實際顯示依版本不同，TTL 只作參考。）

**常見錯誤與診斷方向**

| 現象 | 原因／反應 |
|---|---|
| 介面 `administratively down` / `down` | 忘了 `no shutdown`；請玩家貼 `show ip interface brief`，問「Status 欄是什麼」 |
| R1 Gi0/1 `up/down` 或線是紅色 | 線材選錯或接錯孔（Router 對 Router 需 Cross-Over，或 PT 版本自動 MDI-X 不同）；請檢查線種與兩端介面 |
| `ping` 本地 gateway 成功、ping 對岸 LAN `Request timed out` | 缺靜態路由，或 next-hop 寫錯；看 `show ip route` 有沒有 `S` 行 |
| R1 能 ping `.194`，PC1 ping 不到 PC3，但 PC1 能 ping `.126` | 只有 R1 有路由，R2 缺回程路由（`S 172.16.40.0/25`）：問「回程封包 R2 知道往哪送嗎？」 |
| `ip route` 的 mask 寫成 `/26` 的反向或用 `255.255.255.0` | 目的網路 mask 寫錯，路由行會是 `172.16.40.128/24` 之類；`ip route` 的 mask 要是目的網路的 mask |
| PC 回報 `Destination host unreachable`（來源是 gateway） | gateway 設錯、PC mask 錯（例如 PC1 填 /26），或 Router 缺路由；對照 PC 的 IP Configuration |
| `% Invalid input detected at '^' marker.` | 在錯誤模式下輸入（例如 `(config-if)#` 用 `ip route`，或 `Router>` 用 `configure`） |
| 把 `172.16.40.192` 設給介面 | 該位址是 /30 的網路位址；IOS 會拒絕或回報 mask 錯誤（確切訊息依版本）；提示玩家算 WAN 的可用範圍 |

**使用的指令皆為 Packet Tracer 支援**：`hostname`、`no ip domain-lookup`、`interface`、`ip address`、`no shutdown`、`ip route`、`show ip interface brief`、`show ip route`、`write memory`、`ping`。

**評分**：6 項驗收全過給 40 XP；缺 1 項扣 10 XP 並指出缺哪個輸出；玩家沒有 Packet Tracer 時改用 cli-sim，XP 減半。

## 來源

- `ip route <prefix> <mask> <next-hop>` 語法：Cisco IOS `ip route` 指令參考 — https://www.cisco.com/E-Learning/bulk/public/tac/cim/cib/using_cisco_ios_software/cmdrefs/ip_route.htm ；IP Routing Protocol-Independent Command Reference — https://www3-realm.cisco.com/en/US/docs/ios-xml/ios/iproute_pi/command/iri-cr-book.pdf
- `ip address` 語法：Cisco IOS Configuring IPv4 Addresses — https://www.cisco.com/en/US/docs/ios-xml/ios/ipaddr_ipv4/configuration/15-1s/config-ipv4-addr.html
- Router 與 Switch 的線材：Cisco Community 討論指出 Gigabit 介面多半可自動偵測、部分機型需 crossover（二手來源；Packet Tracer 實際線材行為以實機為準）— https://community.cisco.com/t5/routing/1921-router-to-2960-s-ethernet-connection-won-t-come-up/m-p/4278482
- 2911 的 `GigabitEthernet0/0`–`0/2` 介面與 2960 的 `FastEthernet0/1-24`：Packet Tracer 內建裝置，以實機面板為準；未在官方文件逐字查到。
- 所有 IP 規劃以 `python3 -I` + `ipaddress` 驗算。
