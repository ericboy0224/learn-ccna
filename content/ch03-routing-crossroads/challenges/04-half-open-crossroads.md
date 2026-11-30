---
id: ch03-c04
type: troubleshoot
xp: 30
videos: [3z8YGEVFTiA]
topics: [troubleshooting, static-route, subnet-mask, routing-loop, interface-shutdown, show-ip-route, no-ip-route]
---

## 任務

**Rooty：** 「同一棟大樓，PC3 的信寄得到，PC2 的信寄不到。三台 router 又各壞一處。這次沒有線索紙條，只有你的 `show` 指令。」

要做的事：

1. 從 PC1 分別 ping PC3 與 PC2，記下**兩者的結果不同**。
2. 用 `show ip interface brief`、`show ip route`、`show running-config | include ip route` 找出每台 router 的錯。
3. 修好三個錯。**修錯誤的 static route 時，必須先用 `no ip route ...` 刪掉，不能只加新的。**
4. 修好後 PC1 要能同時 ping 通 PC2 與 PC3。

## 拓樸

```
[PC1]──[SW1]──g0/1 [R1] g0/0 ──── g0/0 [R2] g0/1 ──── g0/0 [R3] g0/1──[SW2]──┬──[PC3] .10
.10          .254        .1   12.0/24   .2      .2   13.0/24   .3       .254           └──[PC2] .200
192.168.1.0/24                (192.168.12 / 192.168.13)                  192.168.3.0/24
```

| 設備 | 介面 | IP / 遮罩 | 備註 |
|---|---|---|---|
| PC1 | NIC | 192.168.1.10 / 24 | gateway 192.168.1.254 |
| R1 | g0/1、g0/0 | 192.168.1.254、192.168.12.1 | |
| R2 | g0/0、g0/1 | 192.168.12.2、192.168.13.2 | |
| R3 | g0/0、g0/1 | 192.168.13.3、192.168.3.254 | |
| PC3 | NIC | 192.168.3.10 / 24 | gateway 192.168.3.254 |
| PC2 | NIC | 192.168.3.200 / 24 | gateway 192.168.3.254 |

正確設計與挑戰 1、2 相同（R1：去 192.168.3.0/24 via 192.168.12.2；R2：去 192.168.1.0/24 via 192.168.12.1、去 192.168.3.0/24 via 192.168.13.3；R3：去 192.168.1.0/24 via 192.168.13.2）。你拿到的是「壞掉的版本」。

## 驗收條件

1. `PC1> ping 192.168.3.10` 與 `PC1> ping 192.168.3.200` 都成功。
2. 三台 router 的 `show ip interface brief` 都是 `up / up`（有接線的介面）。
3. 每台 router 的 `show running-config | include ip route` 只剩正確的 static route，沒有殘留錯誤指令。
4. 玩家能回答：為什麼 PC3 與 PC2 的症狀不一樣？

## 提示

**L1（方向）：** 先分別 ping 兩台 PC，結果不同代表「路由範圍」有問題，不是整條線斷掉。再從 R1 開始，一台一台問「這台 router 把封包交給誰？」

**L2（具體）：** 用 `show ip route` 逐字讀每一條 S：目的網路的**遮罩**對不對？next hop 是不是對面 router 的介面 IP？再用 `show ip interface brief` 看每個介面是不是 `up / up`，C 與 L 有沒有出現。

**L3（近乎答案）：** 三個錯各自屬於不同種類：一個是「遮罩寫太長，只涵蓋半個網段」，一個是「next hop 指到不該指的鄰居，封包來回彈」，一個是「介面被關掉」。拿這三類去對照 R1、R2、R3。

## AI-ONLY

### 故障注入清單

| 設備 | 故障（壞掉的設定） | 正確設定 |
|---|---|---|
| R1 | `ip route 192.168.3.0 255.255.255.128 192.168.12.2`（/25，只涵蓋 192.168.3.0–127） | `ip route 192.168.3.0 255.255.255.0 192.168.12.2` |
| R2 | `ip route 192.168.3.0 255.255.255.0 192.168.12.1`（next hop 指回 R1） | `ip route 192.168.3.0 255.255.255.0 192.168.13.3`；另一條 `192.168.1.0/24 via 192.168.12.1` 是對的 |
| R3 | `interface g0/0` 處於 `shutdown` | `no shutdown` |

已驗算：192.168.3.0/255.255.255.128 = 192.168.3.0/25；192.168.3.10 落在其中，192.168.3.200 不在其中（所以 PC3 的症狀與 PC2 不同）。

### 症狀模擬規則（Windows PC，初始 TTL 128）

| 狀態 | `PC1> ping 192.168.3.10`（PC3） | `PC1> ping 192.168.3.200`（PC2） |
|---|---|---|
| 初始（三個錯都在） | `Reply from 192.168.12.2: TTL expired in transit.` | `Reply from 192.168.1.254: Destination net unreachable.` |
| R1 已修（遮罩改 /24） | 同左（R2 還在迴圈） | `Reply from 192.168.12.2: TTL expired in transit.` |
| R1、R2 已修（R3 g0/0 仍 shutdown） | `Reply from 192.168.12.2: Destination net unreachable.` | 同左 |
| 三個都修好 | 4 次 `Reply from 192.168.3.10: bytes=32 time=1ms TTL=125` | 4 次 `Reply from 192.168.3.200: bytes=32 time=1ms TTL=125` |

說明：

- 初始 PC2 的 ping：R1 的 `192.168.3.0/25` 不涵蓋 .200，沒有任何符合路由，R1 自己回 `Destination net unreachable`（來源是 R1 的 192.168.1.254）。
- TTL expired：封包在 R1、R2 之間來回，TTL 從 128 每過一台 router 減 1。R1 收到的 TTL 是偶數，R2 收到的是奇數，TTL 為 1 時由 R2 丟棄並回 ICMP time exceeded，來源是 R2 收進封包的介面 IP 192.168.12.2（已用腳本模擬確認：最後丟棄的是 R2）。
- R3 g0/0 shutdown 時，R2 的 g0/1 沒有 C/L 路由，`192.168.3.0/24 via 192.168.13.3` 因 next hop 不可達**不會進 routing table**，R2 沒有符合 192.168.3.x 的路由，回 net unreachable。

### 各步驟 show 輸出

R1（故障）：

```
R1# show ip route
...
Gateway of last resort is not set

      192.168.1.0/24 is variably subnetted, 2 subnets, 2 masks
C        192.168.1.0/24 is directly connected, GigabitEthernet0/1
L        192.168.1.254/32 is directly connected, GigabitEthernet0/1
      192.168.3.0/25 is subnetted, 1 subnets
S        192.168.3.0 [1/0] via 192.168.12.2
      192.168.12.0/24 is variably subnetted, 2 subnets, 2 masks
C        192.168.12.0/24 is directly connected, GigabitEthernet0/0
L        192.168.12.1/32 is directly connected, GigabitEthernet0/0
```

> 注意：遮罩不是 /24 時，IOS 會把該 static 顯示在「`192.168.3.0/25 is subnetted`」這種標題之下，且只顯示網路位址而不帶 `/25`。玩家應該在 `show running-config | include ip route` 看到 `255.255.255.128` 才確定是遮罩錯。

```
R1# show running-config | include ip route
ip route 192.168.3.0 255.255.255.128 192.168.12.2
```

R2（故障）：

```
R2# show running-config | include ip route
ip route 192.168.1.0 255.255.255.0 192.168.12.1
ip route 192.168.3.0 255.255.255.0 192.168.12.1
```

R2 只加新路由、沒刪錯的（`ip route 192.168.3.0 255.255.255.0 192.168.13.3`），兩條前綴相同、AD 都是 1，兩條都進表，IOS 做負載平衡（這是影片 3z8YGEVFTiA 示範的現象）。R3 修好後的顯示：

```
R2# show ip route static
...
S     192.168.1.0/24 [1/0] via 192.168.12.1
S     192.168.3.0/24 [1/0] via 192.168.13.3
                     [1/0] via 192.168.12.1
```

此時一部分封包仍送回 R1 → 迴圈，結果不穩定（取決於 IOS 如何分配流量，模擬器固定讓 PC1→PC2/PC3 的 ping 在還有錯誤路由時顯示 `TTL expired in transit`）。必須：

```
R2(config)# no ip route 192.168.3.0 255.255.255.0 192.168.12.1
```

R3（故障）：

```
R3# show ip interface brief
Interface                  IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0         192.168.13.3    YES manual administratively down down
GigabitEthernet0/1         192.168.3.254   YES manual up                    up
```

R2（R3 還沒修好時）：

```
R2# show ip interface brief
Interface                  IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0         192.168.12.2    YES manual up                    up
GigabitEthernet0/1         192.168.13.2    YES manual up                    down
```

> 影片 3z8YGEVFTiA 與 XHxOtIav2k8 的 Packet Tracer 畫面中，對端尚未啟用時本端顯示 `up / down`；真實設備對端 shutdown 時，本端通常是 `down / down`。模擬器照 Packet Tracer 顯示 `up / down`，玩家若答 `down / down` 也接受。

### 參考修正指令

```
R1(config)# no ip route 192.168.3.0 255.255.255.128 192.168.12.2
R1(config)# ip route 192.168.3.0 255.255.255.0 192.168.12.2

R2(config)# no ip route 192.168.3.0 255.255.255.0 192.168.12.1
R2(config)# ip route 192.168.3.0 255.255.255.0 192.168.13.3

R3(config)# interface g0/0
R3(config-if)# no shutdown
```

### 小技巧（玩家問起時可以提）

- 想刪掉一條 static：`show running-config | include ip route` 找到那一行，整行複製貼上，在行首加 `no ` 就刪掉了（影片示範用 Ctrl+A 跳到行首）。
- 介面 IP 設錯時**不必先刪**，直接重打新的 `ip address` 會覆蓋舊的；但 static route 不會被新的覆蓋，要 `no` 掉錯的。

### 通關話術

「PC3 通、PC2 不通的那一刻，你就判斷是『範圍』問題而不是線斷了。還行。」並問：「如果 PC2 的位址是 192.168.3.100，原本的 /25 錯誤會被發現嗎？」（答：不會，.100 落在 0–127 內，錯誤會潛伏更久。）
