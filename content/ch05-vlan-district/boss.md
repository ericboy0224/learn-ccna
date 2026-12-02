---
id: ch05-boss
title: Boss 戰：住宅區大停電
xp: 150
pass: 全部 4 關通過
---

# ★ Boss 戰：住宅區大停電 ★

> 橫幅：`╔═ 第 5 章 · VLAN 住宅區 · 最終試煉 ═╗`

週一早上，封包城住宅區全面斷線。Rooty 把一疊 show 輸出丟到你桌上，臉色比平常更冷：「Hex 昨晚動過這一區的設定。三個部門各自被關在自己的牆裡，但現在連牆本身都歪了。」小交縮在你的口袋裡：「叮……他說，從『誰接著誰』開始查，一關一關修，一關都不准跳。」
Rooty：「每一關都有驗算。答案不對我會直接退回。」

**題目與選項為英文（模擬考試）；你的解說可以用中文或英文。**

## 總拓樸

設備：SW1、SW2 為 Catalyst 2960-24（Fa0/1–24、Gi0/1–2）；R1 為 2911 Router；R2 為隔壁機房的路由器。（第 4 關會討論把 SW2 換成 Layer 3 交換器的做法，那時才用到 `Gi1/0/x` 的埠名。）

```
 Eng  PC1 .1   ─ Fa0/1 ┐                                   ┌─ Fa0/1  Eng  PC3 .3
 Eng  PC2 .2   ─ Fa0/2 ┤                                   ├─ Fa0/2  Eng  PC4 .4
 HR   PC5 .65  ─ Fa0/3 ┤ SW1 Gi0/1 ═══ trunk ═══ Gi0/1 SW2 ├─ Fa0/3  HR   PC7 .67
 HR   PC6 .66  ─ Fa0/4 ┤                               Gi0/2├─ Fa0/4  HR   PC8 .68
 Sales PC9 .129 ─ Fa0/5 ┤                                   ║ trunk
 Sales PC10 .130─ Fa0/6 ┘                                Gi0/0
                                                             R1 Gi0/1 ──── Gi0/0 R2
                                                          10.5.10.193/30   10.5.10.194/30
```

位址空間 `10.5.10.0/24`（已用 `python3 -I` 與 `ipaddress` 驗算：四個網段無重疊，gateway 皆為各網段最後一個可用位址，所有主機位址在網段內）：

| VLAN | 部門 | 網段 | Gateway（R1 子介面） | Broadcast |
|---|---|---|---|---|
| 10 | ENGINEERING | 10.5.10.0/26 | 10.5.10.62（Gi0/0.10） | 10.5.10.63 |
| 20 | HR | 10.5.10.64/26 | 10.5.10.126（Gi0/0.20） | 10.5.10.127 |
| 30 | SALES | 10.5.10.128/26 | 10.5.10.190（Gi0/0.30） | 10.5.10.191 |
| — | R1–R2 點對點 | 10.5.10.192/30 | R1 .193／R2 .194 | 10.5.10.195 |

（所有 /26 的 mask 是 255.255.255.192；/30 是 255.255.255.252。Sales 的 PC 只接在 SW1，SW2 對 VLAN 30 只是「中繼」，到 R1 才路由。）

---

## 第 1 關：誰接著誰（Discover the neighbors）

沒有人留下網路圖。你登入 R1，看到下面的輸出：

```
R1# show cdp neighbors
Capability Codes: R - Router, T - Trans Bridge, B - Source Route Bridge
                  S - Switch, H - Host, I - IGMP, r - Repeater, P - Phone,
                  D - Remote, C - CVTA, M - Two-port Mac Relay

Device ID        Local Intrfce     Holdtme    Capability  Platform  Port ID
SW2              Gig 0/0           154              S I   WS-C2960- Gig 0/2
R2               Gig 0/1           163            R B S I CISCO2911/K Gig 0/0
```

**1-1.** Which interface on SW2 connects to R1, and which interface on R2 connects to R1?

A. SW2 Gi0/0; R2 Gi0/1
B. SW2 Gi0/2; R2 Gi0/0
C. SW2 Gi0/2; R2 Gi0/1
D. SW2 Gi0/0; R2 Gi0/0

**1-2.** Which command on R1 displays the IP address of R2 (expected result: 10.5.10.194)?

A. `show cdp neighbors`
B. `show cdp traffic`
C. `show cdp interface gigabitEthernet 0/1`
D. `show cdp entry R2`

**1-3.** (Task) The company will add non-Cisco switches next month. On R1, replace CDP with LLDP: write the global command that disables CDP, the global command that enables LLDP, and the interface commands that control sending and receiving LLDP frames separately on Gi0/0. Then write the command that verifies the neighbors, and state which capability code a Layer 2 switch has in that output.

<!-- AI-ONLY -->
**答案：1-1 B；1-2 D；1-3 如下**

1-1 解析：Local Intrfce 是 R1 自己的介面，Port ID 是對方的介面。SW2 那一列的 Port ID 是 Gig 0/2（SW2 的介面）；R2 那一列的 Port ID 是 Gig 0/0（R2 的介面）。A、D 把 Local Intrfce（R1 的埠）當成對方的埠；C 把 R1 的 Gi0/1 當成 R2 的埠。
中文大意：SW2 與 R2 各用哪個介面接到 R1？

1-2 解析：`show cdp entry R2`（或 `show cdp neighbors detail`）會顯示 `IP address: 10.5.10.194`。`show cdp neighbors` 不顯示 IP；`traffic` 是封包計數；`interface` 是介面的 CDP 狀態與計時器。
中文大意：哪個指令顯示 R2 的 IP？

1-3 標準答案：
```
R1(config)# no cdp run
R1(config)# lldp run
R1(config)# interface gigabitEthernet 0/0
R1(config-if)# lldp transmit
R1(config-if)# lldp receive
R1# show lldp neighbors
```
驗收關鍵字：`lldp run`；`lldp transmit` 與 `lldp receive`（兩條分開的介面指令，用 `no` 可個別關閉）；`show lldp neighbors`；Layer 2 交換器的 capability code 是 **B（Bridge）**，不是 S。`no cdp run`（全域）與 `no cdp enable`（單一介面）要分清楚；玩家若只寫 `no cdp enable` 也算部分正確（只關單一介面）。說明：依 Cisco 文件，`lldp run` 後介面預設即收送，介面指令在預設值上是多餘但無害（見 lesson 10）；驗證可補 `show lldp interface gigabitEthernet 0/0` 看 `Tx: enabled`／`Rx: enabled`。
預期輸出（欄位排版依 IOS 版本略有不同）：
```
R1# show lldp neighbors
Capability codes:
    (R) Router, (B) Bridge, (T) Telephone, (C) DOCSIS Cable Device
    (W) WLAN Access Point, (P) Repeater, (S) Station, (O) Other

Device ID           Local Intf     Hold-time  Capability      Port ID
SW2                 Gi0/0          120        B               Gi0/2
```
（R2 要在 R2 也 `lldp run` 才會出現；LLDP 預設 30 秒送一次、hold time 120 秒，CDP 為 60／180。）
中文大意：用 LLDP 取代 CDP 的指令、驗證指令，以及交換器的代碼。
<!-- /AI-ONLY -->

---

## 第 2 關：把人放回部門（VLANs and access ports）

SW1 的 PC 埠被改亂了。需求：Fa0/1–2 → VLAN 10、Fa0/3–4 → VLAN 20、Fa0/5–6 → VLAN 30，全部是明確的 access 埠。目前的輸出：

```
SW1# show vlan brief

VLAN Name                             Status    Ports
---- -------------------------------- --------- -------------------------------
1    default                          active    Fa0/5, Fa0/6, Fa0/7, Fa0/8
                                                Fa0/9, Fa0/10, Fa0/11, Fa0/12
                                                Fa0/13, Fa0/14, Fa0/15, Fa0/16
                                                Fa0/17, Fa0/18, Fa0/19, Fa0/20
                                                Fa0/21, Fa0/22, Fa0/23, Fa0/24
                                                Gi0/2
10   ENGINEERING                      active    Fa0/1, Fa0/2
20   HR                               active    Fa0/3
30   SALES                            active    Fa0/4
1002 fddi-default                     act/unsup
1003 token-ring-default               act/unsup
1004 fddinet-default                  act/unsup
1005 trnet-default                    act/unsup
```

**2-1.** The HR user on Fa0/4 (10.5.10.66, gateway 10.5.10.126) cannot ping the gateway, but the HR user on Fa0/3 can. What is the most likely cause?

A. Fa0/4 is a trunk port and is not listed in the VLAN 20 row.
B. Fa0/4 is assigned to VLAN 30, a different broadcast domain from the gateway.
C. VLAN 20 is not created on SW1.
D. Fa0/4 needs the `switchport trunk allowed vlan 20` command.

**2-2.** Sales PCs on Fa0/5 and Fa0/6 are still in VLAN 1. Which configuration places both ports in VLAN 30 as explicit access ports?

A. `interface range fa0/5 - 6`, `switchport mode trunk`, `switchport trunk native vlan 30`
B. `interface range fa0/5 - 6`, `switchport mode access`, `switchport access vlan 30`
C. `interface range fa0/5 - 6`, `switchport access vlan 30`, `switchport trunk allowed vlan 30`
D. `interface vlan 30`, `ip address 10.5.10.190 255.255.255.192`

**2-3.** After the faults are fixed, how many VLANs does `show vlan brief` display on SW1, and in which row is Gi0/1 (the trunk to SW2) listed?

A. 4 VLANs; in VLAN 1
B. 8 VLANs; in VLAN 1
C. 8 VLANs; in no row, because trunk ports are not listed
D. 4 VLANs; in no row, because trunk ports are not listed

<!-- AI-ONLY -->
**答案：2-1 B；2-2 B；2-3 C**

2-1 解析：輸出中 Fa0/4 被列在 VLAN 30 下。VLAN 是以「埠」為單位，VLAN 30 與 VLAN 20 是不同的廣播域，所以 Fa0/4 的 ARP 廣播到不了 gateway（VLAN 20）。A 錯：access 埠會被列在它所屬的 VLAN；C 錯：VLAN 20 存在（Fa0/3 在裡面）；D 錯：allowed vlan 是 trunk 的指令。
中文大意：Fa0/4 的 HR 使用者 ping 不到 gateway，原因？

2-2 解析：標準寫法是「mode 先講，vlan 再放」：`switchport mode access` + `switchport access vlan 30`。A 把埠變成 trunk；C 混用 access 與 trunk 指令；D 是 SVI（在 L2 交換器上不會讓埠進 VLAN 30）。
中文大意：怎麼把 Fa0/5–6 設成 VLAN 30 的 access 埠？

2-3 解析：VLAN 1、10、20、30、1002–1005 共 8 個；trunk 埠不列在 `show vlan brief` 的任何一列（要用 `show interfaces trunk` 看）。A、D 忘了預設 VLAN；B 錯在 Gi0/1 是 trunk。
中文大意：修好後 `show vlan brief` 有幾個 VLAN？Gi0/1 在哪一列？

**玩家要寫出的修正（驗收關鍵字）**
```
SW1(config)# interface fastEthernet 0/4
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 20
SW1(config-if)# interface range fastEthernet 0/5 - 6
SW1(config-if-range)# switchport mode access
SW1(config-if-range)# switchport access vlan 30
```
修好後預期：
```
SW1# show vlan brief

VLAN Name                             Status    Ports
---- -------------------------------- --------- -------------------------------
1    default                          active    Fa0/7, Fa0/8, Fa0/9, Fa0/10
                                                Fa0/11, Fa0/12, Fa0/13, Fa0/14
                                                Fa0/15, Fa0/16, Fa0/17, Fa0/18
                                                Fa0/19, Fa0/20, Fa0/21, Fa0/22
                                                Fa0/23, Fa0/24, Gi0/2
10   ENGINEERING                      active    Fa0/1, Fa0/2
20   HR                               active    Fa0/3, Fa0/4
30   SALES                            active    Fa0/5, Fa0/6
1002 fddi-default                     act/unsup
1003 token-ring-default               act/unsup
1004 fddinet-default                  act/unsup
1005 trnet-default                    act/unsup
```
（SW2 同樣要有 Fa0/1–2 在 VLAN 10、Fa0/3–4 在 VLAN 20；SW2 沒有 VLAN 30 的 access 埠，所以 VLAN 30 不會被自動建立，第 3 關會用到。輸出排版以實機為準。）
<!-- /AI-ONLY -->

---

## 第 3 關：兩層樓一條線（Trunks and the native VLAN）

兩台交換器之間與通往 R1 的 trunk 都出了問題：Eng 與 Sales 的使用者跨交換器完全不通，HR 只有部分通。需求：SW1–SW2 與 SW2–R1 兩條 trunk 都只允許 VLAN 10、20、30，native VLAN 都用沒人使用的 VLAN 999。證據：

```
SW1# show interfaces trunk
Port        Mode             Encapsulation  Status        Native vlan
Gi0/1       on               802.1q         trunking      1

Port        Vlans allowed on trunk
Gi0/1       10,20,30

Port        Vlans allowed and active in management domain
Gi0/1       10,20,30

Port        Vlans in spanning tree forwarding state and not pruned
Gi0/1       10,20,30

SW2# show interfaces trunk
Port        Mode             Encapsulation  Status        Native vlan
Gi0/1       on               802.1q         trunking      999
Gi0/2       on               802.1q         trunking      999

Port        Vlans allowed on trunk
Gi0/1       20
Gi0/2       10,20,30

Port        Vlans allowed and active in management domain
Gi0/1       20
Gi0/2       10,20

Port        Vlans in spanning tree forwarding state and not pruned
Gi0/1       20
Gi0/2       10,20

%CDP-4-NATIVE_VLAN_MISMATCH: Native VLAN mismatch discovered on GigabitEthernet0/1 (999), with SW1 GigabitEthernet0/1 (1).
```

**3-1.** Which statement describes the native VLAN problem?

A. SW1 uses native VLAN 1 and SW2 uses native VLAN 999; both ends must use the same native VLAN.
B. SW2 must use native VLAN 1 because the native VLAN is always VLAN 1.
C. The native VLAN must be included in the allowed VLAN list of the trunk.
D. The native VLAN mismatch brings the trunk to the down state, so no VLAN works.

**3-2.** SW2 Gi0/1 should allow VLANs 10, 20, and 30 and nothing else. Which two commands on SW2 Gi0/1 achieve this? (Choose two. Each answer is a complete solution.)

A. `switchport trunk allowed vlan add 10,30`
B. `switchport trunk allowed vlan 10,30`
C. `switchport trunk allowed vlan all`
D. `switchport trunk allowed vlan 10,20,30`
E. `switchport trunk allowed vlan remove 20`

**3-3.** On SW2, Gi0/2 allows VLAN 30, but VLAN 30 does not appear in the "allowed and active" list. Which command fixes this?

A. `switchport trunk allowed vlan add 30` on Gi0/2
B. `vlan 30` in global configuration mode on SW2
C. `switchport access vlan 30` on Gi0/2
D. `switchport trunk native vlan 30` on Gi0/2

<!-- AI-ONLY -->
**答案：3-1 A；3-2 A、D；3-3 B**

3-1 解析：兩端 native VLAN 不一致（SW1 是預設的 1，SW2 是 999），log 也報了 mismatch。native VLAN 的 frame 以 untagged 送出，對端會把 untagged frame 放進自己的 native VLAN，造成 frame 進錯 VLAN；但 trunk 通常仍是 up（所以 D 錯）。B 錯：native VLAN 可逐埠修改，最佳實踐是改成未使用的 VLAN，只要兩端一致；C 錯：本題不需要把 native VLAN 放進 allowed 清單。（log 訊息確切措辭以實機為準。）
中文大意：哪個敘述描述 native VLAN 的問題？

3-2 解析：Gi0/1 目前只剩 VLAN 20（有人下了不帶 `add` 的指令把清單取代掉）。`add 10,30` 在現有的 20 後面加上 10、30，結果 10,20,30；直接 `allowed vlan 10,20,30` 以完整清單取代，結果相同。B 會變成只有 10、30（少 20）；C 允許全部 VLAN（1–4094），違反「只允許這三個」；E 把 20 移掉，更錯。
中文大意：（選兩個）讓 SW2 Gi0/1 剛好允許 10、20、30 的兩個指令。

3-3 解析：「allowed」有 30 但「allowed and active」沒有，代表 SW2 沒有建立 VLAN 30（SW2 沒有任何 VLAN 30 的 access 埠，所以也沒被自動建立）。在 SW2 全域模式下 `vlan 30` 即可（可加 `name SALES`）。A：30 已在 allowed 清單；C：Gi0/2 是 trunk，不是 access；D：改 native 不會建立 VLAN。
中文大意：VLAN 30 在 allowed 卻不在 allowed and active，怎麼修？

**玩家要寫出的完整修正（驗收關鍵字）**
```
SW1(config)# interface gigabitEthernet 0/1
SW1(config-if)# switchport trunk native vlan 999

SW2(config)# vlan 30
SW2(config-vlan)# name SALES
SW2(config-vlan)# exit
SW2(config)# interface gigabitEthernet 0/1
SW2(config-if)# switchport trunk allowed vlan add 10,30
SW2(config-if)# end
```
（VLAN 999 不需要建立，native VLAN 只是決定 untagged frame 屬於哪個 VLAN；若在 show 輸出看到警告，以實機為準。）
修好後預期：
```
SW1# show interfaces trunk
Port        Mode             Encapsulation  Status        Native vlan
Gi0/1       on               802.1q         trunking      999

Port        Vlans allowed on trunk
Gi0/1       10,20,30

Port        Vlans allowed and active in management domain
Gi0/1       10,20,30

SW2# show interfaces trunk
Port        Mode             Encapsulation  Status        Native vlan
Gi0/1       on               802.1q         trunking      999
Gi0/2       on               802.1q         trunking      999

Port        Vlans allowed on trunk
Gi0/1       10,20,30
Gi0/2       10,20,30

Port        Vlans allowed and active in management domain
Gi0/1       10,20,30
Gi0/2       10,20,30
```
（輸出節錄；兩端 Native vlan 一致為 999，allowed and active 三個 VLAN 皆在。`show interfaces trunk` 的確切排版以實機為準。）
<!-- /AI-ONLY -->

---

## 第 4 關：最後一隻腳（Router-on-a-stick and SVIs）

R1 這邊還有兩個 Hex 留下的陷阱。需求：Gi0/0 是通往 SW2 的單一實體連線，三個子介面分別做 VLAN 10、20、30 的 gateway。目前的設定與狀態：

```
R1# show running-config | section interface GigabitEthernet0/0
interface GigabitEthernet0/0
 no ip address
 shutdown
!
interface GigabitEthernet0/0.10
 encapsulation dot1Q 10
 ip address 10.5.10.62 255.255.255.192
!
interface GigabitEthernet0/0.20
 encapsulation dot1Q 2
 ip address 10.5.10.126 255.255.255.192
!
interface GigabitEthernet0/0.30
 encapsulation dot1Q 30
 ip address 10.5.10.190 255.255.255.192

R1# show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0     unassigned      YES unset  administratively down down
GigabitEthernet0/0.10  10.5.10.62      YES manual administratively down down
GigabitEthernet0/0.20  10.5.10.126     YES manual administratively down down
GigabitEthernet0/0.30  10.5.10.190     YES manual administratively down down
GigabitEthernet0/1     10.5.10.193     YES manual up                    up
```

**4-1.** What must you do first so that the three subinterfaces can come up?

A. Enter `no shutdown` on each subinterface.
B. Enter `no shutdown` on physical interface GigabitEthernet0/0.
C. Enter `ip address 10.5.10.61 255.255.255.192` on GigabitEthernet0/0.
D. Create VLANs 10, 20, and 30 on R1 with the `vlan` command.

**4-2.** After GigabitEthernet0/0 is up, HR hosts (VLAN 20) still cannot ping 10.5.10.126, while the other two VLANs work. Which command on subinterface GigabitEthernet0/0.20 fixes the problem?

A. `encapsulation dot1Q 20`
B. `encapsulation dot1Q 20 native`
C. `switchport trunk native vlan 20`
D. `no encapsulation dot1Q 2`, then rename the subinterface to GigabitEthernet0/0.2

**4-3.** Next quarter SW2 will be replaced by a multilayer switch that routes between the VLANs with SVIs, and the router-on-a-stick design will be retired. Which two statements about the multilayer switch design are true? (Choose two.)

A. `ip routing` must be enabled in global configuration mode.
B. Each SVI needs an `encapsulation dot1Q` command under the interface.
C. Creating `interface vlan 30` automatically creates VLAN 30 in the VLAN database.
D. An SVI for a VLAN can stay down/down if the VLAN does not exist or has no up port in that VLAN.
E. The link to R1 must be a trunk that allows VLANs 10, 20, and 30.

<!-- AI-ONLY -->
**答案：4-1 B；4-2 A；4-3 A、D**

4-1 解析：子介面是 `administratively down`，因為實體介面 Gi0/0 被 `shutdown`（路由器實體介面預設也是關的）。子介面跟著實體介面，自己不需要 `no shutdown`（A 錯）；實體介面不需要 IP（C 錯）；VLAN 是在交換器上建立，路由器不需要（D 錯）。
中文大意：子介面要 up，第一步要做什麼？

4-2 解析：`encapsulation dot1Q` 後面的數字才是子介面處理的 VLAN ID，現在 `.20` 設成 `dot1Q 2`，帶 VLAN 20 tag 的 frame 沒有子介面處理。改成 `encapsulation dot1Q 20` 即可。B 的 `native` 會讓子介面處理 untagged frame，且 native VLAN 應是 999，不是 20；C 是交換器指令；D 改名字沒用，重點是 VLAN ID。
中文大意：HR 的 gateway 不通，要在 `.20` 子介面改什麼？

4-3 解析：A 對：multilayer switch 要先 `ip routing` 才會路由。D 對：SVI 要 up/up，VLAN 必須存在，且該 VLAN 至少有一個 up 的 access 埠或承載該 VLAN 的 up trunk（autostate）；VLAN 不存在或沒有 up 的埠，SVI 就是 down/down。B 錯：`encapsulation dot1Q` 是路由器子介面的指令，SVI 不需要；C 錯：建立 SVI 不會自動建立 VLAN（和把 access 埠指派給不存在的 VLAN 不同）；E 錯：路由功能在交換器內部，連 R1 的通常改成 routed port（`no switchport`）的點對點 /30。
中文大意：（選兩個）關於 multilayer switch 以 SVI 做 inter-VLAN routing，哪兩項正確？

**玩家要寫出的修正（驗收關鍵字）**
```
R1(config)# interface gigabitEthernet 0/0
R1(config-if)# no shutdown
R1(config-if)# interface gigabitEthernet 0/0.20
R1(config-subif)# encapsulation dot1Q 20
R1(config-subif)# end
```

**最終驗收（整合測試，玩家貼回輸出）**

```
R1# show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0     unassigned      YES unset  up                    up
GigabitEthernet0/0.10  10.5.10.62      YES manual up                    up
GigabitEthernet0/0.20  10.5.10.126     YES manual up                    up
GigabitEthernet0/0.30  10.5.10.190     YES manual up                    up
GigabitEthernet0/1     10.5.10.193     YES manual up                    up

R1# show ip route
...
      10.0.0.0/8 is variably subnetted, 8 subnets, 3 masks
C        10.5.10.0/26 is directly connected, GigabitEthernet0/0.10
L        10.5.10.62/32 is directly connected, GigabitEthernet0/0.10
C        10.5.10.64/26 is directly connected, GigabitEthernet0/0.20
L        10.5.10.126/32 is directly connected, GigabitEthernet0/0.20
C        10.5.10.128/26 is directly connected, GigabitEthernet0/0.30
L        10.5.10.190/32 is directly connected, GigabitEthernet0/0.30
C        10.5.10.192/30 is directly connected, GigabitEthernet0/1
L        10.5.10.193/32 is directly connected, GigabitEthernet0/1

R1# ping 10.5.10.129
Type escape sequence to abort.
Sending 5, 100-byte ICMP Echos to 10.5.10.129, timeout is 2 seconds:
!!!!!
Success rate is 100 percent (5/5), round-trip min/avg/max = 1/2/4 ms
```

驗收條件：四個 interface 都是 `up` / `up`；`show ip route` 有三條 `C` 路由指向 `Gi0/0.10`／`.20`／`.30`（以及 R1–R2 的 `10.5.10.192/30`）；`ping` 收到 `!!!!!`（第一個封包可能因 ARP 逾時，再 ping 一次）。再要求：HR 的 PC（例如 10.5.10.65）ping Sales 的 PC（10.5.10.129）成功，路徑是 VLAN 20 → R1 Gi0/0.20 → R1 Gi0/0.30 → VLAN 30；且 PC 的 gateway 要分別是 10.5.10.62／126／190。（`show ip route` 的標題行子網數與 mask 數以實機為準；本圖有 8 條 C／L 路由、3 種 mask。）
<!-- /AI-ONLY -->

---

## 通關

四關全過：

```
 ★ BOSS DEFEATED ★
```

Rooty 看完你貼回的輸出，沉默了三秒。「……還行。」那是他說過最長的稱讚。小交已經跳到桌上跳舞：「叮！VLAN 住宅區恢復供電！」

遠處，Hex 的訊號閃了一下，留下一行：*「迴圈……你們還沒見過真正的迴圈。」* 下一章：迴圈迷宮。

## 評分

- 4 關全過 → 150 XP，並更新 `.player/progress.yaml`。
- 失敗可重試，但每次重試前先回顧弱點（例如 `native-mismatch`、`allowed-vs-active`、`subinterface-encapsulation`）。

## 來源

- 事實與指令皆與本章 lesson 02、04、05、06、09、10 一致，外部來源見各 lesson 的 `## 來源`。
- IP 規劃以 `python3 -I` + `ipaddress` 驗算（四個網段無重疊、gateway 為最後一個可用位址、主機位址皆在網段內）。
- `%CDP-4-NATIVE_VLAN_MISMATCH` 訊息格式取自 Cisco Community 知識庫（非官方文件，以實機為準）：https://community.cisco.com/t5/networking-knowledge-base/cdp-4-native-vlan-mismatch-native-vlan-mismatch/ta-p/3817515
