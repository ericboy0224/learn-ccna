---
id: ch05-l05
title: Router-on-a-stick：一隻腳走三個 VLAN
days: [17, 18]
videos: [Jl9OOzNaBDU, iRkFE_lpYgc, OkPB028l2eE]
exam: [2.1, 2.2]
xp: 10
---

## 故事鉤子

不同 VLAN 不能直接互通（它們是不同的廣播網域，只有 Layer 3 設備能在中間轉送），得找路由器幫忙。Day 16 的做法是「一個 VLAN 拉一條線到路由器」。Rooty 瞄了一眼機房：「你現在有 30 個 VLAN？路由器有 30 個埠嗎？」叮！Switchy 小聲說：「所以我們要讓路由器學會『分身術』——一個實體介面，分成好幾個子介面。」

## 比喻

想像一個**櫃檯小姐只有一扇窗口**（一個實體介面），但她同時服務三棟大樓。每位來辦事的人（frame）胸前都貼著「我來自 10 號樓／20 號樓／30 號樓」（VLAN tag）。她看標籤就知道要用「10 號樓的身份」「20 號樓的身份」處理，辦完後再貼上目的地大樓的標籤送回去。這扇窗口就像插在交換器旁邊的一根「棒子」（stick），所以叫 **router-on-a-stick（ROAS，單臂路由）**。

（比喻在此為止：真實的 frame 標籤是 802.1Q header 裡的 VLAN ID 欄位，由交換器的 trunk 埠與路由器子介面加上與移除；而且路由器是依 IP 位址查路由表轉送，不是「看標籤換身份」。）

## 正式說明

- **Inter-VLAN routing（VLAN 間路由）**：讓不同 VLAN（不同 subnet）的主機互通，必須經過 Layer 3 設備。有三種做法：
  1. 每個 VLAN 一條實體線連路由器（Day 16 Lab；VLAN 一多就不夠埠）。
  2. **Router-on-a-stick**：單一實體線 + **子介面（subinterface）**。
  3. **Layer 3 switch + SVI**（下一課）。
- **交換器端**：把接路由器的那一埠設成**普通 trunk**，並 allowed 所有要路由的 VLAN。其他不用額外設定。
- **路由器端**：
  1. 實體介面 `no shutdown`（路由器實體介面預設是關的）。實體介面**不需要** IP。子介面本身不需要另外 `no shutdown`，它跟著實體介面。
  2. 每個 VLAN 一個子介面 `interface g0/0.10`。子介面編號**不一定要等於 VLAN ID**，但強烈建議一致，方便維護。
  3. `encapsulation dot1q 10`：告訴路由器「帶 VLAN 10 tag 的 frame 視為從這個子介面進來；從這個子介面送出的 frame 加上 VLAN 10 tag」。**必須在 `ip address` 之前設定**，否則 IOS 會拒絕（`% Configuring IP routing on a LAN subinterface is only allowed if that subinterface is already configured as part of an IEEE 802.10, IEEE 802.1Q, or ISL vlan.`）。
  4. 設定 IP（慣例是子網的最後一個或第一個可用位址，當作 PC 的 default gateway；選一套規則並全網一致）。

### 封包怎麼走（SW2 上 VLAN 10 的 PC 要找 VLAN 30 的 PC）

```
PC(V10) ─▶ SW2 ─[tag=10]─▶ R1 Gi0/0.10
                              │ 查路由表：目的在 .30 子網
                              ▼
PC(V30) ◀─ SW1 ◀─ SW2 ◀─[tag=30]─ R1 Gi0/0.30
```

同一條線，一來一回；這就是為什麼流量大時它會成為瓶頸。

### Native VLAN 在路由器上的兩種做法

最佳實踐是把 native VLAN 設成沒人用的 VLAN（本課範例用 1001，路由器不需要為它設任何東西）。但如果某個 VLAN 的流量真的要走 native（untagged），路由器上有兩種方法：

1. 子介面加 `native`：`encapsulation dot1q 10 native`
2. 不用子介面，直接把 IP 設在**實體介面**上（此時不需要 `encapsulation dot1q`）。

兩種都要確保交換器 trunk 的 native VLAN 也設成同一個 VLAN（例如 10），否則 untagged frame 會被放進錯的 VLAN。

## 指令與輸出

拓樸（延續上一課）：SW2 Gi0/2（trunk）── R1 Gi0/0。

```
SW2(config)# interface gigabitEthernet 0/2
SW2(config-if)# switchport mode trunk
SW2(config-if)# switchport trunk allowed vlan 10,20,30
SW2(config-if)# switchport trunk native vlan 1001

R1(config)# interface gigabitEthernet 0/0
R1(config-if)# no shutdown
R1(config-if)# interface gigabitEthernet 0/0.10
R1(config-subif)# encapsulation dot1Q 10
R1(config-subif)# ip address 10.0.0.62 255.255.255.192
R1(config-subif)# interface gigabitEthernet 0/0.20
R1(config-subif)# encapsulation dot1Q 20
R1(config-subif)# ip address 10.0.0.126 255.255.255.192
R1(config-subif)# interface gigabitEthernet 0/0.30
R1(config-subif)# encapsulation dot1Q 30
R1(config-subif)# ip address 10.0.0.190 255.255.255.192
R1(config-subif)# end
```

以下輸出為 IOS 15 風格（會自動產生 `L` local route）；Packet Tracer 版本不同，輸出可能略有差異。

驗證：

```
R1# show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0     unassigned      YES unset  up                    up
GigabitEthernet0/0.10  10.0.0.62       YES manual up                    up
GigabitEthernet0/0.20  10.0.0.126      YES manual up                    up
GigabitEthernet0/0.30  10.0.0.190      YES manual up                    up
GigabitEthernet0/1     unassigned      YES unset  administratively down down

R1# show ip route
...
      10.0.0.0/8 is variably subnetted, 6 subnets, 2 masks
C        10.0.0.0/26 is directly connected, GigabitEthernet0/0.10
L        10.0.0.62/32 is directly connected, GigabitEthernet0/0.10
C        10.0.0.64/26 is directly connected, GigabitEthernet0/0.20
L        10.0.0.126/32 is directly connected, GigabitEthernet0/0.20
C        10.0.0.128/26 is directly connected, GigabitEthernet0/0.30
L        10.0.0.190/32 is directly connected, GigabitEthernet0/0.30
```

若要讓 VLAN 10 走 native（交換器 trunk 也要 `native vlan 10`），子介面寫法：

```
R1(config)# interface gigabitEthernet 0/0.10
R1(config-subif)# encapsulation dot1Q 10 native
```

## 考試會怎麼考

1. ROAS 的核心：**交換器 trunk + 路由器子介面**，每個子介面 `encapsulation dot1q <VLAN-ID>` + IP。
2. **陷阱**：忘記對實體介面 `no shutdown`，所有子介面都會 down（`administratively down`）。
3. **陷阱**：`encapsulation dot1q` 後面的數字是 **VLAN ID**，不是子介面編號（雖然通常相同）；`.10` 子介面配 `dot1q 20` 也能動，但極易誤導。
4. 設定 native VLAN 在路由器的兩個合法方法（選兩個題）：`encapsulation dot1q <id> native`，或把 IP 設在實體介面。
5. 優缺點：省介面，但所有 VLAN 間流量擠同一條線，流量大會壅塞，大型網路改用 Layer 3 switch。
6. 子介面的 IP 通常是 PC 的 default gateway；PC 設錯 gateway 是常見排錯題。
7. 交換器端接路由器的埠要是 trunk；若設成 access，只有一個 VLAN 能通。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| router on a stick (ROAS) | 單臂路由 | Inter-VLAN routing that uses one physical router interface divided into subinterfaces. |
| subinterface | 子介面 | A logical interface created on a physical interface, for example G0/0.10. |
| `encapsulation dot1q <vlan-id>` | 指定子介面的 VLAN | Assigns a subinterface to a VLAN and tags its outgoing frames with that VLAN ID. |
| inter-VLAN routing | VLAN 間路由 | The process of forwarding traffic between VLANs at Layer 3. |
| default gateway | 預設閘道 | The router address that hosts use to reach other subnets. |
| `encapsulation dot1q <id> native` | 路由器上的原生 VLAN | Configures a subinterface to send and receive untagged frames for the native VLAN. |
| trunk | 主幹 | A link that carries traffic for multiple VLANs using 802.1Q tags. |
| native VLAN | 原生 VLAN | The VLAN whose frames are sent untagged on an 802.1Q trunk. |

## 記憶口訣

**「一根棒子三個身份：Trunk 在交換器，子介面在路由器，dot1q 對 VLAN。」**

## Check-in

**Q1.** A router's G0/0 connects to a switch trunk. Subinterface G0/0.20 is configured with `encapsulation dot1q 20` and an IP address, but `show ip interface brief` shows it as administratively down/down. What is the most likely cause?
A. The physical interface G0/0 has not been enabled with `no shutdown`
B. The subinterface needs its own `no shutdown` before `encapsulation`
C. The subinterface number must be 100 or higher
D. VLAN 20 must be created on the router

**Q2.** Subinterface `g0/0.50` is configured with `encapsulation dot1q 20`. Which VLAN's traffic does this subinterface process?
A. VLAN 50　B. VLAN 20　C. The native VLAN　D. None; the numbers must match

**Q3.** (Choose two.) Which two methods let a router-on-a-stick router handle the native VLAN (untagged) traffic?
A. `encapsulation dot1q 10 native` on a subinterface
B. Assign the IP address directly on the physical interface
C. `switchport trunk native vlan 10` on the router
D. `encapsulation isl 10` on a subinterface

<!-- AI-ONLY -->
**Q1 答案：A。** 中文大意：子介面已設好 dot1q 與 IP，卻是 administratively down，最可能原因？實體介面預設關閉，子介面跟著 down。B：子介面不需要自己的 `no shutdown`；C：子介面編號沒有此限制；D：VLAN 是在交換器建立，路由器不需要。
**Q2 答案：B。** 中文大意：子介面 .50 配 `dot1q 20` 處理哪個 VLAN？VLAN 20，子介面編號只是名字，`encapsulation dot1q` 後的數字才是 VLAN ID。
**Q3 答案：A、B。** 中文大意：選兩個能在路由器處理 native VLAN 的方法。C 是交換器指令，路由器沒有 `switchport`（獨立路由器介面）；D 是 ISL，與 native VLAN 無關。
答錯補救：用「櫃檯一扇窗口、三個身份」比喻，問玩家 tag 是誰加的。
<!-- /AI-ONLY -->

## 來源

- Cisco：Configure InterVLAN Routing（子介面 `encapsulation dot1Q`、`encapsulation dot1Q 1 native`、實體介面不設 IP）— https://www.cisco.com/c/en/us/support/docs/lan-switching/inter-vlan-routing/14976-50.html （僅取得搜尋摘要，未能開啟全文）
- Cisco Community：子介面須先設 encapsulation 才能設 IP 的錯誤訊息（社群）— https://community.cisco.com/t5/networking-documents/the-user-is-unable-to-assign-an-ip-address-to-a-layer-3-l3-sub/ta-p/3111647
- 考綱 2.1.c（InterVLAN connectivity）、2.2：CCNA 200-301 官方認證指南章節 — https://oreilly.com/library/view/ccna-200-301-official/9780135768464/ch08.xhtml
- 已移除：先前草稿中「untagged frame 比較小」的優點說法（無法查證）；考綱 1.13（實為 Describe switching concepts，與本課無關）。
- 計算：IP 規劃以 `python3 -I` + `ipaddress` 驗算（無重疊、gateway 為各子網最後一個可用位址）。
