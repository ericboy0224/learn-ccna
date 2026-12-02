---
id: ch05-l06
title: Layer 3 交換器與 SVI：路由器住進交換器裡
days: [18]
videos: [OkPB028l2eE, MQcCr3QW1vE]
exam: [2.1, 1.13]
xp: 10
---

## 故事鉤子

ROAS 好用，但住宅區人口暴增，那根「棒子」被塞爆。Rooty 抬眼：「流量來回跑兩趟，同一條線。有沒有辦法讓交換器自己路由？」叮！Switchy 變魔術般拿出一台新機器：「這台是 **Layer 3 交換器**——交換器的身體，路由器的腦。」

## 比喻

Layer 2 交換器像**只會看房號（MAC）的大樓管理員**；Layer 3 交換器則是「管理員兼郵局分揀員」，會看地址（IP），能直接把 A 棟的信送到 B 棟，不必先跑去外面的郵局（外部路由器）。**SVI** 就像每棟大樓在管理員室裡設的「虛擬服務窗口」，一個 VLAN 一個窗口，沒有真實的實體孔，但 PC 把它當 gateway 用。

## 正式說明

- **Layer 3 switch** = **multilayer switch**（多層交換器）：能同時做**交換（L2）**與**路由（L3）**。可以設路由埠（routed port）、靜態路由、**SVI**，並做 inter-VLAN routing。
- **SVI（Switch Virtual Interface）**：以 `interface vlan <id>` 建立的**虛擬介面**，每個 VLAN 一個，設上 IP 後就是該 VLAN 的 gateway。
- **Routed port（路由埠）**：用 `no switchport` 把實體埠從 L2 變成 L3 介面，之後才能設 IP。常用來接外部路由器（點對點 /30 連線）。
- 三種 inter-VLAN routing 比較：

| 方法 | 做法 | 優點 | 缺點 |
|---|---|---|---|
| 每 VLAN 一線 | 路由器每埠一 VLAN | 簡單 | 吃光埠 |
| ROAS | 單條 trunk + 子介面 | 省埠 | 流量擠一條線，易壅塞 |
| L3 switch + SVI | 交換器內路由 | 快，適合大型網路 | 要 L3 交換器 |

### SVI 要變成 up/up 的條件

1. **VLAN 必須存在**於交換器（`show vlan brief` 看得到）。注意：**建立 SVI 不會自動建立 VLAN**（不像把 access 埠指派給不存在的 VLAN 會自動建）。
2. 該 VLAN 至少要有**一個 up/up 的 access 埠**，或**一個允許該 VLAN 且 up/up 的 trunk 埠**。
3. VLAN 本身不能被 `shutdown`（`vlan 30` → `shutdown`）。
4. SVI 自己要 `no shutdown`（SVI 預設是關閉的）。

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

SW2(config)# default interface gigabitEthernet 1/0/2
SW2(config)# ip routing
SW2(config)# interface gigabitEthernet 1/0/2
SW2(config-if)# no switchport
SW2(config-if)# ip address 10.0.0.193 255.255.255.252
SW2(config-if)# exit
SW2(config)# ip route 0.0.0.0 0.0.0.0 10.0.0.194
```

- **`ip routing` 一定不能漏**：沒有它，L3 交換器不會建立路由表，inter-VLAN routing 不會動。
- `no switchport` 後，`ip address` 才會出現。
- Lab 用的 Packet Tracer 交換器與前一個 Lab 的型號不同，Layer 3 交換器的 trunk 埠需要先下 `switchport trunk encapsulation dot1q`（影片實測有此差異）；`default interface` 在 Packet Tracer 可能要下兩次才清乾淨，這是模擬器行為。
- 在真正的 IOS（影片用 GNS3 示範）上，刪掉的子介面在 `show ip interface brief` 可能以 `deleted` 狀態殘留到重開機，是正常現象。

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
Gi1/0/3                         connected    10         a-full a-1000 10/100/1000BaseTX
```

`Vlan` 欄顯示 **`routed`** 就是路由埠；`trunk` 就是 trunk 埠。

測試：VLAN 10 的 PC ping VLAN 30 的 PC，封包在 SW2 內從 Vlan10 SVI 路由到 Vlan30 SVI，**不再繞去 R1**；ping 外網（例如 1.1.1.1）才會經預設路由走到 R1。（第一個 ping 常常逾時，是因為 PC 要先用 ARP 問 gateway 的 MAC。）

## 考試會怎麼考

1. **陷阱**：忘記 `ip routing` → L3 交換器不會路由；`show ip route` 空空如也。
2. **陷阱**：SVI 預設 shutdown；SVI 是 down/down 的原因（選兩個題）：VLAN 不存在、VLAN 裡沒有任何 up 的埠、VLAN 被 shutdown、SVI 沒 `no shutdown`。**不需要**在 SVI 上下 `switchport` 相關指令。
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

## 記憶口訣

**「ip routing 先開，no switchport 變路由，SVI 要 no shut，VLAN 要先建。」**

## Check-in

**Q1.** 你對 VLAN 225 建立 SVI、設好 IP、`no shutdown`，但 `show ip interface brief` 顯示 down/down。VLAN 225 是否存在是一個可能原因嗎？還有哪個「埠」條件？

**Q2.** 一台 L3 交換器上，你已設好三個 SVI，PC 也都指向它們，但 VLAN 之間完全不通；`show ip route` 完全沒有路由。最可能漏了什麼？

**Q3.** 你想把 Gi1/0/2 變成連外部路由器的 IP 介面，輸入 `ip address 10.0.0.193 255.255.255.252` 卻看到 `% Invalid input detected`（沒有 address 這個選項）。該先做什麼？

<!-- AI-ONLY -->
**Q1 答案**：是。VLAN 必須存在；而且該 VLAN 至少要有一個 up/up 的 access 埠或允許該 VLAN 的 up/up trunk 埠。
**Q2 答案**：`ip routing`（全域指令）。
**Q3 答案**：`no switchport`，把該介面從 L2 變成 L3 routed port，之後才能設 IP。
答錯補救：問「SVI 是誰的虛擬窗口？沒有這個 VLAN 哪來的窗口？」
<!-- /AI-ONLY -->
