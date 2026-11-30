---
id: ch05-c01
type: cli-sim
xp: 30
topics: [vlan, access-port, show-vlan-brief, inter-vlan-routing]
---

# 挑戰 1：三個部門，三道看不見的牆

## 任務

住宅區 A 棟的工程部、人資部、業務部全擠在 VLAN 1。路由老大 Rooty 只丟下一句話：「天亮前，每個部門各自一個廣播域；而且我要 PC1 能 ping 到 PC3。」

你要做的事：

1. 在 SW1 把 Fa0/1–2 放進 VLAN 10（ENGINEERING）、Fa0/3–4 放進 VLAN 20（HR）、Fa0/5–6 放進 VLAN 30（SALES）。
2. 在 R1 設好三個 gateway 介面，讓 VLAN 之間可以互通（此版本每個 VLAN 各接一條線到 R1）。
3. 證明廣播不會跨 VLAN。

Rooty：「答案不給。你自己 `show` 出來給我看。」

## 拓樸

```
 PC1 10.0.0.1/26   ─ Fa0/1 ┐                     ┌─ Gi0/1 ── R1 Gi0/0   (VLAN10 gateway)
 PC2 10.0.0.2/26   ─ Fa0/2 ┘ VLAN10              │
 PC3 10.0.0.65/26  ─ Fa0/3 ┐                     │
 PC4 10.0.0.66/26  ─ Fa0/4 ┘ VLAN20     SW1 ─────┼─ Gi0/2 ── R1 Gi0/1   (VLAN20 gateway)
 PC5 10.0.0.129/26 ─ Fa0/5 ┐                     │
 PC6 10.0.0.130/26 ─ Fa0/6 ┘ VLAN30              └─ Gi0/3 ── R1 Gi0/2   (VLAN30 gateway)
```

初始狀態：SW1 所有埠都在 VLAN 1，尚未建立任何 VLAN；PC 的 IP 與 default gateway 已設好（gateway 為各子網最後一個可用位址）；R1 介面都是 `administratively down`。

## 驗收條件

- `show vlan brief` 在 SW1 顯示 VLAN 10 / 20 / 30 且名稱正確，Fa0/1–6 分別列在正確 VLAN；整張表共 **8 個** VLAN。
- 六個埠都是**明確**的 access 模式（`show interfaces fa0/1 switchport` 的 Administrative Mode 是 `static access`）。
- R1 `show ip interface brief` 三個 gateway 介面為 up/up，位址與遮罩正確。
- PC1 ping PC3、PC5 成功（第一個封包逾時是 ARP，屬正常）。
- 說明：PC1 `ping 10.0.0.63` 的廣播，哪些裝置會收到？

## 提示

**L1（方向）**：「VLAN 是以什麼為單位設定的？先決定模式，再決定 VLAN。」想想 R1 為什麼需要三隻腳。

**L2（具體）**：用 `interface range` 一次設兩個埠；每組要 `switchport mode access` 加 `switchport access vlan N`；改名字用 `vlan N` → `name ...`；R1 介面別忘了 `no shutdown`。

**L3（近乎答案）**：
```
SW1(config)# interface range fa0/1 - 2
SW1(config-if-range)# switchport mode access
SW1(config-if-range)# switchport access vlan 10
...（VLAN 20、30 照做，最後一步留給你：改名字與 R1 三個介面）
```

## AI-ONLY

<!-- AI-ONLY -->
**參考設定**

```
SW1(config)# interface range fastEthernet 0/1 - 2
SW1(config-if-range)# switchport mode access
SW1(config-if-range)# switchport access vlan 10
% Access VLAN does not exist. Creating vlan 10
SW1(config-if-range)# interface range fastEthernet 0/3 - 4
SW1(config-if-range)# switchport mode access
SW1(config-if-range)# switchport access vlan 20
% Access VLAN does not exist. Creating vlan 20
SW1(config-if-range)# interface range fastEthernet 0/5 - 6
SW1(config-if-range)# switchport mode access
SW1(config-if-range)# switchport access vlan 30
% Access VLAN does not exist. Creating vlan 30
SW1(config-if-range)# exit
SW1(config)# vlan 10
SW1(config-vlan)# name ENGINEERING
SW1(config-vlan)# vlan 20
SW1(config-vlan)# name HR
SW1(config-vlan)# vlan 30
SW1(config-vlan)# name SALES
SW1(config-vlan)# end

R1(config)# interface gigabitEthernet 0/0
R1(config-if)# ip address 10.0.0.62 255.255.255.192
R1(config-if)# no shutdown
R1(config-if)# interface gigabitEthernet 0/1
R1(config-if)# ip address 10.0.0.126 255.255.255.192
R1(config-if)# no shutdown
R1(config-if)# interface gigabitEthernet 0/2
R1(config-if)# ip address 10.0.0.190 255.255.255.192
R1(config-if)# no shutdown
```

（SW1 連 R1 的三個埠 Gi0/1、Gi0/2、Gi0/3 也要分別設成 access VLAN 10、20、30，否則 R1 的三隻腳不在對的 VLAN。）

```
SW1(config)# interface gigabitEthernet 0/1
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 10
SW1(config-if)# interface gigabitEthernet 0/2
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 20
SW1(config-if)# interface gigabitEthernet 0/3
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 30
```

**預期驗證輸出**

```
SW1# show vlan brief
VLAN Name                             Status    Ports
---- -------------------------------- --------- -------------------------------
1    default                          active
10   ENGINEERING                      active    Fa0/1, Fa0/2, Gi0/1
20   HR                               active    Fa0/3, Fa0/4, Gi0/2
30   SALES                            active    Fa0/5, Fa0/6, Gi0/3
1002 fddi-default                     act/unsup
1003 token-ring-default               act/unsup
1004 fddinet-default                  act/unsup
1005 trnet-default                    act/unsup
```
共 8 個 VLAN。

```
R1# show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0     10.0.0.62       YES manual up                    up
GigabitEthernet0/1     10.0.0.126      YES manual up                    up
GigabitEthernet0/2     10.0.0.190      YES manual up                    up
```

**廣播題答案**：只有 PC2 與 R1 的 Gi0/0（同 VLAN 10）。PC3–PC6 完全收不到，因為交換器只在同一個 VLAN 的埠之間洪水式轉發。

**常見錯誤與錯誤輸出**

| 錯誤 | 症狀 |
|---|---|
| 忘了 R1 `no shutdown` | `show ip interface brief` 該介面 `administratively down / down`；該 VLAN 的 PC ping gateway 失敗 |
| 連 R1 的交換器埠沒放進對應 VLAN | 該埠留在 VLAN 1；PC ping gateway 逾時，`show vlan brief` 的 VLAN 欄看不到 Gi0/x |
| 少打 `switchport mode access` | 仍可運作（會被動協商），但驗收「明確 access 模式」不過 |
| 把 R1 Gi0/1 的位址設成 `10.0.0.125` | PC 的 gateway（.126）ping 不到；ARP 逾時 |
| 以為建 3 個 VLAN 後只有 3 筆 | 正確是 8 筆（1 與 1002–1005 預設存在且不可刪） |

**故障注入（進階版）**：把 SW1 Fa0/4 改成 `switchport access vlan 30`。症狀：PC4（10.0.0.66）ping 不到 gateway 10.0.0.126，因為它被放進 VLAN 30 的廣播域，ARP 找不到 .126。診斷：`show vlan brief` 看 Fa0/4 在哪個 VLAN。
<!-- /AI-ONLY -->
