---
id: ch05-l06
title: Layer 3 交換器與 SVI：路由器住進交換器裡
days: [18]
videos: [OkPB028l2eE, MQcCr3QW1vE]
exam: [2.1]
xp: 10
---

## 故事鉤子

ROAS 好用，但住宅區人口暴增，那根「棒子」被塞爆。Rooty 抬眼：「流量來回跑兩趟，同一條線。有沒有辦法讓交換器自己路由？」叮！Switchy 變魔術般拿出一台新機器：「這台是 **Layer 3 交換器**——交換器的身體，路由器的腦。」

## 比喻

Layer 2 交換器像**只會看房號（MAC）的大樓管理員**；Layer 3 交換器則是「管理員兼郵局分揀員」，會看地址（IP），能直接把 A 棟的信送到 B 棟，不必先跑去外面的郵局（外部路由器）。**SVI** 就像每棟大樓在管理員室裡設的「虛擬服務窗口」，一個 VLAN 一個窗口，沒有真實的實體孔，但 PC 把它當 gateway 用。

（比喻在此為止：真實的 L3 交換器是用硬體在 IP 層轉送，並不是管理員「拆信看地址」；而且 SVI 要有對應的 VLAN 與活著的埠才會 up，窗口不是想開就開。）

## 正式說明

- **Layer 3 switch** = **multilayer switch**（多層交換器）：能同時做**交換（L2）**與**路由（L3）**。可以設路由埠（routed port）、靜態路由、**SVI**，並做 inter-VLAN routing。注意：Catalyst 2960（及 Packet Tracer 的 2960）是 Layer 2 交換器，不支援 `ip routing`；本課要用 3560／3650 這類 L3 型號。
- **SVI（Switch Virtual Interface）**：以 `interface vlan <id>` 建立的**虛擬介面**，每個 VLAN 一個，設上 IP 後就是該 VLAN 的 gateway。
- **Routed port（路由埠）**：用 `no switchport` 把實體埠從 L2 變成 L3 介面，之後才能設 IP。常用來接外部路由器（點對點 /30 連線）。
- 三種 inter-VLAN routing 比較：

| 方法 | 做法 | 優點 | 缺點 |
|---|---|---|---|
| 每 VLAN 一線 | 路由器每埠一 VLAN | 簡單 | 吃光埠 |
| ROAS | 單條 trunk + 子介面 | 省埠 | 流量擠一條線，易壅塞 |
| L3 switch + SVI | 交換器內路由 | 快，適合大型網路 | 要 L3 交換器 |

### SVI 要變成 up/up 的條件

Cisco 文件（Catalyst 6500 autostate 說明）列出的 SVI up 條件，整理成：

1. **VLAN 必須存在**且為 active（`show vlan brief` 看得到）。注意：**建立 SVI 不會自動建立 VLAN**（不像把 access 埠指派給不存在的 VLAN 會自動建）。
2. 該 VLAN 至少要有**一個 up 的 access 埠**，或**一個承載該 VLAN 且 up 的 trunk 埠**（這個行為稱為 autostate；官方條件還提到該埠需處於 spanning-tree forwarding 狀態，STP 之後章節才教，目前先記「埠要是活的」）。
3. VLAN 本身不能被 `shutdown`（`vlan 30` → `shutdown`）。
4. SVI 自己不能是 administratively down。實務上建立 SVI 後請一律明確下 `no shutdown`（新建 SVI 的預設狀態因平台與版本而異，以官方文件為準）。

### 拓樸（Day 18 Lab 版）

```
 PC1(V10) ─┐                                      SW2 的 SVI：
 PC2(V10) ─┤                                        Vlan10  10.0.0.62/26
 PC3(V30) ─┤ SW1 ═══ trunk ═══ SW2 (L3 switch)      Vlan20  10.0.0.126/26
 PC4(V30) ─┘ Gi0/1       Gi1/0/1  │                  Vlan30  10.0.0.190/26
                    PC5(V20)─────┤
                                 │ Gi1/0/2 (no switchport) 10.0.0.193/30
                                 │ Gi0/0                  10.0.0.194/30
                                R1 ──── (Internet)
```

PC 的 gateway 還是原來那三個位址（只是現在由 SW2 的 SVI 擁有）。SW2 與 R1 之間改成 **10.0.0.192/30** 的點對點三層連線（SW2 `.193`、R1 `.194`），SW2 設一條預設路由（default route）指向 R1。

## 指令與輸出

**Step 1：拆掉 ROAS，改成點對點三層連線**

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
```

（Gi1/0/2 原本若是 trunk，`no switchport` 後它就不再是 L2 埠，不再承載任何 VLAN。）

- **`ip routing` 一定不能漏**：沒有它，L3 交換器不會建立路由表，inter-VLAN routing 不會動。
- `no switchport` 後，`ip address` 才會出現。
- Lab 的 L3 交換器與前面 Lab 的 2960 型號不同：在同時支援 ISL 與 dot1q 的型號（如 Packet Tracer／真實的 3560）上，要先下 `switchport trunk encapsulation dot1q` 才能 `switchport mode trunk`；只支援 dot1q 的型號（2960、較新的 Catalyst）沒有這個指令。用 `switchport trunk ?` 確認你的型號。
- Packet Tracer 各版本對 L3 交換器指令（`ip routing`、`no switchport`）的支援略有不同；若指令不被接受，請先確認用的是 3560 或 3650 而非 2960，並以你的 Packet Tracer 版本為準。

**Step 2：建立 SVI**

```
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

**驗證**

```
SW2# show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
Vlan1                  unassigned      YES unset  administratively down down
Vlan10                 10.0.0.62       YES manual up                    up
Vlan20                 10.0.0.126      YES manual up                    up
Vlan30                 10.0.0.190      YES manual up                    up
Vlan40                 40.40.40.40     YES manual down                  down
GigabitEthernet1/0/1   unassigned      YES unset  up                    up
GigabitEthernet1/0/2   10.0.0.193      YES manual up                    up
```

`Vlan40` 是我們故意設了 SVI 但 **VLAN 40 沒建立** 的示範：down/down。

```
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

SW2# show interfaces status
Port         Name               Status       Vlan       Duplex  Speed Type
Gi1/0/1                         connected    trunk      a-full a-1000 10/100/1000BaseTX
Gi1/0/2                         connected    routed     a-full a-1000 10/100/1000BaseTX
Gi1/0/3                         connected    20         a-full a-1000 10/100/1000BaseTX
```

`Vlan` 欄顯示 **`routed`** 就是路由埠；`trunk` 就是 trunk 埠。

測試：VLAN 10 的 PC ping VLAN 30 的 PC，封包在 SW2 內從 Vlan10 SVI 路由到 Vlan30 SVI，**不再繞去 R1**；ping 外網（例如 1.1.1.1）才會經預設路由走到 R1。（第一個 ping 常常逾時，是因為 PC 要先用 ARP（Address Resolution Protocol）問 gateway 的 MAC。）

另外，要讓外網的回程封包找得到這三個 VLAN，R1 也需要一條指回 SW2 的靜態路由（例如 `ip route 10.0.0.0 255.255.255.0 10.0.0.193`，本拓樸中 10.0.0.0/24 涵蓋所有內網子網，而更長前綴的 `10.0.0.192/30` 直連路由仍優先）。這條不影響內網 VLAN 間互通。

## 考試會怎麼考

1. **陷阱**：忘記 `ip routing` → L3 交換器不會路由；`show ip route` 空空如也。
2. **陷阱**：SVI 是 down 的原因（選兩個題）：VLAN 不存在、VLAN 裡沒有任何 up 的埠、VLAN 被 `shutdown`、SVI 被 administratively down（沒 `no shutdown`）。**不需要**在 SVI 上下 `switchport` 相關指令。
3. 把實體埠變 L3 用 **`no switchport`**（不是 `ip routing`，不是 `switchport mode route`）。
4. 建 SVI **不會**自動建 VLAN。
5. 大型網路偏好 L3 switch 而非 ROAS，因為流量不必兩趟走同一條線。
6. `show interfaces status` 的 Vlan 欄看到 `routed` = 路由埠。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| Layer 3 switch (multilayer switch) | 三層交換器 | A switch that can perform both Layer 2 switching and Layer 3 routing. |
| SVI (Switch Virtual Interface) | 交換器虛擬介面 | A virtual interface created with `interface vlan <id>` that serves as the gateway of that VLAN. |
| routed port | 路由埠 | A physical switch port converted to a Layer 3 interface with `no switchport`. |
| `ip routing` | 啟用 IP 路由 | Enables Layer 3 routing on a multilayer switch. |
| up/up | 實體層與資料鏈結層皆 up | The line status and the line protocol status are both up. |
| autostate | SVI 自動狀態連動 | A behavior that brings an SVI up only when at least one Layer 2 port in its VLAN is up. |
| `no switchport` | 取消交換埠 | Converts a Layer 2 switch port into a Layer 3 routed interface. |

## 記憶口訣

**「ip routing 先開，no switchport 變路由，SVI 要 no shut，VLAN 要先建。」**

## Check-in

**Q1.** An SVI for VLAN 225 is configured with an IP address and `no shutdown`, but `show ip interface brief` shows it as down/down. Which condition could cause this? (Choose two.)
A. VLAN 225 has not been created on the switch
B. No up port in VLAN 225 (no active access port and no up trunk carrying VLAN 225)
C. The SVI needs `switchport mode access`
D. The SVI needs `ip routing` entered under the interface

**Q2.** A multilayer switch has three SVIs configured and the PCs use them as gateways, but PCs in different VLANs cannot communicate and `show ip route` shows no routes. What is the most likely missing command?
A. `ip routing`　B. `no switchport`　C. `ip default-gateway`　D. `switchport mode trunk`

**Q3.** An engineer enters `ip address 10.0.0.193 255.255.255.252` on Gi1/0/2 of a multilayer switch and gets `% Invalid input detected`. What must be configured first to use this port as a connection to an external router?
A. `no switchport`　B. `interface vlan 1`　C. `ip routing`　D. `switchport mode access`

<!-- AI-ONLY -->
**Q1 答案：A、B。** 中文大意：已設 IP 且 `no shutdown` 的 VLAN 225 SVI 是 down/down，可能原因（選兩個）？VLAN 沒建立，或該 VLAN 沒有任何 up 的埠（autostate）。C：SVI 不是交換埠，沒有 `switchport`；D：`ip routing` 是全域指令，不是介面指令，且與 SVI up/down 無關。
**Q2 答案：A。** 中文大意：三個 SVI 都設好，VLAN 間不通且沒有路由，缺什麼？全域指令 `ip routing`。B 是把實體埠改成 L3；C 是 L2 交換器用的管理 gateway；D 與路由無關。
**Q3 答案：A。** 中文大意：在 L3 交換器的實體埠設 IP 出現 Invalid input，要先做什麼？`no switchport` 把它變成 routed port。C 影響全交換器的路由功能，但不會讓 L2 埠出現 `ip address`。
答錯補救：問「SVI 是誰的虛擬窗口？沒有這個 VLAN 哪來的窗口？」
<!-- /AI-ONLY -->

## 來源

- Cisco：Catalyst 6500 SVI／VLAN interface autostate 說明（VLAN 須存在且 active、VLAN interface 不可 administratively down、至少一個 L2 埠）— https://www.cisco.com/c/en/us/support/docs/switches/catalyst-6500-series-switches/41141-188.html
- PacketLife：SVI autostate — https://packetlife.net/blog/2009/nov/9/svi-autostate/ （第三方）
- Cisco：Configure Inter-VLAN Routing with Catalyst（`ip routing`、SVI）— https://www.cisco.com/c/en/us/support/docs/lan-switching/inter-vlan-routing/218429-configure-inter-vlan-routing-with-cataly.html （僅取得搜尋摘要）
- Cisco Community：3560 的 `ip routing`／`no switchport`、2960 不支援 `ip routing`（社群）— https://community.cisco.com/t5/routing/routed-ports/td-p/1389554
- 考綱 2.1.c（InterVLAN connectivity）：CCNA 200-301 官方認證指南章節 — https://oreilly.com/library/view/ccna-200-301-official/9780135768464/ch08.xhtml
- 已移除：`default interface` 在 Packet Tracer 的行為、刪除子介面後殘留 `deleted` 狀態（無法查證）；考綱 1.13（與本課無關）。
- 未能查證：新建 SVI 預設是否 administratively down（只有二手來源，故正文以「請明確下 no shutdown」處理）；各 Packet Tracer 版本的指令支援；`show` 輸出為 IOS 15 風格示意。
- 計算：IP 規劃以 `python3 -I` + `ipaddress` 驗算。
