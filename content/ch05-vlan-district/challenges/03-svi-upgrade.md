---
id: ch05-c03
type: cli-sim
xp: 30
topics: [layer3-switch, svi, routed-port, ip-routing, default-route]
---

# 挑戰 3：把路由器請進交換器——SVI 升級大作戰

## 任務

住宅區人口暴增，R1 那根「棒子」（router-on-a-stick）被塞爆。Rooty：「SW2 換成 Layer 3 交換器了。把 inter-VLAN routing 搬進 SW2，R1 只負責出城。」

你要做：

1. 拆掉 R1 的三個子介面，把 R1 Gi0/0 改成與 SW2 之間的點對點 /30 連線（R1 `10.0.0.194`，SW2 `10.0.0.193`）。
2. SW2 的 Gi1/0/2 改成 routed port，SW2 開啟 IP 路由，並加一條預設路由指向 R1。
3. 在 SW2 建立 VLAN 10、20、30 的 SVI，位址沿用原本的 gateway（`10.0.0.62`、`10.0.0.126`、`10.0.0.190`，遮罩 `255.255.255.192`），PC 不用改。
4. 驗證：VLAN 10 的 PC ping VLAN 30 的 PC 時，封包**不經過** R1。

*Task: Replace router-on-a-stick with inter-VLAN routing on a Layer 3 switch: enable `ip routing`, convert Gi1/0/2 to a routed port, create SVIs for VLAN 10, 20 and 30, and add a default route to R1.*

## 拓樸

```
 PC1(V10) ─┐                                       SW2 (Layer 3 switch)
 PC2(V10) ─┤ SW1 ══ trunk ══ Gi1/0/1  SW2 ── Gi1/0/2 ── Gi0/0 ── R1 ── (Internet)
 PC3(V30) ─┘                  PC5(V20) ─ Gi1/0/3      10.0.0.193/30  10.0.0.194/30
```

設備：SW2 必須是 Layer 3 交換器（Packet Tracer 的 3560-24PS 或 3650-24PS；2960 不支援 `ip routing`，不能用）；SW1 可用 2960；R1 用 2911。Packet Tracer 各版本對 L3 指令的支援略有不同，指令被拒絕時先確認型號。

初始狀態：SW1–SW2 已是 trunk，VLAN 10/20/30 已在兩台交換器存在；R1 目前用 `Gi0/0.10/.20/.30` 子介面；SW2 的 Gi1/0/2 目前是 trunk（上一個 Lab 留下的設定）。

## 驗收條件

- SW2 `show ip interface brief`: Vlan10, Vlan20 and Vlan30 are up/up; Gi1/0/2 shows `10.0.0.193`.
- SW2 `show ip route`: a default route (`S*`) via 10.0.0.194, plus `C` and `L` routes for the three SVI subnets.
- SW2 `show interfaces status`: the Vlan column for Gi1/0/2 shows `routed`.
- Explain: an SVI for VLAN 40 has an IP address and `no shutdown` but is down/down. List two possible causes.

## 提示

**L1（方向）**：交換器想變路由器，要先開一個全域功能；實體埠想有 IP，要先改變它的「層級」。

**L2（具體）**：兩個關鍵指令是 `ip routing` 與 `no switchport`（Gi1/0/2 原本是 trunk，`no switchport` 之後它就變成 L3 埠）。建立 SVI 後別忘了 `no shutdown`。

**L3（近乎答案）**：
```
SW2(config)# ip routing
SW2(config)# interface gigabitEthernet 1/0/2
SW2(config-if)# no switchport
SW2(config-if)# ip address 10.0.0.193 255.255.255.252
（SVI 與預設路由留給你）
```

## AI-ONLY

<!-- AI-ONLY -->
**參考設定**

```
R1(config)# no interface gigabitEthernet 0/0.10
R1(config)# no interface gigabitEthernet 0/0.20
R1(config)# no interface gigabitEthernet 0/0.30
R1(config)# interface gigabitEthernet 0/0
R1(config-if)# ip address 10.0.0.194 255.255.255.252
R1(config-if)# no shutdown

SW2(config)# ip routing
SW2(config)# interface gigabitEthernet 1/0/2
SW2(config-if)# no switchport
SW2(config-if)# ip address 10.0.0.193 255.255.255.252
SW2(config-if)# exit
SW2(config)# ip route 0.0.0.0 0.0.0.0 10.0.0.194
SW2(config)# interface vlan 10
SW2(config-if)# ip address 10.0.0.62 255.255.255.192
SW2(config-if)# no shutdown
SW2(config-if)# interface vlan 20
SW2(config-if)# ip address 10.0.0.126 255.255.255.192
SW2(config-if)# no shutdown
SW2(config-if)# interface vlan 30
SW2(config-if)# ip address 10.0.0.190 255.255.255.192
SW2(config-if)# no shutdown
```

**預期輸出**

```
SW2# show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
Vlan10                 10.0.0.62       YES manual up                    up
Vlan20                 10.0.0.126      YES manual up                    up
Vlan30                 10.0.0.190      YES manual up                    up
GigabitEthernet1/0/2   10.0.0.193      YES manual up                    up

SW2# show ip route
Gateway of last resort is 10.0.0.194 to network 0.0.0.0

S*    0.0.0.0/0 [1/0] via 10.0.0.194
      10.0.0.0/8 is variably subnetted, 8 subnets, 3 masks
C        10.0.0.0/26 is directly connected, Vlan10
L        10.0.0.62/32 is directly connected, Vlan10
C        10.0.0.64/26 is directly connected, Vlan20
L        10.0.0.126/32 is directly connected, Vlan20
C        10.0.0.128/26 is directly connected, Vlan30
L        10.0.0.190/32 is directly connected, Vlan30
C        10.0.0.192/30 is directly connected, GigabitEthernet1/0/2
L        10.0.0.193/32 is directly connected, GigabitEthernet1/0/2
```
（上面省略 `show ip interface brief` 的其他介面。）

**選用（驗證外網回程）**：R1 需要一條回程路由才能讓外網回應內網，例如 `R1(config)# ip route 10.0.0.0 255.255.255.0 10.0.0.193`（10.0.0.0/24 涵蓋所有內網子網，直連的 /30 因更長前綴仍優先）。本挑戰驗收只看內網互通與 SW2 的輸出。

**說明題答案（Vlan 40 down/down）**：任選兩個——VLAN 40 沒有在交換器上建立（SVI 不會自動建立 VLAN）；VLAN 40 沒有任何 up/up 的 access 埠，也沒有允許 VLAN 40 的 up/up trunk；VLAN 40 被 `shutdown`。

**常見錯誤與症狀**

| 錯誤 | 症狀 |
|---|---|
| 忘了 `ip routing` | `show ip route` 沒有路由（或不完整）；PC 跨 VLAN ping 不通 |
| 沒下 `no switchport` | 在 Gi1/0/2 輸入 `ip address` 時沒有 `address` 選項，出現 `% Invalid input detected` |
| SVI 沒 `no shutdown`（新建 SVI 的預設狀態因平台而異，實務上一律明確下 `no shutdown`） | `Vlan10  10.0.0.62 YES manual administratively down down` |
| 忘了預設路由 | 內網互通正常，但 ping 外網（例如 1.1.1.1）失敗 |
| 把預設路由的 next hop 寫成 `10.0.0.193`（自己的位址） | 路由無效，外網不通；next hop 必須是 R1 的 `10.0.0.194` |

**驗證封包路徑（Packet Tracer 模擬模式）**：PC1 ping PC3，封包 PC1 → SW1 → SW2（在 SW2 內由 Vlan10 SVI 路由到 Vlan30 SVI）→ SW1 → PC3，不經 R1。第一個 ping 逾時是 ARP。
<!-- /AI-ONLY -->

## 來源

- Cisco：Catalyst 6500 SVI autostate 說明（VLAN 須存在且 active、SVI 不可 administratively down、至少一個 L2 埠）— https://www.cisco.com/c/en/us/support/docs/switches/catalyst-6500-series-switches/41141-188.html
- Cisco：Configure Inter-VLAN Routing with Catalyst（`ip routing`、SVI）— https://www.cisco.com/c/en/us/support/docs/lan-switching/inter-vlan-routing/218429-configure-inter-vlan-routing-with-cataly.html （僅搜尋摘要）
- Cisco Community：3560 的 `ip routing`、`no switchport`；2960 不支援 `ip routing`（社群）— https://community.cisco.com/t5/routing/routed-ports/td-p/1389554
- 已移除：`default interface`（Packet Tracer 支援度無法查證）。
- 計算：IP 規劃以 `python3 -I` + `ipaddress` 驗算（/30 的 .193/.194 同網段、SVI 子網與 10.0.0.192/30 無重疊）。
- 未能查證：新建 SVI 的預設 shutdown 狀態；Packet Tracer 3560／3650 各版本對 `no switchport` 的支援；`show` 輸出為 IOS 15 風格示意。
