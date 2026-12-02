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

*Task: On SW1, assign Fa0/1-2 to VLAN 10 (ENGINEERING), Fa0/3-4 to VLAN 20 (HR) and Fa0/5-6 to VLAN 30 (SALES) as explicit access ports; connect each VLAN to its own R1 gateway interface so that PC1 can ping PC3 and PC5; then explain which devices receive a broadcast sent by PC1.*

## 拓樸

設備（Packet Tracer）：SW1 = 2960-24TT Switch（Fa0/1–24、Gi0/1–2）、R1 = 2911 Router（Gi0/0、Gi0/1、Gi0/2）、PC1–PC6。線材：PC↔SW1 與 SW1↔R1 都用直通線（Copper Straight-Through）。

```
 PC1 10.0.0.1/26   ─ Fa0/1 ┐                     ┌─ Fa0/7 ── R1 Gi0/0   (VLAN10 gateway)
 PC2 10.0.0.2/26   ─ Fa0/2 ┘ VLAN10              │
 PC3 10.0.0.65/26  ─ Fa0/3 ┐                     │
 PC4 10.0.0.66/26  ─ Fa0/4 ┘ VLAN20     SW1 ─────┼─ Fa0/8 ── R1 Gi0/1   (VLAN20 gateway)
 PC5 10.0.0.129/26 ─ Fa0/5 ┐                     │
 PC6 10.0.0.130/26 ─ Fa0/6 ┘ VLAN30              └─ Fa0/9 ── R1 Gi0/2   (VLAN30 gateway)
```

| 裝置 | 介面 | IP / mask | Default gateway |
|---|---|---|---|
| PC1 / PC2 | NIC | 10.0.0.1 / 10.0.0.2 ，255.255.255.192 | 10.0.0.62 |
| PC3 / PC4 | NIC | 10.0.0.65 / 10.0.0.66 ，255.255.255.192 | 10.0.0.126 |
| PC5 / PC6 | NIC | 10.0.0.129 / 10.0.0.130 ，255.255.255.192 | 10.0.0.190 |
| R1 | Gi0/0 / Gi0/1 / Gi0/2 | 10.0.0.62 / 10.0.0.126 / 10.0.0.190 ，255.255.255.192 | — |

（位址已用 `python3 -I` 驗算：三個 /26 網段分別為 10.0.0.0、10.0.0.64、10.0.0.128，閘道皆為各網段最後一個可用位址，broadcast 為 .63、.127、.191。）

初始狀態：SW1 所有埠都在 VLAN 1，尚未建立任何 VLAN；PC 的 IP 與 default gateway 已設好；R1 介面尚未設定位址，且處於 `administratively down`。

## 驗收條件

- `show vlan brief` on SW1 lists VLAN 10 / 20 / 30 with the names ENGINEERING / HR / SALES; Fa0/1-2, Fa0/3-4, Fa0/5-6 appear under the correct VLAN; the table shows **8** VLANs in total.
- All six PC ports (Fa0/1-6) are configured as explicit access ports (`show interfaces fa0/1 switchport` shows `Administrative Mode: static access`).
- The three SW1 ports that connect to R1 (Fa0/7, Fa0/8, Fa0/9) are in VLAN 10, 20 and 30 respectively.
- `show ip interface brief` on R1 shows the three gateway interfaces `up` / `up` with the correct IP addresses (10.0.0.62, 10.0.0.126, 10.0.0.190; mask /26).
- PC1 can `ping` PC3 and PC5 (the first packet may time out because of ARP; that is normal).
- Explain: PC1 sends `ping 10.0.0.63`. Which devices receive the broadcast frame, and why?

## 提示

**L1（方向）**：「VLAN 是以什麼為單位設定的？先決定 port mode，再決定 VLAN。」想想 R1 為什麼需要三隻腳，以及連 R1 的那三個 switch 埠屬於哪個 VLAN。

**L2（具體）**：用 `interface range` 一次設兩個埠；每組要 `switchport mode access` 加 `switchport access vlan N`；改名字用 `vlan N` → `name ...`；Fa0/7–9 也要 access + 對應 VLAN；R1 介面別忘了 `ip address` 與 `no shutdown`。

**L3（近乎答案）**：
```
SW1(config)# interface range fa0/1 - 2
SW1(config-if-range)# switchport mode access
SW1(config-if-range)# switchport access vlan 10
...（VLAN 20、30 照做，最後留給你：Fa0/7–9、改名字與 R1 三個介面）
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

（SW1 連 R1 的三個埠 Fa0/7、Fa0/8、Fa0/9 也要分別設成 access VLAN 10、20、30，否則 R1 的三隻腳不在對的 VLAN。以上指令在 Packet Tracer 2960／2911 皆可使用；若你的 PT 版本的 `vlan` 子模式或 `name` 有差異，以實機提示為準。）

```
SW1(config)# interface fastEthernet 0/7
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 10
SW1(config-if)# interface fastEthernet 0/8
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 20
SW1(config-if)# interface fastEthernet 0/9
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 30
```

**預期驗證輸出**

```
SW1# show vlan brief
VLAN Name                             Status    Ports
---- -------------------------------- --------- -------------------------------
1    default                          active    Fa0/10, Fa0/11, Fa0/12, Fa0/13
                                                Fa0/14, Fa0/15, Fa0/16, Fa0/17
                                                Fa0/18, Fa0/19, Fa0/20, Fa0/21
                                                Fa0/22, Fa0/23, Fa0/24, Gi0/1
                                                Gi0/2
10   ENGINEERING                      active    Fa0/1, Fa0/2, Fa0/7
20   HR                               active    Fa0/3, Fa0/4, Fa0/8
30   SALES                            active    Fa0/5, Fa0/6, Fa0/9
1002 fddi-default                     act/unsup
1003 token-ring-default               act/unsup
1004 fddinet-default                  act/unsup
1005 trnet-default                    act/unsup
```
共 8 個 VLAN（輸出排版以實際 IOS／PT 版本為準，重點是各埠在哪個 VLAN）。

```
R1# show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0     10.0.0.62       YES manual up                    up
GigabitEthernet0/1     10.0.0.126      YES manual up                    up
GigabitEthernet0/2     10.0.0.190      YES manual up                    up
```
（`up/up` 需要 SW1 對應的埠已啟用且接上線；PT 的 Router 介面在線路剛接上時可能要等幾秒才變綠。）

**廣播題答案**：PC1 的 broadcast frame 只會被交換器轉發到 VLAN 10 的其他埠，也就是 PC2 與接 R1 Gi0/0 的 Fa0/7。PC3–PC6 收不到，因為交換器只在同一個 VLAN 的埠之間洪水式轉發。（可在 PT Simulation 模式觀察封包動畫驗證；不必斷言 R1 或 PC2 是否回應，那取決於各自的設定。）

**常見錯誤與錯誤輸出**

| 錯誤 | 症狀 |
|---|---|
| 忘了 R1 `no shutdown` | `show ip interface brief` 該介面 Status 為 `administratively down`、Protocol 為 `down`；該 VLAN 的 PC ping gateway 失敗 |
| 連 R1 的交換器埠沒放進對應 VLAN | 該埠留在 VLAN 1（`show vlan brief` 的 VLAN 1 列仍有 Fa0/7 等）；PC ping gateway 逾時 |
| 少打 `switchport mode access` | 通常仍可運作（`switchport access vlan` 會讓埠成為 access），但 `show interfaces fa0/1 switchport` 的 Administrative Mode 不是 `static access`，驗收「明確 access 模式」不過 |
| 把 R1 Gi0/1 的位址設成 `10.0.0.125` | PC 的 gateway（.126）ping 不到；ARP 逾時 |
| 以為建 3 個 VLAN 後只有 3 筆 | 正確是 8 筆（1 與 1002–1005 預設存在且不可刪） |

**故障注入（進階版）**：把 SW1 Fa0/4 改成 `switchport access vlan 30`。症狀：PC4（10.0.0.66）ping 不到 gateway 10.0.0.126，因為它被放進 VLAN 30 的廣播域，ARP 找不到 .126。診斷：`show vlan brief` 看 Fa0/4 在哪個 VLAN。
<!-- /AI-ONLY -->

## 來源

- `switchport access vlan` 自動建立 VLAN、`show vlan brief` 預設 VLAN 與 1002–1005 的輸出：見 ch05 lesson 02 的來源（Cisco 設定指南與 Cisco Press 文章，部分細節為通則、以官方文件為準）。
- 位址與網段：以 `python3 -I` + `ipaddress` 驗算。
- Packet Tracer 對 2960／2911 的指令支援：未能在官方文件逐條查證；本挑戰只使用 `interface range`、`switchport mode access`、`switchport access vlan`、`vlan`／`name`、`ip address`、`no shutdown`、`show vlan brief`、`show ip interface brief`、`show interfaces ... switchport`，這些為 PT 常見指令，請以實際版本為準。
