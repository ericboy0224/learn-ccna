---
id: ch03-c02
type: troubleshoot
xp: 30
videos: [3z8YGEVFTiA]
topics: [troubleshooting, static-route, next-hop, show-ip-route, show-ip-interface-brief]
---

## 任務

**Rooty：** 「昨天下班前，有人『整理』過這三台 router。今天早上，PC1 ping 不到 PC2。我只說一件事：每台 router 各有一個錯，一共三個。你自己找。」

English task: *PC1 cannot ping PC2. Troubleshoot R1, R2 and R3, find and fix the three misconfigurations without rebuilding the configuration, and verify end-to-end connectivity.*

要做的事（To do）：

1. **Reproduce** the problem：從 PC1 ping PC2，確認失敗。
2. **Verify** R1、R2、R3 in order（`show ip interface brief`、`show ip route`、`show running-config | include ip route`）。
3. **Identify and fix** the three faults（**不能重做整套設定**，只能改錯的地方）。
4. **Confirm** PC1 and PC2 can ping each other.
5. **Explain** in one sentence the symptom caused by each fault（用一句話說明每個錯誤造成什麼症狀）。

## 拓樸

與挑戰 1 相同（三台 router 都已設定好，但有三處錯誤）：

```
[PC1]──[SW1]──g0/1 [R1] g0/0 ───────── g0/0 [R2] g0/1 ───────── g0/0 [R3] g0/1──[SW2]──[PC2]
.10          .254         .1    192.168.12.0/24    .2     .2    192.168.13.0/24    .3       .254       .10
192.168.1.0/24                                                                         192.168.3.0/24
```

預期的正確設計：

| 設備 | 介面 | IP | static route |
|---|---|---|---|
| R1 | g0/1 / g0/0 | 192.168.1.254 / 192.168.12.1 | 192.168.3.0/24 via 192.168.12.2 |
| R2 | g0/0 / g0/1 | 192.168.12.2 / 192.168.13.2 | 192.168.1.0/24 via 192.168.12.1；192.168.3.0/24 via 192.168.13.3 |
| R3 | g0/0 / g0/1 | 192.168.13.3 / 192.168.3.254 | 192.168.1.0/24 via 192.168.13.2 |

> 上表是「應該長的樣子」。你拿到的實際狀態有三處不同，要靠 show 指令自己發現。

## 驗收條件

1. `PC1> ping 192.168.3.10` succeeds, and `PC2> ping 192.168.1.10` also succeeds.
2. `show ip route` on all three routers matches the intended design（上表）。
3. No leftover incorrect routes: `show running-config | include ip route` on each router shows only the correct routes.
4. The player explains the symptom and root cause of each fault（說明每個故障的症狀與原因）。

## 提示

**L1（方向）：** 由近到遠查：先確認 PC1 能 ping 到 default gateway，再看 R1 能不能 ping 到下一台，一台一台往前推。問自己：封包死在哪一台？

**L2（具體）：** 每台 router 先看 `show ip interface brief`（IP 與狀態對不對）再看 `show ip route`（每條 S 的網路與 next hop 對不對）。Next hop 要是對方介面的 IP。想看原本打了什麼指令用 `show running-config | include ip route`。

**L3（近乎答案）：** 三個錯各屬於不同類型：一個是「next hop 指到不存在的 IP」、一個是「目的網路打錯」、一個是「介面 IP 設錯，害鄰居找不到你」。拿著這三類去對照三台 router。

## AI-ONLY

### 故障注入清單

| 設備 | 故障 | 正確值 |
|---|---|---|
| R1 | `ip route 192.168.3.0 255.255.255.0 192.168.12.3`（next hop 打成 .3） | next hop 應為 192.168.12.2 |
| R2 | `ip route 192.168.30.0 255.255.255.0 192.168.13.3`（目的網路多打一個 0） | 應為 192.168.3.0 |
| R3 | g0/0 IP 設成 `192.168.31.3 255.255.255.0` | 應為 192.168.13.3 |

R1 / R2 / R3 的其他設定同挑戰 1 參考設定。R2 的 `192.168.1.0/24 via 192.168.12.1` 是正確的。

### 症狀模擬規則

PC1 ping PC2 時，**往返路徑上第一個壞掉的地方**決定結果（優先順序：去程 R1 → R2 → R3，再回程）：

| 當前狀態 | `PC1> ping 192.168.3.10` 輸出 |
|---|---|
| R1 錯（next hop .12.3 沒人回 ARP） | `Reply from 192.168.1.254: Destination host unreachable.`（R1 在 ARP 失敗後回報 host unreachable） |
| R1 已修，R2 錯（沒有 192.168.3.0/24 路由） | `Reply from 192.168.12.2: Destination net unreachable.` |
| R1、R2 已修，R3 的 IP 錯（R2 對 192.168.13.3 ARP 無回應） | `Reply from 192.168.12.2: Destination host unreachable.` |
| 三個都修好 | 4 次 `Reply from 192.168.3.10: bytes=32 time=1ms TTL=125`（第一次可能因 ARP 先 timeout） |

### 各設備故障狀態下的 show 輸出

R1（故障）：

```
R1# show ip route
...
Gateway of last resort is not set

      192.168.1.0/24 is variably subnetted, 2 subnets, 2 masks
C        192.168.1.0/24 is directly connected, GigabitEthernet0/1
L        192.168.1.254/32 is directly connected, GigabitEthernet0/1
S     192.168.3.0/24 [1/0] via 192.168.12.3
      192.168.12.0/24 is variably subnetted, 2 subnets, 2 masks
C        192.168.12.0/24 is directly connected, GigabitEthernet0/0
L        192.168.12.1/32 is directly connected, GigabitEthernet0/0

R1# ping 192.168.3.10
Type escape sequence to abort.
Sending 5, 100-byte ICMP Echos to 192.168.3.10, timeout is 2 seconds:
.....
Success rate is 0 percent (0/5)
```

線索：static 路由「看起來」存在，但 next hop `192.168.12.3` 不是 R2（R2 是 .2）。`show ip interface brief` 完全正常。

R2（故障）：

```
R2# show ip route
...
S     192.168.1.0/24 [1/0] via 192.168.12.1
S     192.168.30.0/24 [1/0] via 192.168.13.3
      192.168.12.0/24 is variably subnetted, 2 subnets, 2 masks
...
```

線索：沒有 `192.168.3.0/24`，反而有 `192.168.30.0/24`。修法：`no ip route 192.168.30.0 255.255.255.0 192.168.13.3`，再 `ip route 192.168.3.0 255.255.255.0 192.168.13.3`。
（若玩家只加新的、沒刪錯的：功能會通，但驗收條件 3 不過，提醒「static 路由不會自動被新的蓋掉，要用 `no` 刪除」。）

R3（故障）：

```
R3# show ip interface brief
Interface                  IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0         192.168.31.3    YES manual up                    up
GigabitEthernet0/1         192.168.3.254   YES manual up                    up
GigabitEthernet0/2         unassigned      YES unset  administratively down down

R3# show ip route
...
      192.168.3.0/24 is variably subnetted, 2 subnets, 2 masks
C        192.168.3.0/24 is directly connected, GigabitEthernet0/1
L        192.168.3.254/32 is directly connected, GigabitEthernet0/1
      192.168.31.0/24 is variably subnetted, 2 subnets, 2 masks
C        192.168.31.0/24 is directly connected, GigabitEthernet0/0
L        192.168.31.3/32 is directly connected, GigabitEthernet0/0

R3# show running-config | include ip route
ip route 192.168.1.0 255.255.255.0 192.168.13.2
```

線索：running-config 有去 192.168.1.0/24 的 static，但 `show ip route` **看不到它**。原因是 next hop 192.168.13.2 不在任何直連網段上，路由無法安裝。修法：

```
R3(config)# interface g0/0
R3(config-if)# ip address 192.168.13.3 255.255.255.0
```

重新設定介面 IP 會直接覆蓋舊值，不必先 `no ip address`。修好後 static 路由自動出現在表中。

### 參考修正指令（完整）

```
R1(config)# no ip route 192.168.3.0 255.255.255.0 192.168.12.3
R1(config)# ip route 192.168.3.0 255.255.255.0 192.168.12.2

R2(config)# no ip route 192.168.30.0 255.255.255.0 192.168.13.3
R2(config)# ip route 192.168.3.0 255.255.255.0 192.168.13.3

R3(config)# interface g0/0
R3(config-if)# ip address 192.168.13.3 255.255.255.0
```

### 補充教學點（玩家做完後問）

- 如果 R1 同時有「錯的 next hop」與「對的 next hop」兩條去同一網路的 static，兩條 AD 都是 1、前綴相同，IOS 會都放進路由表並做**負載平衡**，一部分封包送到不存在的 next hop 而丟失。所以修路由要先 `no` 掉錯的。
- 每個故障對應的症狀不同：next hop 打錯＝ARP 失敗（host unreachable）；網路打錯＝沒有路由（net unreachable）；鄰居 IP 錯＝上游 ARP 失敗，且本機 static 因 next hop 不可達而不進表。
