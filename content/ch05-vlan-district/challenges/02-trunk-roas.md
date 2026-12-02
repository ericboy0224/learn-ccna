---
id: ch05-c02
type: cli-sim
xp: 30
topics: [trunk, allowed-vlan, native-vlan, router-on-a-stick, show-interfaces-trunk]
---

# 挑戰 2：兩層樓一條線——Trunk 與單臂路由

## 任務

住宅區擴建，工程部（VLAN 10）與業務部（VLAN 30）分散在 SW1 與 SW2 兩台交換器，人資部（VLAN 20）只在 SW2。Rooty：「兩台交換器之間只准拉一條線，SW2 到路由器也只准一條線。而且 trunk 上只放該放的 VLAN，native VLAN 不准留在 VLAN 1。」

你要做：

1. 把所有 PC 埠設成正確的 access VLAN。
2. SW1–SW2 設 trunk，只允許 VLAN 10、30；native VLAN 改為未使用的 VLAN 1001。
3. SW2–R1 設 trunk，允許 VLAN 10、20、30；native VLAN 同為 1001。
4. R1 用 router-on-a-stick 讓三個 VLAN 互通，gateway 用各子網最後一個可用位址。
5. `show interfaces trunk` 必須在 SW2 的「allowed and active」欄位看到 10、30（Gi0/1）與 10、20、30（Gi0/2）。

*Task: Configure access ports, two 802.1Q trunks (allowed VLANs 10,30 and 10,20,30; native VLAN 1001) and router-on-a-stick on R1 so that all three VLANs can reach each other. Verify with `show interfaces trunk`.*

## 拓樸

```
 PC1 (V10) 10.0.0.1  Fa0/1 ─┐                                  ┌─ Fa0/1  PC5 (V20) 10.0.0.65
 PC2 (V10) 10.0.0.2  Fa0/2 ─┤                                  ├─ Fa0/2  PC6 (V10) 10.0.0.3
 PC3 (V30) 10.0.0.129 Fa0/3 ┤ SW1 Gi0/1 ══trunk══ Gi0/1 SW2    └─ Fa0/3  PC7 (V10) 10.0.0.4
 PC4 (V30) 10.0.0.130 Fa0/4 ┘                     Gi0/2
                                                    ║ trunk
                                                 Gi0/0
                                                   R1
```

所有子網遮罩 `255.255.255.192`；gateway：VLAN10 `10.0.0.62`、VLAN20 `10.0.0.126`、VLAN30 `10.0.0.190`。交換器用 Packet Tracer 的 2960（只支援 dot1q，不需要也沒有 `switchport trunk encapsulation`；若改用 Packet Tracer 3560 則要先下 `switchport trunk encapsulation dot1q`）。路由器用 2911（Gi0/0 接 SW2 Gi0/2，直通線）；交換器之間為同類設備，用交叉線（Copper Cross-Over）；若你的 Packet Tracer 版本線材自動協商則直通線也能通，以實際連線燈號為準。初始狀態：兩台交換器與 R1 皆為出廠設定。

## 驗收條件

- `show vlan brief`: SW1 lists VLAN 10 and 30; SW2 lists VLAN 10, 20 and 30.
- `show interfaces trunk`: both trunks show Native vlan 1001, the `Vlans allowed on trunk` lists are correct, and SW2's `allowed and active in management domain` includes VLAN 30.
- R1 `show ip interface brief`: Gi0/0 is `unassigned` but up/up; Gi0/0.10, .20, .30 have the correct IP addresses and are up/up.
- Any PC can ping a PC in another VLAN (ping once first so ARP completes).
- Explain: why does the SW1–SW2 trunk not need to allow VLAN 20?

## 提示

**L1（方向）**：SW2 上有一個 VLAN 在 trunk 上 allowed 卻不 active。想想那個 VLAN 是誰建立的。

**L2（具體）**：用 `show interfaces trunk` 比較 allowed 與 allowed and active 兩段輸出；路由器子介面要 `encapsulation dot1q <VLAN-ID>`（且要在 `ip address` 之前），實體介面要 `no shutdown`。

**L3（近乎答案）**：
```
R1(config)# interface gigabitEthernet 0/0
R1(config-if)# no shutdown
R1(config-if)# interface gigabitEthernet 0/0.10
R1(config-subif)# encapsulation dot1Q 10
R1(config-subif)# ip address 10.0.0.62 255.255.255.192
（.20、.30 照做；SW2 的 VLAN 30 要自己想辦法讓它「活著」）
```

## AI-ONLY

<!-- AI-ONLY -->
**參考設定**

```
SW1(config)# interface range fa0/1 - 2
SW1(config-if-range)# switchport mode access
SW1(config-if-range)# switchport access vlan 10
SW1(config-if-range)# interface range fa0/3 - 4
SW1(config-if-range)# switchport mode access
SW1(config-if-range)# switchport access vlan 30
SW1(config-if-range)# interface gigabitEthernet 0/1
SW1(config-if)# switchport mode trunk
SW1(config-if)# switchport trunk allowed vlan 10,30
SW1(config-if)# switchport trunk native vlan 1001

SW2(config)# interface fa0/1
SW2(config-if)# switchport mode access
SW2(config-if)# switchport access vlan 20
SW2(config-if)# interface range fa0/2 - 3
SW2(config-if-range)# switchport mode access
SW2(config-if-range)# switchport access vlan 10
SW2(config-if-range)# interface gigabitEthernet 0/1
SW2(config-if)# switchport mode trunk
SW2(config-if)# switchport trunk allowed vlan 10,30
SW2(config-if)# switchport trunk native vlan 1001
SW2(config-if)# interface gigabitEthernet 0/2
SW2(config-if)# switchport mode trunk
SW2(config-if)# switchport trunk allowed vlan 10,20,30
SW2(config-if)# switchport trunk native vlan 1001
SW2(config-if)# exit
SW2(config)# vlan 30          ← 關鍵：SW2 沒有任何 VLAN 30 的 access 埠，不會自動建立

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
```

**故障注入點與診斷**：玩家忘了在 SW2 建立 VLAN 30，`show interfaces trunk` 會顯示：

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
```
「allowed」有 30，「allowed and active」沒有 → 補 `vlan 30` 後出現。

**常見錯誤**

| 錯誤 | 症狀 |
|---|---|
| `switchport trunk allowed vlan 20`（漏 `add`） | 清單被取代成只剩 20 |
| 一端 native 1001、另一端預設 1 | untagged 流量會被放進兩端不同的 VLAN；交換器可能在 log 報 native VLAN mismatch（確切訊息以實機為準） |
| R1 Gi0/0 忘了 `no shutdown` | 三個子介面全部 down |
| `encapsulation dot1Q` 的數字與子介面編號不同 | 以 `encapsulation` 的 VLAN ID 為準，位址對不上 PC 的 gateway 導致不通 |
| 先設 `ip address` 再設 `encapsulation` | IOS 拒絕：`% Configuring IP routing on a LAN subinterface is only allowed if that subinterface is already configured as part of an IEEE 802.10, IEEE 802.1Q, or ISL vlan.` |

**說明題答案**：SW1 底下沒有 VLAN 20 的主機；VLAN 20 的主機要找 SW1 上的 VLAN 10/30 主機時，封包先到 R1，R1 以 VLAN 10 或 30 的身份送回 SW2，再經 trunk 到 SW1，所以 VLAN 20 不需要經過 SW1–SW2 的 trunk。
<!-- /AI-ONLY -->

## 來源

- Cisco：Configure InterVLAN Routing — https://www.cisco.com/c/en/us/support/docs/lan-switching/inter-vlan-routing/14976-50.html （僅搜尋摘要）
- Cisco Community：2960 沒有 `switchport trunk encapsulation`；3560 有 — https://community.cisco.com/t5/other-network-architecture/2960-will-not-allow-quot-switchport-trunk-encapsulation-dot1q/m-p/3220787
- 計算：IP 規劃以 `python3 -I` + `ipaddress` 驗算（子網無重疊、gateway 為最後一個可用位址、PC 位址都在各自子網內）。
- 未能查證：native VLAN 不一致時的確切 log 訊息；Packet Tracer 線材類型的自動協商行為。
