---
id: ch05-l04
title: 設定 trunk：allowed VLAN、native VLAN 與 show interfaces trunk
days: [17]
videos: [Jl9OOzNaBDU, iRkFE_lpYgc]
exam: [2.1, 2.2]
xp: 10
---

## 故事鉤子

你已經知道 trunk 是什麼了，Rooty 把拓樸圖丟到桌上：「SW1 在樓上、SW2 在樓下，下面接路由器。把 trunk 設起來，而且——只准該走的 VLAN 走。」叮！Switchy 戳了戳你：「小心喔，指令都對了，還是有一個 VLAN 會『隱形』。」

## 比喻

trunk 像**社區大門的訪客名單**。`allowed vlan` 就是保全手上那張名單：沒在名單上的 VLAN，進不了這條路。但還有一個陷阱：名單上寫了 VLAN 30，但**這棟樓根本沒有 30 號住戶登記（VLAN 沒建立）**，保全一樣不會放行。

## 正式說明

本課使用的拓樸（Day 17 Lab）：

```
 PC1(V10) Fa0/1 ─┐                                  ┌─ Fa0/1  PC5(V20)
 PC2(V10) Fa0/2 ─┤                                  ├─ Fa0/2  PC6(V10)
 PC3(V30) Fa0/3 ─┤ SW1 Gi0/1 ══trunk══ Gi0/1 SW2    ┴─ Fa0/3  PC7(V10)
 PC4(V30) Fa0/4 ─┘                         Gi0/2
                                              ║ trunk (router-on-a-stick)
                                           Gi0/0
                                              R1
```

- SW1 只有 VLAN 10 與 30 的主機 → SW1–SW2 的 trunk 只需要允許 10、30。
- SW2 有 VLAN 10 與 20 的主機，加上要連路由器 → SW2–R1 的 trunk 要允許 10、20、30。
- VLAN 20 不必過 SW1：VLAN 20 的主機要找 VLAN 10/30 的主機，是**先送路由器，再由路由器以 VLAN 10 或 30 的身份送回 SW2**，再走 trunk 到 SW1。

**trunk 設定的步驟**

1. （只有同時支援 ISL 與 dot1q 的舊款交換器才需要）先 `switchport trunk encapsulation dot1q`。
   若省略，直接下 `switchport mode trunk` 會被拒絕：
   `Command rejected: An interface whose trunk encapsulation is "Auto" can not be configured to "trunk" mode.`
   新款只支援 dot1q 的交換器沒有這個子指令，直接跳下一步。
2. `switchport mode trunk`
3. `switchport trunk allowed vlan ...`（限制允許的 VLAN，安全＋效能）
4. `switchport trunk native vlan ...`（改成未使用的 VLAN，兩端一致）
5. 確認所有需要的 VLAN **都在這台交換器上建立**。

**`switchport trunk allowed vlan` 的選項**

| 指令 | 效果 |
|---|---|
| `... allowed vlan 10,30` | **取代**整份清單，變成只有 10、30 |
| `... allowed vlan add 20` | 在**現有清單**後面加上 20 |
| `... allowed vlan remove 20` | 從現有清單移除 20 |
| `... allowed vlan all` | 全部允許（1–4094），也是**預設值** |
| `... allowed vlan except 1-5,10` | 除了這些，其他全部允許 |
| `... allowed vlan none` | 一個都不允許 |

**陷阱預警**：沒有 `add` 的 `allowed vlan 20` 是「**取代**」，會把原本的 10、30 洗掉！

## 指令與輸出

SW1：

```
SW1(config)# interface gigabitEthernet 0/1
SW1(config-if)# switchport mode trunk
SW1(config-if)# switchport trunk allowed vlan 10,30
SW1(config-if)# switchport trunk native vlan 1001
```

SW2（先 trunk 到 SW1，再 trunk 到路由器）：

```
SW2(config)# interface gigabitEthernet 0/1
SW2(config-if)# switchport mode trunk
SW2(config-if)# switchport trunk allowed vlan 10,30
SW2(config-if)# switchport trunk native vlan 1001
SW2(config-if)# interface gigabitEthernet 0/2
SW2(config-if)# switchport mode trunk
SW2(config-if)# switchport trunk allowed vlan 10,20,30
SW2(config-if)# switchport trunk native vlan 1001
```

注意：SW2 上只自動建立了 VLAN 10 與 20（因為有 access 埠用到）。VLAN 30 還不存在：

```
SW2# show interfaces trunk

Port        Mode             Encapsulation  Status        Native vlan
Gi0/1       on               802.1q         trunking      1001
Gi0/2       on               802.1q         trunking      1001

Port        Vlans allowed on trunk
Gi0/1       10,30
Gi0/2       10,20,30

Port        Vlans allowed and active in management domain
Gi0/1       10
Gi0/2       10,20

Port        Vlans in spanning tree forwarding state and not pruned
Gi0/1       10
Gi0/2       10,20
```

`allowed` 有 30，但 `allowed and active` 沒有 30 —— **VLAN 30 的流量到了 SW2 就會被卡住**。補建 VLAN：

```
SW2(config)# vlan 30
SW2(config-vlan)# exit
SW2# show interfaces trunk | begin active
Port        Vlans allowed and active in management domain
Gi0/1       10,30
Gi0/2       10,20,30
```

### 看 trunk 的各欄位

- `Mode on`：手動設成 trunk（下一個 lesson 的 DTP 會看到 `desirable`、`auto` 等）。
- `Encapsulation 802.1q`、`Status trunking`、`Native vlan`。
- Lab 用的是 Packet Tracer 的交換器，它只支援 dot1q，輸入 `switchport trunk ?` 看不到 `encapsulation` 選項，所以可以直接 `switchport mode trunk`。
- 第二段 `Vlans allowed on trunk`：你**設定允許**的清單。
- 第三段 `allowed and active in management domain`：**允許** AND **本機已建立** 的 VLAN。
- 第四段 spanning tree forwarding 與未被 prune 的 VLAN（STP 之後章節再教）。

另外：**trunk 埠不會出現在 `show vlan brief`**，要用 `show interfaces trunk` 確認。

還想看單一埠細節：

```
SW1# show interfaces gigabitEthernet 0/1 switchport
Name: Gi0/1
Switchport: Enabled
Administrative Mode: trunk
Operational Mode: trunk
Administrative Trunking Encapsulation: dot1q
Operational Trunking Encapsulation: dot1q
Negotiation of Trunking: Off
Access Mode VLAN: 1 (default)
Trunking Native Mode VLAN: 1001
Trunking VLANs Enabled: 10,30
...
```

## 考試會怎麼考

1. **陷阱**：`allowed vlan 20`（沒有 add）會**取代**清單；要加要用 `add`。
2. 預設允許所有 VLAN；把清單改回預設用 `switchport trunk allowed vlan all`（不是 `default`，也不是列出 1,1002-1005）。
3. **陷阱**：trunk 上允許了 VLAN 10，但本機沒建立 VLAN 10 → 不會出現在 `allowed and active`，流量不通。
4. native VLAN 兩端不一致、或 allowed list 兩端不一致，是最常見的 trunk 排錯情境。
5. `show vlan brief` 不顯示 trunk 埠；用 `show interfaces trunk` 或 `show interfaces <int> switchport`。
6. native VLAN 是**逐埠**設定；兩端相連的 trunk 要一致。

## Exam Keywords

| English term | 中文 | 一句英文定義 |
|---|---|---|
| `switchport mode trunk` | 手動設為主幹模式 | Manually configures the interface as a trunk. |
| `switchport trunk allowed vlan` | 允許 VLAN 清單 | Specifies the VLANs that may be carried on the trunk (default: all VLANs). |
| `switchport trunk native vlan` | 設定原生 VLAN | Changes the VLAN whose frames are sent untagged on the trunk. |
| allowed and active | 允許且已建立 | A VLAN that is both permitted on the trunk and created on the local switch. |
| `show interfaces trunk` | 顯示主幹資訊 | Displays trunk ports, native VLAN, and allowed VLANs. |

## 記憶口訣

**「五步驟：封裝（有的才要）、mode、allowed、native、別忘了建 VLAN。」** 以及 **`add` 是加，`allowed vlan 數字` 是換。**

## Check-in

**Q1.** 某 trunk 現在允許 `10,30`。你輸入 `switchport trunk allowed vlan 20`。現在允許哪些 VLAN？

**Q2.** 下列輸出中，哪個 VLAN 的流量會被這台交換器卡住？為什麼？
```
Port        Vlans allowed on trunk
Gi0/1       10,20,30
Port        Vlans allowed and active in management domain
Gi0/1       10,20
```

**Q3.** 在一台舊款（同時支援 ISL 與 dot1q）的 Cisco 交換器上，輸入 `switchport mode trunk` 被拒絕，該先下什麼指令？

<!-- AI-ONLY -->
**Q1 答案**：只有 VLAN 20（取代而非追加）。要保留要用 `switchport trunk allowed vlan add 20`。
**Q2 答案**：VLAN 30。雖然 allowed 清單有 30，但這台交換器上沒建立 VLAN 30，所以不在 allowed and active 清單，流量不會被轉發。解法：`vlan 30`。
**Q3 答案**：`switchport trunk encapsulation dot1q`（再下 `switchport mode trunk`）。
答錯補救：請玩家重述「allowed 與 active 差在哪」，用保全名單比喻。
<!-- /AI-ONLY -->
