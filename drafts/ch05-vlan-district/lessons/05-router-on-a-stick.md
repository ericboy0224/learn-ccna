---
id: ch05-l05
title: Router-on-a-stick：一隻腳走三個 VLAN
days: [17, 18]
videos: [Jl9OOzNaBDU, iRkFE_lpYgc, OkPB028l2eE]
exam: [2.1, 2.2, 1.13]
xp: 10
---

## 故事鉤子

不同 VLAN 不能直接互通，得找路由器幫忙。Day 16 的做法是「一個 VLAN 拉一條線到路由器」。Rooty 瞄了一眼機房：「你現在有 30 個 VLAN？路由器有 30 個埠嗎？」叮！Switchy 小聲說：「所以我們要讓路由器學會『分身術』——一個實體介面，分成好幾個子介面。」

## 比喻

想像一個**櫃檯小姐只有一扇窗口**（一個實體介面），但她同時服務三棟大樓。每位來辦事的人（frame）胸前都貼著「我來自 10 號樓／20 號樓／30 號樓」（VLAN tag）。她看標籤就知道要用「10 號樓的身份」「20 號樓的身份」處理，辦完後再貼上目的地大樓的標籤送回去。這扇窗口就像插在交換器旁邊的一根「棒子」（stick），所以叫 **router-on-a-stick（ROAS）**。

## 正式說明

- **Inter-VLAN routing（VLAN 間路由）** 有三種做法：
  1. 每個 VLAN 一條實體線連路由器（Day 16 Lab；VLAN 一多就不夠埠）。
  2. **Router-on-a-stick**：單一實體線 + **子介面（subinterface）**。
  3. **Layer 3 switch + SVI**（下一課）。
- **交換器端**：把接路由器的那一埠設成**普通 trunk**，並 allowed 所有要路由的 VLAN。其他不用額外設定。
- **路由器端**：
  1. 實體介面 `no shutdown`（路由器介面預設是關的）。實體介面**不需要** IP。
  2. 每個 VLAN 一個子介面 `interface g0/0.10`。子介面編號**不一定要等於 VLAN ID**，但強烈建議一致，方便維護。
  3. `encapsulation dot1q 10`：告訴路由器「帶 VLAN 10 tag 的 frame 視為從這個子介面進來；從這個子介面送出的 frame 加上 VLAN 10 tag」。
  4. 設定 IP（慣例是子網的最後一個或第一個可用位址，當作 PC 的 default gateway；選一套規則並全網一致）。

### 封包怎麼走（VLAN 10 的 PC 要找 VLAN 30 的 PC）

```
PC(V10) ─▶ SW2 ─[tag=10]─▶ R1 Gi0/0.10
                              │ 查路由表：目的在 .30 子網
                              ▼
PC(V30) ◀─ SW1 ◀─ SW2 ◀─[tag=30]─ R1 Gi0/0.30
```

同一條線，一來一回；這就是為什麼流量大時它會成為瓶頸。

### Native VLAN 在路由器上的兩種做法

最佳實踐是把 native VLAN 設成沒人用的 VLAN。但如果你想用（優點是 untagged frame 比較小），路由器上有兩種方法：

1. 子介面加 `native`：`encapsulation dot1q 10 native`
2. 不用子介面，直接把 IP 設在**實體介面**上（此時不需要 `encapsulation dot1q`）。

兩種都要確保交換器 trunk 的 native VLAN 也設成同一個 VLAN（例如 10）。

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

原生 VLAN 使用 native 子介面的寫法：

```
R1(config)# interface gigabitEthernet 0/0.10
R1(config-subif)# encapsulation dot1Q 10 native
```

## 考試會怎麼考

1. ROAS 的核心：**交換器 trunk + 路由器子介面**，每個子介面 `encapsulation dot1q <VLAN-ID>` + IP。
2. **陷阱**：忘記對實體介面 `no shutdown`，所有子介面都會 down。
3. **陷阱**：`encapsulation dot1q` 後面的數字是 **VLAN ID**，不是子介面編號（雖然通常相同）；`.10` 子介面配 `dot1q 20` 也能動，但極易誤導。
4. 設定 native VLAN 在路由器的兩個合法方法（選兩個題）：`encapsulation dot1q <id> native`，或把 IP 設在實體介面。
5. 優缺點：省介面，但所有 VLAN 間流量擠同一條線，流量大會壅塞，大型網路改用 Layer 3 switch。
6. 子介面的 IP 通常是 PC 的 default gateway；PC 設錯 gateway 是常見排錯題。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| router on a stick (ROAS) | 單臂路由 | Inter-VLAN routing that uses one physical router interface divided into subinterfaces. |
| subinterface | 子介面 | A logical interface created on a physical interface, for example G0/0.10. |
| `encapsulation dot1q <vlan-id>` | 指定子介面的 VLAN | Assigns a subinterface to a VLAN and tags its outgoing frames with that VLAN ID. |
| inter-VLAN routing | VLAN 間路由 | The process of forwarding traffic between VLANs at Layer 3. |
| default gateway | 預設閘道 | The router address that hosts use to reach other subnets. |
| `encapsulation dot1q <id> native` | 路由器上的原生 VLAN | Configures a subinterface to send and receive untagged frames for the native VLAN. |

## 記憶口訣

**「一根棒子三個身份：Trunk 在交換器，子介面在路由器，dot1q 對 VLAN。」**

## Check-in

**Q1.** 路由器 Gi0/0 連到交換器 trunk。你已設定好 `interface g0/0.20`、`encapsulation dot1q 20`、IP，但子介面 down/down。最可能少了什麼？

**Q2.** 你把 `interface g0/0.50` 設成 `encapsulation dot1q 20`。這個子介面處理哪個 VLAN 的流量？

**Q3.（選兩個）** 哪兩種方式可以在 ROAS 路由器上處理 native VLAN（untagged）流量？
A. `encapsulation dot1q 10 native`　B. 在實體介面直接設 IP　C. `switchport trunk native vlan 10`　D. `encapsulation isl 10`

<!-- AI-ONLY -->
**Q1 答案**：實體介面 Gi0/0 的 `no shutdown`（路由器介面預設關閉）；子介面會跟著實體介面 down。也可能是交換器端沒設 trunk。
**Q2 答案**：VLAN 20。子介面編號只是名字，`encapsulation dot1q` 的數字才是 VLAN ID。
**Q3 答案**：A、B。C 是交換器的指令，不是路由器；D 是 ISL，無關。
答錯補救：用「櫃檯一扇窗口、三個身份」比喻，問玩家 tag 是誰加的。
<!-- /AI-ONLY -->
