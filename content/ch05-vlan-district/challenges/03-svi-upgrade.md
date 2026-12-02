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

## 拓樸

```
 PC1(V10) ─┐                                       SW2 (Layer 3 switch)
 PC2(V10) ─┤ SW1 ══ trunk ══ Gi1/0/1  SW2 ── Gi1/0/2 ── Gi0/0 ── R1 ── (Internet)
 PC3(V30) ─┘                  PC5(V20) ─ Gi1/0/3      10.0.0.193/30  10.0.0.194/30
```

初始狀態：SW1–SW2 已是 trunk，VLAN 10/20/30 已在兩台交換器存在；R1 目前用 `Gi0/0.10/.20/.30` 子介面；SW2 的 Gi1/0/2 目前是 trunk（上一個 Lab 留下的設定）。

## 驗收條件

- SW2 `show ip interface brief`：Vlan10/20/30 皆 up/up，Gi1/0/2 為 `10.0.0.193`。
- SW2 `show ip route`：有預設路由（`S*`），並有三個 SVI 子網的 `C` 與 `L` 路由。
- SW2 `show interfaces status`：Gi1/0/2 的 Vlan 欄顯示 `routed`。
- 回答：如果 Vlan 40 的 SVI 設好 IP 也 `no shutdown`，卻是 down/down，列出兩個可能原因。

## 提示

**L1（方向）**：交換器想變路由器，要先開一個全域功能；實體埠想有 IP，要先改變它的「層級」。

**L2（具體）**：兩個關鍵指令是 `ip routing` 與 `no switchport`。Gi1/0/2 原本有 trunk 設定，可用 `default interface` 清掉。SVI 預設是關的。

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

SW2(config)# default interface gigabitEthernet 1/0/2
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

**說明題答案（Vlan 40 down/down）**：任選兩個——VLAN 40 沒有在交換器上建立（SVI 不會自動建立 VLAN）；VLAN 40 沒有任何 up/up 的 access 埠，也沒有允許 VLAN 40 的 up/up trunk；VLAN 40 被 `shutdown`。

**常見錯誤與症狀**

| 錯誤 | 症狀 |
|---|---|
| 忘了 `ip routing` | `show ip route` 沒有路由（或不完整）；PC 跨 VLAN ping 不通 |
| 沒下 `no switchport` | 在 Gi1/0/2 輸入 `ip address` 時沒有 `address` 選項，出現 `% Invalid input detected` |
| SVI 沒 `no shutdown` | `Vlan10  10.0.0.62 YES manual administratively down down` |
| 忘了預設路由 | 內網互通正常，但 ping 外網（例如 1.1.1.1）失敗 |
| 把預設路由的 next hop 寫成 `10.0.0.193`（自己的位址） | 路由無效，外網不通；next hop 必須是 R1 的 `10.0.0.194` |

**驗證封包路徑（Packet Tracer 模擬模式）**：PC1 ping PC3，封包 PC1 → SW1 → SW2（在 SW2 內由 Vlan10 SVI 路由到 Vlan30 SVI）→ SW1 → PC3，不經 R1。第一個 ping 逾時是 ARP。
<!-- /AI-ONLY -->
