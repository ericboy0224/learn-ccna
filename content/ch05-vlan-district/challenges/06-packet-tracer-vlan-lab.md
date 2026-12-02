---
id: ch05-c06
type: pt-lab
xp: 40
topics: [vlan, access-port, trunk, native-vlan, allowed-vlan, router-on-a-stick, inter-vlan-routing, cdp]
---

## 目標

Rooty：「紙上談兵夠了。住宅區 2 樓和 5 樓各一台交換器，工程部（VLAN 10）和人資部（VLAN 20）的人兩層樓都有。你自己在 Packet Tracer 把兩個部門分開、再讓它們透過路由器互通，最後把輸出貼給我看。」

English task: *Build a two-switch network in Packet Tracer. Configure VLAN 10 and VLAN 20, an 802.1Q trunk between the switches and to the router, a native VLAN of 99, and router-on-a-stick on R1 so that PCs in different VLANs can ping each other.*

## 拓樸

設備（Packet Tracer 內建）：2 台 **2960** Switch（SW1、SW2；Fa0/1–24、Gi0/1–2）、1 台 **2911** Router（R1）、4 台 PC。

```
 PC1 (V10) Fa0 ─── Fa0/1 ┐                                      ┌ Fa0/1 ─── Fa0 PC3 (V10)
 PC2 (V20) Fa0 ─── Fa0/2 ┘ SW1 Gi0/1 ═══ trunk ═══ Gi0/1 SW2 ┴ Fa0/2 ─── Fa0 PC4 (V20)
                                                   Gi0/2
                                                     ║ trunk (router-on-a-stick)
                                                   Gi0/0
                                                    R1
```

線材（請照這個選，Packet Tracer 的 Connections 裡選對的種類）：

| 連線 | 線材 | 原因 |
|---|---|---|
| PC ↔ SW（4 條，PC 的 `FastEthernet0` 接交換器 Fa0/x） | Copper Straight-Through | 終端與交換器是不同類設備 |
| SW1 Gi0/1 ↔ SW2 Gi0/1 | Copper Cross-Over | 交換器與交換器是同類設備（若你的 PT 版本會自動協商，直通線也可能通，仍請照規範選） |
| SW2 Gi0/2 ↔ R1 Gi0/0 | Copper Straight-Through | 交換器與路由器是不同類設備 |

IP 規劃（已用 `python3 -I` 與 `ipaddress` 驗算：兩個 /26 無重疊，gateway 皆為各網段最後一個可用位址，主機位址都在網段內）：

| VLAN | 名稱 | 網段 | Gateway（R1 子介面） | Broadcast |
|---|---|---|---|---|
| 10 | ENGINEERING | 10.0.0.0/26（255.255.255.192） | 10.0.0.62（Gi0/0.10） | 10.0.0.63 |
| 20 | HR | 10.0.0.64/26（255.255.255.192） | 10.0.0.126（Gi0/0.20） | 10.0.0.127 |

| 設備 | 連接埠 | VLAN | IP / mask | Default gateway |
|---|---|---|---|---|
| PC1 | SW1 Fa0/1 | 10 | 10.0.0.1 / 255.255.255.192 | 10.0.0.62 |
| PC2 | SW1 Fa0/2 | 20 | 10.0.0.65 / 255.255.255.192 | 10.0.0.126 |
| PC3 | SW2 Fa0/1 | 10 | 10.0.0.2 / 255.255.255.192 | 10.0.0.62 |
| PC4 | SW2 Fa0/2 | 20 | 10.0.0.66 / 255.255.255.192 | 10.0.0.126 |
| R1 | Gi0/0.10 | 10 | 10.0.0.62 / 255.255.255.192 | — |
| R1 | Gi0/0.20 | 20 | 10.0.0.126 / 255.255.255.192 | — |

Trunk 規劃：兩條 trunk（SW1 Gi0/1 ↔ SW2 Gi0/1；SW2 Gi0/2 ↔ R1 Gi0/0）都只允許 VLAN 10、20，native VLAN 都改成沒人使用的 **VLAN 99**。

**Packet Tracer 2960 的限制：** PT 的 2960 只支援 802.1Q，所以**沒有** `switchport trunk encapsulation` 子指令（在 2960 上輸入通常會得到 `% Invalid input detected at '^' marker.`；確切行為以你的版本為準）。直接 `switchport mode trunk` 即可。若你改用 PT 的 3560，才需要先指定 `dot1q`。本實驗只使用 PT 2960／2911 支援的指令：`vlan`、`name`、`switchport mode access|trunk`、`switchport access vlan`、`switchport trunk allowed vlan`、`switchport trunk native vlan`、子介面 `encapsulation dot1Q`、`show vlan brief`、`show interfaces trunk`、`show ip interface brief`、`show ip route`、`show cdp neighbors`、`ping`。本實驗**不用** DTP／VTP／LLDP 指令。

## 步驟

1. **擺設備與接線**：照上表放好設備並接線；PC 設定好 IP、mask 與 gateway（Desktop → IP Configuration）。
   驗證：等約 30 秒，交換器之間與 PC 的連線燈號變綠。SW2 到 R1 那條，**Router 端是紅色（down）**是預期的，因為路由器介面預設 shutdown，步驟 5 才處理。
2. **VLAN 與 access 埠**：在 SW1、SW2 建立 VLAN 10（名稱 ENGINEERING）與 VLAN 20（名稱 HR），把 PC 的四個埠明確設為 access 並放進正確的 VLAN。
   驗證：兩台交換器各 `show vlan brief`，PC 埠要出現在對的 VLAN 下。
3. **交換器之間的 trunk**：把 SW1 Gi0/1 與 SW2 Gi0/1 設成 trunk，只允許 VLAN 10、20，native VLAN 改成 99；兩端必須一致。
   驗證：兩台各 `show interfaces trunk`，看 Native vlan 與 allowed 清單。
4. **交換器到路由器的 trunk**：把 SW2 Gi0/2 設成 trunk，allowed 與 native 與步驟 3 的規則相同。
   驗證：SW2 `show interfaces trunk` 應有兩個 trunk 埠。
5. **路由器的 router-on-a-stick**：R1 的實體介面 Gi0/0 要啟用；為 VLAN 10、20 各建立一個子介面，指定 802.1Q 的 VLAN，並設定 gateway IP。不需要為 VLAN 99 設定任何東西，想想為什麼。
   驗證：`show ip interface brief` 與 `show ip route`。
6. **測試互通**：在 R1 先 `ping` 一次熱身（第一次可能因為 ARP 逾時），再 ping 各 PC；然後在 PC1 開 Command Prompt，ping 另一個 VLAN 的 PC4。
7. **鄰居探索（考綱 2.3）**：在 R1 看 CDP 鄰居表，指出 R1 Gi0/0 連到哪台設備的哪個埠。
   驗證：`show cdp neighbors`。

## 驗收條件

把下列輸出（用文字貼上，不要截圖描述）貼回對話，並確認每個輸出的關鍵行：

1. `SW1# show vlan brief` 與 `SW2# show vlan brief`：VLAN 10 `ENGINEERING` 含 Fa0/1；VLAN 20 `HR` 含 Fa0/2；VLAN 1 下面**沒有** Gi0/1（或 SW2 的 Gi0/2），因為 trunk 埠不列在 `show vlan brief`。
2. `SW1# show interfaces trunk` 與 `SW2# show interfaces trunk`：Gi0/1（SW2 還要有 Gi0/2）的 Mode `on`、Encapsulation `802.1q`、Status `trunking`、Native vlan `99`；`Vlans allowed on trunk` 為 `10,20`；`Vlans allowed and active in management domain` 為 `10,20`。
3. `R1# show ip interface brief`：`GigabitEthernet0/0` 為 `unassigned` 且 `up` / `up`；`GigabitEthernet0/0.10` 為 `10.0.0.62`、`GigabitEthernet0/0.20` 為 `10.0.0.126`，皆 `up` / `up`。
4. `R1# show ip route`：有 `C 10.0.0.0/26 ... GigabitEthernet0/0.10` 與 `C 10.0.0.64/26 ... GigabitEthernet0/0.20`（IOS 15 風格的版本還會有對應的 `L` 路由）。
5. `R1# ping 10.0.0.1`、`R1# ping 10.0.0.66`：出現 `!!!!!` 與 `Success rate is 100 percent (5/5)`（第一次可能是 `.!!!!`，再 ping 一次即可）。
6. `PC1> ping 10.0.0.66`（跨 VLAN、跨交換器）：收到 `Reply from 10.0.0.66`，至少 3 個成功（第一個封包可能逾時）。
7. `R1# show cdp neighbors`：有 `SW2` 這一列，Local Intrfce 為 `Gig 0/0`，Port ID 為 `Gig 0/2`。
8. 簡答（英文或中文皆可）：*Why does the trunk not need to allow VLAN 99 even though the native VLAN is 99?* 以及 *Which cable type did you use between SW1 and SW2, and why?*

English check: *Each trunk must show native VLAN 99 and allowed VLANs 10,20 on both ends, and R1 must ping hosts in both VLANs with 100 percent success.*

## 提示

**L1（方向）**：先做好 Layer 2（VLAN、access、trunk），再做 Layer 3（路由器子介面）。如果 PC 連自己的 gateway 都 ping 不到，從離 PC 最近的地方往外查：access 埠在不在對的 VLAN？trunk 有沒有放行這個 VLAN？路由器實體介面開了沒？

**L2（具體）**：access 埠要「mode 先講，vlan 再放」。trunk 要設三件事：mode、allowed、native；`switchport trunk allowed vlan` 沒有 `add` 會**取代**整份清單。路由器子介面的 `encapsulation dot1Q` 後面接的是 **VLAN ID**，而且要在 `ip address` **之前**設定。`show interfaces trunk` 的第三段 `allowed and active` 可以告訴你 VLAN 有沒有在這台交換器上建立。

**L3（近乎答案）**：
```
（Fa0/1 與 Fa0/2 在不同 VLAN，要分開設定，不能放在同一個 interface range）
SW1(config)# interface gigabitEthernet 0/1
SW1(config-if)# switchport mode trunk
SW1(config-if)# switchport trunk allowed vlan 10,20
（native VLAN 與其他設備、R1 子介面請自己完成）
R1(config)# interface gigabitEthernet 0/0.10
R1(config-subif)# encapsulation dot1Q 10
（ip address 與其餘子介面留給你）
```

## AI-ONLY

<!-- AI-ONLY -->
**參考設定**

```
Switch> enable
Switch# configure terminal
Switch(config)# hostname SW1
SW1(config)# vlan 10
SW1(config-vlan)# name ENGINEERING
SW1(config-vlan)# vlan 20
SW1(config-vlan)# name HR
SW1(config-vlan)# exit
SW1(config)# interface fastEthernet 0/1
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 10
SW1(config-if)# interface fastEthernet 0/2
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 20
SW1(config-if)# interface gigabitEthernet 0/1
SW1(config-if)# switchport mode trunk
SW1(config-if)# switchport trunk allowed vlan 10,20
SW1(config-if)# switchport trunk native vlan 99
SW1(config-if)# end
SW1# write memory
```

```
Switch(config)# hostname SW2
SW2(config)# vlan 10
SW2(config-vlan)# name ENGINEERING
SW2(config-vlan)# vlan 20
SW2(config-vlan)# name HR
SW2(config-vlan)# exit
SW2(config)# interface fastEthernet 0/1
SW2(config-if)# switchport mode access
SW2(config-if)# switchport access vlan 10
SW2(config-if)# interface fastEthernet 0/2
SW2(config-if)# switchport mode access
SW2(config-if)# switchport access vlan 20
SW2(config-if)# interface gigabitEthernet 0/1
SW2(config-if)# switchport mode trunk
SW2(config-if)# switchport trunk allowed vlan 10,20
SW2(config-if)# switchport trunk native vlan 99
SW2(config-if)# interface gigabitEthernet 0/2
SW2(config-if)# switchport mode trunk
SW2(config-if)# switchport trunk allowed vlan 10,20
SW2(config-if)# switchport trunk native vlan 99
SW2(config-if)# end
SW2# write memory
```

```
Router> enable
Router# configure terminal
Router(config)# hostname R1
R1(config)# interface gigabitEthernet 0/0
R1(config-if)# no shutdown
R1(config-if)# interface gigabitEthernet 0/0.10
R1(config-subif)# encapsulation dot1Q 10
R1(config-subif)# ip address 10.0.0.62 255.255.255.192
R1(config-subif)# interface gigabitEthernet 0/0.20
R1(config-subif)# encapsulation dot1Q 20
R1(config-subif)# ip address 10.0.0.126 255.255.255.192
R1(config-subif)# end
R1# write memory
```

（VLAN 99 不需要建立也不需要出現在 allowed 清單：native VLAN 只決定 untagged frame 歸屬哪個 VLAN；本實驗所有資料流量都是 VLAN 10／20 的 tagged frame，所以路由器完全不必為 99 設定任何東西。若玩家把 99 加進 allowed 清單，也不算錯，但 allowed 驗收會與預期不同，請依輸出指出差異。）

**預期輸出**（排版以 Packet Tracer 實際版本為準，驗收只看關鍵行）

```
SW1# show vlan brief

VLAN Name                             Status    Ports
---- -------------------------------- --------- -------------------------------
1    default                          active    Fa0/3, Fa0/4, Fa0/5, Fa0/6
                                                Fa0/7, Fa0/8, Fa0/9, Fa0/10
                                                Fa0/11, Fa0/12, Fa0/13, Fa0/14
                                                Fa0/15, Fa0/16, Fa0/17, Fa0/18
                                                Fa0/19, Fa0/20, Fa0/21, Fa0/22
                                                Fa0/23, Fa0/24, Gi0/2
10   ENGINEERING                      active    Fa0/1
20   HR                               active    Fa0/2
1002 fddi-default                     act/unsup
1003 token-ring-default               act/unsup
1004 fddinet-default                  act/unsup
1005 trnet-default                    act/unsup
```
（SW2 同理，但 VLAN 1 的 Ports 欄沒有 Gi0/2，因為它是 trunk；Gi0/1 在兩台都是 trunk，不列出。）

```
SW1# show interfaces trunk
Port        Mode             Encapsulation  Status        Native vlan
Gi0/1       on               802.1q         trunking      99

Port        Vlans allowed on trunk
Gi0/1       10,20

Port        Vlans allowed and active in management domain
Gi0/1       10,20

Port        Vlans in spanning tree forwarding state and not pruned
Gi0/1       10,20

SW2# show interfaces trunk
Port        Mode             Encapsulation  Status        Native vlan
Gi0/1       on               802.1q         trunking      99
Gi0/2       on               802.1q         trunking      99

Port        Vlans allowed on trunk
Gi0/1       10,20
Gi0/2       10,20

Port        Vlans allowed and active in management domain
Gi0/1       10,20
Gi0/2       10,20

Port        Vlans in spanning tree forwarding state and not pruned
Gi0/1       10,20
Gi0/2       10,20
```

```
R1# show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0     unassigned      YES unset  up                    up
GigabitEthernet0/0.10  10.0.0.62       YES manual up                    up
GigabitEthernet0/0.20  10.0.0.126      YES manual up                    up
GigabitEthernet0/1     unassigned      YES unset  administratively down down
GigabitEthernet0/2     unassigned      YES unset  administratively down down

R1# show ip route
...
      10.0.0.0/8 is variably subnetted, 4 subnets, 2 masks
C        10.0.0.0/26 is directly connected, GigabitEthernet0/0.10
L        10.0.0.62/32 is directly connected, GigabitEthernet0/0.10
C        10.0.0.64/26 is directly connected, GigabitEthernet0/0.20
L        10.0.0.126/32 is directly connected, GigabitEthernet0/0.20

R1# ping 10.0.0.66
Type escape sequence to abort.
Sending 5, 100-byte ICMP Echos to 10.0.0.66, timeout is 2 seconds:
!!!!!
Success rate is 100 percent (5/5), round-trip min/avg/max = 0/1/4 ms

PC1> ping 10.0.0.66
Pinging 10.0.0.66 with 32 bytes of data:
Request timed out.
Reply from 10.0.0.66: bytes=32 time<1ms TTL=127
Reply from 10.0.0.66: bytes=32 time<1ms TTL=127
Reply from 10.0.0.66: bytes=32 time<1ms TTL=127

R1# show cdp neighbors
Device ID        Local Intrfce     Holdtme    Capability  Platform  Port ID
SW2              Gig 0/0           1xx              S     2960      Gig 0/2
```
（PT 的 Windows 風格輸出為 `C:\>ping`，TTL 127 表示經過一次路由器（PC 起始 TTL 128）；PT 的 `show ip route` 是否出現 `L` 路由、`show cdp neighbors` 的 Capability／Platform 欄位寫法與 Holdtme 數值依版本而異，只要有 `SW2`、`Gig 0/0`、`Gig 0/2` 即可。PT 中 ping 輸出為 `Reply from`，不是 `!`；`!!!!!` 出現在路由器的 `ping`。）

**簡答**：native VLAN 只影響 untagged frame；本實驗所有資料流量都是 VLAN 10／20 的 tagged frame，所以不必把 99 放進 allowed 清單，也不需要路由器為它做任何設定。交換器之間用 Copper Cross-Over（同類設備）。

**常見錯誤與錯誤輸出**

| 錯誤 | 症狀（錯誤輸出） | 診斷方向 |
|---|---|---|
| R1 Gi0/0 忘了 `no shutdown` | `show ip interface brief`：Gi0/0 `administratively down`，子介面也是 down；PC ping gateway 失敗 | 看路由器實體介面狀態，問「子介面跟著誰」 |
| SW2 Gi0/2 沒設 trunk（仍是 access／VLAN 1） | 只有一個 VLAN 或沒有 VLAN 通；`show interfaces trunk` 沒有 Gi0/2；R1 子介面可能仍 up/up | 檢查 `show interfaces trunk` 的埠清單 |
| `switchport trunk allowed vlan 20` 漏 `add`／清單寫錯 | `Vlans allowed on trunk` 只剩 `20` | 比較 allowed 清單與需要的 VLAN |
| 沒建立 VLAN 20（PC 埠指派時未自動建立或被刪） | `allowed and active` 缺 20；`show vlan brief` 沒有 VLAN 20 | 看 `allowed and active` 那一段 |
| 一端 native 99、另一端預設 1 | `show interfaces trunk` 兩端 Native vlan 不同；日誌可能有 `%CDP-4-NATIVE_VLAN_MISMATCH`（確切訊息以實機為準） | 並排比較兩端的 Native vlan 欄 |
| `encapsulation dot1Q` 寫成子介面編號之外的 VLAN（例如 `.20` 寫 `dot1Q 10`） | R1 `show ip route` 顯示 `.20` 連到的網段正常，但 VLAN 20 的 PC 收不到回覆；兩個子介面都處理 VLAN 10 | 比較子介面名與 `encapsulation` 的 VLAN ID |
| 先打 `ip address` 才打 `encapsulation` | IOS 拒絕：`% Configuring IP routing on a LAN subinterface is only allowed if that subinterface is already configured as part of an IEEE 802.10, IEEE 802.1Q, or ISL vlan.`（PT 的訊息文字可能略有不同） | 提醒順序 |
| PC 的 gateway 設成 `10.0.0.1` 或 mask 打成 /24 | 同 VLAN 可通、跨 VLAN 不通；PC 的 ipconfig 與 gateway 對不上 | 看 PC 的 IP Configuration，不要直接說答案 |
| SW1–SW2 用了錯的線 | 連線一直紅色（部分 PT 版本會自動協商而仍然綠色） | 問「兩端是同類設備嗎？」 |
| 在 2960 輸入 `switchport trunk encapsulation dot1q` | `% Invalid input detected at '^' marker.`（PT 2960 沒有這個指令） | 提醒 2960 只支援 dot1q，直接 `switchport mode trunk` |

**評分**：八項驗收全過給 40 XP；缺 1 項扣 5 XP 並指出缺哪個輸出（只說哪個輸出的哪一行不對，依 L1/L2/L3 引導）。玩家沒有 Packet Tracer 時改用 cli-sim 版本，XP 減半。
<!-- /AI-ONLY -->

## 來源

- 2960 只支援 802.1Q、沒有 `switchport trunk encapsulation`；3560 有：https://community.cisco.com/t5/other-network-architecture/2960-will-not-allow-quot-switchport-trunk-encapsulation-dot1q/m-p/3220787 （社群回覆，非官方文件）
- Router-on-a-stick 子介面 `encapsulation dot1Q`、實體介面不設 IP：https://www.cisco.com/c/en/us/support/docs/lan-switching/inter-vlan-routing/14976-50.html （僅取得搜尋摘要，未能開啟全文）
- 子介面須先設 encapsulation 才能設 IP 的錯誤訊息：https://community.cisco.com/t5/networking-documents/the-user-is-unable-to-assign-an-ip-address-to-a-layer-3-l3-sub/ta-p/3111647 （社群）
- IP 規劃以 `python3 -I` + `ipaddress` 驗算（網段、gateway、broadcast、主機位址皆在網段內且不重疊）。
- 未能查證：Packet Tracer 各版本輸出的確切排版（`show interfaces trunk`、`show ip route` 是否有 `L` 路由、`show cdp neighbors` 的 Capability／Platform 寫法）；線材自動協商行為。本實驗的指令皆為 PT 2960／2911 的常見指令，以實際版本為準。
