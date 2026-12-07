---
id: ch04-c03
type: cli-sim
xp: 30
topics: [vlsm, ip-address-config, static-routes, show-ip-interface-brief]
---

# 挑戰 3：實戰接線，替兩台 Router 設定 VLSM 位址

## 任務

封包城東區新設兩個據點：總部（HQ）與分部（Branch）。地政局給你 `10.20.30.0/24`，要你**先自己做 VLSM 規劃，再登入兩台 router 把介面位址設好**，最後讓 HQ 的電腦能 ping 到 Branch 的電腦。

路由老大 Rooty：「規劃寫在紙上，設定寫在 router 裡。ping 不通，一切都是空談。」

需求（主機數含 router 介面）：

| 網路 | 需要 | 接在哪裡 |
|---|---|---|
| HQ-LAN | 100 台 | R1 Gi0/0 |
| Lab | 50 台 | R1 Gi0/1 |
| Office | 25 台 | R2 Gi0/0 |
| Guest | 10 台 | R2 Gi0/1 |
| WAN | 2 台 | R1 Gi0/2 與 R2 Gi0/2 之間 |

規則：
- 從最大的需求開始，由 `10.20.30.0` 往後排。
- 每個 LAN，router 介面用該子網**最後一個可用位址**，PC 用**第一個可用位址**。
- WAN 子網：R1 用第一個可用位址，R2 用第二個（最後一個）。
- 在兩台 router 上加靜態路由，讓四個 LAN 互通。

English task: *Plan a VLSM scheme for 10.20.30.0/24, configure the interface IP addresses on R1 and R2, add static routes, and verify end-to-end reachability with ping.*

## 拓樸

```
 [PC-HQ]──[SW1]──Gi0/0┐                     ┌Gi0/0──[SW3]──[PC-Office]
                      │ R1 Gi0/2═══Gi0/2 R2 │
 [PC-Lab]─[SW2]──Gi0/1┘     WAN              └Gi0/1──[SW4]──[PC-Guest]
```

初始狀態：兩台 router 都是出廠預設（主機名稱 `Router`，所有介面 shutdown、沒有 IP）。

```
Router#show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0     unassigned      YES unset  administratively down down
GigabitEthernet0/1     unassigned      YES unset  administratively down down
GigabitEthernet0/2     unassigned      YES unset  administratively down down
```

## 驗收條件

1. VLSM plan first: the player states the prefix and network address of all 5 subnets（主持人驗算後才讓玩家進 CLI；錯了就用提示引導）。
2. `show ip interface brief`: all three interfaces on R1 and R2 show `up/up` and the IP addresses match the plan.
3. `show ip route`: R1 has static routes (`S`) to Office and Guest; R2 has static routes (`S`) to HQ-LAN and Lab.
4. `ping` from PC-HQ to PC-Guest succeeds（第一次 ping 可能因 ARP 掉 1 到 2 個包）。
5. Explain why the mask in `ip route` is the destination network's mask.

## 提示

- **L1（方向）**：先把需求由大到小排好，算每個子網的最小 prefix；CLI 要輸入點分十進位 mask，不是 `/xx`。
- **L2（具體）**：進入介面用 `interface gigabitEthernet 0/0`，設 IP 用 `ip address <ip> <mask>`，**別忘了 `no shutdown`**；靜態路由是 `ip route <目的網路> <mask> <next-hop>`。
- **L3（近乎答案）**：HQ-LAN 是 `10.20.30.0/25`（mask `255.255.255.128`），所以 R1 Gi0/0 設 `10.20.30.126 255.255.255.128`；Lab 從 `10.20.30.128` 開始，請玩家自己排下去。

## AI-ONLY

### 規劃（已用 Python 驗算）

| 網路 | Prefix | Mask | 網路位址 | 廣播位址 | PC | Router |
|---|---|---|---|---|---|---|
| HQ-LAN (100) | /25 | 255.255.255.128 | 10.20.30.0 | 10.20.30.127 | 10.20.30.1 | R1 Gi0/0 = 10.20.30.126 |
| Lab (50) | /26 | 255.255.255.192 | 10.20.30.128 | 10.20.30.191 | 10.20.30.129 | R1 Gi0/1 = 10.20.30.190 |
| Office (25) | /27 | 255.255.255.224 | 10.20.30.192 | 10.20.30.223 | 10.20.30.193 | R2 Gi0/0 = 10.20.30.222 |
| Guest (10) | /28 | 255.255.255.240 | 10.20.30.224 | 10.20.30.239 | 10.20.30.225 | R2 Gi0/1 = 10.20.30.238 |
| WAN (2) | /30 | 255.255.255.252 | 10.20.30.240 | 10.20.30.243 | R1 Gi0/2 = 10.20.30.241 | R2 Gi0/2 = 10.20.30.242 |

### R1 參考設定

```
Router> enable
Router# configure terminal
Router(config)# hostname R1
R1(config)# interface GigabitEthernet0/0
R1(config-if)# ip address 10.20.30.126 255.255.255.128
R1(config-if)# no shutdown
R1(config-if)# exit
R1(config)# interface GigabitEthernet0/1
R1(config-if)# ip address 10.20.30.190 255.255.255.192
R1(config-if)# no shutdown
R1(config-if)# exit
R1(config)# interface GigabitEthernet0/2
R1(config-if)# ip address 10.20.30.241 255.255.255.252
R1(config-if)# no shutdown
R1(config-if)# exit
R1(config)# ip route 10.20.30.192 255.255.255.224 10.20.30.242
R1(config)# ip route 10.20.30.224 255.255.255.240 10.20.30.242
R1(config)# end
R1# show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0     10.20.30.126    YES manual up                    up
GigabitEthernet0/1     10.20.30.190    YES manual up                    up
GigabitEthernet0/2     10.20.30.241    YES manual up                    up
```

### R2 參考設定

```
Router> enable
Router# configure terminal
Router(config)# hostname R2
R2(config)# interface GigabitEthernet0/0
R2(config-if)# ip address 10.20.30.222 255.255.255.224
R2(config-if)# no shutdown
R2(config-if)# exit
R2(config)# interface GigabitEthernet0/1
R2(config-if)# ip address 10.20.30.238 255.255.255.240
R2(config-if)# no shutdown
R2(config-if)# exit
R2(config)# interface GigabitEthernet0/2
R2(config-if)# ip address 10.20.30.242 255.255.255.252
R2(config-if)# no shutdown
R2(config-if)# exit
R2(config)# ip route 10.20.30.0 255.255.255.128 10.20.30.241
R2(config)# ip route 10.20.30.128 255.255.255.192 10.20.30.241
R2(config)# end
R2# show ip route
...
Gateway of last resort is not set

      10.0.0.0/8 is variably subnetted, 8 subnets, 6 masks
S        10.20.30.0/25 [1/0] via 10.20.30.241
S        10.20.30.128/26 [1/0] via 10.20.30.241
C        10.20.30.192/27 is directly connected, GigabitEthernet0/0
L        10.20.30.222/32 is directly connected, GigabitEthernet0/0
C        10.20.30.224/28 is directly connected, GigabitEthernet0/1
L        10.20.30.238/32 is directly connected, GigabitEthernet0/1
C        10.20.30.240/30 is directly connected, GigabitEthernet0/2
L        10.20.30.242/32 is directly connected, GigabitEthernet0/2
```

### PC 設定

- PC-HQ：`10.20.30.1 / 255.255.255.128`，gateway `10.20.30.126`。
- PC-Lab：`10.20.30.129 / 255.255.255.192`，gateway `10.20.30.190`。
- PC-Office：`10.20.30.193 / 255.255.255.224`，gateway `10.20.30.222`。
- PC-Guest：`10.20.30.225 / 255.255.255.240`，gateway `10.20.30.238`。

過關檢查：在 PC-HQ 執行 `C:\>ping 10.20.30.225` 成功（第一次可能出現 `Request timed out.`，ARP 完成後 `Reply from 10.20.30.225: bytes=32 time<1ms TTL=126`；若 PC 的起始 TTL 是 128，途中經過 R1、R2 兩台 router，每台減 1，所以是 126；TTL 起始值依 OS 而異）。

### 常見錯誤與對應輸出

| 玩家做法 | 模擬輸出／結果 |
|---|---|
| 在介面下打 `ip address 10.20.30.126 /25` | `% Invalid input detected at '^' marker.` |
| 把網路位址當 IP：`ip address 10.20.30.0 255.255.255.128` | `Bad mask /25 for address 10.20.30.0`（格式依 IOS 版本略異；新版 IOS 也可能不同，以實機為準） |
| R1 Gi0/1 的位址落在 Gi0/0 已佔用的網路內，例如 `10.20.30.100 255.255.255.192` | `% 10.20.30.64 overlaps with GigabitEthernet0/0`（IOS 會指出重疊的介面；位址部分依版本略有差異） |
| 忘了 `no shutdown` | `show ip interface brief` 顯示 `administratively down down` |
| 靜態路由 mask 寫錯，例如 `ip route 10.20.30.192 255.255.255.0 10.20.30.242` | `%Inconsistent address and mask`（網路位址有主機位元，與 mask 不一致） |
| R2 的 PC 閘道設錯 | PC 無法離開子網，`ping` 其他子網 `Request timed out.` |
| 用 `/25` 給 HQ-LAN，卻把 Lab 排在 `.100` | 子網重疊（紙上規劃錯誤），主持人要玩家回頭檢查「網路位址 = 上一個廣播 + 1」 |

> 註：`Bad mask /25 for address 10.20.30.0` 這類訊息的確切格式依 IOS 版本略有不同；Cisco 官方文件沒有逐字列出，Cisco Community 討論串可佐證「把網路位址／廣播位址設給介面會出現 `Bad mask /N for address ...`」。以實際設備輸出為準。

## 來源

- 規劃表、路由表標題（`8 subnets, 6 masks`：/25、/26、/27、/28、/30、/32）以 `python3 -I` + `ipaddress` 驗算。
- Bad mask 訊息（非官方文件、僅供參考）：https://community.cisco.com/t5/switching/bad-mask/m-p/1972424 、https://community.cisco.com/t5/switching/bad-mask-24-for-address-10-0-0-1/m-p/2341627
